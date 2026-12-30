#!/usr/bin/env python3
"""Redesign Strikers 1945 pickup icons (P Power, B Bomb, Gold Bar) & HUD Bomb icon
to authentic high-craft Psikyo arcade winged metallic emblems (4 frames each, 100% NEAREST).
"""
import os
from PIL import Image, ImageDraw

OUT = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/sprites"
CMP = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/compare"
os.makedirs(OUT, exist_ok=True)
os.makedirs(CMP, exist_ok=True)

# 1. Winged Red-Gold Metallic "P" Power-Up Emblem (4 frames x 22x16 = 88x16)
# Aerodynamic silver-gold side wings + beveled crimson-orange shield + glowing metallic "P" + sweeping shine!
p_sheet = Image.new("RGBA", (22 * 4, 16), (0, 0, 0, 0))
for f in range(4):
    im = Image.new("RGBA", (22, 16), (0, 0, 0, 0))
    px = im.load()
    d = ImageDraw.Draw(im)
    # Side wings (sculpted silver-gold feathered arcade wings)
    wing_hi = [(248, 232, 146), (255, 248, 200), (242, 202, 74), (226, 236, 248)][f]
    wing_mid = (182, 194, 210)
    wing_sh = (82, 96, 118)
    outline = (20, 18, 24)
    # Left wing
    d.polygon([(0, 4), (5, 3), (6, 11), (2, 11), (0, 8)], fill=(*wing_mid, 255), outline=(*outline, 255))
    d.line([(1, 5), (4, 4)], fill=(*wing_hi, 255))
    d.line([(2, 10), (5, 10)], fill=(*wing_sh, 255))
    # Right wing
    d.polygon([(21, 4), (16, 3), (15, 11), (19, 11), (21, 8)], fill=(*wing_mid, 255), outline=(*outline, 255))
    d.line([(17, 4), (20, 5)], fill=(*wing_hi, 255))
    d.line([(16, 10), (19, 10)], fill=(*wing_sh, 255))

    # Central beveled octagonal gold-rimmed crimson emblem (x=4..17, y=1..14)
    rim_top = [(255, 224, 92), (255, 250, 192), (248, 196, 52), (255, 238, 140)][f]
    rim_bot = (172, 98, 18)
    d.polygon([(6, 1), (15, 1), (17, 3), (17, 12), (15, 14), (6, 14), (4, 12), (4, 3)],
              fill=(*rim_bot, 255), outline=(*outline, 255))
    d.line([(6, 2), (15, 2)], fill=(*rim_top, 255))
    d.line([(5, 3), (5, 11)], fill=(*rim_top, 255))

    # Inner deep ruby-crimson jewel fill with animated diagonal gleam
    core_col = [(214, 30, 26), (236, 52, 34), (248, 82, 40), (222, 36, 28)][f]
    d.rectangle([6, 3, 15, 12], fill=(*core_col, 255))
    d.rectangle([6, 3, 15, 4], fill=(252, 108, 62, 255))
    d.rectangle([6, 11, 15, 12], fill=(138, 16, 18, 255))

    # Diagonal metallic sheen sweep across badge
    sx = 5 + f * 3
    for k in range(10):
        gx, gy = sx + k - 4, 3 + k
        if 6 <= gx <= 15 and 3 <= gy <= 12:
            px[gx, gy] = (255, 174, 112, 255)

    # Crisp shaded sculptural pixel "P" (with 1px dark drop shadow!)
    p_glyph = [
        "11110",
        "11001",
        "11001",
        "11110",
        "11000",
        "11000",
        "11000",
    ]
    for ry, row in enumerate(p_glyph):
        for rx, ch in enumerate(row):
            if ch == "1":
                px[9 + rx, 5 + ry] = (64, 10, 14, 255)
    for ry, row in enumerate(p_glyph):
        for rx, ch in enumerate(row):
            if ch == "1":
                c = (255, 255, 240, 255) if ry <= 1 else ((255, 240, 184, 255) if ry <= 3 else (238, 212, 146, 255))
                px[8 + rx, 4 + ry] = c
    p_sheet.paste(im, (f * 22, 0))
