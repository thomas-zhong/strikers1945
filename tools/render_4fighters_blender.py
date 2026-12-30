import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_4fighters"
os.makedirs(OUT_DIR, exist_ok=True)


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.render.resolution_x = 224
    scene.render.resolution_y = 256
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.42

    world = bpy.data.worlds.new("ArcadeWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.10, 0.16, 0.24, 1.0)
        bg.inputs[1].default_value = 0.65

    cam_data = bpy.data.cameras.new("TopOrthoCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.68
    cam_obj = bpy.data.objects.new("TopOrthoCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (0.0, 0.05, 8.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    scene.camera = cam_obj

    key_data = bpy.data.lights.new("TopLeftKey", type="SUN")
    key_data.energy = 3.2
    key_data.color = (1.0, 0.96, 0.88)
    key_obj = bpy.data.objects.new("TopLeftKey", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.rotation_euler = Vector((0.62, -0.48, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    fill_data = bpy.data.lights.new("CoolFill", type="SUN")
    fill_data.energy = 0.78
    fill_data.color = (0.65, 0.80, 1.0)
    fill_obj = bpy.data.objects.new("CoolFill", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.rotation_euler = Vector((-0.5, 0.4, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()
    return scene


def make_mat(name, color, metallic=0.35, roughness=0.40, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    return mat


def link_part(obj, mat, root):
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat
    obj.parent = root
    return obj


def add_fuselage(root, mat, length=1.95, rad=0.165, y_off=-0.04):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=rad, depth=length, location=(0, y_off, 0), rotation=(math.radians(90), 0, 0))
    fus = bpy.context.active_object
    fus.scale = (1.0, 1.0, 0.85)
    bpy.ops.object.transform_apply(scale=True)
    for v in fus.data.vertices:
        if v.co.y < -0.25:
            t = min(1.0, (-0.25 - v.co.y) / 0.80)
            v.co.x *= (1.0 - 0.58 * t)
            v.co.z *= (1.0 - 0.40 * t)
        elif v.co.y > 0.55:
            t = min(1.0, (v.co.y - 0.55) / 0.45)
            v.co.x *= (1.0 - 0.36 * t)
            v.co.z *= (1.0 - 0.30 * t)
    return link_part(fus, mat, root)


def render_fighter(name, builder_fn):
    scene = setup_scene()
    root = bpy.data.objects.new(f"{name}_Root", None)
    scene.collection.objects.link(root)
    builder_fn(root)
    for i, deg in enumerate([-30, -15, 0, 15, 30]):
        root.rotation_euler = (0.0, math.radians(deg), 0.0)
        out_path = os.path.join(OUT_DIR, f"{name}_bank_{i}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
    print(f"Rendered {name} (5 banking frames)")


def build_spitfire(root):
    # British RAF elliptical-wing Spitfire (sage green / slate grey camo + RAF roundels + sky tail band)
    m_green = make_mat("RAFGreen", (0.24, 0.38, 0.22), 0.22, 0.45)
    m_slate = make_mat("RAFSlate", (0.34, 0.42, 0.44), 0.30, 0.42)
    m_sky = make_mat("RAFSky", (0.68, 0.80, 0.72), 0.12, 0.45)
    m_blue = make_mat("RAFBlue", (0.10, 0.28, 0.78), 0.15, 0.35)
    m_red = make_mat("RAFRed", (0.86, 0.14, 0.14), 0.15, 0.35)
    m_yel = make_mat("RAFYel", (0.94, 0.78, 0.16), 0.18, 0.35)
    m_can = make_mat("Canopy", (0.14, 0.72, 0.96), 0.10, 0.12)
    m_prop = make_mat("Prop", (0.68, 0.74, 0.78), 0.2, 0.45, alpha=0.45)

    add_fuselage(root, m_green, length=1.96, rad=0.155, y_off=-0.02)
    # Sky fuselage rear band
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.125, depth=0.18, location=(0, -0.52, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_sky, root)
    # Sleek nose spinner (sky)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.125, radius2=0.02, depth=0.28, location=(0, 1.06, 0), rotation=(math.radians(-90), 0, 0))
    link_part(bpy.context.active_object, m_sky, root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.28, depth=0.02, location=(0, 1.08, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_prop, root)

    # Signature elliptical wings (flattened high-res disc stretched laterally!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=1.0, depth=0.06, location=(0, 0.12, -0.03))
    ewing = bpy.context.active_object
    ewing.scale = (1.12, 0.30, 1.0)
    link_part(ewing, m_slate, root)
    # Camo green patches across inner wings
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.44, 0.12, -0.015))
        p = bpy.context.active_object
        p.scale = (0.42, 0.42, 0.045)
        link_part(p, m_green, root)
        # Yellow leading-edge strip
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.72, 0.28, -0.01))
        le = bpy.context.active_object
        le.scale = (0.38, 0.09, 0.04)
        link_part(le, m_yel, root)
        # Iconic RAF Blue + Red Wing Roundels
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.16, depth=0.03, location=(sx * 0.64, 0.11, 0.01))
        link_part(bpy.context.active_object, m_blue, root)
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.08, depth=0.035, location=(sx * 0.64, 0.11, 0.016))
        link_part(bpy.context.active_object, m_red, root)

    # Elliptical horizontal tail + vertical fin
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=0.04, location=(0, -0.84, 0.02))
    ht = bpy.context.active_object
    ht.scale = (0.44, 0.16, 1.0)
    link_part(ht, m_slate, root)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.86, 0.16))
    vf = bpy.context.active_object
    vf.scale = (0.08, 0.30, 0.26)
    link_part(vf, m_green, root)

    # Canopy
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.13, location=(0, -0.05, 0.13))
    can = bpy.context.active_object
    can.scale = (0.76, 1.9, 0.72)
    link_part(can, m_can, root)


def build_bf109(root):
    # German Bf-109: angular squared wings, grey-olive splinter camo, bold YELLOW nose & rudder, Balkenkreuz
    m_grey = make_mat("RLMGrey", (0.44, 0.49, 0.52), 0.35, 0.40)
    m_dark = make_mat("RLMDark", (0.22, 0.27, 0.25), 0.22, 0.48)
    m_yel = make_mat("RLMYel", (0.98, 0.78, 0.10), 0.20, 0.30)
    m_blk = make_mat("CrossBlk", (0.06, 0.07, 0.08), 0.15, 0.50)
    m_wht = make_mat("CrossWht", (0.92, 0.94, 0.96), 0.10, 0.40)
    m_can = make_mat("Canopy", (0.14, 0.68, 0.94), 0.10, 0.12)
    m_prop = make_mat("Prop", (0.65, 0.70, 0.75), 0.2, 0.45, alpha=0.45)

    add_fuselage(root, m_grey, length=1.92, rad=0.16, y_off=-0.04)
    # Bold yellow engine cowling + nose cone (signature Bf-109 arcade silhouette!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.158, depth=0.38, location=(0, 0.74, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_yel, root)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.135, radius2=0.025, depth=0.24, location=(0, 1.03, 0), rotation=(math.radians(-90), 0, 0))
    link_part(bpy.context.active_object, m_blk, root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.28, depth=0.02, location=(0, 1.04, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_prop, root)

    # Angular trapezoidal wings with squared tips
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.56, 0.14, -0.03))
        w = bpy.context.active_object
        w.scale = (1.06, 0.42, 0.055)
        bpy.ops.object.transform_apply(scale=True)
        for v in w.data.vertices:
            if abs(v.co.x) > 0.30:
                v.co.y = v.co.y * 0.66 - 0.02
        link_part(w, m_dark, root)
        # Yellow squared wingtips
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 1.01, 0.11, -0.015))
        t = bpy.context.active_object
        t.scale = (0.16, 0.25, 0.05)
        link_part(t, m_yel, root)
        # High-contrast white-bordered black cross
        for rx, ry in [(0.22, 0.08), (0.08, 0.22)]:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.62, 0.13, 0.008))
            cw = bpy.context.active_object
            cw.scale = (rx + 0.06, ry + 0.06, 0.025)
            link_part(cw, m_wht, root)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.62, 0.13, 0.015))
            cb = bpy.context.active_object
            cb.scale = (rx, ry, 0.025)
            link_part(cb, m_blk, root)

    # Squared horizontal tail + bold yellow vertical rudder
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.82, 0.02))
    ht = bpy.context.active_object
    ht.scale = (0.82, 0.22, 0.04)
    link_part(ht, m_grey, root)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.86, 0.16))
    vf = bpy.context.active_object
    vf.scale = (0.09, 0.30, 0.26)
    link_part(vf, m_yel, root)

    # Angular framed canopy
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.04, 0.14))
    can = bpy.context.active_object
    can.scale = (0.18, 0.48, 0.14)
    link_part(can, m_can, root)


