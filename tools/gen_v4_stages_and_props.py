#!/usr/bin/env python3
"""Generate Phase B multi-act terrains/props (1-1..1-4) and Phase C seamless backdrops (1-5..1-8).
All terrains strictly luminance-capped so 3-ring glowing bullets preserve high contrast (Principle #1)!
"""
import math
import os
import random
from PIL import Image, ImageDraw

OUT = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/sprites"
CMP = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/compare"
os.makedirs(OUT, exist_ok=True)
os.makedirs(CMP, exist_ok=True)

W, H = 224, 320


def pnoise(x, y, seed=0):
    # Tileable periodic pseudo-fBM along Y (and X)
    ang_y = 2.0 * math.pi * y / H
    ang_x = 2.0 * math.pi * x / W
    v = 0.0
    v += 0.50 * math.sin(ang_x * 2 + seed) * math.cos(ang_y * 2 + seed * 1.3)
    v += 0.30 * math.sin(ang_x * 4 - ang_y * 3 + seed * 2.1)
    v += 0.20 * math.cos(ang_x * 7 + ang_y * 6 - seed * 0.7)
    return v


def audit_contrast(im, name):
    # Compute median luminance vs bullet core (#fffae1, Y=0.968)
    px = list(im.getdata())
    lums = sorted((0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0 for r, g, b in px)
    med = lums[len(lums) // 2]
    ratio = (0.968 + 0.05) / (med + 0.05)
    # Check top-bottom vertical tile seam diff
    top = [im.getpixel((x, 0)) for x in range(W)]
    bot = [im.getpixel((x, H - 1)) for x in range(W)]
    seam = sum(abs(a[c] - b[c]) for a, b in zip(top, bot) for c in range(3)) / (W * 3.0)
    print(f"[TERRAIN] {name}: med_lum={med:.3f} bullet_contrast={ratio:.2f}:1 seam_diff={seam:.2f}")


# 1. Stage 1-1 Act 1: Coastal Cliffs & Harbor Bay (before transitioning into Cloud Ocean!)
im = Image.new("RGB", (W, H), (6, 36, 56))
px = im.load()
for y in range(H):
    for x in range(W):
        n = pnoise(x, y, 1.2)
        # Coastal rocky headland on left & right shores leaving central channel
        shore = min(x / 68.0, (W - 1 - x) / 68.0) + n * 0.34
        if shore < 0.72:
            if shore < 0.45:
                px[x, y] = (46, 62, 42) if n > 0 else (36, 50, 34)
            else:
                px[x, y] = (64, 72, 52) if n > 0.1 else (52, 60, 44)
        elif shore < 0.80:
            px[x, y] = (42, 86, 108)  # surf foam edge
        else:
            px[x, y] = (4, 34, 54) if n > 0 else (2, 26, 44)
# Harbor docks & coastal bunkers
d = ImageDraw.Draw(im)
for by in (44, 148, 252):
    d.rectangle([10, by, 32, by + 18], fill=(74, 78, 72), outline=(28, 32, 30))
    d.rectangle([190, by + 20, 214, by + 38], fill=(74, 78, 72), outline=(28, 32, 30))
im.save(os.path.join(OUT, "bg_stage1_bay.png"))
audit_contrast(im, "bg_stage1_bay.png")

# 2. Stage 1-4 Act 1: Ruined Urban City Streets (matching striker2.mp4 #184-#194!)
im = Image.new("RGB", (W, H), (44, 42, 44))
d = ImageDraw.Draw(im)
# Asphalt avenues + cross-streets
d.rectangle([88, 0, 136, H], fill=(34, 36, 40))
for y in range(0, H, 16):
    d.rectangle([111, y, 113, y + 8], fill=(96, 88, 62))
for sy in (64, 224):
    d.rectangle([0, sy, W, sy + 28], fill=(34, 36, 40))
# Bombed stone/brick city blocks with rubble craters
rng = random.Random(42)
for bx0, bx1 in [(6, 82), (142, 218)]:
    for by0 in (8, 100, 162, 260):
        bh = 48
        d.rectangle([bx0, by0, bx1, by0 + bh], fill=(66, 58, 52), outline=(26, 22, 20))
        d.rectangle([bx0 + 4, by0 + 4, bx1 - 4, by0 + bh - 4], fill=(54, 48, 44))
        # Rooftop skylight / crater
        cx, cy = (bx0 + bx1) // 2, by0 + bh // 2
        d.ellipse([cx - 10, cy - 8, cx + 10, cy + 8], fill=(30, 26, 24), outline=(82, 70, 58))
        for _ in range(18):
            rx, ry = rng.randint(bx0 + 2, bx1 - 2), rng.randint(by0 + 2, by0 + bh - 2)
            d.point((rx, ry), fill=(86, 76, 66))
im.save(os.path.join(OUT, "bg_stage4_city_ruins.png"))
audit_contrast(im, "bg_stage4_city_ruins.png")

# 3. Stage 1-5: Desert Military Base & Pipeline Fortress (striker2.mp4 #262-#299, darkened for >=5:1 contrast!)
im = Image.new("RGB", (W, H), (62, 50, 34))
px = im.load()
for y in range(H):
    for x in range(W):
        n = pnoise(x, y, 5.1)
        px[x, y] = (68, 54, 36) if n > 0.15 else ((56, 44, 30) if n > -0.2 else (48, 38, 26))
d = ImageDraw.Draw(im)
# Twin steel industrial pipeline trenches + launch-silo concrete pads
for tx in (38, 174):
    d.rectangle([tx, 0, tx + 14, H], fill=(46, 50, 54), outline=(24, 26, 30))
    for y in range(0, H, 16):
        d.rectangle([tx + 2, y, tx + 12, y + 3], fill=(74, 80, 86))
for sy in (48, 176):
    d.rectangle([74, sy, 150, sy + 64], fill=(56, 54, 50), outline=(28, 26, 24))
    d.ellipse([90, sy + 12, 134, sy + 52], fill=(28, 26, 28), outline=(92, 82, 64))
    d.line([(90, sy + 32), (134, sy + 32)], fill=(110, 92, 52), width=2)
im.save(os.path.join(OUT, "bg_stage5_desert_base.png"))
audit_contrast(im, "bg_stage5_desert_base.png")

# 4. Stage 1-6: Concrete Dam Spillway & Deep Emerald River (striker2.mp4 #326-#368!)
im = Image.new("RGB", (W, H), (14, 52, 46))
px = im.load()
for y in range(H):
    for x in range(W):
        n = pnoise(x, y, 6.4)
        # Forested canyon cliffs on edges, deep emerald river down center
        if x < 34 + int(n * 12) or x > W - 34 + int(n * 12):
            px[x, y] = (32, 58, 34) if n > 0 else (24, 44, 26)
        else:
            px[x, y] = (14, 56, 50) if n > 0.1 else (10, 44, 40)
d = ImageDraw.Draw(im)
# Massive horizontal concrete dam wall with white waterfall spillways!
d.rectangle([24, 124, W - 24, 162], fill=(78, 82, 84), outline=(30, 34, 38))
d.rectangle([24, 124, W - 24, 130], fill=(104, 108, 110))
for sx in (52, 96, 140):
    d.rectangle([sx, 132, sx + 26, 162], fill=(42, 48, 52))
    # Roaring white-cyan spillway foam below dam
    for wy in range(162, 224, 4):
        fade = 1.0 - (wy - 162) / 62.0
        col = (int(90 + 95 * fade), int(120 + 90 * fade), int(125 + 90 * fade))
        d.rectangle([sx + 2, wy, sx + 24, wy + 3], fill=col)
im.save(os.path.join(OUT, "bg_stage6_dam_river.png"))
audit_contrast(im, "bg_stage6_dam_river.png")

# 5. Stage 1-7: Dark Subterranean Steel Elevator Shaft & Hangar (striker2.mp4 #374-#434!)
im = Image.new("RGB", (W, H), (22, 24, 30))
d = ImageDraw.Draw(im)
# Industrial dark steel grating + twin vertical elevator rails (seam-free periodic at y=8 mod 16!)
for y in range(8, H, 16):
    d.line([(0, y), (W, y)], fill=(32, 36, 44), width=1)
for x in range(0, W, 16):
    d.line([(x, 0), (x, H)], fill=(28, 32, 40), width=1)
for rx in (18, W - 34):
    d.rectangle([rx, 0, rx + 16, H], fill=(44, 48, 56), outline=(14, 16, 20))
    for y in range(0, H, 32):
        # Diagonal hazard girder & glowing dark-red warning beacon
        d.line([(rx, y), (rx + 16, y + 16)], fill=(72, 76, 86), width=2)
        d.rectangle([rx + 5, y + 20, rx + 11, y + 26], fill=(156, 30, 32))
# Central armored hangar floor bay plates
for by in (32, 192):
    d.rectangle([52, by, W - 52, by + 96], fill=(34, 38, 46), outline=(58, 64, 74))
    d.rectangle([62, by + 10, W - 62, by + 86], fill=(26, 30, 38))
    d.line([(62, by + 48), (W - 62, by + 48)], fill=(72, 58, 32), width=2)
im.save(os.path.join(OUT, "bg_stage7_underground.png"))
audit_contrast(im, "bg_stage7_underground.png")

# 6. Stage 1-8 Act 1: Space Carrier Metallic Orbit Deck + Pure-Black Starfield (striker2.mp4 #437-#473!)
im = Image.new("RGB", (W, H), (4, 6, 14))
d = ImageDraw.Draw(im)
rng = random.Random(1945)
for _ in range(130):
    sx, sy = rng.randint(0, W - 1), rng.randint(0, H - 1)
    b = rng.choice([(70, 88, 128), (112, 134, 178), (156, 172, 204)])
    d.point((sx, sy), fill=b)
# Subtle metallic orbital carrier truss ribs along flanks
for fx in (0, W - 26):
    d.rectangle([fx, 0, fx + 26, H], fill=(28, 32, 44), outline=(52, 60, 78))
    for y in range(0, H, 32):
        d.rectangle([fx + 4, y + 4, fx + 22, y + 24], fill=(18, 22, 32), outline=(44, 52, 68))
im.save(os.path.join(OUT, "bg_stage8_space.png"))
audit_contrast(im, "bg_stage8_space.png")

# 7. Stage 1-8 Act 2 (Final Alien Core): Atmospheric Re-Entry Crimson Sky (striker2.mp4 #476-#494!)
im = Image.new("RGB", (W, H), (68, 22, 14))
px = im.load()
for y in range(H):
    for x in range(W):
        n = pnoise(x, y, 8.8)
        # Rich dark burnt-crimson atmospheric fire clouds (capped luminance for crisp white-core bullets!)
        r = int(clamp := max(42, min(116, 78 + n * 34)))
        g = int(max(14, min(48, 28 + n * 16)))
        b = int(max(10, min(28, 16 + n * 8)))
        px[x, y] = (r, g, b)
im.save(os.path.join(OUT, "bg_stage8_reentry.png"))
audit_contrast(im, "bg_stage8_reentry.png")

# 8. Story Landmark Event Props (for Stage 1-2 White Sub & Diagonal Warship, Stage 1-3 Diagonal Train!)
# A. Surfacing White Submarine (44x116, striker2.mp4 #086!)
sub = Image.new("RGBA", (44, 116), (0, 0, 0, 0))
sd = ImageDraw.Draw(sub)
sd.ellipse([6, 4, 38, 112], fill=(64, 148, 178, 140))  # foaming sea wake
sd.ellipse([10, 10, 34, 106], fill=(198, 212, 222, 255), outline=(22, 30, 40, 255))
sd.ellipse([14, 14, 30, 100], fill=(228, 238, 244, 255))
sd.rectangle([16, 42, 28, 70], fill=(148, 164, 178, 255), outline=(26, 34, 44, 255))  # conning tower
sd.rectangle([19, 46, 25, 58], fill=(64, 140, 200, 255))
sub.save(os.path.join(OUT, "prop_white_sub.png"))

# B. Diagonal Armored Rail Overpass Train (120x56, striker2.mp4 #135-#137!)
tr = Image.new("RGBA", (120, 56), (0, 0, 0, 0))
td = ImageDraw.Draw(tr)
# Diagonal bridge deck + ochre railcar bodies
for i in range(3):
    x0 = 6 + i * 36
    y0 = 32 - i * 10
    td.rectangle([x0, y0, x0 + 32, y0 + 18], fill=(154, 120, 62, 255), outline=(24, 20, 18, 255))
    td.rectangle([x0 + 4, y0 + 3, x0 + 28, y0 + 14], fill=(184, 148, 82, 255))
    td.ellipse([x0 + 11, y0 + 4, x0 + 21, y0 + 14], fill=(66, 72, 78, 255), outline=(20, 22, 26, 255))
tr.save(os.path.join(OUT, "prop_overpass_train.png"))

print("Generated all Phase B & C backdrops and landmark props cleanly!")
