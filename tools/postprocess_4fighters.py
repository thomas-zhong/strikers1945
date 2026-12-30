#!/usr/bin/env python3
"""Post-process 4 new Blender ORTHO fighters into crisp 28x32 arcade pixel art + shadows + 4 distinct weapon sprites."""
import os
from PIL import Image, ImageDraw

TMP_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_4fighters"
SPRITE_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/sprites"
COMPARE_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/compare"
os.makedirs(SPRITE_DIR, exist_ok=True)
os.makedirs(COMPARE_DIR, exist_ok=True)

TARGET_W, TARGET_H = 28, 32
SHADOW_W, SHADOW_H = 14, 16

PALETTES = {
    "spitfire": [
        (20, 28, 34), (44, 62, 46), (68, 96, 62), (98, 126, 86),
        (74, 88, 96), (112, 128, 136), (154, 174, 164), (192, 214, 198),
        (28, 64, 172), (62, 114, 224), (196, 40, 36), (236, 198, 48),
        (36, 152, 214), (138, 226, 255),
    ],
    "bf109": [
        (18, 22, 28), (44, 52, 56), (76, 86, 90), (116, 128, 134),
        (158, 170, 176), (222, 230, 236), (196, 146, 20), (248, 204, 42),
        (254, 234, 120), (42, 148, 214), (144, 228, 255),
    ],
    "zero": [
        (16, 26, 24), (24, 58, 38), (40, 92, 56), (62, 128, 78),
        (94, 162, 108), (224, 234, 232), (168, 24, 24), (236, 44, 40),
        (246, 200, 44), (36, 156, 218), (148, 232, 255),
    ],
    "shinden": [
        (16, 26, 30), (22, 56, 56), (36, 94, 86), (56, 136, 120),
        (96, 168, 156), (154, 184, 192), (218, 232, 238), (176, 28, 28),
        (242, 52, 46), (248, 202, 46), (42, 172, 230), (164, 240, 255),
    ],
}


def nearest_color(rgb, pal):
    r, g, b = rgb
    best_c, best_d = pal[0], 1e9
    for pr, pg, pb in pal:
        d = 2 * (r - pr) ** 2 + 4 * (g - pg) ** 2 + 3 * (b - pb) ** 2
        if d < best_d:
            best_d, best_c = d, (pr, pg, pb)
    return best_c


def pixelize_frame(path, pal):
    raw = Image.open(path).convert("RGBA")
    small = raw.resize((TARGET_W, TARGET_H), Image.Resampling.BOX)
    spx = small.load()
    out = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    opx = out.load()
    mask = [[False] * TARGET_W for _ in range(TARGET_H)]
    for y in range(TARGET_H):
        for x in range(TARGET_W):
            r, g, b, a = spx[x, y]
            if a >= 90:
                if a < 240:
                    f = min(1.32, 255.0 / max(a, 120))
                    r, g, b = min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f))
                qr, qg, qb = nearest_color((r, g, b), pal)
                opx[x, y] = (qr, qg, qb, 255)
                mask[y][x] = True

    oc = (*pal[0], 255)
    for y in range(TARGET_H):
        for x in range(TARGET_W):
            if mask[y][x]:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < TARGET_W and 0 <= ny < TARGET_H and mask[ny][nx]:
                    opx[x, y] = oc
                    break

    shad_small = raw.resize((SHADOW_W, SHADOW_H), Image.Resampling.BOX)
    sh = Image.new("RGBA", (SHADOW_W, SHADOW_H), (0, 0, 0, 0))
    shpx, srcpx = sh.load(), shad_small.load()
    for y in range(SHADOW_H):
        for x in range(SHADOW_W):
            if srcpx[x, y][3] >= 90:
                shpx[x, y] = (0, 0, 0, 255)
    return out, sh


