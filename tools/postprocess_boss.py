#!/usr/bin/env python3
"""Post-process Boss 1 Form 1 (168x120), Turret (36x36), and Form 2 Mecha (136x104) + shadows."""
import os
from PIL import Image, ImageDraw

TMP_DIR = "strikers1945-godot/reference/tmp_boss"
SPRITE_DIR = "strikers1945-godot/assets/sprites"
COMPARE_DIR = "strikers1945-godot/reference/compare"
os.makedirs(SPRITE_DIR, exist_ok=True)

PALETTE = [
    (18, 24, 30),     # outline dark steel
    (38, 46, 54),     # dark steel
    (74, 86, 98),     # mid-dark steel
    (118, 134, 148),  # mid alloy
    (168, 184, 198),  # bright alloy
    (220, 232, 242),  # specular alloy
    (36, 46, 34),     # olive dark
    (64, 78, 56),     # olive mid (#404e38)
    (94, 108, 78),    # olive lit (#5e6c4e ~ art-spec #5e654d)
    (132, 144, 114),  # olive highlight
    (112, 22, 18),    # crimson dark
    (176, 34, 26),    # crimson mid
    (232, 62, 44),    # crimson bright
    (255, 118, 48),   # orange-red glow
    (184, 130, 20),   # gold dark
    (244, 196, 44),   # gold bright
    (28, 132, 184),   # cyan core dark
    (76, 218, 255),   # cyan core bright
    (224, 252, 255),  # cyan core white
    (255, 238, 148),  # core hot yellow
]

PALETTE_MECHA = [
    (18, 24, 30),     # outline dark steel
    (38, 46, 54),     # dark steel
    (74, 86, 98),     # mid-dark steel
    (118, 134, 148),  # mid alloy
    (168, 184, 198),  # bright alloy
    (220, 232, 242),  # specular alloy
    (74, 14, 16),     # deep crimson shadow (NO olive green!)
    (124, 22, 20),    # crimson dark
    (182, 34, 26),    # crimson mid
    (234, 62, 42),    # crimson bright
    (255, 118, 54),   # crimson specular
    (184, 130, 20),   # gold dark
    (244, 196, 44),   # gold bright
    (28, 132, 184),   # cyan core dark
    (76, 218, 255),   # cyan core bright
    (224, 252, 255),  # cyan core white
]

def nearest(rgb, pal=PALETTE):
    r, g, b = rgb
    best_c, best_d = pal[0], 1e9
    for pr, pg, pb in pal:
        d = 2*(r-pr)**2 + 4*(g-pg)**2 + 3*(b-pb)**2
        if d < best_d:
            best_d, best_c = d, (pr, pg, pb)
    return best_c

def pixelize(in_path, w, h, pal=PALETTE):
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
                qr, qg, qb = nearest((r, g, b), pal)
                opx[x, y] = (qr, qg, qb, 255)
                mask[y][x] = True
    oc = (PALETTE[0][0], PALETTE[0][1], PALETTE[0][2], 255)
    for y in range(h):
        for x in range(w):
            if mask[y][x]: continue
            for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
                nx, ny = x+dx, y+dy
                if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                    opx[x, y] = oc
                    break
    xs = [x for y in range(h) for x in range(w) if opx[x, y][3] > 0]
    ys = [y for y in range(h) for x in range(w) if opx[x, y][3] > 0]
    return out, raw, (max(xs)-min(xs)+1, max(ys)-min(ys)+1)

def make_shadow(raw, sw, sh):
    sm = raw.resize((sw, sh), Image.Resampling.BOX)
    sh_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    spx, dpx = sm.load(), sh_im.load()
    for y in range(sh):
        for x in range(sw):
            if spx[x, y][3] >= 90:
                dpx[x, y] = (0, 0, 0, 255)
    return sh_im

b1, b1_raw, (w1, h1) = pixelize(os.path.join(TMP_DIR, "boss1_form1.png"), 168, 120)
b1.save(os.path.join(SPRITE_DIR, "boss1_form1.png"))
make_shadow(b1_raw, 84, 60).save(os.path.join(SPRITE_DIR, "boss1_form1_shadow.png"))

bt, _, (wt, ht) = pixelize(os.path.join(TMP_DIR, "boss1_turret.png"), 36, 36)
bt.save(os.path.join(SPRITE_DIR, "boss1_turret.png"))

b2, b2_raw, (w2, h2) = pixelize(os.path.join(TMP_DIR, "boss1_form2_mecha.png"), 136, 104, PALETTE_MECHA)
b2.save(os.path.join(SPRITE_DIR, "boss1_form2_mecha.png"))
make_shadow(b2_raw, 68, 52).save(os.path.join(SPRITE_DIR, "boss1_form2_shadow.png"))

print(f"Boss1 Form1: {w1}x{h1} ({w1/224*100:.1f}%W) | Turret: {wt}x{ht} | Form2 Mecha: {w2}x{h2} ({w2/224*100:.1f}%W)")

# Build quick 2x preview
prev = Image.new("RGB", (760, 290), (1, 35, 57))
dr = ImageDraw.Draw(prev)
dr.text((10, 8), "BOSS 1 ASSETS (2x NEAREST): Form 1 Fortress (168x120) | Turret (36x36) | Form 2 Mecha (136x104)", fill=(255, 225, 110))
b1z = b1.resize((336, 240), Image.Resampling.NEAREST)
btz = bt.resize((72, 72), Image.Resampling.NEAREST)
b2z = b2.resize((272, 208), Image.Resampling.NEAREST)
prev.paste(b1z, (12, 34), b1z)
prev.paste(btz, (366, 110), btz)
prev.paste(b2z, (462, 48), b2z)
prev.save(os.path.join(COMPARE_DIR, "boss1_assets_preview.png"))
