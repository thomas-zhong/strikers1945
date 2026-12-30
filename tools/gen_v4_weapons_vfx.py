#!/usr/bin/env python3
"""Phase A.1: Generate distinct high-energy pixel-art main shots for all 6 fighters,
muzzle flash, P-38 green charge laser, and animated pixel-art bomb/charge spritesheets.
100% locked to 224x320 grid (binary/crisp pixel edges, zero vector blur).
"""
import math
import os
from PIL import Image, ImageDraw

OUT = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/sprites"
CMP = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/compare"
os.makedirs(OUT, exist_ok=True)
os.makedirs(CMP, exist_ok=True)


def make_plasma_bolt(w, h, outer, mid, core, tail):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx = (w - 1) * 0.5
    for y in range(h):
        for x in range(w):
            dx = abs(x - cx) / max(1.0, w * 0.5)
            # Rounded spearhead top, tapered fiery tail bottom
            if y < 3:
                rad = (3 - y) * 0.28 + dx
                if rad > 1.05:
                    continue
            elif y >= h - 3:
                t = (y - (h - 3)) / 3.0
                if dx > 1.0 - t * 0.65:
                    continue
            if dx > 0.96:
                continue
            if y >= h - 3:
                px[x, y] = (*tail, 235)
            elif dx <= 0.36 and y >= 1 and y < h - 3:
                px[x, y] = (*core, 255)
            elif dx <= 0.72:
                px[x, y] = (*mid, 255)
            else:
                px[x, y] = (*outer, 255)
    return im


# 1. Six unmistakable per-fighter main-shot sprites (matching striker.mp4 / striker2.mp4!)
# P-38: Thick violet-blue plasma bolt (iconic striker2.mp4 Lightning thick purple beam!)
make_plasma_bolt(10, 18, (88, 36, 210), (168, 108, 255), (244, 236, 255), (120, 64, 240)).save(
    os.path.join(OUT, "bullet_vulcan_p38.png"))

# P-51: Crisp high-velocity cyan-white arcade machine-gun energy chain
make_plasma_bolt(8, 16, (20, 124, 224), (78, 212, 255), (242, 254, 255), (42, 162, 240)).save(
    os.path.join(OUT, "bullet_vulcan_p51.png"))

# Spitfire: Luminous lime-gold pulse bolt (pairs with orange thermal napalm missiles)
make_plasma_bolt(8, 15, (186, 122, 16), (255, 204, 52), (255, 254, 220), (235, 110, 24)).save(
    os.path.join(OUT, "bullet_vulcan_spitfire.png"))

# Bf-109: Chunky vivid EMERALD plasma slug (matching striker.mp4 02:23 emerald columns!)
make_plasma_bolt(9, 17, (16, 142, 68), (58, 232, 116), (226, 255, 234), (24, 178, 86)).save(
    os.path.join(OUT, "bullet_vulcan_bf109.png"))

# A6M Zero: Rapid bright gold-white spread tracer
make_plasma_bolt(7, 14, (198, 92, 18), (255, 186, 48), (255, 252, 216), (228, 72, 24)).save(
    os.path.join(OUT, "bullet_vulcan_zero.png"))

# J7W Shinden: Heavy wide jade-cyan armor-piercing energy slug
make_plasma_bolt(10, 18, (18, 138, 124), (66, 232, 198), (232, 255, 248), (36, 178, 164)).save(
    os.path.join(OUT, "bullet_vulcan_shinden.png"))

# P-38 Locked Wingman Charge Laser (vivid neon-green vertical bolt from striker.mp4 00:44!)
make_plasma_bolt(7, 22, (16, 164, 56), (82, 252, 118), (236, 255, 238), (38, 206, 82)).save(
    os.path.join(OUT, "bullet_p38_green_laser.png"))

# 2. Crisp 2-frame pixel Muzzle Flash (16x12 per frame -> 32x12 sheet)
mf = Image.new("RGBA", (32, 12), (0, 0, 0, 0))
d = ImageDraw.Draw(mf)
# Frame 0: bright compact star
d.polygon([(8, 0), (11, 5), (15, 6), (11, 8), (8, 11), (5, 8), (1, 6), (5, 5)], fill=(255, 184, 48, 245))
d.polygon([(8, 2), (10, 6), (8, 9), (6, 6)], fill=(255, 254, 228, 255))
# Frame 1: wider twin flash burst
d.ellipse([18, 2, 30, 10], fill=(255, 140, 32, 225))
d.ellipse([20, 3, 28, 9], fill=(255, 248, 196, 255))
mf.save(os.path.join(OUT, "vfx_muzzle_flash.png"))

