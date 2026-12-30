#!/usr/bin/env python3
"""Generate 3 new seamless 224x320 vertical-scrolling Stage backdrops (Stages 1-2, 1-3, 1-4)
strictly aligned to striker2.mp4 storyboards and art-spec.md bullet contrast guardrails."""
import math
import os
import statistics
from PIL import Image

OUT_DIR = "strikers1945-godot/assets/sprites"
os.makedirs(OUT_DIR, exist_ok=True)
W, H = 224, 320

def rel_lum(rgb):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126*c(rgb[0]) + 0.7152*c(rgb[1]) + 0.0722*c(rgb[2])

def contrast(c1, c2):
    l1, l2 = rel_lum(c1), rel_lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

def hash2(ix, iy, px, py, seed=0):
    ix %= px; iy %= py
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) ^ (ix * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

def vnoise(x, y, gx, gy, seed=0):
    fx, fy = (x / W) * gx, (y / H) * gy
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - ix, fy - iy
    ux, uy = tx * tx * (3.0 - 2.0 * tx), ty * ty * (3.0 - 2.0 * ty)
    a = hash2(ix, iy, gx, gy, seed) + (hash2(ix + 1, iy, gx, gy, seed) - hash2(ix, iy, gx, gy, seed)) * ux
    b = hash2(ix, iy + 1, gx, gy, seed) + (hash2(ix + 1, iy + 1, gx, gy, seed) - hash2(ix, iy + 1, gx, gy, seed)) * ux
    return a + (b - a) * uy

def audit_and_save(im, filename):
    path = os.path.join(OUT_DIR, filename)
    im.save(path)
    px = im.load()
    seam = sum(sum(abs(px[x, 0][c] - px[x, H-1][c]) for c in range(3)) for x in range(W)) / W
    data = list(im.getdata())
    med = tuple(int(statistics.median(ch)) for ch in zip(*data))
    cr = contrast((255, 250, 225), med)
    print(f"Saved {filename:28s} seam_diff={seam:4.2f} median=#{med[0]:02x}{med[1]:02x}{med[2]:02x} bullet_contrast={cr:5.2f}:1")

# =========================================================================
# STAGE 1-2: Arctic Ice Sea & Floating Icebergs (inspired by v2_02_ocean_fleet_wake.png)
# =========================================================================
def gen_stage2_arctic():
    im = Image.new("RGB", (W, H), (1, 28, 48))
    px = im.load()
    FLOES = [
        (28, 54, 24, 18, 1.0), (50, 74, 18, 16, 0.9), (18, 128, 16, 14, 0.85),
        (194, 42, 26, 20, 1.05), (174, 72, 18, 14, 0.85),
        (198, 206, 30, 26, 1.1), (172, 232, 22, 18, 0.95), (206, 256, 24, 20, 1.0),
        (36, 268, 20, 16, 0.9), (66, 290, 14, 12, 0.78),
    ]
    def ice_field(x, y):
        t = 0.0
        for cx, cy, rx, ry, wgt in FLOES:
            dy = y - cy
            if dy > H/2: dy -= H
            if dy < -H/2: dy += H
            d2 = ((x - cx)/rx)**2 + (dy/ry)**2
            if d2 < 2.6:
                t += wgt * math.exp(-d2 * 1.25)
        return t + (vnoise(x, y, 10, 14, 2) * 0.65 + vnoise(x, y, 22, 30, 3) * 0.35 - 0.5) * 0.48 - 0.54

    fld = [[ice_field(x, y) for x in range(W)] for y in range(H)]
    for y in range(H):
        for x in range(W):
            e = fld[y][x]
            if e <= -0.06:
                sw = vnoise(x, y, 8, 26, 5) * 0.6 + vnoise(x, y, 18, 60, 6) * 0.4
                dith = (((x & 1)*2 + (y & 1))/4.0 - 0.375) * 0.06
                v = sw + dith
                if v < 0.38: px[x, y] = (0, 18, 34)
                elif v < 0.66: px[x, y] = (1, 30, 50)
                elif v < 0.80: px[x, y] = (8, 44, 68)
                else: px[x, y] = (18, 62, 88)
            elif e <= 0.0:
                px[x, y] = (44, 92, 114) if ((x + y) % 2 == 0) else (16, 58, 78)
            else:
                gx = fld[y][(x+1)%W] - fld[y][(x-1)%W]
                gy = fld[(y+1)%H][x] - fld[(y-1)%H][x]
                lit = gx + gy
                # Muted arctic ice (capped well below pure white so white-core bullets pop!)
                if e < 0.14:
                    px[x, y] = (92, 118, 134) if lit >= 0 else (56, 78, 94)
                else:
                    px[x, y] = (138, 156, 168) if lit >= 0.008 else ((110, 130, 144) if lit >= -0.01 else (76, 96, 112))
    audit_and_save(im, "bg_stage2_arctic.png")

# =========================================================================
# STAGE 1-3: Industrial Railway & Freight Yard (inspired by v2_03_trainyard_danmaku.png)
# =========================================================================
def gen_stage3_trainyard():
    im = Image.new("RGB", (W, H), (88, 70, 50))
    px = im.load()
    # Muted desaturated railway ballast (darkened ~25% vs raw v2_03 so bullets maintain >5:1 contrast!)
    TRACK_XS = [28, 76, 148, 196]  # 4 parallel steel railway tracks running vertically
    for y in range(H):
        for x in range(W):
            n = vnoise(x, y, 16, 24, 11) * 0.65 + vnoise(x, y, 40, 56, 12) * 0.35
            dith = (((x & 1)*2 + (y & 1))/4.0 - 0.375) * 0.08
            nv = n + dith
            # Base compacted industrial gravel/earth
            if nv < 0.35: col = (64, 52, 38)
            elif nv < 0.68: col = (82, 66, 48)
            else: col = (98, 80, 58)

            # Central concrete industrial loading platform (x=96..128) with hazard joints every 32px
            if 96 <= x <= 128:
                if x == 96 or (y % 32 == 0): col = (106, 104, 96)       # top-left lit slab edge
                elif x == 128 or (y % 32 == 31): col = (42, 44, 46)     # bottom-right slab shadow
                else: col = (72, 74, 72) if (nv > 0.45) else (62, 64, 62)

            # Side depot roof pads (x=0..12 and x=212..223)
            if x < 12 or x >= 212:
                if (y % 40) < 28:
                    col = (84, 54, 42) if (x % 4 != 0) else (62, 40, 32)
                    if y % 40 == 0: col = (112, 78, 62)
                    elif y % 40 == 27: col = (36, 24, 20)

            # 4 Steel Railway Tracks (wooden sleepers every 8px + dual steel rails!)
            for tx in TRACK_XS:
                dx = x - tx
                if abs(dx) <= 10:
                    # Ballast gravel trough
                    if (y % 8) in (2, 3, 4):
                        # Wooden sleeper tie
                        col = (54, 40, 28) if (y % 8 == 2) else (38, 28, 20)
                    # Twin steel rails at dx = -6 and dx = +6
                    if dx in (-7, 5): col = (126, 134, 140)   # top-left rail highlight
                    elif dx in (-6, 6): col = (58, 64, 70)    # rail steel
                    elif dx in (-5, 7): col = (28, 30, 34)    # rail shadow
            px[x, y] = col
    audit_and_save(im, "bg_stage3_trainyard.png")

# =========================================================================
# STAGE 1-4: Desert Canyon & Military Fortress (inspired by v2_08_desert_mecha_radial.png)
# =========================================================================
def gen_stage4_desert():
    im = Image.new("RGB", (W, H), (88, 68, 48))
    px = im.load()
    MESAS = [
        (34, 72, 36, 44, 1.05), (18, 118, 28, 32, 0.90),
        (192, 168, 38, 52, 1.10), (174, 212, 26, 30, 0.85),
        (46, 258, 32, 34, 0.95), (188, 44, 26, 28, 0.88),
    ]
    def mesa_h(x, y):
        t = 0.0
        for cx, cy, rx, ry, wgt in MESAS:
            dy = y - cy
            if dy > H/2: dy -= H
            if dy < -H/2: dy += H
            d2 = ((x - cx)/rx)**2 + (dy/ry)**2
            if d2 < 2.6:
                t += wgt * math.exp(-d2 * 1.1)
        return t + (vnoise(x, y, 10, 14, 21)*0.6 + vnoise(x, y, 24, 34, 22)*0.4 - 0.5)*0.45 - 0.52

    elev = [[mesa_h(x, y) for x in range(W)] for y in range(H)]
    for y in range(H):
        for x in range(W):
            e = elev[y][x]
            n = vnoise(x, y, 14, 20, 25) * 0.6 + vnoise(x, y, 36, 48, 26) * 0.4
            if e <= 0.0:
                # Desert canyon floor with military supply road down center (x=96..128)
                if 98 <= x <= 126:
                    if x in (98, 99, 125, 126): col = (54, 44, 34)
                    elif x == 112 and (y % 16) < 8: col = (114, 96, 70)
                    else: col = (68, 56, 42) if n < 0.55 else (76, 62, 46)
                else:
                    # Wind-rippled muted desert sand
                    rip = math.sin(2*math.pi*(y*10.0/H) + n*3.2)
                    if rip < -0.35: col = (72, 54, 38)
                    elif rip < 0.45: col = (88, 68, 48)
                    else: col = (104, 82, 58)
            else:
                gx = elev[y][(x+1)%W] - elev[y][(x-1)%W]
                gy = elev[(y+1)%H][x] - elev[(y-1)%H][x]
                lit = gx + gy
                if e < 0.16:
                    col = (94, 72, 50) if lit >= 0 else (46, 34, 24)  # steep canyon cliff walls
                else:
                    col = (116, 92, 66) if lit >= 0.006 else ((84, 66, 48) if lit >= -0.01 else (58, 44, 32))
            px[x, y] = col
    audit_and_save(im, "bg_stage4_desert.png")

gen_stage2_arctic()
gen_stage3_trainyard()
gen_stage4_desert()
