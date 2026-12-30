#!/usr/bin/env python3
"""Generate seamless 224x320 RGBA billowy wispy Psikyo-style cumulus cloud layer."""
import math
import os
from PIL import Image

OUT_PATH = "strikers1945-godot/assets/sprites/bg_clouds_tile.png"
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

W, H = 224, 320

# Muted atmospheric cloud tones (still strictly below pure white so bullets pop!)
C_LIT   = (166, 174, 180)  # #a6aeb4 lit wispy cloud crest (rendered @ ~0.52 alpha -> ~#607685 over ocean)
C_MID   = (124, 134, 142)  # #7c868e mid vapor body
C_SHADE = (74, 88, 98)     # #4a5862 soft bottom-right underbelly

def hash2(ix, iy, px, py):
    ix %= px
    iy %= py
    n = (ix * 374761393 + iy * 668265263) ^ (ix * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

def vnoise(x, y, gx, gy):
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

def billow_fbm(x, y):
    # Multi-octave wispy cumulus turbulence (breaks up oval silhouettes into fluffy billows)
    return (
        0.44 * vnoise(x, y, 6, 8)
        + 0.28 * vnoise(x, y, 12, 16)
        + 0.16 * vnoise(x, y, 24, 32)
        + 0.08 * vnoise(x, y, 48, 64)
        + 0.04 * vnoise(x, y, 96, 128)
    )

# Sweeping diagonal wispy cloud corridors (like v2_01 & v2_07)
PUFFS = [
    # Upper sweeping band (left-to-right diagonal wisp)
    (36, 44, 58, 30, 0.92),
    (96, 60, 56, 28, 0.85),
    (166, 46, 62, 32, 0.96),
    (196, 76, 46, 26, 0.82),
    # Mid-lower sweeping band (right-to-left cumulus veil)
    (168, 198, 64, 34, 0.98),
    (112, 214, 56, 30, 0.88),
    (48, 226, 62, 34, 0.95),
    (22, 254, 48, 26, 0.80),
    # Soft wrap-around wisps near bottom/top edge
    (188, 306, 52, 26, 0.80),
    (74, 146, 44, 22, 0.66),
]

def cloud_density(x, y):
    # Domain warp slightly so cloud edges curl organically like real vapor
    wx = x + (vnoise(x, y, 8, 12) - 0.5) * 24.0
    wy = y + (vnoise(x + 37, y + 71, 8, 12) - 0.5) * 24.0
    total = 0.0
    for cx, cy, rx, ry, wgt in PUFFS:
        dy = wy - cy
        if dy > H / 2: dy -= H
        if dy < -H / 2: dy += H
        dx = wx - cx
        d2 = (dx / rx) ** 2 + (dy / ry) ** 2
        if d2 < 2.8:
            total += wgt * math.exp(-d2 * 1.05)
    turb = billow_fbm(x, y) - 0.45
    return total * (0.65 + 0.70 * billow_fbm(x + 19, y + 53)) + turb * 0.52 - 0.50

dens = [[cloud_density(x, y) for x in range(W)] for y in range(H)]

im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
px = im.load()

covered = 0
for y in range(H):
    for x in range(W):
        d = dens[y][x]
        if d <= 0.0:
            continue
        # Smooth continuous wispy alpha (zero concentric banding rings!)
        t = min(1.0, d / 0.72)
        smooth_a = t * t * (3.0 - 2.0 * t)
        a_byte = int(round(smooth_a * 235.0))
        if a_byte < 8:
            continue

        xm, xp = (x - 1) % W, (x + 1) % W
        ym, yp = (y - 1) % H, (y + 1) % H
        gx = dens[y][xp] - dens[y][xm]
        gy = dens[yp][x] - dens[ym][x]
        # Smooth top-left volumetric cloud lighting (no harsh step contours)
        lit = max(0.0, min(1.0, 0.52 + (gx + gy) * 7.5 + (smooth_a - 0.4) * 0.45))
        if lit >= 0.5:
            u = (lit - 0.5) * 2.0
            r = int(C_MID[0] + (C_LIT[0] - C_MID[0]) * u)
            g = int(C_MID[1] + (C_LIT[1] - C_MID[1]) * u)
            b = int(C_MID[2] + (C_LIT[2] - C_MID[2]) * u)
        else:
            u = lit * 2.0
            r = int(C_SHADE[0] + (C_MID[0] - C_SHADE[0]) * u)
            g = int(C_SHADE[1] + (C_MID[1] - C_SHADE[1]) * u)
            b = int(C_SHADE[2] + (C_MID[2] - C_SHADE[2]) * u)

        px[x, y] = (r, g, b, a_byte)
        if a_byte >= 28:
            covered += 1

im.save(OUT_PATH)
seam_diff = sum(
    sum(abs(px[x, 0][c] - px[x, H - 1][c]) for c in range(4))
    for x in range(W)
) / W
print(f"Saved {OUT_PATH} ({W}x{H}), visible coverage={covered/(W*H)*100:.1f}%, vertical seam avg RGBA diff={seam_diff:.2f}")
