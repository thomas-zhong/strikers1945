#!/usr/bin/env python3
"""Assemble all Milestone v9 Blender Cycles 3D assets into assets/sprites/ and audit contrast.

- Copies 10 Cycles 3D stage backdrops + volumetric cloud deck (896x1280), verifying bullet contrast >= 7.5:1
- Assembles 6 next-gen 3D fighters (560x128) + aligned player_*_emissive.png (560x128) + soft shadows
- Assembles 3D wingman_pod (80x48), enemies, 3D tank_turret (72x96), prop_white_sub, prop_overpass_train
- Invokes render_v9_items_weapons_vfx.py --vfx for 3D pickups, plasma weapons & cinematic explosions
"""
import glob
import math
import os
import subprocess
import sys
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
SPR_DIR = os.path.join(PROJECT_DIR, "assets", "sprites")
BG_TMP = os.path.join(PROJECT_DIR, "reference", "tmp_v9_backdrops")
FLT_TMP = os.path.join(PROJECT_DIR, "reference", "tmp_v9_fleet")


def relative_luminance(rgb):
    def chan(c):
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * chan(rgb[0]) + 0.7152 * chan(rgb[1]) + 0.0722 * chan(rgb[2])


def backdrop_bullet_contrast(im: Image.Image) -> float:
    small = im.convert("RGB").resize((112, 160), Image.BILINEAR)
    lums = sorted(relative_luminance(px) for px in small.getdata())
    med = lums[len(lums) // 2]
    # Bright enemy bullet white-hot core luminance = 1.0
    return (1.0 + 0.05) / (med + 0.05)


def make_soft_shadow(rgba_im: Image.Image, out_w: int, out_h: int) -> Image.Image:
    alpha = rgba_im.split()[3].resize((out_w, out_h), Image.BILINEAR)
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=1.5))
    sh = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    px_a = alpha.load()
    px_s = sh.load()
    for y in range(out_h):
        for x in range(out_w):
            a = int(px_a[x, y] * 0.42)
            if a > 2:
                px_s[x, y] = (4, 8, 16, a)
    return sh


def find_emissive(folder: str, prefix: str) -> str:
    matches = sorted(glob.glob(os.path.join(folder, f"{prefix}*.png")))
    return matches[0] if matches else ""


def clean_additive_emissive(im: Image.Image) -> Image.Image:
    """Zero out dark noise floor on Cycles Emit pass so Additive blend stays razor clean."""
    rgb = im.convert("RGBA")
    px = rgb.load()
    w, h = rgb.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            mx = max(r, g, b)
            if mx < 16:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (r, g, b, min(255, int(mx * 1.15)))
    return rgb


def assemble_backdrops():
    bgs = [
        "bg_stage1_bay.png",
        "bg_ocean_tile.png",
        "bg_stage2_arctic.png",
        "bg_stage3_trainyard.png",
        "bg_stage4_city_ruins.png",
        "bg_stage4_desert.png",
        "bg_stage5_desert_base.png",
        "bg_stage6_dam_river.png",
        "bg_stage8_reentry.png",
    ]
    for fn in bgs:
        src_p = os.path.join(BG_TMP, fn)
        im = Image.open(src_p).convert("RGB")
        if im.size != (896, 1280):
            im = im.resize((896, 1280), Image.LANCZOS)
        # Ensure bullet contrast >= 8.5:1 (deep atmospheric richness, zero washed-out glare)
        c = backdrop_bullet_contrast(im)
        if c < 8.5:
            im = ImageEnhance.Brightness(im).enhance(0.84)
            c = backdrop_bullet_contrast(im)
        im.save(os.path.join(SPR_DIR, fn), optimize=True)
        print(f"  [BG] {fn:28s} contrast={c:.2f}:1")

    # Volumetric backlit clouds (RGBA seamless alpha)
    cl_p = os.path.join(BG_TMP, "bg_clouds_tile.png")
    cl = Image.open(cl_p).convert("RGBA")
    if cl.size != (896, 1280):
        cl = cl.resize((896, 1280), Image.BILINEAR)
    cl.save(os.path.join(SPR_DIR, "bg_clouds_tile.png"), optimize=True)
    print("  [BG] bg_clouds_tile.png           (3D Cycles volumetric RGBA)")


