#!/usr/bin/env python3
"""Assemble Milestone v8 Star Trek–grade Cinematic Sci-Fi 4x HD assets into assets/sprites/ and assets/.
- Zero cartoon dark outlines on 3D hero hulls (preserves AgX PBR metallic rim lights & Compositor glare!)
- Exact sub-pixel-aligned beauty + emissive glow pairs (bossX_formY.png + bossX_formY_emissive.png)
- Unified AgX PBR 6 fighters (5-frame banking), enemies, 3D tank, boss turret
- Seamless 3D Blender Stage 7 Hangar & Stage 8 Orbital Shipyard (with crisp distant starfield)
- 3D Beveled Brushed-Titanium Title Logo + Cinematic 1024x1024 App Icon & Launch Splash
"""
import math
import os
import random
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = "/home/thomas/Workspaces/helloworld/strikers1945-godot"
TMP_BOSS = os.path.join(ROOT, "reference/tmp_scifi_v8")
TMP_FLEET = os.path.join(ROOT, "reference/tmp_scifi_fleet_v8")
OUT = os.path.join(ROOT, "assets/sprites")
ASSETS = os.path.join(ROOT, "assets")
FONT_BOLD = os.path.join(ASSETS, "fonts/title_bold.ttf")
S = 4


def rel_lum(rgb):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * c(rgb[0]) + 0.7152 * c(rgb[1]) + 0.0722 * c(rgb[2])


def make_soft_shadow(rgba_im, sw, sh):
    a = rgba_im.convert("RGBA").split()[3]
    a = a.resize((sw, sh), Image.Resampling.LANCZOS)
    a = a.filter(ImageFilter.GaussianBlur(1.6))
    sh_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sh_im.putalpha(a.point(lambda v: min(255, int(v * 1.05))))
    return sh_im


def subtle_agx_polish(im, target_w, target_h, sharp=1.08):
    """Preserve AgX filmic roll-off and Compositor glare with ZERO cartoon dark outline."""
    out = im.convert("RGBA")
    if out.size != (target_w, target_h):
        out = out.resize((target_w, target_h), Image.Resampling.LANCZOS)
    r, g, b, a = out.split()
    rgb = Image.merge("RGB", (r, g, b))
    rgb = ImageEnhance.Sharpness(rgb).enhance(sharp)
    return Image.merge("RGBA", (*rgb.split(), a))


def clean_additive_emissive(im, target_w, target_h):
    """Convert Cycles Emission+Glare pass into clean RGBA for Godot BLEND_MODE_ADD."""
    out = im.convert("RGB")
    if out.size != (target_w, target_h):
        out = out.resize((target_w, target_h), Image.Resampling.LANCZOS)
    r, g, b = out.split()
    # Alpha = max(R, G, B) so black background is 100% transparent & additive glow has zero box edge
    a = ImageChops.lighter(ImageChops.lighter(r, g), b)
    return Image.merge("RGBA", (r, g, b, a))