# 3. P-51 Spinning Metallic-Cyan Bullet-Clearing Shield (4 frames x 56x56 = 224x56)
sh_sheet = Image.new("RGBA", (56 * 4, 56), (0, 0, 0, 0))
for f in range(4):
    fr = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
    px = fr.load()
    cx, cy = 27.5, 27.5
    phase = f * (math.pi / 4.0)
    for y in range(56):
        for x in range(56):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Outer razor ring (r 21..26) + rotating 4-blade energy arcs + inner glowing core ring
            blade = math.sin(ang * 4.0 + phase * 2.0)
            if 22.0 <= r <= 26.5:
                if blade > 0.15:
                    px[x, y] = (232, 254, 255, 255)
                elif blade > -0.45:
                    px[x, y] = (64, 212, 255, 235)
                else:
                    px[x, y] = (22, 118, 210, 190)
            elif 17.5 <= r < 22.0 and blade > 0.30:
                px[x, y] = (146, 238, 255, 200)
            elif 11.0 <= r <= 14.5:
                if math.cos(ang * 4.0 - phase * 2.0) > 0.0:
                    px[x, y] = (255, 244, 152, 220)
                else:
                    px[x, y] = (54, 184, 240, 175)
            # 4 spinning metallic wingman blades
            for k in range(4):
                ba = phase + k * math.pi * 0.5
                bx, by = cx + math.cos(ba) * 20.0, cy + math.sin(ba) * 20.0
                if abs(x - bx) <= 2.6 and abs(y - by) <= 2.6:
                    px[x, y] = (248, 252, 255, 255) if (abs(x - bx) <= 1.2 and abs(y - by) <= 1.2) else (44, 154, 235, 255)
    sh_sheet.paste(fr, (f * 56, 0))
sh_sheet.save(os.path.join(OUT, "vfx_p51_shield_sheet.png"))

# 4. Spitfire Pixel-Art Flame Blade (4 frames x 48x160 = 192x160) — roaring layered fire column!
fb_sheet = Image.new("RGBA", (48 * 4, 160), (0, 0, 0, 0))
for f in range(4):
    fr = Image.new("RGBA", (48, 160), (0, 0, 0, 0))
    px = fr.load()
    for y in range(160):
        # Taper slightly at very bottom ignition point, roar wide upward
        t_bot = min(1.0, (160 - y) / 28.0)
        wobble = math.sin(y * 0.16 + f * 1.57) * 3.2 + math.cos(y * 0.31 - f * 2.1) * 1.8
        half_w = (12.0 + 9.0 * t_bot) + math.sin(y * 0.11 + f * 1.57) * 2.5
        for x in range(48):
            dx = abs((x - 23.5) - wobble * 0.45)
            edge_noise = math.sin(y * 0.42 + x * 0.55 + f * 1.57) * 1.8
            dnorm = (dx + edge_noise) / max(1.0, half_w)
            if dnorm > 1.0:
                continue
            if dnorm < 0.30:
                px[x, y] = (255, 254, 224, 255)  # incandescent white-yellow core
            elif dnorm < 0.58:
                px[x, y] = (255, 212, 58, 250)   # bright solar gold
            elif dnorm < 0.82:
                px[x, y] = (255, 108, 22, 235)   # vivid orange fire
            else:
                px[x, y] = (182, 34, 14, 200)    # crisp crimson flame contour
    fb_sheet.paste(fr, (f * 48, 0))
fb_sheet.save(os.path.join(OUT, "vfx_flame_blade_sheet.png"))

# 5. Zero Kamikaze Electric-Blue Lightning & Blazing Cyclone (4 frames x 160x160 = 640x160)
kz_sheet = Image.new("RGBA", (160 * 4, 160), (0, 0, 0, 0))
for f in range(4):
    fr = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    dr = ImageDraw.Draw(fr)
    cx, cy = 80, 80
    # Outer swirling fiery-emerald wind bands (pixel-stepped thick spirals)
    for arm in range(4):
        base_a = f * (math.pi / 2.0) + arm * (math.pi / 2.0)
        pts = []
        for s in range(28):
            r = 12.0 + s * 2.45
            a = base_a + s * 0.20
            pts.append((int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)))
        for i in range(len(pts) - 1):
            col_out = (36, 168, 255, 230) if arm % 2 == 0 else (255, 132, 32, 220)
            col_in = (230, 252, 255, 255) if arm % 2 == 0 else (255, 242, 160, 255)
            dr.line([pts[i], pts[i + 1]], fill=col_out, width=5)
            dr.line([pts[i], pts[i + 1]], fill=col_in, width=2)
    # Jagged electric blue lightning bolts radiating across screen (matching striker.mp4 02:49!)
    for b in range(6):
        ang = f * 0.65 + b * (math.pi / 3.0)
        lx, ly = cx, cy
        for seg in range(7):
            rad = (seg + 1) * 11.0
            jitter = math.sin(seg * 2.7 + b * 1.9 + f * 3.1) * 11.0
            nx = int(cx + math.cos(ang) * rad - math.sin(ang) * jitter)
            ny = int(cy + math.sin(ang) * rad + math.cos(ang) * jitter)
            dr.line([(lx, ly), (nx, ny)], fill=(48, 182, 255, 255), width=4)
            dr.line([(lx, ly), (nx, ny)], fill=(238, 252, 255, 255), width=2)
            lx, ly = nx, ny
    kz_sheet.paste(fr, (f * 160, 0))
