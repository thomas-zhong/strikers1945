#!/usr/bin/env python3
"""Generate seamless 224x320 vertical-scrolling Psikyo-style deep ocean + natural archipelago backdrop."""
import math
import os
from PIL import Image

OUT_PATH = "strikers1945-godot/assets/sprites/bg_ocean_tile.png"
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

W, H = 224, 320

# Strict art-spec.md ocean & woodland palette (low luminance, top-left lit, high bullet readability)
C_DEEPEST  = (0, 22, 38)     # #001626 deep trough
C_DEEP     = (1, 35, 57)     # #012339 art-spec measured deep ocean
C_MID_SEA  = (6, 46, 72)     # #062e48 gentle swell
C_HIGH_SEA = (13, 60, 88)    # #0d3c58 swell highlight
C_SHALLOW  = (12, 68, 86)    # #0c4456 coastal reef
C_FOAM     = (58, 108, 132)  # #3a6c84 muted surf foam (no pure white!)
C_SAND_LIT = (136, 118, 90)  # #88765a sand top-left lit
C_SAND_SH  = (90, 76, 58)    # #5a4c3a sand shaded
C_ROCK_LIT = (84, 92, 82)    # #545c52 cliff lit
C_ROCK_SH  = (42, 48, 42)    # #2a302a cliff shadow
C_WOOD_DK  = (28, 44, 36)    # #1c2c24 forest shadow
C_WOOD_MID = (52, 76, 64)    # #344c40 art-spec measured woodland
C_WOOD_LIT = (74, 104, 84)   # #4a6854 canopy top-left lit

def hash2(ix, iy, px, py):
    ix %= px
    iy %= py
    n = (ix * 374761393 + iy * 668265263) ^ (ix * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

def vnoise(x, y, gx, gy):
    """Smooth periodic value noise on a (gx x gy) wrapping grid."""
    fx = (x / W) * gx
    fy = (y / H) * gy
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - ix, fy - iy
    ux = tx * tx * (3.0 - 2.0 * tx)
    uy = ty * ty * (3.0 - 2.0 * ty)
    v00 = hash2(ix, iy, gx, gy)
    v10 = hash2(ix + 1, iy, gx, gy)
    v01 = hash2(ix, iy + 1, gx, gy)
    v11 = hash2(ix + 1, iy + 1, gx, gy)
    a = v00 + (v10 - v00) * ux
    b = v01 + (v11 - v01) * ux
    return a + (b - a) * uy

def fbm(x, y):
    return (
        0.52 * vnoise(x, y, 7, 10)
        + 0.28 * vnoise(x, y, 14, 20)
        + 0.14 * vnoise(x, y, 28, 40)
        + 0.06 * vnoise(x, y, 56, 80)
    )

# Overlapping smooth organic metaball lobes (eliminates radial starfish spokes completely!)
LOBES = [
    # Island 1 (upper-left rocky archipelago)
    (36, 76, 26, 22, 1.05),
    (58, 92, 24, 26, 1.00),
    (42, 108, 22, 18, 0.90),
    (74, 78, 16, 14, 0.72),
    # Island 2 (lower-right military islet)
    (176, 224, 30, 26, 1.10),
    (156, 246, 24, 22, 0.95),
    (194, 254, 22, 24, 0.92),
    (168, 202, 18, 16, 0.78),
    # Small rocky islet (upper-right)
    (184, 52, 17, 15, 0.88),
    (196, 62, 13, 12, 0.72),
]

def island_field(x, y):
    total = 0.0
    for cx, cy, rx, ry, wgt in LOBES:
        dy = y - cy
        if dy > H / 2: dy -= H
        if dy < -H / 2: dy += H
        dx = x - cx
        d2 = (dx / rx) ** 2 + (dy / ry) ** 2
        if d2 < 2.6:
            total += wgt * math.exp(-d2 * 1.15)
    # Modulate smoothly with organic fbm noise (no polar spokes!)
    n = fbm(x, y) - 0.5
    return total + n * 0.42 - 0.52

# Precompute smooth elevation grid
elev = [[island_field(x, y) for x in range(W)] for y in range(H)]

# Precompute clustered pixel tree canopies inside wooded elevation
tree_noise = [[vnoise(x, y, 32, 48) * 0.65 + vnoise(x, y, 64, 96) * 0.35 for x in range(W)] for y in range(H)]

im = Image.new("RGB", (W, H), C_DEEP)
px = im.load()

for y in range(H):
    for x in range(W):
        e = elev[y][x]
        if e <= -0.10:
            # Authentic arcade ocean: gentle horizontal choppy ripples (anisotropic gx << gy)
            swell = vnoise(x, y, 8, 24) * 0.55 + vnoise(x, y, 16, 56) * 0.30 + vnoise(x, y, 28, 96) * 0.15
            # Subtle 2x2 ordered pixel dither
            dith = (((x & 1) * 2 + (y & 1)) / 4.0 - 0.375) * 0.07
            sv = swell + dith
            if sv < 0.36:
                px[x, y] = C_DEEPEST
            elif sv < 0.64:
                px[x, y] = C_DEEP
            elif sv < 0.78:
                px[x, y] = C_MID_SEA
            else:
                px[x, y] = C_HIGH_SEA
        elif e <= 0.0:
            # Coastal reef + dotted surf foam edge
            if e > -0.032 and ((x + y * 2) % 3 != 0):
                px[x, y] = C_FOAM
            else:
                px[x, y] = C_SHALLOW
        else:
            xm, xp = (x - 1) % W, (x + 1) % W
            ym, yp = (y - 1) % H, (y + 1) % H
            gx = elev[y][xp] - elev[y][xm]
            gy = elev[yp][x] - elev[ym][x]
            # Top-left directional light: faces toward (-x, -y) have positive gx + gy
            lit = gx + gy
            if e < 0.09:
                px[x, y] = C_SAND_LIT if lit >= -0.004 else C_SAND_SH
            elif e < 0.22:
                px[x, y] = C_ROCK_LIT if lit >= 0.0 else C_ROCK_SH
            else:
                # Organic clustered woodland canopy lit from top-left
                tgx = tree_noise[y][xp] - tree_noise[y][xm]
                tgy = tree_noise[yp][x] - tree_noise[ym][x]
                canopy = (tgx + tgy) * 4.5 + lit * 6.0 + (tree_noise[y][x] - 0.5) * 0.85
                if canopy > 0.24:
                    px[x, y] = C_WOOD_LIT
                elif canopy > -0.18:
                    px[x, y] = C_WOOD_MID
                else:
                    px[x, y] = C_WOOD_DK

# Add a subtle WWII coastal harbor pier on Island 2 (gives crisp military scale cue like v2_02/v2_07)
for py in range(236, 244):
    for px_i in range(132, 152):
        if elev[py][px_i] < 0.14:
            if py == 236:
                px[px_i, py] = (114, 118, 112)  # top-left lit concrete edge
            elif py == 243:
                px[px_i, py] = (34, 40, 44)     # shaded pier edge
            else:
                px[px_i, py] = (74, 80, 78) if (px_i % 4 != 0) else (58, 64, 62)

im.save(OUT_PATH)
diffs = [sum(abs(px[x, 0][c] - px[x, H-1][c]) for c in range(3)) for x in range(W)]
print(f"Saved {OUT_PATH} ({W}x{H}), vertical seam avg RGB diff={sum(diffs)/W:.2f}")