p_sheet.save(os.path.join(OUT, "item_power_p.png"))

# 2. Sleek Winged Aerial Bomb Capsule "B" Pickup (4 frames x 22x16 = 88x16, inspired by striker.mp4 05:38!)
# Glowing emerald-cyan warhead tip + navy-silver winged casing + crisp metallic "B" + pulsing energy core!
b_sheet = Image.new("RGBA", (22 * 4, 16), (0, 0, 0, 0))
for f in range(4):
    im = Image.new("RGBA", (22, 16), (0, 0, 0, 0))
    px = im.load()
    d = ImageDraw.Draw(im)
    outline = (14, 20, 32)
    glow = [(72, 246, 178), (156, 255, 224), (56, 224, 255), (112, 252, 210)][f]
    # Swept teal-silver stabilizer fins on left & right
    d.polygon([(0, 5), (5, 3), (6, 12), (2, 12), (0, 9)], fill=(54, 128, 204, 255), outline=(*outline, 255))
    d.line([(1, 6), (4, 4)], fill=(*glow, 255))
    d.polygon([(21, 5), (16, 3), (15, 12), (19, 12), (21, 9)], fill=(54, 128, 204, 255), outline=(*outline, 255))
    d.line([(17, 4), (20, 6)], fill=(*glow, 255))

    # Central rounded armored torpedo/bomb shield (x=4..17, y=1..14)
    d.polygon([(7, 1), (14, 1), (17, 4), (17, 11), (14, 14), (7, 14), (4, 11), (4, 4)],
              fill=(32, 74, 148, 255), outline=(*outline, 255))
    # Bright cyan-silver metallic top bevel + gold collar band
    d.line([(7, 2), (14, 2)], fill=(*glow, 255))
    d.line([(5, 4), (5, 10)], fill=(124, 214, 255, 255))
    d.rectangle([6, 3, 15, 12], fill=(22, 62, 138, 255))
    d.rectangle([6, 3, 15, 4], fill=(56, 148, 232, 255))
    d.rectangle([6, 11, 15, 12], fill=(14, 34, 86, 255))

    # Animated sweeping plasma highlight
    sx = 5 + f * 3
    for k in range(10):
        gx, gy = sx + k - 4, 3 + k
        if 6 <= gx <= 15 and 3 <= gy <= 12:
            px[gx, gy] = (*glow, 255)

    # Crisp sculptural pixel "B" with dark drop shadow
    b_glyph = [
        "11110",
        "11001",
        "11001",
        "11110",
        "11001",
        "11001",
        "11110",
    ]
    for ry, row in enumerate(b_glyph):
        for rx, ch in enumerate(row):
            if ch == "1":
                px[9 + rx, 5 + ry] = (10, 18, 44, 255)
    for ry, row in enumerate(b_glyph):
        for rx, ch in enumerate(row):
            if ch == "1":
                c = (244, 255, 255, 255) if ry <= 1 else ((182, 246, 255, 255) if ry <= 4 else (130, 216, 255, 255))
                px[8 + rx, 4 + ry] = c
    b_sheet.paste(im, (f * 22, 0))
b_sheet.save(os.path.join(OUT, "item_bomb_b.png"))

