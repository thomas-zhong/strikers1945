import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_all8_bosses"
os.makedirs(OUT_DIR, exist_ok=True)


def setup_scene(ortho_scale=6.0, res_x=320, res_y=280):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.35

    world = bpy.data.worlds.new("BossWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.12, 0.16, 0.22, 1.0)
        bg.inputs[1].default_value = 0.72

    cam_data = bpy.data.cameras.new("BossOrtho")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new("BossOrtho", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (0.0, 0.0, 14.0)
    scene.camera = cam_obj

    key_data = bpy.data.lights.new("TopLeftKey", type="SUN")
    key_data.energy = 3.2
    key_data.color = (1.0, 0.96, 0.88)
    key_obj = bpy.data.objects.new("TopLeftKey", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.rotation_euler = Vector((0.62, -0.48, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()

    fill_data = bpy.data.lights.new("CoolFill", type="SUN")
    fill_data.energy = 0.85
    fill_data.color = (0.65, 0.80, 1.0)
    fill_obj = bpy.data.objects.new("CoolFill", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.rotation_euler = Vector((-0.5, 0.4, -1.0)).normalized().to_track_quat("-Z", "Y").to_euler()
    return scene


def mat(name, col, metallic=0.40, roughness=0.40, emit=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emit > 0.0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def box(loc, scale, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    o.data.materials.append(m)
    return o


def cyl(loc, r, d, m, rot=(0, 0, 0), verts=14):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(m)
    return o


def sph(loc, scale, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    o.data.materials.append(m)
    return o


def render_model(fname, build_fn, ortho_scale=6.0, res_x=320, res_y=280):
    scene = setup_scene(ortho_scale, res_x, res_y)
    build_fn()
    p = os.path.join(OUT_DIR, f"{fname}.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {fname} -> {p}")


# ==============================================================================
# BOSS 1 (Stage 1-1): Ultra-Wide Twin-Hull Flying Boat -> Twin-Winged Sky Mecha
# ==============================================================================
def boss1_form1():
    m_oli = mat("Oli", (0.24, 0.36, 0.20), 0.30, 0.45)
    m_lit = mat("Lit", (0.36, 0.50, 0.28), 0.35, 0.40)
    m_drk = mat("Drk", (0.12, 0.17, 0.14), 0.45, 0.42)
    m_yel = mat("Yel", (0.94, 0.72, 0.14), 0.25, 0.35)
    m_red = mat("Red", (0.86, 0.16, 0.14), 0.25, 0.35)
    m_prp = mat("Prp", (0.72, 0.78, 0.84), 0.40, 0.35)
    # Huge straight wing spanning 6.4 units (~87% W!)
    box((0, 0.45, 0.0), (6.4, 1.05, 0.24), m_oli)
    box((0, 0.52, 0.14), (6.1, 0.34, 0.08), m_lit)
    # Twin long flying-boat hulls pointing DOWN (-Y = facing player!)
    for sx in (-1.35, 1.35):
        box((sx, -0.15, 0.10), (0.68, 3.00, 0.42), m_oli)
        box((sx, -1.60, 0.06), (0.48, 0.48, 0.34), m_lit)
        box((sx, 0.25, 0.34), (0.34, 0.90, 0.22), m_drk)  # cockpit glass/turret
        box((sx, -0.80, 0.32), (0.42, 0.42, 0.18), m_yel)
    # Connecting horizontal rear tailplane across twin hulls
    box((0, 1.35, 0.16), (3.4, 0.48, 0.16), m_lit)
    box((0, 0.45, 0.26), (1.45, 0.65, 0.24), m_drk)
    cyl((0, 0.45, 0.42), 0.34, 0.16, m_yel)
    # 8 propeller nacelles across leading edge (facing -Y)
    for ex in (-2.75, -2.15, -0.70, -0.25, 0.25, 0.70, 2.15, 2.75):
        box((ex, -0.15, 0.08), (0.28, 0.62, 0.26), m_drk)
        box((ex, -0.48, 0.08), (0.42, 0.08, 0.08), m_prp)
    for sx in (-2.95, 2.95):
        box((sx, 0.45, 0.14), (0.42, 0.85, 0.12), m_red)


def boss1_form2():
    # Iconic Twin-Winged Battle Sky Mecha (striker2.mp4 #041-#056)
    m_oli = mat("Oli", (0.26, 0.38, 0.22), 0.42, 0.36)
    m_crm = mat("Crm", (0.86, 0.20, 0.16), 0.38, 0.34)
    m_stl = mat("Stl", (0.48, 0.56, 0.62), 0.60, 0.30)
    m_drk = mat("Drk", (0.14, 0.16, 0.20), 0.50, 0.40)
    m_cor = mat("Cor", (1.00, 0.68, 0.14), 0.20, 0.20, emit=2.2)
    # Central armored torso & head
    box((0, 0.10, 0.20), (1.35, 1.55, 0.62), m_oli)
    box((0, 0.65, 0.45), (0.86, 0.72, 0.35), m_crm)
    cyl((0, 0.05, 0.56), 0.44, 0.16, m_cor)
    # Swept battle wings + twin shoulder thruster pods
    for sx in (-1, 1):
        box((sx * 1.45, 0.25, 0.15), (1.55, 0.92, 0.36), m_oli, (0, 0, sx * -0.28))
        box((sx * 2.25, 0.45, 0.18), (0.95, 0.65, 0.24), m_crm, (0, 0, sx * -0.35))
        box((sx * 1.15, -0.78, 0.22), (0.58, 1.15, 0.38), m_stl, (0, 0, sx * 0.18))
        cyl((sx * 1.35, -1.35, 0.22), 0.16, 0.48, m_drk, (math.radians(90), 0, 0))
        box((sx * 0.55, -1.25, 0.10), (0.45, 0.95, 0.32), m_drk)


# ==============================================================================
# BOSS 2 (Stage 1-2): Vertical Full-Deck Icebreaker Carrier -> Amphibious Mech
# ==============================================================================
def boss2_form1():
    # Vertical super-carrier (striker2.mp4 #100-#114)
    m_nav = mat("Nav", (0.28, 0.38, 0.50), 0.48, 0.38)
    m_dck = mat("Dck", (0.42, 0.48, 0.56), 0.35, 0.44)
    m_ice = mat("Ice", (0.76, 0.88, 0.96), 0.25, 0.34)
    m_drk = mat("Drk", (0.12, 0.16, 0.22), 0.50, 0.42)
    m_yel = mat("Yel", (0.96, 0.78, 0.18), 0.20, 0.35)
    # Long vertical carrier hull (X=2.6, Y=5.8)
    box((0, 0.0, 0.0), (2.45, 5.60, 0.55), m_nav)
    box((0, -2.80, 0.0), (1.75, 0.70, 0.48), m_ice)  # reinforced icebreaker bow!
    box((0, 0.10, 0.30), (2.05, 4.90, 0.10), m_dck)
    # White/yellow runway center line stripes
    for y in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        box((0, y, 0.37), (0.18, 0.42, 0.04), m_ice)
    # Side catapult sponsons & island superstructure
    box((1.05, 0.20, 0.55), (0.58, 1.85, 0.52), m_nav)
    box((1.05, 0.40, 0.85), (0.42, 0.82, 0.28), m_ice)
    for sx in (-1.30, 1.30):
        box((sx, -1.05, 0.22), (0.55, 1.15, 0.26), m_drk)
        box((sx, 1.15, 0.22), (0.55, 1.15, 0.26), m_drk)
    # Heavy twin-barrel naval turrets fore & aft
    for ty in (-1.85, 1.75):
        cyl((0, ty, 0.48), 0.46, 0.24, m_drk)
        box((-0.14, ty - 0.52, 0.48), (0.12, 0.70, 0.12), m_yel)
        box((0.14, ty - 0.52, 0.48), (0.12, 0.70, 0.12), m_yel)


def boss2_form2():
    m_nav = mat("Nav", (0.28, 0.40, 0.54), 0.52, 0.34)
    m_ice = mat("Ice", (0.78, 0.90, 0.98), 0.30, 0.32)
    m_drk = mat("Drk", (0.12, 0.16, 0.22), 0.55, 0.38)
    m_cor = mat("Cor", (0.28, 0.88, 1.00), 0.20, 0.20, emit=2.4)
    m_red = mat("Red", (0.90, 0.20, 0.24), 0.25, 0.35)
    box((0, 0.15, 0.25), (2.25, 1.95, 0.68), m_nav)
    box((0, 0.65, 0.56), (1.35, 0.85, 0.34), m_ice)
    cyl((0, -0.05, 0.64), 0.52, 0.18, m_cor)
    for sx in (-1, 1):
        box((sx * 1.65, 0.15, 0.30), (1.05, 1.75, 0.52), m_ice)
        box((sx * 1.65, -0.95, 0.28), (0.68, 0.85, 0.38), m_drk)
        for bx in (-0.18, 0.18):
            box((sx * 1.65 + bx, -1.55, 0.28), (0.14, 0.72, 0.14), m_red)
        box((sx * 0.72, -1.25, 0.12), (0.62, 0.85, 0.35), m_drk)


# ==============================================================================
# BOSS 3 (Stage 1-3): Vertical Multi-Car Armored Train -> Gold Spider Rail-Mech
# ==============================================================================
def boss3_form1():
    # Vertical 3-car Armored Rail Battleship (striker2.mp4 #156-#165)
    m_tan = mat("Tan", (0.66, 0.52, 0.28), 0.38, 0.42)
    m_stl = mat("Stl", (0.38, 0.42, 0.46), 0.55, 0.36)
    m_drk = mat("Drk", (0.14, 0.14, 0.16), 0.50, 0.44)
    m_gld = mat("Gld", (0.94, 0.76, 0.22), 0.50, 0.30)
    # 3 coupled armored railcars along Y
    for cy_pos, l_car in [(-1.85, 1.55), (0.0, 1.95), (1.85, 1.55)]:
        box((0, cy_pos, 0.12), (2.20, l_car, 0.54), m_tan)
        box((0, cy_pos, 0.42), (1.72, l_car * 0.82, 0.16), m_stl)
        for sx in (-1.18, 1.18):
            box((sx, cy_pos, 0.02), (0.28, l_car * 0.90, 0.24), m_drk)
    # Heavy coupling joints
    box((0, -0.98, 0.15), (1.10, 0.35, 0.28), m_drk)
    box((0, 0.98, 0.15), (1.10, 0.35, 0.28), m_drk)
    # Massive central railway siege cannon pointing down (-Y)
    cyl((0, 0.15, 0.62), 0.64, 0.34, m_gld)
    box((-0.20, -0.90, 0.64), (0.22, 1.75, 0.22), m_drk)
    box((0.20, -0.90, 0.64), (0.22, 1.75, 0.22), m_drk)
    # Front plow cowcatcher
    box((0, -2.75, 0.06), (2.15, 0.35, 0.34), m_gld)


def boss3_form2():
    # Iconic Gold & Iron 4-Legged Mechanical Spider Rail-Mech (striker2.mp4 #166-#182!)
    m_gld = mat("Gld", (0.94, 0.72, 0.18), 0.58, 0.30)
    m_brz = mat("Brz", (0.58, 0.42, 0.18), 0.48, 0.38)
    m_drk = mat("Drk", (0.14, 0.15, 0.18), 0.55, 0.40)
    m_cor = mat("Cor", (1.00, 0.36, 0.14), 0.20, 0.20, emit=2.4)
    # Armored octagonal gold carapace
    cyl((0, 0.10, 0.35), 1.35, 0.62, m_gld, verts=8)
    cyl((0, 0.10, 0.70), 0.62, 0.22, m_drk, verts=8)
    cyl((0, 0.0, 0.84), 0.38, 0.14, m_cor)
    # 4 splayed heavy spider legs with armored gold knee pads
    for sx in (-1, 1):
        for sy in (-1, 1):
            ang = sx * sy * 0.55
            box((sx * 1.45, sy * 0.85, 0.22), (1.35, 0.48, 0.38), m_drk, (0, 0, ang))
            box((sx * 2.15, sy * 1.25, 0.16), (0.72, 0.62, 0.34), m_gld)
            box((sx * 1.20, sy * 0.65, 0.42), (0.55, 0.45, 0.20), m_brz)
    # Forward twin heavy blasters
    for sx in (-0.55, 0.55):
        box((sx, -1.25, 0.36), (0.28, 0.95, 0.26), m_drk)


# ==============================================================================
# BOSS 4 (Stage 1-4): Long Twin-Tread Land Cruiser -> Heavy Ground Combat Mech
# ==============================================================================
def boss4_form1():
    # Colossal vertical twin-tread Land Cruiser (striker2.mp4 #220-#237!)
    m_oli = mat("Oli", (0.34, 0.40, 0.26), 0.32, 0.46)
    m_snd = mat("Snd", (0.64, 0.54, 0.36), 0.28, 0.48)
    m_drk = mat("Drk", (0.14, 0.15, 0.14), 0.45, 0.50)
    m_red = mat("Red", (0.86, 0.22, 0.16), 0.25, 0.36)
    # Giant twin caterpillar tracks running full length
    for sx in (-1.28, 1.28):
        box((sx, 0.0, 0.06), (0.72, 5.45, 0.44), m_drk)
        for ty in (-2.2, -1.4, -0.6, 0.2, 1.0, 1.8):
            box((sx, ty, 0.30), (0.66, 0.18, 0.08), m_snd)
    # Massive layered olive/sand armored superstructure
    box((0, 0.05, 0.24), (2.20, 4.95, 0.56), m_oli)
    box((0, 0.55, 0.58), (1.75, 2.75, 0.38), m_snd)
    # Fore triple siege cannon + aft twin turret
    cyl((0, -1.45, 0.62), 0.62, 0.28, m_oli)
    for bx in (-0.26, 0.0, 0.26):
        box((bx, -2.35, 0.64), (0.14, 1.25, 0.14), m_drk)
    cyl((0, 1.15, 0.84), 0.52, 0.28, m_red)
    box((-0.18, 0.35, 0.86), (0.16, 0.95, 0.16), m_drk)
    box((0.18, 0.35, 0.86), (0.16, 0.95, 0.16), m_drk)


def boss4_form2():
    # Unarmored Heavy Ground Combat Mech (replaces mismatched helicopter!)
    m_snd = mat("Snd", (0.72, 0.62, 0.38), 0.38, 0.40)
    m_oli = mat("Oli", (0.30, 0.38, 0.24), 0.42, 0.40)
    m_drk = mat("Drk", (0.15, 0.16, 0.16), 0.55, 0.40)
    m_cor = mat("Cor", (1.00, 0.72, 0.16), 0.20, 0.20, emit=2.4)
    box((0, 0.20, 0.30), (2.10, 2.05, 0.72), m_snd)
    box((0, 0.80, 0.68), (1.20, 0.85, 0.36), m_oli)
    cyl((0, -0.05, 0.72), 0.48, 0.18, m_cor)
    for sx in (-1, 1):
        box((sx * 1.65, 0.15, 0.34), (1.05, 1.75, 0.56), m_oli)
        box((sx * 1.65, -0.95, 0.34), (0.82, 0.95, 0.42), m_drk)
        for bx in (-0.22, 0.0, 0.22):
            box((sx * 1.65 + bx, -1.65, 0.34), (0.14, 0.85, 0.14), m_snd)
        box((sx * 0.75, -1.25, 0.14), (0.68, 0.85, 0.36), m_drk)


# ==============================================================================
# BOSS 5 (Stage 1-5): Desert Missile-Silo Fortress -> Gold/Bronze Twin-Arm Mech
# ==============================================================================
def boss5_form1():
    m_och = mat("Och", (0.68, 0.52, 0.30), 0.32, 0.45)
    m_stl = mat("Stl", (0.42, 0.46, 0.50), 0.55, 0.36)
    m_drk = mat("Drk", (0.16, 0.15, 0.14), 0.48, 0.45)
    m_red = mat("Red", (0.90, 0.24, 0.14), 0.25, 0.32)
    box((0, 0.0, 0.15), (4.60, 2.85, 0.56), m_och)
    box((0, 0.25, 0.46), (2.40, 2.15, 0.36), m_stl)
    # Twin missile launch silos left & right
    for sx in (-1.65, 1.65):
        cyl((sx, 0.0, 0.52), 0.72, 0.48, m_drk)
        cyl((sx, 0.0, 0.78), 0.42, 0.16, m_red)
    for sx in (-0.75, 0.75):
        box((sx, -1.55, 0.36), (0.34, 0.95, 0.28), m_drk)


def boss5_form2():
    m_gld = mat("Gld", (0.92, 0.68, 0.20), 0.58, 0.30)
    m_brz = mat("Brz", (0.56, 0.36, 0.18), 0.45, 0.38)
    m_drk = mat("Drk", (0.16, 0.14, 0.14), 0.55, 0.40)
    m_cor = mat("Cor", (1.00, 0.42, 0.14), 0.20, 0.20, emit=2.4)
    box((0, 0.25, 0.32), (2.25, 2.00, 0.70), m_gld)
    cyl((0, 0.05, 0.72), 0.52, 0.18, m_cor)
    for sx in (-1, 1):
        box((sx * 1.75, 0.05, 0.36), (1.10, 2.20, 0.54), m_brz)
        box((sx * 1.85, -1.35, 0.36), (0.85, 0.95, 0.42), m_gld)
        box((sx * 1.85, -1.95, 0.36), (0.30, 0.75, 0.26), m_drk)


# ==============================================================================
# BOSS 6 (Stage 1-6): Giant Twin-Hull Hydrofoil Gunship -> 6-Wing Star-Core Mech
# ==============================================================================
def boss6_form1():
    m_tea = mat("Tea", (0.20, 0.42, 0.40), 0.46, 0.38)
    m_slv = mat("Slv", (0.68, 0.76, 0.80), 0.58, 0.30)
    m_drk = mat("Drk", (0.12, 0.16, 0.18), 0.50, 0.40)
    m_cyn = mat("Cyn", (0.24, 0.88, 0.96), 0.25, 0.25, emit=1.6)
    # Twin long catamaran hydrofoil hulls
    for sx in (-1.25, 1.25):
        box((sx, 0.0, 0.15), (0.95, 4.70, 0.52), m_tea)
        box((sx, -2.40, 0.12), (0.65, 0.65, 0.40), m_slv)
    # Central bridge deck + twin hydrofoil cross-wings
    box((0, 0.20, 0.36), (3.40, 1.65, 0.44), m_slv)
    cyl((0, 0.20, 0.64), 0.58, 0.24, m_cyn)
    for sx in (-1.25, 1.25):
        cyl((sx, -0.95, 0.48), 0.38, 0.20, m_drk)
        box((sx, -1.55, 0.48), (0.18, 0.85, 0.18), m_slv)


def boss6_form2():
    # Rotating 6-Winged Star-Core Hydro Mech (striker2.mp4 #362-#368!)
    m_slv = mat("Slv", (0.72, 0.80, 0.86), 0.62, 0.28)
    m_tea = mat("Tea", (0.18, 0.44, 0.44), 0.48, 0.36)
    m_drk = mat("Drk", (0.12, 0.16, 0.20), 0.55, 0.40)
    m_cor = mat("Cor", (0.24, 0.92, 1.00), 0.20, 0.20, emit=2.6)
    cyl((0, 0.0, 0.40), 1.15, 0.62, m_tea, verts=12)
    cyl((0, 0.0, 0.76), 0.56, 0.20, m_cor)
    for k in range(6):
        ang = k * math.pi / 3.0
        px, py = math.cos(ang) * 1.75, math.sin(ang) * 1.75
        box((px, py, 0.28), (1.45, 0.54, 0.32), m_slv, (0, 0, ang))
        box((math.cos(ang) * 2.25, math.sin(ang) * 2.25, 0.32), (0.45, 0.38, 0.24), m_drk, (0, 0, ang))


# ==============================================================================
# BOSS 7 (Stage 1-7): Subterranean Dark Spider Mech -> White Heavy Hangar Mech
# ==============================================================================
def boss7_form1():
    m_gun = mat("Gun", (0.24, 0.26, 0.32), 0.62, 0.34)
    m_stl = mat("Stl", (0.48, 0.52, 0.58), 0.58, 0.34)
    m_red = mat("Red", (0.96, 0.18, 0.20), 0.22, 0.25, emit=1.8)
    cyl((0, 0.10, 0.38), 1.35, 0.68, m_gun, verts=8)
    cyl((0, 0.10, 0.76), 0.55, 0.20, m_red)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ang = sx * sy * 0.52
            box((sx * 1.55, sy * 0.90, 0.24), (1.55, 0.52, 0.40), m_gun, (0, 0, ang))
            box((sx * 2.25, sy * 1.30, 0.20), (0.78, 0.68, 0.36), m_stl)
            box((sx * 2.25, sy * 1.30, 0.42), (0.28, 0.28, 0.12), m_red)


def boss7_form2():
    # Iconic White & Gold Heavy Armored Hangar Mech (striker2.mp4 #422-#434!)
    m_wht = mat("Wht", (0.86, 0.90, 0.94), 0.42, 0.32)
    m_gld = mat("Gld", (0.94, 0.74, 0.18), 0.55, 0.28)
    m_drk = mat("Drk", (0.16, 0.18, 0.24), 0.55, 0.38)
    m_cor = mat("Cor", (1.00, 0.24, 0.32), 0.20, 0.20, emit=2.6)
    box((0, 0.20, 0.34), (2.25, 2.15, 0.74), m_wht)
    box((0, 0.78, 0.74), (1.35, 0.88, 0.36), m_gld)
    cyl((0, -0.05, 0.76), 0.52, 0.20, m_cor)
    for sx in (-1, 1):
        box((sx * 1.75, 0.15, 0.38), (1.15, 1.95, 0.58), m_wht)
        box((sx * 1.85, 0.35, 0.70), (0.88, 0.72, 0.22), m_gld)
        box((sx * 1.75, -1.25, 0.34), (0.62, 1.05, 0.40), m_drk)


# ==============================================================================
# BOSS 8 (Stage 1-8): Cross-Wing Space Core -> Multi-Petal Alien Crystal Core
# ==============================================================================
def boss8_form1():
    # Cross-Winged Silver-Gold Space Core (striker2.mp4 #458-#473!)
    m_wht = mat("Wht", (0.84, 0.88, 0.96), 0.52, 0.28)
    m_gld = mat("Gld", (0.96, 0.74, 0.16), 0.60, 0.28)
    m_vio = mat("Vio", (0.48, 0.24, 0.86), 0.45, 0.32)
    m_cor = mat("Cor", (0.34, 0.94, 1.00), 0.20, 0.18, emit=2.8)
    cyl((0, 0.0, 0.42), 1.05, 0.68, m_wht, verts=12)
    cyl((0, 0.0, 0.82), 0.54, 0.20, m_cor)
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        px, py = math.cos(ang) * 1.80, math.sin(ang) * 1.80
        box((px, py, 0.30), (1.85, 0.72, 0.38), m_wht, (0, 0, ang))
        box((math.cos(ang) * 2.20, math.sin(ang) * 2.20, 0.48), (0.68, 0.46, 0.24), m_gld, (0, 0, ang))
        box((math.cos(ang) * 1.25, math.sin(ang) * 1.25, 0.46), (0.55, 0.42, 0.22), m_vio, (0, 0, ang))


def boss8_form2():
    # Final Alien Mechanical Multi-Petal Crimson Crystal Core (striker2.mp4 #476-#494!)
    m_crm = mat("Crm", (0.86, 0.16, 0.24), 0.42, 0.32)
    m_gld = mat("Gld", (0.98, 0.76, 0.22), 0.56, 0.28)
    m_drk = mat("Drk", (0.22, 0.10, 0.24), 0.50, 0.36)
    m_cor = mat("Cor", (1.00, 0.92, 0.48), 0.15, 0.15, emit=3.4)
    sph((0, 0.10, 0.42), (1.15, 1.15, 0.70), m_crm)
    sph((0, 0.05, 0.88), (0.58, 0.58, 0.35), m_cor)
    # 8 blooming mechanical alien petals + twin lower pincer claws
    for k in range(8):
        ang = k * math.pi / 4.0
        px, py = math.cos(ang) * 1.78, math.sin(ang) * 1.78 + 0.10
        box((px, py, 0.26), (1.35, 0.62, 0.34), m_drk, (0, 0, ang))
        box((math.cos(ang) * 2.15, math.sin(ang) * 2.15 + 0.10, 0.40), (0.62, 0.44, 0.22), m_gld, (0, 0, ang))
    for sx in (-1, 1):
        box((sx * 1.25, -1.65, 0.36), (0.58, 1.45, 0.36), m_crm, (0, 0, sx * -0.35))
        box((sx * 0.92, -2.35, 0.38), (0.34, 0.68, 0.26), m_gld, (0, 0, sx * 0.40))


# Render all 16 authentic striker2.mp4 Boss forms!
render_model("boss1_form1", boss1_form1, ortho_scale=6.9, res_x=384, res_y=220)
render_model("boss1_form2", boss1_form2, ortho_scale=5.8, res_x=320, res_y=240)
render_model("boss2_form1", boss2_form1, ortho_scale=6.6, res_x=240, res_y=360)
render_model("boss2_form2", boss2_form2, ortho_scale=5.6, res_x=300, res_y=240)
render_model("boss3_form1", boss3_form1, ortho_scale=6.6, res_x=220, res_y=360)
render_model("boss3_form2", boss3_form2, ortho_scale=5.8, res_x=310, res_y=240)
render_model("boss4_form1", boss4_form1, ortho_scale=6.4, res_x=250, res_y=350)
render_model("boss4_form2", boss4_form2, ortho_scale=5.6, res_x=300, res_y=240)
render_model("boss5_form1", boss5_form1, ortho_scale=5.8, res_x=310, res_y=240)
render_model("boss5_form2", boss5_form2, ortho_scale=5.6, res_x=300, res_y=240)
render_model("boss6_form1", boss6_form1, ortho_scale=6.2, res_x=270, res_y=320)
render_model("boss6_form2", boss6_form2, ortho_scale=5.8, res_x=300, res_y=260)
render_model("boss7_form1", boss7_form1, ortho_scale=5.8, res_x=310, res_y=250)
render_model("boss7_form2", boss7_form2, ortho_scale=5.8, res_x=310, res_y=240)
render_model("boss8_form1", boss8_form1, ortho_scale=5.8, res_x=310, res_y=270)
render_model("boss8_form2", boss8_form2, ortho_scale=6.2, res_x=330, res_y=290)
print("ALL 16 striker2.mp4 Boss forms rendered cleanly!")
