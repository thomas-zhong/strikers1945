# Milestone v8 Acceptance Report — Star Trek Cinematic Sci-Fi Realism 4× HD Edition

Date: 2026-12-30
Project: `/home/thomas/Workspaces/helloworld/strikers1945-godot`
Target Platforms: **iPhone 16 (iOS Xcode Project, 60–120Hz ProMotion)** & **Android (Signed Release APK, installed on USB `b287e0ef` / `model:OE106`)**

## 1. Red-Line Adjustment (`PRINCIPLES.md`)

Following explicit user authorization to evolve visual constraints for *Star Trek*-caliber cinematic sci-fi realism:
- **Principle #2 (Art Pipeline):** Upgraded from flat toon/cartoon silhouettes to **Blender 4.0.2 Cycles `AgX - High Contrast` (`exposure = -0.82`)** telephoto 3D PBR rendering with large-scale **Aztec metallic hull paneling**, Ambient Occlusion seam wear, meso/micro greebles, illuminated deck windows, glowing warp nacelles & deflector cores, **Cycles Compositor `FOG_GLOW` + anamorphic `STREAKS`**, and zero cartoon dark outlines.
- **Principle #3 (Performance & Optical Layers):** Raised peak draw-call ceiling from `<= 35` to `<= 48` (keeping `>= 60 FPS` sustained and `120 Hz` headroom on mobile) to support surgical optical runtime layers: `boss_scifi.gdshader` + `BLEND_MODE_ADD` Boss emissive pulse + `SpecialFxLayer` `BLEND_MODE_ADD` plasma pass.

## 2. 3D Cinematic Asset Pipeline & Runtime Upgrades

1. **Shared Cycles Sci-Fi PBR Library (`tools/blender_scifi_pbr.py`):**
   - Procedural multi-scale Aztec metal shader (`panel_scale * 0.42`, thin `0.0075` mortar, AO crevice darkening, weathered metallic patina), orbital HDRI reflection world, raking top-left key light + Starfleet cyan rim light.
   - Reusable hard-surface builders (`box_scifi`, `cyl_scifi`, `sph_scifi`, `torus_scifi`, `add_window_strip`, `add_warp_nacelle`, `add_deflector_core`, `add_greeble_deck`) with applied transforms.
   - Separate Cycles `Emit` pass output for sub-pixel aligned `*_emissive.png` glow layers.
2. **Full Batch 3D Rendering & Assembly:**
   - `tools/render_scifi_bosses_blender.py`: All **16 Boss forms** (`boss1..boss8` Form 1 & Form 2) + **16 aligned emissive passes**, 3D armored tank, 3D sci-fi backdrops (`bg_stage7_underground.png` bullet contrast `15.18:1`, `bg_stage8_space.png` bullet contrast `18.46:1`), and pure brushed-chrome 3D `title_logo_hd.png`.
   - `tools/render_scifi_fleet_blender.py`: All **6 playable fighters** (`5` banking frames each @ `336×384`), `enemy_fighter`, `enemy_bomber`, `enemy_gunboat`, and `boss1_turret`.
   - `tools/assemble_scifi_v8_assets.py` & `tools/configure_hd_imports.py`: Zero-outline 4× HD sprite assembly, cinematic `1024×1024` `icon.png` + adaptive icons + `splash_hd.png`, **70** VRAM ETC2/ASTC + mipmapped textures, **46** lossless crisp bullets/UI, and MSDF `hud_bold.ttf`.
3. **Surgical Godot 4.3 Runtime Cinematic Layers:**
   - `shaders/boss_scifi.gdshader`: Restrained specular hit-flash (`+vec3(0.20, 0.22, 0.26)`) + translucent Starfleet cyan deflector shield scanline ripple + Form 2 low-HP overheat pulse — preserving 100% of metallic Aztec hull details under continuous auto-fire (zero whitewash).
   - `scripts/boss_controller.gd`: Smooth hit-flash decay (`_body_flash / HIT_FLASH_DUR`) + `BLEND_MODE_ADD` `_glow_sp` emissive breathing pulse.
   - `scripts/special_fx.gd`: `BLEND_MODE_ADD` `_add_layer` child for muzzle flash, charge telegraph halo, P-51 shield, flame blade, kamikaze lightning, and katana slash.

## 3. Automated Verification & Solo OpenGL Benchmarks

- **Headless Full Campaign & Rules Verification (`--headless --verify-all`):**
  - `PASS=true`, `0` Godot errors/warnings
  - `stages_cleared=8/8`, `bosses_transformed=8/8`, `fighters_loaded=6/6`, `charges=6/6`, `bombs=6/6`, `bgm_tracks_played=11/11`
  - `peak_bullets=209`, `avg_cpu_ms=0.173 ms`, `p95_cpu_ms=0.205 ms`
- **Solo Real OpenGL 3.3 Mobile Benchmark (`--resolution 590x1278 --disable-vsync -- --sim-device=iphone16 --bench-gl` on NVIDIA GT 650M):**
  - `draw_calls = 28` (`<= 48` target; only `+1` DC over v7's `27` DC)
  - `active_enemy = 213`, `active_player = 21`, `primitives = 1426`
  - **`avg_fps = 128.8 FPS`** (`> 2×` 60 FPS requirement)
  - `PASS=true`

## 4. Visual Acceptance Captures (`reference/compare/`)

All live OpenGL captures visually inspected after the Boss shader anti-whitewash fix:
- `v3_iphone16_godot_raw.png` (`590×1278`) & `v3_android_godot_raw.png` (`540×1200`): Boss 1 Form 1 displays full Aztec hull plating, red painted wingtips with illuminated windows, glowing cyan warp nacelles, golden deflector core, and clean cyan shield wave under fire; Safe Area MSDF HUD has zero overlap.
- `v3_stage4_godot_raw.png` (`672×960`): Boss 4 Form 2 twin-nacelle dreadnought + golden core + 3D road tank.
- `v3_stage7_godot_raw.png` (`672×960`): 3D recessed underground hangar canyon + cyan/amber anamorphic floor lighting + Boss 7 plasma core + 3D tank.
- `v3_stage8_godot_raw.png` (`672×960`): Boss 8 Form 2 radial 8-nacelle Final Core in deep crimson nebula with `192` razor-sharp bullets.

## 5. Mobile Packages & USB Android Deployment

- **Android Signed Release APK:** `builds/android/strikers1945-godot-v8-scifi-hd.apk` (`86.10 MB`, `versionCode=8`, `versionName=6.0.0`, `397` entries including `boss_scifi.gdshader`, `32` emissive entries, `hud_bold.ttf`).
  - Pushed to `/sdcard/Download/strikers1945-godot-v8-scifi-hd.apk` and installed via `adb -s b287e0ef install -r` → **`Success`** (`versionCode=8`, `versionName=6.0.0` confirmed via `dumpsys package`).
- **iOS iPhone 16 Xcode Package:** `builds/ios/strikers1945-godot-v8-scifi-hd-ios-xcode.zip` (`138 MB`, `short_version=6.0.0`, `CADisableMinimumFrameDurationOnPhone=true`, `performance_gaming_tier=true`).
- **Sealed File Guardrail:** `/home/thomas/Workspaces/helloworld/strikers1945.html` untouched (`2026-12-30 07:21:52`, `132,077` bytes).
