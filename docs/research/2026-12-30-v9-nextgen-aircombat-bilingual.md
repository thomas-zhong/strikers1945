# Milestone v9 Acceptance Report — Next-Gen Documentary World-Landmark Air Combat & Bilingual (中文/EN) Edition

Date: 2026-12-30
Project: `/home/thomas/Workspaces/helloworld/strikers1945-godot`
Target Platforms: **iPhone 16 (Auto-Fixed iOS Xcode Project, 60–120Hz ProMotion)** & **Android (Signed Release APK v7.0.0 / code 9, installed on USB `b287e0ef` / `model:OE106`)**

## 1. 100% Blender Cycles 3D Documentary World Landmarks (All 12 Backdrops + 2-Layer Volumetric Clouds)

Eliminated every remaining 2D PIL backdrop so every stage matches v8 Boss movie quality with iconic, documentary-scale megastructures and verified `>= 8.9:1` bullet readability contrast:

| Stage / Tile | Iconic Documentary Mega-Landmark (`896×1280` Cycles `AgX` PBR) | Bullet Contrast |
| :--- | :--- | :---: |
| `bg_stage1_bay.png` | **Golden Gate Mega-Suspension Bridge** (twin Art-Deco towers + catenary cables) + **Angled-Deck Nuclear Supercarrier & Drydock** | `14.66:1` |
| `bg_ocean_tile.png` | Deep PBR Sapphire Ocean + Volcanic Basalt Reef Atolls + Escort Destroyer | `13.13:1` |
| `bg_stage2_arctic.png` | **BBC *Frozen Planet* Antarctic Ross Ice Shelf** (sheared vertical blue glacial cliffs + crevasses) + **Calving A-68 Tabular Mega-Berg** + **Arktika Nuclear Icebreaker** + **Polar Geodesic Radar Citadel** | `8.91:1` |
| `bg_stage3_trainyard.png` | **Grand Central Vaulted Steel Train-Shed Cathedral** + **7-Bay Circular Locomotive Turntable Roundhouse** + Foundry Mill | `15.84:1` |
| `bg_stage4_city_ruins.png` | **Arc de Triomphe Star-Plaza** (12-spoke Place de l'Étoile) + **Stepped Art-Deco Supertall Skyscrapers** | `16.47:1` |
| `bg_stage4_desert.png` | **Monument Valley Red-Sandstone Cathedral Buttes** + **Arecibo / FAST Colossal Parabolic Deep-Space Radio Telescope** | `14.66:1` |
| `bg_stage5_desert_base.png` | **Cape Canaveral LC-39A Orbital Launch Pad & Umbilical Gantry** + **Vehicle Assembly Building (VAB)** + **Parked B-2 Stealth Flying-Wing Bomber** | `13.84:1` |
| `bg_stage6_dam_river.png` | **Monumental Curved Hoover Dam Arch-Gravity Mega-Dam** + **4 Cylindrical Intake Towers** + **U-Shaped Powerhouse Wings & Tailrace Rapids** + **Bypass Arch Bridge** | `15.77:1` |
| `bg_stage7_underground.png` | Star Trek 3D Recessed Underground Reactor Canyon (from v8) | `15.18:1` |
| `bg_stage8_space.png` | Deep Crimson Orbital Nebula & Fleet Space (from v8) | `18.46:1` |
| `bg_stage8_reentry.png` | Stratospheric Orbital Re-Entry Ionized Atmosphere & Burning Debris | `13.62:1` |
| `bg_clouds_tile.png` | Cycles Principled Volume Sunlit Cumulus Clouds + 2nd Fast Parallax High-Altitude Layer | RGBA |

## 2. Next-Gen 3D Fleet, Hover-Drone, Pickups, Plasma Weapons & Combat Juice

- **6 Next-Gen Playable Fighters + Emissive Afterburners (`tools/render_v9_fleet_and_props_blender.py`):** Sculpted swept stealth/Starfleet composite hulls, reflective sapphire glass canopies, wingtip nav lights, and aligned `player_*_emissive.png` `BLEND_MODE_ADD` flickering afterburner glow sheets.
- **3D Wingman Drone, Enemies, Tank Turret & Story Props:** Replaced `0.6 KB` 2D wingman triangle with a 3D chrome hover-drone (`wingman_pod.png`); upgraded `enemy_fighter`, `enemy_bomber` (4-engine Starfleet gunship), `enemy_gunboat`, 3D `tank_turret` (matching 3D `tank_body`), 3D `prop_white_sub` (12-silo missile sub), and 3D `prop_overpass_train` (3-car armored siege train).
- **Zero-Cartoon-Outline 3D Holographic Pickups (`tools/render_v9_items_weapons_vfx.py`):** Blender Cycles 4-frame animated metallic winged `item_power_p`, `item_bomb_b`, beveled sweeping-glint `item_gold_bar`, and 3D torpedo `hud_bomb_icon`.
- **High-Energy Plasma Weapons & Multi-Phase Explosions:** Upgraded all 17 bullet/vulcan/3D metallic missile sprites, shockwave + metallic shrapnel + fire + smoke `explosion_small/large_sheet`, directional electric `hit_spark`, and Boss `< 48% HP` live battle-damage sparks & smoke.

## 3. Full Bilingual (中文 / English) & Starfleet Glassmorphic Tactical HUD

- **Localization SSOT (`scripts/i18n.gd`):** Auto-detects system locale (`OS.get_locale_language()`), persists preference in `user://settings.cfg`, supports instant live switching via **`[中/EN]`** buttons (Title, Select, Pause) and desktop **`[L]`** hotkey across 100% of menus, 6 fighters, 8 missions, 16 Boss names, HUD, Result tally, Continue, and Victory/Game Over.
- **Bold CJK Typography:** Embedded `assets/fonts/hud_cjk.ttf` (`4×` oversampled dynamic vector rasterization + `variation_embolden = 0.28`) as fallback to MSDF `hud_bold.ttf`.
- **Glassmorphic Tactical Chrome:** Upgraded `HudLayer` and `MenuOverlay` with translucent dark cockpit glass panels, specular top highlights, and cyan/gold Starfleet corner brackets.

## 4. Verification, Solo FPS Benchmark & Dual-Platform Delivery

- **Headless Full Campaign & Rules Suite (`--verify-all`):** `PASS=true`, `0` errors, `avg_cpu_ms = 0.172 ms`, `p95 = 0.204 ms`, `peak_bullets = 209`.
- **Solo OpenGL 3.3 Mobile Benchmark (`--sim-device=iphone16 --bench-gl`, GT 650M):**
  - `draw_calls = 40` (`<= 48` red line)
  - `active_enemy = 213`, `active_player = 21`
  - **`avg_fps = 361.9 FPS`** (`> 6×` 60 FPS target)
  - `PASS=true`
- **Live Bilingual & Landmark Screenshots Verified (`reference/compare/`):** `v3_iphone16_title_zh_godot_raw.png`, `v3_iphone16_select_zh_godot_raw.png`, `v3_iphone16_zh_godot_raw.png`, `v3_iphone16_godot_raw.png`, `v3_stage2_zh_godot_raw.png`, `v3_stage6_zh_godot_raw.png`.
- **Android Signed Release APK:** `builds/android/strikers1945-godot-v9-nextgen-hd.apk` (`versionCode=9`, `versionName=7.0.0`), pushed to `/sdcard/Download/` and installed via `adb -s b287e0ef install -r` → **`Success`**.
- **iOS iPhone 16 Xcode Package:** `builds/ios/strikers1945-godot-v9-nextgen-hd-ios-xcode.zip` (auto-fixed via `tools/fix_ios_xcode_export.py` with `PASS=true`, Automatic signing, iOS 13.0 target, valid MoltenVK slices, `arm64`, ProMotion 120Hz, zero `xcuserdata`).
- **Sealed File Guardrail:** `/home/thomas/Workspaces/helloworld/strikers1945.html` untouched.