kz_sheet.save(os.path.join(OUT, "vfx_kamikaze_sheet.png"))

# 6. J7W Shinden True Katana Crescent Slash Wave (4 frames x 192x160 = 768x160, matching 03:20!)
kt_sheet = Image.new("RGBA", (192 * 4, 160), (0, 0, 0, 0))
for f in range(4):
    fr = Image.new("RGBA", (192, 160), (0, 0, 0, 0))
    px = fr.load()
    # Huge sweeping silver-cyan-crimson samurai crescent energy wave slicing upward/diagonally!
    prog = f / 3.0
    cy_arc = 128.0 - prog * 54.0
    for y in range(160):
        for x in range(192):
            nx = (x - 96.0) / 86.0
            if abs(nx) > 1.0:
                continue
            # Crescent blade curve
            curve_y = cy_arc + (nx * nx) * 44.0 - nx * 16.0
            dy = y - curve_y
            thick = (1.0 - nx * nx * 0.78) * (24.0 - prog * 5.0)
            if -4.0 <= dy <= thick:
                rel = (dy + 4.0) / max(1.0, thick + 4.0)
                if rel < 0.28:
                    px[x, y] = (255, 255, 255, 255)      # razor pure-white leading edge
                elif rel < 0.56:
                    px[x, y] = (146, 232, 255, 250)      # steel-cyan katana gleam
                elif rel < 0.80:
                    px[x, y] = (176, 86, 255, 225)       # violet spiritual energy aura
                else:
                    px[x, y] = (232, 42, 74, 195)        # crimson samurai slash wake
    kt_sheet.paste(fr, (f * 192, 0))
kt_sheet.save(os.path.join(OUT, "vfx_katana_sheet.png"))

# 7. Billowing White Steam/Smoke Burst Sheet (4 frames x 64x64 = 256x64, for Stage 1-3 Train & Zero!)
sm_sheet = Image.new("RGBA", (64 * 4, 64), (0, 0, 0, 0))
for f in range(4):
    fr = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    dr = ImageDraw.Draw(fr)
    grow = 0.65 + f * 0.14
    alpha = int(240 - f * 48)
    blobs = [(32, 32, 16), (22, 28, 12), (42, 30, 12), (28, 40, 11), (38, 22, 10)]
    for bx, by, br in blobs:
        r = int(br * grow)
        dr.ellipse([bx - r, by - r, bx + r, by + r], fill=(168, 182, 196, alpha))
    for bx, by, br in blobs:
        r = int(br * grow * 0.72)
        dr.ellipse([bx - r - 1, by - r - 1, bx + r - 1, by + r - 1], fill=(232, 240, 246, alpha))
    sm_sheet.paste(fr, (f * 64, 0))
sm_sheet.save(os.path.join(OUT, "vfx_smoke_burst_sheet.png"))

# Preview sheet of all new Phase A.1 weapon/VFX assets
prev = Image.new("RGB", (620, 260), (10, 22, 38))
d = ImageDraw.Draw(prev)
d.text((10, 6), "PHASE A.1 PIXEL WEAPONS & SPECIAL VFX", fill=(255, 234, 138))
shots = [
    ("P38", "bullet_vulcan_p38.png"),
    ("P51", "bullet_vulcan_p51.png"),
    ("SPIT", "bullet_vulcan_spitfire.png"),
    ("BF109", "bullet_vulcan_bf109.png"),
    ("ZERO", "bullet_vulcan_zero.png"),
    ("SHIN", "bullet_vulcan_shinden.png"),
    ("P38CHG", "bullet_p38_green_laser.png"),
]
for i, (lbl, fn) in enumerate(shots):
    im = Image.open(os.path.join(OUT, fn)).convert("RGBA")
    im3 = im.resize((im.width * 3, im.height * 3), Image.Resampling.NEAREST)
    x = 16 + i * 52
    d.text((x, 26), lbl, fill=(180, 220, 255))
    prev.paste(im3, (x + 4, 42), im3)

# Show frame 1 of Shield, Flame Blade, Kamikaze, Katana
sh0 = sh_sheet.crop((56, 0, 112, 56)).resize((112, 112), Image.Resampling.NEAREST)
prev.paste(sh0, (16, 124), sh0)
fb0 = fb_sheet.crop((48, 0, 96, 160))
prev.paste(fb0, (148, 96), fb0)
kz0 = kz_sheet.crop((160, 0, 320, 160)).resize((140, 140), Image.Resampling.NEAREST)
prev.paste(kz0, (216, 112), kz0)
kt0 = kt_sheet.crop((192, 0, 384, 160)).resize((180, 150), Image.Resampling.NEAREST)
prev.paste(kt0, (380, 104), kt0)
prev.save(os.path.join(CMP, "v4_phaseA1_vfx_preview.png"))
print("Generated Phase A.1 weapon & pixel VFX spritesheets cleanly.")
