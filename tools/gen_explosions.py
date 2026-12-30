#!/usr/bin/env python3
"""Generate authentic 4-stage Psikyo pixel explosion sheets (small 0.37s + large 0.70s + hit spark)."""
import math
import os
from PIL import Image

OUT_DIR = "strikers1945-godot/assets/sprites"
COMPARE_DIR = "strikers1945-godot/reference/compare"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(COMPARE_DIR, exist_ok=True)

# Exact art-spec.md explosion palette measured from explosion_strip.png & v2_07
C_PURE   = (255, 255, 240, 255)
C_CORE   = (250, 247, 173, 255)  # #faf7ad
C_YELLOW = (251, 240, 129, 255)  # #fbf081
C_GOLD   = (255, 174, 48, 255)   # #ffae30
C_ORANGE = (255, 92, 24, 255)    # #ff5c18
C_RED    = (208, 42, 18, 255)    # #d02a12
C_CRIM   = (124, 26, 20, 255)    # #7c1a14
C_SMOKE1 = (78, 34, 34, 255)     # #4e2222
C_SMOKE2 = (46, 36, 40, 255)     # #2e2428
C_EDGE   = (26, 18, 22, 255)     # dark rim

def h2(x, y, s):
    n = (int(x) * 374761393 + int(y) * 668265263 + s * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

def snoise(x, y, scale, seed):
    fx, fy = x / scale, y / scale
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - ix, fy - iy
    ux, uy = tx * tx * (3.0 - 2.0 * tx), ty * ty * (3.0 - 2.0 * ty)
    a = h2(ix, iy, seed) + (h2(ix + 1, iy, seed) - h2(ix, iy, seed)) * ux
    b = h2(ix, iy + 1, seed) + (h2(ix + 1, iy + 1, seed) - h2(ix, iy + 1, seed)) * ux
    return a + (b - a) * uy

def render_explosion_sheet(frame_size, n_frames, seed, puff_count):
    sheet = Image.new("RGBA", (frame_size * n_frames, frame_size), (0, 0, 0, 0))
    cx = cy = (frame_size - 1) * 0.5
    max_r = frame_size * 0.45

    # Deterministic outward billowing lobes
    lobes = []
    for k in range(puff_count):
        ang = (k / float(puff_count)) * math.tau + h2(k, 1, seed) * 0.65
        dist_f = 0.25 + 0.52 * h2(k, 2, seed)
        rad_f = 0.34 + 0.24 * h2(k, 3, seed)
        lobes.append((math.cos(ang), math.sin(ang), dist_f, rad_f))

    for fi in range(n_frames):
        t = fi / float(max(1, n_frames - 1))  # 0.0 -> 1.0
        fr = Image.new("RGBA", (frame_size, frame_size), (0, 0, 0, 0))
        px = fr.load()

        # Envelope: explosive rapid expansion (peak ~t=0.35), then breakup into billows
        grow = math.pow(min(1.0, t / 0.32 + 0.16), 0.65)
        spread = 0.20 + 0.85 * t
        heat_decay = max(0.0, 1.0 - t * 1.15)
        hole_grow = max(0.0, (t - 0.46) / 0.54)

        for y in range(frame_size):
            for x in range(frame_size):
                dx = (x - cx) / max_r
                dy = (y - cy) / max_r
                r_dist = math.hypot(dx, dy)

                # Core sphere + billowing sub-puffs
                field = max(0.0, 1.0 - r_dist / max(0.18, grow * 0.92)) * (1.0 - hole_grow * 0.95)
                for lx, ly, df, rf in lobes:
                    px_l = lx * df * spread
                    py_l = ly * df * spread
                    ld = math.hypot(dx - px_l, dy - py_l)
                    cur_r = rf * grow * (1.0 - 0.30 * max(0.0, t - 0.65) / 0.35)
                    if cur_r > 0.05:
                        val = max(0.0, 1.0 - ld / cur_r)
                        if val > field:
                            field = val

                # Organic fiery turbulence gated cleanly by field & radial envelope (0 stray corner specks)
                if field <= 0.04:
                    continue
                n1 = snoise(x + fi * 1.7, y - fi * 1.1, max(2.8, frame_size * 0.12), seed)
                n2 = snoise(x * 1.6, y * 1.6 + fi * 2.1, max(1.8, frame_size * 0.06), seed + 7)
                turb = (n1 * 0.65 + n2 * 0.35) - 0.45
                density = field + turb * (0.45 + 0.35 * t) * min(1.0, field * 2.5) - hole_grow * (0.55 + 0.35 * n1)

                if density <= 0.12:
                    continue

                # Heat temperature maps cleanly through the 4 measured Psikyo stages
                # Top-left bias slightly hotter for lighting consistency
                tl_bias = (-dx - dy) * 0.08
                temp = density * (0.45 + 0.95 * heat_decay) + tl_bias

                if t < 0.18 and temp > 0.72:
                    col = C_PURE
                elif temp > 0.78:
                    col = C_CORE
                elif temp > 0.62:
                    col = C_YELLOW
                elif temp > 0.48:
                    col = C_GOLD
                elif temp > 0.34:
                    col = C_ORANGE
                elif temp > 0.22:
                    col = C_RED
                elif temp > 0.14:
                    col = C_CRIM
                elif temp > 0.08:
                    col = C_SMOKE1
                else:
                    col = C_SMOKE2
                px[x, y] = col

        # Crisp dark crimson/charcoal outline during bright fireball phase for arcade punch
        if t < 0.78:
            outline_col = C_CRIM if t < 0.45 else C_EDGE
            src = fr.copy()
            spx = src.load()
            for y in range(frame_size):
                for x in range(frame_size):
                    if spx[x, y][3] > 0:
                        continue
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + ox, y + oy
                        if 0 <= nx < frame_size and 0 <= ny < frame_size and spx[nx, ny][3] > 0:
                            px[x, y] = outline_col
                            break

        sheet.paste(fr, (fi * frame_size, 0))
    return sheet

# 1. Small explosion: 8 frames x 24x24 (0.37s)
small_sheet = render_explosion_sheet(24, 8, seed=1945, puff_count=7)
small_sheet.save(os.path.join(OUT_DIR, "explosion_small_sheet.png"))

# 2. Large bomber/boss explosion: 12 frames x 56x56 (0.70s)
large_sheet = render_explosion_sheet(56, 12, seed=1997, puff_count=11)
large_sheet.save(os.path.join(OUT_DIR, "explosion_large_sheet.png"))

# 3. Bullet impact hit spark: 3 frames x 10x10 (0.08s)
spark = Image.new("RGBA", (30, 10), (0, 0, 0, 0))
s_grids = [
    [
        "....Y.....",
        "....Y.....",
        "..Y.W.Y...",
        "...WWW....",
        "YYWWWWWYY.",
        "...WWW....",
        "..Y.W.Y...",
        "....Y.....",
        "....Y.....",
        "..........",
    ],
    [
        "..O...O...",
        "...Y.Y....",
        ".O.Y.Y.O..",
        "..YWWWY...",
        "...WWW....",
        "..YWWWY...",
        ".O.Y.Y.O..",
        "...Y.Y....",
        "..O...O...",
        "..........",
    ],
    [
        ".O.....O..",
        "..........",
        "O.......O.",
        "..........",
        "..........",
        "..........",
        "O.......O.",
        "..........",
        ".O.....O..",
        "..........",
    ],
]
s_cmap = {'W': C_PURE, 'Y': C_YELLOW, 'O': C_ORANGE}
spx = spark.load()
for fi, g in enumerate(s_grids):
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch in s_cmap:
                spx[fi * 10 + x, y] = s_cmap[ch]
spark.save(os.path.join(OUT_DIR, "hit_spark.png"))

print("Generated explosion_small_sheet (192x24), explosion_large_sheet (672x56), hit_spark (30x10)")
