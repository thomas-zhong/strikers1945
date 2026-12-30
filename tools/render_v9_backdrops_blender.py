"""Render ALL 10 remaining stage backdrops + volumetric cloud deck in Blender 4.0.2 Cycles AgX PBR.

Upgrades the 2D PIL backdrops to true 3D aerial cinematography (Sky Force / Raiden V / Star Trek
level depth, PBR water/metal reflections, raking 3D shadows, glowing tactical lights, and
mathematically seamless vertical tiling along Y = [-6.4, +6.4]) while maintaining >= 8:1 bullet
readability contrast.

Run:
  /usr/bin/blender -b --python tools/render_v9_backdrops_blender.py
"""
import bpy
import math
import os
import random
import sys
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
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

OUT_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "reference", "tmp_v9_backdrops")
os.makedirs(OUT_DIR, exist_ok=True)

TILE_H = 12.8
HALF_H = 6.4
HALF_W = 4.48  # 896 / 1280 * 12.8 / 2


def setup_backdrop_scene(samples=16, exposure=-0.95, transparent=False, sun_col=(1.0, 0.93, 0.82), sun_energy=4.0, rim_col=(0.30, 0.65, 1.0), rim_energy=1.35):
    scene = pbr.setup_cinematic_scene(
        ortho_scale=TILE_H,
        res_x=896,
        res_y=1280,
        samples=samples,
        use_telephoto=False,
        enable_compositor=True,
        emissive_out_dir=None,
    )
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.adaptive_threshold = 0.035
    scene.render.film_transparent = transparent
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - High Contrast"
        scene.view_settings.exposure = exposure
    except Exception:
        scene.view_settings.exposure = exposure

    # Adjust key/rim light energy & color
    for obj in scene.objects:
        if obj.type == "LIGHT":
            if obj.name == "TopLeftKey":
                obj.data.energy = sun_energy
                obj.data.color = sun_col
            elif obj.name == "StarfleetRim":
                obj.data.energy = rim_energy
                obj.data.color = rim_col
            elif obj.name == "CinemaFill":
                obj.data.energy = 0.35

    # Tune glare subtly for tactical lights (never blow out terrain)
    ct = scene.node_tree
    for n in ct.nodes:
        if n.type == "GLARE":
            if n.glare_type == "FOG_GLOW":
                n.threshold = 1.4
                n.mix = -0.45
            elif n.glare_type == "STREAKS":
                n.threshold = 2.8
                n.mix = -0.82
    return scene


