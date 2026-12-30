#!/usr/bin/env python3
"""Post-process Stages 1-2/1-3/1-4 2-form Bosses + rotatable Tank Chassis/Turret with clean sub-palettes."""
import os
from PIL import Image, ImageDraw

TMP_DIR = "strikers1945-godot/reference/tmp_bosses_v2"
SPRITE_DIR = "strikers1945-godot/assets/sprites"
COMPARE_DIR = "strikers1945-godot/reference/compare"
os.makedirs(SPRITE_DIR, exist_ok=True)

PAL_ARCTIC = [
    (18, 24, 32), (38, 48, 60), (72, 88, 106), (114, 134, 154), (168, 186, 204), (222, 236, 246),
    (28, 64, 124), (48, 108, 192), (76, 154, 236),
    (28, 146, 196), (82, 224, 255), (226, 252, 255),
    (184, 124, 20), (246, 194, 46), (255, 132, 36), (255, 224, 128),
]

PAL_TRAIN = [
    (18, 22, 28), (38, 44, 52), (76, 84, 94), (122, 132, 144), (172, 182, 192), (222, 230, 238),
    (68, 52, 30), (112, 86, 44), (164, 122, 46), (218, 166, 52), (250, 212, 88),
    (142, 28, 22), (226, 56, 36), (255, 128, 44), (255, 236, 148),
]

PAL_DESERT = [
    (18, 24, 28), (36, 44, 38), (64, 78, 56), (96, 112, 82), (138, 152, 118),
    (74, 86, 94), (124, 138, 146), (178, 192, 200), (226, 236, 242),
    (132, 24, 20), (214, 46, 34), (186, 132, 22), (246, 198, 48),
    (44, 186, 240), (212, 248, 255), (255, 242, 176),
]

def nearest(rgb, pal):
    r, g, b = rgb
    best_c, best_d = pal[0], 1e9
    for pr, pg, pb in pal:
        d = 2*(r-pr)**2 + 4*(g-pg)**2 + 3*(b-pb)**2
        if d < best_d:
            best_d, best_c = d, (pr, pg, pb)
    return best_c

def pixelize(in_name, out_name, w, h, pal, make_shad=None):
    raw = Image.open(os.path.join(TMP_DIR, in_name)).convert("RGBA")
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
    oc = (pal[0][0], pal[0][1], pal[0][2], 255)
    for y in range(h):
        for x in range(w):
            if mask[y][x]: continue
            for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
                nx, ny = x+dx, y+dy
                if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                    opx[x, y] = oc
                    break
    out.save(os.path.join(SPRITE_DIR, out_name))
    if make_shad:
        sh_name, sw, sh = make_shad
        sm_s = raw.resize((sw, sh), Image.Resampling.BOX)
        sh_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sp2, dp2 = sm_s.load(), sh_im.load()
        for y in range(sh):
            for x in range(sw):
                if sp2[x, y][3] >= 90:
                    dp2[x, y] = (0, 0, 0, 255)
        sh_im.save(os.path.join(SPRITE_DIR, sh_name))
    xs = [x for y in range(h) for x in range(w) if opx[x, y][3] > 0]
    ys = [y for y in range(h) for x in range(w) if opx[x, y][3] > 0]
    bw, bh = max(xs)-min(xs)+1, max(ys)-min(ys)+1
    print(f"{out_name:22s}: {bw}x{bh} ({bw/224*100:.1f}%W)")
    return out

b21 = pixelize("boss2_form1.png", "boss2_form1.png", 168, 116, PAL_ARCTIC, ("boss2_form1_shadow.png", 84, 58))
b22 = pixelize("boss2_form2.png", "boss2_form2.png", 136, 104, PAL_ARCTIC, ("boss2_form2_shadow.png", 68, 52))
b31 = pixelize("boss3_form1.png", "boss3_form1.png", 168, 112, PAL_TRAIN,  ("boss3_form1_shadow.png", 84, 56))
b32 = pixelize("boss3_form2.png", "boss3_form2.png", 136, 104, PAL_TRAIN,  ("boss3_form2_shadow.png", 68, 52))
b41 = pixelize("boss4_form1.png", "boss4_form1.png", 168, 120, PAL_DESERT, ("boss4_form1_shadow.png", 84, 60))
b42 = pixelize("boss4_form2.png", "boss4_form2.png", 140, 108, PAL_DESERT, ("boss4_form2_shadow.png", 70, 54))
tkb = pixelize("tank_body.png",   "tank_body.png",    28,  32, PAL_DESERT)
tkt = pixelize("tank_turret.png", "tank_turret.png",  18,  24, PAL_DESERT)

# Build combined 2x preview of all 3 new 2-form Bosses + rotatable Tank
prev = Image.new("RGB", (980, 560), (12, 22, 34))
dr = ImageDraw.Draw(prev)
dr.text((12, 8), "V2 CAMPAIGN BOSSES (2x NEAREST): S1-2 Carrier->Mech | S1-3 Rail->Gold Mech | S1-4 SuperTank->TwinRotor | Tank", fill=(255, 225, 110))
rows = [
    (b21, b22, 34,  "1-2 Arctic"),
    (b31, b32, 286, "1-3 Trainyard"),
]
for f1, f2, y0, _ in rows:
    z1 = f1.resize((f1.width*2, f1.height*2), Image.Resampling.NEAREST)
    z2 = f2.resize((f2.width*2, f2.height*2), Image.Resampling.NEAREST)
    prev.paste(z1, (14, y0), z1)
    prev.paste(z2, (366, y0 + 10), z2)
z41 = b41.resize((b41.width*2, b41.height*2), Image.Resampling.NEAREST)
z42 = b42.resize((b42.width*2, b42.height*2), Image.Resampling.NEAREST)
prev.paste(z41, (648, 34), z41)
prev.paste(z42, (664, 290), z42)
ztb = tkb.resize((tkb.width*3, tkb.height*3), Image.Resampling.NEAREST)
ztt = tkt.resize((tkt.width*3, tkt.height*3), Image.Resampling.NEAREST)
prev.paste(ztb, (520, 440), ztb)
prev.paste(ztt, (535, 444), ztt)
prev.save(os.path.join(COMPARE_DIR, "v2_bosses_and_tank_preview.png"))
print("Saved v2_bosses_and_tank_preview.png")