def build_zero(root):
    # Japanese A6M Zero: rich IJN dark emerald green, black radial cowling, vivid crimson Hinomaru roundels
    m_ijn = make_mat("IJNGreen", (0.10, 0.36, 0.20), 0.26, 0.42)
    m_lit = make_mat("IJNGreenLit", (0.18, 0.48, 0.28), 0.28, 0.38)
    m_cowl = make_mat("ZeroCowl", (0.08, 0.10, 0.12), 0.42, 0.35)
    m_red = make_mat("Hinomaru", (0.92, 0.10, 0.10), 0.12, 0.32)
    m_wht = make_mat("StripeWht", (0.90, 0.94, 0.92), 0.10, 0.42)
    m_yel = make_mat("LeadYel", (0.96, 0.78, 0.14), 0.15, 0.35)
    m_can = make_mat("Canopy", (0.20, 0.78, 0.96), 0.10, 0.12)
    m_prop = make_mat("Prop", (0.70, 0.76, 0.80), 0.2, 0.45, alpha=0.45)

    add_fuselage(root, m_ijn, length=1.88, rad=0.175, y_off=-0.04)
    # Iconic blunt black radial engine cowling + silver spinner
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.172, depth=0.34, location=(0, 0.78, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_cowl, root)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.11, radius2=0.02, depth=0.20, location=(0, 1.02, 0), rotation=(math.radians(-90), 0, 0))
    link_part(bpy.context.active_object, m_wht, root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.30, depth=0.02, location=(0, 1.04, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_prop, root)
    # White tail identification band
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.125, depth=0.14, location=(0, -0.50, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_wht, root)

    # Broad rounded-tip Zero wings + large crimson Hinomaru roundels + yellow leading edge
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.56, 0.14, -0.03))
        w = bpy.context.active_object
        w.scale = (1.10, 0.46, 0.055)
        bpy.ops.object.transform_apply(scale=True)
        for v in w.data.vertices:
            if abs(v.co.x) > 0.35:
                v.co.y = v.co.y * 0.65 - 0.03
        link_part(w, m_lit, root)
        # Yellow IFF leading edge strip
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.44, 0.35, -0.015))
        ye = bpy.context.active_object
        ye.scale = (0.34, 0.08, 0.04)
        link_part(ye, m_yel, root)
        # Big crimson Hinomaru roundel with subtle white ring
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.19, depth=0.03, location=(sx * 0.72, 0.12, 0.01))
        link_part(bpy.context.active_object, m_wht, root)
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.16, depth=0.036, location=(sx * 0.72, 0.12, 0.016))
        link_part(bpy.context.active_object, m_red, root)

    # Tailplane + fin
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.80, 0.02))
    ht = bpy.context.active_object
    ht.scale = (0.86, 0.25, 0.04)
    link_part(ht, m_ijn, root)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.84, 0.16))
    vf = bpy.context.active_object
    vf.scale = (0.09, 0.30, 0.25)
    link_part(vf, m_red, root)

    # Long Zero greenhouse canopy
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.135, location=(0, 0.02, 0.13))
    can = bpy.context.active_object
    can.scale = (0.76, 2.25, 0.72)
    link_part(can, m_can, root)


