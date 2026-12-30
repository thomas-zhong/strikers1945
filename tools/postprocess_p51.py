#!/usr/bin/env python3
"""Post-process 5 Blender ORTHO renders into crisp 28x32 arcade pixel art + 14x16 shadow sheet."""
import os
from PIL import Image

TMP_DIR = "strikers1945-godot/reference/tmp_p51"
SPRITE_DIR = "strikers1945-godot/assets/sprites"
COMPARE_DIR = "strikers1945-godot/reference/compare"
os.makedirs(SPRITE_DIR, exist_ok=True)
os.makedirs(COMPARE_DIR, exist_ok=True)

TARGET_W, TARGET_H = 28, 32
SHADOW_W, SHADOW_H = 14, 16

# Cohesive 16-color military WWII aviation palette (crisp metallic + canopy + markings)
PALETTE = [
    (22, 30, 38),     # 0 dark steel outline
    (44, 54, 66),     # 1 dark metal shadow
    (78, 92, 106),    # 2 mid-dark steel
    (118, 134, 148),  # 3 mid alloy
    (164, 180, 194),  # 4 bright alloy
    (214, 226, 236),  # 5 top-left specular alloy
    (242, 248, 252),  # 6 pure highlight / stripe white
    (52, 72, 48),     # 7 olive anti-glare dark
    (78, 102, 70),    # 8 olive anti-glare lit
    (186, 132, 22),   # 9 yellow shadow
    (244, 196, 44),   # 10 yellow bright
    (152, 30, 24),    # 11 red dark
    (226, 56, 44),    # 12 red bright
    (26, 104, 152),   # 13 canopy dark
    (68, 188, 244),   # 14 canopy mid
    (176, 238, 255),  # 15 canopy specular
]

def nearest_color(rgb):
    r, g, b = rgb
    best_c, best_d = PALETTE[0], 1e9
    for pr, pg, pb in PALETTE:
        # Perceptually weighted distance
        d = 2*(r-pr)**2 + 4*(g-pg)**2 + 3*(b-pb)**2
        if d < best_d:
            best_d, best_c = d, (pr, pg, pb)
    return best_c

def pixelize_frame(path):
    raw = Image.open(path).convert("RGBA")
    # Downsample RGB cleanly to 28x32 and snap alpha sharply (no soft alpha halo)
    small = raw.resize((TARGET_W, TARGET_H), Image.Resampling.BOX)
    spx = small.load()

    out = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    opx = out.load()

    mask = [[False] * TARGET_W for _ in range(TARGET_H)]
    for y in range(TARGET_H):
        for x in range(TARGET_W):
            r, g, b, a = spx[x, y]
            if a >= 95:
                # Unpremultiply slight edge darkening by boosting mildly on partial edge pixels
                if a < 240:
                    f = min(1.35, 255.0 / max(a, 120))
                    r = min(255, int(r * f))
                    g = min(255, int(g * f))
                    b = min(255, int(b * f))
                qr, qg, qb = nearest_color((r, g, b))
                opx[x, y] = (qr, qg, qb, 255)
                mask[y][x] = True

    # Add crisp 1px dark steel outline around opaque pixels for universal readability
    outline_col = (PALETTE[0][0], PALETTE[0][1], PALETTE[0][2], 255)
    for y in range(TARGET_H):
        for x in range(TARGET_W):
            if mask[y][x]:
                continue
            has_neighbor = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < TARGET_W and 0 <= ny < TARGET_H and mask[ny][nx]:
                    has_neighbor = True
                    break
            if has_neighbor:
                opx[x, y] = outline_col

    # Also build 14x16 solid black silhouette shadow (50% scale per art-spec.md)
    shad_small = raw.resize((SHADOW_W, SHADOW_H), Image.Resampling.BOX)
    sh = Image.new("RGBA", (SHADOW_W, SHADOW_H), (0, 0, 0, 0))
    shpx, srcpx = sh.load(), shad_small.load()
    for y in range(SHADOW_H):
        for x in range(SHADOW_W):
            if srcpx[x, y][3] >= 95:
                shpx[x, y] = (0, 0, 0, 255)

    # Measure actual opaque bounding box
    xs = [x for y in range(TARGET_H) for x in range(TARGET_W) if opx[x, y][3] > 0]
    ys = [y for y in range(TARGET_H) for x in range(TARGET_W) if opx[x, y][3] > 0]
    bw, bh = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    return out, sh, (bw, bh)

sheet = Image.new("RGBA", (TARGET_W * 5, TARGET_H), (0, 0, 0, 0))
shad_sheet = Image.new("RGBA", (SHADOW_W * 5, SHADOW_H), (0, 0, 0, 0))

for i in range(5):
    fr, sh, (bw, bh) = pixelize_frame(os.path.join(TMP_DIR, f"bank_{i}.png"))
    sheet.paste(fr, (i * TARGET_W, 0))
    shad_sheet.paste(sh, (i * SHADOW_W, 0))
    print(f"Frame {i}: opaque bbox={bw}x{bh} px ({bw/224*100:.2f}%W x {bh/320*100:.2f}%H)")

sheet_path = os.path.join(SPRITE_DIR, "player_p51_sheet.png")
shad_path = os.path.join(SPRITE_DIR, "player_p51_shadow.png")
sheet.save(sheet_path)
shad_sheet.save(shad_path)

# Save 8x nearest zoom preview over deep ocean color (#012339) for instant inspection
zoom = Image.new("RGB", (TARGET_W * 5 * 8, TARGET_H * 8), (1, 35, 57))
zoom_fg = sheet.resize((TARGET_W * 5 * 8, TARGET_H * 8), Image.Resampling.NEAREST)
zoom.paste(zoom_fg, (0, 0), zoom_fg)
zoom_path = os.path.join(COMPARE_DIR, "p51_5frames_zoom.png")
zoom.save(zoom_path)
print("Saved:", sheet_path, shad_path, zoom_path)
