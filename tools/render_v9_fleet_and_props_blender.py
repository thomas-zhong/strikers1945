"""Render Next-Gen Sci-Fi / Modern Air-Combat 3D Fleet, Wingman Drone, Enemies, Turret & Story Props.

Upgrades ALL non-Boss aircraft and ground/sea vehicles to match v8 Star Trek Boss quality:
  - 6 Playable Fighters (5 banking frames @ 336x384 -> 560x128 4x HD strip + aligned *_emissive.png!)
    Each features sleek beveled stealth/Starfleet composite hull, dark specular glass canopy,
    twin turbofan/plasma intakes, recessed panel seams, glowing plasma afterburners & wingtip nav lights.
  - 3D Hover-Drone `wingman_pod` (replaces 0.6 KB 2D triangle!)
  - 3D `enemy_fighter`, `enemy_bomber`, `enemy_gunboat` (sculpted sci-fi silhouettes + glowing cores/thrusters)
  - 3D `tank_turret` (matches 3D tank_body, replaces 2.9 KB 2D Krita turret!)
  - 3D `prop_white_sub` (sleek arctic missile submarine with glowing conning tower & wake)
  - 3D `prop_overpass_train` (heavily armored rail dreadnought with glowing reactor vents & twin railguns)

Run:
  /usr/bin/blender -b --python tools/render_v9_fleet_and_props_blender.py
"""
import bpy
import math
import os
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

OUT_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "reference", "tmp_v9_fleet")
os.makedirs(OUT_DIR, exist_ok=True)


def setup_unit_scene(ortho_scale, res_x, res_y, samples=28, emissive_prefix=None):
    scene = pbr.setup_cinematic_scene(
        ortho_scale=ortho_scale,
        res_x=res_x,
        res_y=res_y,
        samples=samples,
        use_telephoto=True,
        lens_mm=125.0,
        enable_compositor=True,
        emissive_out_dir=(OUT_DIR if emissive_prefix else None),
        emissive_prefix=(emissive_prefix or "emit_"),
    )
    try:
        scene.view_settings.exposure = -0.72
    except Exception:
        pass
    return scene


def swept_wing(name, side, root_y, tip_y, root_x, span, root_chord, tip_chord, thick, z, mat, sweep_z=0.0):
    """Build a crisp tapered swept delta/stealth wing mesh with bevels."""
    mesh = bpy.data.meshes.new(name + "_m")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    x0 = side * root_x
    x1 = side * (root_x + span)
    r_le = root_y + root_chord * 0.5
    r_te = root_y - root_chord * 0.5
    t_le = tip_y + tip_chord * 0.5
    t_te = tip_y - tip_chord * 0.5
    zt = z + sweep_z
    ht = thick * 0.5
    ht2 = thick * 0.28

    verts = [
        (x0, r_le, z + ht), (x0, r_te, z + ht), (x1, t_te, zt + ht2), (x1, t_le, zt + ht2),
        (x0, r_le, z - ht), (x0, r_te, z - ht), (x1, t_te, zt - ht2), (x1, t_le, zt - ht2),
    ]
    if side < 0:
        faces = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (0, 4, 7, 3), (1, 2, 6, 5),
        ]
    else:
        faces = [
            (0, 1, 2, 3), (4, 7, 6, 5),
            (0, 4, 5, 1), (2, 6, 7, 3),
            (0, 3, 7, 4), (1, 5, 6, 2),
        ]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj.data.materials.append(mat)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = min(0.025, thick * 0.25)
    bev.segments = 2
    return obj


def add_canopy(name, loc, scale, mat_glass, mat_frame):
    """Reflective sculpted jet glass canopy + metallic cockpit frame."""
    pbr.sph_scifi(name + "_frame", (loc[0], loc[1], loc[2] - 0.03), (scale[0] * 1.15, scale[1] * 1.12, scale[2] * 0.65), mat_frame, segs=18, rings=10)
    pbr.sph_scifi(name + "_glass", loc, scale, mat_glass, segs=20, rings=12)


def add_afterburner(name, x, y, z, rad, length, mat_nozzle, mat_flame):
    """Metallic vectoring exhaust nozzle + glowing plasma afterburner plume."""
    pbr.cyl_scifi(name + "_noz", (x, y, z), rad, length * 0.45, mat_nozzle, rot=(math.radians(90), 0, 0), verts=16)
    pbr.sph_scifi(name + "_plume", (x, y - length * 0.65, z), (rad * 0.72, length * 0.62, rad * 0.68), mat_flame, segs=14, rings=10)


