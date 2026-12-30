#!/usr/bin/env python3
"""Generate crisp 1:1 square-pixel Psikyo bullet sprites strictly locked to art-spec.md."""
import os
from PIL import Image

OUT_DIR = "strikers1945-godot/assets/sprites"
COMPARE_DIR = "strikers1945-godot/reference/compare"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(COMPARE_DIR, exist_ok=True)

def paint_grid(rows, cmap):
    h = len(rows)
    w = len(rows[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in cmap:
                px[x, y] = cmap[ch]
    return im

# 1. Standard 8x8 enemy orb (2-frame shimmer: 16x8 sheet)
# White core #fffae1, bright orange mid #ff5c18/#ff9828, dark crimson contour #b81808
ORB_MAP_0 = {
    'D': (184, 24, 8, 255),    # #b81808 dark red 1px contour
    'O': (255, 92, 24, 255),   # #ff5c18 bright orange mid
    'Y': (255, 176, 52, 255),  # #ffb034 warm inner glow
    'W': (255, 250, 225, 255), # #fffae1 pure white-cream core
}
ORB_MAP_1 = {
    'D': (184, 24, 8, 255),
    'O': (255, 118, 28, 255),
    'Y': (255, 212, 96, 255),
    'W': (255, 255, 244, 255),
}
ORB_GRID_0 = [
    "..DDDD..",
    ".DOYYOD.",
    "DOYWWYOD",
    "DYWWWWYD",
    "DYWWWWYD",
    "DOYWWYOD",
    ".DOYYOD.",
    "..DDDD..",
]
ORB_GRID_1 = [
    "..DDDD..",
    ".DOOOOD.",
    "DOYWWYOD",
    "DOYWWYOD",
    "DOYWWYOD",
    "DOYWWYOD",
    ".DOOOOD.",
    "..DDDD..",
]
orb_sheet = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
orb_sheet.paste(paint_grid(ORB_GRID_0, ORB_MAP_0), (0, 0))
orb_sheet.paste(paint_grid(ORB_GRID_1, ORB_MAP_1), (8, 0))
orb_sheet.save(os.path.join(OUT_DIR, "bullet_enemy_orb.png"))

# 2. High-speed aimed cyan sniper orb 8x8 (2-frame 16x8 sheet)
CYAN_MAP_0 = {
    'D': (8, 76, 138, 255),    # #084c8a deep blue contour
    'O': (32, 200, 255, 255),  # #20c8ff vivid cyan mid
    'Y': (138, 236, 255, 255), # light cyan glow
    'W': (232, 255, 255, 255), # #e8ffff white-cyan core
}
CYAN_MAP_1 = {
    'D': (8, 76, 138, 255),
    'O': (56, 216, 255, 255),
    'Y': (176, 246, 255, 255),
    'W': (255, 255, 255, 255),
}
cyan_sheet = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
cyan_sheet.paste(paint_grid(ORB_GRID_0, CYAN_MAP_0), (0, 0))
cyan_sheet.paste(paint_grid(ORB_GRID_1, CYAN_MAP_1), (8, 0))
cyan_sheet.save(os.path.join(OUT_DIR, "bullet_enemy_cyan.png"))

# 3. Sleek 5x9 aimed sniper needle
NEEDLE_GRID = [
    "..D..",
    ".DOD.",
    ".DWD.",
    "DOWOD",
    "DOWOD",
    "DOWOD",
    ".DWD.",
    ".DOD.",
    "..D..",
]
paint_grid(NEEDLE_GRID, ORB_MAP_0).save(os.path.join(OUT_DIR, "bullet_enemy_needle.png"))

# 4. Heavy 12x12 magenta energy orb (2-frame 24x12 sheet)
BIG_MAP_0 = {
    'D': (138, 8, 76, 255),    # #8a084c deep magenta contour
    'M': (255, 46, 166, 255),  # #ff2ea6 vivid magenta mid
    'P': (255, 152, 216, 255), # pink inner glow
    'W': (255, 240, 255, 255), # #fff0ff core
}
BIG_MAP_1 = {
    'D': (138, 8, 76, 255),
    'M': (255, 84, 188, 255),
    'P': (255, 194, 232, 255),
    'W': (255, 255, 255, 255),
}
BIG_GRID_0 = [
    "...DDDDDD...",
    "..DMMMMMMD..",
    ".DMMPPPPMMD.",
    "DMMPWWWWPMMD",
    "DMPWWWWWWPMD",
    "DMPWWWWWWPMD",
    "DMPWWWWWWPMD",
    "DMPWWWWWWPMD",
    "DMMPWWWWPMMD",
    ".DMMPPPPMMD.",
    "..DMMMMMMD..",
    "...DDDDDD...",
]
BIG_GRID_1 = [
    "...DDDDDD...",
    "..DMMMMMMD..",
    ".DMMMPPMMMD.",
    "DMMMPWWPMMMD",
    "DMMPWWWWPMMD",
    "DMMPWWWWPMMD",
    "DMMPWWWWPMMD",
    "DMMPWWWWPMMD",
    "DMMMPWWPMMMD",
    ".DMMMPPMMMD.",
    "..DMMMMMMD..",
    "...DDDDDD...",
]
big_sheet = Image.new("RGBA", (24, 12), (0, 0, 0, 0))
big_sheet.paste(paint_grid(BIG_GRID_0, BIG_MAP_0), (0, 0))
big_sheet.paste(paint_grid(BIG_GRID_1, BIG_MAP_1), (12, 0))
big_sheet.save(os.path.join(OUT_DIR, "bullet_enemy_big.png"))

# 5. Player P-51 Twin Vulcan Bolt (6x14, semi-translucent blue-cyan tail so enemy bullets dominate)
PV_MAP = {
    'W': (236, 252, 255, 235),
    'C': (96, 206, 255, 210),
    'B': (48, 120, 240, 175),
    'T': (48, 96, 220, 105),
}
PV_GRID = [
    "..CC..",
    ".CWWC.",
    ".CWWC.",
    "BCWWCB",
    "BCWWCB",
    "BCWWCB",
    "BCWWCB",
    "BCWWCB",
    "BBCCBB",
    ".BTTB.",
    ".BTTB.",
    "..TT..",
    "..TT..",
    "..TT..",
]
paint_grid(PV_GRID, PV_MAP).save(os.path.join(OUT_DIR, "bullet_player_vulcan.png"))

# 6. Player P-51 Wingman Straight Missile (6x12)
PM_MAP = {
    'D': (24, 34, 52, 255),
    'W': (220, 236, 252, 255),
    'B': (92, 148, 255, 240),
    'F': (255, 210, 96, 220),
    'O': (255, 110, 32, 160),
}
PM_GRID = [
    "..DD..",
    ".DWWD.",
    ".DWWD.",
    "DBWWBD",
    "DBWWBD",
    "DBWWBD",
    "DBWWBD",
    ".DFFD.",
    ".DFFD.",
    "..FO..",
    "..OO..",
    "..OO..",
]
paint_grid(PM_GRID, PM_MAP).save(os.path.join(OUT_DIR, "bullet_player_missile.png"))

# 7. Crisp 4x4 Core Hitbox Indicator (for visual fairness verification)
HB_MAP = {
    'R': (255, 48, 84, 220),
    'W': (255, 255, 255, 245),
}
HB_GRID = [
    "RRRR",
    "RWWR",
    "RWWR",
    "RRRR",
]
paint_grid(HB_GRID, HB_MAP).save(os.path.join(OUT_DIR, "player_hitbox_core.png"))

print("Generated all 7 Round 2 bullet & hitbox sprites in", OUT_DIR)
