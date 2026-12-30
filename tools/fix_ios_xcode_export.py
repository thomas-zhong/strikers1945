#!/usr/bin/env python3
"""Post-export fixer for Godot 4.3 iOS Xcode projects.

Fixes all known Godot 4.3 iOS export issues documented in fix_xcode_opening_project.md:
  1. project.xcworkspace/contents.xcworkspacedata: normalize self-reference to `self:`
  2. xcshareddata/xcschemes/*.xcscheme: sync BlueprintIdentifier to real PBXNativeTarget ID
     and switch TestAction / LaunchAction / AnalyzeAction to Debug (keep Profile/Archive Release)
  3. project.pbxproj:
     - remove fake DevelopmentTeam = 0000000000 in TargetAttributes
     - switch CODE_SIGN_STYLE = "Manual" -> Automatic
     - clear DEVELOPMENT_TEAM = 0000000000 -> ""
     - normalize CODE_SIGN_IDENTITY to "Apple Development"
     - bump IPHONEOS_DEPLOYMENT_TARGET 12.0 -> 13.0 (matches libMoltenVK.a)
     - remove empty PROVISIONING_PROFILE = "" and deprecated VALID_ARCHS
  4. MoltenVK.xcframework/Info.plist: prune AvailableLibraries entries missing from disk
  5. <App>/<App>-Info.plist:
     - replace `iphone-performance-gaming-tier` with `arm64` in UIRequiredDeviceCapabilities
     - remove empty NS*UsageDescription keys (camera/photo/microphone)
     - ensure CADisableMinimumFrameDurationOnPhone = True (iPhone 16 ProMotion 120Hz)
  6. Remove any xcuserdata caches inside the .xcodeproj bundle.
  7. Optionally rebuild the distributable .zip archive and verify all invariants.
"""

import argparse
import glob
import os
import plistlib
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile


def find_single(pattern: str, label: str) -> str:
    matches = sorted(glob.glob(pattern, recursive=True))
    if not matches:
        raise FileNotFoundError(f"Could not find {label} matching {pattern}")
    return matches[0]


def fix_xcworkspacedata(xcodeproj_dir: str) -> bool:
    ws_file = os.path.join(xcodeproj_dir, "project.xcworkspace", "contents.xcworkspacedata")
    if not os.path.isfile(ws_file):
        raise FileNotFoundError(f"Missing {ws_file}")
    with open(ws_file, "r", encoding="utf-8") as f:
        orig = f.read()
    updated = re.sub(r'location\s*=\s*"self:[^"]*"', 'location = "self:"', orig)
    if updated != orig:
        with open(ws_file, "w", encoding="utf-8") as f:
            f.write(updated)
    assert 'location = "self:"' in updated, "Failed to normalize contents.xcworkspacedata"
    return updated != orig


def extract_native_target_id(pbxproj_text: str) -> str:
    m = re.search(
        r"/\* Begin PBXNativeTarget section \*/.*?^\s*([0-9A-Fa-f]{24})\s*/\*.*?\*/\s*=\s*\{\s*isa\s*=\s*PBXNativeTarget;",
        pbxproj_text,
        flags=re.DOTALL | re.MULTILINE,
    )
    if not m:
        raise RuntimeError("Could not locate PBXNativeTarget ID in project.pbxproj")
    return m.group(1)


def fix_xcscheme(xcodeproj_dir: str, target_id: str) -> int:
    scheme_path = find_single(
        os.path.join(xcodeproj_dir, "xcshareddata", "xcschemes", "*.xcscheme"),
        "xcscheme",
    )
    with open(scheme_path, "r", encoding="utf-8") as f:
        orig = f.read()

    updated, bp_count = re.subn(
        r'BlueprintIdentifier\s*=\s*"[0-9A-Fa-f]+"',
        f'BlueprintIdentifier = "{target_id}"',
        orig,
    )

    for tag in ("TestAction", "LaunchAction", "AnalyzeAction"):
        updated = re.sub(
            rf"(<{tag}\b[^>]*?\bbuildConfiguration\s*=\s*\")Release(\")",
            r"\1Debug\2",
            updated,
            flags=re.DOTALL,
        )

    if updated != orig:
        with open(scheme_path, "w", encoding="utf-8") as f:
            f.write(updated)

    # Verify XML parses cleanly and invariants hold
    root = ET.fromstring(updated)
    refs = root.findall(".//BuildableReference")
    assert len(refs) == 4, f"Expected 4 BuildableReference nodes, found {len(refs)}"
    for ref in refs:
        assert ref.attrib.get("BlueprintIdentifier") == target_id
    for tag, expected in (
        ("TestAction", "Debug"),
        ("LaunchAction", "Debug"),
        ("ProfileAction", "Release"),
        ("AnalyzeAction", "Debug"),
        ("ArchiveAction", "Release"),
    ):
        node = root.find(tag)
        assert node is not None and node.attrib.get("buildConfiguration") == expected, (
            f"{tag} buildConfiguration mismatch: {node.attrib if node is not None else None}"
        )
    return bp_count