def parent_all_to_root(root_name="FighterRoot"):
    root = bpy.data.objects.new(root_name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in list(bpy.context.scene.collection.objects):
        if o.type == "MESH" and o.parent is None:
            o.parent = root
    return root


# =========================================================================
# 1. Six Next-Gen Sci-Fi / Modern Air-Combat Playable Fighters (5 bank frames + Emissive)
# =========================================================================
def build_fighter(fid):
    m_glass = pbr.mat_hull("CanopyGlass", (0.04, 0.14, 0.26), metallic=0.20, roughness=0.06, coat=1.0, bump_strength=0.02)
    m_dark = pbr.mat_hull("JetDark", (0.08, 0.10, 0.13), metallic=0.82, roughness=0.28, panel_scale=4.0)
    m_chrome = pbr.mat_hull("JetChrome", (0.68, 0.74, 0.82), metallic=0.92, roughness=0.16, panel_scale=3.8)
    m_nav_r = pbr.mat_hull("NavRed", (1.0, 0.18, 0.12), emit=6.5)
    m_nav_g = pbr.mat_hull("NavCyan", (0.20, 0.96, 1.0), emit=6.5)

    if fid == "p38":
        # Twin-boom stealth-lightning interceptor (silver-titanium + electric cyan nacelles)
        m_body = pbr.mat_hull("P38Hull", (0.46, 0.54, 0.64), metallic=0.82, roughness=0.24, panel_scale=3.2)
        m_acc = pbr.mat_hull("P38Acc", (0.14, 0.32, 0.58), metallic=0.62, roughness=0.30, panel_scale=3.5)
        m_flame = pbr.mat_hull("P38Flame", (0.32, 0.92, 1.0), emit=9.5)
        # Central pod + sleek nose cone
        pbr.box_scifi("Pod", (0, 0.18, 0.08), (0.38, 1.18, 0.24), m_body, bevel=0.06)
        pbr.sph_scifi("Nose", (0, 0.82, 0.08), (0.16, 0.38, 0.11), m_chrome, segs=18, rings=10)
        add_canopy("Canopy", (0, 0.26, 0.22), (0.13, 0.32, 0.11), m_glass, m_dark)
        # Twin heavy engine booms + twin afterburners
        for s in (-1, 1):
            pbr.box_scifi("Boom", (s * 0.58, -0.16, 0.04), (0.24, 1.72, 0.20), m_body, bevel=0.05)
            pbr.box_scifi("BoomStripe", (s * 0.58, 0.12, 0.15), (0.18, 0.52, 0.04), m_acc, bevel=0.01)
            pbr.box_scifi("BoomGlow", (s * 0.58, -0.10, 0.15), (0.06, 0.44, 0.03), m_flame, bevel=0.0)
            pbr.sph_scifi("IntakeCone", (s * 0.58, 0.72, 0.05), (0.11, 0.20, 0.10), m_dark, segs=14, rings=8)
            add_afterburner(f"Eng_{s}", s * 0.58, -1.04, 0.04, 0.10, 0.42, m_dark, m_flame)
            swept_wing(f"Wing_{s}", s, 0.06, -0.14, 0.14, 1.32, 0.62, 0.24, 0.09, 0.04, m_body)
            pbr.box_scifi("WingTip", (s * 1.44, -0.14, 0.05), (0.08, 0.22, 0.05), m_acc, bevel=0.01)
            pbr.box_scifi("Nav", (s * 1.48, -0.12, 0.06), (0.05, 0.08, 0.04), m_nav_r if s < 0 else m_nav_g, bevel=0.0)
        # Rear stabilizer bridge
        pbr.box_scifi("TailBridge", (0, -0.88, 0.10), (1.28, 0.24, 0.07), m_acc, bevel=0.02)

    elif fid == "p51":
        # Sleek brushed-silver & crimson Starfleet Mustang space-superiority fighter
        m_body = pbr.mat_hull("P51Hull", (0.58, 0.64, 0.72), metallic=0.88, roughness=0.20, panel_scale=3.4)
        m_red = pbr.mat_hull("P51Red", (0.58, 0.09, 0.08), metallic=0.45, roughness=0.28, panel_scale=3.8)
        m_gold = pbr.mat_hull("P51Gold", (0.76, 0.58, 0.18), metallic=0.85, roughness=0.22)
        m_flame = pbr.mat_hull("P51Flame", (0.28, 0.88, 1.0), emit=10.0)
        pbr.box_scifi("Fuselage", (0, 0.06, 0.08), (0.36, 1.68, 0.26), m_body, bevel=0.07)
        pbr.sph_scifi("Nose", (0, 0.96, 0.08), (0.16, 0.42, 0.12), m_red, segs=18, rings=10)
        pbr.torus_scifi("NoseRing", (0, 0.76, 0.08), 0.17, 0.025, m_gold)
        add_canopy("Canopy", (0, 0.12, 0.24), (0.13, 0.36, 0.12), m_glass, m_dark)
        add_afterburner("MainEng", 0, -0.86, 0.06, 0.13, 0.48, m_dark, m_flame)
        for s in (-1, 1):
            swept_wing(f"Wing_{s}", s, 0.18, -0.06, 0.15, 1.32, 0.66, 0.26, 0.09, 0.04, m_body)
            swept_wing(f"Stripe_{s}", s, 0.10, -0.08, 0.68, 0.34, 0.46, 0.32, 0.105, 0.045, m_red)
            swept_wing(f"Tail_{s}", s, -0.72, -0.86, 0.12, 0.50, 0.28, 0.14, 0.06, 0.08, m_red)
            pbr.box_scifi("GunPod", (s * 0.54, 0.36, 0.02), (0.09, 0.48, 0.08), m_dark, bevel=0.02)
            pbr.box_scifi("WingGlow", (s * 0.85, 0.02, 0.10), (0.34, 0.05, 0.03), m_flame, bevel=0.0)
            pbr.box_scifi("Nav", (s * 1.48, -0.04, 0.06), (0.05, 0.09, 0.04), m_nav_r if s < 0 else m_nav_g, bevel=0.0)

    elif fid == "spitfire":
        # Royal emerald-gunmetal elliptical delta-stealth fighter + amber plasma vents
        m_body = pbr.mat_hull("SpitHull", (0.14, 0.28, 0.22), metallic=0.62, roughness=0.30, panel_scale=3.2)
        m_acc = pbr.mat_hull("SpitAcc", (0.58, 0.46, 0.16), metallic=0.72, roughness=0.26, panel_scale=3.5)
        m_flame = pbr.mat_hull("SpitFlame", (1.0, 0.58, 0.16), emit=9.5)
        pbr.box_scifi("Fuselage", (0, 0.04, 0.08), (0.34, 1.72, 0.24), m_body, bevel=0.07)
        pbr.sph_scifi("Nose", (0, 0.96, 0.08), (0.15, 0.40, 0.11), m_acc, segs=18, rings=10)
        add_canopy("Canopy", (0, 0.08, 0.23), (0.12, 0.34, 0.11), m_glass, m_dark)
        add_afterburner("MainEng", 0, -0.88, 0.06, 0.12, 0.48, m_dark, m_flame)
        for s in (-1, 1):
            swept_wing(f"WingIn_{s}", s, 0.18, 0.08, 0.14, 0.72, 0.74, 0.52, 0.09, 0.04, m_body)
            swept_wing(f"WingOut_{s}", s, 0.08, -0.10, 0.82, 0.66, 0.52, 0.22, 0.07, 0.04, m_body)
            swept_wing(f"Tail_{s}", s, -0.74, -0.88, 0.12, 0.48, 0.28, 0.14, 0.06, 0.08, m_body)
            pbr.torus_scifi("Roundel", (s * 0.92, 0.04, 0.095), 0.14, 0.025, m_acc)
            pbr.box_scifi("HeatVent", (s * 0.46, 0.22, 0.095), (0.10, 0.36, 0.03), m_flame, bevel=0.0)
            pbr.box_scifi("Nav", (s * 1.48, -0.08, 0.06), (0.05, 0.08, 0.04), m_nav_r if s < 0 else m_nav_g, bevel=0.0)

    elif fid == "bf109":
        # Angular slate-carbon & yellow-gold tactical interceptor
        m_body = pbr.mat_hull("BfHull", (0.20, 0.24, 0.29), metallic=0.74, roughness=0.28, panel_scale=3.4)
        m_yel = pbr.mat_hull("BfYel", (0.78, 0.62, 0.12), metallic=0.45, roughness=0.30, panel_scale=3.6)
        m_flame = pbr.mat_hull("BfFlame", (0.26, 0.96, 0.58), emit=9.5)
        pbr.box_scifi("Fuselage", (0, 0.06, 0.08), (0.34, 1.70, 0.24), m_body, bevel=0.05)
        pbr.sph_scifi("Nose", (0, 0.98, 0.08), (0.15, 0.42, 0.11), m_yel, segs=18, rings=10)
        add_canopy("Canopy", (0, 0.10, 0.23), (0.12, 0.34, 0.11), m_glass, m_dark)
        add_afterburner("MainEng", 0, -0.86, 0.06, 0.12, 0.46, m_dark, m_flame)
        for s in (-1, 1):
            swept_wing(f"Wing_{s}", s, 0.22, -0.14, 0.14, 1.32, 0.62, 0.24, 0.085, 0.04, m_body)
            pbr.box_scifi("TipYel", (s * 1.28, -0.10, 0.05), (0.26, 0.26, 0.09), m_yel, bevel=0.02)
            swept_wing(f"Tail_{s}", s, -0.72, -0.86, 0.12, 0.48, 0.28, 0.13, 0.06, 0.08, m_body)
            pbr.box_scifi("LaserPod", (s * 0.58, 0.28, 0.02), (0.10, 0.56, 0.08), m_dark, bevel=0.02)
            pbr.box_scifi("LaserGlow", (s * 0.58, 0.52, 0.05), (0.05, 0.14, 0.03), m_flame, bevel=0.0)
            pbr.box_scifi("Nav", (s * 1.46, -0.10, 0.06), (0.05, 0.08, 0.04), m_nav_r if s < 0 else m_nav_g, bevel=0.0)

    elif fid == "zero":
        # Pearl-titanium & crimson rising-sun futuristic interceptor
        m_body = pbr.mat_hull("ZeroHull", (0.56, 0.58, 0.54), metallic=0.72, roughness=0.25, panel_scale=3.4)
        m_crim = pbr.mat_hull("ZeroCrim", (0.64, 0.08, 0.08), metallic=0.38, roughness=0.28)
        m_flame = pbr.mat_hull("ZeroFlame", (1.0, 0.34, 0.14), emit=9.5)
        pbr.box_scifi("Fuselage", (0, 0.06, 0.08), (0.36, 1.66, 0.24), m_body, bevel=0.07)
        pbr.sph_scifi("Cowl", (0, 0.92, 0.08), (0.18, 0.34, 0.13), m_dark, segs=18, rings=10)
        add_canopy("Canopy", (0, 0.14, 0.24), (0.13, 0.36, 0.12), m_glass, m_dark)
        add_afterburner("MainEng", 0, -0.84, 0.06, 0.13, 0.48, m_dark, m_flame)
        for s in (-1, 1):
            swept_wing(f"Wing_{s}", s, 0.24, -0.02, 0.15, 1.34, 0.64, 0.26, 0.09, 0.04, m_body)
            swept_wing(f"Tail_{s}", s, -0.72, -0.86, 0.12, 0.50, 0.28, 0.14, 0.06, 0.08, m_body)
            pbr.cyl_scifi("SunDisc", (s * 0.88, 0.12, 0.092), 0.18, 0.02, m_crim, verts=20, bevel=0.005)
            pbr.box_scifi("IonStrip", (s * 0.48, 0.10, 0.095), (0.07, 0.36, 0.03), m_flame, bevel=0.0)
            pbr.box_scifi("Nav", (s * 1.50, 0.0, 0.06), (0.05, 0.08, 0.04), m_nav_r if s < 0 else m_nav_g, bevel=0.0)

    else:  # shinden
        # Forward-canard futuristic super-fighter (deep cobalt-violet + neon magenta-cyan plasma!)
        m_body = pbr.mat_hull("ShinHull", (0.18, 0.24, 0.36), metallic=0.82, roughness=0.22, panel_scale=3.4)
        m_acc = pbr.mat_hull("ShinAcc", (0.58, 0.12, 0.24), metallic=0.58, roughness=0.26, panel_scale=3.6)
        m_flame = pbr.mat_hull("ShinFlame", (0.72, 0.34, 1.0), emit=10.5)
        pbr.box_scifi("Fuselage", (0, 0.04, 0.08), (0.38, 1.84, 0.24), m_body, bevel=0.06)
        pbr.sph_scifi("NeedleNose", (0, 1.06, 0.08), (0.12, 0.46, 0.09), m_chrome, segs=18, rings=10)
        add_canopy("Canopy", (0, 0.28, 0.23), (0.12, 0.36, 0.11), m_glass, m_dark)
        add_afterburner("PushEngL", -0.14, -0.94, 0.06, 0.10, 0.48, m_dark, m_flame)
        add_afterburner("PushEngR", 0.14, -0.94, 0.06, 0.10, 0.48, m_dark, m_flame)
        for s in (-1, 1):
            # Forward stealth canards
            swept_wing(f"Canard_{s}", s, 0.72, 0.56, 0.11, 0.52, 0.22, 0.10, 0.05, 0.07, m_acc)
            # Swept rear main delta wings + twin vertical fins
            swept_wing(f"Delta_{s}", s, -0.18, -0.68, 0.16, 1.32, 0.78, 0.28, 0.09, 0.04, m_body)
            pbr.box_scifi("VertFin", (s * 0.86, -0.64, 0.18), (0.06, 0.46, 0.24), m_acc, bevel=0.015)
            pbr.box_scifi("PlasmaVein", (s * 0.62, -0.38, 0.095), (0.48, 0.06, 0.03), m_flame, bevel=0.0)
            pbr.box_scifi("Nav", (s * 1.48, -0.66, 0.06), (0.05, 0.09, 0.04), m_nav_r if s < 0 else m_nav_g, bevel=0.0)

    return parent_all_to_root(f"Root_{fid}")


def render_all_fighters():
    bank_angles = [-26.0, -13.0, 0.0, 13.0, 26.0]
    for fid in ["p38", "p51", "spitfire", "bf109", "zero", "shinden"]:
        for bi, deg in enumerate(bank_angles):
            prefix = f"player_{fid}_f{bi}_emit_"
            scene = setup_unit_scene(ortho_scale=3.45, res_x=224, res_y=256, samples=26, emissive_prefix=prefix)
            root = build_fighter(fid)
            root.rotation_euler = (0.0, math.radians(deg), 0.0)
            scene.render.filepath = os.path.join(OUT_DIR, f"player_{fid}_f{bi}.png")
            bpy.ops.render.render(write_still=True)
        print(f"[V9_FLEET] Done fighter {fid}", flush=True)


# =========================================================================
# 2. 3D Hover-Drone Wingman Pod (2 frames -> 80x48 4x HD strip)
# =========================================================================
def render_wingman_pod():
    for fi in range(2):
        scene = setup_unit_scene(ortho_scale=1.9, res_x=160, res_y=192, samples=28)
        m_hull = pbr.mat_hull("DroneHull", (0.58, 0.66, 0.78), metallic=0.86, roughness=0.20, panel_scale=3.5)
        m_dark = pbr.mat_hull("DroneDark", (0.10, 0.13, 0.18), metallic=0.80, roughness=0.30)
        m_core = pbr.mat_hull("DroneCore", (0.28, 0.94, 1.0), emit=8.5 if fi == 0 else 11.5)
        m_flame = pbr.mat_hull("DroneThr", (1.0, 0.62, 0.18), emit=7.5 if fi == 0 else 10.5)

        pbr.sph_scifi("DroneShell", (0, 0.10, 0.08), (0.34, 0.50, 0.16), m_hull, segs=20, rings=12)
        pbr.torus_scifi("DroneRing", (0, 0.08, 0.14), 0.20, 0.032, m_dark)
        pbr.sph_scifi("DroneEye", (0, 0.08, 0.16), (0.13, 0.14, 0.09), m_core, segs=16, rings=10)
        for s in (-1, 1):
            swept_wing(f"DFin_{s}", s, 0.06, -0.22, 0.24, 0.34, 0.38, 0.14, 0.06, 0.06, m_hull)
            pbr.box_scifi("DGun", (s * 0.28, 0.36, 0.06), (0.07, 0.28, 0.06), m_dark, bevel=0.015)
        add_afterburner("DroneEng", 0, -0.38, 0.06, 0.10, 0.36 if fi == 0 else 0.44, m_dark, m_flame)

        scene.render.filepath = os.path.join(OUT_DIR, f"wingman_pod_f{fi}.png")
        bpy.ops.render.render(write_still=True)
    print("[V9_FLEET] Done wingman_pod", flush=True)


# =========================================================================
# 3. Upgraded Sci-Fi Enemy Fleet (Fighter, Bomber, Gunboat) + 3D Tank Turret
# =========================================================================
def render_enemies_and_turret():
    # A. Enemy Fighter (pointing DOWN -Y!)
    scene = setup_unit_scene(ortho_scale=2.7, res_x=224, res_y=224, samples=26)
    m_hull = pbr.mat_hull("EFHull", (0.28, 0.34, 0.30), metallic=0.72, roughness=0.30, panel_scale=3.4)
    m_red = pbr.mat_hull("EFRed", (0.58, 0.10, 0.10), metallic=0.52, roughness=0.32)
    m_dark = pbr.mat_hull("EFDark", (0.08, 0.10, 0.12), metallic=0.80, roughness=0.28)
    m_glow = pbr.mat_hull("EFGlow", (1.0, 0.36, 0.12), emit=8.5)
    pbr.box_scifi("EFFus", (0, -0.05, 0.08), (0.34, 1.38, 0.22), m_hull, bevel=0.06)
    pbr.sph_scifi("EFNose", (0, -0.82, 0.08), (0.14, 0.30, 0.10), m_red, segs=16, rings=10)
    pbr.sph_scifi("EFCockpit", (0, -0.14, 0.20), (0.11, 0.26, 0.09), m_glow, segs=14, rings=8)
    for s in (-1, 1):
        swept_wing(f"EFW_{s}", s, -0.14, 0.10, 0.14, 0.96, 0.56, 0.20, 0.08, 0.04, m_hull)
        pbr.box_scifi("EFTip", (s * 0.98, 0.08, 0.05), (0.18, 0.22, 0.06), m_red, bevel=0.015)
        swept_wing(f"EFTail_{s}", s, 0.54, 0.66, 0.10, 0.38, 0.24, 0.10, 0.05, 0.08, m_hull)
    pbr.sph_scifi("EFThr", (0, 0.72, 0.08), (0.10, 0.22, 0.08), m_glow, segs=12, rings=8)
    scene.render.filepath = os.path.join(OUT_DIR, "enemy_fighter.png")
    bpy.ops.render.render(write_still=True)

    # B. Enemy Heavy Bomber / Gunship (pointing DOWN -Y!)
    scene = setup_unit_scene(ortho_scale=5.2, res_x=432, res_y=336, samples=28)
    m_hull = pbr.mat_hull("EBHull", (0.24, 0.28, 0.32), metallic=0.74, roughness=0.32, panel_scale=2.6)
    m_acc = pbr.mat_hull("EBAcc", (0.48, 0.14, 0.12), metallic=0.52, roughness=0.34, panel_scale=3.0)
    m_dark = pbr.mat_hull("EBDark", (0.08, 0.10, 0.14), metallic=0.82, roughness=0.28)
    m_cyan = pbr.mat_hull("EBCyan", (0.30, 0.90, 1.0), emit=7.5)
    m_amber = pbr.mat_hull("EBAmb", (1.0, 0.52, 0.14), emit=8.5)
    pbr.box_scifi("EBFus", (0, 0.0, 0.18), (0.72, 2.75, 0.42), m_hull, bevel=0.07)
    pbr.sph_scifi("EBNose", (0, -1.45, 0.18), (0.30, 0.42, 0.18), m_dark, segs=18, rings=10)
    pbr.box_scifi("EBBridge", (0, -0.78, 0.42), (0.46, 0.36, 0.16), m_cyan, bevel=0.02)
    pbr.cyl_scifi("EBTurret", (0, 0.24, 0.44), 0.26, 0.16, m_dark, verts=18)
    pbr.torus_scifi("EBCore", (0, 0.24, 0.52), 0.16, 0.025, m_amber)
    for s in (-1, 1):
        swept_wing(f"EBW_{s}", s, -0.18, 0.18, 0.32, 2.02, 1.15, 0.44, 0.16, 0.14, m_hull)
        pbr.box_scifi("EBNacIn", (s * 0.92, -0.20, 0.12), (0.34, 1.05, 0.26), m_dark, bevel=0.04)
        pbr.box_scifi("EBNacOut", (s * 1.68, -0.02, 0.12), (0.28, 0.86, 0.22), m_acc, bevel=0.04)
        pbr.box_scifi("EBNacGlow", (s * 0.92, 0.02, 0.26), (0.10, 0.52, 0.04), m_cyan, bevel=0.0)
        pbr.sph_scifi("EBPlume1", (s * 0.92, 0.46, 0.12), (0.11, 0.26, 0.10), m_amber, segs=12, rings=8)
        pbr.sph_scifi("EBPlume2", (s * 1.68, 0.52, 0.12), (0.09, 0.22, 0.09), m_amber, segs=12, rings=8)
        swept_wing(f"EBTail_{s}", s, 1.04, 1.24, 0.22, 0.86, 0.46, 0.20, 0.09, 0.22, m_acc)
    scene.render.filepath = os.path.join(OUT_DIR, "enemy_bomber.png")
    bpy.ops.render.render(write_still=True)

    # C. Enemy Stealth Missile Corvette / Gunboat
    scene = setup_unit_scene(ortho_scale=3.4, res_x=256, res_y=352, samples=26)
    m_hull = pbr.mat_hull("GBHull", (0.20, 0.25, 0.30), metallic=0.76, roughness=0.30, panel_scale=2.8)
    m_deck = pbr.mat_hull("GBDeck", (0.12, 0.15, 0.19), metallic=0.65, roughness=0.36, panel_scale=3.2)
    m_cyan = pbr.mat_hull("GBCyan", (0.30, 0.90, 1.0), emit=7.0)
    m_amber = pbr.mat_hull("GBAmb", (1.0, 0.58, 0.16), emit=7.5)
    pbr.box_scifi("GBMain", (0, 0.0, 0.16), (0.95, 2.55, 0.32), m_hull, bevel=0.07)
    pbr.sph_scifi("GBBow", (0, -1.35, 0.16), (0.42, 0.48, 0.16), m_hull, segs=16, rings=10)
    pbr.box_scifi("GBBridge", (0, 0.28, 0.42), (0.62, 0.84, 0.30), m_deck, bevel=0.04)
    pbr.box_scifi("GBWin", (0, -0.14, 0.50), (0.46, 0.08, 0.08), m_cyan, bevel=0.0)
    pbr.cyl_scifi("GBTurret", (0, -0.78, 0.38), 0.24, 0.16, m_deck, verts=16)
    pbr.box_scifi("GBBarrel1", (-0.07, -1.10, 0.40), (0.06, 0.46, 0.06), m_hull, bevel=0.01)
    pbr.box_scifi("GBBarrel2", (0.07, -1.10, 0.40), (0.06, 0.46, 0.06), m_hull, bevel=0.01)
    pbr.box_scifi("GBWake", (0, 1.38, 0.14), (0.52, 0.14, 0.06), m_amber, bevel=0.0)
    scene.render.filepath = os.path.join(OUT_DIR, "enemy_gunboat.png")
    bpy.ops.render.render(write_still=True)

    # D. 3D Armored Tank Turret (matches 3D tank_body! Barrel points UP +Y for 0-rad rotation)
    scene = setup_unit_scene(ortho_scale=2.2, res_x=144, res_y=192, samples=28)
    m_tur = pbr.mat_hull("TurHull", (0.22, 0.28, 0.22), metallic=0.68, roughness=0.34, panel_scale=3.4)
    m_dark = pbr.mat_hull("TurDark", (0.10, 0.12, 0.14), metallic=0.84, roughness=0.26)
    m_glow = pbr.mat_hull("TurGlow", (1.0, 0.42, 0.14), emit=6.5)
    pbr.box_scifi("TurBase", (0, -0.06, 0.16), (0.76, 0.84, 0.32), m_tur, bevel=0.06)
    pbr.cyl_scifi("TurHatch", (-0.14, -0.14, 0.34), 0.18, 0.08, m_dark, verts=16)
    pbr.box_scifi("TurOptic", (0.20, 0.16, 0.34), (0.16, 0.14, 0.09), m_glow, bevel=0.01)
    pbr.cyl_scifi("TurBarrel", (0, 0.62, 0.20), 0.075, 0.88, m_dark, rot=(math.radians(90), 0, 0), verts=16)
    pbr.cyl_scifi("TurMuzzle", (0, 1.04, 0.20), 0.105, 0.14, m_tur, rot=(math.radians(90), 0, 0), verts=16)
    scene.render.filepath = os.path.join(OUT_DIR, "tank_turret.png")
    bpy.ops.render.render(write_still=True)
    print("[V9_FLEET] Done enemies & tank_turret", flush=True)


# =========================================================================
# 4. 3D Story Landmarks (`prop_white_sub` & `prop_overpass_train`)
# =========================================================================
def render_story_props():
    # A. Stage 2 Sleek Arctic White Stealth Missile Submarine (`176x464`)
    scene = setup_unit_scene(ortho_scale=6.4, res_x=264, res_y=696, samples=26)
    m_white = pbr.mat_hull("SubWhite", (0.64, 0.70, 0.76), metallic=0.62, roughness=0.26, panel_scale=2.6)
    m_dark = pbr.mat_hull("SubDark", (0.12, 0.16, 0.22), metallic=0.78, roughness=0.30, panel_scale=3.2)
    m_cyan = pbr.mat_hull("SubCyan", (0.28, 0.92, 1.0), emit=7.5)
    m_amber = pbr.mat_hull("SubAmb", (1.0, 0.64, 0.18), emit=6.0)
    pbr.sph_scifi("SubHull", (0, 0.0, 0.20), (0.68, 2.85, 0.30), m_white, segs=26, rings=14)
    pbr.box_scifi("SubDeck", (0, -0.10, 0.42), (0.72, 3.60, 0.12), m_dark, bevel=0.04)
    pbr.box_scifi("SubSail", (0, -0.45, 0.68), (0.34, 1.05, 0.42), m_white, bevel=0.05)
    pbr.box_scifi("SubBridge", (0, -0.92, 0.78), (0.26, 0.12, 0.10), m_cyan, bevel=0.0)
    # 6 vertical launch silos glowing subtly
    for si in range(6):
        sy = 0.28 + si * 0.34
        for sx in (-0.18, 0.18):
            pbr.cyl_scifi("Silo", (sx, sy, 0.49), 0.10, 0.04, m_white, verts=14)
            pbr.sph_scifi("SiloDot", (sx, sy, 0.52), (0.04, 0.04, 0.02), m_amber, segs=10, rings=6)
    for s in (-1, 1):
        swept_wing(f"DivePlane_{s}", s, -0.40, -0.52, 0.16, 0.48, 0.32, 0.16, 0.06, 0.62, m_dark)
        swept_wing(f"SternFin_{s}", s, 2.25, 2.48, 0.12, 0.52, 0.38, 0.18, 0.06, 0.22, m_dark)
    scene.render.filepath = os.path.join(OUT_DIR, "prop_white_sub.png")
    bpy.ops.render.render(write_still=True)

    # B. Stage 3 Heavily Armored Sci-Fi Overpass Siege Train (`480x224`)
    scene = setup_unit_scene(ortho_scale=6.4, res_x=640, res_y=300, samples=26)
    m_arm = pbr.mat_hull("TrainArm", (0.22, 0.25, 0.28), metallic=0.76, roughness=0.30, panel_scale=2.6)
    m_red = pbr.mat_hull("TrainRed", (0.50, 0.12, 0.10), metallic=0.52, roughness=0.34, panel_scale=3.0)
    m_dark = pbr.mat_hull("TrainDark", (0.08, 0.10, 0.13), metallic=0.84, roughness=0.28)
    m_amber = pbr.mat_hull("TrainAmb", (1.0, 0.58, 0.16), emit=7.5)
    m_cyan = pbr.mat_hull("TrainCyan", (0.30, 0.90, 1.0), emit=7.0)
    # 3 coupled armored rail cars moving horizontally across overpass
    for ci, cx in enumerate((-1.95, 0.0, 1.95)):
        pbr.box_scifi(f"Car_{ci}", (cx, 0.0, 0.28), (1.72, 1.08, 0.48), m_arm, bevel=0.05)
        pbr.box_scifi(f"CarTop_{ci}", (cx, 0.0, 0.56), (1.36, 0.78, 0.14), m_red if ci == 1 else m_dark, bevel=0.03)
        pbr.cyl_scifi(f"CarTur_{ci}", (cx, 0.0, 0.68), 0.28, 0.16, m_dark, verts=16)
        pbr.box_scifi(f"CarGlow_{ci}", (cx, -0.42, 0.52), (1.10, 0.07, 0.05), m_amber if ci != 1 else m_cyan, bevel=0.0)
        pbr.box_scifi(f"CarGlow2_{ci}", (cx, 0.42, 0.52), (1.10, 0.07, 0.05), m_amber if ci != 1 else m_cyan, bevel=0.0)
    # Couplers
    pbr.box_scifi("Coup1", (-0.98, 0.0, 0.24), (0.32, 0.42, 0.18), m_dark, bevel=0.02)
    pbr.box_scifi("Coup2", (0.98, 0.0, 0.24), (0.32, 0.42, 0.18), m_dark, bevel=0.02)
    scene.render.filepath = os.path.join(OUT_DIR, "prop_overpass_train.png")
    bpy.ops.render.render(write_still=True)
    print("[V9_FLEET] Done story props", flush=True)


def main():
    render_all_fighters()
    render_wingman_pod()
    render_enemies_and_turret()
    render_story_props()


if __name__ == "__main__":
    main()