def periodic_coords(nt, scale_x=1.0, scale_y=1.0, seed=0.0):
    """Build mathematically seamless Y-periodic 3D texture vector (X, cos(2pi*y/H), sin(2pi*y/H))."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # theta = y * (2*pi / TILE_H)
    m_th = nt.nodes.new("ShaderNodeMath")
    m_th.operation = "MULTIPLY"
    m_th.inputs[1].default_value = (2.0 * math.pi) / TILE_H
    nt.links.new(sep.outputs["Y"], m_th.inputs[0])

    n_cos = nt.nodes.new("ShaderNodeMath")
    n_cos.operation = "COSINE"
    nt.links.new(m_th.outputs["Value"], n_cos.inputs[0])

    n_sin = nt.nodes.new("ShaderNodeMath")
    n_sin.operation = "SINE"
    nt.links.new(m_th.outputs["Value"], n_sin.inputs[0])

    m_x = nt.nodes.new("ShaderNodeMath")
    m_x.operation = "MULTIPLY"
    m_x.inputs[1].default_value = scale_x
    nt.links.new(sep.outputs["X"], m_x.inputs[0])

    add_seed = nt.nodes.new("ShaderNodeMath")
    add_seed.operation = "ADD"
    add_seed.inputs[1].default_value = seed
    nt.links.new(m_x.outputs["Value"], add_seed.inputs[0])

    m_c = nt.nodes.new("ShaderNodeMath")
    m_c.operation = "MULTIPLY"
    m_c.inputs[1].default_value = scale_y * 2.0
    nt.links.new(n_cos.outputs["Value"], m_c.inputs[0])

    m_s = nt.nodes.new("ShaderNodeMath")
    m_s.operation = "MULTIPLY"
    m_s.inputs[1].default_value = scale_y * 2.0
    nt.links.new(n_sin.outputs["Value"], m_s.inputs[0])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_seed.outputs["Value"], comb.inputs["X"])
    nt.links.new(m_c.outputs["Value"], comb.inputs["Y"])
    nt.links.new(m_s.outputs["Value"], comb.inputs["Z"])
    return comb.outputs["Vector"]


def mat_periodic_water(name, col_deep, col_shallow, rough=0.14, wave_scale=1.6, bump=0.28, seed=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    vec = periodic_coords(nt, scale_x=wave_scale, scale_y=wave_scale, seed=seed)

    # Large ocean swells
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.8
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.60
    nt.links.new(vec, n1.inputs["Vector"])

    # Fine choppy wavelets
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 6.5
    n2.inputs["Detail"].default_value = 6.0
    n2.inputs["Roughness"].default_value = 0.55
    nt.links.new(vec, n2.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (*col_deep, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*col_shallow, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    # Combine bumps
    add_b = nt.nodes.new("ShaderNodeMath")
    add_b.operation = "MULTIPLY_ADD"
    add_b.inputs[1].default_value = 0.35
    nt.links.new(n2.outputs["Fac"], add_b.inputs[0])
    nt.links.new(n1.outputs["Fac"], add_b.inputs[2])

    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = bump
    bm.inputs["Distance"].default_value = 0.08
    nt.links.new(add_b.outputs["Value"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_periodic_terrain(name, col_a, col_b, col_c=None, scale=1.1, rough=0.82, bump=0.45, seed=3.0, metallic=0.04):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    vec = periodic_coords(nt, scale_x=scale, scale_y=scale, seed=seed)

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.4
    n1.inputs["Detail"].default_value = 10.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(vec, n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexVoronoi")
    n2.feature = "DISTANCE_TO_EDGE"
    n2.inputs["Scale"].default_value = 3.2
    nt.links.new(vec, n2.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*col_a, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*col_b, 1.0)
    if col_c is not None:
        e = ramp.color_ramp.elements.new(0.55)
        e.color = (*col_c, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.45
    nt.links.new(ramp.outputs["Color"], ao.inputs["Color"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.42
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = bump
    bm.inputs["Distance"].default_value = 0.12
    nt.links.new(n1.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def add_ground_plane(mat, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, z))
    obj = bpy.context.active_object
    obj.scale = (11.0, TILE_H * 1.4, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj


def wrap_copies_y(builder_fn, y, *args, **kwargs):
    """Place object at y plus periodic wraps at y - TILE_H / y + TILE_H if near tile seam."""
    builder_fn(y, *args, **kwargs)
    if y > HALF_H - 3.2:
        builder_fn(y - TILE_H, *args, **kwargs)
    if y < -HALF_H + 3.2:
        builder_fn(y + TILE_H, *args, **kwargs)


def add_rock_island(cx, cy, rx, ry, h, mat_rock, mat_moss, mat_foam, seed=1):
    """Sculpted terraced 3D rocky island with organic irregular reef shelf & mossy plateau."""
    rng = random.Random(seed)
    # Organic multi-lobe shallow turquoise coastal reef / foam shelf (never a geometric oval!)
    if mat_foam is not None:
        for fk in range(6):
            ang = rng.uniform(0.0, math.tau)
            dist = rng.uniform(0.10, 0.34)
            fx = cx + math.cos(ang) * rx * dist
            fy = cy + math.sin(ang) * ry * dist
            frx = rx * rng.uniform(0.55, 0.90)
            fry = ry * rng.uniform(0.55, 0.90)
            pbr.sph_scifi(f"Foam_{seed}_{fk}", (fx, fy, 0.005), (frx, fry, 0.025), mat_foam, segs=18, rings=8)

    # Stacked irregular basalt rock lobes
    for layer in range(4):
        frac = 1.0 - layer * 0.20
        lz = 0.06 + layer * (h * 0.26)
        n_lobes = 6 - layer // 2
        for k in range(n_lobes):
            ang = rng.uniform(0.0, math.tau)
            dist = rng.uniform(0.0, 0.36) * frac
            lx = cx + math.cos(ang) * rx * dist
            ly = cy + math.sin(ang) * ry * dist
            lrx = rx * frac * rng.uniform(0.42, 0.76)
            lry = ry * frac * rng.uniform(0.42, 0.76)
            lrz = h * rng.uniform(0.22, 0.36)
            mat = mat_moss if (layer >= 2 and rng.random() > 0.30) else mat_rock
            pbr.sph_scifi(f"Rock_{seed}_{layer}_{k}", (lx, ly, lz), (lrx, lry, lrz), mat, segs=18, rings=10)


def add_bunker_complex(cx, cy, z0, mat_conc, mat_steel, mat_cyan, mat_amber):
    """Detailed 3D military coastal/desert bunker + radar + lights."""
    pbr.box_scifi("BunkBase", (cx, cy, z0 + 0.14), (1.15, 0.85, 0.28), mat_conc, bevel=0.04)
    pbr.box_scifi("BunkRoof", (cx - 0.12, cy, z0 + 0.32), (0.68, 0.56, 0.14), mat_steel, bevel=0.03)
    pbr.cyl_scifi("TurretPad", (cx + 0.30, cy, z0 + 0.32), 0.22, 0.12, mat_steel, verts=20)
    pbr.sph_scifi("RadarDome", (cx - 0.18, cy - 0.06, z0 + 0.42), (0.18, 0.18, 0.15), mat_conc, segs=16, rings=10)
    # Helipad ring + amber beacons
    pbr.torus_scifi("HeliRing", (cx + 0.30, cy, z0 + 0.39), 0.16, 0.018, mat_amber)
    pbr.box_scifi("BunkLight1", (cx - 0.52, cy - 0.36, z0 + 0.29), (0.06, 0.06, 0.04), mat_cyan, bevel=0.0)
    pbr.box_scifi("BunkLight2", (cx - 0.52, cy + 0.36, z0 + 0.29), (0.06, 0.06, 0.04), mat_cyan, bevel=0.0)


def add_destroyer_ship(cx, cy, yaw, mat_hull, mat_dark, mat_cyan, mat_amber):
    """Miniature moored naval escort destroyer silhouette for harbour depth."""
    pbr.box_scifi("ShipHull", (cx, cy, 0.08), (0.34, 1.45, 0.16), mat_hull, rot=(0, 0, yaw), bevel=0.04)
    pbr.box_scifi("ShipBridge", (cx, cy + 0.12, 0.22), (0.22, 0.42, 0.18), mat_dark, rot=(0, 0, yaw), bevel=0.02)
    pbr.cyl_scifi("ShipTurret1", (cx, cy - 0.42, 0.19), 0.08, 0.06, mat_dark, verts=14)
    pbr.box_scifi("ShipGlow", (cx, cy + 0.28, 0.26), (0.16, 0.04, 0.04), mat_cyan, rot=(0, 0, yaw), bevel=0.0)
    pbr.box_scifi("ShipStern", (cx, cy - 0.65, 0.17), (0.08, 0.04, 0.03), mat_amber, rot=(0, 0, yaw), bevel=0.0)


# =========================================================================
# 1. Stage 1 Act 1: Golden Gate Suspension Mega-Bridge & Supercarrier Drydock
# =========================================================================
def render_stage1_bay():
    scene = setup_backdrop_scene(samples=16, exposure=-0.92, sun_col=(1.0, 0.90, 0.76), sun_energy=4.3)
    for obj in scene.objects:
        if obj.type == "LIGHT" and obj.name == "TopLeftKey":
            obj.rotation_euler = Vector((0.82, -0.54, -0.48)).normalized().to_track_quat("-Z", "Y").to_euler()

    m_water = mat_periodic_water("BayWater", (0.012, 0.042, 0.100), (0.028, 0.090, 0.178), rough=0.12, wave_scale=1.5, bump=0.26, seed=1.1)
    m_rock = mat_periodic_terrain("BayRock", (0.06, 0.068, 0.075), (0.14, 0.145, 0.135), (0.10, 0.105, 0.10), scale=1.5, rough=0.84, bump=0.52, seed=2.2)
    m_moss = mat_periodic_terrain("BayMoss", (0.035, 0.085, 0.052), (0.085, 0.155, 0.088), scale=1.8, rough=0.86, bump=0.38, seed=3.3)
    m_foam = mat_periodic_terrain("SeaFoam", (0.04, 0.14, 0.22), (0.14, 0.29, 0.36), (0.08, 0.21, 0.29), scale=2.6, rough=0.35, bump=0.22, seed=3.9, metallic=0.04)
    m_conc = mat_periodic_terrain("PierConc", (0.15, 0.16, 0.18), (0.22, 0.23, 0.24), scale=3.0, rough=0.70, bump=0.20, seed=4.5, metallic=0.08)
    m_steel = pbr.mat_hull("CarrierSteel", (0.12, 0.15, 0.20), metallic=0.72, roughness=0.32, panel_scale=2.8)
    m_deck = pbr.mat_hull("FlightDeck", (0.08, 0.095, 0.12), metallic=0.32, roughness=0.55, panel_scale=2.4)
    # Iconic Golden Gate International Orange-Red Steel!
    m_gg = pbr.mat_hull("GoldenGateRed", (0.56, 0.12, 0.07), metallic=0.68, roughness=0.30, panel_scale=3.6)
    m_road = pbr.mat_hull("BridgeRoad", (0.06, 0.068, 0.080), metallic=0.10, roughness=0.78, panel_scale=4.0)
    m_cyan = pbr.mat_hull("HarborCyan", (0.35, 0.90, 1.0), emit=5.8)
    m_amber = pbr.mat_hull("HarborAmber", (1.0, 0.70, 0.22), emit=5.6)

    add_ground_plane(m_water, 0.0)

    # Coastal headlands framing the bay entrance (wrapped at Y seam!)
    def bay_headlands(y):
        _add_canyon_cliff_mass(-4.15, y, 1.55, 2.25, 0.95, m_rock, m_moss, seed=11)
        _add_canyon_cliff_mass(4.15, y, 1.55, 2.25, 0.95, m_rock, m_moss, seed=23)

    wrap_copies_y(bay_headlands, 2.6)
    wrap_copies_y(bay_headlands, -3.8)

    # 1. MONUMENTAL GOLDEN GATE MEGA-SUSPENSION BRIDGE spanning the bay at y = +2.65!
    br_y = 2.65
    pbr.box_scifi("GGDeck", (0.0, br_y, 1.12), (9.2, 0.78, 0.16), m_road, bevel=0.02)
    pbr.box_scifi("GGTrussN", (0.0, br_y + 0.40, 1.16), (9.2, 0.09, 0.24), m_gg, bevel=0.015)
    pbr.box_scifi("GGTrussS", (0.0, br_y - 0.40, 1.16), (9.2, 0.09, 0.24), m_gg, bevel=0.015)
    # Twin iconic Art-Deco stepped suspension towers rising high above the deck!
    for side in (-1, 1):
        tx = side * 2.15
        pbr.box_scifi(f"GGPier_{side}", (tx, br_y, 0.45), (0.68, 1.28, 0.90), m_conc, bevel=0.04)
        for ty_off in (-0.42, 0.42):
            pbr.box_scifi(f"GGCol_{side}_{ty_off}", (tx, br_y + ty_off, 1.45), (0.28, 0.26, 2.15), m_gg, bevel=0.03)
        pbr.box_scifi(f"GGCrossTop_{side}", (tx, br_y, 2.42), (0.24, 1.02, 0.16), m_gg, bevel=0.02)
        pbr.box_scifi(f"GGCrossMid_{side}", (tx, br_y, 1.82), (0.24, 0.96, 0.14), m_gg, bevel=0.02)
        pbr.sph_scifi(f"GGBeaconN_{side}", (tx, br_y + 0.42, 2.56), (0.065, 0.065, 0.05), m_amber, segs=10, rings=6)
        pbr.sph_scifi(f"GGBeaconS_{side}", (tx, br_y - 0.42, 2.56), (0.065, 0.065, 0.05), m_amber, segs=10, rings=6)
    # Sweeping main suspension cables + deck streetlights across the span!
    for i in range(-10, 11):
        bx = i * 0.42
        pbr.box_scifi(f"GGLane_{i}", (bx, br_y, 1.21), (0.20, 0.04, 0.01), m_conc, bevel=0.0)
        if i % 2 == 0:
            pbr.sph_scifi(f"GGLitN_{i}", (bx, br_y + 0.34, 1.30), (0.042, 0.042, 0.03), m_amber, segs=8, rings=6)
            pbr.sph_scifi(f"GGLitS_{i}", (bx, br_y - 0.34, 1.30), (0.042, 0.042, 0.03), m_amber, segs=8, rings=6)
    # Catenary cable curves N & S
    for side_y in (-0.42, 0.42):
        for seg in range(-10, 10):
            x0 = seg * 0.42
            x1 = (seg + 1) * 0.42
            xm = 0.5 * (x0 + x1)
            # Parabolic droop between towers at x = +-2.15
            if abs(xm) <= 2.15:
                u = abs(xm) / 2.15
                zm = 1.35 + 1.12 * (u * u)
            else:
                u = max(0.0, 1.0 - (abs(xm) - 2.15) / 2.35)
                zm = 1.25 + 1.22 * (u * u)
            pbr.box_scifi(f"Cable_{side_y}_{seg}", (xm, br_y + side_y, zm), (0.44, 0.055, 0.055), m_gg, bevel=0.0)

    # 2. ENORMOUS ANGLED-DECK NUCLEAR SUPERCARRIER & NAVAL DRYDOCK (y = -2.45)!
    cx, cy = 1.35, -2.45
    # Concrete naval drydock pier + giant gantry cranes on right
    pbr.box_scifi("DrydockPier", (3.05, cy, 0.14), (1.75, 4.4, 0.28), m_conc, bevel=0.04)
    for dy in (-1.4, 0.0, 1.4):
        pbr.box_scifi(f"DockCrane_{dy}", (2.48, cy + dy, 0.48), (0.65, 0.24, 0.42), m_gg, bevel=0.02)
        pbr.box_scifi(f"DockLit_{dy}", (2.22, cy + dy, 0.30), (0.08, 0.28, 0.04), m_cyan, bevel=0.0)
    # Monumental Supercarrier Hull & Angled Flight Deck (Enterprise/Nimitz documentary scale!)
    pbr.box_scifi("CVNHull", (cx, cy, 0.22), (1.18, 4.15, 0.40), m_steel, bevel=0.06)
    pbr.box_scifi("CVNDeckMain", (cx, cy, 0.45), (1.28, 4.05, 0.10), m_deck, bevel=0.03)
    pbr.box_scifi("CVNAngleDeck", (cx - 0.26, cy - 0.18, 0.46), (0.76, 2.75, 0.10), m_deck, rot=(0, 0, 0.18), bevel=0.02)
    # Glowing deck landing centerline & catapult tracks
    pbr.box_scifi("CVNCat1", (cx + 0.14, cy + 1.15, 0.52), (0.04, 1.45, 0.015), m_amber, bevel=0.0)
    pbr.box_scifi("CVNCat2", (cx - 0.14, cy + 1.15, 0.52), (0.04, 1.45, 0.015), m_amber, bevel=0.0)
    pbr.box_scifi("CVNLandLine", (cx - 0.28, cy - 0.18, 0.52), (0.05, 2.45, 0.015), m_cyan, rot=(0, 0, 0.18), bevel=0.0)
    # Carrier Island Superstructure + glowing bridge windows & radar mast
    pbr.box_scifi("CVNIsland", (cx + 0.44, cy - 0.55, 0.78), (0.30, 0.92, 0.58), m_steel, bevel=0.03)
    pbr.box_scifi("CVNBridgeWin", (cx + 0.30, cy - 0.55, 0.95), (0.06, 0.62, 0.08), m_cyan, bevel=0.0)
    pbr.cyl_scifi("CVNRadar", (cx + 0.44, cy - 0.70, 1.16), 0.12, 0.24, m_conc, verts=12)

    # Escort destroyer steaming in left channel
    add_destroyer_ship(-1.65, -2.10, -0.05, m_steel, m_conc, m_cyan, m_amber)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage1_bay.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 2. Stage 1 Act 2: High-Altitude Open Ocean & Volcanic Atolls
# =========================================================================
def render_ocean_tile():
    scene = setup_backdrop_scene(samples=20, exposure=-0.90)
    m_water = mat_periodic_water("DeepOcean", (0.012, 0.042, 0.115), (0.028, 0.092, 0.195), rough=0.12, wave_scale=1.3, bump=0.28, seed=4.2)
    m_rock = mat_periodic_terrain("AtollRock", (0.065, 0.072, 0.078), (0.145, 0.142, 0.128), scale=1.6, rough=0.82, bump=0.52, seed=5.1)
    m_moss = mat_periodic_terrain("AtollForest", (0.035, 0.095, 0.055), (0.085, 0.165, 0.085), scale=2.0, rough=0.85, bump=0.40, seed=6.7)
    m_foam = mat_periodic_terrain("AtollFoam", (0.04, 0.14, 0.24), (0.15, 0.32, 0.40), (0.09, 0.23, 0.32), scale=2.8, rough=0.32, bump=0.24, seed=6.9, metallic=0.04)
    m_conc = pbr.mat_hull("AtollConc", (0.16, 0.18, 0.20), metallic=0.18, roughness=0.60, panel_scale=2.4)
    m_steel = pbr.mat_hull("AtollSteel", (0.12, 0.15, 0.20), metallic=0.68, roughness=0.32, panel_scale=3.2)
    m_cyan = pbr.mat_hull("AtollCyan", (0.35, 0.90, 1.0), emit=5.5)
    m_amber = pbr.mat_hull("AtollAmber", (1.0, 0.66, 0.20), emit=4.8)

    add_ground_plane(m_water, 0.0)

    def island_a(y):
        add_rock_island(-2.45, y, 1.45, 1.55, 0.72, m_rock, m_moss, m_foam, seed=31)
        add_bunker_complex(-2.35, y + 0.10, 0.38, m_conc, m_steel, m_cyan, m_amber)

    def island_b(y):
        add_rock_island(2.35, y, 1.55, 1.68, 0.78, m_rock, m_moss, m_foam, seed=47)
        pbr.box_scifi("AtollPier", (1.25, y - 0.55, 0.08), (1.10, 0.28, 0.14), m_conc, bevel=0.02)
        pbr.box_scifi("AtollLit", (0.76, y - 0.55, 0.17), (0.06, 0.06, 0.04), m_amber, bevel=0.0)
        add_bunker_complex(2.40, y - 0.15, 0.42, m_conc, m_steel, m_cyan, m_amber)

    def island_c(y):
        add_rock_island(2.90, y, 0.85, 0.70, 0.42, m_rock, m_moss, m_foam, seed=59)

    wrap_copies_y(island_a, 1.4)
    wrap_copies_y(island_b, -3.5)
    wrap_copies_y(island_c, 3.8)
    wrap_copies_y(lambda y: add_destroyer_ship(-0.85, y, -0.12, m_steel, m_conc, m_cyan, m_amber), -1.2)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_ocean_tile.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 3. Stage 2: BBC Frozen Planet Antarctic Ross Ice Shelf, Calving Mega-Berg & Icebreaker
# =========================================================================
def _build_ice_shelf_cliff(name, x_outer, pts_xy, z_bot, z_top, mat_top, mat_cliff):
    """Build a monumental sheared Antarctic vertical ice-shelf plateau mesh with jagged calving cliff face."""
    mesh = bpy.data.meshes.new(name + "_m")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    # Polygon loop: cliff edge pts from bottom to top, closed on x_outer side
    poly = list(pts_xy) + [(x_outer, pts_xy[-1][1]), (x_outer, pts_xy[0][1])]
    n = len(poly)
    verts = [(x, y, z_bot) for (x, y) in poly] + [(x, y, z_top) for (x, y) in poly]
    faces = []
    # Top plateau face (idx 0 = top mat)
    top_f = list(range(n, 2 * n))
    if x_outer > 0:
        top_f = list(reversed(top_f))
    faces.append(tuple(top_f))
    # Vertical sheared blue glacial cliff walls (idx 1 = cliff mat)
    wall_faces = []
    for i in range(n):
        j = (i + 1) % n
        if x_outer < 0:
            wall_faces.append((i, j, n + j, n + i))
        else:
            wall_faces.append((j, i, n + i, n + j))
    all_faces = faces + wall_faces
    mesh.from_pydata(verts, [], all_faces)
    mesh.update()
    obj.data.materials.append(mat_top)
    obj.data.materials.append(mat_cliff)
    for fi, p in enumerate(mesh.polygons):
        p.material_index = 0 if fi == 0 else 1
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.04
    bev.segments = 2
    bev.limit_method = "ANGLE"
    return obj


def _build_tabular_berg(name, cx, cy, pts_rel, z_bot, z_top, mat_top, mat_cliff):
    """Build a monumental flat-topped Antarctic calving tabular iceberg (A-68 documentary scale)."""
    mesh = bpy.data.meshes.new(name + "_m")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = len(pts_rel)
    verts = [(cx + x, cy + y, z_bot) for (x, y) in pts_rel] + [(cx + x, cy + y, z_top) for (x, y) in pts_rel]
    faces = [tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj.data.materials.append(mat_top)
    obj.data.materials.append(mat_cliff)
    for fi, p in enumerate(mesh.polygons):
        p.material_index = 0 if fi == 0 else 1
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.035
    bev.segments = 2
    bev.limit_method = "ANGLE"
    return obj


def render_stage2_arctic():
    scene = setup_backdrop_scene(
        samples=18,
        exposure=-0.94,
        sun_col=(0.88, 0.95, 1.0),
        sun_energy=4.4,
        rim_col=(0.20, 0.78, 1.0),
        rim_energy=1.75,
    )
    # Low-angle polar golden-blue documentary sun -> HUGE dramatic ice-shelf cliff shadows across the Southern Ocean!
    for obj in scene.objects:
        if obj.type == "LIGHT" and obj.name == "TopLeftKey":
            obj.rotation_euler = Vector((0.86, -0.46, -0.40)).normalized().to_track_quat("-Z", "Y").to_euler()

    m_water = mat_periodic_water("SouthernOcean", (0.006, 0.028, 0.062), (0.016, 0.062, 0.118), rough=0.10, wave_scale=1.5, bump=0.24, seed=7.1)
    # Wind-carved Antarctic sastrugi glacier top (muted cool slate-ice so bullets pop at >10:1 contrast!)
    m_shelf_top = mat_periodic_terrain("RossShelfTop", (0.14, 0.21, 0.29), (0.24, 0.34, 0.44), (0.19, 0.28, 0.36), scale=1.8, rough=0.44, bump=0.34, seed=8.3, metallic=0.06)
    # Deep glowing compressed ancient glacial-blue sheared vertical cliff face!
    m_shelf_cliff = mat_periodic_terrain("GlacierBlueCliff", (0.05, 0.22, 0.38), (0.14, 0.44, 0.64), (0.09, 0.33, 0.52), scale=2.6, rough=0.20, bump=0.38, seed=8.9, metallic=0.12)
    m_crevasse = pbr.mat_hull("CrevasseChasm", (0.02, 0.12, 0.24), metallic=0.10, roughness=0.25, panel_scale=4.0)
    m_crev_glow = pbr.mat_hull("CrevasseCyan", (0.16, 0.62, 0.90), emit=2.6)
    m_steel = pbr.mat_hull("ArcticSteel", (0.11, 0.15, 0.20), metallic=0.72, roughness=0.30, panel_scale=3.0)
    m_brk_red = pbr.mat_hull("BreakerRed", (0.60, 0.10, 0.08), metallic=0.56, roughness=0.28, panel_scale=3.2)
    m_brk_wht = pbr.mat_hull("BreakerWhite", (0.54, 0.60, 0.66), metallic=0.42, roughness=0.30, panel_scale=3.4)
    m_cyan = pbr.mat_hull("ArcticCyan", (0.32, 0.92, 1.0), emit=5.8)
    m_amber = pbr.mat_hull("ArcticAmber", (1.0, 0.66, 0.20), emit=5.6)

    add_ground_plane(m_water, 0.0)

    # 1. COLOSSAL CONTINUOUS LEFT ANTARCTIC ROSS ICE SHELF (exact Y-periodic cliff coastline at y=-6.4 & y=+6.4!)
    left_cliff = [
        (-2.35, -6.4), (-2.10, -5.2), (-2.55, -3.9), (-1.75, -2.5), (-1.62, -1.1),
        (-2.25, 0.2), (-1.85, 1.6), (-1.55, 2.9), (-2.42, 4.3), (-2.05, 5.4), (-2.35, 6.4),
    ]
    # Extend periodic seam smoothly past ±6.4 so shadow & cliff never break!
    left_ext = [(-2.05, -7.4)] + left_cliff + [(-2.10, 7.6)]
    _build_ice_shelf_cliff("RossShelfLeft", -5.6, left_ext, 0.0, 1.15, m_shelf_top, m_shelf_cliff)

    # 2. COLOSSAL RIGHT ANTARCTIC ICE SHELF WALL (with dramatic calving bay notch!)
    right_cliff = [
        (2.45, -6.4), (2.20, -5.0), (2.85, -3.5), (3.10, -1.8), (2.60, -0.3),
        (1.88, 1.1), (1.72, 2.6), (2.35, 4.0), (2.15, 5.3), (2.45, 6.4),
    ]
    right_ext = [(2.15, -7.5)] + right_cliff + [(2.20, 7.8)]
    _build_ice_shelf_cliff("RossShelfRight", 5.6, right_ext, 0.0, 1.25, m_shelf_top, m_shelf_cliff)

    # Deep glacial crevasse fracture trenches slicing across both monumental ice shelves!
    crevasses = [
        (-3.4, -3.4, 1.85, 0.14, 0.35, 1.16),
        (-3.1, -1.8, 1.55, 0.11, 0.22, 1.16),
        (-3.5, 2.2, 1.95, 0.15, -0.28, 1.16),
        (-3.0, 4.6, 1.45, 0.10, 0.18, 1.16),
        (3.4, 0.6, 1.75, 0.14, -0.32, 1.26),
        (3.5, 3.4, 1.85, 0.13, 0.25, 1.26),
        (3.6, -4.4, 1.65, 0.12, -0.20, 1.26),
    ]
    for ci, (cx, cy, clen, cw, cang, cz) in enumerate(crevasses):
        pbr.box_scifi(f"Crev_{ci}", (cx, cy, cz), (clen, cw, 0.05), m_crevasse, rot=(0, 0, cang), bevel=0.01)
        pbr.box_scifi(f"CrevGlow_{ci}", (cx, cy, cz + 0.015), (clen * 0.85, cw * 0.35, 0.03), m_crev_glow, rot=(0, 0, cang), bevel=0.0)

    # 3. MONUMENTAL CALVING TABULAR MEGA-ICEBERG (A-68 style!) freshly sheared off the right cliff into the bay!
    berg_pts = [
        (-0.85, -1.25), (0.62, -1.45), (1.02, -0.35), (0.78, 1.05), (-0.32, 1.38), (-0.98, 0.42),
    ]
    _build_tabular_berg("CalvingMegaBerg", 1.35, -2.35, berg_pts, 0.0, 0.92, m_shelf_top, m_shelf_cliff)
    # Smaller jagged calving icebergs + drifting brash-ice floes scattered in the Southern Ocean channel!
    rng = random.Random(2026)
    mini_bergs = [
        (0.55, 3.65, 0.58, 0.46),
        (-0.78, 4.95, 0.42, 0.35),
        (-0.92, -4.85, 0.52, 0.40),
        (0.32, -0.55, 0.34, 0.28),
        (-1.15, 0.55, 0.38, 0.32),
        (0.82, 1.65, 0.30, 0.24),
    ]
    for mi, (mx, my, mrx, mry) in enumerate(mini_bergs):
        pts = []
        for k in range(6):
            a = k * (math.tau / 6.0) + rng.uniform(-0.2, 0.2)
            r = rng.uniform(0.72, 1.08)
            pts.append((math.cos(a) * mrx * r, math.sin(a) * mry * r))
        wrap_copies_y(
            lambda y, _mi=mi, _mx=mx, _pts=pts: _build_tabular_berg(f"MiniBerg_{_mi}", _mx, y, _pts, 0.0, 0.36, m_shelf_top, m_shelf_cliff),
            my,
        )

    # 4. ARKTIKA-CLASS NUCLEAR ICEBREAKER steaming through the colossal glacial strait (scale anchor!)
    bx, by = -0.42, 1.25
    pbr.box_scifi("BrkHull", (bx, by, 0.22), (0.86, 3.05, 0.38), m_brk_red, bevel=0.09)
    pbr.sph_scifi("BrkBow", (bx, by + 1.55, 0.22), (0.41, 0.56, 0.19), m_brk_red, segs=18, rings=10)
    pbr.box_scifi("BrkSuper1", (bx, by + 0.12, 0.54), (0.62, 1.52, 0.36), m_brk_wht, bevel=0.04)
    pbr.box_scifi("BrkBridge", (bx, by + 0.45, 0.82), (0.72, 0.44, 0.24), m_brk_wht, bevel=0.03)
    pbr.box_scifi("BrkBridgeWin", (bx, by + 0.68, 0.84), (0.56, 0.07, 0.08), m_cyan, bevel=0.0)
    pbr.cyl_scifi("BrkStack", (bx, by - 0.22, 0.90), 0.20, 0.38, m_steel, verts=16)
    pbr.torus_scifi("BrkHeli", (bx, by - 1.12, 0.42), 0.26, 0.024, m_amber)
    # Foaming wake cutting through brash ice
    for wi in range(6):
        wy = by - 1.85 - wi * 0.46
        pbr.sph_scifi(f"WakeL_{wi}", (bx - 0.34 - wi * 0.05, wy, 0.02), (0.22, 0.18, 0.025), m_shelf_cliff, segs=10, rings=6)
        pbr.sph_scifi(f"WakeR_{wi}", (bx + 0.34 + wi * 0.05, wy, 0.02), (0.22, 0.18, 0.025), m_shelf_cliff, segs=10, rings=6)

    # 5. POLAR GEODESIC RADAR CITADEL perched atop the towering right Ross Ice Shelf cliff!
    cx, cy = 3.15, 2.35
    pbr.cyl_scifi("CitBase", (cx, cy, 1.38), 1.05, 0.26, m_steel, verts=6, bevel=0.04)
    pbr.sph_scifi("MainDome", (cx, cy, 1.62), (0.50, 0.50, 0.44), m_brk_wht, segs=22, rings=12)
    pbr.torus_scifi("DomeRing", (cx, cy, 1.54), 0.55, 0.036, m_cyan)
    for ai in range(3):
        ang = ai * (math.tau / 3.0) + 0.5
        dx = cx + math.cos(ang) * 0.78
        dy = cy + math.sin(ang) * 0.78
        pbr.sph_scifi(f"SubDome_{ai}", (dx, dy, 1.54), (0.22, 0.22, 0.18), m_brk_wht, segs=14, rings=8)
        pbr.torus_scifi(f"SubRing_{ai}", (dx, dy, 1.52), 0.25, 0.020, m_amber)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage2_arctic.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 4. Stage 3: Grand Central Vaulted Train-Shed & Circular Turntable Roundhouse
# =========================================================================
def render_stage3_trainyard():
    scene = setup_backdrop_scene(samples=16, exposure=-0.92, sun_col=(1.0, 0.88, 0.72), sun_energy=4.2)
    m_gravel = mat_periodic_terrain("Ballast", (0.052, 0.052, 0.058), (0.105, 0.100, 0.095), scale=2.2, rough=0.90, bump=0.55, seed=12.1)
    m_rail = pbr.mat_hull("RailSteel", (0.30, 0.34, 0.40), metallic=0.88, roughness=0.22, panel_scale=4.0)
    m_tie = pbr.mat_hull("WoodTie", (0.06, 0.045, 0.035), metallic=0.05, roughness=0.88, panel_scale=4.0)
    m_roof = pbr.mat_hull("VaultRoof", (0.13, 0.15, 0.19), metallic=0.72, roughness=0.34, panel_scale=2.6)
    m_rust = pbr.mat_hull("FoundryRust", (0.24, 0.12, 0.08), metallic=0.56, roughness=0.46, panel_scale=2.8)
    m_amber = pbr.mat_hull("FoundryAmber", (1.0, 0.56, 0.16), emit=5.8)
    m_cyan = pbr.mat_hull("SignalCyan", (0.30, 0.88, 1.0), emit=5.2)

    add_ground_plane(m_gravel, 0.0)

    # 3 continuous main-line railway tracks running north-south
    for rx in (-1.55, 0.0, 1.55):
        pbr.box_scifi("BallastBed", (rx, 0.0, 0.03), (1.06, TILE_H * 1.35, 0.06), m_tie, bevel=0.01)
        for dx in (-0.28, 0.28):
            pbr.box_scifi("SteelRail", (rx + dx, 0.0, 0.11), (0.065, TILE_H * 1.35, 0.05), m_rail, bevel=0.008)
        for i in range(-16, 17):
            pbr.box_scifi("Tie", (rx, i * 0.40, 0.075), (0.84, 0.11, 0.03), m_tie, bevel=0.005)

    # 1. MONUMENTAL GRAND CENTRAL VAULTED GLASS-AND-STEEL TRAIN-SHED CATHEDRAL (y = +2.85!)
    sy_cat = 2.85
    pbr.box_scifi("CathedralBaseL", (-2.65, sy_cat, 0.42), (0.72, 4.2, 0.84), m_rust, bevel=0.04)
    pbr.box_scifi("CathedralBaseR", (2.65, sy_cat, 0.42), (0.72, 4.2, 0.84), m_rust, bevel=0.04)
    # Sweeping ribbed cathedral arch vault roof spanning ALL 3 main rail lines!
    pbr.cyl_scifi("VaultShell", (0.0, sy_cat, 0.72), 2.55, 4.10, m_roof, rot=(math.radians(90), 0, 0), verts=24, bevel=0.02)
    ob = bpy.context.active_object
    ob.scale = (1.0, 1.0, 0.36)
    bpy.ops.object.transform_apply(scale=True)
    # 7 heavy external steel structural arch ribs + warm glowing cathedral skylight ridge!
    for ri in range(-3, 4):
        ry = sy_cat + ri * 0.62
        pbr.box_scifi(f"VaultRib_{ri}", (0.0, ry, 1.48), (5.2, 0.14, 0.24), m_rust, bevel=0.02)
    pbr.box_scifi("CatSkylight", (0.0, sy_cat, 1.62), (0.78, 3.85, 0.08), m_amber, bevel=0.0)
    pbr.box_scifi("CatSignalN", (0.0, sy_cat + 2.12, 1.32), (3.8, 0.08, 0.08), m_cyan, bevel=0.0)
    pbr.box_scifi("CatSignalS", (0.0, sy_cat - 2.12, 1.32), (3.8, 0.08, 0.08), m_cyan, bevel=0.0)

    # 2. MONUMENTAL CIRCULAR LOCOMOTIVE TURNTABLE ROUNDHOUSE (y = -3.15!)
    tx, ty = 1.95, -3.15
    pbr.cyl_scifi("TurntablePit", (tx, ty, 0.05), 1.05, 0.10, m_tie, verts=28, bevel=0.01)
    pbr.torus_scifi("TurntableRim", (tx, ty, 0.12), 1.06, 0.045, m_rail)
    pbr.box_scifi("TurntableBridge", (tx, ty, 0.15), (1.96, 0.30, 0.08), m_rust, rot=(0, 0, 0.42), bevel=0.015)
    pbr.sph_scifi("TurntableHub", (tx, ty, 0.22), (0.14, 0.14, 0.06), m_amber, segs=12, rings=6)
    # 7 radial armored roundhouse locomotive stalls curving around the turntable!
    for si in range(7):
        ang = math.radians(-110 + si * 32)
        ca, sa = math.cos(ang), math.sin(ang)
        pbr.box_scifi(f"RoundStall_{si}", (tx + ca * 1.92, ty + sa * 1.92, 0.36), (1.35, 0.62, 0.66), m_roof, rot=(0, 0, ang), bevel=0.03)
        pbr.box_scifi(f"StallLit_{si}", (tx + ca * 1.48, ty + sa * 1.48, 0.70), (0.18, 0.34, 0.04), m_amber, rot=(0, 0, ang), bevel=0.0)
        pbr.box_scifi(f"RadialTrack_{si}", (tx + ca * 1.25, ty + sa * 1.25, 0.10), (0.65, 0.26, 0.03), m_rail, rot=(0, 0, ang), bevel=0.0)

    # Left foundry steel mill smokestacks balancing the roundhouse
    pbr.box_scifi("MillHall", (-3.45, -3.15, 0.36), (1.75, 3.3, 0.72), m_roof, bevel=0.04)
    for dy in (-1.0, 0.0, 1.0):
        pbr.cyl_scifi(f"MillStack_{dy}", (-3.45, -3.15 + dy, 0.92), 0.26, 0.56, m_rust, verts=16)
        pbr.torus_scifi(f"MillGlow_{dy}", (-3.45, -3.15 + dy, 1.21), 0.18, 0.025, m_amber)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage3_trainyard.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 5. Stage 4 Act 1: Arc de Triomphe Star-Plaza Metropolis & Supertall Skyline
# =========================================================================
def render_stage4_city_ruins():
    scene = setup_backdrop_scene(samples=16, exposure=-0.94, sun_col=(1.0, 0.85, 0.68), sun_energy=4.2, rim_col=(0.28, 0.70, 1.0), rim_energy=1.55)
    for obj in scene.objects:
        if obj.type == "LIGHT" and obj.name == "TopLeftKey":
            obj.rotation_euler = Vector((0.84, -0.50, -0.44)).normalized().to_track_quat("-Z", "Y").to_euler()

    m_asphalt = mat_periodic_terrain("CityRoad", (0.042, 0.048, 0.060), (0.080, 0.086, 0.102), scale=2.0, rough=0.80, bump=0.35, seed=15.0)
    m_stone = mat_periodic_terrain("MonumentStone", (0.20, 0.19, 0.17), (0.29, 0.27, 0.24), scale=3.4, rough=0.65, bump=0.25, seed=16.2, metallic=0.08)
    m_bldg_a = pbr.mat_hull("TowerA", (0.11, 0.14, 0.19), metallic=0.52, roughness=0.42, panel_scale=2.2)
    m_bldg_b = pbr.mat_hull("TowerB", (0.17, 0.16, 0.15), metallic=0.38, roughness=0.52, panel_scale=2.6)
    m_amber = pbr.mat_hull("CityAmber", (1.0, 0.62, 0.18), emit=5.8)
    m_cyan = pbr.mat_hull("CityCyan", (0.30, 0.88, 1.0), emit=5.4)
    m_fire = pbr.mat_hull("EmberGlow", (1.0, 0.30, 0.08), emit=6.5)

    add_ground_plane(m_asphalt, 0.0)

    # Grand Central Boulevard + 8-spoke Place de l'Etoile Star Plaza!
    for i in range(-8, 9):
        ly = i * 0.80
        if abs(ly) > 2.2:
            pbr.box_scifi(f"Lane_{i}", (0.0, ly, 0.02), (0.06, 0.36, 0.01), m_stone, bevel=0.0)
            if i % 2 == 0:
                pbr.sph_scifi(f"LampL_{i}", (-0.92, ly, 0.14), (0.045, 0.045, 0.035), m_amber, segs=8, rings=6)
                pbr.sph_scifi(f"LampR_{i}", (0.92, ly, 0.14), (0.045, 0.045, 0.035), m_amber, segs=8, rings=6)

    # MONUMENTAL ARC DE TRIOMPHE / STAR PLAZA CENTERPIECE (y = 0.0)!
    pbr.cyl_scifi("StarPlazaOuter", (0.0, 0.0, 0.04), 2.15, 0.08, m_asphalt, verts=32, bevel=0.01)
    pbr.torus_scifi("StarRing", (0.0, 0.0, 0.09), 2.08, 0.035, m_amber, segs=40)
    pbr.cyl_scifi("StarPlazaInner", (0.0, 0.0, 0.08), 1.38, 0.12, m_stone, verts=28, bevel=0.02)
    # 12 radial star-plaza promenade spokes + glowing lanterns
    for k in range(12):
        ang = k * (math.tau / 12.0)
        pbr.sph_scifi(f"PlazaLamp_{k}", (math.cos(ang) * 1.48, math.sin(ang) * 1.48, 0.18), (0.055, 0.055, 0.04), m_amber, segs=8, rings=6)
    # Monumental Triumphal Arch (Arc de Triomphe sculpted twin piers + grand vault attic!)
    pbr.box_scifi("ArchBase", (0.0, 0.0, 0.22), (1.42, 0.92, 0.34), m_stone, bevel=0.04)
    pbr.box_scifi("ArchPierL", (-0.48, 0.0, 0.82), (0.42, 0.84, 1.05), m_stone, bevel=0.04)
    pbr.box_scifi("ArchPierR", (0.48, 0.0, 0.82), (0.42, 0.84, 1.05), m_stone, bevel=0.04)
    pbr.box_scifi("ArchAttic", (0.0, 0.0, 1.38), (1.52, 0.96, 0.36), m_stone, bevel=0.05)
    pbr.box_scifi("ArchRoof", (0.0, 0.0, 1.60), (1.28, 0.72, 0.10), m_bldg_a, bevel=0.02)
    pbr.sph_scifi("EternalFlame", (0.0, 0.0, 0.42), (0.14, 0.14, 0.08), m_fire, segs=12, rings=8)

    # Towering Stepped Art-Deco Supertall Skyscrapers (Empire State / Manhattan scale!) framing corners
    towers = [
        (-2.85, -4.45, 1.75, 1.85, 1.55, True),
        (2.85, -4.45, 1.75, 1.85, 1.45, False),
        (-2.95, 4.45, 1.75, 1.85, 1.65, False),
        (2.95, 4.45, 1.75, 1.85, 1.50, True),
        (-3.65, -1.65, 1.45, 1.55, 1.25, False),
        (3.65, 1.65, 1.45, 1.55, 1.30, False),
    ]
    def build_supertall(y, bx, bw, bd, bh, spire):
        pbr.box_scifi("TBase", (bx, y, bh * 0.35), (bw, bd, bh * 0.70), m_bldg_a, bevel=0.04)
        pbr.box_scifi("TMid", (bx, y, bh * 0.78), (bw * 0.70, bd * 0.70, bh * 0.36), m_bldg_b, bevel=0.03)
        pbr.box_scifi("TCrown", (bx, y, bh * 1.02), (bw * 0.42, bd * 0.42, bh * 0.22), m_bldg_a, bevel=0.02)
        pbr.torus_scifi("TCrownLit", (bx, y, bh * 0.96), min(bw, bd) * 0.26, 0.024, m_cyan if not spire else m_amber)
        if spire:
            pbr.cyl_scifi("TSpire", (bx, y, bh * 1.24), 0.07, 0.42, m_stone, verts=12)
            pbr.sph_scifi("TSpireTip", (bx, y, bh * 1.46), (0.06, 0.06, 0.06), m_fire, segs=10, rings=6)

    for bx, by, bw, bd, bh, sp in towers:
        wrap_copies_y(lambda y, _bx=bx, _bw=bw, _bd=bd, _bh=bh, _sp=sp: build_supertall(y, _bx, _bw, _bd, _bh, _sp), by)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage4_city_ruins.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 6. Stage 4 Act 2: Monument Valley Buttes & FAST / Arecibo Mega Radio Telescope
# =========================================================================
def render_stage4_desert():
    scene = setup_backdrop_scene(samples=16, exposure=-0.92, sun_col=(1.0, 0.85, 0.66), sun_energy=4.4)
    for obj in scene.objects:
        if obj.type == "LIGHT" and obj.name == "TopLeftKey":
            obj.rotation_euler = Vector((0.84, -0.50, -0.44)).normalized().to_track_quat("-Z", "Y").to_euler()

    m_sand = mat_periodic_terrain("DesertSand", (0.11, 0.070, 0.044), (0.18, 0.120, 0.074), (0.14, 0.092, 0.058), scale=1.5, rough=0.88, bump=0.45, seed=21.0)
    m_mesa = mat_periodic_terrain("MonumentButte", (0.11, 0.055, 0.034), (0.19, 0.100, 0.058), (0.14, 0.075, 0.046), scale=1.8, rough=0.86, bump=0.60, seed=22.0)
    m_road = pbr.mat_hull("DesertHwy", (0.070, 0.068, 0.068), metallic=0.08, roughness=0.78, panel_scale=3.0)
    m_stripe = pbr.mat_hull("HwyStripe", (0.38, 0.30, 0.14), metallic=0.05, roughness=0.65, panel_scale=4.0)
    m_dish = pbr.mat_hull("AreciboDish", (0.28, 0.32, 0.38), metallic=0.82, roughness=0.28, panel_scale=4.5)
    m_steel = pbr.mat_hull("OutpostSteel", (0.14, 0.16, 0.19), metallic=0.74, roughness=0.34, panel_scale=3.0)
    m_cyan = pbr.mat_hull("DesCyan", (0.32, 0.90, 1.0), emit=5.8)
    m_amber = pbr.mat_hull("DesAmber", (1.0, 0.66, 0.20), emit=5.4)

    add_ground_plane(m_sand, 0.0)

    # Central fortified desert convoy highway + solar pylon lights
    pbr.box_scifi("HwySlab", (0.0, 0.0, 0.03), (1.28, TILE_H * 1.35, 0.06), m_road, bevel=0.01)
    for i in range(-8, 9):
        ly = i * 0.80
        pbr.box_scifi(f"CenterDash_{i}", (0.0, ly, 0.065), (0.06, 0.36, 0.01), m_stripe, bevel=0.0)
        if i % 2 == 0:
            pbr.sph_scifi(f"PylonLitL_{i}", (-0.76, ly, 0.16), (0.045, 0.045, 0.035), m_amber, segs=8, rings=6)
            pbr.sph_scifi(f"PylonLitR_{i}", (0.76, ly, 0.16), (0.045, 0.045, 0.035), m_amber, segs=8, rings=6)

    # 1. COLOSSAL ARECIBO / FAST-SCALE DEEP-SPACE PARABOLIC RADIO TELESCOPE DISH (right crater, y = +1.85)!
    dx, dy = 2.65, 1.85
    pbr.cyl_scifi("DishRimWall", (dx, dy, 0.24), 1.88, 0.44, m_mesa, verts=28, bevel=0.06)
    pbr.cyl_scifi("DishBowl", (dx, dy, 0.16), 1.66, 0.12, m_dish, verts=32, bevel=0.02)
    pbr.torus_scifi("DishOuterRing", (dx, dy, 0.46), 1.72, 0.055, m_steel, segs=36)
    pbr.torus_scifi("DishInnerRing", (dx, dy, 0.24), 0.92, 0.03, m_steel, segs=32)
    # 3 towering perimeter cable suspension towers + suspended central feed receiver dome!
    for ti in range(3):
        ang = ti * (math.tau / 3.0) + 0.35
        tx = dx + math.cos(ang) * 1.84
        ty = dy + math.sin(ang) * 1.84
        pbr.cyl_scifi(f"DishTower_{ti}", (tx, ty, 0.88), 0.14, 1.48, m_steel, verts=12)
        pbr.sph_scifi(f"DishTwLit_{ti}", (tx, ty, 1.64), (0.055, 0.055, 0.04), m_amber, segs=8, rings=6)
        # Suspension cable truss to central suspended dome
        pbr.box_scifi(f"DishCable_{ti}", (dx + math.cos(ang) * 0.92, dy + math.sin(ang) * 0.92, 1.32), (1.84, 0.045, 0.045), m_steel, rot=(0, 0, ang), bevel=0.0)
    pbr.cyl_scifi("FeedPlatform", (dx, dy, 1.24), 0.34, 0.18, m_steel, verts=6, bevel=0.02)
    pbr.torus_scifi("FeedGlow", (dx, dy, 1.34), 0.22, 0.03, m_cyan)

    # 2. Monument Valley Chiseled Cathedral Rock Buttes (left & lower right)
    wrap_copies_y(lambda y: _add_canyon_cliff_mass(-3.05, y, 1.95, 2.35, 1.45, m_mesa, m_sand, seed=61), -2.4)
    wrap_copies_y(lambda y: _add_canyon_cliff_mass(-3.15, y, 1.75, 2.05, 1.30, m_mesa, m_sand, seed=63), 3.9)
    wrap_copies_y(lambda y: _add_canyon_cliff_mass(3.10, y, 1.65, 1.85, 1.25, m_mesa, m_sand, seed=62), -3.8)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage4_desert.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 7. Stage 5: Cape Canaveral / Area 51 Orbital Mega-Launch Complex & Stealth Bomber Base
# =========================================================================
def render_stage5_desert_base():
    scene = setup_backdrop_scene(samples=16, exposure=-0.92, sun_col=(1.0, 0.90, 0.76), sun_energy=4.3)
    for obj in scene.objects:
        if obj.type == "LIGHT" and obj.name == "TopLeftKey":
            obj.rotation_euler = Vector((0.82, -0.52, -0.46)).normalized().to_track_quat("-Z", "Y").to_euler()

    m_sand = mat_periodic_terrain("BaseSand", (0.10, 0.075, 0.050), (0.15, 0.115, 0.078), scale=1.8, rough=0.88, bump=0.40, seed=25.0)
    m_tarmac = pbr.mat_hull("Tarmac", (0.080, 0.090, 0.108), metallic=0.18, roughness=0.68, panel_scale=1.8)
    m_hangar = pbr.mat_hull("HangarSteel", (0.15, 0.18, 0.22), metallic=0.72, roughness=0.32, panel_scale=2.8)
    m_gantry = pbr.mat_hull("LaunchRed", (0.56, 0.14, 0.08), metallic=0.68, roughness=0.32, panel_scale=3.4)
    m_rocket = pbr.mat_hull("RocketWhite", (0.64, 0.68, 0.72), metallic=0.48, roughness=0.24, panel_scale=3.8)
    m_dark = pbr.mat_hull("BaseDark", (0.06, 0.08, 0.11), metallic=0.76, roughness=0.32, panel_scale=3.2)
    m_cyan = pbr.mat_hull("RunwayCyan", (0.30, 0.92, 1.0), emit=5.8)
    m_amber = pbr.mat_hull("RunwayAmber", (1.0, 0.68, 0.18), emit=5.5)

    add_ground_plane(m_sand, 0.0)

    # Central heavy concrete spaceport runway + glowing strobe approach lines
    pbr.box_scifi("RunwayMain", (-0.55, 0.0, 0.03), (2.85, TILE_H * 1.35, 0.06), m_tarmac, bevel=0.01)
    for i in range(-8, 9):
        ly = i * 0.80
        pbr.box_scifi(f"RwyCenter_{i}", (-0.55, ly, 0.065), (0.09, 0.42, 0.01), m_hangar, bevel=0.0)
        pbr.box_scifi(f"StrobeL_{i}", (-1.82, ly, 0.08), (0.06, 0.10, 0.03), m_cyan if (i % 2 == 0) else m_amber, bevel=0.0)
        pbr.box_scifi(f"StrobeR_{i}", (0.72, ly, 0.08), (0.06, 0.10, 0.03), m_cyan if (i % 2 == 0) else m_amber, bevel=0.0)

    # 1. MONUMENTAL LC-39A ORBITAL LAUNCH PAD & TOWERING RED GANTRY TOWER (right, y = +2.35)!
    lx, ly = 2.68, 2.35
    pbr.cyl_scifi("LaunchPadApron", (lx, ly, 0.12), 1.65, 0.24, m_tarmac, verts=8, bevel=0.04)
    pbr.box_scifi("FlameTrench", (lx, ly, 0.26), (1.35, 0.68, 0.10), m_dark, bevel=0.02)
    # Towering Orbital Heavy-Lift Rocket standing upright on the pad + glowing umbilical tower!
    pbr.cyl_scifi("OrbRocket", (lx - 0.18, ly, 1.05), 0.26, 1.65, m_rocket, verts=20)
    pbr.cyl_scifi("BoosterL", (lx - 0.50, ly, 0.72), 0.13, 1.05, m_rocket, verts=14)
    pbr.cyl_scifi("BoosterR", (lx + 0.14, ly, 0.72), 0.13, 1.05, m_rocket, verts=14)
    pbr.box_scifi("GantryTower", (lx + 0.68, ly, 1.25), (0.48, 0.52, 2.15), m_gantry, bevel=0.03)
    pbr.box_scifi("UmbilicalArm", (lx + 0.25, ly, 1.55), (0.68, 0.16, 0.14), m_gantry, bevel=0.01)
    pbr.sph_scifi("GantryBeacon", (lx + 0.68, ly, 2.38), (0.07, 0.07, 0.05), m_amber, segs=10, rings=6)
    pbr.torus_scifi("PadRingLit", (lx - 0.18, ly, 0.28), 0.82, 0.03, m_cyan)

    # 2. GIGANTIC VEHICLE ASSEMBLY BUILDING (VAB MONOLITH, left, y = -2.35) + PARKED STEALTH FLYING-WING BOMBER!
    pbr.box_scifi("VABMain", (-3.15, -2.35, 0.88), (1.95, 2.45, 1.76), m_hangar, bevel=0.05)
    pbr.box_scifi("VABStripe", (-2.18, -2.35, 0.90), (0.08, 1.25, 1.55), m_dark, bevel=0.01)
    pbr.box_scifi("VABGateLit", (-2.14, -2.35, 0.35), (0.06, 1.15, 0.10), m_cyan, bevel=0.0)
    # Parked giant B-2 stealth flying-wing strategic bomber on right tarmac apron (y = -2.95)
    bx, by = 2.45, -2.95
    pbr.box_scifi("StealthApron", (bx, by, 0.06), (2.25, 2.45, 0.10), m_tarmac, bevel=0.02)
    pbr.box_scifi("B2Core", (bx, by, 0.22), (0.65, 0.92, 0.16), m_dark, rot=(0, 0, 0.45), bevel=0.04)
    pbr.box_scifi("B2WingL", (bx - 0.48, by - 0.18, 0.20), (1.15, 0.46, 0.10), m_dark, rot=(0, 0, 0.95), bevel=0.03)
    pbr.box_scifi("B2WingR", (bx + 0.42, by + 0.26, 0.20), (1.15, 0.46, 0.10), m_dark, rot=(0, 0, -0.05), bevel=0.03)
    pbr.box_scifi("B2Cockpit", (bx - 0.12, by + 0.22, 0.31), (0.24, 0.14, 0.05), m_cyan, rot=(0, 0, 0.45), bevel=0.0)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage5_desert_base.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 8. Stage 6: Monumental Hoover Dam Documentary Gorge & Arch Bypass Bridge
# =========================================================================
def _build_curved_dam_arch(name, center_y, radius, span_ang, z_bot, z_top, thick_bot, thick_top, segs, mat):
    """Build a monumental Hoover Dam curved arch-gravity concrete mesh (tapers from thick base to narrow crest!)."""
    mesh = bpy.data.meshes.new(name + "_m")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    verts = []
    faces = []
    # Arc bows UPSTREAM (+Y) from center (0, center_y - radius)
    cy_arc = center_y - radius
    for i in range(segs + 1):
        u = (i / float(segs)) - 0.5
        ang = math.pi * 0.5 + u * span_ang  # centered at +Y (90 deg)
        ca, sa = math.cos(ang), math.sin(ang)
        # Upstream face (near-vertical concrete water wall)
        r_up_top = radius + thick_top * 0.35
        r_up_bot = radius + thick_bot * 0.18
        # Downstream face (sweeping dramatic Hoover Dam concrete slope!)
        r_dn_top = radius - thick_top * 0.65
        r_dn_bot = radius - thick_bot * 0.82
        verts.extend([
            (ca * r_up_top, cy_arc + sa * r_up_top, z_top),  # 0: up-top
            (ca * r_dn_top, cy_arc + sa * r_dn_top, z_top),  # 1: dn-top
            (ca * r_dn_bot, cy_arc + sa * r_dn_bot, z_bot),  # 2: dn-bot
            (ca * r_up_bot, cy_arc + sa * r_up_bot, z_bot),  # 3: up-bot
        ])
    for i in range(segs):
        b = i * 4
        n = (i + 1) * 4
        # Top crest, downstream sweeping slope, bottom, upstream face
        faces.append((b + 0, b + 1, n + 1, n + 0))
        faces.append((b + 1, b + 2, n + 2, n + 1))
        faces.append((b + 2, b + 3, n + 3, n + 2))
        faces.append((b + 3, b + 0, n + 0, n + 3))
    # End caps
    faces.append((0, 3, 2, 1))
    e = segs * 4
    faces.append((e + 0, e + 1, e + 2, e + 3))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    return obj


def _add_canyon_cliff_mass(cx, cy, rx, ry, h, mat_cliff, mat_strata, seed=71):
    """Chiseled angular Black Canyon rock strata terraces (documentary geological look, NOT round spheres!)."""
    rng = random.Random(seed)
    for layer in range(5):
        frac = 1.0 - layer * 0.16
        lz = 0.12 + layer * (h * 0.22)
        n_blocks = 4 - layer // 3
        for k in range(n_blocks):
            ang = rng.uniform(0.0, math.tau)
            dist = rng.uniform(0.0, 0.34) * frac
            lx = cx + math.cos(ang) * rx * dist
            ly = cy + math.sin(ang) * ry * dist
            rad = max(rx, ry) * frac * rng.uniform(0.42, 0.72)
            hz = h * rng.uniform(0.26, 0.42)
            mat = mat_strata if (layer % 2 == 1) else mat_cliff
            pbr.cyl_scifi(f"Cliff_{seed}_{layer}_{k}", (lx, ly, lz), rad, hz, mat, verts=rng.randint(6, 9), bevel=0.05)
            ob = bpy.context.active_object
            ob.scale = (rx / max(0.1, max(rx, ry)), ry / max(0.1, max(rx, ry)), 1.0)
            ob.rotation_euler = (0.0, 0.0, rng.uniform(0.0, math.tau))
            bpy.ops.object.transform_apply(scale=True, rotation=True)


def render_stage6_dam_river():
    scene = setup_backdrop_scene(
        samples=24,
        exposure=-0.92,
        sun_col=(1.0, 0.90, 0.76),
        sun_energy=4.4,
        rim_col=(0.30, 0.74, 1.0),
        rim_energy=1.55,
    )
    # Steeper dramatic National Geographic documentary raking sunlight across the curved Hoover Dam!
    for obj in scene.objects:
        if obj.type == "LIGHT" and obj.name == "TopLeftKey":
            obj.rotation_euler = Vector((0.84, -0.52, -0.46)).normalized().to_track_quat("-Z", "Y").to_euler()

    m_river = mat_periodic_water("HooverRiver", (0.008, 0.042, 0.068), (0.022, 0.105, 0.145), rough=0.11, wave_scale=1.6, bump=0.26, seed=31.0)
    # Black Canyon rich dark volcanic brown-granite & red-ochre strata
    m_cliff = mat_periodic_terrain("BlackCanyon", (0.075, 0.055, 0.045), (0.145, 0.105, 0.082), (0.105, 0.078, 0.062), scale=1.8, rough=0.88, bump=0.62, seed=32.0)
    m_strata = mat_periodic_terrain("CanyonStrata", (0.055, 0.048, 0.046), (0.115, 0.095, 0.080), scale=2.2, rough=0.90, bump=0.65, seed=35.0)
    # Monumental poured Art-Deco weathered concrete (subtle vertical formwork ribs, NO brick grid!)
    m_dam_conc = mat_periodic_terrain("HooverConcrete", (0.19, 0.19, 0.18), (0.28, 0.27, 0.25), (0.23, 0.22, 0.21), scale=3.2, rough=0.64, bump=0.22, seed=36.0, metallic=0.06)
    m_road = pbr.mat_hull("DamRoad", (0.065, 0.070, 0.078), metallic=0.08, roughness=0.78, panel_scale=4.0)
    m_steel = pbr.mat_hull("DamSteel", (0.12, 0.15, 0.19), metallic=0.78, roughness=0.30, panel_scale=3.2)
    m_foam = mat_periodic_terrain("TailraceFoam", (0.12, 0.26, 0.34), (0.34, 0.50, 0.56), (0.22, 0.38, 0.45), scale=3.6, rough=0.30, bump=0.35, seed=33.5, metallic=0.02)
    m_cyan = pbr.mat_hull("HydroCyan", (0.32, 0.92, 1.0), emit=6.0)
    m_amber = pbr.mat_hull("HydroAmber", (1.0, 0.72, 0.24), emit=5.8)

    add_ground_plane(m_river, 0.0)

    # 1. Steep Black Canyon Cliff Walls flanking the gorge (wrapped seamlessly at Y = ±6.4!)
    def canyon_walls(y):
        _add_canyon_cliff_mass(-3.90, y, 2.05, 2.35, 1.45, m_cliff, m_strata, seed=71)
        _add_canyon_cliff_mass(3.90, y, 2.05, 2.35, 1.45, m_cliff, m_strata, seed=72)

    for cy in (-4.8, -1.6, 1.6, 4.8):
        wrap_copies_y(canyon_walls, cy)

    # 2. ONE Monumental Sweeping Curved Hoover Arch-Gravity Mega-Dam (centered at y = +1.35)
    dam_y = 1.35
    dam_r = 4.25
    dam_span = math.radians(82.0)
    _build_curved_dam_arch("HooverArchMain", dam_y, dam_r, dam_span, 0.0, 1.55, 2.10, 0.58, 28, m_dam_conc)
    # Dark asphalt highway deck curving along the top crest of the dam
    _build_curved_dam_arch("HooverCrestRoad", dam_y, dam_r + 0.02, dam_span * 1.02, 1.55, 1.62, 0.42, 0.42, 28, m_road)

    # Art-Deco concrete parapet piers + glowing golden highway streetlights along the sweeping arch!
    cy_arc = dam_y - dam_r
    for i in range(13):
        u = (i / 12.0) - 0.5
        ang = math.pi * 0.5 + u * dam_span * 0.94
        ca, sa = math.cos(ang), math.sin(ang)
        yaw = ang - math.pi * 0.5
        # Parapet buttress block
        px = ca * (dam_r - 0.24)
        py = cy_arc + sa * (dam_r - 0.24)
        pbr.box_scifi(f"Pier_{i}", (px, py, 1.64), (0.14, 0.14, 0.14), m_dam_conc, rot=(0, 0, yaw), bevel=0.02)
        # Warm golden Art-Deco crest lamp
        lx = ca * (dam_r + 0.22)
        ly = cy_arc + sa * (dam_r + 0.22)
        pbr.sph_scifi(f"CrestLamp_{i}", (lx, ly, 1.70), (0.055, 0.055, 0.04), m_amber, segs=10, rings=6)

    # 3. Four Iconic Hoover Dam Cylindrical Concrete Intake Towers rising from the upstream reservoir!
    for ti, u_off in enumerate((-0.30, -0.11, 0.11, 0.30)):
        ang = math.pi * 0.5 + u_off * dam_span
        ca, sa = math.cos(ang), math.sin(ang)
        tx = ca * (dam_r + 0.62)
        ty = cy_arc + sa * (dam_r + 0.62)
        pbr.cyl_scifi(f"IntakeBase_{ti}", (tx, ty, 0.72), 0.24, 1.44, m_dam_conc, verts=16, bevel=0.02)
        pbr.cyl_scifi(f"IntakeCap_{ti}", (tx, ty, 1.54), 0.20, 0.22, m_steel, verts=16, bevel=0.02)
        pbr.torus_scifi(f"IntakeRing_{ti}", (tx, ty, 1.66), 0.14, 0.022, m_cyan)
        # Connecting concrete catwalk bridge from tower to dam crest
        bx = ca * (dam_r + 0.35)
        by = cy_arc + sa * (dam_r + 0.35)
        pbr.box_scifi(f"TowerWalk_{ti}", (bx, by, 1.58), (0.14, 0.56, 0.08), m_dam_conc, rot=(0, 0, ang - math.pi * 0.5), bevel=0.01)

    # 4. Monumental U-Shaped Hydroelectric Powerhouse Wings at the canyon base below the dam!
    for side in (-1, 1):
        # Angled powerhouse hall hugging each canyon wall below the arch
        pbr.box_scifi(f"PowerWing_{side}", (side * 1.42, dam_y - 1.75, 0.34), (0.72, 1.75, 0.68), m_dam_conc, rot=(0, 0, side * 0.12), bevel=0.04)
        pbr.box_scifi(f"PowerRoof_{side}", (side * 1.42, dam_y - 1.75, 0.71), (0.58, 1.56, 0.08), m_steel, rot=(0, 0, side * 0.12), bevel=0.02)
        # Glowing cyan-white hydroelectric turbine skylights & transformer deck
        for k in range(4):
            ky = dam_y - 1.15 - k * 0.40
            pbr.box_scifi(f"TurbLit_{side}_{k}", (side * 1.38, ky, 0.76), (0.28, 0.14, 0.04), m_cyan, rot=(0, 0, side * 0.12), bevel=0.0)
        # Cliffside high-voltage switchyard pylons
        pbr.cyl_scifi(f"SwitchPylon_{side}", (side * 2.55, dam_y - 0.55, 1.42), 0.22, 0.50, m_steel, verts=12)
        pbr.torus_scifi(f"SwitchGlow_{side}", (side * 2.55, dam_y - 0.55, 1.68), 0.18, 0.024, m_amber)

    # Central spillway tailrace apron & turbulent whitewater foaming rapids rushing downstream!
    for si, sx in enumerate((-0.78, -0.26, 0.26, 0.78)):
        pbr.box_scifi(f"Penstock_{si}", (sx, dam_y - 1.15, 0.18), (0.32, 0.48, 0.36), m_steel, bevel=0.02)
        # Organic turbulent whitewater tailrace foam plumes stretching down the canyon gorge
        for fi in range(4):
            fy = dam_y - 1.65 - fi * 0.52
            fw = 0.26 + fi * 0.05
            pbr.sph_scifi(f"Rapids_{si}_{fi}", (sx + math.sin(fi + si) * 0.06, fy, 0.015), (fw, 0.36, 0.025), m_foam, segs=14, rings=6)

    # 5. Dramatic Hoover Dam Bypass Arch Bridge (Mike O'Callaghan–Pat Tillman Bridge!) spanning gorge downstream!
    br_y = -3.75
    pbr.box_scifi("BypassDeck", (0.0, br_y, 1.68), (7.6, 0.54, 0.14), m_road, bevel=0.02)
    pbr.box_scifi("BypassEdgeN", (0.0, br_y + 0.26, 1.76), (7.6, 0.06, 0.10), m_dam_conc, bevel=0.01)
    pbr.box_scifi("BypassEdgeS", (0.0, br_y - 0.26, 1.76), (7.6, 0.06, 0.10), m_dam_conc, bevel=0.01)
    # Concrete twin arch support ribs curving underneath the bypass deck + bridge lights
    for i in range(-8, 9):
        bx = i * 0.42
        pbr.box_scifi(f"BrDash_{i}", (bx, br_y, 1.76), (0.20, 0.05, 0.01), m_dam_conc, bevel=0.0)
        if i % 2 == 0 and abs(bx) < 3.4:
            pbr.sph_scifi(f"BrLamp_{i}", (bx, br_y + 0.24, 1.84), (0.045, 0.045, 0.035), m_amber, segs=8, rings=6)
            pbr.box_scifi(f"BrCol_{i}", (bx, br_y, 0.90), (0.12, 0.34, 1.45), m_dam_conc, bevel=0.02)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage6_dam_river.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 9. Stage 8 Act 2: Stratospheric Orbital Re-Entry
# =========================================================================
def render_stage8_reentry():
    scene = setup_backdrop_scene(samples=20, exposure=-0.88, sun_col=(1.0, 0.74, 0.48), sun_energy=4.2, rim_col=(0.25, 0.70, 1.0), rim_energy=2.0)

    # Procedural seamless glowing plasma atmosphere & deep orbital horizon below
    m_atmo = bpy.data.materials.new("ReentryAtmo")
    m_atmo.use_nodes = True
    nt = m_atmo.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.9
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    vec = periodic_coords(nt, scale_x=0.85, scale_y=0.65, seed=91.0)

    # Streaking plasma clouds (stretched vertically along flight axis)
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.6
    n1.inputs["Detail"].default_value = 9.0
    n1.inputs["Distortion"].default_value = 1.4
    nt.links.new(vec, n1.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position = 0.28
    el[0].color = (0.015, 0.018, 0.055, 1.0)   # deep stratosphere midnight indigo
    el[1].position = 0.84
    el[1].color = (0.28, 0.075, 0.032, 1.0)    # burning orbital plasma crimson-amber
    em = ramp.color_ramp.elements.new(0.56)
    em.color = (0.075, 0.032, 0.085, 1.0)      # violet ionized transition
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.85

    add_ground_plane(m_atmo, 0.0)

    # Glowing ionized debris & orbital ring trusses tumbling far below
    m_debris = pbr.mat_hull("OrbDebris", (0.10, 0.12, 0.16), metallic=0.82, roughness=0.28, panel_scale=3.0)
    m_heat = pbr.mat_hull("ReentryHeat", (1.0, 0.42, 0.12), emit=4.8)
    m_ion = pbr.mat_hull("IonStreak", (0.28, 0.82, 1.0), emit=4.5)

    rng = random.Random(808)
    for i in range(18):
        dx = rng.uniform(-3.8, 3.8)
        dy = rng.uniform(-5.6, 5.6)
        ang = rng.uniform(0.0, math.tau)
        s = rng.uniform(0.28, 0.68)
        wrap_copies_y(
            lambda y, _dx=dx, _ang=ang, _s=s, _i=i: (
                pbr.box_scifi(f"Deb_{_i}", (_dx, y, 0.25), (_s, _s * 0.42, 0.10), m_debris, rot=(0.2, -0.1, _ang), bevel=0.02),
                pbr.box_scifi(f"Streak_{_i}", (_dx, y - _s * 0.55, 0.22), (0.04, _s * 1.4, 0.02), m_heat if (_i % 3 != 0) else m_ion, bevel=0.0),
            ),
            dy,
        )

    scene.render.filepath = os.path.join(OUT_DIR, "bg_stage8_reentry.png")
    bpy.ops.render.render(write_still=True)


# =========================================================================
# 10. Volumetric 3D Sunlit Cloud Deck (Seamless Alpha PNG)
# =========================================================================
def render_volumetric_clouds():
    scene = setup_backdrop_scene(samples=24, exposure=-0.35, transparent=True, sun_col=(1.0, 0.96, 0.90), sun_energy=4.6, rim_col=(0.45, 0.72, 1.0), rim_energy=1.5)
    scene.cycles.volume_bounces = 2
    scene.cycles.volume_step_rate = 0.8

    # Soft volumetric cloud material (no hard sphere edges!)
    m_cloud = bpy.data.materials.new("VolCloud")
    m_cloud.use_nodes = True
    nt = m_cloud.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.76, 0.82, 0.90, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.35
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Spherical gradient falloff inside each puff -> silky zero-ring alpha!
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    map_g = nt.nodes.new("ShaderNodeMapping")
    map_g.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    map_g.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], map_g.inputs["Vector"])
    nt.links.new(map_g.outputs["Vector"], grad.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    nt.links.new(grad.outputs["Fac"], mul1.inputs[0])
    nt.links.new(noise.outputs["Fac"], mul1.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(mul1.outputs["Value"], ramp.inputs["Fac"])

    mul_d = nt.nodes.new("ShaderNodeMath")
    mul_d.operation = "MULTIPLY"
    mul_d.inputs[1].default_value = 1.65
    nt.links.new(ramp.outputs["Color"], mul_d.inputs[0])
    nt.links.new(mul_d.outputs["Value"], pv.inputs["Density"])

    rng = random.Random(909)
    # 5 seamless cloud banks arranged diagonally with generous open combat sky windows
    banks = [
        (-2.2, -4.4, 2.4, 1.6),
        (2.1, -1.8, 2.5, 1.7),
        (-1.9, 1.1, 2.3, 1.5),
        (2.3, 3.9, 2.4, 1.6),
        (0.1, -5.8, 1.9, 1.2),
    ]
    for bi, (bx, by, brx, bry) in enumerate(banks):
        def place_bank(y, _bx=bx, _brx=brx, _bry=bry, _bi=bi):
            r2 = random.Random(9000 + _bi)
            for k in range(4):
                ox = _bx + r2.uniform(-_brx * 0.45, _brx * 0.45)
                oy = y + r2.uniform(-_bry * 0.42, _bry * 0.42)
                sx = _brx * r2.uniform(0.55, 0.92)
                sy = _bry * r2.uniform(0.55, 0.92)
                sz = r2.uniform(0.55, 0.88)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=(ox, oy, 0.6 + k * 0.08))
                ob = bpy.context.active_object
                ob.scale = (sx, sy, sz)
                bpy.ops.object.transform_apply(scale=True)
                ob.data.materials.append(m_cloud)

        wrap_copies_y(place_bank, by)

    scene.render.filepath = os.path.join(OUT_DIR, "bg_clouds_tile.png")
    bpy.ops.render.render(write_still=True)


def main():
    jobs = [
        ("bg_stage1_bay", render_stage1_bay),
        ("bg_ocean_tile", render_ocean_tile),
        ("bg_stage2_arctic", render_stage2_arctic),
        ("bg_stage3_trainyard", render_stage3_trainyard),
        ("bg_stage4_city_ruins", render_stage4_city_ruins),
        ("bg_stage4_desert", render_stage4_desert),
        ("bg_stage5_desert_base", render_stage5_desert_base),
        ("bg_stage6_dam_river", render_stage6_dam_river),
        ("bg_stage8_reentry", render_stage8_reentry),
        ("bg_clouds_tile", render_volumetric_clouds),
    ]
    only = set(os.environ.get("V9_ONLY", "").split(",")) - {""}
    for name, fn in jobs:
        if only and name not in only:
            continue
        print(f"[V9_BG] Rendering {name}...", flush=True)
        fn()
        print(f"[V9_BG] Done {name}", flush=True)


if __name__ == "__main__":
    main()