def build_shinden(root):
    # J7W Shinden: Unmistakable futuristic CANARD PUSHER-PROP fighter!
    # Forward nose canards, swept rear main delta wings, twin mid-wing fins, rear pusher propeller!
    m_teal = make_mat("ShindenTeal", (0.12, 0.42, 0.36), 0.32, 0.36)
    m_dark = make_mat("ShindenDark", (0.08, 0.26, 0.24), 0.28, 0.42)
    m_silv = make_mat("ShindenSilv", (0.64, 0.72, 0.76), 0.50, 0.32)
    m_red = make_mat("ShindenRed", (0.94, 0.14, 0.14), 0.15, 0.32)
    m_yel = make_mat("ShindenYel", (0.96, 0.78, 0.16), 0.18, 0.32)
    m_can = make_mat("Canopy", (0.18, 0.80, 1.00), 0.10, 0.12)
    m_prop = make_mat("Prop", (0.85, 0.90, 0.95), 0.2, 0.40, alpha=0.55)

    # Long pointed dart fuselage (nose +1.12, rear engine -0.82)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.16, depth=1.96, location=(0, 0.14, 0), rotation=(math.radians(90), 0, 0))
    fus = bpy.context.active_object
    fus.scale = (1.0, 1.0, 0.85)
    bpy.ops.object.transform_apply(scale=True)
    for v in fus.data.vertices:
        if v.co.y > 0.35:
            t = min(1.0, (v.co.y - 0.35) / 0.80)
            v.co.x *= (1.0 - 0.72 * t)
            v.co.z *= (1.0 - 0.60 * t)
    link_part(fus, m_teal, root)

    # Forward CANARD wings near nose (+0.78 Y) — signature Shinden silhouette!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.72, 0.01))
    canard = bpy.context.active_object
    canard.scale = (0.96, 0.22, 0.04)
    bpy.ops.object.transform_apply(scale=True)
    for v in canard.data.vertices:
        if abs(v.co.x) > 0.20:
            v.co.y -= abs(v.co.x) * 0.18
    link_part(canard, m_silv, root)

    # HUGE rear swept delta-ish main wings (-0.36 Y, wide span 2.18)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.56, -0.34, -0.02))
        w = bpy.context.active_object
        w.scale = (1.08, 0.56, 0.055)
        bpy.ops.object.transform_apply(scale=True)
        for v in w.data.vertices:
            dist = abs(v.co.x)
            if dist > 0.15:
                v.co.y -= (dist - 0.15) * 0.36
                if v.co.y > -0.25:
                    v.co.y -= (dist - 0.15) * 0.14
        link_part(w, m_dark, root)
        # Mid-wing vertical stabilizers (twin fins characteristic of J7W!)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.56, -0.50, 0.14))
        fin = bpy.context.active_object
        fin.scale = (0.08, 0.38, 0.24)
        link_part(fin, m_yel, root)
        # Crimson Hinomaru on rear swept wings
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.16, depth=0.036, location=(sx * 0.78, -0.54, 0.018))
        link_part(bpy.context.active_object, m_red, root)

    # Rear pusher-propeller cone & spinning disc at TAIL (-0.88 Y)!
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.14, radius2=0.03, depth=0.22, location=(0, -0.92, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_red, root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.34, depth=0.03, location=(0, -0.96, 0), rotation=(math.radians(90), 0, 0))
    link_part(bpy.context.active_object, m_prop, root)

    # Forward-set cyan cockpit canopy
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.13, location=(0, 0.20, 0.13))
    can = bpy.context.active_object
    can.scale = (0.76, 2.0, 0.72)
    link_part(can, m_can, root)


render_fighter("spitfire", build_spitfire)
render_fighter("bf109", build_bf109)
render_fighter("zero", build_zero)
render_fighter("shinden", build_shinden)