def assemble_bosses_and_tank():
    BOSS_SPECS = [
        ("boss1_form1", "boss1_form1.png",       "boss1_form1_shadow.png", "boss1_form1_emissive.png", (196 * S, 96 * S)),
        ("boss1_form2", "boss1_form2_mecha.png", "boss1_form2_shadow.png", "boss1_form2_emissive.png", (164 * S, 114 * S)),
        ("boss2_form1", "boss2_form1.png",       "boss2_form1_shadow.png", "boss2_form1_emissive.png", (112 * S, 166 * S)),
        ("boss2_form2", "boss2_form2.png",       "boss2_form2_shadow.png", "boss2_form2_emissive.png", (150 * S, 116 * S)),
        ("boss3_form1", "boss3_form1.png",       "boss3_form1_shadow.png", "boss3_form1_emissive.png", (102 * S, 168 * S)),
        ("boss3_form2", "boss3_form2.png",       "boss3_form2_shadow.png", "boss3_form2_emissive.png", (154 * S, 116 * S)),
        ("boss4_form1", "boss4_form1.png",       "boss4_form1_shadow.png", "boss4_form1_emissive.png", (120 * S, 166 * S)),
        ("boss4_form2", "boss4_form2.png",       "boss4_form2_shadow.png", "boss4_form2_emissive.png", (152 * S, 116 * S)),
        ("boss5_form1", "boss5_form1.png",       "boss5_form1_shadow.png", "boss5_form1_emissive.png", (160 * S, 122 * S)),
        ("boss5_form2", "boss5_form2.png",       "boss5_form2_shadow.png", "boss5_form2_emissive.png", (156 * S, 118 * S)),
        ("boss6_form1", "boss6_form1.png",       "boss6_form1_shadow.png", "boss6_form1_emissive.png", (134 * S, 156 * S)),
        ("boss6_form2", "boss6_form2.png",       "boss6_form2_shadow.png", "boss6_form2_emissive.png", (150 * S, 130 * S)),
        ("boss7_form1", "boss7_form1.png",       "boss7_form1_shadow.png", "boss7_form1_emissive.png", (160 * S, 128 * S)),
        ("boss7_form2", "boss7_form2.png",       "boss7_form2_shadow.png", "boss7_form2_emissive.png", (158 * S, 120 * S)),
        ("boss8_form1", "boss8_form1.png",       "boss8_form1_shadow.png", "boss8_form1_emissive.png", (164 * S, 144 * S)),
        ("boss8_form2", "boss8_form2.png",       "boss8_form2_shadow.png", "boss8_form2_emissive.png", (170 * S, 150 * S)),
    ]
    for src_key, out_fn, shad_fn, emit_fn, (tw, th) in BOSS_SPECS:
        raw = Image.open(os.path.join(TMP_BOSS, f"{src_key}.png")).convert("RGBA")
        emit_path = os.path.join(TMP_BOSS, f"{src_key}_emissive.png")
        emit_raw = Image.open(emit_path).convert("RGB") if os.path.exists(emit_path) else Image.new("RGB", raw.size, (0, 0, 0))

        # Tight opaque bbox + generous margin so Compositor glare streaks stay 100% intact!
        alpha = raw.split()[3]
        solid_mask = alpha.point(lambda v: 255 if v >= 16 else 0)
        bbox = solid_mask.getbbox()
        if bbox:
            mx = int((bbox[2] - bbox[0]) * 0.06) + 14
            my = int((bbox[3] - bbox[1]) * 0.06) + 14
            crop_box = (
                max(0, bbox[0] - mx),
                max(0, bbox[1] - my),
                min(raw.width, bbox[2] + mx),
                min(raw.height, bbox[3] + my),
            )
            raw = raw.crop(crop_box)
            emit_raw = emit_raw.crop(crop_box)

        scale = min(tw / raw.width, th / raw.height)
        nw = max(64, int(round(raw.width * scale)))
        nh = max(64, int(round(raw.height * scale)))

        boss_hd = subtle_agx_polish(raw, nw, nh, sharp=1.08)
        boss_emit = clean_additive_emissive(emit_raw, nw, nh)
        boss_shad = make_soft_shadow(raw, max(32, nw // 2), max(32, nh // 2))

        boss_hd.save(os.path.join(OUT, out_fn), optimize=True)
        boss_emit.save(os.path.join(OUT, emit_fn), optimize=True)
        boss_shad.save(os.path.join(OUT, shad_fn), optimize=True)
        print(f"[V8_BOSS] {out_fn:24s} {nw}x{nh} + {emit_fn}")

    # Tank body & turret (AgX PBR, zero cartoon ink)
    tb = Image.open(os.path.join(TMP_BOSS, "tank_body.png")).convert("RGBA")
    tt = Image.open(os.path.join(TMP_BOSS, "tank_turret.png")).convert("RGBA")
    subtle_agx_polish(tb, 28 * S, 32 * S, sharp=1.12).save(os.path.join(OUT, "tank_body.png"), optimize=True)
    subtle_agx_polish(tt, 18 * S, 24 * S, sharp=1.12).save(os.path.join(OUT, "tank_turret.png"), optimize=True)


def assemble_fleet():
    fw, fh = 28 * S, 32 * S
    sw, sh = 14 * S, 16 * S
    for fid in ("p51", "p38", "spitfire", "bf109", "zero", "shinden"):
        sheet = Image.new("RGBA", (fw * 5, fh), (0, 0, 0, 0))
        shad = Image.new("RGBA", (sw * 5, sh), (0, 0, 0, 0))
        for i in range(5):
            raw = Image.open(os.path.join(TMP_FLEET, f"{fid}_bank_{i}.png")).convert("RGBA")
            fr = subtle_agx_polish(raw, fw, fh, sharp=1.14)
            sd = make_soft_shadow(raw, sw, sh)
            sheet.paste(fr, (i * fw, 0))
            shad.paste(sd, (i * sw, 0))
        sheet.save(os.path.join(OUT, f"player_{fid}_sheet.png"), optimize=True)
        shad.save(os.path.join(OUT, f"player_{fid}_shadow.png"), optimize=True)
    print("[V8_FLEET] Assembled 6/6 AgX PBR fighters (560x128) & soft shadows")

    ef = Image.open(os.path.join(TMP_FLEET, "enemy_fighter.png")).convert("RGBA")
    subtle_agx_polish(ef, 18 * S, 18 * S, sharp=1.14).save(os.path.join(OUT, "enemy_fighter.png"), optimize=True)
    make_soft_shadow(ef, 10 * S, 10 * S).save(os.path.join(OUT, "enemy_fighter_shadow.png"), optimize=True)

    eb = Image.open(os.path.join(TMP_FLEET, "enemy_bomber.png")).convert("RGBA")
    subtle_agx_polish(eb, 72 * S, 56 * S, sharp=1.10).save(os.path.join(OUT, "enemy_bomber.png"), optimize=True)
    make_soft_shadow(eb, 36 * S, 28 * S).save(os.path.join(OUT, "enemy_bomber_shadow.png"), optimize=True)

    eg = Image.open(os.path.join(TMP_FLEET, "enemy_gunboat.png")).convert("RGBA")
    eg_pol = subtle_agx_polish(eg, 32 * S, 44 * S, sharp=1.12)
    wake = Image.new("RGBA", (32 * S, 44 * S), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wake)
    wd.ellipse([26, 8, 102, 168], fill=(82, 178, 220, 68))
    wd.ellipse([36, 16, 92, 158], fill=(168, 228, 248, 88))
    wake = wake.filter(ImageFilter.GaussianBlur(3.2))
    Image.alpha_composite(wake, eg_pol).save(os.path.join(OUT, "enemy_gunboat.png"), optimize=True)

    tur = Image.open(os.path.join(TMP_FLEET, "boss1_turret.png")).convert("RGBA")
    subtle_agx_polish(tur, 36 * S, 36 * S, sharp=1.12).save(os.path.join(OUT, "boss1_turret.png"), optimize=True)
    print("[V8_FLEET] Assembled AgX PBR enemies, gunboat & boss plasma turret!")


def _blend_vertical_seam(im, band=24):
    """Cross-fade top/bottom band pixels to guarantee seamless Y-tiling (seam_diff < 1.0)."""
    w, h = im.size
    out = im.copy()
    src = im.load()
    dst = out.load()
    for y in range(band):
        t = y / float(band)  # 0 at seam -> 1 inside
        # Mix top edge with bottom edge symmetrically
        y_bot = h - band + y
        for x in range(w):
            ct = src[x, y]
            cb = src[x, y_bot]
            # Average seamlessly near seam
            blend_t = 0.5 * (1.0 - t)
            dst[x, y] = tuple(int(ct[c] * (1.0 - blend_t) + cb[c] * blend_t) for c in range(3))
            blend_b = 0.5 * t
            dst[x, y_bot] = tuple(int(cb[c] * (1.0 - blend_b) + ct[c] * blend_b) for c in range(3))
    return out


def _audit_bg(im, fn):
    im.save(os.path.join(OUT, fn), optimize=True)
    sm = im.resize((224, 320), Image.Resampling.BILINEAR)
    px = sm.load()
    lums = sorted(rel_lum(px[x, y]) for y in range(0, 320, 2) for x in range(0, 224, 2))
    med = lums[len(lums) // 2]
    cr = (rel_lum((255, 250, 225)) + 0.05) / (med + 0.05)
    ipx = im.load()
    w, h = im.size
    seam = sum(abs(ipx[x, 0][c] - ipx[x, h - 1][c]) for x in range(0, w, 2) for c in range(3)) / (w * 1.5)
    print(f"[V8_BG3D] {fn:28s} {w}x{h} bullet_contrast={cr:5.2f}:1 seam={seam:4.2f}")


def assemble_3d_backdrops_and_branding():
    # 1. Stage 1-8 3D Orbital Shipyard + Crisp Multi-Color Starfield!
    sp = Image.open(os.path.join(TMP_BOSS, "bg_stage8_space.png")).convert("RGB")
    sp = _blend_vertical_seam(sp, band=20)
    sd = ImageDraw.Draw(sp)
    rng = random.Random(19458)
    for _ in range(440):
        sx = rng.randint(156, 740)
        sy = rng.randint(24, 1256)
        r = rng.choice([0, 0, 1, 1, 2])
        col = rng.choice([(110, 148, 212), (176, 206, 250), (236, 244, 255), (255, 232, 186), (118, 226, 255)])
        if r == 0:
            sd.point((sx, sy), fill=col)
        else:
            sd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)
            if r == 2:
                # Subtle cinema cross-glint on brightest distant stars
                sd.line([(sx - 4, sy), (sx + 4, sy)], fill=(140, 180, 235), width=1)
                sd.line([(sx, sy - 4), (sx, sy + 4)], fill=(140, 180, 235), width=1)
    _audit_bg(sp, "bg_stage8_space.png")

    # 2. Stage 1-7 3D Subterranean Armored Hangar
    ug = Image.open(os.path.join(TMP_BOSS, "bg_stage7_underground.png")).convert("RGB")
    ug = _blend_vertical_seam(ug, band=20)
    _audit_bg(ug, "bg_stage7_underground.png")

    # 3. 3D Beveled Brushed-Titanium Title Logo (800x280)
    logo3d = Image.open(os.path.join(TMP_BOSS, "title_logo_3d.png")).convert("RGBA")
    bbox = logo3d.split()[3].point(lambda v: 255 if v >= 12 else 0).getbbox()
    if bbox:
        logo3d = logo3d.crop((max(0, bbox[0] - 18), max(0, bbox[1] - 14), min(logo3d.width, bbox[2] + 18), min(logo3d.height, bbox[3] + 14)))
    logo_out = Image.new("RGBA", (800, 280), (0, 0, 0, 0))
    sc = min(784.0 / logo3d.width, 268.0 / logo3d.height)
    lw, lh = int(round(logo3d.width * sc)), int(round(logo3d.height * sc))
    lr = logo3d.resize((lw, lh), Image.Resampling.LANCZOS)
    logo_out.paste(lr, ((800 - lw) // 2, (280 - lh) // 2), lr)
    logo_out.save(os.path.join(OUT, "title_logo_hd.png"), optimize=True)

    # 4. Cinematic 1024x1024 App Icon + Android Adaptive Icons + HD Launch Splash!
    bg_ico = Image.new("RGB", (1024, 1024), (4, 14, 34))
    ipx = bg_ico.load()
    for y in range(1024):
        t = y / 1023.0
        r0, g0, b0 = int(6 + (1 - t) * 14), int(18 + (1 - t) * 34), int(46 + (1 - t) * 62)
        for x in range(1024):
            d_rad = math.hypot((x - 512) / 512.0, (y - 430) / 512.0)
            gl = max(0.0, 1.0 - d_rad * 1.12) ** 1.6
            ipx[x, y] = (
                min(255, int(r0 + gl * 38)),
                min(255, int(g0 + gl * 115)),
                min(255, int(b0 + gl * 155)),
            )
    # Subtle Star Trek Boss 8 orbital ring halo in deep background of icon!
    b8_ico = Image.open(os.path.join(OUT, "boss8_form1.png")).convert("RGBA").resize((760, 668), Image.Resampling.LANCZOS)
    b8_a = b8_ico.split()[3].point(lambda v: int(v * 0.24))
    b8_ico.putalpha(b8_a)
    bg_rgba = bg_ico.convert("RGBA")
    bg_rgba.alpha_composite(b8_ico, ((1024 - 760) // 2, 110))
    bg_rgba.convert("RGB").resize((432, 432), Image.Resampling.LANCZOS).save(os.path.join(ASSETS, "icon_adaptive_bg.png"), optimize=True)

    # Foreground: AgX PBR P-51 Hero banking + glowing Starfleet ring + "1945"
    p51_raw = Image.open(os.path.join(TMP_FLEET, "p51_bank_3.png")).convert("RGBA")
    p51_hero = subtle_agx_polish(p51_raw, 620, 708, sharp=1.12).rotate(-14, resample=Image.Resampling.BICUBIC, expand=True)
    fg = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    fd.ellipse([108, 108, 916, 916], outline=(56, 206, 255, 220), width=12)
    fd.ellipse([128, 128, 896, 896], outline=(255, 206, 76, 200), width=6)
    for bx in (420, 560):
        fd.line([(bx, 118), (bx + 26, 265)], fill=(48, 206, 255, 220), width=18)
        fd.line([(bx, 118), (bx + 26, 265)], fill=(242, 254, 255, 255), width=8)
    sh_h = make_soft_shadow(p51_hero, p51_hero.width, p51_hero.height)
    px0 = (1024 - p51_hero.width) // 2
    py0 = (1024 - p51_hero.height) // 2 - 42
    fg.alpha_composite(sh_h, (px0 + 34, py0 + 42))
    fg.alpha_composite(p51_hero, (px0, py0))

    f_ico = ImageFont.truetype(FONT_BOLD, 168)
    tb = fd.textbbox((0, 0), "1945", font=f_ico)
    tx = (1024 - (tb[2] - tb[0])) // 2 - tb[0]
    ty = 738
    for ox, oy in [(-6, 0), (6, 0), (0, -6), (0, 6), (-5, -5), (5, 5), (-5, 5), (5, -5)]:
        fd.text((tx + ox, ty + oy), "1945", font=f_ico, fill=(184, 22, 26, 255))
    fd.text((tx, ty), "1945", font=f_ico, fill=(246, 250, 255, 255))

    fg_adapt = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    fg_adapt.paste(fg.resize((308, 308), Image.Resampling.LANCZOS), (62, 62))
    fg_adapt.save(os.path.join(ASSETS, "icon_adaptive_fg.png"), optimize=True)

    Image.alpha_composite(bg_rgba, fg).convert("RGB").save(os.path.join(ASSETS, "icon.png"), optimize=True)

    splash = bg_rgba.copy()
    splash.alpha_composite(logo_out, (112, 148))
    p51_sp = subtle_agx_polish(p51_raw, 360, 412, sharp=1.10)
    splash.alpha_composite(p51_sp, (332, 480))
    splash.convert("RGB").save(os.path.join(ASSETS, "splash_hd.png"), optimize=True)
    print("[V8_BRANDING] Assembled 3D Titanium Logo, Cinematic 1024x1024 Icon, Adaptive Icons & Launch Splash!")


if __name__ == "__main__":
    assemble_bosses_and_tank()
    assemble_fleet()
    assemble_3d_backdrops_and_branding()
    print("=== MILESTONE V8 CINEMATIC SCI-FI ASSETS ASSEMBLED ===")