def fix_pbxproj(xcodeproj_dir: str) -> tuple[str, bool]:
    pbx_path = os.path.join(xcodeproj_dir, "project.pbxproj")
    with open(pbx_path, "r", encoding="utf-8") as f:
        orig = f.read()

    target_id = extract_native_target_id(orig)
    updated = orig

    # 1. Remove fake DevelopmentTeam = 0000000000 in TargetAttributes (and trailing blank line)
    updated = re.sub(
        r"^[ \t]*DevelopmentTeam\s*=\s*0000000000;\r?\n(?:[ \t]*\r?\n)?",
        "",
        updated,
        flags=re.MULTILINE,
    )

    # 2. Unify CODE_SIGN_IDENTITY to Apple Development
    updated = updated.replace(
        'CODE_SIGN_IDENTITY = "Apple Distribution";',
        'CODE_SIGN_IDENTITY = "Apple Development";',
    )
    updated = updated.replace(
        '"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "Apple Distribution";',
        '"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "Apple Development";',
    )

    # 3. Switch Manual -> Automatic signing & clear fake DEVELOPMENT_TEAM
    updated = updated.replace(
        'CODE_SIGN_STYLE = "Manual";',
        "CODE_SIGN_STYLE = Automatic;",
    )
    updated = re.sub(
        r'DEVELOPMENT_TEAM\s*=\s*"?0000000000"?;',
        'DEVELOPMENT_TEAM = "";',
        updated,
    )

    # 4. Bump IPHONEOS_DEPLOYMENT_TARGET 12.0 -> 13.0
    updated = re.sub(
        r"IPHONEOS_DEPLOYMENT_TARGET\s*=\s*12\.0;",
        "IPHONEOS_DEPLOYMENT_TARGET = 13.0;",
        updated,
    )

    # 5. Remove empty PROVISIONING_PROFILE and deprecated VALID_ARCHS lines
    updated = re.sub(
        r'^[ \t]*PROVISIONING_PROFILE\s*=\s*"";\r?\n',
        "",
        updated,
        flags=re.MULTILINE,
    )
    updated = re.sub(
        r'^[ \t]*VALID_ARCHS\s*=\s*"[^"]*";\r?\n',
        "",
        updated,
        flags=re.MULTILINE,
    )

    if updated != orig:
        with open(pbx_path, "w", encoding="utf-8") as f:
            f.write(updated)

    # Verify invariants
    assert "0000000000" not in updated, "Fake team ID 0000000000 still present in project.pbxproj"
    assert 'CODE_SIGN_STYLE = "Manual"' not in updated, "Manual code signing still present"
    assert "CODE_SIGN_STYLE = Automatic;" in updated, "Automatic code signing missing"
    assert "Apple Distribution" not in updated, "Apple Distribution identity still present"
    assert "IPHONEOS_DEPLOYMENT_TARGET = 12.0" not in updated, "iOS 12.0 target still present"
    assert "PROVISIONING_PROFILE =" not in updated, "Empty PROVISIONING_PROFILE still present"
    assert "VALID_ARCHS =" not in updated, "Deprecated VALID_ARCHS still present"

    return target_id, (updated != orig)


def fix_moltenvk_plist(ios_dir: str) -> tuple[list[str], list[str]]:
    mvk_dir = os.path.join(ios_dir, "MoltenVK.xcframework")
    plist_path = os.path.join(mvk_dir, "Info.plist")
    if not os.path.isfile(plist_path):
        raise FileNotFoundError(f"Missing {plist_path}")

    with open(plist_path, "rb") as f:
        pl = plistlib.load(f)

    kept = []
    removed = []
    for lib in pl.get("AvailableLibraries", []):
        lib_id = lib.get("LibraryIdentifier", "")
        if lib_id and os.path.isdir(os.path.join(mvk_dir, lib_id)):
            kept.append(lib)
        else:
            removed.append(lib_id)

    pl["AvailableLibraries"] = kept
    with open(plist_path, "wb") as f:
        plistlib.dump(pl, f, sort_keys=True)

    kept_ids = [lib["LibraryIdentifier"] for lib in kept]
    assert kept_ids, "No valid MoltenVK slices remained!"
    return kept_ids, removed


