"""Shared Blender 4.0.2 Cycles Cinematic Sci-Fi PBR Library (Star Trek–grade realism).

Provides:
- AgX tone mapping + procedural Studio/Orbital reflection World (transparent camera alpha)
- Subtle telephoto 3D relief camera (PERSP 120mm) or exact ORTHO camera for tileable backdrops
- Procedural Aztec starship hull plating + crevice AO + micro-brushed roughness & seam bump
- Applied-scale beveled geometry helpers + meso/micro greeble, louver, warp nacelle, deflector & window builders
- Cycles Compositor Fog Glow + subtle horizontal Anamorphic Streaks + separate Emission pass export!
"""
import bpy
import math
import os
import random
from mathutils import Vector


def setup_cinematic_scene(
    ortho_scale=6.0,
    res_x=800,
    res_y=600,
    samples=36,
    use_telephoto=True,
    lens_mm=115.0,
    enable_compositor=True,
    emissive_out_dir=None,
    emissive_prefix="emit_",
):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    try:
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4

    scene.render.resolution_x = int(res_x)
    scene.render.resolution_y = int(res_y)
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    # Cinematic AgX tone mapping: rich, moody IMAX movie contrast (zero washed-out pastels!)
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - High Contrast"
        scene.view_settings.exposure = -0.82
    except Exception:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.exposure = -0.65

    # Procedural Orbital Reflection Environment: dark space shadows + sharp metallic specular bands!
    world = bpy.data.worlds.new("StarfleetStudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    n_out = nt.nodes.new("ShaderNodeOutputWorld")
    n_mix = nt.nodes.new("ShaderNodeMixShader")
    n_lp = nt.nodes.new("ShaderNodeLightPath")
    n_bg_cam = nt.nodes.new("ShaderNodeBackground")
    n_bg_cam.inputs[0].default_value = (0.015, 0.025, 0.045, 1.0)
    n_bg_cam.inputs[1].default_value = 0.25

    n_bg_ref = nt.nodes.new("ShaderNodeBackground")
    n_bg_ref.inputs[1].default_value = 0.68

    # High-contrast orbital reflection bands -> deep gunmetal shadows + razor specular streaks
    n_tc = nt.nodes.new("ShaderNodeTexCoord")
    n_wave = nt.nodes.new("ShaderNodeTexWave")
    n_wave.wave_type = "BANDS"
    n_wave.bands_direction = "DIAGONAL"
    n_wave.inputs["Scale"].default_value = 1.6
    n_wave.inputs["Distortion"].default_value = 0.9
    n_wave.inputs["Detail"].default_value = 2.0

    n_ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = n_ramp.color_ramp.elements
    el[0].position = 0.35
    el[0].color = (0.015, 0.028, 0.055, 1.0) # deep orbital shadow
    el[1].position = 0.78
    el[1].color = (0.28, 0.46, 0.72, 1.0)    # cool planetary reflection
    e2 = n_ramp.color_ramp.elements.new(0.92)
    e2.color = (1.60, 1.52, 1.38, 1.0)       # crisp studio softbox specular glint!

    nt.links.new(n_tc.outputs["Generated"], n_wave.inputs["Vector"])
    nt.links.new(n_wave.outputs["Fac"], n_ramp.inputs["Fac"])
    nt.links.new(n_ramp.outputs["Color"], n_bg_ref.inputs["Color"])
    nt.links.new(n_lp.outputs["Is Camera Ray"], n_mix.inputs["Fac"])
    nt.links.new(n_bg_ref.outputs["Background"], n_mix.inputs[1])
    nt.links.new(n_bg_cam.outputs["Background"], n_mix.inputs[2])
    nt.links.new(n_mix.outputs["Shader"], n_out.inputs["Surface"])

    # Camera: Subtle 115mm telephoto perspective reveals 3D hull vertical relief & beveled armor depth
    # while keeping exact framing equal to ortho_scale!
    cam_data = bpy.data.cameras.new("CinematicCam")
    cam_obj = bpy.data.objects.new("CinematicCam", cam_data)
    scene.collection.objects.link(cam_obj)
    if use_telephoto:
        cam_data.type = "PERSP"
        cam_data.lens = lens_mm
        cam_data.sensor_width = 36.0
        # Compute exact Z distance so visible width/height at z=0.4 matches ortho_scale!
        aspect = float(res_x) / float(max(1, res_y))
        sensor_fit_dim = 36.0 if aspect >= 1.0 else (36.0 * aspect)
        dist = ortho_scale * (lens_mm / sensor_fit_dim)
        cam_obj.location = (0.0, -0.35, dist + 0.35)
        cam_obj.rotation_euler = Vector((0.0, 0.35, -(dist + 0.35))).normalized().to_track_quat("-Z", "Y").to_euler()
    else:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
        cam_obj.location = (0.0, 0.0, 14.0)
    scene.camera = cam_obj

    # 1. Steeper Raking Top-Left Warm Key Sun (carves DRAMATIC 3D armor deck shadows!)
    key_data = bpy.data.lights.new("TopLeftKey", type="SUN")
    key_data.energy = 4.2
    key_data.angle = math.radians(0.85)
    key_data.color = (1.0, 0.95, 0.86)
    key_obj = bpy.data.objects.new("TopLeftKey", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.rotation_euler = Vector((0.76, -0.56, -0.66)).normalized().to_track_quat("-Z", "Y").to_euler()

    # 2. Cool Starfleet Cyan Rim Light from bottom-right (carves crisp metallic silhouette!)
    rim_data = bpy.data.lights.new("StarfleetRim", type="SUN")
    rim_data.energy = 1.85
    rim_data.angle = math.radians(3.5)
    rim_data.color = (0.36, 0.76, 1.0)
    rim_obj = bpy.data.objects.new("StarfleetRim", rim_data)
    scene.collection.objects.link(rim_obj)
    rim_obj.rotation_euler = Vector((-0.82, 0.64, -0.44)).normalized().to_track_quat("-Z", "Y").to_euler()

    # 3. Subtle warm amber bounce from lower-left
    fill_data = bpy.data.lights.new("CinemaFill", type="SUN")
    fill_data.energy = 0.45
    fill_data.angle = math.radians(10.0)
    fill_data.color = (1.0, 0.78, 0.58)
    fill_obj = bpy.data.objects.new("CinemaFill", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.rotation_euler = Vector((0.40, 0.72, -0.65)).normalized().to_track_quat("-Z", "Y").to_euler()

    # Cycles Compositor: Fog Glow + restrained horizontal Anamorphic Streaks + separate Emission pass!
    if enable_compositor:
        scene.view_layers[0].use_pass_emit = True
        scene.use_nodes = True
        ct = scene.node_tree
        ct.nodes.clear()

        rl = ct.nodes.new("CompositorNodeRLayers")
        comp = ct.nodes.new("CompositorNodeComposite")

        # Main beauty pass: Fog Glow + subtle 2-streak Star Trek horizontal lens flare!
        g_fog = ct.nodes.new("CompositorNodeGlare")
        g_fog.glare_type = "FOG_GLOW"
        g_fog.quality = "HIGH"
        g_fog.threshold = 1.15
        g_fog.size = 7
        g_fog.mix = -0.35

        g_str = ct.nodes.new("CompositorNodeGlare")
        g_str.glare_type = "STREAKS"
        g_str.quality = "HIGH"
        g_str.streaks = 2
        g_str.angle_offset = 0.0
        g_str.threshold = 2.4
        g_str.fade = 0.88
        g_str.mix = -0.78

        ct.links.new(rl.outputs["Image"], g_fog.inputs["Image"])
        ct.links.new(g_fog.outputs["Image"], g_str.inputs["Image"])
        ct.links.new(g_str.outputs["Image"], comp.inputs["Image"])

        # Separate pure Emission + Glare PNG pass for Godot Additive breathing pulse!
        if emissive_out_dir is not None:
            e_fog = ct.nodes.new("CompositorNodeGlare")
            e_fog.glare_type = "FOG_GLOW"
            e_fog.quality = "HIGH"
            e_fog.threshold = 0.35
            e_fog.size = 7
            e_fog.mix = 0.0

            e_str = ct.nodes.new("CompositorNodeGlare")
            e_str.glare_type = "STREAKS"
            e_str.quality = "HIGH"
            e_str.streaks = 2
            e_str.angle_offset = 0.0
            e_str.threshold = 1.2
            e_str.fade = 0.88
            e_str.mix = -0.55

            fout = ct.nodes.new("CompositorNodeOutputFile")
            fout.base_path = emissive_out_dir
            fout.format.file_format = "PNG"
            fout.format.color_mode = "RGBA"
            fout.file_slots[0].path = emissive_prefix

            ct.links.new(rl.outputs["Emit"], e_fog.inputs["Image"])
            ct.links.new(e_fog.outputs["Image"], e_str.inputs["Image"])
            ct.links.new(e_str.outputs["Image"], fout.inputs[0])

    return scene


# =========================================================================
# Procedural Star Trek Aztec Hull & Sci-Fi Material Factory
# =========================================================================
def mat_hull(
    name,
    base_col,
    metallic=0.62,
    roughness=0.32,
    panel_scale=2.6,
    panel_contrast=0.11,
    ao_darkness=0.48,
    bump_strength=0.18,
    coat=0.32,
    emit=0.0,
    emit_col=None,
):
    """Build procedural Aztec hull plating + AO crevice darkening + micro-roughness + seam bump!"""
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Pure emissive cores (warp coils, deflector, windows)
    if emit > 0.0:
        ec = emit_col if emit_col is not None else base_col
        bsdf.inputs["Base Color"].default_value = (*base_col, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.12
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*ec, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
        return m

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # 1. Sleek Large-Scale Star Trek Aztec Armor Plating (razor-thin seams, NOT masonry bricks!)
    br1 = nt.nodes.new("ShaderNodeTexBrick")
    br1.offset = 0.42
    br1.offset_frequency = 3
    br1.squash = 1.0
    br1.inputs["Scale"].default_value = panel_scale * 0.42
    br1.inputs["Mortar Size"].default_value = 0.0075
    br1.inputs["Mortar Smooth"].default_value = 0.15
    br1.inputs["Bias"].default_value = 0.05
    br1.inputs["Brick Width"].default_value = 1.35
    br1.inputs["Row Height"].default_value = 0.72
    c_dark = tuple(max(0.0, c * (1.0 - panel_contrast)) for c in base_col)
    c_lit = tuple(min(1.0, c * (1.0 + panel_contrast)) for c in base_col)
    c_seam = tuple(max(0.0, c * 0.30) for c in base_col)
    br1.inputs["Color1"].default_value = (*c_dark, 1.0)
    br1.inputs["Color2"].default_value = (*c_lit, 1.0)
    br1.inputs["Mortar"].default_value = (*c_seam, 1.0)
    nt.links.new(tc.outputs["Object"], br1.inputs["Vector"])

    # Secondary broad weathered alloy modulation + micro brushed metal grain
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = panel_scale * 3.8
    ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    # Mix subtle weathered metallic streaks into hull color so large plates have organic cinema patina
    ns_ramp = nt.nodes.new("ShaderNodeValToRGB")
    ns_ramp.color_ramp.elements[0].position = 0.25
    ns_ramp.color_ramp.elements[0].color = (0.78, 0.80, 0.84, 1.0)
    ns_ramp.color_ramp.elements[1].position = 0.78
    ns_ramp.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1.0)
    nt.links.new(ns.outputs["Fac"], ns_ramp.inputs["Fac"])

    mix_patina = nt.nodes.new("ShaderNodeMix")
    mix_patina.data_type = "RGBA"
    mix_patina.blend_type = "MULTIPLY"
    mix_patina.inputs["Factor"].default_value = 0.65
    nt.links.new(br1.outputs["Color"], mix_patina.inputs["A"])
    nt.links.new(ns_ramp.outputs["Color"], mix_patina.inputs["B"])

    # 2. Deep Ambient Occlusion crevice grime & deck-shadow depth!
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = False
    ao.inputs["Distance"].default_value = 0.90
    nt.links.new(mix_patina.outputs["Result"], ao.inputs["Color"])

    ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
    ao_ramp.color_ramp.elements[0].position = 0.12
    ao_ramp.color_ramp.elements[0].color = (1.0 - ao_darkness, 1.0 - ao_darkness, 1.0 - ao_darkness, 1.0)
    ao_ramp.color_ramp.elements[1].position = 0.90
    ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 1.0
    nt.links.new(mix_patina.outputs["Result"], mix_col.inputs["A"])
    nt.links.new(ao_ramp.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # 3. Roughness variation per Aztec plate + micro-wear (kills plastic uniformity!)
    r_mix = nt.nodes.new("ShaderNodeMath")
    r_mix.operation = "MULTIPLY_ADD"
    r_mix.inputs[1].default_value = 0.16
    r_mix.inputs[2].default_value = max(0.10, roughness - 0.08)
    nt.links.new(ns.outputs["Fac"], r_mix.inputs[0])

    r_panel = nt.nodes.new("ShaderNodeMapRange")
    r_panel.inputs["From Min"].default_value = 0.0
    r_panel.inputs["From Max"].default_value = 1.0
    r_panel.inputs["To Min"].default_value = max(0.12, roughness - 0.09)
    r_panel.inputs["To Max"].default_value = min(0.75, roughness + 0.12)
    nt.links.new(br1.outputs["Fac"], r_panel.inputs["Value"])

    r_avg = nt.nodes.new("ShaderNodeMath")
    r_avg.operation = "AVERAGE" if hasattr(r_avg, "AVERAGE") else "ADD"
    r_avg.operation = "MULTIPLY_ADD"
    # Blend 60% panel roughness + 40% noise roughness
    r_blend = nt.nodes.new("ShaderNodeMix")
    r_blend.data_type = "FLOAT"
    r_blend.inputs["Factor"].default_value = 0.40
    nt.links.new(r_panel.outputs["Result"], r_blend.inputs["A"])
    nt.links.new(r_mix.outputs["Value"], r_blend.inputs["B"])
    nt.links.new(r_blend.outputs["Result"], bsdf.inputs["Roughness"])

    # 4. Crisp recessed panel seam Bump + subtle brushed micro-bump!
    b_seam = nt.nodes.new("ShaderNodeBump")
    b_seam.invert = True
    b_seam.inputs["Strength"].default_value = bump_strength
    b_seam.inputs["Distance"].default_value = 0.015
    nt.links.new(br1.outputs["Fac"], b_seam.inputs["Height"])

    b_micro = nt.nodes.new("ShaderNodeBump")
    b_micro.inputs["Strength"].default_value = bump_strength * 0.25
    b_micro.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], b_micro.inputs["Height"])
    nt.links.new(b_seam.outputs["Normal"], b_micro.inputs["Normal"])
    nt.links.new(b_micro.outputs["Normal"], bsdf.inputs["Normal"])

    return m


def mat_glass(name="CanopyGlass", tint=(0.14, 0.56, 0.88)):
    """High-gloss tinted Starfleet / fighter canopy glass with sharp specular reflection."""
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.05
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.02
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (tint[0] * 0.6, tint[1] * 0.8, tint[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.35
    return m


# =========================================================================
# Properly Applied-Scale Beveled Primitives & Meso/Micro Greeble Builders
# =========================================================================
def box_scifi(loc, scale, m, rot=(0, 0, 0), bevel_w=0.022, segs=3):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    # CRITICAL FIX: apply non-uniform scale BEFORE bevel so armor edge highlights are crisp & uniform!
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0.0:
        min_dim = min(abs(scale[0]), abs(scale[1]), abs(scale[2]))
        bw = min(bevel_w, min_dim * 0.22)
        if bw > 0.002:
            bev = o.modifiers.new("Bevel", "BEVEL")
            bev.width = bw
            bev.segments = segs
            bev.limit_method = "ANGLE"
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def cyl_scifi(loc, r, d, m, rot=(0, 0, 0), verts=36, bevel_w=0.015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    if bevel_w > 0.0:
        bw = min(bevel_w, r * 0.18, d * 0.22)
        if bw > 0.002:
            bev = o.modifiers.new("Bevel", "BEVEL")
            bev.width = bw
            bev.segments = 2
            bev.limit_method = "ANGLE"
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def sph_scifi(loc, scale, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=22, radius=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def torus_scifi(loc, major_r, minor_r, m, rot=(0, 0, 0), segs=40):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=segs,
        minor_segments=16,
        major_radius=major_r,
        minor_radius=minor_r,
        location=loc,
        rotation=rot,
    )
    o = bpy.context.active_object
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def add_window_strip(cx, cy, z, length, count, m_win, axis="x", win_w=0.055, win_h=0.032):
    """Add Star Trek miniature illuminated deck windows -> instant kilometer-scale starship cinematics!"""
    if count <= 1:
        box_scifi((cx, cy, z), (win_w, win_h, 0.025), m_win, bevel_w=0.0)
        return
    for i in range(count):
        t = (i / float(count - 1)) - 0.5
        if axis == "x":
            box_scifi((cx + t * length, cy, z), (win_w, win_h, 0.025), m_win, bevel_w=0.0)
        else:
            box_scifi((cx, cy + t * length, z), (win_h, win_w, 0.025), m_win, bevel_w=0.0)


def add_warp_nacelle(loc, length, width, m_hull_a, m_dark, m_glow, m_bussard=None):
    """Star Trek–inspired armored warp/thruster nacelle with recessed glowing plasma coils & intake cap!"""
    x, y, z = loc
    box_scifi((x, y, z), (width, length, width * 0.72), m_hull_a, bevel_w=0.025)
    # Recessed dark cooling louver channel
    box_scifi((x, y, z + width * 0.34), (width * 0.58, length * 0.80, 0.06), m_dark, bevel_w=0.008)
    # Luminous plasma warp coil strip inside channel
    box_scifi((x, y, z + width * 0.37), (width * 0.30, length * 0.74, 0.05), m_glow, bevel_w=0.004)
    # Cross-ribs across the glowing coil (iconic Enterprise nacelle louvers!)
    n_ribs = max(4, int(length * 4.0))
    for i in range(n_ribs):
        ry = y - length * 0.34 + (i / float(max(1, n_ribs - 1))) * (length * 0.68)
        box_scifi((x, ry, z + width * 0.40), (width * 0.62, 0.035, 0.04), m_hull_a, bevel_w=0.005)
    # Forward Bussard collector glow cap (facing -Y or +Y)
    if m_bussard is not None:
        sph_scifi((x, y - length * 0.50, z + 0.02), (width * 0.36, width * 0.28, width * 0.28), m_bussard)


def add_deflector_core(loc, radius, m_ring, m_dark, m_glow):
    """Layered Starfleet concentric deflector dish / reactor core with recessed depth & glowing spokes!"""
    x, y, z = loc
    cyl_scifi((x, y, z), radius * 1.15, 0.22, m_ring, verts=40, bevel_w=0.02)
    cyl_scifi((x, y, z + 0.06), radius * 0.88, 0.16, m_dark, verts=40, bevel_w=0.01)
    torus_scifi((x, y, z + 0.14), radius * 0.92, radius * 0.09, m_ring)
    sph_scifi((x, y, z + 0.12), (radius * 0.62, radius * 0.62, 0.18), m_glow)
    # 6 radial containment struts over the glowing core
    for k in range(6):
        ang = k * math.pi / 3.0
        box_scifi(
            (x + math.cos(ang) * radius * 0.62, y + math.sin(ang) * radius * 0.62, z + 0.18),
            (radius * 0.52, 0.045, 0.05),
            m_ring,
            rot=(0, 0, ang),
            bevel_w=0.006,
        )


def add_greeble_deck(cx, cy, z, w, h, m_plate, m_dark, m_accent=None, seed=42, density=12):
    """Deterministic meso/micro surface greebles: layered armor tiles, exhaust louvers, pipes & sensor domes."""
    rng = random.Random(seed)
    # Subtle stepped hull sub-plates (layered relief!)
    for _ in range(max(2, density // 3)):
        pw = rng.uniform(w * 0.18, w * 0.36)
        ph = rng.uniform(h * 0.18, h * 0.36)
        px = cx + rng.uniform(-w * 0.32, w * 0.32)
        py = cy + rng.uniform(-h * 0.32, h * 0.32)
        box_scifi((px, py, z + 0.03), (pw, ph, 0.06), m_plate, bevel_w=0.008)
    # Dark cooling vents, conduit pipes & sensor blisters
    for _ in range(density):
        gx = cx + rng.uniform(-w * 0.42, w * 0.42)
        gy = cy + rng.uniform(-h * 0.42, h * 0.42)
        kind = rng.randint(0, 3)
        if kind == 0:
            # Cooling vent louver
            box_scifi((gx, gy, z + 0.045), (rng.uniform(0.10, 0.24), rng.uniform(0.06, 0.14), 0.05), m_dark, bevel_w=0.006)
        elif kind == 1:
            # Conduit pipe
            cyl_scifi((gx, gy, z + 0.05), 0.028, rng.uniform(0.18, 0.42), m_dark, rot=(math.pi * 0.5, 0, rng.choice([0, math.pi * 0.5])), verts=12, bevel_w=0.0)
        elif kind == 2:
            # Sensor dome / turret housing
            cyl_scifi((gx, gy, z + 0.055), rng.uniform(0.05, 0.11), 0.07, m_plate, verts=16, bevel_w=0.008)
        elif m_accent is not None:
            # Tiny status beacon / telemetry strip
            box_scifi((gx, gy, z + 0.06), (0.045, 0.045, 0.03), m_accent, bevel_w=0.0)
