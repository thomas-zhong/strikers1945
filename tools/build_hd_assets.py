#!/usr/bin/env python3
"""Master 4x HD Asset Pipeline for Strikers 1945 Godot (iPhone 16 & Android HD Edition).
Generates every sprite at exact 4x logical texel density (ASSET_SCALE = 4.0) with:
- LANCZOS resampling + metallic contrast polish + crisp dark rim outlines on all Blender 3D aircraft & 16 Bosses
- Soft feathered drop shadows matching top-left directional light (+13.75%W, +7.50%H)
- 12 seamless 896x1280 painterly HD backdrops + volumetric cumulus clouds (audited >= 5:1 bullet contrast!)
- Smooth glowing 3-ring enemy bullets, HD player plasma/missiles, volumetric explosions & special VFX
- Sculpted metallic winged P/B/Gold pickups, brushed-chrome Title Logo, 1024x1024 App Icon & HD Launch Splash
"""
import math
import os
import random
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = "/home/thomas/Workspaces/helloworld/strikers1945-godot"
REF = os.path.join(ROOT, "reference")
OUT = os.path.join(ROOT, "assets/sprites")
ASSETS = os.path.join(ROOT, "assets")
CMP = os.path.join(REF, "compare")
FONT_BOLD = os.path.join(ASSETS, "fonts/title_bold.ttf")
FONT_NARROW = os.path.join(ASSETS, "fonts/hud_bold.ttf")
os.makedirs(OUT, exist_ok=True)
os.makedirs(CMP, exist_ok=True)

S = 4  # Unified 4x HD texel density


# =========================================================================
# Utilities: Rim Outline, Soft Shadow, Contrast Audit, Periodic Value Noise
# =========================================================================
def polish_blender_sprite(raw_im, target_w, target_h, rim_px=2, contrast=1.14, color=1.12, sharp=1.22):
    """Downsample high-res Blender RGBA render via LANCZOS, boost metallic crispness, add clean dark rim."""
    im = raw_im.convert("RGBA")
    if im.size != (target_w, target_h):
        im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Enhance RGB while preserving clean alpha
    r, g, b, a = im.split()
    rgb = Image.merge("RGB", (r, g, b))
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    rgb = ImageEnhance.Color(rgb).enhance(color)
    rgb = ImageEnhance.Sharpness(rgb).enhance(sharp)
    im = Image.merge("RGBA", (*rgb.split(), a))

    if rim_px > 0:
        # Subtle dark steel anti-aliased rim outline (crisp readability over every terrain!)
        k = rim_px * 2 + 1
        dilated = a.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(0.6))
        rim_col = Image.new("RGBA", (target_w, target_h), (14, 18, 26, 255))
        rim_col.putalpha(dilated.point(lambda v: min(230, int(v * 0.92))))
        im = Image.alpha_composite(rim_col, im)
    return im


def make_soft_shadow(raw_im, sw, sh):
    """Build smooth feathered silhouette shadow (50% size of sprite, matching top-left altitude light)."""
    a = raw_im.convert("RGBA").split()[3]
    a = a.resize((sw, sh), Image.Resampling.LANCZOS)
    a = a.filter(ImageFilter.GaussianBlur(1.4))
    sh_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sh_im.putalpha(a.point(lambda v: min(255, int(v * 1.10))))
    return sh_im


def rel_lum(rgb):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * c(rgb[0]) + 0.7152 * c(rgb[1]) + 0.0722 * c(rgb[2])


