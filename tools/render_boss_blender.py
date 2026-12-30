import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_boss"
os.makedirs(OUT_DIR, exist_ok=True)

def reset_scene(res_x, res_y, ortho_scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.35

    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.10, 0.16, 0.24, 1.0)
        bg.inputs[1].default_value = 0.65

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = ortho_scale
    cam_o = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.location = (0.0, 0.0, 12.0)
    scene.camera = cam_o

    # Locked top-left directional light (100% consistent with all assets!)
    kd = bpy.data.lights.new("Key", type="SUN")
    kd.energy = 3.3
    kd.color = (1.0, 0.96, 0.88)
    ko = bpy.data.objects.new("Key", kd)
    scene.collection.objects.link(ko)
    ko.rotation_euler = Vector((0.62, -0.48, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    fd = bpy.data.lights.new("Fill", type="SUN")
    fd.energy = 0.80
    fd.color = (0.65, 0.80, 1.0)
    fo = bpy.data.objects.new("Fill", fd)
    scene.collection.objects.link(fo)
    fo.rotation_euler = Vector((-0.5, 0.4, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    root = bpy.data.objects.new("Root", None)
    scene.collection.objects.link(root)
    return scene, root

def make_mat(name, color, metallic=0.5, roughness=0.38, emit=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emit > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    return mat

def add_box(root, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    o.data.materials.append(mat)
    o.parent = root
    return o

def add_cyl(root, loc, radius, depth, mat, rot=(math.radians(90), 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(mat)
    o.parent = root
    return o

# =========================================================================
# 1. BOSS 1 FORM 1: Armored Aerial Fortress / Battleship (target 168x120 px)
# =========================================================================
scene, root = reset_scene(336, 240, 7.60)
m_olive  = make_mat("BOlive", (0.28, 0.34, 0.24), 0.42, 0.44)
m_olive2 = make_mat("BOl2",   (0.20, 0.25, 0.18), 0.45, 0.48)
m_steel  = make_mat("BSteel", (0.50, 0.56, 0.60), 0.65, 0.32)
m_dark   = make_mat("BDark",  (0.12, 0.15, 0.18), 0.50, 0.44)
m_gold   = make_mat("BGold",  (0.92, 0.66, 0.12), 0.30, 0.30)
m_core   = make_mat("BCore",  (1.00, 0.28, 0.10), 0.10, 0.20, emit=2.6)
m_red    = make_mat("BRed",   (0.78, 0.16, 0.12), 0.25, 0.36)

# Massive twin-hull armored fortress body + panel seam ribs
add_box(root, (0.0, 0.20, 0.0), (5.80, 2.35, 0.55), m_olive)
add_box(root, (0.0, 0.35, 0.32), (4.60, 1.85, 0.28), m_olive2)
for rib_x in (-2.55, -1.35, 1.35, 2.55):
    add_box(root, (rib_x, 0.20, 0.30), (0.14, 2.20, 0.16), m_dark)
for rib_y in (-0.35, 0.95):
    add_box(root, (0.0, rib_y, 0.30), (5.55, 0.12, 0.14), m_dark)
# Forward armored twin prows (-Y faces player!)
for sx in (-1.95, 1.95):
    add_box(root, (sx, -1.10, 0.05), (1.75, 1.95, 0.50), m_olive)
    add_box(root, (sx, -1.45, 0.32), (1.30, 1.20, 0.22), m_steel)
    # Forward heavy cannon batteries
    add_cyl(root, (sx - 0.28, -2.18, 0.20), 0.11, 0.85, m_dark)
    add_cyl(root, (sx + 0.28, -2.18, 0.20), 0.11, 0.85, m_dark)
    # Outer armored wing sponsons
    add_box(root, (sx * 1.62, 0.10, -0.05), (1.15, 1.55, 0.38), m_olive2)
    add_box(root, (sx * 1.62, 0.10, 0.18), (0.85, 0.32, 0.10), m_gold)
# Central recessed battleship bridge & glowing core hatch
add_box(root, (0.0, 0.72, 0.58), (2.25, 1.15, 0.42), m_steel)
add_box(root, (0.0, 0.85, 0.84), (1.40, 0.65, 0.22), m_dark)
add_box(root, (0.0, -0.38, 0.42), (1.50, 1.15, 0.32), m_dark)
add_cyl(root, (0.0, -0.38, 0.56), 0.46, 0.22, m_core, rot=(0, 0, 0))  # glowing red core
add_box(root, (0.0, -0.38, 0.60), (1.28, 0.18, 0.10), m_gold)          # core cross-bars
# Rear exhaust thrusters
for rx in (-2.2, -0.8, 0.8, 2.2):
    add_box(root, (rx, 1.68, 0.10), (0.68, 0.52, 0.36), m_dark)
    add_box(root, (rx, 1.92, 0.10), (0.48, 0.16, 0.24), m_red)

scene.render.filepath = os.path.join(OUT_DIR, "boss1_form1.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss1_form1.png")

# =========================================================================
# 2. BOSS 1 DESTRUCTIBLE TURRET (target 36x36 px)
# =========================================================================
scene, root = reset_scene(144, 144, 2.60)
m_t_base = make_mat("TBase", (0.44, 0.50, 0.54), 0.65, 0.34)
m_t_top  = make_mat("TTop",  (0.62, 0.68, 0.72), 0.70, 0.28)
m_t_gun  = make_mat("TGun",  (0.14, 0.18, 0.22), 0.55, 0.38)
m_t_acc  = make_mat("TAcc",  (0.92, 0.66, 0.14), 0.25, 0.30)

add_cyl(root, (0, 0.15, 0), 0.82, 0.32, m_t_base, rot=(0, 0, 0))
add_box(root, (0, 0.20, 0.22), (0.95, 0.88, 0.28), m_t_top)
add_box(root, (0, 0.36, 0.38), (0.50, 0.28, 0.10), m_t_acc)
add_cyl(root, (-0.24, -0.62, 0.22), 0.12, 1.15, m_t_gun)
add_cyl(root, (0.24, -0.62, 0.22), 0.12, 1.15, m_t_gun)

scene.render.filepath = os.path.join(OUT_DIR, "boss1_turret.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss1_turret.png")

# =========================================================================
# 3. BOSS 1 FORM 2: Transforming Crimson/Steel Mecha (target 136x104 px = 60.7%W)
# =========================================================================
scene, root = reset_scene(272, 208, 5.40)
m_mred   = make_mat("MRed",   (0.82, 0.16, 0.12), 0.45, 0.34)
m_mred2  = make_mat("MRed2",  (0.56, 0.10, 0.10), 0.45, 0.40)
m_msil   = make_mat("MSil",   (0.64, 0.70, 0.76), 0.72, 0.26)
m_mdark  = make_mat("MDark",  (0.14, 0.18, 0.22), 0.55, 0.40)
m_mgold  = make_mat("MGold",  (0.95, 0.74, 0.16), 0.35, 0.28)
m_alien  = make_mat("MAlien", (0.22, 0.88, 1.00), 0.08, 0.12, emit=3.2)

# Armored crimson mecha torso + hunched shoulders (inspired by 07_boss1_form2_mecha & 09_boss3!)
add_box(root, (0.0, 0.25, 0.20), (2.20, 1.85, 0.90), m_mred)
add_box(root, (0.0, 0.42, 0.72), (1.35, 1.05, 0.42), m_mred2)
# Glowing alien energy core exposed at chest center!
add_cyl(root, (0.0, -0.35, 0.72), 0.42, 0.26, m_alien, rot=(0, 0, 0))
add_box(root, (0.0, 0.25, 0.98), (0.68, 0.56, 0.28), m_mgold)   # mecha head crest
add_box(root, (0.0, -0.02, 1.00), (0.44, 0.14, 0.14), m_alien)  # glowing visor!

# Heavy articulated silver/steel shoulder pods & twin forward gatling arms!
for sx in (-1, 1):
    # Huge shoulder pauldrons
    add_box(root, (sx * 1.55, 0.35, 0.45), (1.15, 1.45, 0.78), m_msil)
    add_box(root, (sx * 1.55, 0.35, 0.88), (0.82, 0.36, 0.14), m_mred)
    # Forward mechanical cannon gauntlets reaching toward player (-Y)
    add_box(root, (sx * 2.15, -0.78, 0.22), (0.98, 1.65, 0.65), m_msil)
    add_box(root, (sx * 2.15, -0.45, 0.58), (0.72, 0.42, 0.14), m_mgold)
    # Twin rotary gun barrels per arm
    add_cyl(root, (sx * 1.92, -1.86, 0.22), 0.13, 0.92, m_mdark)
    add_cyl(root, (sx * 2.38, -1.86, 0.22), 0.13, 0.92, m_mdark)
    # Swept crimson wing-thruster fins behind shoulders
    add_box(root, (sx * 1.35, 1.38, 0.05), (1.20, 0.85, 0.28), m_mred2, rot=(0, 0, sx * 0.25))
    add_cyl(root, (sx * 0.82, 1.62, 0.10), 0.34, 0.55, m_mdark)
    add_cyl(root, (sx * 0.82, 1.92, 0.10), 0.26, 0.14, m_alien)  # glowing cyan vernier thruster

scene.render.filepath = os.path.join(OUT_DIR, "boss1_form2_mecha.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss1_form2_mecha.png")
