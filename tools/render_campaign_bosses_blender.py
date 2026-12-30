import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_bosses_v2"
os.makedirs(OUT_DIR, exist_ok=True)

def reset_scene(res_x, res_y, ortho_scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 22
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
# 1. STAGE 1-2 BOSS FORM 1: Giant Icebreaker Aircraft Carrier (168x116 px)
# =========================================================================
scene, root = reset_scene(336, 232, 7.60)
m_hull  = make_mat("C2Hull", (0.28, 0.36, 0.44), 0.55, 0.38)
m_deck  = make_mat("C2Deck", (0.38, 0.44, 0.50), 0.40, 0.48)
m_line  = make_mat("C2Line", (0.90, 0.92, 0.94), 0.10, 0.45)
m_steel = make_mat("C2Stl",  (0.56, 0.64, 0.72), 0.70, 0.28)
m_dark  = make_mat("C2Dk",   (0.12, 0.16, 0.22), 0.50, 0.44)
m_cyan  = make_mat("C2Cyn",  (0.24, 0.86, 1.00), 0.10, 0.15, emit=2.6)
m_gold  = make_mat("C2Gld",  (0.95, 0.72, 0.14), 0.30, 0.30)

# Massive catamaran twin-deck icebreaker carrier
add_box(root, (0.0, 0.10, 0.0), (5.85, 3.20, 0.55), m_hull)
add_box(root, (0.0, -0.10, 0.34), (3.10, 3.55, 0.20), m_deck)   # center flight runway
add_box(root, (0.0, -0.10, 0.46), (0.14, 3.30, 0.06), m_line)   # center split seam stripe
for sx in (-1.15, 1.15):
    add_box(root, (sx, -0.10, 0.46), (0.10, 3.25, 0.06), m_gold)
# Twin heavy icebreaker prows + side sponson bays
for sx in (-2.35, 2.35):
    add_box(root, (sx, -0.25, 0.25), (1.35, 2.65, 0.40), m_steel)
    add_box(root, (sx, -1.75, 0.15), (0.95, 0.75, 0.32), m_hull)
    add_cyl(root, (sx - 0.22, -2.12, 0.20), 0.10, 0.70, m_dark)
    add_cyl(root, (sx + 0.22, -2.12, 0.20), 0.10, 0.70, m_dark)
# Control island & glowing icebreaker reactor vent
add_box(root, (2.15, 0.85, 0.68), (0.95, 1.35, 0.48), m_steel)
add_box(root, (2.15, 0.85, 0.96), (0.55, 0.55, 0.16), m_dark)
add_cyl(root, (0.0, 0.95, 0.48), 0.44, 0.22, m_cyan, rot=(0, 0, 0))
scene.render.filepath = os.path.join(OUT_DIR, "boss2_form1.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss2_form1.png")

# =========================================================================
# 2. STAGE 1-2 BOSS FORM 2: Amphibious Warship-Mech (136x104 px)
# =========================================================================
scene, root = reset_scene(272, 208, 5.40)
m_b2m   = make_mat("B2M",   (0.24, 0.46, 0.76), 0.55, 0.32)
m_b2s   = make_mat("B2S",   (0.68, 0.76, 0.84), 0.72, 0.26)
m_b2d   = make_mat("B2D",   (0.14, 0.18, 0.24), 0.55, 0.40)
m_b2o   = make_mat("B2O",   (1.00, 0.52, 0.12), 0.10, 0.16, emit=3.0)
m_b2c   = make_mat("B2C",   (0.26, 0.90, 1.00), 0.10, 0.15, emit=2.8)

# Split catamaran amphibious mech with glowing orange-gold central core (matches stage_1-2 #109-#125!)
add_box(root, (0.0, 0.25, 0.22), (2.25, 1.80, 0.85), m_b2m)
add_cyl(root, (0.0, -0.25, 0.72), 0.56, 0.22, m_b2s, rot=(0, 0, 0))
add_cyl(root, (0.0, -0.25, 0.82), 0.36, 0.18, m_b2o, rot=(0, 0, 0)) # orange-gold reactor eye!
for sx in (-1, 1):
    # Catamaran armored shoulder pods + segmented white-blue extendable cannon arms!
    add_box(root, (sx * 1.65, 0.30, 0.45), (1.15, 1.65, 0.72), m_b2s)
    add_box(root, (sx * 1.65, 0.30, 0.86), (0.76, 0.55, 0.14), m_b2m)
    add_box(root, (sx * 2.15, -0.82, 0.24), (0.88, 1.55, 0.55), m_b2s)
    for dy in (-0.35, -0.85, -1.35):
        add_box(root, (sx * 2.15, dy, 0.54), (0.94, 0.16, 0.14), m_b2c)  # glowing blue arm rings
    add_cyl(root, (sx * 2.15, -1.86, 0.22), 0.18, 0.82, m_b2d)
    add_cyl(root, (sx * 0.90, 1.48, 0.12), 0.36, 0.55, m_b2d)
    add_cyl(root, (sx * 0.90, 1.80, 0.12), 0.28, 0.16, m_b2c)
scene.render.filepath = os.path.join(OUT_DIR, "boss2_form2.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss2_form2.png")

# =========================================================================
# 3. STAGE 1-3 BOSS FORM 1: Armored Railway Train Fortress (168x112 px)
# =========================================================================
scene, root = reset_scene(336, 224, 7.60)
m_r3b   = make_mat("R3B",   (0.44, 0.36, 0.24), 0.50, 0.42)
m_r3g   = make_mat("R3G",   (0.84, 0.62, 0.16), 0.62, 0.30)
m_r3s   = make_mat("R3S",   (0.50, 0.54, 0.58), 0.65, 0.34)
m_r3d   = make_mat("R3D",   (0.14, 0.16, 0.20), 0.55, 0.44)
m_r3r   = make_mat("R3R",   (0.92, 0.24, 0.12), 0.15, 0.22, emit=2.4)

# Wide dual-track armored railway juggernaut
add_box(root, (0.0, 0.10, 0.0), (6.05, 2.55, 0.55), m_r3b)
add_box(root, (0.0, 0.10, 0.36), (4.85, 1.95, 0.28), m_r3g)
for sx in (-2.25, 0.0, 2.25):
    add_box(root, (sx, -0.45, 0.45), (1.30, 2.40, 0.36), m_r3s)
    add_cyl(root, (sx - 0.22, -1.92, 0.36), 0.12, 0.95, m_r3d)
    add_cyl(root, (sx + 0.22, -1.92, 0.36), 0.12, 0.95, m_r3d)
add_cyl(root, (0.0, 0.25, 0.70), 0.52, 0.24, m_r3r, rot=(0, 0, 0))
for rx in (-2.4, -1.2, 1.2, 2.4):
    add_box(root, (rx, 1.56, 0.18), (0.66, 0.56, 0.32), m_r3d)
scene.render.filepath = os.path.join(OUT_DIR, "boss3_form1.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss3_form1.png")

# =========================================================================
# 4. STAGE 1-3 BOSS FORM 2: Golden Railway Heavy Mecha (136x104 px)
# =========================================================================
scene, root = reset_scene(272, 208, 5.40)
m_g3m   = make_mat("G3M",   (0.86, 0.64, 0.16), 0.68, 0.28)
m_g3d   = make_mat("G3D",   (0.46, 0.34, 0.14), 0.55, 0.38)
m_g3s   = make_mat("G3S",   (0.54, 0.58, 0.64), 0.68, 0.30)
m_g3k   = make_mat("G3K",   (0.14, 0.16, 0.20), 0.55, 0.40)
m_g3e   = make_mat("G3E",   (1.00, 0.32, 0.14), 0.10, 0.18, emit=3.2)

add_box(root, (0.0, 0.22, 0.25), (2.25, 1.85, 0.90), m_g3m)
add_box(root, (0.0, 0.40, 0.78), (1.35, 1.00, 0.38), m_g3d)
add_cyl(root, (0.0, -0.30, 0.76), 0.44, 0.24, m_g3e, rot=(0, 0, 0))
for sx in (-1, 1):
    add_box(root, (sx * 1.62, 0.28, 0.46), (1.18, 1.50, 0.75), m_g3m)
    add_box(root, (sx * 1.62, 0.28, 0.88), (0.78, 0.44, 0.14), m_g3k)
    add_box(root, (sx * 2.18, -0.82, 0.24), (0.94, 1.62, 0.62), m_g3s)
    add_cyl(root, (sx * 1.94, -1.88, 0.22), 0.14, 0.92, m_g3k)
    add_cyl(root, (sx * 2.40, -1.88, 0.22), 0.14, 0.92, m_g3k)
    add_box(root, (sx * 1.15, 1.44, 0.12), (1.10, 0.75, 0.30), m_g3d)
scene.render.filepath = os.path.join(OUT_DIR, "boss3_form2.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss3_form2.png")

# =========================================================================
# 5. STAGE 1-4 BOSS FORM 1: Colossal Olive Super-Tank (168x120 px)
# =========================================================================
scene, root = reset_scene(336, 240, 7.60)
m_t4o   = make_mat("T4O",   (0.28, 0.34, 0.22), 0.40, 0.46)
m_t4o2  = make_mat("T4O2",  (0.18, 0.24, 0.16), 0.45, 0.50)
m_t4s   = make_mat("T4S",   (0.54, 0.60, 0.56), 0.65, 0.34)
m_t4d   = make_mat("T4D",   (0.12, 0.14, 0.14), 0.55, 0.46)
m_t4g   = make_mat("T4G",   (0.92, 0.68, 0.14), 0.30, 0.30)
m_t4c   = make_mat("T4C",   (1.00, 0.88, 0.48), 0.10, 0.18, emit=2.8)

# Massive vertical super-tank with front plow bar + wide outrigger turret pods (matches stage_1-4 #221!)
add_box(root, (0.0, 0.05, 0.0), (3.45, 4.10, 0.65), m_t4o)
add_box(root, (0.0, -2.05, 0.05), (5.95, 0.68, 0.45), m_t4s)   # wide front armored plow bar!
for sx in (-2.35, 2.35):
    add_box(root, (sx, 0.15, 0.08), (1.35, 3.65, 0.50), m_t4d)  # massive heavy tank treads
    add_box(root, (sx, -0.35, 0.45), (1.15, 1.55, 0.38), m_t4o2) # side outrigger pods
    add_cyl(root, (sx, -1.45, 0.48), 0.14, 1.15, m_t4d)
# Twin central white-silver weapon hatches (stage_1-4 #228) + super cannon
for dy in (-0.85, 0.15, 1.15):
    add_box(root, (-0.55, dy, 0.44), (0.72, 0.56, 0.16), m_t4s)
    add_box(root, (0.55, dy, 0.44), (0.72, 0.56, 0.16), m_t4s)
add_cyl(root, (0.0, -0.35, 0.62), 0.48, 0.20, m_t4c, rot=(0, 0, 0))
add_box(root, (0.0, 1.55, 0.56), (2.20, 0.85, 0.36), m_t4g)
scene.render.filepath = os.path.join(OUT_DIR, "boss4_form1.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss4_form1.png")

# =========================================================================
# 6. STAGE 1-4 BOSS FORM 2: Twin-Rotor Armored Hover-Gunship (140x108 px)
# =========================================================================
scene, root = reset_scene(280, 216, 5.50)
m_h4o   = make_mat("H4O",   (0.32, 0.40, 0.26), 0.48, 0.38)
m_h4r   = make_mat("H4R",   (0.84, 0.18, 0.14), 0.35, 0.34)
m_h4s   = make_mat("H4S",   (0.72, 0.78, 0.82), 0.70, 0.26)
m_h4d   = make_mat("H4D",   (0.14, 0.16, 0.18), 0.55, 0.40)
m_h4c   = make_mat("H4C",   (0.24, 0.90, 1.00), 0.10, 0.14, emit=3.0)

# Compact armored olive/red hover-gunship fuselage with twin 4-blade rotors (matches stage_1-4 #240!)
add_box(root, (0.0, 0.05, 0.20), (1.75, 2.55, 0.80), m_h4o)
add_box(root, (0.0, -0.85, 0.45), (1.10, 0.95, 0.45), m_h4r)
add_cyl(root, (0.0, -0.55, 0.72), 0.36, 0.20, m_h4c, rot=(0, 0, 0))
# Swept side rotor booms + twin 4-bladed helicopter rotors
add_box(root, (0.0, 0.10, 0.22), (4.65, 0.65, 0.30), m_h4o)
for sx in (-2.05, 2.05):
    add_cyl(root, (sx, 0.10, 0.55), 0.42, 0.42, m_h4r, rot=(0, 0, 0))
    # 4-bladed rotor cross
    add_box(root, (sx, 0.10, 0.82), (1.95, 0.18, 0.06), m_h4s, rot=(0, 0, math.radians(25)))
    add_box(root, (sx, 0.10, 0.82), (1.95, 0.18, 0.06), m_h4s, rot=(0, 0, math.radians(115)))
    add_cyl(root, (sx, 0.10, 0.88), 0.18, 0.12, m_h4d, rot=(0, 0, 0))
    # Chin autocannons
    add_cyl(root, (sx * 0.45, -1.65, 0.18), 0.12, 0.95, m_h4d)
scene.render.filepath = os.path.join(OUT_DIR, "boss4_form2.png")
bpy.ops.render.render(write_still=True)
print("Rendered boss4_form2.png")

# =========================================================================
# 7. ROTATABLE GROUND TANK: Separate Chassis (28x32) + Turret (18x24)
# =========================================================================
scene, root = reset_scene(140, 160, 2.60)
m_tk_o = make_mat("TkO", (0.28, 0.36, 0.22), 0.35, 0.48)
m_tk_d = make_mat("TkD", (0.14, 0.16, 0.16), 0.50, 0.50)
m_tk_s = make_mat("TkS", (0.50, 0.56, 0.52), 0.55, 0.36)
add_box(root, (0.0, 0.0, 0.0), (1.45, 2.10, 0.42), m_tk_o)
for sx in (-0.78, 0.78):
    add_box(root, (sx, 0.0, 0.0), (0.34, 2.28, 0.46), m_tk_d)
add_box(root, (0.0, 0.65, 0.24), (1.10, 0.52, 0.14), m_tk_s)
scene.render.filepath = os.path.join(OUT_DIR, "tank_body.png")
bpy.ops.render.render(write_still=True)

scene, root = reset_scene(90, 120, 2.10)
m_tk_t = make_mat("TkT", (0.38, 0.46, 0.30), 0.45, 0.40)
m_tk_g = make_mat("TkG", (0.16, 0.20, 0.22), 0.60, 0.34)
m_tk_a = make_mat("TkA", (0.90, 0.66, 0.14), 0.25, 0.32)
add_cyl(root, (0.0, 0.18, 0.0), 0.52, 0.34, m_tk_t, rot=(0, 0, 0))
add_box(root, (0.0, 0.30, 0.20), (0.42, 0.32, 0.12), m_tk_a)
add_cyl(root, (0.0, -0.58, 0.04), 0.11, 1.08, m_tk_g)  # barrel pointing DOWN -Y for easy rotation
scene.render.filepath = os.path.join(OUT_DIR, "tank_turret.png")
bpy.ops.render.render(write_still=True)
print("Rendered tank_body.png and tank_turret.png")
