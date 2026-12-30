import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_units"
os.makedirs(OUT_DIR, exist_ok=True)

def reset_scene(res_x, res_y, ortho_scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.40

    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.10, 0.16, 0.24, 1.0)
        bg.inputs[1].default_value = 0.65

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (0.0, 0.0, 10.0)
    scene.camera = cam_obj

    # Locked top-left directional key light (matches P-51 & ocean & clouds!)
    key_d = bpy.data.lights.new("Key", type="SUN")
    key_d.energy = 3.2
    key_d.color = (1.0, 0.96, 0.88)
    key_o = bpy.data.objects.new("Key", key_d)
    scene.collection.objects.link(key_o)
    key_o.rotation_euler = Vector((0.62, -0.48, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    fill_d = bpy.data.lights.new("Fill", type="SUN")
    fill_d.energy = 0.75
    fill_d.color = (0.65, 0.80, 1.0)
    fill_o = bpy.data.objects.new("Fill", fill_d)
    scene.collection.objects.link(fill_o)
    fill_o.rotation_euler = Vector((-0.5, 0.4, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    root = bpy.data.objects.new("Root", None)
    scene.collection.objects.link(root)
    return scene, root

def make_mat(name, color, metallic=0.45, roughness=0.38):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_box(root, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    o.data.materials.append(mat)
    o.parent = root
    return o

def add_cyl(root, loc, radius, depth, mat, rot=(math.radians(90), 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(mat)
    o.parent = root
    return o

# =========================================================================
# 1. Small Enemy Fighter (facing DOWN -Y, target 18x18 px)
# =========================================================================
scene, root = reset_scene(144, 144, 2.50)
m_olive = make_mat("EOlive", (0.24, 0.34, 0.22), 0.35, 0.45)
m_dark  = make_mat("EDark",  (0.14, 0.18, 0.16), 0.40, 0.45)
m_red   = make_mat("ERed",   (0.84, 0.16, 0.14), 0.20, 0.35)
m_amber = make_mat("EAmb",   (0.95, 0.72, 0.14), 0.20, 0.30)
m_glass = make_mat("EGlass", (0.90, 0.35, 0.12), 0.15, 0.15)

add_cyl(root, (0, 0.05, 0), 0.19, 1.75, m_olive)
add_box(root, (0, -0.78, 0), (0.30, 0.26, 0.24), m_amber)  # nose facing -Y
add_box(root, (0, -0.05, -0.02), (1.92, 0.44, 0.08), m_olive)  # main wing
add_box(root, (-0.72, -0.05, 0.02), (0.28, 0.28, 0.06), m_red) # wing roundel L
add_box(root, (0.72, -0.05, 0.02), (0.28, 0.28, 0.06), m_red)  # wing roundel R
add_box(root, (0, 0.72, 0.02), (0.86, 0.24, 0.06), m_dark)     # tailplane
add_box(root, (0, -0.10, 0.16), (0.22, 0.48, 0.16), m_glass)   # cockpit
scene.render.filepath = os.path.join(OUT_DIR, "enemy_fighter.png")
bpy.ops.render.render(write_still=True)
print("Rendered enemy_fighter.png")

# =========================================================================
# 2. Heavy Twin-Engine WWII Bomber (facing DOWN -Y, target 72x56 px)
# =========================================================================
scene, root = reset_scene(288, 224, 5.40)
m_bom_body = make_mat("BomBody", (0.30, 0.36, 0.26), 0.40, 0.44)
m_bom_wing = make_mat("BomWing", (0.24, 0.30, 0.22), 0.35, 0.48)
m_bom_trim = make_mat("BomTrim", (0.50, 0.56, 0.48), 0.55, 0.34)
m_bom_red  = make_mat("BomRed",  (0.82, 0.16, 0.12), 0.20, 0.35)
m_bom_yel  = make_mat("BomYel",  (0.92, 0.68, 0.12), 0.20, 0.32)
m_bom_gl   = make_mat("BomGl",   (0.18, 0.72, 0.92), 0.10, 0.12)
m_bom_dk   = make_mat("BomDk",   (0.12, 0.15, 0.14), 0.45, 0.45)

# Main fuselage & nose glass
add_cyl(root, (0, 0.10, 0), 0.36, 3.20, m_bom_body)
add_box(root, (0, -1.35, 0.10), (0.48, 0.56, 0.32), m_bom_gl)   # greenhouse nose cockpit
add_box(root, (0, -0.25, 0.26), (0.40, 0.55, 0.22), m_bom_trim) # dorsal turret
add_cyl(root, (-0.08, -0.62, 0.28), 0.04, 0.45, m_bom_dk)       # twin turret guns
add_cyl(root, (0.08, -0.62, 0.28), 0.04, 0.45, m_bom_dk)
# Massive straight-tapered WWII bomber wings (span ~4.8 units)
add_box(root, (0, -0.22, -0.02), (4.65, 0.92, 0.12), m_bom_wing)
add_box(root, (0, -0.22, 0.04), (4.40, 0.24, 0.06), m_bom_trim) # wing spar highlight
# Four engine nacelles (2 per wing, like v2_01 / 05_snow bomber!)
for ex in (-1.55, -0.82, 0.82, 1.55):
    add_cyl(root, (ex, -0.60, 0.02), 0.17, 1.08, m_bom_trim)
    add_cyl(root, (ex, -1.16, 0.02), 0.12, 0.16, m_bom_yel)
    add_cyl(root, (ex, -1.24, 0.02), 0.28, 0.03, m_bom_dk)      # prop disc
# Wingtip insignia & red stripes
for sx in (-2.05, 2.05):
    add_box(root, (sx, -0.22, 0.05), (0.36, 0.52, 0.06), m_bom_red)
# Twin-tail stabilizer
add_box(root, (0, 1.48, 0.06), (1.90, 0.46, 0.08), m_bom_wing)
for tx in (-0.86, 0.86):
    add_box(root, (tx, 1.48, 0.22), (0.14, 0.54, 0.36), m_bom_red)

scene.render.filepath = os.path.join(OUT_DIR, "enemy_bomber.png")
bpy.ops.render.render(write_still=True)
print("Rendered enemy_bomber.png")

# =========================================================================
# 3. Armored Naval Gunboat (Z=10 sea layer, facing DOWN -Y, target 32x44 px)
# =========================================================================
scene, root = reset_scene(160, 220, 3.60)
m_hull  = make_mat("Hull",  (0.32, 0.38, 0.42), 0.45, 0.48)
m_deck  = make_mat("Deck",  (0.46, 0.42, 0.34), 0.20, 0.62)
m_steel = make_mat("Steel", (0.58, 0.64, 0.68), 0.60, 0.34)
m_gun   = make_mat("Gun",   (0.16, 0.20, 0.24), 0.55, 0.38)
m_acc   = make_mat("Acc",   (0.84, 0.22, 0.16), 0.20, 0.35)

add_box(root, (0, 0.0, 0.0), (1.30, 3.10, 0.36), m_hull)
add_box(root, (0, -1.65, 0.0), (0.85, 0.60, 0.34), m_hull)   # bow taper
add_box(root, (0, 0.05, 0.20), (1.02, 2.70, 0.10), m_deck)   # wooden/tan deck
add_box(root, (0, 0.45, 0.42), (0.76, 0.90, 0.36), m_steel)  # bridge superstructure
add_box(root, (0, 0.55, 0.64), (0.40, 0.36, 0.16), m_acc)    # red radar/bridge roof
# Forward twin gun turret
add_cyl(root, (0, -0.78, 0.38), 0.36, 0.26, m_steel, rot=(0, 0, 0))
add_cyl(root, (-0.12, -1.26, 0.40), 0.06, 0.72, m_gun)
add_cyl(root, (0.12, -1.26, 0.40), 0.06, 0.72, m_gun)
# Aft turret
add_cyl(root, (0, 1.15, 0.34), 0.26, 0.22, m_steel, rot=(0, 0, 0))
add_cyl(root, (0, 1.48, 0.36), 0.06, 0.48, m_gun)

scene.render.filepath = os.path.join(OUT_DIR, "enemy_gunboat.png")
bpy.ops.render.render(write_still=True)
print("Rendered enemy_gunboat.png")

# =========================================================================
# 4. Player Fighter #2: P-38 Lightning (5 banking frames, target 28x32 px)
# =========================================================================
scene, root = reset_scene(224, 256, 2.70)
m_p38_s = make_mat("P38Sil", (0.58, 0.66, 0.74), 0.62, 0.30)
m_p38_w = make_mat("P38Wng", (0.44, 0.52, 0.60), 0.55, 0.36)
m_p38_b = make_mat("P38Blu", (0.16, 0.44, 0.86), 0.25, 0.32)
m_p38_r = make_mat("P38Red", (0.86, 0.16, 0.14), 0.20, 0.32)
m_p38_c = make_mat("P38Can", (0.14, 0.72, 0.96), 0.10, 0.12)

# Central nacelle cockpit pod
add_cyl(root, (0, 0.22, 0.02), 0.16, 1.10, m_p38_s)
add_box(root, (0, 0.80, 0.02), (0.18, 0.26, 0.14), m_p38_r)   # nose cannons red tip
add_box(root, (0, 0.18, 0.16), (0.18, 0.44, 0.14), m_p38_c)   # cockpit canopy
# Twin tail booms (iconic P-38 silhouette!)
for bx in (-0.42, 0.42):
    add_cyl(root, (bx, -0.05, 0.0), 0.11, 1.95, m_p38_s)
    add_box(root, (bx, 0.96, 0.0), (0.16, 0.18, 0.14), m_p38_b) # blue engine cowlings
    add_box(root, (bx, -0.92, 0.14), (0.07, 0.28, 0.24), m_p38_r) # twin rudders
# Main wing + rear horizontal bridge connecting twin booms
add_box(root, (0, 0.14, -0.02), (2.14, 0.38, 0.06), m_p38_w)
add_box(root, (-0.98, 0.14, 0.01), (0.18, 0.24, 0.06), m_p38_b)
add_box(root, (0.98, 0.14, 0.01), (0.18, 0.24, 0.06), m_p38_b)
add_box(root, (0, -0.88, 0.02), (0.90, 0.20, 0.05), m_p38_w)

for i, deg in enumerate([-30, -15, 0, 15, 30]):
    root.rotation_euler = (0.0, math.radians(deg), 0.0)
    scene.render.filepath = os.path.join(OUT_DIR, f"p38_bank_{i}.png")
    bpy.ops.render.render(write_still=True)
print("Rendered P-38 5 banking frames")
