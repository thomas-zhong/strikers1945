"""Cinematic Star Trek–style Hard-Surface Sci-Fi Bosses (all 16 forms), 3D Tank,
3D Seamless Sci-Fi Backdrops (Stage 7 Hangar & Stage 8 Orbital Shipyard), and 3D Chrome Title Logo.

Usage:
  blender --background --python tools/render_scifi_bosses_blender.py -- --only boss1_form1,boss1_form2,boss8_form1,boss8_form2,bg_stage8_space
  blender --background --python tools/render_scifi_bosses_blender.py  (renders ALL jobs)
"""
import bpy
import glob
import math
import os
import shutil
import sys

TOOLS_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/tools"
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from blender_scifi_pbr import (
    setup_cinematic_scene,
    mat_hull,
    mat_glass,
    box_scifi,
    cyl_scifi,
    sph_scifi,
    torus_scifi,
    add_window_strip,
    add_warp_nacelle,
    add_deflector_core,
    add_greeble_deck,
)

OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_scifi_v8"
os.makedirs(OUT_DIR, exist_ok=True)


def _palette_common():
    # Deep rich IMAX sci-fi metal tones (paired with AgX High Contrast + raking key light!)
    return {
        "titanium":   mat_hull("Titanium",  (0.46, 0.52, 0.60), metallic=0.82, roughness=0.26, panel_scale=2.4, panel_contrast=0.14, ao_darkness=0.58),
        "pearl":      mat_hull("PearlHull", (0.64, 0.68, 0.74), metallic=0.66, roughness=0.24, panel_scale=2.6, panel_contrast=0.12, ao_darkness=0.54),
        "gunmetal":   mat_hull("Gunmetal",  (0.14, 0.17, 0.22), metallic=0.86, roughness=0.30, panel_scale=2.8, panel_contrast=0.16, ao_darkness=0.62),
        "dark":       mat_hull("DarkFrame", (0.06, 0.08, 0.11), metallic=0.78, roughness=0.38, panel_scale=3.2, panel_contrast=0.10, ao_darkness=0.65),
        "olive":      mat_hull("MilOlive",  (0.18, 0.27, 0.19), metallic=0.58, roughness=0.36, panel_scale=2.4, panel_contrast=0.14, ao_darkness=0.60),
        "olive_lit":  mat_hull("OliveLit",  (0.28, 0.37, 0.26), metallic=0.64, roughness=0.30, panel_scale=2.4, panel_contrast=0.14, ao_darkness=0.58),
        "crimson":    mat_hull("Crimson",   (0.56, 0.07, 0.10), metallic=0.68, roughness=0.24, panel_scale=2.6, panel_contrast=0.14, ao_darkness=0.58),
        "gold":       mat_hull("StarGold",  (0.76, 0.54, 0.14), metallic=0.88, roughness=0.22, panel_scale=2.8, panel_contrast=0.12, ao_darkness=0.54),
        "desert":     mat_hull("DesertArm", (0.44, 0.34, 0.20), metallic=0.50, roughness=0.40, panel_scale=2.4, panel_contrast=0.14, ao_darkness=0.60),
        "navy":       mat_hull("NavyHull",  (0.14, 0.22, 0.34), metallic=0.68, roughness=0.30, panel_scale=2.6, panel_contrast=0.14, ao_darkness=0.58),
        "glass":      mat_glass("BridgeGlass", (0.08, 0.48, 0.88)),
        "warp_cyan":  mat_hull("WarpCyan",  (0.16, 0.86, 1.00), emit=6.5, emit_col=(0.14, 0.84, 1.00)),
        "core_amber": mat_hull("CoreAmber", (1.00, 0.68, 0.16), emit=7.0, emit_col=(1.00, 0.64, 0.12)),
        "core_red":   mat_hull("CoreRed",   (1.00, 0.18, 0.26), emit=6.5, emit_col=(1.00, 0.15, 0.24)),
        "core_vio":   mat_hull("CoreVio",   (0.64, 0.28, 1.00), emit=6.0, emit_col=(0.60, 0.24, 1.00)),
        "win_warm":   mat_hull("WinWarm",   (1.00, 0.90, 0.68), emit=4.2, emit_col=(1.00, 0.88, 0.62)),
        "win_cyan":   mat_hull("WinCyan",   (0.45, 0.92, 1.00), emit=4.2, emit_col=(0.40, 0.90, 1.00)),
    }


