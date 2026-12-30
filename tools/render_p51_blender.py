import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_p51"
os.makedirs(OUT_DIR, exist_ok=True)

# Reset scene cleanly
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# Render settings: Cycles CPU headless (clean, deterministic, no GPU/X11 required)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.render.resolution_x = 224
scene.render.resolution_y = 256
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.view_settings.exposure = -0.45

# Subtle cool sky world ambient so shadow side keeps crisp blue-steel gradation
world = bpy.data.worlds.new("ArcadeWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.10, 0.16, 0.24, 1.0)
    bg.inputs[1].default_value = 0.65

def make_mat(name, color, metallic=0.5, roughness=0.38):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_silver = make_mat("SilverAlloy", (0.54, 0.62, 0.68), metallic=0.55, roughness=0.34)
mat_wing_silver = make_mat("WingAlloy", (0.42, 0.50, 0.56), metallic=0.50, roughness=0.38)
mat_olive = make_mat("OliveAntiGlare", (0.14, 0.24, 0.14), metallic=0.10, roughness=0.60)
mat_yellow = make_mat("NoseYellow", (0.94, 0.68, 0.08), metallic=0.20, roughness=0.32)
mat_red = make_mat("AccentRed", (0.86, 0.12, 0.10), metallic=0.15, roughness=0.32)
mat_white = make_mat("StripeWhite", (0.84, 0.88, 0.92), metallic=0.05, roughness=0.45)
mat_dark = make_mat("StripeDark", (0.06, 0.08, 0.10), metallic=0.15, roughness=0.55)
mat_canopy = make_mat("CanopyGlass", (0.10, 0.64, 0.95), metallic=0.10, roughness=0.12)
mat_prop = make_mat("PropBlur", (0.65, 0.72, 0.78), metallic=0.25, roughness=0.45)
mat_prop.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45

# Parent root for roll/banking animation around longitudinal Y axis
root = bpy.data.objects.new("P51_Root", None)
scene.collection.objects.link(root)

def link_part(obj, mat):
    if mat:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
        else:
            obj.data.materials[0] = mat
    obj.parent = root
    return obj

# 1. Fuselage main body (sleek tapered WWII fighter fuselage along Y: nose +Y, tail -Y)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.17, depth=1.95, location=(0, -0.05, 0), rotation=(math.radians(90), 0, 0))
fus = bpy.context.active_object
fus.scale = (1.0, 1.0, 0.85)
bpy.ops.object.transform_apply(scale=True)
# Taper tail & nose slightly via vertices
for v in fus.data.vertices:
    if v.co.y < -0.25:
        t = min(1.0, (-0.25 - v.co.y) / 0.80)
        v.co.x *= (1.0 - 0.58 * t)
        v.co.z *= (1.0 - 0.42 * t)
    elif v.co.y > 0.55:
        t = min(1.0, (v.co.y - 0.55) / 0.45)
        v.co.x *= (1.0 - 0.35 * t)
        v.co.z *= (1.0 - 0.30 * t)
link_part(fus, mat_silver)

# 2. Nose cowling band (yellow) + spinner cone (bold red tip)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.155, depth=0.24, location=(0, 0.82, 0), rotation=(math.radians(90), 0, 0))
link_part(bpy.context.active_object, mat_yellow)

bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.135, radius2=0.025, depth=0.28, location=(0, 1.06, 0), rotation=(math.radians(-90), 0, 0))
link_part(bpy.context.active_object, mat_red)

# Spinning propeller disc (thin translucent cylinder at nose)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.30, depth=0.02, location=(0, 1.08, 0), rotation=(math.radians(90), 0, 0))
link_part(bpy.context.active_object, mat_prop)

# 3. Olive anti-glare dorsal strip in front of cockpit
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.44, 0.14))
glare = bpy.context.active_object
glare.scale = (0.18, 0.56, 0.08)
link_part(glare, mat_olive)

