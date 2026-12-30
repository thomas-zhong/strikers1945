"""Render 3D Metallic Holographic Pickups (Blender Cycles) + Next-Gen Plasma Weapons & Cinematic Explosions.

Eliminates ALL remaining cartoon black outlines on pickups, upgrades all 17 weapon/bullet sprites
to glowing high-energy plasma bolts & 3D metallic missiles with exhaust plumes, and renders
cinematic multi-phase explosions (white-hot core -> shockwave ring -> fire plumes -> flying
metal shrapnel -> smoke) & directional electric hit sparks.

Run Blender pickup pass:
  /usr/bin/blender -b --python tools/render_v9_items_weapons_vfx.py -- --blender
Run PIL high-energy weapons/VFX/assembly pass:
  /usr/bin/python3 tools/render_v9_items_weapons_vfx.py --vfx
"""
import math
import os
import random
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
OUT_3D = os.path.join(PROJECT_DIR, "reference", "tmp_v9_items")
SPR_DIR = os.path.join(PROJECT_DIR, "assets", "sprites")
os.makedirs(OUT_3D, exist_ok=True)


def run_blender_pickups():
    import bpy
    if SCRIPT_DIR not in sys.path:
        sys.path.insert(0, SCRIPT_DIR)
    import blender_scifi_pbr as _pbr

    class _PbrAdapter:
        def __getattr__(self, k):
            return getattr(_pbr, k)

        def box_scifi(self, name, loc, scale, m, rot=(0, 0, 0), bevel=0.022):
            o = _pbr.box_scifi(loc, scale, m, rot=rot, bevel_w=bevel)
            o.name = name
            return o

        def cyl_scifi(self, name, loc, r, d, m, rot=(0, 0, 0), verts=28, bevel=0.015):
            o = _pbr.cyl_scifi(loc, r, d, m, rot=rot, verts=verts, bevel_w=bevel)
            o.name = name
            return o

        def sph_scifi(self, name, loc, scale, m, segs=24, rings=14):
            o = _pbr.sph_scifi(loc, scale, m)
            o.name = name
            return o

        def torus_scifi(self, name, loc, major_r, minor_r, m, rot=(0, 0, 0), segs=32):
            o = _pbr.torus_scifi(loc, major_r, minor_r, m, rot=rot, segs=segs)
            o.name = name
            return o

    pbr = _PbrAdapter()

    def setup_item_scene(ortho_scale, rx, ry, samples=26):
        sc = pbr.setup_cinematic_scene(
            ortho_scale=ortho_scale,
            res_x=rx,
            res_y=ry,
            samples=samples,
            use_telephoto=True,
            lens_mm=110.0,
            enable_compositor=True,
            emissive_out_dir=None,
        )
        try:
            sc.view_settings.exposure = -0.58
        except Exception:
            pass
        return sc

    # 1. Power-Up P Module & Bomb B Module (4 animated holographic pulse + rotating sheen frames!)
    for kind, body_col, core_col, rim_col, out_prefix in [
        ("P", (0.72, 0.14, 0.10), (1.0, 0.45, 0.16), (1.0, 0.88, 0.34), "item_power_p"),
        ("B", (0.12, 0.32, 0.78), (0.28, 0.88, 1.0), (0.72, 0.96, 1.0), "item_bomb_b"),
    ]:
        for fi in range(4):
            sc = setup_item_scene(ortho_scale=2.55, rx=176, ry=128, samples=24)
            pulse = 1.0 + 0.35 * math.sin(fi * math.pi * 0.5)
            m_metal = pbr.mat_hull("ModMetal", (0.68, 0.74, 0.82), metallic=0.92, roughness=0.18, panel_scale=3.6)
            m_paint = pbr.mat_hull("ModPaint", body_col, metallic=0.58, roughness=0.22, panel_scale=3.8)
            m_glow = pbr.mat_hull("ModGlow", core_col, emit=6.5 * pulse)
            m_rim = pbr.mat_hull("ModRim", rim_col, emit=5.2 * pulse)

            # Metallic beveled winged capsule (zero black outline!)
            pbr.box_scifi("CoreBox", (0, 0, 0.14), (1.24, 1.02, 0.28), m_paint, bevel=0.10)
            pbr.box_scifi("CoreFrame", (0, 0, 0.10), (1.36, 1.12, 0.16), m_metal, bevel=0.06)
            pbr.torus_scifi("HaloRing", (0, 0, 0.28), 0.44, 0.038, m_rim)
            # Swept metallic holographic side wings (subtle flap animation across 4 frames!)
            wing_tilt = math.radians(10.0 * math.sin(fi * math.pi * 0.5))
            for s in (-1, 1):
                pbr.box_scifi("WingU", (s * 0.96, 0.16, 0.16), (0.58, 0.30, 0.10), m_metal, rot=(0, s * wing_tilt, s * 0.18), bevel=0.03)
                pbr.box_scifi("WingL", (s * 0.90, -0.18, 0.14), (0.48, 0.24, 0.08), m_metal, rot=(0, s * wing_tilt, -s * 0.15), bevel=0.03)
                pbr.box_scifi("WingLit", (s * 0.96, 0.0, 0.20), (0.42, 0.08, 0.04), m_glow, bevel=0.0)

            # 3D Extruded glowing letter 'P' or 'B' on top face
            bpy.ops.object.text_add(location=(0.0, -0.26, 0.30))
            txt = bpy.context.active_object
            txt.data.body = kind
            txt.data.align_x = "CENTER"
            txt.data.size = 0.78
            txt.data.extrude = 0.06
            txt.data.bevel_depth = 0.015
            txt.data.materials.append(m_rim)

            sc.render.filepath = os.path.join(OUT_3D, f"{out_prefix}_f{fi}.png")
            bpy.ops.render.render(write_still=True)
        print(f"[V9_ITEMS] Done 3D {out_prefix}", flush=True)

    # 2. 3D Beveled Gold-Titanium Bullion Bar (4 frames with sweeping specular glint + peak gleam on f0!)
    for fi in range(4):
        sc = setup_item_scene(ortho_scale=2.2, rx=128, ry=88, samples=26)
        m_gold = pbr.mat_hull("GoldBar", (0.94, 0.72, 0.18), metallic=0.96, roughness=0.14 if fi == 0 else 0.22, panel_scale=4.0, coat=0.6)
        m_rim = pbr.mat_hull("GoldRim", (0.72, 0.48, 0.10), metallic=0.90, roughness=0.26)
        m_gleam = pbr.mat_hull("GoldGleam", (1.0, 0.96, 0.72), emit=11.0 if fi == 0 else 3.2)

        pbr.box_scifi("BarBase", (0, 0, 0.10), (1.54, 0.92, 0.22), m_rim, bevel=0.07)
        pbr.box_scifi("BarTop", (0, 0, 0.22), (1.28, 0.68, 0.14), m_gold, bevel=0.05)
        pbr.box_scifi("BarInset", (0, 0, 0.28), (0.92, 0.40, 0.04), m_rim, bevel=0.02)
        # Animated specular glint bar sweeping across the bullion
        gx = -0.50 + fi * 0.34
        pbr.box_scifi("GleamBar", (gx, 0, 0.31), (0.14 if fi == 0 else 0.10, 0.66, 0.03), m_gleam, rot=(0, 0, 0.35), bevel=0.0)
        if fi == 0:
            # Peak 2000-pt star-glint!
            pbr.box_scifi("StarH", (0.28, 0.14, 0.35), (0.58, 0.05, 0.03), m_gleam, bevel=0.0)
            pbr.box_scifi("StarV", (0.28, 0.14, 0.35), (0.05, 0.58, 0.03), m_gleam, bevel=0.0)

        sc.render.filepath = os.path.join(OUT_3D, f"item_gold_bar_f{fi}.png")
        bpy.ops.render.render(write_still=True)
    print("[V9_ITEMS] Done 3D item_gold_bar", flush=True)

    # 3. 3D Sculpted HUD Tactical Plasma Torpedo Icon (`40x40`)
    sc = setup_item_scene(ortho_scale=1.8, rx=80, ry=80, samples=26)
    m_body = pbr.mat_hull("HudBombB", (0.16, 0.42, 0.88), metallic=0.82, roughness=0.22)
    m_fin = pbr.mat_hull("HudBombF", (0.76, 0.82, 0.90), metallic=0.90, roughness=0.18)
    m_tip = pbr.mat_hull("HudBombT", (1.0, 0.72, 0.18), emit=6.0)
    root = bpy.data.objects.new("BombRoot", None)
    bpy.context.scene.collection.objects.link(root)
    pbr.sph_scifi("BHull", (0, 0, 0.12), (0.24, 0.62, 0.24), m_body, segs=18, rings=10).parent = root
    pbr.sph_scifi("BTip", (0, 0.52, 0.12), (0.14, 0.20, 0.14), m_tip, segs=14, rings=8).parent = root
    pbr.box_scifi("BFin", (0, -0.46, 0.12), (0.58, 0.24, 0.08), m_fin, bevel=0.02).parent = root
    root.rotation_euler = (0.0, 0.0, math.radians(-45.0))
    sc.render.filepath = os.path.join(OUT_3D, "hud_bomb_icon.png")
    bpy.ops.render.render(write_still=True)
    print("[V9_ITEMS] Done 3D hud_bomb_icon", flush=True)