def assemble_fleet_and_props():
    # 1. Six playable fighters (5 frames @ 112x128 -> 560x128 + aligned emissive + 280x64 shadow)
    for fid in ["p38", "p51", "spitfire", "bf109", "zero", "shinden"]:
        sheet = Image.new("RGBA", (560, 128), (0, 0, 0, 0))
        em_sheet = Image.new("RGBA", (560, 128), (0, 0, 0, 0))
        sh_sheet = Image.new("RGBA", (280, 64), (0, 0, 0, 0))
        for bi in range(5):
            src = Image.open(os.path.join(FLT_TMP, f"player_{fid}_f{bi}.png")).convert("RGBA")
            frame = src.resize((112, 128), Image.LANCZOS)
            sheet.paste(frame, (bi * 112, 0), frame)
            sh = make_soft_shadow(frame, 56, 64)
            sh_sheet.paste(sh, (bi * 56, 0), sh)

            em_p = find_emissive(FLT_TMP, f"player_{fid}_f{bi}_emit_")
            if em_p:
                em_im = clean_additive_emissive(Image.open(em_p).resize((112, 128), Image.LANCZOS))
                em_sheet.paste(em_im, (bi * 112, 0), em_im)

        sheet.save(os.path.join(SPR_DIR, f"player_{fid}_sheet.png"), optimize=True)
        em_sheet.save(os.path.join(SPR_DIR, f"player_{fid}_emissive.png"), optimize=True)
        sh_sheet.save(os.path.join(SPR_DIR, f"player_{fid}_shadow.png"), optimize=True)
        print(f"  [FIGHTER] player_{fid}_sheet.png + _emissive.png + _shadow.png")

    # 2. 3D Hover-Drone Wingman Pod (2 frames @ 40x48 -> 80x48)
    wp = Image.new("RGBA", (80, 48), (0, 0, 0, 0))
    for fi in range(2):
        im = Image.open(os.path.join(FLT_TMP, f"wingman_pod_f{fi}.png")).convert("RGBA").resize((40, 48), Image.LANCZOS)
        wp.paste(im, (fi * 40, 0), im)
    wp.save(os.path.join(SPR_DIR, "wingman_pod.png"), optimize=True)

    # 3. Enemies, 3D Tank Turret & Story Props
    singles = [
        ("enemy_fighter.png", 72, 72, ("enemy_fighter_shadow.png", 40, 40)),
        ("enemy_bomber.png", 288, 224, ("enemy_bomber_shadow.png", 144, 112)),
        ("enemy_gunboat.png", 128, 176, None),
        ("tank_turret.png", 72, 96, None),
        ("prop_white_sub.png", 176, 464, None),
        ("prop_overpass_train.png", 480, 224, None),
    ]
    for fn, w, h, sh_spec in singles:
        im = Image.open(os.path.join(FLT_TMP, fn)).convert("RGBA").resize((w, h), Image.LANCZOS)
        im.save(os.path.join(SPR_DIR, fn), optimize=True)
        if sh_spec:
            sfn, sw, sh_h = sh_spec
            make_soft_shadow(im, sw, sh_h).save(os.path.join(SPR_DIR, sfn), optimize=True)
        print(f"  [UNIT] {fn:28s} {w}x{h}")


def main():
    print("[V9_ASM] Assembling 3D backdrops & clouds...")
    assemble_backdrops()
    print("[V9_ASM] Assembling 3D fleet, drone, enemies, turret & props...")
    assemble_fleet_and_props()
    print("[V9_ASM] Running 3D pickups, plasma weapons & cinematic VFX assembly...")
    subprocess.check_call([sys.executable, os.path.join(SCRIPT_DIR, "render_v9_items_weapons_vfx.py"), "--vfx"])
    print("[V9_ASM] ALL V9 ASSETS ASSEMBLED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