def contrast_ratio(c1, c2):
    l1, l2 = rel_lum(c1), rel_lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def audit_backdrop(im, filename):
    path = os.path.join(OUT, filename)
    im.save(path, optimize=True)
    # Fast subsample audit
    small = im.resize((224, 320), Image.Resampling.BILINEAR)
    px = small.load()
    lums = sorted(rel_lum(px[x, y]) for y in range(0, 320, 2) for x in range(0, 224, 2))
    med_l = lums[len(lums) // 2]
    cr = (rel_lum((255, 250, 225)) + 0.05) / (med_l + 0.05)
    ipx = im.load()
    w, h = im.size
    seam = sum(abs(ipx[x, 0][c] - ipx[x, h - 1][c]) for x in range(0, w, 2) for c in range(3)) / (w * 1.5)
    print(f"[HD_BG] {filename:28s} {w}x{h} bullet_contrast={cr:5.2f}:1 seam={seam:4.2f}")


def hash2(ix, iy, px, py, seed=0):
    ix %= px
    iy %= py
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) ^ (ix * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def build_periodic_noise_grid(w, h, gx, gy, seed=0):
    """Fast 2D periodic smoothstep value noise grid (pure Python, precomputed row-wise)."""
    xs = []
    for x in range(w):
        fx = (x / w) * gx
        ix = int(math.floor(fx))
        tx = fx - ix
        ux = tx * tx * (3.0 - 2.0 * tx)
        xs.append((ix, ix + 1, ux))
    grid = []
    for y in range(h):
        fy = (y / h) * gy
        iy = int(math.floor(fy))
        ty = fy - iy
        uy = ty * ty * (3.0 - 2.0 * ty)
        row = []
        iy1 = iy + 1
        for ix, ix1, ux in xs:
            v00 = hash2(ix, iy, gx, gy, seed)
            v10 = hash2(ix1, iy, gx, gy, seed)
            v01 = hash2(ix, iy1, gx, gy, seed)
            v11 = hash2(ix1, iy1, gx, gy, seed)
            a = v00 + (v10 - v00) * ux
            b = v01 + (v11 - v01) * ux
            row.append(a + (b - a) * uy)
        grid.append(row)
    return grid


def lerp_rgb(c0, c1, t):
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return (
        int(c0[0] + (c1[0] - c0[0]) * t),
        int(c0[1] + (c1[1] - c0[1]) * t),
        int(c0[2] + (c1[2] - c0[2]) * t),
    )


# =========================================================================
# 1. All 6 Playable Fighters, Enemies, 3D Tank, and 16 HD Bosses
# =========================================================================
def build_aircraft_and_bosses():
    # A. 6 Playable Fighters (560x128 sheet + 280x64 soft shadow) from 8x Blender renders (224x256)!
    fw, fh = 28 * S, 32 * S
    sw, sh = 14 * S, 16 * S
    fighter_sources = [
        ("p51",      os.path.join(REF, "tmp_p51"),       "bank_%d.png"),
        ("p38",      os.path.join(REF, "tmp_units"),     "p38_bank_%d.png"),
        ("spitfire", os.path.join(REF, "tmp_4fighters"), "spitfire_bank_%d.png"),
        ("bf109",    os.path.join(REF, "tmp_4fighters"), "bf109_bank_%d.png"),
        ("zero",     os.path.join(REF, "tmp_4fighters"), "zero_bank_%d.png"),
        ("shinden",  os.path.join(REF, "tmp_4fighters"), "shinden_bank_%d.png"),
    ]
    for fid, folder, pat in fighter_sources:
        sheet = Image.new("RGBA", (fw * 5, fh), (0, 0, 0, 0))
        shad = Image.new("RGBA", (sw * 5, sh), (0, 0, 0, 0))
        for i in range(5):
            raw = Image.open(os.path.join(folder, pat % i)).convert("RGBA")
            fr = polish_blender_sprite(raw, fw, fh, rim_px=2, contrast=1.16, color=1.15, sharp=1.25)
            sd = make_soft_shadow(raw, sw, sh)
            sheet.paste(fr, (i * fw, 0))
            shad.paste(sd, (i * sw, 0))
        sheet.save(os.path.join(OUT, f"player_{fid}_sheet.png"), optimize=True)
        shad.save(os.path.join(OUT, f"player_{fid}_shadow.png"), optimize=True)
    print("[HD_UNITS] Built 6/6 4x HD player fighter sheets (560x128) & soft shadows")

    # B. Standard Enemies & Boss Turret from high-res Blender sources
    u_dir = os.path.join(REF, "tmp_units")
    ef_raw = Image.open(os.path.join(u_dir, "enemy_fighter.png")).convert("RGBA")
    polish_blender_sprite(ef_raw, 18 * S, 18 * S, rim_px=2).save(os.path.join(OUT, "enemy_fighter.png"), optimize=True)
    make_soft_shadow(ef_raw, 10 * S, 10 * S).save(os.path.join(OUT, "enemy_fighter_shadow.png"), optimize=True)

    eb_raw = Image.open(os.path.join(u_dir, "enemy_bomber.png")).convert("RGBA")
    polish_blender_sprite(eb_raw, 72 * S, 56 * S, rim_px=2).save(os.path.join(OUT, "enemy_bomber.png"), optimize=True)
    make_soft_shadow(eb_raw, 36 * S, 28 * S).save(os.path.join(OUT, "enemy_bomber_shadow.png"), optimize=True)

    eg_raw = Image.open(os.path.join(u_dir, "enemy_gunboat.png")).convert("RGBA")
    # Add crisp foamy sea wake behind gunboat before compositing
    eg_pol = polish_blender_sprite(eg_raw, 32 * S, 44 * S, rim_px=2)
    wake = Image.new("RGBA", (32 * S, 44 * S), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wake)
    wd.ellipse([26, 8, 102, 168], fill=(92, 188, 224, 72))
    wd.ellipse([36, 16, 92, 158], fill=(168, 228, 248, 95))
    wake = wake.filter(ImageFilter.GaussianBlur(3.0))
    Image.alpha_composite(wake, eg_pol).save(os.path.join(OUT, "enemy_gunboat.png"), optimize=True)

    tur_raw = Image.open(os.path.join(REF, "tmp_boss/boss1_turret.png")).convert("RGBA")
    polish_blender_sprite(tur_raw, 36 * S, 36 * S, rim_px=2).save(os.path.join(OUT, "boss1_turret.png"), optimize=True)

    # C. 3D Blender HD Tank Body (112x128) + Tank Turret (72x96)
    hd_boss_dir = os.path.join(REF, "tmp_all8_bosses_hd")
    tb_raw = Image.open(os.path.join(hd_boss_dir, "tank_body.png")).convert("RGBA")
    tt_raw = Image.open(os.path.join(hd_boss_dir, "tank_turret.png")).convert("RGBA")
    polish_blender_sprite(tb_raw, 28 * S, 32 * S, rim_px=2, contrast=1.18).save(os.path.join(OUT, "tank_body.png"), optimize=True)
    polish_blender_sprite(tt_raw, 18 * S, 24 * S, rim_px=2, contrast=1.18).save(os.path.join(OUT, "tank_turret.png"), optimize=True)
    print("[HD_UNITS] Built 4x HD enemies, gunboat, boss turret, and 3D PBR tank")

    # D. All 16 HD Bosses (exact 4x logical boxes, zero quantization posterization, soft feathered shadows!)
    BOSS_SPECS = [
        ("boss1_form1", "boss1_form1.png",       "boss1_form1_shadow.png", (196 * S, 90 * S)),
        ("boss1_form2", "boss1_form2_mecha.png", "boss1_form2_shadow.png", (164 * S, 108 * S)),
        ("boss2_form1", "boss2_form1.png",       "boss2_form1_shadow.png", (108 * S, 162 * S)),
        ("boss2_form2", "boss2_form2.png",       "boss2_form2_shadow.png", (146 * S, 112 * S)),
        ("boss3_form1", "boss3_form1.png",       "boss3_form1_shadow.png", (98 * S,  164 * S)),
        ("boss3_form2", "boss3_form2.png",       "boss3_form2_shadow.png", (150 * S, 112 * S)),
        ("boss4_form1", "boss4_form1.png",       "boss4_form1_shadow.png", (116 * S, 162 * S)),
        ("boss4_form2", "boss4_form2.png",       "boss4_form2_shadow.png", (148 * S, 112 * S)),
        ("boss5_form1", "boss5_form1.png",       "boss5_form1_shadow.png", (156 * S, 118 * S)),
        ("boss5_form2", "boss5_form2.png",       "boss5_form2_shadow.png", (152 * S, 114 * S)),
        ("boss6_form1", "boss6_form1.png",       "boss6_form1_shadow.png", (130 * S, 152 * S)),
        ("boss6_form2", "boss6_form2.png",       "boss6_form2_shadow.png", (146 * S, 126 * S)),
        ("boss7_form1", "boss7_form1.png",       "boss7_form1_shadow.png", (156 * S, 124 * S)),
        ("boss7_form2", "boss7_form2.png",       "boss7_form2_shadow.png", (154 * S, 116 * S)),
        ("boss8_form1", "boss8_form1.png",       "boss8_form1_shadow.png", (156 * S, 134 * S)),
        ("boss8_form2", "boss8_form2.png",       "boss8_form2_shadow.png", (166 * S, 144 * S)),
    ]
    for src_key, out_fn, shad_fn, (tw, th) in BOSS_SPECS:
        raw = Image.open(os.path.join(hd_boss_dir, f"{src_key}.png")).convert("RGBA")
        bbox = raw.getbbox()
        if bbox:
            raw = raw.crop(bbox)
        pad = 6
        scale = min((tw - pad * 2) / raw.width, (th - pad * 2) / raw.height)
        nw = max(32, int(round(raw.width * scale)))
        nh = max(32, int(round(raw.height * scale)))
        canvas = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
        resized = raw.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas.paste(resized, (pad, pad))
        boss_hd = polish_blender_sprite(canvas, canvas.width, canvas.height, rim_px=2, contrast=1.15, color=1.14, sharp=1.22)
        boss_shad = make_soft_shadow(canvas, max(16, canvas.width // 2), max(16, canvas.height // 2))
        boss_hd.save(os.path.join(OUT, out_fn), optimize=True)
        boss_shad.save(os.path.join(OUT, shad_fn), optimize=True)
    print("[HD_BOSSES] Built all 16/16 4x HD Boss sprites & soft feathered shadows!")


# =========================================================================
# 2. All 12 Seamless 896x1280 HD Backdrops + Clouds + Story Props
# =========================================================================
def _gen_bg_task(kind):
    # Compute rich organic base at 448x640 then sharpen/upscale to 896x1280 + crisp 4x architectural overlays!
    W, H = 448, 640
    FW, FH = 896, 1280

    if kind == "ocean":
        n1 = build_periodic_noise_grid(W, H, 7, 10, 1)
        n2 = build_periodic_noise_grid(W, H, 14, 20, 2)
        n3 = build_periodic_noise_grid(W, H, 28, 40, 3)
        sw1 = build_periodic_noise_grid(W, H, 10, 34, 4)
        sw2 = build_periodic_noise_grid(W, H, 24, 84, 5)
        tr = build_periodic_noise_grid(W, H, 38, 54, 6)
        LOBES = [
            (72, 152, 52, 44, 1.05), (116, 184, 48, 52, 1.00), (84, 216, 44, 36, 0.90), (148, 156, 32, 28, 0.72),
            (352, 448, 60, 52, 1.10), (312, 492, 48, 44, 0.95), (388, 508, 44, 48, 0.92), (336, 404, 36, 32, 0.78),
            (368, 104, 34, 30, 0.88), (392, 124, 26, 24, 0.72),
        ]
        elev = [[0.0] * W for _ in range(H)]
        for y in range(H):
            row = elev[y]
            for x in range(W):
                tot = 0.0
                for cx, cy, rx, ry, wgt in LOBES:
                    dy = y - cy
                    if dy > H * 0.5: dy -= H
                    elif dy < -H * 0.5: dy += H
                    d2 = ((x - cx) / rx) ** 2 + (dy / ry) ** 2
                    if d2 < 6.0:
                        tot += wgt * math.exp(-d2 * 1.15)
                fb = 0.55 * n1[y][x] + 0.30 * n2[y][x] + 0.15 * n3[y][x] - 0.5
                row[x] = tot + fb * 0.44 - 0.52

        im = Image.new("RGB", (W, H), (1, 35, 57))
        px = im.load()
        for y in range(H):
            ym, yp = (y - 1) % H, (y + 1) % H
            er = elev[y]
            for x in range(W):
                e = er[x]
                if e <= -0.10:
                    sv = sw1[y][x] * 0.62 + sw2[y][x] * 0.38
                    # Rich smooth ocean swell shading with subtle crisp crest shimmer
                    c = lerp_rgb((0, 20, 36), (4, 40, 66), sv * 1.2)
                    if sv > 0.72:
                        c = lerp_rgb(c, (18, 72, 104), (sv - 0.72) / 0.28)
                    px[x, y] = c
                elif e <= 0.0:
                    t = (e + 0.10) / 0.10
                    foam = 1.0 if (e > -0.026 and sw2[y][x] > 0.42) else 0.0
                    c = lerp_rgb((6, 52, 76), (18, 86, 106), t)
                    if foam > 0.5:
                        c = lerp_rgb(c, (72, 130, 152), 0.78)
                    px[x, y] = c
                else:
                    xm, xp = (x - 1) % W, (x + 1) % W
                    lit = (er[xp] - er[xm]) + (elev[yp][x] - elev[ym][x])
                    lt = max(0.0, min(1.0, 0.5 + lit * 26.0))
                    if e < 0.085:
                        px[x, y] = lerp_rgb((84, 70, 52), (138, 120, 92), lt)
                    elif e < 0.20:
                        px[x, y] = lerp_rgb((38, 46, 40), (88, 96, 86), lt)
                    else:
                        tl = (tr[y][xp] - tr[y][xm]) + (tr[yp][x] - tr[ym][x])
                        ct = max(0.0, min(1.0, 0.45 + tl * 6.5 + lit * 16.0 + (tr[y][x] - 0.5) * 0.6))
                        px[x, y] = lerp_rgb((24, 42, 34), (78, 108, 86), ct)
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        # Crisp 4x concrete WWII harbor pier & coastal bunker on Island 2
        d = ImageDraw.Draw(im)
        d.rectangle([528, 944, 616, 976], fill=(76, 84, 82), outline=(28, 34, 38), width=3)
        d.line([(530, 947), (614, 947)], fill=(122, 128, 122), width=3)
        for bx in range(536, 612, 16):
            d.line([(bx, 948), (bx, 972)], fill=(54, 60, 60), width=2)
        d.rectangle([612, 938, 650, 982], fill=(64, 72, 68), outline=(24, 30, 32), width=3)
        d.ellipse([620, 948, 642, 970], fill=(42, 48, 48), outline=(106, 114, 108), width=2)
        audit_backdrop(im, "bg_ocean_tile.png")

    elif kind == "clouds":
        n1 = build_periodic_noise_grid(W, H, 6, 8, 11)
        n2 = build_periodic_noise_grid(W, H, 12, 16, 12)
        n3 = build_periodic_noise_grid(W, H, 24, 32, 13)
        n4 = build_periodic_noise_grid(W, H, 48, 64, 14)
        wx_g = build_periodic_noise_grid(W, H, 8, 12, 15)
        wy_g = build_periodic_noise_grid(W, H, 8, 12, 16)
        PUFFS = [
            (72, 88, 116, 60, 0.92), (192, 120, 112, 56, 0.85), (332, 92, 124, 64, 0.96), (392, 152, 92, 52, 0.82),
            (336, 396, 128, 68, 0.98), (224, 428, 112, 60, 0.88), (96, 452, 124, 68, 0.95), (44, 508, 96, 52, 0.80),
            (376, 612, 104, 52, 0.80), (148, 292, 88, 44, 0.66),
        ]
        dens = [[0.0] * W for _ in range(H)]
        for y in range(H):
            row = dens[y]
            for x in range(W):
                wx = x + (wx_g[y][x] - 0.5) * 48.0
                wy = y + (wy_g[y][x] - 0.5) * 48.0
                tot = 0.0
                for cx, cy, rx, ry, wgt in PUFFS:
                    dy = wy - cy
                    if dy > H * 0.5: dy -= H
                    elif dy < -H * 0.5: dy += H
                    d2 = ((wx - cx) / rx) ** 2 + (dy / ry) ** 2
                    if d2 < 6.5:
                        tot += wgt * math.exp(-d2 * 1.05)
                fb = 0.45 * n1[y][x] + 0.28 * n2[y][x] + 0.17 * n3[y][x] + 0.10 * n4[y][x]
                row[x] = tot * (0.65 + 0.70 * fb) + (fb - 0.45) * 0.52 - 0.50

        # Initialize transparent pixels with cloud RGB (zero dark LANCZOS/bilinear edge fringes!)
        im = Image.new("RGBA", (W, H), (124, 138, 148, 0))
        px = im.load()
        for y in range(H):
            ym, yp = (y - 1) % H, (y + 1) % H
            dr = dens[y]
            for x in range(W):
                dval = dr[x]
                if dval <= 0.0:
                    continue
                t = min(1.0, dval / 0.72)
                sa = t * t * (3.0 - 2.0 * t)
                ab = int(round(sa * 225.0))
                if ab < 2:
                    continue
                xm, xp = (x - 1) % W, (x + 1) % W
                gx = dr[xp] - dr[xm]
                gy = dens[yp][x] - dens[ym][x]
                lit = max(0.0, min(1.0, 0.54 + (gx + gy) * 14.0 + (sa - 0.4) * 0.42))
                if lit >= 0.5:
                    col = lerp_rgb((128, 142, 154), (178, 188, 198), (lit - 0.5) * 2.0)
                else:
                    col = lerp_rgb((82, 98, 112), (128, 142, 154), lit * 2.0)
                px[x, y] = (*col, ab)
        # BILINEAR avoids negative LANCZOS ringing halos on translucent volumetric clouds!
        im = im.resize((FW, FH), Image.Resampling.BILINEAR)
        im.save(os.path.join(OUT, "bg_clouds_tile.png"), optimize=True)
        print("[HD_BG] bg_clouds_tile.png           896x1280 RGBA volumetric clouds")

    elif kind == "stage1_bay":
        n1 = build_periodic_noise_grid(W, H, 8, 12, 21)
        n2 = build_periodic_noise_grid(W, H, 20, 28, 22)
        sw = build_periodic_noise_grid(W, H, 12, 40, 23)
        im = Image.new("RGB", (W, H), (4, 34, 54))
        px = im.load()
        for y in range(H):
            for x in range(W):
                nv = n1[y][x] * 0.65 + n2[y][x] * 0.35 - 0.5
                shore = min(x / 136.0, (W - 1 - x) / 136.0) + nv * 0.52
                if shore < 0.72:
                    t = max(0.0, min(1.0, (shore / 0.72)))
                    base = lerp_rgb((34, 52, 34), (66, 76, 54), t)
                    px[x, y] = lerp_rgb(base, (82, 92, 66), max(0.0, nv + 0.3))
                elif shore < 0.79:
                    px[x, y] = lerp_rgb((24, 68, 92), (74, 128, 150), sw[y][x])
                else:
                    px[x, y] = lerp_rgb((2, 24, 42), (10, 48, 74), sw[y][x])
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        for by in (176, 592, 1008):
            for bx, off_y in ((36, 0), (756, 80)):
                y0 = (by + off_y) % (FH - 90)
                d.rectangle([bx, y0, bx + 92, y0 + 72], fill=(70, 76, 70), outline=(24, 28, 26), width=3)
                d.rectangle([bx + 10, y0 + 10, bx + 82, y0 + 62], fill=(56, 62, 58), outline=(96, 102, 94), width=2)
                d.ellipse([bx + 30, y0 + 20, bx + 62, y0 + 52], fill=(38, 42, 42), outline=(108, 114, 106), width=2)
        audit_backdrop(im, "bg_stage1_bay.png")

    elif kind == "stage2_arctic":
        n1 = build_periodic_noise_grid(W, H, 10, 14, 31)
        n2 = build_periodic_noise_grid(W, H, 22, 30, 32)
        sw = build_periodic_noise_grid(W, H, 10, 36, 33)
        FLOES = [
            (56, 108, 48, 36, 1.0), (100, 148, 36, 32, 0.9), (36, 256, 32, 28, 0.85),
            (388, 84, 52, 40, 1.05), (348, 144, 36, 28, 0.85),
            (396, 412, 60, 52, 1.1), (344, 464, 44, 36, 0.95), (412, 512, 48, 40, 1.0),
            (72, 536, 40, 32, 0.9), (132, 580, 28, 24, 0.78),
        ]
        fld = [[0.0] * W for _ in range(H)]
        for y in range(H):
            row = fld[y]
            for x in range(W):
                t = 0.0
                for cx, cy, rx, ry, wgt in FLOES:
                    dy = y - cy
                    if dy > H * 0.5: dy -= H
                    elif dy < -H * 0.5: dy += H
                    d2 = ((x - cx) / rx) ** 2 + (dy / ry) ** 2
                    if d2 < 6.0:
                        t += wgt * math.exp(-d2 * 1.25)
                row[x] = t + (n1[y][x] * 0.65 + n2[y][x] * 0.35 - 0.5) * 0.48 - 0.54
        im = Image.new("RGB", (W, H), (1, 28, 48))
        px = im.load()
        for y in range(H):
            ym, yp = (y - 1) % H, (y + 1) % H
            fr = fld[y]
            for x in range(W):
                e = fr[x]
                if e <= -0.06:
                    px[x, y] = lerp_rgb((0, 18, 34), (16, 60, 88), sw[y][x])
                elif e <= 0.0:
                    px[x, y] = lerp_rgb((18, 62, 84), (62, 114, 136), (e + 0.06) / 0.06)
                else:
                    xm, xp = (x - 1) % W, (x + 1) % W
                    lit = (fr[xp] - fr[xm]) + (fld[yp][x] - fld[ym][x])
                    lt = max(0.0, min(1.0, 0.5 + lit * 26.0))
                    if e < 0.14:
                        px[x, y] = lerp_rgb((54, 78, 96), (108, 134, 152), lt)
                    else:
                        px[x, y] = lerp_rgb((78, 98, 116), (144, 162, 174), lt)
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        audit_backdrop(im, "bg_stage2_arctic.png")

    elif kind == "stage3_trainyard":
        n1 = build_periodic_noise_grid(W, H, 16, 24, 41)
        n2 = build_periodic_noise_grid(W, H, 40, 56, 42)
        im = Image.new("RGB", (W, H), (78, 62, 46))
        px = im.load()
        for y in range(H):
            for x in range(W):
                nv = n1[y][x] * 0.65 + n2[y][x] * 0.35
                px[x, y] = lerp_rgb((58, 46, 34), (96, 78, 56), nv)
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        # Central concrete industrial loading platform (x=384..512)
        d.rectangle([384, 0, 512, FH], fill=(68, 70, 68))
        d.line([(385, 0), (385, FH)], fill=(112, 112, 104), width=3)
        d.line([(511, 0), (511, FH)], fill=(36, 38, 40), width=3)
        for y in range(0, FH, 128):
            d.line([(384, y), (512, y)], fill=(104, 104, 98), width=2)
            d.line([(384, y + 125), (512, y + 125)], fill=(38, 40, 42), width=2)
            d.rectangle([404, y + 24, 492, y + 104], fill=(58, 60, 60), outline=(44, 46, 48), width=2)
        # Side depot corrugated roofs
        for rx0, rx1 in ((0, 48), (FW - 48, FW)):
            for y in range(0, FH, 160):
                d.rectangle([rx0, y, rx1, y + 112], fill=(82, 52, 40), outline=(34, 22, 18), width=2)
                for cx in range(rx0 + 6, rx1, 10):
                    d.line([(cx, y + 2), (cx, y + 110)], fill=(62, 38, 30), width=2)
                d.line([(rx0, y + 2), (rx1, y + 2)], fill=(118, 82, 66), width=3)
        # 4 High-Detail Steel Railway Tracks (sleepers + specular twin rails!)
        for tx in (112, 304, 592, 784):
            d.rectangle([tx - 40, 0, tx + 40, FH], fill=(54, 44, 34))
            for y in range(0, FH, 32):
                d.rectangle([tx - 36, y + 6, tx + 36, y + 18], fill=(48, 34, 24), outline=(28, 20, 14), width=1)
                d.line([(tx - 35, y + 7), (tx + 35, y + 7)], fill=(68, 52, 36), width=2)
            for rx in (tx - 24, tx + 24):
                d.rectangle([rx - 4, 0, rx + 4, FH], fill=(56, 62, 68))
                d.line([(rx - 3, 0), (rx - 3, FH)], fill=(142, 150, 158), width=2)
                d.line([(rx + 4, 0), (rx + 4, FH)], fill=(24, 26, 30), width=2)
        audit_backdrop(im, "bg_stage3_trainyard.png")

    elif kind == "stage4_city":
        n1 = build_periodic_noise_grid(W, H, 16, 24, 51)
        im = Image.new("RGB", (W, H), (44, 42, 44))
        px = im.load()
        for y in range(H):
            for x in range(W):
                px[x, y] = lerp_rgb((36, 34, 36), (52, 48, 48), n1[y][x])
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        # Asphalt avenues + cross streets
        d.rectangle([352, 0, 544, FH], fill=(32, 34, 38))
        d.line([(354, 0), (354, FH)], fill=(64, 66, 70), width=3)
        d.line([(542, 0), (542, FH)], fill=(20, 22, 26), width=3)
        for y in range(0, FH, 64):
            d.rectangle([444, y + 8, 452, y + 40], fill=(104, 94, 64))
        for sy in (256, 896):
            d.rectangle([0, sy, FW, sy + 112], fill=(32, 34, 38))
            for x in range(0, FW, 64):
                d.rectangle([x + 10, sy + 52, x + 42, sy + 60], fill=(96, 88, 62))
        rng = random.Random(42)
        for bx0, bx1 in [(24, 328), (568, 872)]:
            for by0 in (32, 400, 648, 1040):
                bh = 192
                # Drop shadow
                d.rectangle([bx0 + 10, by0 + 10, bx1 + 10, by0 + bh + 10], fill=(22, 20, 22))
                d.rectangle([bx0, by0, bx1, by0 + bh], fill=(68, 60, 54), outline=(26, 22, 20), width=3)
                d.line([(bx0 + 2, by0 + 2), (bx1 - 2, by0 + 2)], fill=(96, 86, 76), width=3)
                d.line([(bx0 + 2, by0 + 2), (bx0 + 2, by0 + bh - 2)], fill=(92, 82, 72), width=3)
                d.rectangle([bx0 + 16, by0 + 16, bx1 - 16, by0 + bh - 16], fill=(54, 48, 44), outline=(36, 32, 30), width=2)
                cx, cy = (bx0 + bx1) // 2, by0 + bh // 2
                d.ellipse([cx - 42, cy - 34, cx + 42, cy + 34], fill=(28, 24, 24), outline=(88, 76, 62), width=4)
                d.ellipse([cx - 26, cy - 20, cx + 26, cy + 20], fill=(18, 16, 18))
                for _ in range(42):
                    rx, ry = rng.randint(bx0 + 12, bx1 - 12), rng.randint(by0 + 12, by0 + bh - 12)
                    rs = rng.randint(3, 8)
                    d.rectangle([rx, ry, rx + rs, ry + rs], fill=(82, 72, 62))
        audit_backdrop(im, "bg_stage4_city_ruins.png")

    elif kind == "stage4_desert":
        n1 = build_periodic_noise_grid(W, H, 10, 14, 61)
        n2 = build_periodic_noise_grid(W, H, 24, 34, 62)
        n3 = build_periodic_noise_grid(W, H, 14, 20, 63)
        MESAS = [
            (68, 144, 72, 88, 1.05), (36, 236, 56, 64, 0.90),
            (384, 336, 76, 104, 1.10), (348, 424, 52, 60, 0.85),
            (92, 516, 64, 68, 0.95), (376, 88, 52, 56, 0.88),
        ]
        elev = [[0.0] * W for _ in range(H)]
        for y in range(H):
            row = elev[y]
            for x in range(W):
                t = 0.0
                for cx, cy, rx, ry, wgt in MESAS:
                    dy = y - cy
                    if dy > H * 0.5: dy -= H
                    elif dy < -H * 0.5: dy += H
                    d2 = ((x - cx) / rx) ** 2 + (dy / ry) ** 2
                    if d2 < 6.0:
                        t += wgt * math.exp(-d2 * 1.1)
                row[x] = t + (n1[y][x] * 0.6 + n2[y][x] * 0.4 - 0.5) * 0.45 - 0.52
        im = Image.new("RGB", (W, H), (88, 68, 48))
        px = im.load()
        for y in range(H):
            ym, yp = (y - 1) % H, (y + 1) % H
            er = elev[y]
            for x in range(W):
                e = er[x]
                nv = n3[y][x]
                if e <= 0.0:
                    rip = 0.5 + 0.5 * math.sin(2 * math.pi * (y * 10.0 / H) + nv * 3.2)
                    px[x, y] = lerp_rgb((68, 50, 34), (104, 82, 58), rip)
                else:
                    xm, xp = (x - 1) % W, (x + 1) % W
                    lit = (er[xp] - er[xm]) + (elev[yp][x] - elev[ym][x])
                    lt = max(0.0, min(1.0, 0.5 + lit * 26.0))
                    if e < 0.16:
                        px[x, y] = lerp_rgb((44, 32, 22), (96, 74, 52), lt)
                    else:
                        px[x, y] = lerp_rgb((56, 42, 30), (118, 94, 68), lt)
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        # Central armored supply highway
        d.rectangle([392, 0, 504, FH], fill=(68, 56, 42))
        d.line([(396, 0), (396, FH)], fill=(48, 38, 28), width=4)
        d.line([(500, 0), (500, FH)], fill=(48, 38, 28), width=4)
        for y in range(0, FH, 64):
            d.rectangle([445, y + 6, 451, y + 36], fill=(116, 98, 72))
        audit_backdrop(im, "bg_stage4_desert.png")

    elif kind == "stage5_base":
        n1 = build_periodic_noise_grid(W, H, 12, 18, 71)
        n2 = build_periodic_noise_grid(W, H, 28, 40, 72)
        im = Image.new("RGB", (W, H), (58, 46, 32))
        px = im.load()
        for y in range(H):
            for x in range(W):
                px[x, y] = lerp_rgb((46, 36, 24), (72, 58, 40), n1[y][x] * 0.65 + n2[y][x] * 0.35)
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        # Twin industrial steel pipeline trenches
        for tx in (152, 696):
            d.rectangle([tx, 0, tx + 56, FH], fill=(42, 46, 52), outline=(22, 24, 28), width=3)
            d.line([(tx + 8, 0), (tx + 8, FH)], fill=(86, 94, 102), width=4)
            d.line([(tx + 46, 0), (tx + 46, FH)], fill=(24, 26, 30), width=4)
            for y in range(0, FH, 64):
                d.rectangle([tx + 4, y + 8, tx + 52, y + 20], fill=(74, 80, 88), outline=(28, 30, 34), width=2)
        # Launch-silo concrete pads
        for sy in (192, 704):
            d.rectangle([296, sy, 600, sy + 256], fill=(56, 54, 50), outline=(26, 24, 22), width=4)
            d.line([(300, sy + 4), (596, sy + 4)], fill=(88, 84, 78), width=3)
            d.ellipse([360, sy + 48, 536, sy + 208], fill=(24, 24, 28), outline=(96, 86, 66), width=6)
            d.line([(364, sy + 128), (532, sy + 128)], fill=(116, 96, 54), width=6)
            d.ellipse([416, sy + 96, 480, sy + 160], fill=(38, 42, 48), outline=(88, 92, 98), width=3)
        audit_backdrop(im, "bg_stage5_desert_base.png")

    elif kind == "stage6_dam":
        n1 = build_periodic_noise_grid(W, H, 10, 14, 81)
        n2 = build_periodic_noise_grid(W, H, 24, 36, 82)
        sw = build_periodic_noise_grid(W, H, 10, 44, 83)
        im = Image.new("RGB", (W, H), (14, 52, 46))
        px = im.load()
        for y in range(H):
            for x in range(W):
                nv = n1[y][x] * 0.65 + n2[y][x] * 0.35
                edge = 68 + int((nv - 0.5) * 34)
                if x < edge or x > W - edge:
                    px[x, y] = lerp_rgb((22, 42, 24), (44, 74, 42), nv)
                else:
                    px[x, y] = lerp_rgb((8, 38, 36), (20, 68, 60), sw[y][x])
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        # Monumental concrete dam wall + roaring white-cyan spillways
        d.rectangle([96, 496, FW - 96, 648], fill=(76, 80, 84), outline=(28, 32, 36), width=4)
        d.rectangle([98, 498, FW - 98, 524], fill=(108, 112, 114))
        for sx in (208, 384, 560):
            d.rectangle([sx, 528, sx + 104, 648], fill=(40, 46, 52), outline=(24, 28, 32), width=3)
            for wy in range(648, 900, 8):
                fade = 1.0 - (wy - 648) / 252.0
                col = lerp_rgb((18, 62, 58), (156, 198, 206), fade * fade)
                d.rectangle([sx + 8, wy, sx + 96, wy + 8], fill=col)
        audit_backdrop(im, "bg_stage6_dam_river.png")

    elif kind == "stage7_underground":
        im = Image.new("RGB", (FW, FH), (20, 22, 28))
        d = ImageDraw.Draw(im)
        # Industrial steel floor grid
        for y in range(32, FH, 64):
            d.line([(0, y), (FW, y)], fill=(32, 36, 44), width=2)
        for x in range(0, FW, 64):
            d.line([(x, 0), (x, FH)], fill=(28, 32, 40), width=2)
        # Twin vertical elevator rails + diagonal trusses + crimson beacons
        for rx in (72, FW - 136):
            d.rectangle([rx, 0, rx + 64, FH], fill=(42, 46, 56), outline=(14, 16, 20), width=3)
            d.line([(rx + 4, 0), (rx + 4, FH)], fill=(76, 82, 94), width=3)
            for y in range(0, FH, 128):
                d.line([(rx + 4, y), (rx + 60, y + 64)], fill=(72, 78, 88), width=5)
                d.rectangle([rx + 18, y + 78, rx + 46, y + 106], fill=(96, 18, 22), outline=(22, 10, 12), width=2)
                d.ellipse([rx + 22, y + 82, rx + 42, y + 102], fill=(186, 38, 38))
                d.ellipse([rx + 28, y + 86, rx + 36, y + 94], fill=(255, 148, 120))
        # Central armored floor bay plates
        for by in (128, 768):
            d.rectangle([208, by, FW - 208, by + 384], fill=(32, 36, 44), outline=(62, 68, 80), width=4)
            d.rectangle([244, by + 36, FW - 244, by + 348], fill=(24, 28, 36), outline=(44, 50, 60), width=3)
            d.line([(244, by + 192), (FW - 244, by + 192)], fill=(96, 76, 38), width=5)
        audit_backdrop(im, "bg_stage7_underground.png")

    elif kind == "stage8_space":
        n1 = build_periodic_noise_grid(W, H, 6, 8, 91)
        im = Image.new("RGB", (W, H), (4, 6, 14))
        px = im.load()
        for y in range(H):
            for x in range(W):
                nv = max(0.0, n1[y][x] - 0.42) / 0.58
                px[x, y] = (int(4 + nv * 16), int(6 + nv * 14), int(14 + nv * 36))
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        rng = random.Random(1945)
        for _ in range(380):
            sx, sy = rng.randint(0, FW - 1), rng.randint(0, FH - 1)
            r = rng.choice([1, 1, 1, 2, 2, 3])
            c = rng.choice([(76, 98, 146), (122, 146, 194), (172, 190, 224), (218, 226, 248)])
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=c)
        # Armored orbital carrier deck trusses along flanks
        for fx in (0, FW - 104):
            d.rectangle([fx, 0, fx + 104, FH], fill=(26, 30, 42), outline=(56, 66, 86), width=3)
            for y in range(0, FH, 128):
                d.rectangle([fx + 14, y + 14, fx + 90, y + 98], fill=(16, 20, 30), outline=(46, 54, 72), width=3)
                d.line([(fx + 18, y + 18), (fx + 86, y + 94)], fill=(38, 46, 64), width=3)
        audit_backdrop(im, "bg_stage8_space.png")

    elif kind == "stage8_reentry":
        n1 = build_periodic_noise_grid(W, H, 6, 10, 95)
        n2 = build_periodic_noise_grid(W, H, 16, 24, 96)
        n3 = build_periodic_noise_grid(W, H, 32, 48, 97)
        im = Image.new("RGB", (W, H), (68, 22, 14))
        px = im.load()
        for y in range(H):
            for x in range(W):
                nv = n1[y][x] * 0.55 + n2[y][x] * 0.30 + n3[y][x] * 0.15
                px[x, y] = lerp_rgb((40, 12, 10), (118, 44, 22), nv)
        im = im.resize((FW, FH), Image.Resampling.LANCZOS)
        audit_backdrop(im, "bg_stage8_reentry.png")


def build_all_backdrops_and_props():
    kinds = [
        "ocean", "clouds", "stage1_bay", "stage2_arctic", "stage3_trainyard",
        "stage4_city", "stage4_desert", "stage5_base", "stage6_dam",
        "stage7_underground", "stage8_space", "stage8_reentry",
    ]
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        list(ex.map(_gen_bg_task, kinds))

    # Story Landmark Props at 4x HD!
    # A. Surfacing White Submarine (176x464)
    sub = Image.new("RGBA", (44 * S, 116 * S), (0, 0, 0, 0))
    wake = Image.new("RGBA", sub.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wake)
    wd.ellipse([20, 12, 156, 452], fill=(78, 168, 202, 130))
    wd.ellipse([32, 24, 144, 440], fill=(168, 226, 244, 150))
    wake = wake.filter(ImageFilter.GaussianBlur(5.0))
    hull = Image.new("RGBA", sub.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(hull)
    sd.ellipse([40, 38, 136, 426], fill=(196, 212, 224, 255), outline=(22, 30, 42, 255), width=4)
    sd.ellipse([54, 54, 122, 404], fill=(228, 238, 246, 255))
    sd.rectangle([64, 168, 112, 280], fill=(144, 162, 178, 255), outline=(24, 32, 44, 255), width=4)
    sd.rectangle([74, 184, 102, 232], fill=(56, 146, 212, 255), outline=(20, 44, 72, 255), width=2)
    Image.alpha_composite(wake, hull).save(os.path.join(OUT, "prop_white_sub.png"), optimize=True)

    # B. Diagonal Armored Rail Overpass Train (480x224)
    tr = Image.new("RGBA", (120 * S, 56 * S), (0, 0, 0, 0))
    td = ImageDraw.Draw(tr)
    for i in range(3):
        x0 = 24 + i * 144
        y0 = 128 - i * 40
        td.rectangle([x0, y0, x0 + 128, y0 + 72], fill=(150, 118, 60, 255), outline=(24, 20, 18, 255), width=4)
        td.rectangle([x0 + 14, y0 + 12, x0 + 114, y0 + 58], fill=(186, 152, 86, 255))
        td.ellipse([x0 + 44, y0 + 16, x0 + 84, y0 + 56], fill=(64, 72, 80, 255), outline=(20, 22, 26, 255), width=3)
    tr.save(os.path.join(OUT, "prop_overpass_train.png"), optimize=True)


# =========================================================================
# 3. Smooth Luminous 4x HD Bullets & Weapons (Strict Principle #1 Readability!)
# =========================================================================
def make_glow_orb(size, c_rim, c_mid, c_inner, c_core, pulse=0.0):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    c = (size - 1) * 0.5
    max_r = size * 0.47
    for y in range(size):
        for x in range(size):
            r = math.hypot(x - c, y - c) / max_r
            if r > 1.06:
                continue
            if r > 0.94:
                a = int(255 * max(0.0, (1.06 - r) / 0.12))
                px[x, y] = (*c_rim, a)
            elif r > 0.76:
                t = (r - 0.76) / 0.18
                px[x, y] = (*lerp_rgb(c_mid, c_rim, t), 255)
            elif r > 0.46 + pulse * 0.08:
                t = (r - (0.46 + pulse * 0.08)) / (0.30 - pulse * 0.08)
                px[x, y] = (*lerp_rgb(c_inner, c_mid, t), 255)
            else:
                t = r / max(0.01, 0.46 + pulse * 0.08)
                px[x, y] = (*lerp_rgb(c_core, c_inner, t * t), 255)
    return im


def make_hd_bolt(w, h, outer, mid, core, tail):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx = (w - 1) * 0.5
    for y in range(h):
        ny = y / max(1.0, h - 1)
        for x in range(w):
            dx = abs(x - cx) / max(1.0, w * 0.48)
            # Taper spearhead tip & exhaust tail smoothly
            w_scale = 1.0
            if ny < 0.18:
                w_scale = math.sqrt(max(0.0, ny / 0.18))
            elif ny > 0.78:
                w_scale = max(0.08, 1.0 - ((ny - 0.78) / 0.22) * 0.78)
            d = dx / max(0.05, w_scale)
            if d > 1.08:
                continue
            alpha = 255 if d <= 0.88 else int(255 * max(0.0, (1.08 - d) / 0.20))
            if ny > 0.76:
                t = (ny - 0.76) / 0.24
                col = lerp_rgb(mid, tail, t)
                alpha = int(alpha * (1.0 - t * 0.45))
            elif d < 0.36 and ny > 0.05:
                col = lerp_rgb(core, mid, d / 0.36)
            elif d < 0.72:
                col = lerp_rgb(mid, outer, (d - 0.36) / 0.36)
            else:
                col = outer
            px[x, y] = (*col, alpha)
    return im


def build_all_bullets():
    # 1. Enemy Orbs (2-frame 64x32)
    orb = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    orb.paste(make_glow_orb(32, (168, 20, 8), (255, 88, 22), (255, 192, 64), (255, 254, 232), 0.0), (0, 0))
    orb.paste(make_glow_orb(32, (168, 20, 8), (255, 118, 30), (255, 226, 116), (255, 255, 248), 1.0), (32, 0))
    orb.save(os.path.join(OUT, "bullet_enemy_orb.png"), optimize=True)

    # 2. Enemy Cyan Snipers (2-frame 64x32)
    cy = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    cy.paste(make_glow_orb(32, (8, 70, 142), (30, 198, 255), (156, 242, 255), (242, 255, 255), 0.0), (0, 0))
    cy.paste(make_glow_orb(32, (8, 70, 142), (62, 218, 255), (192, 250, 255), (255, 255, 255), 1.0), (32, 0))
    cy.save(os.path.join(OUT, "bullet_enemy_cyan.png"), optimize=True)

    # 3. Enemy Needle (20x36)
    nd = Image.new("RGBA", (20, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(nd)
    d.polygon([(10, 1), (18, 14), (18, 22), (10, 34), (2, 22), (2, 14)], fill=(176, 22, 10, 255))
    d.polygon([(10, 4), (15, 14), (15, 21), (10, 31), (5, 21), (5, 14)], fill=(255, 102, 24, 255))
    d.polygon([(10, 7), (13, 15), (13, 21), (10, 27), (7, 21), (7, 15)], fill=(255, 250, 224, 255))
    nd.save(os.path.join(OUT, "bullet_enemy_needle.png"), optimize=True)

    # 4. Heavy Magenta Orb (2-frame 96x48)
    bg = Image.new("RGBA", (96, 48), (0, 0, 0, 0))
    bg.paste(make_glow_orb(48, (132, 8, 74), (255, 44, 166), (255, 164, 222), (255, 246, 255), 0.0), (0, 0))
    bg.paste(make_glow_orb(48, (132, 8, 74), (255, 86, 192), (255, 206, 238), (255, 255, 255), 1.0), (48, 0))
    bg.save(os.path.join(OUT, "bullet_enemy_big.png"), optimize=True)

    # 5. Player Vulcan & Laser Bolts (exact 4x logical dimensions!)
    make_hd_bolt(24, 56, (44, 118, 240), (96, 206, 255), (242, 254, 255), (48, 96, 220)).save(os.path.join(OUT, "bullet_player_vulcan.png"))
    make_hd_bolt(40, 72, (88, 36, 210), (168, 108, 255), (248, 240, 255), (120, 64, 240)).save(os.path.join(OUT, "bullet_vulcan_p38.png"))
    make_hd_bolt(32, 64, (20, 124, 224), (78, 212, 255), (246, 255, 255), (42, 162, 240)).save(os.path.join(OUT, "bullet_vulcan_p51.png"))
    make_hd_bolt(32, 60, (186, 122, 16), (255, 204, 52), (255, 254, 226), (235, 110, 24)).save(os.path.join(OUT, "bullet_vulcan_spitfire.png"))
    make_hd_bolt(36, 68, (16, 142, 68), (58, 232, 116), (232, 255, 238), (24, 178, 86)).save(os.path.join(OUT, "bullet_vulcan_bf109.png"))
    make_hd_bolt(28, 56, (198, 92, 18), (255, 186, 48), (255, 252, 220), (228, 72, 24)).save(os.path.join(OUT, "bullet_vulcan_zero.png"))
    make_hd_bolt(40, 72, (18, 138, 124), (66, 232, 198), (236, 255, 250), (36, 178, 164)).save(os.path.join(OUT, "bullet_vulcan_shinden.png"))
    make_hd_bolt(28, 88, (16, 164, 56), (82, 252, 118), (240, 255, 242), (38, 206, 82)).save(os.path.join(OUT, "bullet_p38_green_laser.png"))

    # 6. Sub-weapon Missiles & Rockets (4x HD sculpted bodies + fiery plumes)
    def make_missile(w, h, tip, body, fin, flame):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx = w // 2
        d.polygon([(cx, 2), (cx + w // 4, h // 4), (cx + w // 4, int(h * 0.72)),
                   (cx - w // 4, int(h * 0.72)), (cx - w // 4, h // 4)],
                  fill=(*body, 255), outline=(18, 26, 40, 255), width=2)
        d.polygon([(cx, 3), (cx + w // 5, h // 4), (cx - w // 5, h // 4)], fill=(*tip, 255))
        d.line([(cx - 1, 6), (cx - 1, int(h * 0.68))], fill=(255, 255, 255, 210), width=2)
        d.polygon([(2, int(h * 0.72)), (cx - w // 4, int(h * 0.54)), (cx - w // 4, int(h * 0.74))], fill=(*fin, 255))
        d.polygon([(w - 3, int(h * 0.72)), (cx + w // 4, int(h * 0.54)), (cx + w // 4, int(h * 0.74))], fill=(*fin, 255))
        d.polygon([(cx - w // 5, int(h * 0.72)), (cx + w // 5, int(h * 0.72)), (cx, h - 1)], fill=(*flame, 240))
        d.polygon([(cx - w // 8, int(h * 0.72)), (cx + w // 8, int(h * 0.72)), (cx, int(h * 0.90))], fill=(255, 252, 216, 255))
        return im

    make_missile(24, 48, (236, 248, 255), (108, 162, 255), (42, 86, 178), (255, 168, 44)).save(os.path.join(OUT, "bullet_player_missile.png"))
    make_missile(24, 48, (242, 255, 255), (62, 210, 255), (26, 114, 216), (255, 198, 66)).save(os.path.join(OUT, "bullet_homing_missile.png"))
    make_missile(28, 48, (255, 254, 214), (255, 134, 34), (206, 48, 22), (255, 220, 74)).save(os.path.join(OUT, "bullet_napalm_missile.png"))
    make_missile(32, 56, (255, 245, 255), (168, 96, 255), (96, 46, 196), (255, 178, 56)).save(os.path.join(OUT, "bullet_heavy_rocket.png"))

    # Zero short-range plasma mini-bomb (32x40)
    zb = make_glow_orb(32, (14, 128, 68), (38, 226, 122), (168, 255, 198), (242, 255, 246), 0.3)
    zb_full = Image.new("RGBA", (32, 40), (0, 0, 0, 0))
    zb_full.paste(zb, (0, 2))
    zd = ImageDraw.Draw(zb_full)
    zd.polygon([(10, 32), (22, 32), (16, 39)], fill=(38, 210, 112, 210))
    zb_full.save(os.path.join(OUT, "bullet_zero_bomb.png"))

    # Hitbox core crystal (16x16)
    make_glow_orb(16, (180, 16, 48), (255, 48, 86), (255, 180, 198), (255, 255, 255), 0.2).save(os.path.join(OUT, "player_hitbox_core.png"))
    print("[HD_BULLETS] Built all 18 4x HD bullets, missiles & hitbox sprites!")


# =========================================================================
# 4. Volumetric 4x HD Explosions & Special VFX Sheets
# =========================================================================
def _render_explosion_hd(frame_size_1x, n_frames, seed, puff_count):
    # Render organically at 2x resolution then LANCZOS to 4x for silky volumetric fireballs!
    fs = frame_size_1x * 2
    out_fs = frame_size_1x * S
    sheet = Image.new("RGBA", (out_fs * n_frames, out_fs), (0, 0, 0, 0))
    cx = cy = (fs - 1) * 0.5
    max_r = fs * 0.45
    lobes = []
    for k in range(puff_count):
        ang = (k / float(puff_count)) * math.tau + hash2(k, 1, 99, 99, seed) * 0.65
        dist_f = 0.24 + 0.52 * hash2(k, 2, 99, 99, seed)
        rad_f = 0.34 + 0.24 * hash2(k, 3, 99, 99, seed)
        lobes.append((math.cos(ang), math.sin(ang), dist_f, rad_f))

    n1 = build_periodic_noise_grid(fs, fs, 8, 8, seed)
    n2 = build_periodic_noise_grid(fs, fs, 16, 16, seed + 7)
    stops = [
        (0.08, (42, 32, 38)),
        (0.16, (82, 34, 34)),
        (0.26, (158, 30, 18)),
        (0.40, (242, 76, 20)),
        (0.56, (255, 164, 42)),
        (0.72, (255, 238, 118)),
        (0.88, (255, 254, 218)),
        (1.00, (255, 255, 248)),
    ]

    def temp_col(t):
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t <= t1:
                return lerp_rgb(c0, c1, (t - t0) / max(0.001, t1 - t0))
        return stops[-1][1]

    for fi in range(n_frames):
        t = fi / float(max(1, n_frames - 1))
        fr = Image.new("RGBA", (fs, fs), (0, 0, 0, 0))
        px = fr.load()
        grow = math.pow(min(1.0, t / 0.32 + 0.16), 0.65)
        spread = 0.20 + 0.85 * t
        heat_decay = max(0.0, 1.0 - t * 1.12)
        hole_grow = max(0.0, (t - 0.46) / 0.54)
        ox = (fi * 3) % fs
        oy = (fi * 2) % fs
        for y in range(fs):
            dy = (y - cy) / max_r
            ny1 = n1[(y + oy) % fs]
            ny2 = n2[(y + oy * 2) % fs]
            for x in range(fs):
                dx = (x - cx) / max_r
                r_dist = math.hypot(dx, dy)
                field = max(0.0, 1.0 - r_dist / max(0.18, grow * 0.92)) * (1.0 - hole_grow * 0.95)
                for lx, ly, df, rf in lobes:
                    ld = math.hypot(dx - lx * df * spread, dy - ly * df * spread)
                    cur_r = rf * grow * (1.0 - 0.30 * max(0.0, t - 0.65) / 0.35)
                    if cur_r > 0.05:
                        val = max(0.0, 1.0 - ld / cur_r)
                        if val > field:
                            field = val
                if field <= 0.04:
                    continue
                nv1 = ny1[(x + ox) % fs]
                nv2 = ny2[(x + ox * 2) % fs]
                turb = (nv1 * 0.65 + nv2 * 0.35) - 0.45
                density = field + turb * (0.45 + 0.35 * t) * min(1.0, field * 2.5) - hole_grow * (0.55 + 0.35 * nv1)
                if density <= 0.10:
                    continue
                alpha = min(255, int((density - 0.10) * 950.0))
                if t > 0.65:
                    alpha = int(alpha * (1.0 - (t - 0.65) / 0.38))
                temp = max(0.0, min(1.0, density * (0.48 + 0.95 * heat_decay) + (-dx - dy) * 0.08))
                px[x, y] = (*temp_col(temp), max(0, min(255, alpha)))
        fr_hd = fr.resize((out_fs, out_fs), Image.Resampling.LANCZOS)
        sheet.paste(fr_hd, (fi * out_fs, 0))
    return sheet


def build_explosions_and_vfx():
    _render_explosion_hd(24, 8, 1945, 7).save(os.path.join(OUT, "explosion_small_sheet.png"), optimize=True)
    _render_explosion_hd(56, 12, 1997, 11).save(os.path.join(OUT, "explosion_large_sheet.png"), optimize=True)

    # Hit spark (3 frames x 40x40 = 120x40)
    sp = Image.new("RGBA", (120, 40), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    # Frame 0: blazing starburst
    sd.polygon([(20, 2), (24, 15), (38, 20), (24, 25), (20, 38), (16, 25), (2, 20), (16, 15)], fill=(255, 214, 72, 240))
    sd.ellipse([12, 12, 28, 28], fill=(255, 255, 242, 255))
    # Frame 1: expanding cross spark
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        sd.line([(60 + math.cos(a) * 6, 20 + math.sin(a) * 6), (60 + math.cos(a) * 17, 20 + math.sin(a) * 17)], fill=(255, 168, 48, 230), width=3)
    sd.ellipse([54, 14, 66, 26], fill=(255, 252, 210, 255))
    # Frame 2: fading embers
    for dx, dy in [(-14, -14), (14, -14), (-14, 14), (14, 14), (0, -16), (0, 16)]:
        sd.ellipse([100 + dx - 3, 20 + dy - 3, 100 + dx + 3, 20 + dy + 3], fill=(255, 118, 32, 190))
    sp = sp.filter(ImageFilter.GaussianBlur(0.5))
    sp.save(os.path.join(OUT, "hit_spark.png"), optimize=True)

    # Muzzle flash (2 frames x 64x48 = 128x48)
    mf = Image.new("RGBA", (128, 48), (0, 0, 0, 0))
    md = ImageDraw.Draw(mf)
    md.polygon([(32, 2), (44, 18), (60, 24), (44, 30), (32, 46), (20, 30), (4, 24), (20, 18)], fill=(255, 178, 42, 230))
    md.polygon([(32, 8), (40, 24), (32, 38), (24, 24)], fill=(255, 254, 232, 255))
    md.ellipse([72, 8, 120, 40], fill=(255, 138, 30, 215))
    md.ellipse([80, 12, 112, 36], fill=(255, 250, 204, 255))
    mf = mf.filter(ImageFilter.GaussianBlur(0.8))
    mf.save(os.path.join(OUT, "vfx_muzzle_flash.png"), optimize=True)

    # P-51 Spinning Shield (4 frames x 224x224 = 896x224)
    sh_sheet = Image.new("RGBA", (224 * 4, 224), (0, 0, 0, 0))
    for f in range(4):
        fr = Image.new("RGBA", (112, 112), (0, 0, 0, 0))
        px = fr.load()
        cx = cy = 55.5
        phase = f * (math.pi / 4.0)
        for y in range(112):
            for x in range(112):
                dx, dy = x - cx, y - cy
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                blade = math.sin(ang * 4.0 + phase * 2.0)
                if 42.0 <= r <= 53.0:
                    a = int(245 * (1.0 - abs(r - 47.5) / 6.0))
                    c = (232, 254, 255) if blade > 0.15 else ((64, 212, 255) if blade > -0.45 else (22, 118, 210))
                    px[x, y] = (*c, max(0, min(255, a)))
                elif 34.0 <= r < 42.0 and blade > 0.25:
                    px[x, y] = (146, 238, 255, 175)
                elif 21.0 <= r <= 29.0:
                    c = (255, 244, 152) if math.cos(ang * 4.0 - phase * 2.0) > 0.0 else (54, 184, 240)
                    px[x, y] = (*c, 195)
        fr = fr.resize((224, 224), Image.Resampling.LANCZOS)
        fd = ImageDraw.Draw(fr)
        for k in range(4):
            ba = phase + k * math.pi * 0.5
            bx, by = 112 + math.cos(ba) * 80.0, 112 + math.sin(ba) * 80.0
            fd.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(44, 168, 245, 240))
            fd.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=(248, 254, 255, 255))
        sh_sheet.paste(fr, (f * 224, 0))
    sh_sheet.save(os.path.join(OUT, "vfx_p51_shield_sheet.png"), optimize=True)

    # Spitfire Flame Blade (4 frames x 192x640 = 768x640)
    fb_sheet = Image.new("RGBA", (192 * 4, 640), (0, 0, 0, 0))
    for f in range(4):
        fr = Image.new("RGBA", (96, 320), (0, 0, 0, 0))
        px = fr.load()
        for y in range(320):
            t_bot = min(1.0, (320 - y) / 56.0)
            wobble = math.sin(y * 0.08 + f * 1.57) * 6.4 + math.cos(y * 0.155 - f * 2.1) * 3.6
            half_w = (24.0 + 18.0 * t_bot) + math.sin(y * 0.055 + f * 1.57) * 5.0
            for x in range(96):
                dx = abs((x - 47.5) - wobble * 0.45)
                edge_noise = math.sin(y * 0.21 + x * 0.27 + f * 1.57) * 3.6
                dnorm = (dx + edge_noise) / max(1.0, half_w)
                if dnorm > 1.05:
                    continue
                a = 255 if dnorm < 0.85 else int(255 * max(0.0, (1.05 - dnorm) / 0.20))
                if dnorm < 0.28:
                    c = lerp_rgb((255, 255, 236), (255, 232, 118), dnorm / 0.28)
                elif dnorm < 0.58:
                    c = lerp_rgb((255, 224, 72), (255, 118, 24), (dnorm - 0.28) / 0.30)
                else:
                    c = lerp_rgb((255, 108, 22), (178, 30, 14), (dnorm - 0.58) / 0.42)
                px[x, y] = (*c, a)
        fb_sheet.paste(fr.resize((192, 640), Image.Resampling.LANCZOS), (f * 192, 0))
    fb_sheet.save(os.path.join(OUT, "vfx_flame_blade_sheet.png"), optimize=True)

    # Zero Kamikaze Lightning Cyclone (4 frames x 640x640 = 2560x640)
    kz_sheet = Image.new("RGBA", (640 * 4, 640), (0, 0, 0, 0))
    for f in range(4):
        fr = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        dr = ImageDraw.Draw(fr)
        cx, cy = 320, 320
        for arm in range(4):
            base_a = f * (math.pi / 2.0) + arm * (math.pi / 2.0)
            pts = []
            for s in range(34):
                r = 44.0 + s * 8.2
                a = base_a + s * 0.17
                pts.append((int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)))
            for i in range(len(pts) - 1):
                co = (36, 168, 255, 220) if arm % 2 == 0 else (255, 132, 32, 210)
                ci = (232, 254, 255, 255) if arm % 2 == 0 else (255, 246, 174, 255)
                dr.line([pts[i], pts[i + 1]], fill=co, width=18)
                dr.line([pts[i], pts[i + 1]], fill=ci, width=7)
        for b in range(6):
            ang = f * 0.65 + b * (math.pi / 3.0)
            lx, ly = cx, cy
            for seg in range(8):
                rad = (seg + 1) * 38.0
                jitter = math.sin(seg * 2.7 + b * 1.9 + f * 3.1) * 42.0
                nx = int(cx + math.cos(ang) * rad - math.sin(ang) * jitter)
                ny = int(cy + math.sin(ang) * rad + math.cos(ang) * jitter)
                dr.line([(lx, ly), (nx, ny)], fill=(48, 182, 255, 245), width=14)
                dr.line([(lx, ly), (nx, ny)], fill=(242, 254, 255, 255), width=5)
                lx, ly = nx, ny
        fr = fr.filter(ImageFilter.GaussianBlur(1.2))
        kz_sheet.paste(fr, (f * 640, 0))
    kz_sheet.save(os.path.join(OUT, "vfx_kamikaze_sheet.png"), optimize=True)

    # Shinden True Katana Crescent Slash (4 frames x 768x640 = 3072x640)
    kt_sheet = Image.new("RGBA", (768 * 4, 640), (0, 0, 0, 0))
    for f in range(4):
        fr = Image.new("RGBA", (384, 320), (0, 0, 0, 0))
        px = fr.load()
        prog = f / 3.0
        cy_arc = 256.0 - prog * 108.0
        for y in range(320):
            for x in range(384):
                nx = (x - 192.0) / 172.0
                if abs(nx) > 1.0:
                    continue
                curve_y = cy_arc + (nx * nx) * 88.0 - nx * 32.0
                dy = y - curve_y
                thick = (1.0 - nx * nx * 0.78) * (48.0 - prog * 10.0)
                if -8.0 <= dy <= thick:
                    rel = (dy + 8.0) / max(1.0, thick + 8.0)
                    edge_a = 255 if (rel > 0.06 and rel < 0.90) else int(255 * min(rel / 0.06, (1.0 - rel) / 0.10))
                    if rel < 0.25:
                        c = (255, 255, 255)
                    elif rel < 0.54:
                        c = lerp_rgb((156, 238, 255), (176, 86, 255), (rel - 0.25) / 0.29)
                    else:
                        c = lerp_rgb((176, 86, 255), (236, 42, 76), (rel - 0.54) / 0.46)
                    px[x, y] = (*c, max(0, min(255, edge_a)))
        kt_sheet.paste(fr.resize((768, 640), Image.Resampling.LANCZOS), (f * 768, 0))
    kt_sheet.save(os.path.join(OUT, "vfx_katana_sheet.png"), optimize=True)

    # Billowing Smoke Burst (4 frames x 256x256 = 1024x256)
    sm_sheet = Image.new("RGBA", (256 * 4, 256), (0, 0, 0, 0))
    for f in range(4):
        fr = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        dr = ImageDraw.Draw(fr)
        grow = 0.65 + f * 0.14
        alpha = int(235 - f * 48)
        blobs = [(128, 128, 64), (88, 112, 48), (168, 120, 48), (112, 160, 44), (152, 88, 40)]
        for bx, by, br in blobs:
            r = int(br * grow)
            dr.ellipse([bx - r, by - r, bx + r, by + r], fill=(166, 182, 198, alpha))
        for bx, by, br in blobs:
            r = int(br * grow * 0.72)
            dr.ellipse([bx - r - 4, by - r - 4, bx + r - 4, by + r - 4], fill=(236, 244, 250, alpha))
        fr = fr.filter(ImageFilter.GaussianBlur(3.5))
        sm_sheet.paste(fr, (f * 256, 0))
    sm_sheet.save(os.path.join(OUT, "vfx_smoke_burst_sheet.png"), optimize=True)
    print("[HD_VFX] Built all 4x HD explosions & special VFX sheets!")


# =========================================================================
# 5. Sculpted 4x HD Winged Pickups, HUD Bomb Icon, Wingman Pod, Logo & App Icons
# =========================================================================
def build_icons_logo_and_branding():
    fnt_emblem = ImageFont.truetype(FONT_BOLD, 34)

    # 1. Winged Red-Gold Metallic "P" Power-Up (4 frames x 88x64 = 352x64)
    p_sheet = Image.new("RGBA", (88 * 4, 64), (0, 0, 0, 0))
    for f in range(4):
        im = Image.new("RGBA", (88, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        whi = [(250, 234, 152), (255, 250, 208), (244, 204, 78), (228, 238, 250)][f]
        rim = [(255, 224, 92), (255, 252, 198), (248, 198, 56), (255, 238, 146)][f]
        core = [(214, 30, 26), (238, 52, 34), (248, 84, 42), (224, 38, 28)][f]
        # Sculpted swept wings
        d.polygon([(2, 16), (22, 10), (26, 46), (10, 46), (2, 32)], fill=(184, 196, 212, 255), outline=(18, 16, 24, 255), width=3)
        d.line([(6, 20), (20, 15)], fill=(*whi, 255), width=4)
        d.polygon([(85, 16), (65, 10), (61, 46), (77, 46), (85, 32)], fill=(184, 196, 212, 255), outline=(18, 16, 24, 255), width=3)
        d.line([(67, 15), (81, 20)], fill=(*whi, 255), width=4)
        # Central beveled gold-rimmed crimson jewel badge
        d.polygon([(24, 4), (63, 4), (71, 12), (71, 51), (63, 59), (24, 59), (16, 51), (16, 12)],
                  fill=(176, 102, 18, 255), outline=(18, 14, 22, 255), width=3)
        d.line([(25, 8), (62, 8)], fill=(*rim, 255), width=4)
        d.rectangle([23, 12, 64, 51], fill=(*core, 255))
        d.rectangle([23, 12, 64, 20], fill=(254, 118, 68, 255))
        d.rectangle([23, 45, 64, 51], fill=(138, 16, 18, 255))
        # Animated diagonal metallic sheen
        sx = 18 + f * 12
        d.line([(sx, 12), (sx + 24, 50)], fill=(255, 206, 148, 175), width=6)
        # Crisp bold "P"
        d.text((34, 14), "P", font=fnt_emblem, fill=(68, 10, 14, 255))
        d.text((32, 12), "P", font=fnt_emblem, fill=(255, 254, 236, 255))
        p_sheet.paste(im, (f * 88, 0))
    p_sheet.save(os.path.join(OUT, "item_power_p.png"), optimize=True)

    # 2. Winged Aerial Bomb Capsule "B" (4 frames x 88x64 = 352x64)
    b_sheet = Image.new("RGBA", (88 * 4, 64), (0, 0, 0, 0))
    for f in range(4):
        im = Image.new("RGBA", (88, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        glow = [(72, 246, 178), (156, 255, 224), (56, 224, 255), (112, 252, 210)][f]
        d.polygon([(2, 18), (22, 10), (26, 48), (10, 48), (2, 34)], fill=(54, 128, 204, 255), outline=(14, 20, 32, 255), width=3)
        d.line([(6, 22), (20, 15)], fill=(*glow, 255), width=4)
        d.polygon([(85, 18), (65, 10), (61, 48), (77, 48), (85, 34)], fill=(54, 128, 204, 255), outline=(14, 20, 32, 255), width=3)
        d.line([(67, 15), (81, 22)], fill=(*glow, 255), width=4)
        d.polygon([(26, 4), (61, 4), (71, 14), (71, 49), (61, 59), (26, 59), (16, 49), (16, 14)],
                  fill=(32, 74, 148, 255), outline=(14, 20, 32, 255), width=3)
        d.line([(27, 8), (60, 8)], fill=(*glow, 255), width=4)
        d.rectangle([23, 12, 64, 51], fill=(22, 62, 138, 255))
        d.rectangle([23, 12, 64, 20], fill=(56, 152, 236, 255))
        d.rectangle([23, 45, 64, 51], fill=(14, 34, 86, 255))
        sx = 18 + f * 12
        d.line([(sx, 12), (sx + 24, 50)], fill=(*glow, 175), width=6)
        d.text((33, 14), "B", font=fnt_emblem, fill=(10, 18, 44, 255))
        d.text((31, 12), "B", font=fnt_emblem, fill=(238, 255, 255, 255))
        b_sheet.paste(im, (f * 88, 0))
    b_sheet.save(os.path.join(OUT, "item_bomb_b.png"), optimize=True)

    # 3. Gleaming 3D Beveled Gold Bar (4 frames x 64x44 = 256x44)
    g_sheet = Image.new("RGBA", (64 * 4, 44), (0, 0, 0, 0))
    pal_g = [
        ((255, 255, 246), (255, 246, 178), (248, 212, 72), (168, 114, 24)),
        ((255, 242, 148), (244, 200, 56),  (204, 144, 28), (126, 78, 14)),
        ((232, 190, 74),  (196, 142, 32),  (152, 98, 20),  (94, 56, 12)),
        ((186, 142, 48),  (148, 102, 26),  (108, 68, 16),  (68, 40, 10)),
    ]
    for f in range(4):
        hi, mid, sh, dk = pal_g[f]
        im = Image.new("RGBA", (64, 44), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(8, 4), (55, 4), (62, 12), (62, 32), (55, 40), (8, 40), (2, 32), (2, 12)],
                  fill=(*sh, 255), outline=(28, 18, 8, 255), width=3)
        d.rectangle([10, 9, 54, 34], fill=(*mid, 255))
        d.line([(10, 10), (54, 10)], fill=(*hi, 255), width=4)
        d.line([(10, 10), (10, 32)], fill=(*hi, 255), width=3)
        d.line([(10, 34), (54, 34)], fill=(*dk, 255), width=3)
        d.rectangle([16, 16, 48, 26], fill=(*hi, 255))
        if f == 0:
            for sx, sy, sr in ((48, 9, 9), (14, 32, 7)):
                d.line([(sx, sy - sr), (sx, sy + sr)], fill=(255, 255, 255, 255), width=3)
                d.line([(sx - sr, sy), (sx + sr, sy)], fill=(255, 255, 255, 255), width=3)
        g_sheet.paste(im, (f * 64, 0))
    g_sheet.save(os.path.join(OUT, "item_gold_bar.png"), optimize=True)

    # 4. Sculpted HUD Aerial Bomb Icon (40x40)
    hb = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hb)
    hd.polygon([(5, 5), (16, 5), (33, 22), (33, 33), (22, 33), (5, 16)], fill=(48, 118, 212, 255), outline=(12, 18, 32, 255), width=3)
    hd.line([(9, 9), (26, 26)], fill=(172, 232, 255, 255), width=4)
    hd.polygon([(5, 5), (14, 5), (5, 14)], fill=(255, 206, 58, 255))
    hd.polygon([(27, 27), (37, 27), (37, 37), (27, 37)], fill=(224, 54, 42, 255), outline=(16, 12, 16, 255), width=2)
    hb.save(os.path.join(OUT, "hud_bomb_icon.png"), optimize=True)

    # 5. Wingman Pod (2 frames x 40x48 = 80x48)
    wp = Image.new("RGBA", (80, 48), (0, 0, 0, 0))
    for f in range(2):
        fr = Image.new("RGBA", (40, 48), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)
        d.polygon([(20, 2), (36, 24), (32, 34), (8, 34), (4, 24)], fill=(154, 174, 196, 255), outline=(18, 24, 34, 255), width=3)
        d.polygon([(20, 6), (27, 24), (13, 24)], fill=(232, 246, 255, 255))
        d.ellipse([15, 11, 25, 23], fill=(58, 198, 252, 255), outline=(22, 68, 118, 255), width=2)
        fl_h = 46 if f == 0 else 42
        d.polygon([(15, 34), (25, 34), (20, fl_h)], fill=(255, 132, 32, 235))
        d.polygon([(17, 34), (23, 34), (20, fl_h - 4)], fill=(255, 242, 142, 255))
        wp.paste(fr, (f * 40, 0))
    wp.save(os.path.join(OUT, "wingman_pod.png"), optimize=True)

    # 6. Gorgeous Brushed-Chrome & Crimson-Beveled HD Title Logo (800x280)
    logo = Image.new("RGBA", (800, 280), (0, 0, 0, 0))
    ld = ImageDraw.Draw(logo)
    f_str = ImageFont.truetype(FONT_BOLD, 114)
    f_yr = ImageFont.truetype(FONT_BOLD, 116)

    def draw_chrome_word(canvas, text, y_pos, fnt):
        bbox = ld.textbbox((0, 0), text, font=fnt)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x0 = (canvas.width - tw) // 2 - bbox[0]
        # Crimson + dark drop outline
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d2 = ImageDraw.Draw(layer)
        d2.text((x0 + 5, y_pos + 6), text, font=fnt, fill=(14, 10, 22, 210))
        for ox, oy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4)]:
            d2.text((x0 + ox, y_pos + oy), text, font=fnt, fill=(192, 24, 24, 255))
        # Brushed metallic gradient mask for text fill
        mask = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(mask).text((x0, y_pos), text, font=fnt, fill=255)
        grad = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        gpx = grad.load()
        for gy in range(max(0, y_pos), min(canvas.height, y_pos + th + 24)):
            t = (gy - y_pos) / max(1.0, th)
            if t < 0.35:
                c = lerp_rgb((255, 255, 255), (196, 216, 238), t / 0.35)
            elif t < 0.52:
                c = lerp_rgb((118, 138, 166), (242, 248, 255), (t - 0.35) / 0.17)
            else:
                c = lerp_rgb((242, 248, 255), (138, 158, 184), (t - 0.52) / 0.48)
            for gx in range(canvas.width):
                gpx[gx, gy] = (*c, 255)
        grad.putalpha(mask)
        return Image.alpha_composite(Image.alpha_composite(canvas, layer), grad)

    logo = draw_chrome_word(logo, "STRIKERS", 6, f_str)
    # Metallic crimson-edged divider bar
    ld = ImageDraw.Draw(logo)
    ld.rectangle([38, 128, 762, 146], fill=(188, 24, 24, 255))
    ld.rectangle([42, 131, 758, 143], fill=(224, 238, 252, 255))
    ld.rectangle([42, 131, 758, 136], fill=(255, 255, 255, 255))
    logo = draw_chrome_word(logo, "1945", 142, f_yr)
    logo.save(os.path.join(OUT, "title_logo_hd.png"), optimize=True)

    # 7. High-Res 1024x1024 App Icon (App Store + Android Adaptive Icon + HD Splash Screen!)
    bg_ico = Image.new("RGB", (1024, 1024), (8, 28, 66))
    ipx = bg_ico.load()
    for y in range(1024):
        t = y / 1023.0
        col = lerp_rgb((12, 46, 104), (3, 18, 42), t)
        for x in range(1024):
            # Subtle radial sun glow behind aircraft
            d_rad = math.hypot((x - 512) / 512.0, (y - 440) / 512.0)
            g = max(0.0, 1.0 - d_rad * 1.15)
            ipx[x, y] = (
                min(255, int(col[0] + g * 48)),
                min(255, int(col[1] + g * 92)),
                min(255, int(col[2] + g * 124)),
            )
    # Adaptive background layer (432x432)
    bg_ico.resize((432, 432), Image.Resampling.LANCZOS).save(os.path.join(ASSETS, "icon_adaptive_bg.png"), optimize=True)

    # Hero P-51 Mustang from high-res Blender render + dynamic twin tracers + "1945" emblem!
    p51_raw = Image.open(os.path.join(REF, "tmp_p51/bank_3.png")).convert("RGBA")
    p51_hero = polish_blender_sprite(p51_raw, 620, 708, rim_px=5, contrast=1.18, color=1.18, sharp=1.25)
    p51_hero = p51_hero.rotate(-14, resample=Image.Resampling.BICUBIC, expand=True)
    fg = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    # Subtle golden-orange arcade starburst ring
    fd.ellipse([112, 112, 912, 912], outline=(255, 206, 68, 220), width=14)
    fd.ellipse([134, 134, 890, 890], outline=(82, 204, 255, 160), width=6)
    # Twin glowing cyan vulcan bolts streaking upward ahead of fighter
    for bx in (420, 560):
        fd.line([(bx, 120), (bx + 26, 260)], fill=(64, 208, 255, 210), width=18)
        fd.line([(bx, 120), (bx + 26, 260)], fill=(242, 254, 255, 255), width=8)
    # Drop shadow + hero fighter
    sh_h = make_soft_shadow(p51_hero, p51_hero.width, p51_hero.height)
    px0 = (1024 - p51_hero.width) // 2
    py0 = (1024 - p51_hero.height) // 2 - 46
    fg.alpha_composite(sh_h, (px0 + 36, py0 + 44))
    fg.alpha_composite(p51_hero, (px0, py0))
    # Bold crimson-gold "1945" ribbon at bottom
    f_ico = ImageFont.truetype(FONT_BOLD, 168)
    tb = fd.textbbox((0, 0), "1945", font=f_ico)
    tx = (1024 - (tb[2] - tb[0])) // 2 - tb[0]
    ty = 740
    for ox, oy in [(-6, 0), (6, 0), (0, -6), (0, 6), (-5, -5), (5, 5), (-5, 5), (5, -5)]:
        fd.text((tx + ox, ty + oy), "1945", font=f_ico, fill=(184, 22, 22, 255))
    fd.text((tx, ty), "1945", font=f_ico, fill=(255, 240, 164, 255))

    # Save Android Adaptive Foreground (432x432 with safe inset padding)
    fg_adapt = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    fg_inner = fg.resize((308, 308), Image.Resampling.LANCZOS)
    fg_adapt.paste(fg_inner, (62, 62), fg_inner)
    fg_adapt.save(os.path.join(ASSETS, "icon_adaptive_fg.png"), optimize=True)

    # Save opaque 1024x1024 App Store / Android / Desktop icon.png
    icon_final = Image.alpha_composite(bg_ico.convert("RGBA"), fg).convert("RGB")
    icon_final.save(os.path.join(ASSETS, "icon.png"), optimize=True)

    # Save HD Launch Splash (1024x1024 with title logo + hero P-51)
    splash = bg_ico.convert("RGBA")
    splash.alpha_composite(logo, (112, 160))
    p51_sp = polish_blender_sprite(p51_raw, 360, 412, rim_px=3)
    splash.alpha_composite(p51_sp, (332, 470))
    splash.convert("RGB").save(os.path.join(ASSETS, "splash_hd.png"), optimize=True)
    print("[HD_BRANDING] Built 4x icons, title_logo_hd (800x280), icon.png (1024x1024), adaptive icons & splash_hd.png!")


if __name__ == "__main__":
    build_aircraft_and_bosses()
    build_all_backdrops_and_props()
    build_all_bullets()
    build_explosions_and_vfx()
    build_icons_logo_and_branding()
    print("=== ALL 4x HD ASSETS GENERATED SUCCESSFULLY ===")