# =========================================================================
# STAGE 1-1: BVUM1 Twin-Hull Sky Dreadnought -> Winged Starfleet Assault Mecha
# =========================================================================
def boss1_form1():
    P = _palette_common()
    # Massive terraced main swept wing & layered armor upper deck
    box_scifi((0.0, 0.22, 0.18), (5.85, 1.25, 0.26), P["olive"])
    box_scifi((0.0, 0.30, 0.34), (4.60, 0.82, 0.18), P["olive_lit"])
    # Crimson heavy wingtip armored shields + glowing nav strobes
    for sx in (-1, 1):
        box_scifi((sx * 2.86, 0.18, 0.28), (0.64, 1.12, 0.24), P["crimson"])
        box_scifi((sx * 3.16, 0.18, 0.32), (0.08, 0.56, 0.08), P["warp_cyan"], bevel_w=0.005)
    # Twin forward armored cathedral hulls with recessed Star Trek warp/turbo nacelles!
    for sx in (-1, 1):
        box_scifi((sx * 1.32, -0.35, 0.36), (0.98, 2.75, 0.44), P["olive_lit"])
        box_scifi((sx * 1.32, -0.25, 0.60), (0.66, 2.10, 0.16), P["titanium"])
        add_warp_nacelle((sx * 1.32, -0.52, 0.54), 1.72, 0.34, P["gunmetal"], P["dark"], P["warp_cyan"], P["core_amber"])
        add_window_strip(sx * 1.32, 0.55, 0.69, 0.44, 6, P["win_warm"], axis="x")
        # Place clean mechanical greebles on the rear deck behind the warp nacelle (never obscuring glow coils!)
        add_greeble_deck(sx * 1.32, 0.78, 0.62, 0.54, 0.55, P["gunmetal"], P["dark"], P["win_cyan"], seed=101 + sx, density=6)
        # Forward heavy nose cannons
        for ox in (-0.18, 0.18):
            cyl_scifi((sx * 1.32 + ox, -1.78, 0.34), 0.065, 0.52, P["gunmetal"], (math.pi * 0.5, 0, 0), verts=18)
    # Central terraced command saucer bridge + glowing amber reactor deflector core!
    box_scifi((0.0, 0.18, 0.52), (1.76, 1.32, 0.46), P["titanium"])
    box_scifi((0.0, 0.24, 0.78), (1.28, 0.86, 0.18), P["gunmetal"])
    add_deflector_core((0.0, 0.12, 0.84), 0.44, P["gold"], P["dark"], P["core_amber"])
    # Panoramic bridge windows + glowing strip
    box_scifi((0.0, -0.30, 0.86), (0.94, 0.14, 0.12), P["glass"])
    add_window_strip(0.0, 0.60, 0.88, 0.92, 9, P["win_cyan"], axis="x")
    # 6 heavy wing-mounted turbine nacelles with glowing cyan intake rings
    for ex in (-2.38, -1.96, -0.62, -0.22, 0.22, 0.62, 1.96, 2.38):
        box_scifi((ex, -0.44, 0.26), (0.24, 0.62, 0.24), P["gunmetal"])
        cyl_scifi((ex, -0.76, 0.26), 0.095, 0.14, P["dark"], (math.pi * 0.5, 0, 0), verts=20)
        cyl_scifi((ex, -0.82, 0.26), 0.055, 0.06, P["warp_cyan"], (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)
    add_greeble_deck(-2.10, 0.25, 0.34, 0.85, 0.85, P["gunmetal"], P["dark"], P["win_warm"], seed=11, density=8)
    add_greeble_deck(2.10, 0.25, 0.34, 0.85, 0.85, P["gunmetal"], P["dark"], P["win_warm"], seed=12, density=8)


def boss1_form2():
    P = _palette_common()
    # Layered Starfleet-inspired Winged Assault Mecha
    for sx in (-1, 1):
        box_scifi((sx * 1.48, 0.22, 0.20), (2.25, 0.92, 0.22), P["olive_lit"], (0, 0, sx * -0.24))
        box_scifi((sx * 1.68, 0.32, 0.34), (1.65, 0.42, 0.14), P["titanium"], (0, 0, sx * -0.24))
        # Glowing cyan plasma wing leading-edge strips
        box_scifi((sx * 1.56, -0.22, 0.24), (1.92, 0.09, 0.08), P["warp_cyan"], (0, 0, sx * -0.24), bevel_w=0.005)
        # Sculpted heavy shoulder pauldrons with warp cooling louvers
        box_scifi((sx * 1.18, 0.28, 0.56), (0.88, 1.02, 0.52), P["crimson"])
        add_warp_nacelle((sx * 1.18, 0.28, 0.72), 0.78, 0.30, P["gunmetal"], P["dark"], P["warp_cyan"])
        # Articulated heavy twin plasma arm cannons
        box_scifi((sx * 1.30, -0.74, 0.40), (0.52, 1.14, 0.40), P["gunmetal"])
        for ox in (-0.12, 0.12):
            cyl_scifi((sx * 1.30 + ox, -1.52, 0.42), 0.075, 0.82, P["titanium"], (math.pi * 0.5, 0, 0), verts=22)
            cyl_scifi((sx * 1.30 + ox, -1.94, 0.42), 0.055, 0.08, P["warp_cyan"], (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)
    # Armored central torso + glowing deflector reactor core + Starfleet visor head!
    box_scifi((0.0, 0.12, 0.46), (1.68, 1.56, 0.68), P["titanium"])
    box_scifi((0.0, 0.20, 0.82), (1.24, 1.10, 0.20), P["gunmetal"])
    add_deflector_core((0.0, -0.02, 0.88), 0.46, P["gold"], P["dark"], P["core_amber"])
    # Armored mecha head & glowing cyan command visor
    box_scifi((0.0, 0.58, 1.02), (0.72, 0.62, 0.34), P["pearl"])
    box_scifi((0.0, 0.32, 1.08), (0.52, 0.14, 0.10), P["warp_cyan"], bevel_w=0.005)
    add_window_strip(0.0, 0.78, 1.20, 0.48, 5, P["win_warm"], axis="x")
    add_greeble_deck(0.0, 0.18, 0.84, 1.10, 0.90, P["gunmetal"], P["dark"], P["win_cyan"], seed=102, density=10)


# =========================================================================
# STAGE 1-2..1-7: Upgraded Hard-Surface Sci-Fi Bosses (Aztec + Greebles + Glow)
# =========================================================================
def boss2_form1():
    P = _palette_common()
    # Polar Super-Carrier Dreadnought (pearl-navy Aztec flight deck + glowing runway + warp drives)
    box_scifi((0.0, 0.0, 0.24), (2.28, 5.25, 0.48), P["navy"])
    box_scifi((0.0, 0.0, 0.52), (2.06, 4.92, 0.16), P["gunmetal"])
    box_scifi((0.0, -2.56, 0.26), (1.58, 0.66, 0.44), P["pearl"])
    # Luminous blue orbital launch runway centerline & deck lights
    for y in (-1.9, -1.2, -0.5, 0.2, 0.9, 1.6):
        box_scifi((-0.24, y, 0.62), (0.08, 0.36, 0.03), P["warp_cyan"], bevel_w=0.004)
    # Tiered Starboard Command Tower with illuminated bridge windows & radar
    box_scifi((0.68, 0.34, 0.78), (0.64, 1.88, 0.58), P["pearl"])
    box_scifi((0.68, 0.46, 1.12), (0.48, 1.12, 0.26), P["titanium"])
    add_window_strip(0.42, 0.46, 1.14, 0.92, 8, P["win_warm"], axis="y")
    add_deflector_core((0.68, -0.25, 1.08), 0.24, P["gold"], P["dark"], P["warp_cyan"])
    # Heavy twin cryo-warp sponsons along hull flanks
    for sx in (-1, 1):
        add_warp_nacelle((sx * 1.16, 0.65, 0.42), 2.40, 0.32, P["titanium"], P["dark"], P["warp_cyan"])
    add_greeble_deck(-0.35, -0.60, 0.60, 1.10, 3.20, P["titanium"], P["dark"], P["win_cyan"], seed=201, density=14)


def boss2_form2():
    P = _palette_common()
    box_scifi((0.0, 0.14, 0.48), (1.76, 1.62, 0.76), P["pearl"])
    box_scifi((0.0, 0.20, 0.88), (1.28, 1.12, 0.24), P["navy"])
    add_deflector_core((0.0, 0.02, 0.94), 0.48, P["titanium"], P["dark"], P["warp_cyan"])
    add_window_strip(0.0, 0.64, 1.02, 0.82, 7, P["win_warm"], axis="x")
    for sx in (-1, 1):
        box_scifi((sx * 1.38, 0.30, 0.58), (0.94, 1.38, 0.58), P["titanium"])
        add_warp_nacelle((sx * 1.38, 0.30, 0.78), 1.12, 0.32, P["navy"], P["dark"], P["warp_cyan"], P["core_amber"])
        box_scifi((sx * 1.46, -0.92, 0.42), (0.56, 1.24, 0.44), P["gunmetal"])
        for ox in (-0.12, 0.12):
            cyl_scifi((sx * 1.46 + ox, -1.70, 0.42), 0.08, 0.82, P["pearl"], (math.pi * 0.5, 0, 0), verts=20)
            cyl_scifi((sx * 1.46 + ox, -2.12, 0.42), 0.055, 0.08, P["warp_cyan"], (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)


def boss3_form1():
    P = _palette_common()
    # Heavy Armored Siege Express with glowing reactor furnace louvers & 3 terraced railcars!
    for idx, cy in enumerate((-1.55, 0.15, 1.85)):
        w = 1.98 if idx == 0 else 1.84
        box_scifi((0.0, cy, 0.36), (w, 1.56, 0.58), P["olive"] if idx != 1 else P["gunmetal"])
        box_scifi((0.0, cy, 0.68), (w * 0.74, 1.26, 0.18), P["titanium"])
        for sx in (-1, 1):
            add_warp_nacelle((sx * (w * 0.46), cy, 0.48), 1.18, 0.26, P["gunmetal"], P["dark"], P["core_amber"])
        add_greeble_deck(0.0, cy, 0.76, w * 0.64, 1.05, P["gunmetal"], P["dark"], P["win_warm"], seed=300 + idx, density=8)
    # Armored ramming prow + central plasma cannon turret
    box_scifi((0.0, -2.58, 0.34), (1.42, 0.58, 0.46), P["crimson"])
    add_deflector_core((0.0, -1.45, 0.78), 0.38, P["gold"], P["dark"], P["core_amber"])
    add_window_strip(0.0, 0.15, 0.80, 1.10, 8, P["win_warm"], axis="x")
    for ox in (-0.24, 0.24):
        cyl_scifi((ox, -2.18, 0.76), 0.085, 1.10, P["titanium"], (math.pi * 0.5, 0, 0), verts=20)


def boss3_form2():
    P = _palette_common()
    # Gold-Titanium Arachnid War Mech
    cyl_scifi((0.0, 0.10, 0.48), 0.96, 0.66, P["gold"], verts=16)
    add_deflector_core((0.0, 0.08, 0.78), 0.50, P["gunmetal"], P["dark"], P["core_red"])
    add_window_strip(0.0, 0.66, 0.84, 0.70, 6, P["win_warm"], axis="x")
    for sx in (-1, 1):
        for sy, ang in ((-1, 0.55), (1, -0.45)):
            box_scifi((sx * 1.44, sy * 0.88, 0.36), (1.45, 0.48, 0.36), P["gold"], (0, 0, sx * ang))
            box_scifi((sx * 2.02, sy * 1.24, 0.38), (0.64, 0.38, 0.34), P["gunmetal"], (0, 0, sx * ang * 0.6))
            box_scifi((sx * 1.42, sy * 0.88, 0.56), (0.92, 0.12, 0.06), P["core_amber"], (0, 0, sx * ang), bevel_w=0.005)
        cyl_scifi((sx * 0.56, -1.32, 0.48), 0.11, 1.15, P["titanium"], (math.pi * 0.5, 0, 0), verts=22)


def boss4_form1():
    P = _palette_common()
    # Super Twin-Tread Desert Land Cruiser with glowing heat sinks & railgun battery
    for sx in (-1, 1):
        box_scifi((sx * 1.04, 0.0, 0.24), (0.68, 4.78, 0.44), P["dark"])
        for ty in range(-9, 10):
            box_scifi((sx * 1.04, ty * 0.24, 0.48), (0.62, 0.09, 0.05), P["gunmetal"], bevel_w=0.006)
        add_warp_nacelle((sx * 0.96, 0.20, 0.54), 2.40, 0.30, P["desert"], P["dark"], P["core_amber"])
    box_scifi((0.0, 0.0, 0.44), (1.84, 4.24, 0.56), P["desert"])
    box_scifi((0.0, 0.20, 0.76), (1.36, 2.50, 0.22), P["gunmetal"])
    add_deflector_core((0.0, 0.42, 0.86), 0.48, P["gold"], P["dark"], P["core_amber"])
    add_window_strip(0.0, 1.15, 0.90, 0.90, 7, P["win_warm"], axis="x")
    for ox in (-0.28, 0.28):
        cyl_scifi((ox, -1.55, 0.86), 0.11, 2.15, P["titanium"], (math.pi * 0.5, 0, 0), verts=24)
        box_scifi((ox, -1.40, 0.96), (0.06, 1.45, 0.05), P["warp_cyan"], bevel_w=0.004)
    add_greeble_deck(0.0, -0.80, 0.74, 1.30, 1.80, P["desert"], P["dark"], P["win_warm"], seed=401, density=12)


def boss4_form2():
    P = _palette_common()
    box_scifi((0.0, 0.12, 0.50), (1.84, 1.66, 0.76), P["desert"])
    box_scifi((0.0, 0.24, 0.90), (1.28, 1.02, 0.24), P["gunmetal"])
    add_deflector_core((0.0, 0.02, 0.94), 0.48, P["gold"], P["dark"], P["core_amber"])
    add_window_strip(0.0, 0.64, 1.04, 0.84, 7, P["win_warm"], axis="x")
    for sx in (-1, 1):
        box_scifi((sx * 1.44, 0.22, 0.56), (0.98, 1.72, 0.58), P["olive_lit"])
        add_warp_nacelle((sx * 1.44, 0.22, 0.76), 1.34, 0.34, P["gunmetal"], P["dark"], P["warp_cyan"])
        box_scifi((sx * 1.44, -0.96, 0.44), (0.64, 1.02, 0.46), P["gunmetal"])
        for ox in (-0.16, 0.0, 0.16):
            cyl_scifi((sx * 1.44 + ox, -1.70, 0.44), 0.068, 0.92, P["titanium"], (math.pi * 0.5, 0, 0), verts=18)


def boss5_form1():
    P = _palette_common()
    # Orbital Silo Fortress Complex (layered hexagonal base + twin launch silos + glowing reactor)
    cyl_scifi((0.0, 0.0, 0.28), 2.15, 0.46, P["desert"], verts=8)
    box_scifi((0.0, 0.0, 0.46), (3.85, 2.58, 0.44), P["gunmetal"])
    box_scifi((0.0, 0.0, 0.72), (2.75, 1.85, 0.20), P["titanium"])
    add_deflector_core((0.0, 0.05, 0.82), 0.54, P["gold"], P["dark"], P["core_amber"])
    for sx in (-1, 1):
        cyl_scifi((sx * 1.32, -0.18, 0.64), 0.56, 0.46, P["titanium"], verts=28)
        cyl_scifi((sx * 1.32, -0.18, 0.84), 0.42, 0.14, P["dark"], verts=24)
        sph_scifi((sx * 1.32, -0.18, 0.88), (0.22, 0.22, 0.28), P["core_red"])
        add_warp_nacelle((sx * 1.65, 0.66, 0.62), 1.15, 0.28, P["gunmetal"], P["dark"], P["warp_cyan"])
    add_window_strip(0.0, 0.82, 0.84, 1.65, 12, P["win_warm"], axis="x")
    add_greeble_deck(0.0, -0.65, 0.76, 2.20, 0.90, P["gunmetal"], P["dark"], P["win_cyan"], seed=501, density=12)


def boss5_form2():
    P = _palette_common()
    # Gleaming Brushed-Gold Valkyrie Armor Mech
    box_scifi((0.0, 0.12, 0.50), (1.76, 1.60, 0.76), P["gold"])
    box_scifi((0.0, 0.20, 0.90), (1.22, 1.04, 0.24), P["titanium"])
    add_deflector_core((0.0, -0.02, 0.96), 0.48, P["crimson"], P["dark"], P["warp_cyan"])
    add_window_strip(0.0, 0.62, 1.04, 0.84, 7, P["win_cyan"], axis="x")
    for sx in (-1, 1):
        box_scifi((sx * 1.48, 0.28, 0.48), (1.22, 1.36, 0.48), P["gold"], (0, 0, sx * -0.16))
        add_warp_nacelle((sx * 1.56, 0.28, 0.66), 1.12, 0.30, P["gunmetal"], P["dark"], P["warp_cyan"], P["core_amber"])
        box_scifi((sx * 1.34, -0.96, 0.44), (0.58, 1.28, 0.46), P["crimson"])
        cyl_scifi((sx * 1.34, -1.78, 0.44), 0.12, 0.86, P["titanium"], (math.pi * 0.5, 0, 0), verts=22)


def boss6_form1():
    P = _palette_common()
    # Starfleet-style Twin-Hull Hydrofoil Sci-Fi Cruiser
    for sx in (-1, 1):
        box_scifi((sx * 1.12, 0.0, 0.34), (0.86, 4.35, 0.52), P["pearl"])
        box_scifi((sx * 1.12, 0.12, 0.62), (0.60, 3.10, 0.16), P["navy"])
        add_warp_nacelle((sx * 1.12, -0.10, 0.62), 2.55, 0.34, P["titanium"], P["dark"], P["warp_cyan"], P["core_amber"])
        add_window_strip(sx * 1.12, 1.35, 0.72, 0.52, 6, P["win_cyan"], axis="x")
    box_scifi((0.0, 0.24, 0.52), (1.92, 1.85, 0.54), P["pearl"])
    add_deflector_core((0.0, 0.15, 0.76), 0.52, P["titanium"], P["dark"], P["warp_cyan"])
    box_scifi((0.0, -0.58, 0.78), (1.05, 0.16, 0.14), P["glass"])
    add_window_strip(0.0, 0.94, 0.82, 1.15, 9, P["win_warm"], axis="x")
    add_greeble_deck(0.0, 0.32, 0.78, 1.50, 1.40, P["titanium"], P["dark"], P["win_cyan"], seed=601, density=10)


def boss6_form2():
    P = _palette_common()
    # Six-Wing Orbital Energy Core Mech
    cyl_scifi((0.0, 0.05, 0.48), 1.02, 0.72, P["pearl"], verts=32)
    add_deflector_core((0.0, 0.05, 0.82), 0.54, P["titanium"], P["dark"], P["warp_cyan"])
    for k in range(6):
        ang = k * math.pi / 3.0 + math.pi / 6.0
        px, py = math.cos(ang) * 1.62, math.sin(ang) * 1.62 + 0.05
        box_scifi((px, py, 0.36), (1.68, 0.54, 0.32), P["navy"], (0, 0, ang))
        box_scifi((math.cos(ang) * 1.72, math.sin(ang) * 1.72 + 0.05, 0.54), (1.28, 0.16, 0.08), P["warp_cyan"], (0, 0, ang), bevel_w=0.005)
        box_scifi((math.cos(ang) * 2.18, math.sin(ang) * 2.18 + 0.05, 0.46), (0.48, 0.38, 0.24), P["pearl"], (0, 0, ang))


def boss7_form1():
    P = _palette_common()
    # Dark Subterranean Armored Spider Dreadnought
    cyl_scifi((0.0, 0.05, 0.46), 1.15, 0.68, P["gunmetal"], verts=16)
    add_deflector_core((0.0, 0.05, 0.78), 0.50, P["titanium"], P["dark"], P["core_red"])
    for sx in (-1, 1):
        for sy, ang in ((-1, 0.58), (0, 0.0), (1, -0.58)):
            box_scifi((sx * 1.56, sy * 0.92, 0.34), (1.55, 0.42, 0.34), P["gunmetal"], (0, 0, sx * ang))
            box_scifi((sx * 1.56, sy * 0.92, 0.53), (1.10, 0.10, 0.06), P["core_red"], (0, 0, sx * ang), bevel_w=0.005)
            box_scifi((sx * 2.16, sy * 1.24, 0.36), (0.58, 0.34, 0.32), P["titanium"], (0, 0, sx * ang * 0.6))
    add_window_strip(0.0, 0.74, 0.82, 0.82, 7, P["win_warm"], axis="x")


def boss7_form2():
    P = _palette_common()
    # Starfleet Pearl-White Heavy Assault Dreadnought Mech
    box_scifi((0.0, 0.14, 0.50), (1.84, 1.62, 0.76), P["pearl"])
    box_scifi((0.0, 0.24, 0.90), (1.30, 1.06, 0.24), P["titanium"])
    add_deflector_core((0.0, 0.0, 0.96), 0.48, P["gold"], P["dark"], P["warp_cyan"])
    add_window_strip(0.0, 0.66, 1.04, 0.88, 8, P["win_cyan"], axis="x")
    for sx in (-1, 1):
        box_scifi((sx * 1.44, 0.26, 0.56), (1.00, 1.46, 0.56), P["pearl"])
        add_warp_nacelle((sx * 1.44, 0.26, 0.76), 1.20, 0.34, P["gunmetal"], P["dark"], P["warp_cyan"], P["core_red"])
        box_scifi((sx * 1.40, -0.94, 0.44), (0.58, 1.24, 0.46), P["gunmetal"])
        for ox in (-0.12, 0.12):
            cyl_scifi((sx * 1.40 + ox, -1.72, 0.44), 0.08, 0.88, P["titanium"], (math.pi * 0.5, 0, 0), verts=20)
            cyl_scifi((sx * 1.40 + ox, -2.18, 0.44), 0.06, 0.08, P["warp_cyan"], (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)


# =========================================================================
# STAGE 1-8: Star Trek Orbital Starbase Core -> Crimson Alien Sovereign Core
# =========================================================================
def boss8_form1():
    P = _palette_common()
    # Iconic Starfleet Saucer Ring + 4 Cross Cruiser Arms with Warp Nacelles & Illuminated Deck Windows!
    cyl_scifi((0.0, 0.0, 0.34), 1.28, 0.48, P["pearl"], verts=48)
    torus_scifi((0.0, 0.0, 0.54), 1.18, 0.14, P["titanium"], segs=48)
    cyl_scifi((0.0, 0.0, 0.60), 0.96, 0.24, P["pearl"], verts=40)
    add_deflector_core((0.0, 0.0, 0.68), 0.58, P["gold"], P["dark"], P["warp_cyan"])
    # Circular perimeter Starfleet deck windows around the saucer!
    for w_i in range(20):
        wa = w_i * (math.tau / 20.0)
        box_scifi((math.cos(wa) * 0.88, math.sin(wa) * 0.88, 0.74), (0.06, 0.035, 0.025), P["win_warm"], rot=(0, 0, wa), bevel_w=0.0)
    # 4 Massive Radial Cruiser Arms with Recessed Warp Nacelles + Gold Capacitor Arrays
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        box_scifi((ca * 1.82, sa * 1.82, 0.34), (2.05, 0.84, 0.42), P["pearl"], (0, 0, ang))
        box_scifi((ca * 1.82, sa * 1.82, 0.58), (1.76, 0.52, 0.14), P["gunmetal"], (0, 0, ang))
        # Luminous Star Trek cyan plasma warp-coil strip running down each cruiser arm!
        box_scifi((ca * 1.88, sa * 1.88, 0.66), (1.42, 0.18, 0.06), P["warp_cyan"], (0, 0, ang), bevel_w=0.005)
        # Cross containment ribs over warp coil
        for r_i in range(5):
            rd = 1.28 + r_i * 0.30
            box_scifi((ca * rd, sa * rd, 0.70), (0.06, 0.56, 0.05), P["titanium"], (0, 0, ang), bevel_w=0.006)
        # Gold shield generator + glowing violet deflector pod at arm tips
        box_scifi((ca * 2.48, sa * 2.48, 0.48), (0.58, 0.62, 0.30), P["gold"], (0, 0, ang))
        cyl_scifi((ca * 1.24, sa * 1.24, 0.64), 0.20, 0.16, P["core_vio"], verts=20)
        # Miniature edge windows along arms
        for s_side in (-0.34, 0.34):
            wx = ca * 1.82 - sa * s_side
            wy = sa * 1.82 + ca * s_side
            box_scifi((wx, wy, 0.56), (0.42, 0.04, 0.03), P["win_cyan"], (0, 0, ang), bevel_w=0.0)


def boss8_form2():
    P = _palette_common()
    # Final Crimson Alien Sovereign Core: 8 armored beveled petals + blazing solar reactor + plasma pincers!
    cyl_scifi((0.0, 0.10, 0.36), 1.32, 0.56, P["dark"], verts=40)
    sph_scifi((0.0, 0.10, 0.46), (1.16, 1.16, 0.54), P["crimson"])
    torus_scifi((0.0, 0.10, 0.92), 0.92, 0.11, P["gold"], segs=48)
    add_deflector_core((0.0, 0.08, 0.96), 0.62, P["gold"], P["dark"], P["core_amber"])
    # 8 blooming multi-tiered mechanical alien petals with glowing crimson/gold energy veins
    for k in range(8):
        ang = k * math.pi / 4.0
        ca, sa = math.cos(ang), math.sin(ang)
        box_scifi((ca * 1.82, sa * 1.82 + 0.10, 0.30), (1.52, 0.68, 0.36), P["gunmetal"], (0, 0, ang))
        box_scifi((ca * 1.92, sa * 1.92 + 0.10, 0.50), (1.20, 0.16, 0.08), P["core_red"] if k % 2 == 0 else P["warp_cyan"], (0, 0, ang), bevel_w=0.005)
        box_scifi((ca * 2.24, sa * 2.24 + 0.10, 0.44), (0.64, 0.48, 0.26), P["gold"], (0, 0, ang))
    # Twin articulated lower plasma pincer claws
    for sx in (-1, 1):
        box_scifi((sx * 1.28, -1.68, 0.42), (0.64, 1.54, 0.42), P["crimson"], (0, 0, sx * -0.34))
        box_scifi((sx * 1.28, -1.68, 0.65), (0.16, 1.15, 0.07), P["core_amber"], (0, 0, sx * -0.34), bevel_w=0.005)
        box_scifi((sx * 0.92, -2.42, 0.46), (0.38, 0.74, 0.30), P["gold"], (0, 0, sx * 0.38))


def build_tank_body():
    P = _palette_common()
    for sx in (-1, 1):
        box_scifi((sx * 0.84, 0.0, 0.18), (0.46, 2.38, 0.34), P["dark"])
        for ty in range(-5, 6):
            box_scifi((sx * 0.84, ty * 0.21, 0.36), (0.44, 0.08, 0.04), P["titanium"], bevel_w=0.004)
        box_scifi((sx * 0.80, 0.0, 0.39), (0.36, 2.15, 0.06), P["olive"])
    box_scifi((0.0, 0.0, 0.36), (1.30, 2.12, 0.44), P["olive"])
    box_scifi((0.0, 0.18, 0.56), (1.10, 1.30, 0.14), P["olive_lit"])
    box_scifi((0.0, 0.72, 0.58), (0.86, 0.52, 0.10), P["dark"])
    for sx in (-1, 1):
        cyl_scifi((sx * 0.42, 1.08, 0.44), 0.09, 0.28, P["titanium"], (math.pi * 0.5, 0, 0), verts=18)
        cyl_scifi((sx * 0.46, -1.04, 0.44), 0.08, 0.14, P["win_warm"], (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)
    cyl_scifi((0.0, -0.08, 0.62), 0.52, 0.08, P["dark"])


def build_tank_turret():
    P = _palette_common()
    cyl_scifi((0.0, 0.12, 0.40), 0.62, 0.42, P["olive_lit"], verts=14)
    box_scifi((0.0, 0.32, 0.40), (0.94, 0.68, 0.38), P["olive"])
    cyl_scifi((0.20, 0.30, 0.66), 0.24, 0.14, P["titanium"], verts=20)
    cyl_scifi((0.20, 0.30, 0.73), 0.16, 0.04, P["dark"], verts=20)
    box_scifi((0.0, -0.40, 0.42), (0.52, 0.28, 0.30), P["olive_lit"])
    cyl_scifi((0.0, -1.06, 0.44), 0.11, 1.24, P["titanium"], (math.pi * 0.5, 0, 0), verts=22)
    box_scifi((0.0, -1.68, 0.44), (0.26, 0.20, 0.22), P["gunmetal"])


# =========================================================================
# Seamless 3D Blender Sci-Fi Backdrops (Stage 8 Orbital Drydock & Stage 7 Hangar!)
# =========================================================================
def build_bg_stage8_space():
    """Exact seamless tileable 896x1280 Star Trek Orbital Shipyard Truss & Deep Nebula!"""
    # Aspect 896:1280 = 7:10 -> ortho_scale=10.0 along vertical H (10 units) & W=7.0 units (x in [-3.5..+3.5], y in [-5..+5])
    m_truss = mat_hull("DockTruss", (0.14, 0.18, 0.24), metallic=0.80, roughness=0.34, panel_scale=2.2, panel_contrast=0.14)
    m_dark = mat_hull("DockDeep", (0.04, 0.06, 0.10), metallic=0.65, roughness=0.46, panel_scale=3.0)
    m_gold = mat_hull("DockGold", (0.52, 0.40, 0.14), metallic=0.80, roughness=0.30, panel_scale=3.0)
    m_cyan = mat_hull("DockCyan", (0.18, 0.72, 1.00), emit=2.6, emit_col=(0.14, 0.68, 1.00))
    m_amb = mat_hull("DockAmb", (0.95, 0.56, 0.18), emit=2.2, emit_col=(0.95, 0.52, 0.14))

    # Deep space backdrop plane at z=-4.5 with subtle dark indigo-cyan nebula wisps (capped dark for >15:1 bullet contrast!)
    bpy.ops.mesh.primitive_plane_add(size=20.0, location=(0.0, 0.0, -4.5))
    bg_pl = bpy.context.active_object
    m_sp = bpy.data.materials.new("DeepNebula")
    m_sp.use_nodes = True
    nt = m_sp.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Periodic Y mapping via wave + noise so vertical wrap is seamless!
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.55
    ns.inputs["Detail"].default_value = 6.0
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.30
    rmp.color_ramp.elements[0].color = (0.004, 0.007, 0.018, 1.0)
    rmp.color_ramp.elements[1].position = 0.85
    rmp.color_ramp.elements[1].color = (0.025, 0.055, 0.125, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    bg_pl.data.materials.append(m_sp)

    # Multi-tier 3D Orbital Starfleet Drydock Gantries along left & right flanks (periodic every 2.5 units in Y!)
    for tile_y in (-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5):
        # Deep lower structural cross-bridges (z=-2.2, darkened by depth!)
        box_scifi((0.0, tile_y, -2.4), (7.6, 0.28, 0.24), m_dark, bevel_w=0.01)
        box_scifi((0.0, tile_y + 1.25, -2.8), (7.6, 0.16, 0.16), m_dark, bevel_w=0.01)
        for sx in (-1, 1):
            # Lower deep spine
            box_scifi((sx * 2.45, tile_y, -1.6), (0.65, 2.50, 0.35), m_dark, bevel_w=0.015)
            # Upper primary armored space-dock gantry trusses (z=-0.4)
            box_scifi((sx * 3.15, tile_y, -0.4), (0.95, 2.50, 0.45), m_truss, bevel_w=0.02)
            box_scifi((sx * 2.75, tile_y, -0.2), (0.36, 2.25, 0.22), m_gold, bevel_w=0.012)
            # Diagonal girder ribs & glowing cyan docking beacons
            box_scifi((sx * 2.95, tile_y + 0.60, -0.05), (0.72, 0.12, 0.12), m_truss, rot=(0, 0, sx * 0.45), bevel_w=0.008)
            box_scifi((sx * 2.95, tile_y - 0.60, -0.05), (0.72, 0.12, 0.12), m_truss, rot=(0, 0, sx * -0.45), bevel_w=0.008)
            box_scifi((sx * 2.58, tile_y, -0.02), (0.08, 0.38, 0.05), m_cyan, bevel_w=0.0)
            box_scifi((sx * 2.58, tile_y + 1.25, -0.02), (0.07, 0.12, 0.05), m_amb, bevel_w=0.0)


def build_bg_stage7_underground():
    """Exact seamless tileable 896x1280 3D Industrial Subterranean Hangar Shaft with Depth Lighting!"""
    m_floor = mat_hull("HangarFloor", (0.07, 0.08, 0.11), metallic=0.68, roughness=0.44, panel_scale=1.8, panel_contrast=0.14)
    m_beam = mat_hull("HangarBeam", (0.16, 0.19, 0.24), metallic=0.76, roughness=0.34, panel_scale=2.4, panel_contrast=0.14)
    m_warn = mat_hull("HangarWarn", (0.48, 0.36, 0.10), metallic=0.52, roughness=0.36, panel_scale=3.0)
    m_red = mat_hull("HangarRed", (0.95, 0.16, 0.18), emit=2.6, emit_col=(0.95, 0.14, 0.16))
    m_cyan = mat_hull("HangarCyan", (0.18, 0.72, 0.96), emit=2.0, emit_col=(0.14, 0.68, 0.96))

    # Deep industrial floor bay (z=-2.5)
    box_scifi((0.0, 0.0, -2.6), (8.2, 16.0, 0.2), m_floor, bevel_w=0.0)
    for tile_y in (-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5):
        # Armored floor hatch plates with recessed framing
        box_scifi((0.0, tile_y, -2.35), (3.40, 2.15, 0.16), m_beam, bevel_w=0.02)
        box_scifi((0.0, tile_y, -2.24), (2.75, 1.65, 0.10), m_floor, bevel_w=0.015)
        box_scifi((0.0, tile_y, -2.16), (2.60, 0.12, 0.06), m_warn, bevel_w=0.008)
        # Side subterranean elevator shafts & heavy conduits (z=-0.5 -> casts real 3D shadows onto floor!)
        for sx in (-1, 1):
            box_scifi((sx * 2.85, tile_y, -0.8), (1.35, 2.50, 0.85), m_beam, bevel_w=0.025)
            cyl_scifi((sx * 2.10, tile_y, -1.2), 0.14, 2.50, m_floor, (math.pi * 0.5, 0, 0), verts=16, bevel_w=0.0)
            # Glowing crimson warning beacon + recessed cyan floor strip
            box_scifi((sx * 2.42, tile_y + 0.80, -0.32), (0.18, 0.18, 0.08), m_red, bevel_w=0.006)
            box_scifi((sx * 1.92, tile_y - 0.50, -2.18), (0.07, 0.85, 0.04), m_cyan, bevel_w=0.0)


def build_title_logo_3d():
    """3D Blender Beveled Pure Brushed-Titanium & Glowing Crimson/Cyan 'STRIKERS 1945' Cinema Title Logo!"""
    m_chrome = bpy.data.materials.new("LogoChrome")
    m_chrome.use_nodes = True
    bsdf = m_chrome.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.91, 0.98, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.13
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.75
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    m_crim = mat_hull("LogoCrim", (0.78, 0.08, 0.12), metallic=0.68, roughness=0.22, emit=1.4, emit_col=(0.94, 0.12, 0.16))
    m_cyan = mat_hull("LogoCyan", (0.20, 0.88, 1.00), emit=4.8, emit_col=(0.20, 0.88, 1.00))
    font_path = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/fonts/title_bold.ttf"
    fnt = bpy.data.fonts.load(font_path)

    def add_3d_word(txt, y_pos, sz, extrude, bevel):
        bpy.ops.object.text_add(location=(0.0, y_pos, 0.20))
        o = bpy.context.active_object
        o.data.body = txt
        o.data.font = fnt
        o.data.align_x = "CENTER"
        o.data.align_y = "CENTER"
        o.data.size = sz
        o.data.extrude = extrude
        o.data.bevel_depth = bevel
        o.data.bevel_resolution = 4
        o.data.materials.append(m_chrome)
        # Backing glowing crimson outline extrusion slightly behind
        bpy.ops.object.text_add(location=(0.0, y_pos, 0.08))
        b = bpy.context.active_object
        b.data.body = txt
        b.data.font = fnt
        b.data.align_x = "CENTER"
        b.data.align_y = "CENTER"
        b.data.size = sz
        b.data.extrude = extrude * 0.9
        b.data.bevel_depth = bevel * 2.4
        b.data.bevel_resolution = 3
        b.data.materials.append(m_crim)

    add_3d_word("STRIKERS", 0.56, 1.18, 0.12, 0.028)
    add_3d_word("1945", -0.62, 1.24, 0.14, 0.030)
    # Sleek beveled metallic divider bar with glowing cyan plasma centerline!
    box_scifi((0.0, -0.02, 0.22), (6.40, 0.16, 0.10), m_crim, bevel_w=0.02)
    box_scifi((0.0, -0.02, 0.28), (6.20, 0.06, 0.06), m_cyan, bevel_w=0.01)


def render_job(fname, build_fn, ortho_scale=6.8, res_x=960, res_y=580, samples=32, use_telephoto=True, export_emit=True):
    em_dir = os.path.join(OUT_DIR, "_emit_tmp")
    os.makedirs(em_dir, exist_ok=True)
    for f in glob.glob(os.path.join(em_dir, "*")):
        os.remove(f)

    scene = setup_cinematic_scene(
        ortho_scale=ortho_scale,
        res_x=res_x,
        res_y=res_y,
        samples=samples,
        use_telephoto=use_telephoto,
        lens_mm=115.0,
        enable_compositor=True,
        emissive_out_dir=em_dir if export_emit else None,
        emissive_prefix=f"{fname}_emit_",
    )
    if not export_emit and fname.startswith("bg_"):
        scene.render.film_transparent = False
    build_fn()

    out_p = os.path.join(OUT_DIR, f"{fname}.png")
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)

    if export_emit:
        matches = sorted(glob.glob(os.path.join(em_dir, f"{fname}_emit_*.png")))
        if matches:
            shutil.move(matches[0], os.path.join(OUT_DIR, f"{fname}_emissive.png"))
    print(f"[SCIFI_V8] Rendered {fname} ({res_x}x{res_y}, emit={export_emit})")


ALL_JOBS = [
    # Bosses rendered with ~15% extra ortho margin so Compositor Fog Glow & Anamorphic Streaks never clip!
    ("boss1_form1", boss1_form1, 7.8, 980, 560, 36, True, True),
    ("boss1_form2", boss1_form2, 6.6, 820, 620, 36, True, True),
    ("boss2_form1", boss2_form1, 7.4, 620, 920, 32, True, True),
    ("boss2_form2", boss2_form2, 6.4, 780, 620, 32, True, True),
    ("boss3_form1", boss3_form1, 7.4, 580, 920, 32, True, True),
    ("boss3_form2", boss3_form2, 6.6, 800, 620, 32, True, True),
    ("boss4_form1", boss4_form1, 7.2, 640, 900, 32, True, True),
    ("boss4_form2", boss4_form2, 6.4, 780, 620, 32, True, True),
    ("boss5_form1", boss5_form1, 6.6, 800, 620, 32, True, True),
    ("boss5_form2", boss5_form2, 6.4, 780, 620, 32, True, True),
    ("boss6_form1", boss6_form1, 7.0, 680, 820, 32, True, True),
    ("boss6_form2", boss6_form2, 6.6, 780, 680, 32, True, True),
    ("boss7_form1", boss7_form1, 6.6, 800, 640, 32, True, True),
    ("boss7_form2", boss7_form2, 6.6, 800, 620, 32, True, True),
    ("boss8_form1", boss8_form1, 6.8, 820, 720, 36, True, True),
    ("boss8_form2", boss8_form2, 7.2, 860, 760, 36, True, True),
    ("tank_body",   build_tank_body,   3.0, 280, 320, 24, True, False),
    ("tank_turret", build_tank_turret, 3.6, 180, 240, 24, True, False),
    ("bg_stage8_space",       build_bg_stage8_space,       10.0, 896, 1280, 28, False, False),
    ("bg_stage7_underground", build_bg_stage7_underground, 10.0, 896, 1280, 28, False, False),
    ("title_logo_3d",         build_title_logo_3d,          7.2, 960, 336,  32, True,  False),
]

only_set = None
if "--" in sys.argv:
    extra = sys.argv[sys.argv.index("--") + 1:]
    for i, a in enumerate(extra):
        if a == "--only" and i + 1 < len(extra):
            only_set = set(x.strip() for x in extra[i + 1].split(",") if x.strip())

for job in ALL_JOBS:
    if only_set is not None and job[0] not in only_set:
        continue
    render_job(*job)

print("=== SCIFI V8 BLENDER BATCH COMPLETE ===")
