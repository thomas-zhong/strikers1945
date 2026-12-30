import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_all8_bosses_hd"
os.makedirs(OUT_DIR, exist_ok=True)

# Load original 16 boss builder functions by exec'ing render_all8_striker2_bosses_blender.py
# with upgraded 4x HD Cycles setup (2.5x res, denoiser, beveled metallic PBR shading)!
SRC_SCRIPT = "/home/thomas/Workspaces/helloworld/strikers1945-godot/tools/render_all8_striker2_bosses_blender.py"
with open(SRC_SCRIPT, "r", encoding="utf-8") as f:
    src = f.read()

# Strip the trailing render_model(...) calls so we can control HD resolution & quality cleanly
split_marker = "# Render all 16 authentic striker2.mp4 Boss forms!"
body_src = src.split(split_marker)[0]

ns = {}
exec(body_src, ns)


def setup_scene_hd(ortho_scale=6.0, res_x=320, res_y=280):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    try:
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    # Render at 2.5x source resolution (~750-960px) -> LANCZOS downsample to exact 4x target!
    scene.render.resolution_x = int(round(res_x * 2.5))
    scene.render.resolution_y = int(round(res_y * 2.5))
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.22

    world = bpy.data.worlds.new("BossWorldHD")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.14, 0.20, 0.28, 1.0)
        bg.inputs[1].default_value = 0.85

    cam_data = bpy.data.cameras.new("BossOrthoHD")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new("BossOrthoHD", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (0.0, 0.0, 14.0)
    scene.camera = cam_obj

    # Top-left warm key sun (strictly preserves +13.75%W, +7.50%H lighting direction!)
    key_data = bpy.data.lights.new("TopLeftKeyHD", type="SUN")
    key_data.energy = 3.6
    key_data.angle = math.radians(1.5)
    key_data.color = (1.0, 0.96, 0.88)
    key_obj = bpy.data.objects.new("TopLeftKeyHD", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.rotation_euler = Vector((0.62, -0.48, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    # Cool sky fill for rich metallic contrast
    fill_data = bpy.data.lights.new("CoolFillHD", type="SUN")
    fill_data.energy = 1.05
    fill_data.color = (0.62, 0.82, 1.0)
    fill_obj = bpy.data.objects.new("CoolFillHD", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.rotation_euler = Vector((-0.5, 0.4, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    # Subtle rim highlight from bottom-left for 3D mechanical separation
    rim_data = bpy.data.lights.new("RimHD", type="SUN")
    rim_data.energy = 0.55
    rim_data.color = (1.0, 0.85, 0.68)
    rim_obj = bpy.data.objects.new("RimHD", rim_data)
    scene.collection.objects.link(rim_obj)
    rim_obj.rotation_euler = Vector((0.3, 0.75, -0.8)).normalized().to_track_quat("-Z", "Y").to_euler()
    return scene


def mat_hd(name, col, metallic=0.45, roughness=0.34, emit=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = min(0.88, metallic + 0.12)
    bsdf.inputs["Roughness"].default_value = max(0.16, roughness - 0.06)
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
        bsdf.inputs["Coat Roughness"].default_value = 0.18
    if emit > 0.0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit * 1.15
    return m


def box_hd(loc, scale, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    # Subtle bevel catches gorgeous specular highlights along every armor panel edge!
    bev = o.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.035
    bev.segments = 2
    bev.limit_method = "ANGLE"
    o.data.materials.append(m)
    return o


def cyl_hd(loc, r, d, m, rot=(0, 0, 0), verts=28):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def sph_hd(loc, scale, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


ns["setup_scene"] = setup_scene_hd
ns["mat"] = mat_hd
ns["box"] = box_hd
ns["cyl"] = cyl_hd
ns["sph"] = sph_hd
ns["OUT_DIR"] = OUT_DIR


def render_model_hd(fname, build_fn, ortho_scale=6.0, res_x=320, res_y=280):
    scene = setup_scene_hd(ortho_scale, res_x, res_y)
    build_fn()
    p = os.path.join(OUT_DIR, f"{fname}.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print(f"[HD_BLENDER] Rendered {fname} ({scene.render.resolution_x}x{scene.render.resolution_y})")


# Also build HD 3D WWII Ground Tank Body + Rotating Turret (matches PBR lighting of the entire fleet!)
def build_tank_body():
    m_trd = mat_hd("Tread", (0.16, 0.18, 0.20), 0.35, 0.55)
    m_olv = mat_hd("Olive", (0.34, 0.42, 0.28), 0.30, 0.42)
    m_lit = mat_hd("OliveLit", (0.44, 0.52, 0.36), 0.35, 0.36)
    m_stl = mat_hd("Steel", (0.52, 0.58, 0.62), 0.65, 0.30)
    m_grd = mat_hd("Grille", (0.10, 0.12, 0.14), 0.50, 0.40)
    # Left & right armored caterpillar tracks with segmented grousers
    for sx in (-1, 1):
        box_hd((sx * 0.84, 0.0, 0.18), (0.46, 2.38, 0.34), m_trd)
        for ty in range(-5, 6):
            box_hd((sx * 0.84, ty * 0.21, 0.36), (0.44, 0.08, 0.04), m_stl)
        # Armored track fender skirts
        box_hd((sx * 0.80, 0.0, 0.39), (0.36, 2.15, 0.06), m_olv)
    # Main sloped armored hull
    box_hd((0.0, 0.0, 0.36), (1.30, 2.12, 0.44), m_olv)
    box_hd((0.0, 0.18, 0.56), (1.10, 1.30, 0.14), m_lit)
    # Rear engine deck louvers & twin exhausts
    box_hd((0.0, 0.72, 0.58), (0.86, 0.52, 0.10), m_grd)
    for sx in (-1, 1):
        cyl_hd((sx * 0.42, 1.08, 0.44), 0.09, 0.28, m_stl, (math.pi * 0.5, 0, 0))
        # Front headlights / glacis tow hooks
        cyl_hd((sx * 0.46, -1.04, 0.44), 0.08, 0.14, m_stl, (math.pi * 0.5, 0, 0))
    # Turret ring recess
    cyl_hd((0.0, -0.08, 0.62), 0.52, 0.08, m_grd)


def build_tank_turret():
    m_olv = mat_hd("TurOlive", (0.38, 0.46, 0.30), 0.35, 0.38)
    m_lit = mat_hd("TurLit", (0.50, 0.58, 0.40), 0.42, 0.32)
    m_stl = mat_hd("Barrel", (0.58, 0.64, 0.70), 0.72, 0.26)
    m_drk = mat_hd("Muzzle", (0.20, 0.24, 0.28), 0.65, 0.32)
    # Rounded cast-steel turret dome (barrel natively points DOWN along -Y in Blender = +Y in Godot!)
    cyl_hd((0.0, 0.12, 0.40), 0.62, 0.42, m_olv, verts=10)
    box_hd((0.0, 0.32, 0.40), (0.94, 0.68, 0.38), m_olv)
    # Commander cupola hatch & top-left highlight plate
    cyl_hd((0.20, 0.30, 0.66), 0.24, 0.14, m_lit, verts=16)
    cyl_hd((0.20, 0.30, 0.73), 0.16, 0.04, m_drk, verts=16)
    # Mantlet + long rifled cannon barrel pointing toward -Y (screen down)
    box_hd((0.0, -0.40, 0.42), (0.52, 0.28, 0.30), m_lit)
    cyl_hd((0.0, -1.06, 0.44), 0.11, 1.24, m_stl, (math.pi * 0.5, 0, 0), verts=18)
    # Muzzle brake
    box_hd((0.0, -1.68, 0.44), (0.26, 0.20, 0.22), m_drk)


jobs = [
    ("boss1_form1", ns["boss1_form1"], 6.9, 384, 220),
    ("boss1_form2", ns["boss1_form2"], 5.8, 320, 240),
    ("boss2_form1", ns["boss2_form1"], 6.6, 240, 360),
    ("boss2_form2", ns["boss2_form2"], 5.6, 300, 240),
    ("boss3_form1", ns["boss3_form1"], 6.6, 220, 360),
    ("boss3_form2", ns["boss3_form2"], 5.8, 310, 240),
    ("boss4_form1", ns["boss4_form1"], 6.4, 250, 350),
    ("boss4_form2", ns["boss4_form2"], 5.6, 300, 240),
    ("boss5_form1", ns["boss5_form1"], 5.8, 310, 240),
    ("boss5_form2", ns["boss5_form2"], 5.6, 300, 240),
    ("boss6_form1", ns["boss6_form1"], 6.2, 270, 320),
    ("boss6_form2", ns["boss6_form2"], 5.8, 300, 260),
    ("boss7_form1", ns["boss7_form1"], 5.8, 310, 250),
    ("boss7_form2", ns["boss7_form2"], 5.8, 310, 240),
    ("boss8_form1", ns["boss8_form1"], 5.8, 310, 270),
    ("boss8_form2", ns["boss8_form2"], 6.2, 330, 290),
    ("tank_body",   build_tank_body,   3.0, 112, 128),
    ("tank_turret", build_tank_turret, 3.6, 72,  96),
]

for fn, builder, osc, rx, ry in jobs:
    render_model_hd(fn, builder, ortho_scale=osc, res_x=rx, res_y=ry)

print("ALL 16 HD BOSSES + HD 3D TANK RENDERED CLEANLY!")