# 4. Bubble canopy (vivid cyan-blue specular highlight)
bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.14, location=(0, -0.02, 0.13))
canopy = bpy.context.active_object
canopy.scale = (0.78, 1.95, 0.72)
link_part(canopy, mat_canopy)

# 5. Main tapered wings (left & right, full span ~2.12 units -> ~25-26px of 28px frame)
for side in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * 0.54, 0.12, -0.03))
    wing = bpy.context.active_object
    wing.scale = (1.04, 0.44, 0.06)
    bpy.ops.object.transform_apply(scale=True)
    # Taper wingtip and sweep leading edge gently
    for v in wing.data.vertices:
        if (side > 0 and v.co.x > 0.25) or (side < 0 and v.co.x < -0.25):
            v.co.y = v.co.y * 0.62 - 0.03
            v.co.z *= 0.65
    link_part(wing, mat_wing_silver)

    # Wingtip yellow/red flash accents (classic arcade silhouette punch)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * 0.97, 0.09, -0.01))
    tip = bpy.context.active_object
    tip.scale = (0.15, 0.26, 0.055)
    link_part(tip, mat_yellow)

    # D-Day invasion stripes near inner wing (2 dark + 1 white high-contrast bands)
    for idx, (dx, mat_s) in enumerate([(0.34, mat_dark), (0.42, mat_white), (0.50, mat_dark)]):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * dx, 0.12, 0.005))
        st = bpy.context.active_object
        st.scale = (0.075, 0.40, 0.035)
        link_part(st, mat_s)

# 6. Horizontal tailplanes + vertical tail fin (yellow/red emblem)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.84, 0.02))
htail = bpy.context.active_object
htail.scale = (0.86, 0.25, 0.04)
bpy.ops.object.transform_apply(scale=True)
for v in htail.data.vertices:
    if abs(v.co.x) > 0.25:
        v.co.y = v.co.y * 0.65 - 0.04
link_part(htail, mat_wing_silver)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.86, 0.17))
vfin = bpy.context.active_object
vfin.scale = (0.09, 0.34, 0.28)
link_part(vfin, mat_red)

# 7. Top-down Orthographic Camera (zero perspective distortion)
cam_data = bpy.data.cameras.new("TopOrthoCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 2.68  # maps 2.12 span to ~25px in 28px width (12.5%W)
cam_obj = bpy.data.objects.new("TopOrthoCam", cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = (0.0, 0.05, 8.0)
cam_obj.rotation_euler = (0.0, 0.0, 0.0)
scene.camera = cam_obj

# 8. Top-Left Key Light (matches measured +13.75%W, +7.50%H down-right shadow direction)
key_data = bpy.data.lights.new("TopLeftKey", type="SUN")
key_data.energy = 3.2
key_data.color = (1.0, 0.96, 0.88)
key_obj = bpy.data.objects.new("TopLeftKey", key_data)
scene.collection.objects.link(key_obj)
# Shine from (-X, +Y, +Z) toward (+X, -Y, -Z)
direction = Vector((0.62, -0.48, -1.0)).normalized()
key_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# Cool Fill Light from bottom-right
fill_data = bpy.data.lights.new("CoolFill", type="SUN")
fill_data.energy = 0.75
fill_data.color = (0.65, 0.80, 1.0)
fill_obj = bpy.data.objects.new("CoolFill", fill_data)
scene.collection.objects.link(fill_obj)
fill_dir = Vector((-0.5, 0.4, -1.0)).normalized()
fill_obj.rotation_euler = fill_dir.to_track_quat("-Z", "Y").to_euler()

# Render 5 banking frames: -30, -15, 0, +15, +30 deg roll around Y
angles = [-30, -15, 0, 15, 30]
for i, deg in enumerate(angles):
    root.rotation_euler = (0.0, math.radians(deg), 0.0)
    out_path = os.path.join(OUT_DIR, f"bank_{i}.png")
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered frame {i} (roll={deg:+d} deg) -> {out_path}")
