#!/usr/bin/env python3
"""Optimize Godot 4.3 .import settings for 4x HD mobile performance (ETC2/ASTC VRAM + Mipmaps + MSDF Font)."""
import glob
import os
import re

ROOT = "/home/thomas/Workspaces/helloworld/strikers1945-godot"
SPRITES = os.path.join(ROOT, "assets/sprites")

# Large textures get VRAM compression (ETC2 on Android, ASTC on iOS) + Mipmaps for 60-120 FPS mobile bandwidth!
VRAM_PREFIXES = ("bg_", "boss", "vfx_", "explosion_", "prop_", "title_logo_")

vram_cnt = 0
lossless_cnt = 0

for imp_path in sorted(glob.glob(os.path.join(SPRITES, "*.png.import"))):
    base = os.path.basename(imp_path).replace(".import", "")
    use_vram = (base.startswith(VRAM_PREFIXES) or base.endswith("_emissive.png")) and "turret" not in base and "muzzle" not in base
    with open(imp_path, "r", encoding="utf-8") as f:
        text = f.read()

    if use_vram:
        text = re.sub(r"^compress/mode=\d+", "compress/mode=2", text, flags=re.MULTILINE)
        text = re.sub(r"^compress/high_quality=(true|false)", "compress/high_quality=true", text, flags=re.MULTILINE)
        text = re.sub(r"^mipmaps/generate=(true|false)", "mipmaps/generate=true", text, flags=re.MULTILINE)
        vram_cnt += 1
    else:
        text = re.sub(r"^compress/mode=\d+", "compress/mode=0", text, flags=re.MULTILINE)
        text = re.sub(r"^mipmaps/generate=(true|false)", "mipmaps/generate=false", text, flags=re.MULTILINE)
        lossless_cnt += 1

    with open(imp_path, "w", encoding="utf-8") as f:
        f.write(text)

# Configure MSDF on hud_bold.ttf.import if present
font_imp = os.path.join(ROOT, "assets/fonts/hud_bold.ttf.import")
if os.path.exists(font_imp):
    with open(font_imp, "r", encoding="utf-8") as f:
        ft = f.read()
    ft = re.sub(r"^multichannel_signed_distance_field=(true|false)", "multichannel_signed_distance_field=true", ft, flags=re.MULTILINE)
    ft = re.sub(r"^msdf_pixel_range=\d+", "msdf_pixel_range=8", ft, flags=re.MULTILINE)
    ft = re.sub(r"^msdf_size=\d+", "msdf_size=48", ft, flags=re.MULTILINE)
    with open(font_imp, "w", encoding="utf-8") as f:
        f.write(ft)
    print("Configured MSDF on assets/fonts/hud_bold.ttf.import")

# Configure crisp dynamic vector rasterization (NOT full-CJK MSDF!) on hud_cjk.ttf.import
cjk_imp = os.path.join(ROOT, "assets/fonts/hud_cjk.ttf.import")
if os.path.exists(cjk_imp):
    with open(cjk_imp, "r", encoding="utf-8") as f:
        ft = f.read()
    ft = re.sub(r"^multichannel_signed_distance_field=(true|false)", "multichannel_signed_distance_field=false", ft, flags=re.MULTILINE)
    ft = re.sub(r"^oversampling=[\d.]+", "oversampling=4.0", ft, flags=re.MULTILINE)
    with open(cjk_imp, "w", encoding="utf-8") as f:
        f.write(ft)
    print("Configured 4x oversampled dynamic CJK rasterization on assets/fonts/hud_cjk.ttf.import")

print(f"Updated .import files: {vram_cnt} VRAM (ETC2/ASTC + mipmaps), {lossless_cnt} Lossless crisp UI/bullets.")