# 3. Gleaming 3D Beveled Gold Bar Ingot (4 frames x 16x11 = 64x11)
# Frame 0 = PEAK WHITE-GOLD FLASH (2000 pts!), Frame 1 = bright gold (1000), Frame 2 = warm gold (500), Frame 3 = shaded bronze-gold (200)
g_sheet = Image.new("RGBA", (16 * 4, 11), (0, 0, 0, 0))
pal_g = [
    ((255, 255, 244), (255, 246, 178), (248, 212, 72), (168, 114, 24)),  # 2000 PEAK FLASH!
    ((255, 242, 148), (244, 200, 56),  (204, 144, 28), (126, 78, 14)),   # 1000
    ((232, 190, 74),  (196, 142, 32),  (152, 98, 20),  (94, 56, 12)),    # 500
    ((186, 142, 48),  (148, 102, 26),  (108, 68, 16),  (68, 40, 10)),    # 200
]
for f in range(4):
    hi, mid, sh, dk = pal_g[f]
    im = Image.new("RGBA", (16, 11), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 3D trapezoidal beveled gold ingot with crisp dark outline
    d.polygon([(2, 1), (13, 1), (15, 3), (15, 8), (13, 10), (2, 10), (0, 8), (0, 3)],
              fill=(*sh, 255), outline=(28, 18, 8, 255))
    d.rectangle([2, 2, 13, 8], fill=(*mid, 255))
    d.line([(2, 2), (13, 2)], fill=(*hi, 255))
    d.line([(2, 2), (2, 7)], fill=(*hi, 255))
    d.line([(2, 8), (13, 8)], fill=(*dk, 255))
    d.rectangle([4, 4, 11, 6], fill=(*hi, 255))
    # Peak 2000 frame gets dazzling white star-glint!
    if f == 0:
        d.line([(12, 0), (12, 4)], fill=(255, 255, 255, 255))
        d.line([(10, 2), (14, 2)], fill=(255, 255, 255, 255))
        d.line([(3, 6), (3, 10)], fill=(255, 255, 255, 255))
        d.line([(1, 8), (5, 8)], fill=(255, 255, 255, 255))
    g_sheet.paste(im, (f * 16, 0))
g_sheet.save(os.path.join(OUT, "item_gold_bar.png"))

# 4. Sculpted Psikyo HUD Aerial Bomb Stock Icon (10x10 px, replaces flat 7x5 rectangle!)
hb = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
hd = ImageDraw.Draw(hb)
# Diagonal sleek navy-silver aerial bomb pointing top-left with red-gold nose & tail fins
hd.polygon([(1, 1), (4, 1), (8, 5), (8, 8), (5, 8), (1, 4)], fill=(48, 114, 206, 255), outline=(12, 18, 30, 255))
hd.line([(2, 2), (6, 6)], fill=(158, 224, 255, 255))
hd.rectangle([1, 1, 2, 2], fill=(255, 198, 54, 255))  # golden nose fuse
hd.rectangle([7, 7, 9, 9], fill=(214, 56, 44, 255))   # red stabilizer tail fins
hd.point((8, 6), fill=(214, 56, 44, 255))
hd.point((6, 8), fill=(214, 56, 44, 255))
hb.save(os.path.join(OUT, "hud_bomb_icon.png"))

# Build 6x NEAREST comparison sheet of all redesigned icons!
prev = Image.new("RGB", (640, 190), (12, 24, 42))
pd = ImageDraw.Draw(prev)
pd.text((12, 8), "REDESIGNED PSIKYO-GRADE PICKUPS & HUD BOMB ICON (6x NEAREST)", fill=(255, 232, 138))
items_prev = [
    ("WINGED P POWER (4F)", p_sheet.crop((0, 0, 22, 16))),
    ("P SHINE F2", p_sheet.crop((22, 0, 44, 16))),
    ("WINGED B BOMB (4F)", b_sheet.crop((0, 0, 22, 16))),
    ("GOLD 2000", g_sheet.crop((0, 0, 16, 11))),
    ("GOLD 500", g_sheet.crop((32, 0, 48, 11))),
    ("HUD BOMB", hb),
]
x_cur = 14
for lbl, sub in items_prev:
    s6 = sub.resize((sub.width * 6, sub.height * 6), Image.Resampling.NEAREST)
    pd.text((x_cur, 32), lbl, fill=(176, 218, 255))
    prev.paste(s6, (x_cur, 54), s6)
    x_cur += max(s6.width + 18, 86)
prev.save(os.path.join(CMP, "v5_redesigned_icons_preview.png"))
print("Redesigned P, B, Gold Bar, and HUD Bomb icons cleanly!")