for name, pal in PALETTES.items():
    sheet = Image.new("RGBA", (TARGET_W * 5, TARGET_H), (0, 0, 0, 0))
    shad = Image.new("RGBA", (SHADOW_W * 5, SHADOW_H), (0, 0, 0, 0))
    for i in range(5):
        fr, sh = pixelize_frame(os.path.join(TMP_DIR, f"{name}_bank_{i}.png"), pal)
        sheet.paste(fr, (i * TARGET_W, 0))
        shad.paste(sh, (i * SHADOW_W, 0))
    sheet.save(os.path.join(SPRITE_DIR, f"player_{name}_sheet.png"))
    shad.save(os.path.join(SPRITE_DIR, f"player_{name}_shadow.png"))
    print(f"Saved player_{name}_sheet.png + shadow")


# Also generate 4 crisp pixel weapon sprites for differentiated missiles/sub-weapons!
def make_weapon_sprites():
    # 1. Homing Missile (P-38): 6x12 bright cyan-white sleek seeker missile
    im = Image.new("RGBA", (6, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 0, 3, 2], fill=(240, 255, 255, 255))
    d.rectangle([1, 2, 4, 8], fill=(60, 200, 255, 255))
    d.rectangle([2, 3, 3, 8], fill=(220, 250, 255, 255))
    d.rectangle([0, 7, 5, 9], fill=(28, 110, 210, 255))
    d.rectangle([2, 9, 3, 11], fill=(255, 190, 60, 255))
    im.save(os.path.join(SPRITE_DIR, "bullet_homing_missile.png"))

    # 2. Thermal/Napalm Missile (Spitfire): 7x12 glowing emerald-gold incendiary dart
    im = Image.new("RGBA", (7, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([3, 0, 3, 1], fill=(255, 255, 210, 255))
    d.rectangle([2, 1, 4, 8], fill=(255, 130, 30, 255))
    d.rectangle([3, 2, 3, 7], fill=(255, 245, 150, 255))
    d.rectangle([1, 6, 5, 8], fill=(210, 50, 20, 255))
    d.rectangle([2, 9, 4, 11], fill=(255, 210, 70, 255))
    im.save(os.path.join(SPRITE_DIR, "bullet_napalm_missile.png"))

    # 3. Short-Range High-Damage Mini-Bomb (A6M Zero): 8x10 stubby emerald/white-core plasma shell
    im = Image.new("RGBA", (8, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([1, 0, 6, 8], fill=(32, 210, 110, 255))
    d.ellipse([2, 1, 5, 6], fill=(220, 255, 230, 255))
    d.rectangle([2, 8, 5, 9], fill=(16, 130, 70, 255))
    im.save(os.path.join(SPRITE_DIR, "bullet_zero_bomb.png"))

    # 4. Heavy Large Straight Rocket (J7W Shinden): 8x14 big violet-white armor-piercing rocket
    im = Image.new("RGBA", (8, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([3, 0, 4, 2], fill=(255, 245, 255, 255))
    d.rectangle([2, 2, 5, 10], fill=(165, 95, 255, 255))
    d.rectangle([3, 2, 4, 9], fill=(242, 232, 255, 255))
    d.rectangle([0, 8, 7, 11], fill=(95, 45, 195, 255))
    d.rectangle([2, 11, 5, 13], fill=(255, 175, 55, 255))
    im.save(os.path.join(SPRITE_DIR, "bullet_heavy_rocket.png"))


make_weapon_sprites()

# Build 6-fighter comparison sheet (neutral frame 2 @ 6x NEAREST)
fighters = ["p38", "p51", "spitfire", "bf109", "zero", "shinden"]
cell_w, cell_h = 28 * 6, 32 * 6
pad, hdr = 16, 28
prev = Image.new("RGB", (pad + 6 * (cell_w + pad), hdr + cell_h + pad), (10, 26, 46))
dr = ImageDraw.Draw(prev)
for idx, fid in enumerate(fighters):
    sh = Image.open(os.path.join(SPRITE_DIR, f"player_{fid}_sheet.png")).convert("RGBA")
    fr = sh.crop((2 * 28, 0, 3 * 28, 32)).resize((cell_w, cell_h), Image.Resampling.NEAREST)
    x = pad + idx * (cell_w + pad)
    dr.text((x + 42, 8), fid.upper(), fill=(248, 236, 160))
    prev.paste(fr, (x, hdr), fr)
prev_path = os.path.join(COMPARE_DIR, "all_6_fighters_preview.png")
prev.save(prev_path)
print("Saved 6-fighter preview:", prev_path)
