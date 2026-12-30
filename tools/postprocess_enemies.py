#!/usr/bin/env python3
"""Post-process Blender enemy & P-38 renders into unified pixel-art sprites + shadows."""
import os
from PIL import Image

TMP_DIR = "strikers1945-godot/reference/tmp_units"
SPRITE_DIR = "strikers1945-godot/assets/sprites"
os.makedirs(SPRITE_DIR, exist_ok=True)

# Unified 20-color military palette (shared steel/olive/red/yellow/blue tones with P-51)
PALETTE = [
    (20, 26, 32),     # dark steel outline
    (40, 48, 56),     # dark metal shadow
    (74, 86, 98),     # mid-dark steel
    (116, 132, 146),  # mid alloy
    (164, 180, 194),  # bright alloy
    (216, 228, 238),  # specular alloy
    (36, 48, 36),     # dark olive shadow
    (62, 80, 56),     # mid military olive
    (94, 114, 84),    # lit olive
    (132, 146, 118),  # olive highlight
    (112, 100, 80),   # deck tan shadow
    (152, 136, 108),  # deck tan lit
    (184, 130, 20),   # yellow dark
    (244, 196, 44),   # yellow bright
    (148, 28, 24),    # red dark
    (226, 54, 42),    # red bright
    (32, 86, 168),    # cobalt blue dark
    (66, 136, 236),   # cobalt blue bright
    (56, 186, 244),   # cyan canopy
    (240, 118, 42),   # warm orange canopy
]

def nearest(rgb):
    r, g, b = rgb
    best_c, best_d = PALETTE[0], 1e9
    for pr, pg, pb in PALETTE:
        d = 2*(r-pr)**2 + 4*(g-pg)**2 + 3*(b-pb)**2
        if d < best_d:
            best_d, best_c = d, (pr, pg, pb)
    return best_c

def pixelize(in_path, w, h, add_outline=True):
    raw = Image.open(in_path).convert("RGBA")
    sm = raw.resize((w, h), Image.Resampling.BOX)
    spx = sm.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b, a = spx[x, y]
            if a >= 90:
                if a < 235:
                    f = min(1.35, 255.0 / max(a, 120))
                    r, g, b = min(255, int(r*f)), min(255, int(g*f)), min(255, int(b*f))
                qr, qg, qb = nearest((r, g, b))
                opx[x, y] = (qr, qg, qb, 255)
                mask[y][x] = True
    if add_outline:
        oc = (PALETTE[0][0], PALETTE[0][1], PALETTE[0][2], 255)
        for y in range(h):
            for x in range(w):
                if mask[y][x]: continue
                for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                        opx[x, y] = oc
                        break
    return out, raw

def make_shadow(raw, sw, sh):
    sm = raw.resize((sw, sh), Image.Resampling.BOX)
    sh_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    spx, dpx = sm.load(), sh_im.load()
    for y in range(sh):
        for x in range(sw):
            if spx[x, y][3] >= 90:
                dpx[x, y] = (0, 0, 0, 255)
    return sh_im

# 1. Small enemy fighter (18x18 + 10x10 shadow)
ef, ef_raw = pixelize(os.path.join(TMP_DIR, "enemy_fighter.png"), 18, 18)
ef.save(os.path.join(SPRITE_DIR, "enemy_fighter.png"))
make_shadow(ef_raw, 10, 10).save(os.path.join(SPRITE_DIR, "enemy_fighter_shadow.png"))

# 2. Heavy bomber (72x56 + 36x28 shadow)
eb, eb_raw = pixelize(os.path.join(TMP_DIR, "enemy_bomber.png"), 72, 56)
eb.save(os.path.join(SPRITE_DIR, "enemy_bomber.png"))
make_shadow(eb_raw, 36, 28).save(os.path.join(SPRITE_DIR, "enemy_bomber_shadow.png"))

# 3. Naval gunboat (32x44 + subtle white water wake around bow/stern)
eg, _ = pixelize(os.path.join(TMP_DIR, "enemy_gunboat.png"), 32, 44)
eg.save(os.path.join(SPRITE_DIR, "enemy_gunboat.png"))

# 4. P-38 Lightning 5 banking frames (140x32 + 70x16 shadow)
p38_sheet = Image.new("RGBA", (28 * 5, 32), (0, 0, 0, 0))
p38_shad = Image.new("RGBA", (14 * 5, 16), (0, 0, 0, 0))
for i in range(5):
    fr, raw = pixelize(os.path.join(TMP_DIR, f"p38_bank_{i}.png"), 28, 32)
    p38_sheet.paste(fr, (i * 28, 0))
    p38_shad.paste(make_shadow(raw, 14, 16), (i * 14, 0))
p38_sheet.save(os.path.join(SPRITE_DIR, "player_p38_sheet.png"))
p38_shad.save(os.path.join(SPRITE_DIR, "player_p38_shadow.png"))

print("Post-processed enemy_fighter (18x18), enemy_bomber (72x56), enemy_gunboat (32x44), player_p38_sheet (140x32)")