def run_vfx_and_weapons():
    from PIL import Image, ImageDraw, ImageFilter

    # ------------------------------------------------------------------
    # A. Assemble 3D Blender Pickups into exact 4x HD Sprite Sheets
    # ------------------------------------------------------------------
    for name, fw, fh in [("item_power_p", 88, 64), ("item_bomb_b", 88, 64), ("item_gold_bar", 64, 44)]:
        sheet = Image.new("RGBA", (fw * 4, fh), (0, 0, 0, 0))
        for fi in range(4):
            src = Image.open(os.path.join(OUT_3D, f"{name}_f{fi}.png")).convert("RGBA")
            im = src.resize((fw, fh), Image.LANCZOS)
            sheet.paste(im, (fi * fw, 0), im)
        sheet.save(os.path.join(SPR_DIR, f"{name}.png"))
    hud_b = Image.open(os.path.join(OUT_3D, "hud_bomb_icon.png")).convert("RGBA").resize((40, 40), Image.LANCZOS)
    hud_b.save(os.path.join(SPR_DIR, "hud_bomb_icon.png"))
    print("[V9_VFX] Assembled 3D pickups & hud_bomb_icon")

    # ------------------------------------------------------------------
    # B. Next-Gen Luminous Plasma Weapons & 3D Metallic Missiles
    # ------------------------------------------------------------------
    def make_plasma_bolt(w, h, core_rgb, mid_rgb, glow_rgb, tail_fade=True):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        px = im.load()
        cx = (w - 1) * 0.5
        cy_head = h * 0.28
        rx = w * 0.28
        ry_up = h * 0.24
        ry_dn = h * 0.66
        for y in range(h):
            dy = (y - cy_head) / (ry_up if y < cy_head else ry_dn)
            for x in range(w):
                dx = (x - cx) / rx
                # Elongated high-energy plasma teardrop
                d = math.sqrt(dx * dx + dy * dy)
                if d >= 1.55:
                    continue
                if d < 0.42:
                    t = d / 0.42
                    r = int(255 * (1 - t * 0.15) + core_rgb[0] * t * 0.15)
                    g = int(255 * (1 - t * 0.15) + core_rgb[1] * t * 0.15)
                    b = int(255 * (1 - t * 0.15) + core_rgb[2] * t * 0.15)
                    a = 255
                elif d < 0.85:
                    t = (d - 0.42) / 0.43
                    r = int(core_rgb[0] * (1 - t) + mid_rgb[0] * t)
                    g = int(core_rgb[1] * (1 - t) + mid_rgb[1] * t)
                    b = int(core_rgb[2] * (1 - t) + mid_rgb[2] * t)
                    a = int(255 * (1 - t * 0.22))
                else:
                    t = (d - 0.85) / 0.70
                    r, g, b = glow_rgb
                    a = int(195 * ((1 - t) ** 1.9))
                if tail_fade and y > cy_head:
                    ft = max(0.0, 1.0 - ((y - cy_head) / (h - cy_head)) ** 2.2)
                    a = int(a * (0.25 + 0.75 * ft))
                px[x, y] = (r, g, b, max(0, min(255, a)))
        return im

    def make_metallic_missile(w, h, nose_rgb, body_rgb, fin_rgb, flame_rgb):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx = w // 2
        # Soft afterburner exhaust glow behind missile
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([cx - w * 0.30, int(h * 0.56), cx + w * 0.30, h - 1], fill=(*flame_rgb, 210))
        gd.ellipse([cx - w * 0.14, int(h * 0.60), cx + w * 0.14, int(h * 0.88)], fill=(255, 252, 230, 255))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=max(1.5, w * 0.08)))
        im = Image.alpha_composite(im, glow)
        d = ImageDraw.Draw(im)

        # Swept stabilizer fins
        bw = max(3, int(w * 0.18))
        d.polygon([(cx - bw, int(h * 0.44)), (cx - int(w * 0.42), int(h * 0.64)), (cx - bw, int(h * 0.64))], fill=(*fin_rgb, 255))
        d.polygon([(cx + bw, int(h * 0.44)), (cx + int(w * 0.42), int(h * 0.64)), (cx + bw, int(h * 0.64))], fill=(*fin_rgb, 255))
        # Cylindrical metallic fuselage with 3D cylindrical specular highlight
        px = im.load()
        y0 = int(h * 0.18)
        y1 = int(h * 0.66)
        for y in range(y0, y1):
            for x in range(cx - bw, cx + bw + 1):
                nx = (x - cx) / max(1.0, float(bw))
                # Top-left directional metallic shading
                lit = 0.62 + 0.55 * max(0.0, 1.0 - abs(nx + 0.35) * 1.45) - 0.25 * max(0.0, nx)
                r = int(min(255, max(0, body_rgb[0] * lit)))
                g = int(min(255, max(0, body_rgb[1] * lit)))
                b = int(min(255, max(0, body_rgb[2] * lit)))
                px[x, y] = (r, g, b, 255)
        # Warhead cone
        d.polygon([(cx, int(h * 0.04)), (cx - bw, y0 + 1), (cx + bw, y0 + 1)], fill=(*nose_rgb, 255))
        d.line([(cx - 1, int(h * 0.08)), (cx - bw // 2, y0)], fill=(255, 250, 235, 220), width=1)
        return im

    # Player Vulcans (high-energy Star Trek phaser / plasma bolts!)
    vulcans = [
        ("bullet_player_vulcan.png", 24, 56, (255, 248, 210), (255, 190, 50), (255, 110, 20)),
        ("bullet_vulcan_p38.png",    40, 72, (230, 210, 255), (168, 86, 255), (104, 38, 235)),
        ("bullet_vulcan_p51.png",    32, 64, (205, 246, 255), (56, 192, 255), (20, 118, 255)),
        ("bullet_vulcan_spitfire.png", 32, 60, (255, 236, 188), (255, 146, 36), (240, 62, 16)),
        ("bullet_vulcan_bf109.png",  36, 68, (208, 255, 224), (48, 236, 118), (12, 168, 72)),
        ("bullet_vulcan_zero.png",   28, 56, (255, 226, 214), (255, 84, 54), (220, 24, 24)),
        ("bullet_vulcan_shinden.png", 40, 72, (255, 218, 255), (236, 68, 225), (160, 24, 210)),
        ("bullet_p38_green_laser.png", 28, 88, (224, 255, 232), (62, 255, 134), (16, 195, 84)),
    ]
    for fn, w, h, c1, c2, c3 in vulcans:
        make_plasma_bolt(w, h, c1, c2, c3).save(os.path.join(SPR_DIR, fn))

    # Player Missiles (3D metallic bodies + bright exhaust glow!)
    make_metallic_missile(24, 48, (255, 110, 60), (210, 224, 242), (90, 130, 195), (60, 195, 255)).save(os.path.join(SPR_DIR, "bullet_player_missile.png"))
    make_metallic_missile(24, 48, (60, 235, 255), (215, 228, 248), (75, 155, 235), (80, 225, 255)).save(os.path.join(SPR_DIR, "bullet_homing_missile.png"))
    make_metallic_missile(28, 48, (255, 160, 35), (195, 204, 216), (195, 76, 36), (255, 128, 28)).save(os.path.join(SPR_DIR, "bullet_napalm_missile.png"))
    make_metallic_missile(32, 56, (255, 78, 180), (210, 218, 236), (145, 75, 215), (210, 90, 255)).save(os.path.join(SPR_DIR, "bullet_heavy_rocket.png"))
    make_plasma_bolt(32, 40, (255, 242, 195), (255, 110, 32), (240, 35, 18), tail_fade=False).save(os.path.join(SPR_DIR, "bullet_zero_bomb.png"))

    # Enemy High-Contrast Sci-Fi Plasma Orbs & Needles (crisp dark outer halo + blazing white core!)
    def make_enemy_orb_strip(fw, fh, core_rgb, mid_rgb, rim_rgb):
        sheet = Image.new("RGBA", (fw * 2, fh), (0, 0, 0, 0))
        for fi in range(2):
            im = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            px = im.load()
            cx = (fw - 1) * 0.5
            cy = (fh - 1) * 0.5
            rad = min(fw, fh) * 0.46
            pulse = 1.0 if fi == 0 else 0.90
            for y in range(fh):
                for x in range(fw):
                    d = math.hypot(x - cx, y - cy) / rad
                    if d >= 1.08:
                        continue
                    if d < 0.34 * pulse:
                        px[x, y] = (255, 254, 246, 255)
                    elif d < 0.62:
                        t = (d - 0.34 * pulse) / (0.62 - 0.34 * pulse)
                        r = int(255 * (1 - t) + core_rgb[0] * t)
                        g = int(254 * (1 - t) + core_rgb[1] * t)
                        b = int(246 * (1 - t) + core_rgb[2] * t)
                        px[x, y] = (r, g, b, 255)
                    elif d < 0.86:
                        t = (d - 0.62) / 0.24
                        r = int(core_rgb[0] * (1 - t) + mid_rgb[0] * t)
                        g = int(core_rgb[1] * (1 - t) + mid_rgb[1] * t)
                        b = int(core_rgb[2] * (1 - t) + mid_rgb[2] * t)
                        px[x, y] = (r, g, b, 245)
                    else:
                        t = (d - 0.86) / 0.22
                        px[x, y] = (*rim_rgb, int(210 * max(0.0, 1.0 - t) ** 1.4))
            sheet.paste(im, (fi * fw, 0), im)
        return sheet

    make_enemy_orb_strip(32, 32, (255, 168, 36), (255, 58, 12), (120, 12, 6)).save(os.path.join(SPR_DIR, "bullet_enemy_orb.png"))
    make_enemy_orb_strip(48, 48, (255, 92, 215), (218, 28, 158), (92, 8, 72)).save(os.path.join(SPR_DIR, "bullet_enemy_big.png"))
    make_enemy_orb_strip(32, 32, (98, 238, 255), (22, 148, 255), (8, 38, 115)).save(os.path.join(SPR_DIR, "bullet_enemy_cyan.png"))
    make_plasma_bolt(20, 36, (255, 240, 210), (255, 98, 36), (195, 24, 16), tail_fade=False).save(os.path.join(SPR_DIR, "bullet_enemy_needle.png"))

    # ------------------------------------------------------------------
    # C. Cinematic Multi-Phase Explosions (Shockwave + White-Hot Core + Shrapnel + Smoke)
    # ------------------------------------------------------------------
    def make_cinematic_explosion(frames, fw, fh, seed=7):
        sheet = Image.new("RGBA", (fw * frames, fh), (0, 0, 0, 0))
        rng = random.Random(seed)
        # Pre-generate deterministic debris/spark vectors & smoke puffs
        sparks = [(rng.uniform(0, math.tau), rng.uniform(0.45, 0.95), rng.uniform(1.5, 3.5)) for _ in range(18)]
        puffs = [(rng.uniform(0, math.tau), rng.uniform(0.10, 0.55), rng.uniform(0.20, 0.36)) for _ in range(11)]
        cx, cy = fw * 0.5, fh * 0.5
        rad = min(fw, fh) * 0.46

        for fi in range(frames):
            t = fi / max(1.0, float(frames - 1))
            layer_smoke = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            layer_fire = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            sd = ImageDraw.Draw(layer_smoke)
            fd = ImageDraw.Draw(layer_fire)

            # 1. Expanding translucent thermal shockwave ring (frames 0..55%)
            if t < 0.60:
                rt = t / 0.60
                sr = rad * (0.28 + 0.78 * (rt ** 0.72))
                sa = int(215 * ((1.0 - rt) ** 1.4))
                w_ring = max(2, int(fw * 0.032 * (1.0 - rt * 0.6)))
                fd.ellipse([cx - sr, cy - sr, cx + sr, cy + sr], outline=(255, 224, 155, sa), width=w_ring)

            # 2. Billowing dark metallic smoke clouds (grow & fade across t=0.2..1.0)
            if t > 0.12:
                st = (t - 0.12) / 0.88
                for ang, dist, psize in puffs:
                    pr = rad * psize * (0.55 + 0.85 * st)
                    px_c = cx + math.cos(ang) * rad * dist * (0.45 + 0.85 * st)
                    py_c = cy + math.sin(ang) * rad * dist * (0.45 + 0.85 * st)
                    sa = int(175 * math.sin(min(1.0, st) * math.pi) * (1.0 - st * 0.35))
                    shade = int(34 + 28 * (1.0 - st))
                    sd.ellipse([px_c - pr, py_c - pr, px_c + pr, py_c + pr], fill=(shade + 14, shade + 6, shade, max(0, sa)))

            # 3. Layered incandescent plasma fire plumes (white -> gold -> orange -> crimson)
            if t < 0.84:
                ft = t / 0.84
                for ang, dist, psize in puffs[:8]:
                    pr = rad * psize * (0.75 + 0.55 * ft) * (1.0 - ft * 0.45)
                    px_c = cx + math.cos(ang + 0.3) * rad * dist * (0.25 + 0.75 * ft)
                    py_c = cy + math.sin(ang + 0.3) * rad * dist * (0.25 + 0.75 * ft)
                    fa = int(235 * ((1.0 - ft) ** 1.15))
                    if ft < 0.25:
                        col = (255, 248, 210, fa)
                    elif ft < 0.55:
                        col = (255, 162, 42, fa)
                    else:
                        col = (224, 58, 18, fa)
                    fd.ellipse([px_c - pr, py_c - pr, px_c + pr, py_c + pr], fill=col)

                # Blazing central flash core
                cr = rad * (0.58 * (1.0 - ft * 0.78))
                ca = int(255 * ((1.0 - ft) ** 1.5))
                fd.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(255, 252, 232, ca))

            # 4. Directional hot metallic shrapnel sparks streaking outward!
            if t < 0.78:
                kt = t / 0.78
                for ang, spd, slen in sparks:
                    r1 = rad * (0.18 + spd * (kt ** 0.75))
                    r0 = max(0.0, r1 - fw * 0.032 * slen * (1.0 - kt * 0.5))
                    x0 = cx + math.cos(ang) * r0
                    y0 = cy + math.sin(ang) * r0
                    x1 = cx + math.cos(ang) * r1
                    y1 = cy + math.sin(ang) * r1
                    ka = int(245 * (1.0 - kt))
                    fd.line([(x0, y0), (x1, y1)], fill=(255, 232, 148, ka), width=max(1, fw // 80))

            layer_smoke = layer_smoke.filter(ImageFilter.GaussianBlur(radius=max(1.5, fw * 0.025)))
            layer_fire = layer_fire.filter(ImageFilter.GaussianBlur(radius=max(0.8, fw * 0.014)))
            comp = Image.alpha_composite(layer_smoke, layer_fire)
            sheet.paste(comp, (fi * fw, 0), comp)
        return sheet

    make_cinematic_explosion(8, 96, 96, seed=101).save(os.path.join(SPR_DIR, "explosion_small_sheet.png"))
    make_cinematic_explosion(12, 224, 224, seed=202).save(os.path.join(SPR_DIR, "explosion_large_sheet.png"))

    # ------------------------------------------------------------------
    # D. Directional Electric / Metallic Hit Spark (3 frames @ 40x40 -> 120x40)
    # ------------------------------------------------------------------
    sp_sheet = Image.new("RGBA", (120, 40), (0, 0, 0, 0))
    rng = random.Random(303)
    for fi in range(3):
        im = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        t = fi / 2.0
        # Hot cyan-white plasma flash + directional flying metal sparks
        r_core = int(10 * (1.0 - t * 0.5))
        d.ellipse([20 - r_core, 20 - r_core, 20 + r_core, 20 + r_core], fill=(160, 238, 255, int(230 * (1 - t * 0.3))))
        d.ellipse([20 - r_core // 2, 20 - r_core // 2, 20 + r_core // 2, 20 + r_core // 2], fill=(255, 255, 245, 255))
        for k in range(10):
            ang = k * (math.tau / 10.0) + fi * 0.25 + rng.uniform(-0.15, 0.15)
            r0 = 4 + fi * 4
            r1 = 11 + fi * 4
            d.line(
                [(20 + math.cos(ang) * r0, 20 + math.sin(ang) * r0), (20 + math.cos(ang) * r1, 20 + math.sin(ang) * r1)],
                fill=(255, 228, 128, int(255 * (1 - t * 0.25))),
                width=2 if fi == 0 else 1,
            )
        im = im.filter(ImageFilter.GaussianBlur(radius=0.6))
        sp_sheet.paste(im, (fi * 40, 0), im)
    sp_sheet.save(os.path.join(SPR_DIR, "hit_spark.png"))

    # ------------------------------------------------------------------
    # E. High-Energy Muzzle Flash (4 frames @ 32x48 -> 128x48)
    # ------------------------------------------------------------------
    mf = Image.new("RGBA", (128, 48), (0, 0, 0, 0))
    for fi in range(4):
        im = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        scale = [1.0, 0.85, 0.65, 0.45][fi]
        a = [245, 215, 165, 105][fi]
        rx, ry = int(11 * scale), int(18 * scale)
        d.ellipse([16 - rx, 24 - ry, 16 + rx, 24 + ry], fill=(110, 225, 255, a))
        d.ellipse([16 - rx // 2, 24 - ry // 2, 16 + rx // 2, 24 + ry // 2], fill=(255, 255, 240, min(255, a + 40)))
        im = im.filter(ImageFilter.GaussianBlur(radius=1.2))
        mf.paste(im, (fi * 32, 0), im)
    mf.save(os.path.join(SPR_DIR, "vfx_muzzle_flash.png"))
    print("[V9_VFX] Upgraded all 17 plasma weapons/missiles, cinematic explosions, sparks & muzzle flash!")


if __name__ == "__main__":
    if "--vfx" in sys.argv:
        run_vfx_and_weapons()
    else:
        run_blender_pickups()
