"""Render all 6 Playable Fighters (5 banking frames each), Standard Enemies, and Boss Turret
using the unified Star Trek–grade AgX Cycles PBR pipeline (tools/blender_scifi_pbr.py).
Eliminates any material gap between Bosses and the rest of the fleet!
"""
import bpy
import math
import os
import sys

TOOLS_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/tools"
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from blender_scifi_pbr import (
    setup_cinematic_scene,
    mat_hull,
    mat_glass,
    box_scifi,
    cyl_scifi,
    sph_scifi,
    add_warp_nacelle,
    add_deflector_core,
)

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_scifi_fleet_v8"
os.makedirs(OUT_DIR, exist_ok=True)


def _link(o, root):
    o.parent = root
    return o


def _add_jet_glow(root, loc, radius=0.06, length=0.20, col=(0.20, 0.86, 1.0)):
    m_jet = mat_hull("JetGlow", col, emit=6.0, emit_col=col)
    o = cyl_scifi(loc, radius, length, m_jet, (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)
    return _link(o, root)


def _render_5bank(name, builder_fn, ortho_scale=2.76):
    scene = setup_cinematic_scene(
        ortho_scale=ortho_scale,
        res_x=336,
        res_y=384,
        samples=24,
        use_telephoto=True,
        lens_mm=125.0,
        enable_compositor=True,
        emissive_out_dir=None,
    )
    root = bpy.data.objects.new(f"{name}_Root", None)
    scene.collection.objects.link(root)
    builder_fn(root)
    for i, deg in enumerate([-30, -15, 0, 15, 30]):
        root.rotation_euler = (0.0, math.radians(deg), 0.0)
        scene.render.filepath = os.path.join(OUT_DIR, f"{name}_bank_{i}.png")
        bpy.ops.render.render(write_still=True)
    print(f"[SCIFI_FLEET] Rendered {name} (5 banking frames @ 336x384 AgX PBR)")


# =========================================================================
# 6 Playable Fighters (Unified Brushed-Metal PBR + Glossy Canopy + Plasma Exhausts!)
# =========================================================================
def build_p51(root):
    m_sil = mat_hull("P51Sil", (0.56, 0.62, 0.68), metallic=0.88, roughness=0.22, panel_scale=4.5, panel_contrast=0.14)
    m_wng = mat_hull("P51Wng", (0.44, 0.50, 0.58), metallic=0.84, roughness=0.26, panel_scale=4.5, panel_contrast=0.14)
    m_olv = mat_hull("P51Olv", (0.14, 0.24, 0.14), metallic=0.35, roughness=0.44, panel_scale=5.0)
    m_yel = mat_hull("P51Yel", (0.86, 0.62, 0.08), metallic=0.52, roughness=0.26, panel_scale=5.0)
    m_red = mat_hull("P51Red", (0.72, 0.09, 0.09), metallic=0.55, roughness=0.26, panel_scale=5.0)
    m_wht = mat_hull("P51Wht", (0.74, 0.78, 0.84), metallic=0.40, roughness=0.30, panel_scale=5.0)
    m_drk = mat_hull("P51Drk", (0.08, 0.10, 0.14), metallic=0.72, roughness=0.36, panel_scale=5.0)
    m_can = mat_glass("P51Can", (0.10, 0.58, 0.96))

    _link(cyl_scifi((0, -0.05, 0), 0.17, 1.96, m_sil, (math.pi * 0.5, 0, 0), verts=28, bevel_w=0.015), root)
    _link(cyl_scifi((0, 0.82, 0), 0.16, 0.24, m_yel, (math.pi * 0.5, 0, 0), verts=24, bevel_w=0.01), root)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.14, radius2=0.025, depth=0.30, location=(0, 1.07, 0), rotation=(-math.pi * 0.5, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(m_red); bpy.ops.object.shade_smooth(); _link(o, root)
    _link(box_scifi((0, 0.44, 0.14), (0.17, 0.56, 0.07), m_olv, bevel_w=0.01), root)
    _link(sph_scifi((0, -0.02, 0.14), (0.11, 0.28, 0.10), m_can), root)
    for s in (-1, 1):
        _link(box_scifi((s * 0.56, 0.12, -0.03), (1.06, 0.42, 0.06), m_wng, bevel_w=0.012), root)
        _link(box_scifi((s * 0.46, 0.12, 0.005), (0.28, 0.41, 0.02), m_wht, bevel_w=0.004), root)
        _link(box_scifi((s * 0.46, 0.12, 0.012), (0.10, 0.41, 0.02), m_drk, bevel_w=0.003), root)
        _link(box_scifi((s * 1.02, 0.12, -0.015), (0.16, 0.26, 0.055), m_yel, bevel_w=0.008), root)
        _link(box_scifi((s * 1.10, 0.12, 0.0), (0.04, 0.14, 0.03), mat_hull("Nav", (0.20, 0.88, 1.0), emit=4.5), bevel_w=0.0), root)
    _link(box_scifi((0, -0.84, 0.02), (0.86, 0.24, 0.045), m_sil, bevel_w=0.008), root)
    _link(box_scifi((0, -0.88, 0.16), (0.08, 0.30, 0.26), m_red, bevel_w=0.01), root)
    _add_jet_glow(root, (0, -1.04, -0.02), 0.055, 0.22, (0.22, 0.88, 1.0))


def build_p38(root):
    m_sil = mat_hull("P38Sil", (0.54, 0.62, 0.72), metallic=0.88, roughness=0.22, panel_scale=4.5, panel_contrast=0.14)
    m_wng = mat_hull("P38Wng", (0.40, 0.48, 0.58), metallic=0.84, roughness=0.26, panel_scale=4.5, panel_contrast=0.14)
    m_blu = mat_hull("P38Blu", (0.12, 0.36, 0.76), metallic=0.62, roughness=0.26, panel_scale=5.0)
    m_red = mat_hull("P38Red", (0.74, 0.10, 0.10), metallic=0.58, roughness=0.26, panel_scale=5.0)
    m_can = mat_glass("P38Can", (0.12, 0.62, 0.98))

    _link(cyl_scifi((0, 0.22, 0.02), 0.16, 1.12, m_sil, (math.pi * 0.5, 0, 0), verts=24, bevel_w=0.012), root)
    _link(box_scifi((0, 0.82, 0.02), (0.18, 0.26, 0.14), m_red, bevel_w=0.015), root)
    _link(sph_scifi((0, 0.18, 0.16), (0.11, 0.26, 0.10), m_can), root)
    for bx in (-0.44, 0.44):
        _link(cyl_scifi((bx, -0.05, 0.0), 0.115, 1.98, m_sil, (math.pi * 0.5, 0, 0), verts=24, bevel_w=0.01), root)
        _link(box_scifi((bx, 0.96, 0.0), (0.16, 0.20, 0.15), m_blu, bevel_w=0.012), root)
        _link(box_scifi((bx, -0.92, 0.14), (0.075, 0.28, 0.24), m_red, bevel_w=0.008), root)
        _add_jet_glow(root, (bx, -1.06, 0.0), 0.05, 0.22, (0.35, 0.72, 1.0))
    _link(box_scifi((0, 0.14, -0.02), (2.16, 0.38, 0.06), m_wng, bevel_w=0.012), root)
    for sx in (-0.98, 0.98):
        _link(box_scifi((sx, 0.14, 0.01), (0.20, 0.26, 0.06), m_blu, bevel_w=0.008), root)
    _link(box_scifi((0, -0.88, 0.02), (0.94, 0.20, 0.05), m_wng, bevel_w=0.008), root)


def build_spitfire(root):
    m_grn = mat_hull("SpitGrn", (0.16, 0.28, 0.16), metallic=0.52, roughness=0.34, panel_scale=4.5, panel_contrast=0.14)
    m_slt = mat_hull("SpitSlt", (0.28, 0.36, 0.40), metallic=0.64, roughness=0.30, panel_scale=4.5, panel_contrast=0.14)
    m_sky = mat_hull("SpitSky", (0.58, 0.70, 0.64), metallic=0.42, roughness=0.32, panel_scale=5.0)
    m_blu = mat_hull("SpitBlu", (0.08, 0.24, 0.68), metallic=0.45, roughness=0.28, panel_scale=5.0)
    m_red = mat_hull("SpitRed", (0.74, 0.10, 0.10), metallic=0.45, roughness=0.28, panel_scale=5.0)
    m_yel = mat_hull("SpitYel", (0.86, 0.68, 0.12), metallic=0.50, roughness=0.28, panel_scale=5.0)
    m_can = mat_glass("SpitCan", (0.12, 0.64, 0.96))

    _link(cyl_scifi((0, -0.02, 0), 0.155, 1.96, m_grn, (math.pi * 0.5, 0, 0), verts=26, bevel_w=0.014), root)
    _link(cyl_scifi((0, -0.52, 0), 0.135, 0.18, m_sky, (math.pi * 0.5, 0, 0), verts=24, bevel_w=0.008), root)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.125, radius2=0.02, depth=0.28, location=(0, 1.06, 0), rotation=(-math.pi * 0.5, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(m_sky); bpy.ops.object.shade_smooth(); _link(o, root)
    # Elliptical wings
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.0, depth=0.06, location=(0, 0.12, -0.03))
    ew = bpy.context.active_object; ew.scale = (1.12, 0.30, 1.0); bpy.ops.object.transform_apply(scale=True)
    ew.data.materials.append(m_slt); bpy.ops.object.shade_smooth(); _link(ew, root)
    for sx in (-1, 1):
        _link(box_scifi((sx * 0.44, 0.12, -0.01), (0.42, 0.38, 0.045), m_grn, bevel_w=0.008), root)
        _link(box_scifi((sx * 0.72, 0.28, -0.005), (0.36, 0.08, 0.04), m_yel, bevel_w=0.005), root)
        _link(cyl_scifi((sx * 0.64, 0.11, 0.014), 0.16, 0.03, m_blu, verts=28, bevel_w=0.004), root)
        _link(cyl_scifi((sx * 0.64, 0.11, 0.022), 0.08, 0.032, m_red, verts=24, bevel_w=0.003), root)
    _link(box_scifi((0, -0.84, 0.02), (0.84, 0.22, 0.045), m_slt, bevel_w=0.008), root)
    _link(box_scifi((0, -0.86, 0.16), (0.08, 0.30, 0.26), m_grn, bevel_w=0.01), root)
    _link(sph_scifi((0, -0.05, 0.14), (0.10, 0.26, 0.10), m_can), root)
    _add_jet_glow(root, (0, -1.04, -0.02), 0.05, 0.20, (1.0, 0.68, 0.18))


def build_bf109(root):
    m_gry = mat_hull("BfGry", (0.36, 0.42, 0.48), metallic=0.76, roughness=0.28, panel_scale=4.5, panel_contrast=0.14)
    m_drk = mat_hull("BfDrk", (0.16, 0.20, 0.22), metallic=0.68, roughness=0.34, panel_scale=4.5, panel_contrast=0.14)
    m_yel = mat_hull("BfYel", (0.88, 0.68, 0.08), metallic=0.52, roughness=0.26, panel_scale=5.0)
    m_blk = mat_hull("BfBlk", (0.05, 0.06, 0.08), metallic=0.60, roughness=0.36, panel_scale=5.0)
    m_wht = mat_hull("BfWht", (0.78, 0.82, 0.86), metallic=0.42, roughness=0.30, panel_scale=5.0)
    m_can = mat_glass("BfCan", (0.12, 0.62, 0.96))

    _link(cyl_scifi((0, -0.04, 0), 0.16, 1.92, m_gry, (math.pi * 0.5, 0, 0), verts=26, bevel_w=0.014), root)
    _link(cyl_scifi((0, 0.74, 0), 0.162, 0.38, m_yel, (math.pi * 0.5, 0, 0), verts=24, bevel_w=0.01), root)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.135, radius2=0.025, depth=0.26, location=(0, 1.03, 0), rotation=(-math.pi * 0.5, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(m_blk); bpy.ops.object.shade_smooth(); _link(o, root)
    for sx in (-1, 1):
        _link(box_scifi((sx * 0.56, 0.14, -0.03), (1.06, 0.38, 0.055), m_drk, bevel_w=0.01), root)
        _link(box_scifi((sx * 1.01, 0.11, -0.015), (0.16, 0.25, 0.05), m_yel, bevel_w=0.008), root)
        for rx, ry in [(0.22, 0.08), (0.08, 0.22)]:
            _link(box_scifi((sx * 0.62, 0.13, 0.008), (rx + 0.06, ry + 0.06, 0.022), m_wht, bevel_w=0.003), root)
            _link(box_scifi((sx * 0.62, 0.13, 0.016), (rx, ry, 0.024), m_blk, bevel_w=0.003), root)
    _link(box_scifi((0, -0.82, 0.02), (0.82, 0.22, 0.045), m_gry, bevel_w=0.008), root)
    _link(box_scifi((0, -0.86, 0.16), (0.09, 0.30, 0.26), m_yel, bevel_w=0.01), root)
    _link(box_scifi((0, -0.04, 0.14), (0.18, 0.48, 0.14), m_can, bevel_w=0.025), root)
    _add_jet_glow(root, (0, -1.04, -0.02), 0.05, 0.20, (0.24, 0.96, 0.56))


def build_zero(root):
    m_ijn = mat_hull("ZeroGrn", (0.08, 0.28, 0.16), metallic=0.56, roughness=0.32, panel_scale=4.5, panel_contrast=0.14)
    m_lit = mat_hull("ZeroLit", (0.14, 0.38, 0.22), metallic=0.60, roughness=0.28, panel_scale=4.5, panel_contrast=0.14)
    m_cwl = mat_hull("ZeroCwl", (0.06, 0.08, 0.10), metallic=0.78, roughness=0.28, panel_scale=5.0)
    m_red = mat_hull("ZeroRed", (0.78, 0.08, 0.08), metallic=0.45, roughness=0.26, panel_scale=5.0)
    m_wht = mat_hull("ZeroWht", (0.78, 0.82, 0.84), metallic=0.50, roughness=0.30, panel_scale=5.0)
    m_yel = mat_hull("ZeroYel", (0.86, 0.68, 0.12), metallic=0.50, roughness=0.28, panel_scale=5.0)
    m_can = mat_glass("ZeroCan", (0.14, 0.68, 0.96))

    _link(cyl_scifi((0, -0.04, 0), 0.17, 1.88, m_ijn, (math.pi * 0.5, 0, 0), verts=26, bevel_w=0.014), root)
    _link(cyl_scifi((0, 0.78, 0), 0.175, 0.34, m_cwl, (math.pi * 0.5, 0, 0), verts=26, bevel_w=0.012), root)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.11, radius2=0.02, depth=0.22, location=(0, 1.03, 0), rotation=(-math.pi * 0.5, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(m_wht); bpy.ops.object.shade_smooth(); _link(o, root)
    _link(cyl_scifi((0, -0.50, 0), 0.132, 0.14, m_wht, (math.pi * 0.5, 0, 0), verts=24, bevel_w=0.008), root)
    for sx in (-1, 1):
        _link(box_scifi((sx * 0.56, 0.14, -0.03), (1.10, 0.42, 0.055), m_lit, bevel_w=0.01), root)
        _link(box_scifi((sx * 0.44, 0.34, -0.015), (0.34, 0.08, 0.04), m_yel, bevel_w=0.005), root)
        _link(cyl_scifi((sx * 0.72, 0.12, 0.012), 0.19, 0.028, m_wht, verts=28, bevel_w=0.004), root)
        _link(cyl_scifi((sx * 0.72, 0.12, 0.020), 0.155, 0.032, m_red, verts=28, bevel_w=0.004), root)
    _link(box_scifi((0, -0.80, 0.02), (0.86, 0.25, 0.045), m_ijn, bevel_w=0.008), root)
    _link(box_scifi((0, -0.84, 0.16), (0.09, 0.30, 0.25), m_red, bevel_w=0.01), root)
    _link(sph_scifi((0, 0.02, 0.14), (0.10, 0.30, 0.10), m_can), root)
    _add_jet_glow(root, (0, -1.04, -0.02), 0.05, 0.20, (1.0, 0.52, 0.16))


def build_shinden(root):
    # Futuristic Canard Pusher-Jet Starfighter!
    m_tl = mat_hull("ShinTeal", (0.10, 0.34, 0.32), metallic=0.72, roughness=0.26, panel_scale=4.5, panel_contrast=0.14)
    m_dk = mat_hull("ShinDark", (0.06, 0.20, 0.22), metallic=0.76, roughness=0.30, panel_scale=4.5, panel_contrast=0.14)
    m_sl = mat_hull("ShinSilv", (0.56, 0.66, 0.74), metallic=0.88, roughness=0.22, panel_scale=4.5, panel_contrast=0.12)
    m_rd = mat_hull("ShinRed",  (0.80, 0.10, 0.12), metallic=0.55, roughness=0.26, panel_scale=5.0)
    m_yl = mat_hull("ShinYel",  (0.88, 0.68, 0.12), metallic=0.65, roughness=0.26, panel_scale=5.0)
    m_cn = mat_glass("ShinCan", (0.14, 0.72, 1.00))
    m_gl = mat_hull("ShinGlow", (0.20, 0.90, 1.00), emit=5.5, emit_col=(0.18, 0.88, 1.00))

    _link(cyl_scifi((0, 0.14, 0), 0.155, 1.98, m_tl, (math.pi * 0.5, 0, 0), verts=26, bevel_w=0.014), root)
    _link(box_scifi((0, 0.72, 0.01), (0.98, 0.20, 0.045), m_sl, bevel_w=0.008), root)
    for sx in (-1, 1):
        _link(box_scifi((sx * 0.58, -0.36, -0.02), (1.08, 0.52, 0.055), m_dk, (0, 0, sx * -0.26), bevel_w=0.01), root)
        _link(box_scifi((sx * 0.56, -0.50, 0.14), (0.08, 0.38, 0.24), m_yl, bevel_w=0.008), root)
        _link(box_scifi((sx * 0.58, -0.14, 0.015), (0.86, 0.05, 0.03), m_gl, (0, 0, sx * -0.26), bevel_w=0.003), root)
        _link(cyl_scifi((sx * 0.78, -0.54, 0.02), 0.155, 0.032, m_rd, verts=26, bevel_w=0.004), root)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.14, radius2=0.04, depth=0.22, location=(0, -0.92, 0), rotation=(math.pi * 0.5, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(m_rd); bpy.ops.object.shade_smooth(); _link(o, root)
    _add_jet_glow(root, (0, -1.08, 0.0), 0.08, 0.26, (0.20, 0.90, 1.0))
    _link(sph_scifi((0, 0.20, 0.14), (0.10, 0.28, 0.10), m_cn), root)


# =========================================================================
# Standard Enemies & Boss Turret (Unified AgX Sci-Fi PBR!)
# =========================================================================
def render_enemies_and_turret():
    # 1. Enemy Fighter (216x216, facing DOWN -Y)
    scene = setup_cinematic_scene(ortho_scale=2.55, res_x=216, res_y=216, samples=24, use_telephoto=True, lens_mm=120.0)
    m_o = mat_hull("EF_O", (0.18, 0.26, 0.18), metallic=0.62, roughness=0.34, panel_scale=4.0)
    m_d = mat_hull("EF_D", (0.10, 0.14, 0.16), metallic=0.72, roughness=0.34, panel_scale=4.5)
    m_r = mat_hull("EF_R", (0.72, 0.12, 0.10), metallic=0.55, roughness=0.28)
    m_a = mat_hull("EF_A", (0.86, 0.62, 0.12), metallic=0.55, roughness=0.28)
    m_g = mat_glass("EF_G", (0.90, 0.36, 0.10))
    m_j = mat_hull("EF_J", (1.0, 0.45, 0.15), emit=5.5)
    cyl_scifi((0, 0.05, 0), 0.19, 1.75, m_o, (math.pi * 0.5, 0, 0), verts=22)
    box_scifi((0, -0.78, 0), (0.30, 0.26, 0.24), m_a)
    box_scifi((0, -0.05, -0.02), (1.92, 0.44, 0.08), m_o)
    for sx in (-0.72, 0.72):
        cyl_scifi((sx, -0.05, 0.03), 0.15, 0.04, m_r, verts=22)
    box_scifi((0, 0.72, 0.02), (0.86, 0.24, 0.06), m_d)
    sph_scifi((0, -0.10, 0.16), (0.12, 0.24, 0.10), m_g)
    cyl_scifi((0, 0.96, 0), 0.06, 0.16, m_j, (math.pi * 0.5, 0, 0), verts=14, bevel_w=0.0)
    scene.render.filepath = os.path.join(OUT_DIR, "enemy_fighter.png")
    bpy.ops.render.render(write_still=True)

    # 2. Heavy Twin-Tail Bomber (576x448, facing DOWN -Y)
    scene = setup_cinematic_scene(ortho_scale=5.65, res_x=576, res_y=448, samples=28, use_telephoto=True, lens_mm=118.0)
    m_b = mat_hull("EB_B", (0.22, 0.28, 0.22), metallic=0.62, roughness=0.34, panel_scale=2.8)
    m_w = mat_hull("EB_W", (0.16, 0.22, 0.18), metallic=0.58, roughness=0.36, panel_scale=2.8)
    m_t = mat_hull("EB_T", (0.42, 0.48, 0.52), metallic=0.80, roughness=0.26, panel_scale=3.2)
    m_r = mat_hull("EB_R", (0.68, 0.10, 0.10), metallic=0.58, roughness=0.28)
    m_g = mat_glass("EB_G", (0.12, 0.58, 0.92))
    m_c = mat_hull("EB_C", (0.18, 0.86, 1.00), emit=5.5)
    m_d = mat_hull("EB_D", (0.08, 0.10, 0.12), metallic=0.76, roughness=0.38)
    cyl_scifi((0, 0.10, 0), 0.36, 3.20, m_b, (math.pi * 0.5, 0, 0), verts=28)
    box_scifi((0, -1.35, 0.12), (0.46, 0.54, 0.30), m_g)
    box_scifi((0, -0.25, 0.26), (0.42, 0.56, 0.22), m_t)
    for ox in (-0.08, 0.08):
        cyl_scifi((ox, -0.62, 0.28), 0.045, 0.48, m_d, (math.pi * 0.5, 0, 0), verts=14)
    box_scifi((0, -0.22, -0.02), (4.65, 0.92, 0.12), m_w)
    box_scifi((0, -0.22, 0.05), (4.40, 0.24, 0.06), m_t)
    for ex in (-1.55, -0.82, 0.82, 1.55):
        add_warp_nacelle((ex, -0.58, 0.06), 1.08, 0.30, m_t, m_d, m_c)
    for sx in (-2.05, 2.05):
        box_scifi((sx, -0.22, 0.06), (0.36, 0.54, 0.06), m_r)
    box_scifi((0, 1.48, 0.06), (1.90, 0.46, 0.08), m_w)
    for tx in (-0.86, 0.86):
        box_scifi((tx, 1.48, 0.22), (0.14, 0.54, 0.36), m_r)
    scene.render.filepath = os.path.join(OUT_DIR, "enemy_bomber.png")
    bpy.ops.render.render(write_still=True)

    # 3. Armored Naval Gunboat (320x440)
    scene = setup_cinematic_scene(ortho_scale=3.75, res_x=320, res_y=440, samples=24, use_telephoto=True, lens_mm=120.0)
    m_h = mat_hull("GB_H", (0.20, 0.26, 0.32), metallic=0.72, roughness=0.34, panel_scale=3.2)
    m_k = mat_hull("GB_K", (0.36, 0.32, 0.24), metallic=0.35, roughness=0.46, panel_scale=3.5)
    m_s = mat_hull("GB_S", (0.48, 0.54, 0.60), metallic=0.82, roughness=0.26, panel_scale=3.5)
    m_g = mat_hull("GB_G", (0.12, 0.15, 0.18), metallic=0.78, roughness=0.34)
    m_c = mat_hull("GB_C", (0.20, 0.86, 1.00), emit=4.8)
    m_r = mat_hull("GB_R", (0.72, 0.14, 0.12), metallic=0.55, roughness=0.28)
    box_scifi((0, 0.0, 0.0), (1.30, 3.10, 0.36), m_h)
    box_scifi((0, -1.65, 0.0), (0.85, 0.60, 0.34), m_h)
    box_scifi((0, 0.05, 0.20), (1.02, 2.70, 0.10), m_k)
    box_scifi((0, 0.45, 0.42), (0.76, 0.90, 0.36), m_s)
    box_scifi((0, 0.55, 0.64), (0.40, 0.36, 0.16), m_r)
    box_scifi((0, 0.20, 0.60), (0.52, 0.08, 0.06), m_c, bevel_w=0.0)
    cyl_scifi((0, -0.78, 0.38), 0.36, 0.26, m_s, verts=28)
    for ox in (-0.12, 0.12):
        cyl_scifi((ox, -1.26, 0.40), 0.06, 0.74, m_g, (math.pi * 0.5, 0, 0), verts=16)
    cyl_scifi((0, 1.15, 0.34), 0.26, 0.22, m_s, verts=24)
    cyl_scifi((0, 1.48, 0.36), 0.06, 0.50, m_g, (math.pi * 0.5, 0, 0), verts=16)
    scene.render.filepath = os.path.join(OUT_DIR, "enemy_gunboat.png")
    bpy.ops.render.render(write_still=True)

    # 4. Boss Destructible Heavy Plasma Turret (288x288)
    scene = setup_cinematic_scene(ortho_scale=2.55, res_x=288, res_y=288, samples=28, use_telephoto=True, lens_mm=120.0)
    m_ts = mat_hull("BT_S", (0.34, 0.40, 0.46), metallic=0.84, roughness=0.26, panel_scale=3.8)
    m_td = mat_hull("BT_D", (0.12, 0.15, 0.20), metallic=0.82, roughness=0.34, panel_scale=4.2)
    m_tg = mat_hull("BT_G", (0.82, 0.58, 0.14), metallic=0.86, roughness=0.22)
    m_tc = mat_hull("BT_C", (0.20, 0.88, 1.00), emit=5.5)
    cyl_scifi((0, 0.16, 0.18), 0.78, 0.34, m_td, verts=32)
    cyl_scifi((0, 0.16, 0.38), 0.62, 0.26, m_ts, verts=28)
    add_deflector_core((0, 0.20, 0.52), 0.26, m_tg, m_td, m_tc)
    for ox in (-0.22, 0.22):
        box_scifi((ox, -0.34, 0.34), (0.20, 0.52, 0.22), m_ts)
        cyl_scifi((ox, -0.78, 0.34), 0.085, 0.72, m_td, (math.pi * 0.5, 0, 0), verts=20)
        cyl_scifi((ox, -1.16, 0.34), 0.06, 0.08, m_tc, (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)
    scene.render.filepath = os.path.join(OUT_DIR, "boss1_turret.png")
    bpy.ops.render.render(write_still=True)
    print("[SCIFI_FLEET] Rendered enemy_fighter, enemy_bomber, enemy_gunboat, boss1_turret!")


_render_5bank("p51", build_p51)
_render_5bank("p38", build_p38)
_render_5bank("spitfire", build_spitfire)
_render_5bank("bf109", build_bf109)
_render_5bank("zero", build_zero)
_render_5bank("shinden", build_shinden)
render_enemies_and_turret()
print("=== ALL SCIFI V8 FLEET ASSETS RENDERED CLEANLY ===")
