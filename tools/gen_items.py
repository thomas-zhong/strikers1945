#!/usr/bin/env python3
"""Generate crisp arcade pixel pickup sprites: Gold Bar (4-frame shimmer), P Power-Up, B Bomb, Wingman Pod."""
import os
from PIL import Image

OUT_DIR = "strikers1945-godot/assets/sprites"
os.makedirs(OUT_DIR, exist_ok=True)

def paint(grid, cmap):
    im = Image.new("RGBA", (len(grid[0]), len(grid)), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in cmap:
                px[x, y] = cmap[ch]
    return im

# 1. Shimmering Gold Bar (14x10 x 4 frames = 56x10)
# Frame 0 = 2000pt PEAK WHITE-GOLD GLEAM, Frame 1 = 1000pt, Frame 2 = 500pt, Frame 3 = 200pt
GOLD_GRID = [
    ".KKKKKKKKKKKK.",
    "KLLLLLLLLLLLLK",
    "KLHHHHHHHHHMDK",
    "KLHGGGGGGGGMDK",
    "KLHGGGGGGGGMDK",
    "KLHGGGGGGGGMDK",
    "KLHMMMMMMMMMDK",
    "KDDDDDDDDDDDDK",
    ".KKKKKKKKKKKK.",
    "..............",
]
GOLD_PALETTES = [
    # Frame 0: Blazing 2000-pt white-gold gleam!
    {'K': (64, 44, 12, 255), 'L': (255, 255, 248, 255), 'H': (255, 252, 210, 255),
     'G': (255, 238, 128, 255), 'M': (246, 198, 56, 255), 'D': (184, 124, 24, 255)},
    # Frame 1: Bright warm gold (1000 pt)
    {'K': (46, 30, 8, 255), 'L': (255, 238, 136, 255), 'H': (250, 206, 62, 255),
     'G': (236, 174, 34, 255), 'M': (190, 126, 20, 255), 'D': (136, 82, 14, 255)},
    # Frame 2: Mid amber gold (500 pt)
    {'K': (36, 22, 6, 255), 'L': (224, 174, 58, 255), 'H': (196, 138, 28, 255),
     'G': (174, 114, 22, 255), 'M': (138, 84, 16, 255), 'D': (96, 56, 12, 255)},
    # Frame 3: Dim bronze gold (200 pt)
    {'K': (28, 18, 6, 255), 'L': (170, 126, 44, 255), 'H': (142, 98, 26, 255),
     'G': (118, 78, 20, 255), 'M': (92, 56, 14, 255), 'D': (66, 38, 10, 255)},
]
gold_sheet = Image.new("RGBA", (14 * 4, 10), (0, 0, 0, 0))
for i, pal in enumerate(GOLD_PALETTES):
    fr = paint(GOLD_GRID, pal)
    # Add diagonal gleam sparkle star on Frame 0 so 2000-pt timing is unmistakable!
    if i == 0:
        fpx = fr.load()
        for sx, sy in ((4, 0), (4, 1), (4, 2), (3, 1), (5, 1), (10, 4), (10, 5), (10, 6), (9, 5), (11, 5)):
            fpx[sx, sy] = (255, 255, 255, 255)
    gold_sheet.paste(fr, (i * 14, 0))
gold_sheet.save(os.path.join(OUT_DIR, "item_gold_bar.png"))

# 2. Bouncing 'P' Power-Up Badge (14x14 x 2 frames = 28x14)
P_GRID = [
    "..KKKKKKKKKK..",
    ".KYYYYYYYYYYK.",
    "KYRRRRRRRRRRYK",
    "KYRWWWWWWWRRYK",
    "KYRWWRRRWWWRYK",
    "KYRWWRRRWWWRYK",
    "KYRWWWWWWWRRYK",
    "KYRWWRRRRRRRYK",
    "KYRWWRRRRRRRYK",
    "KYRWWRRRRRRRYK",
    "KYRRRRRRRRRRYK",
    "KYYYYYYYYYYYYK",
    ".KKKKKKKKKKKK.",
    "..............",
]
p_sheet = Image.new("RGBA", (28, 14), (0, 0, 0, 0))
p_sheet.paste(paint(P_GRID, {'K':(24,14,14,255),'Y':(255,212,48,255),'R':(224,36,28,255),'W':(255,252,236,255)}), (0, 0))
p_sheet.paste(paint(P_GRID, {'K':(24,14,14,255),'Y':(255,248,168,255),'R':(248,74,42,255),'W':(255,255,255,255)}), (14, 0))
p_sheet.save(os.path.join(OUT_DIR, "item_power_p.png"))

# 3. Rare 'B' Bomb Badge (14x14)
B_GRID = [
    "..KKKKKKKKKK..",
    ".KCCCCCCCCCCK.",
    "KCBBBBBBBBBBCK",
    "KCBWWWWWWWBBCK",
    "KCBWWBBBBWWBCK",
    "KCBWWWWWWWBBCK",
    "KCBWWBBBBWWBCK",
    "KCBWWBBBBWWBCK",
    "KCBWWWWWWWBBCK",
    "KCBBBBBBBBBBCK",
    "KCCCCCCCCCCCCK",
    ".KKKKKKKKKKKK.",
    "..............",
    "..............",
]
paint(B_GRID, {'K':(12,18,32,255),'C':(96,232,255,255),'B':(32,96,216,255),'W':(255,255,255,255)}).save(os.path.join(OUT_DIR, "item_bomb_b.png"))

# 4. Orbiting Wingman Pod (10x12 x 2 frames = 20x12)
W_GRID_0 = [
    "....KK....",
    "...KWWK...",
    "...KCCK...",
    "..KCSSCK..",
    ".KCSSSSCK.",
    "KSSWCCWSSK",
    "KSSSCCSSSK",
    ".KKSSSSKK.",
    "...KSSK...",
    "...KYYK...",
    "....OO....",
    "..........",
]
W_GRID_1 = W_GRID_0[:-3] + ["...KOOK...", "....YY....", "....OO...."]
w_cmap = {'K':(20,26,34,255),'W':(236,248,255,255),'C':(68,196,250,255),'S':(156,174,192,255),'Y':(255,224,96,255),'O':(255,112,32,255)}
w_sheet = Image.new("RGBA", (20, 12), (0, 0, 0, 0))
w_sheet.paste(paint(W_GRID_0, w_cmap), (0, 0))
w_sheet.paste(paint(W_GRID_1, w_cmap), (10, 0))
w_sheet.save(os.path.join(OUT_DIR, "wingman_pod.png"))

print("Generated item_gold_bar (56x10), item_power_p (28x14), item_bomb_b (14x14), wingman_pod (20x12)")