def fix_app_info_plist(ios_dir: str) -> dict:
    plists = [
        p
        for p in sorted(glob.glob(os.path.join(ios_dir, "**", "*-Info.plist"), recursive=True))
        if "xcframework" not in p
    ]
    if not plists:
        raise FileNotFoundError(f"Could not find app *-Info.plist under {ios_dir}")
    plist_path = plists[0]

    with open(plist_path, "rb") as f:
        pl = plistlib.load(f)

    # 1. Replace overly restrictive iphone-performance-gaming-tier with arm64 and ensure arm64 present
    caps = pl.get("UIRequiredDeviceCapabilities")
    if isinstance(caps, list):
        new_caps = ["arm64" if c == "iphone-performance-gaming-tier" else c for c in caps]
        if "arm64" not in new_caps:
            new_caps.append("arm64")
        # Deduplicate preserving order
        pl["UIRequiredDeviceCapabilities"] = list(dict.fromkeys(new_caps))
    else:
        pl["UIRequiredDeviceCapabilities"] = ["arm64"]

    # 2. Remove empty NS*UsageDescription keys (camera, photo library, microphone, etc.)
    removed_usage_keys = []
    for key in list(pl.keys()):
        if key.startswith("NS") and key.endswith("UsageDescription"):
            val = pl.get(key)
            if isinstance(val, str) and val.strip() == "":
                del pl[key]
                removed_usage_keys.append(key)

    # 3. Ensure ProMotion 120Hz support on iPhone 16
    pl["CADisableMinimumFrameDurationOnPhone"] = True

    with open(plist_path, "wb") as f:
        plistlib.dump(pl, f, sort_keys=True)

    # Verify
    assert "iphone-performance-gaming-tier" not in pl["UIRequiredDeviceCapabilities"]
    assert "arm64" in pl["UIRequiredDeviceCapabilities"]
    assert pl.get("CADisableMinimumFrameDurationOnPhone") is True
    for key in ("NSCameraUsageDescription", "NSPhotoLibraryUsageDescription", "NSMicrophoneUsageDescription"):
        assert key not in pl, f"Empty usage key still present: {key}"

    return {
        "plist_path": plist_path,
        "capabilities": pl["UIRequiredDeviceCapabilities"],
        "removed_usage_keys": removed_usage_keys,
    }


def clean_xcuserdata(xcodeproj_dir: str) -> list[str]:
    removed = []
    for rel in (
        os.path.join("project.xcworkspace", "xcuserdata"),
        "xcuserdata",
    ):
        path = os.path.join(xcodeproj_dir, rel)
        if os.path.exists(path):
            shutil.rmtree(path)
            removed.append(path)
    return removed


def rebuild_zip(ios_dir: str, zip_path: str) -> int:
    ios_dir = os.path.abspath(ios_dir)
    parent = os.path.dirname(ios_dir)
    if os.path.exists(zip_path):
        os.remove(zip_path)
    count = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for root, dirs, files in os.walk(ios_dir):
            dirs.sort()
            files.sort()
            # Skip any macOS junk or xcuserdata
            dirs[:] = [d for d in dirs if d != "xcuserdata" and d != "__MACOSX"]
            for fn in files:
                if fn == ".DS_Store":
                    continue
                full = os.path.join(root, fn)
                arc = os.path.relpath(full, parent)
                zf.write(full, arc)
                count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Fix Godot 4.3 exported iOS Xcode project.")
    parser.add_argument("ios_dir", help="Path to exported iOS Xcode directory")
    parser.add_argument("--zip", dest="zip_path", default="", help="Optional output .zip path to rebuild")
    args = parser.parse_args()

    ios_dir = os.path.abspath(args.ios_dir)
    xcodeproj_dir = find_single(os.path.join(ios_dir, "*.xcodeproj"), ".xcodeproj")

    ws_changed = fix_xcworkspacedata(xcodeproj_dir)
    target_id, pbx_changed = fix_pbxproj(xcodeproj_dir)
    bp_count = fix_xcscheme(xcodeproj_dir, target_id)
    kept_slices, removed_slices = fix_moltenvk_plist(ios_dir)
    info_res = fix_app_info_plist(ios_dir)
    cleaned_ud = clean_xcuserdata(xcodeproj_dir)

    print(f"[IOS_XCODE_FIX] xcodeproj={os.path.basename(xcodeproj_dir)}")
    print(f"  1. contents.xcworkspacedata: self: normalized (changed={ws_changed})")
    print(f"  2. project.pbxproj: target_id={target_id} Automatic signing + iOS 13.0 (changed={pbx_changed})")
    print(f"  3. xcscheme: synced {bp_count} BlueprintIdentifiers -> {target_id}, Debug launch/test/analyze")
    print(f"  4. MoltenVK.xcframework: kept={kept_slices}, removed={removed_slices}")
    print(
        f"  5. App Info.plist: caps={info_res['capabilities']}, "
        f"removed_usage={info_res['removed_usage_keys']}, ProMotion=True"
    )
    print(f"  6. xcuserdata cleaned: {len(cleaned_ud)} dirs")

    if args.zip_path:
        zip_path = os.path.abspath(args.zip_path)
        nfiles = rebuild_zip(ios_dir, zip_path)
        mb = os.path.getsize(zip_path) / (1024 * 1024)
        print(f"  7. Rebuilt zip: {zip_path} ({mb:.2f} MB, {nfiles} files)")

    print("[IOS_XCODE_FIX] PASS=true")
    return 0


if __name__ == "__main__":
    sys.exit(main())
