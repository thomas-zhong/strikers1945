# Project Goals — Strikers 1945 Style (Godot 4.3)

How success is measured for `strikers1945-godot`. Every goal defines **Metric, Baseline, Target, Guardrail, and Exact Method**. Ordering = priority when goals conflict.

## Project Goals

### 1. 像素与构图规格对齐实测基准 (Art & Proportion Spec Fidelity)

- **Metric:** Pass rate of round-by-round side-by-side visual acceptance against `art-spec.md` tolerances (player `%W ±1.5%`, bullet size & contrast, Boss `%W ±3%`, uniform texel density = 0 mixels, top-left lighting/shadow consistency)
- **Baseline:** 0/6 rounds verified (measured 2026-12-30; empty `scenes/main.tscn` scaffold only)
- **Target:** 6/6 visual rounds passing (`Slice: P-51 + Ground`, `Clouds & Layers`, `Bullets & Speed`, `Explosions & Hit-Flash`, `Enemy Wave`, `Transforming Boss 1`) by Milestone v1
- **Guardrail:** Zero ripped/copied original sprites (100% original Blender/Krita/generated assets); every round logged to `docs/research/` with side-by-side PNG in `reference/compare/`
- **Method:** Godot screenshot capture + `/usr/bin/python3` side-by-side compare script against `reference/keyframes/` + `art-spec.md` checklist

### 2. 彩京级弹幕密度下的稳定帧率 (Peak-Danmaku 60 FPS Stability)

- **Metric:** Sustained FPS and p5 (worst 5%) frame FPS during peak Boss danmaku (`≥ 150` simultaneous active enemy bullets)
- **Baseline:** N/A — gameplay loop not yet built (2026-12-30)
- **Target:** ≥ 58 FPS average (target 60 FPS, p5 ≥ 55 FPS) by Milestone v1
- **Guardrail:** Active enemy bullet peak during test window ≥ 150; zero Godot runtime errors/warnings in `get_debug_output`; fixed bullet/explosion pooling (zero unbounded node leaks)
- **Method:** Run Godot headless/windowed stress scene via `godot` MCP (`run_project` + `get_debug_output` FPS/pool telemetry dump)

### 3. 原汁原味彩京核心手感与规则闭环 (Authentic Psikyo Core Gameplay & Rules)

- **Metric:** Verified implementation of core arcade rules extracted from `striker.mp4` + `striker2.mp4`:
  1. High-speed enemy bullets (`46–59% H/s`) + `4×4` core hitbox + enemy-body collision drops 1 wingman without instant death
  2. Charge attack (`P-51`: `1.5s` bullet-clearing shield; `P-38`: `0.5s` stationary wingman lock) + B-button screen-clearing bomb
  3. Shimmering Gold Bar timed scoring (`2000 → 1000 → 500 → 200` pts) + `P` power-up (`+4000` at MAX)
  4. 2-form Transforming Boss with destructible parts, hit-flash (`~0.06s`), and large explosion (`~0.70s`)
- **Baseline:** 0/4 core rule groups implemented (2026-12-30)
- **Target:** 4/4 core rule groups implemented and verified playable in Milestone v1
- **Guardrail:** Maintain Goal #1 visual tolerances and Goal #2 `≥ 58 FPS` stability after gameplay integration
- **Method:** Automated Godot rule-verification scene/test run + recorded gameplay verification logged in `docs/research/`

## Subsystem Goals

### Blender → PIL Pixel Pipeline → serves Goal #1

- **Metric:** Sprite pixel dimensions, palette adherence, and banking-frame consistency (5 frames: `-30°, -15°, 0°, +15°, +30°`)
- **Baseline:** 0 assets baked (2026-12-30)
- **Target:** Exact logical pixel dimensions (`28×32` player, `16×16` small enemy, `160×112` Boss), `Image.NEAREST` clean edges, 0 alpha halo artifacts
- **Guardrail:** 100% orthographic (`ORTHO`) camera renders; top-left directional light matches `+13.75%W, +7.50%H` shadow angle
- **Method:** `/usr/bin/python3` (`PIL`) automated sprite audit (dimensions, alpha binarity, palette count) + side-by-side compare PNG

### Bullet Pool & Pattern Engine → serves Goal #2, #3

- **Metric:** Pool capacity, peak active bullet count without overflow, and bullet speed accuracy (`%H/s`)
- **Baseline:** 0 (2026-12-30)
- **Target:** Pool capacity ≥ 512 bullets, standard radial speed `148 px/s` (`46.4% H/s`), aimed sniper speed `189 px/s` (`59.1% H/s`) on `224×320` viewport
- **Guardrail:** Bomb / P-51 shield clear resets affected bullets cleanly with 0 leaked pool entries and 0 runtime errors
- **Method:** Godot debug telemetry test via `godot` MCP (`run_project` + `get_debug_output`)

## Met Goals

- 2026-12-30 — **Goal #1 Art & Proportion Spec Fidelity (v1)** met: **6/6** visual rounds passed with real Godot 4.3 live captures and side-by-side comparison PNGs (`round0_slice.png` → `round6_special_slice.png`), 100% original Blender 4.0.2 ORTHO + PIL Nearest pixel assets (`28×28` P-51 `12.50% W`, `28×32` P-38, `18×18` fighter, `72×56` bomber, `32×44` gunboat, `168×104` Boss Form 1 `75.0% W`, `136×103` Boss Form 2 `60.7% W`, `8×8` 3-ring bullets, `0` mixels, `0` ripped sprites, median ocean/cloud bullet contrast `15.20:1`).
- 2026-12-30 — **Goal #2 Peak-Danmaku 60 FPS Stability & Bullet Pool Subsystem (v1)** met: standalone 300-tick stress peak **`294`** enemy bullets (`0.169 ms/frame` avg, `0.290 ms` p95); full integrated Boss Form 2 + HUD + clouds + wingmen 300-tick peak **`249`** enemy bullets (**`0.186 ms/frame`** avg = **`1.12%`** of 60 FPS budget, p95 **`0.323 ms`**); pool capacity `512`, bomb clear `0` leaked slots, `0` Godot errors.
- 2026-12-30 — **Goal #3 Authentic Psikyo Core Gameplay & Rules (v1)** met: **4/4** core rule groups passed automated `--verify-all` (exit code `0`): enemy-body collision drops 1 wingman without killing player even at 0 wingmen while enemy bullets kill `4×4` core; P-51 `1.5s` charge spinning shield cleared `12/12` bullets, P-38 `0.5s` charge locked wingmen in place, B-29 bomb cleared active bullets to `0`; Gold Bar peak-gleam `2000` pt + MAX `P` `+4000` pt (`score_gain = 6000`); Boss 1 destroyed `2/2` turrets, transformed Form 1 → Form 2, fired `3/3` distinct patterns, reached `STAGE_CLEAR`, and cleanly reset via `restart_game()`.
- 2026-12-30 — **Milestone v2 (BGM + 4-Stage Campaign + 10× Storyboards + Krita 5.3.5 MCP Layered Assets)** met:
  - **4-Stage Campaign (`StageCatalog` SSOT):** Expanded from 1 stage to **4 stages** (`1-1 Cloud Ocean`, `1-2 Arctic Fleet`, `1-3 Iron Railway`, `1-4 Desert Fortress`), each with unique seamless `224×320` backdrop (bullet contrast `8.76:1–16.23:1`), mid-boss, 2-form transforming Blender Boss (`4/4` transformed), and Psikyo `RESULT` tally → `ALL CLEAR!`.
  - **Original Stereo OPL4 BGM (`MusicManager`):** Expanded from 0 to **6 stereo `.ogg` tracks** (`bgm_stage1..4.ogg`, `bgm_boss.ogg`, `bgm_clear.ogg`) + `warning.wav`; `6/6` loaded via `AudioStreamOggVorbis.load_from_file()` and `6/6` played with smooth crossfade + `M` mute toggle.
  - **Krita 5.3.5 MCP Layered Pixel Art:** Authored `tank_body.kra` (`28×32`) + `tank_turret.kra` (`18×24`) with 4 unmerged layers and binary `[0, 255]` alpha; verified `6,885` live 360° turret aim updates in `--verify-all` and visually confirmed in all 4 live OpenGL stage captures (`v2_4stages_live.png`, `v2_vs_ref_comparison.png`).
  - **v2 Performance & Guardrails:** `--verify-all` exit code `0` (`PASS=true`), peak **`244`** bullets on Stage 1-4 Form 2, **`0.155 ms/frame`** avg CPU (`0.290 ms` p95 = `0.93%` of 60 FPS budget), `0` Godot errors, `0` modifications to sealed root `strikers1945.html`.
- 2026-12-30 — **Milestone v3 (Full 6-Fighter Roster from `striker.mp4`, Differentiated Missiles/Charges/Bombs, Title/Select Screens & God Mode)** met:
  - **6 Playable Fighters (`FighterCatalog` SSOT):** Expanded from 2 to **6** authentic `striker.mp4` aircraft (`P-38`, `P-51`, `Spitfire`, `Bf-109`, `A6M5 Zero`, `J7W1 Shinden`), each rendered via Blender 4.0.2 ORTHO 5-frame banking (`28×32`) with differentiated scaling main vulcan, 6 distinct missile/sub-weapon behaviors (`PLAYER_HOMING` real tracking `338` steers, `PLAYER_NAPALM` `2×`, `autoaim`, `PLAYER_ZERO_BOMB` short-range `3×` point-blank, `PLAYER_HEAVY_ROCKET` `2×`), `6/6` unique charge attacks, and `6/6` unique bombs.
  - **Arcade UI & God Mode:** Added pixel-locked `TITLE` screen, `01_select_6planes_p51`-inspired 6-aircraft `SELECT` screen with empirical `striker.mp4` stat bars, and toggleable `GOD MODE [G]` (invincible + `1/2/3/4` stage warp + `N` boss warp for playthrough inspection).
  - **v3 Verification & Guardrails:** `--verify-all` exit code `0` (`PASS=true`, `menu_flow=true`, `fighters_loaded=6/6`, `invincible=true`, `charges=6/6`, `bombs=6/6`, `stages_cleared=4`, `bosses_transformed=4/4`, `bgm=6/6`, peak **`249`** bullets at **`0.217 ms/frame`** avg / `0.364 ms` p95 = `1.30%` 60 FPS budget).
- 2026-12-30 — **Milestone v4 (Phase A + B + C Full `striker2.mp4` 8-Stage Alignment & 6-Fighter Pixel VFX Overhaul)** met:
  - **Phase A (6-Fighter Firepower, Real 4-Wingman Charge Choreography & Pixel Bombs):** 7 distinct high-energy plasma/laser pixel sprites + muzzle flash + on-plane charge telegraph + all 6 real 4-wingman formations (`680` choreo ticks verified) + 4-frame pixel spritesheets for P-51 Shield, Spitfire Flame Blade, Zero Lightning Kamikaze, and Shinden Crescent Katana (`v4_phaseA_6fighters_vfx.png`).
  - **Phase B + C (Full 8-Stage Loop 1 Campaign `1-1..1-8` + 16 Remodeled/New Boss Forms + 11 OPL4 BGM Tracks):** Added `MISSION 1–8` briefing cards, multi-act terrain transitions (`1-1` bay→ocean, `1-4` city ruins→desert, `1-8` space→atmospheric re-entry), story landmark props (`1-2` white sub, `1-3` overpass train + smoke-burst transform), 8/8 `striker2.mp4`-aligned 2-form Blender bosses (`boss1–boss8`), 11/11 stereo OPL4 `.ogg` tracks, and God Mode `1..8` stage warps + `N` boss warp.
  - **v4 Verification & Guardrails:** `--verify-all` exit code `0` (`PASS=true`, `stages_cleared=8/8`, `bosses_transformed=8/8`, `bgm=11/11`, `charges=6/6`, `bombs=6/6`, `krita_tank_turret_aims=11527`, peak **`303`** bullets on Stage 1-8 Final Alien Core at **`0.241 ms/frame`** avg / `0.401 ms` p95 = **`1.45%`** of 60 FPS frame budget, `0` Godot errors, root `strikers1945.html` untouched).
- 2026-12-30 — **Milestone v5 (Authentic Rules Parity, Redesigned Winged Icons & Cross-Platform Installers)** met:
  - **Authentic Rules Parity:** Aligned start to `LV.0` (`0` wingmen, `2` bombs), locked charge at `LV.0`, added crimson red-supply fighters (`< LV.2`), death `LV.0` reset + `P` scatter, MAX `B` (`5/5`) `+10,000` pts, `600k`/`1.2M` `1UP` extends, real `SHOOT DOWN %` + medal `RESULT` scoring, dynamic Psikyo Rank, `CONTINUE?` score-reset countdown, `1CC` tracking, and Loop 2 (`2-1..2-8`) with revenge bullets (`--verify-all` `PASS=true`).
  - **Icon & Packaging Upgrade:** Redesigned 4-frame winged `P`/`B` (`22×16`), 3D Gold Bar (`16×11`), and sculpted HUD aerial bomb icon (`10×10`); rebuilt and verified Debian `.deb`, signed Android `.apk` (with mobile touch controls), and iOS Xcode project `.zip`.
- 2026-12-30 — **Milestone v6 (Video-Calibrated Bullet Pacing, Achievement Loop & OpenGL 2D FPS Optimization)** met:
  - **Video-Calibrated Bullet Speed & Rhythmic Pacing:** Re-measured `2,630+` 4-frame trajectories across `striker.mp4` & `striker2.mp4` (`122.6–138.3 px/s`, `12–44` bullets on Stage 1-1 Boss); added 3 Difficulty presets (`[D] EASY / NORMAL / ARCADE`: `73.6 / 90.9 / 110.5 px/s`), rhythmic Boss `burst → rest` breathing pauses (`st1_f2_peak_bullets = 30`), opening 5-plane wave with 2 crimson `P`-carriers, **Ace Kill Combo** (`xNN COMBO`, up to `2.0×` score, milestone popups), and `NO MISS +15000` stage bonus.
  - **OpenGL 2D Draw-Call & FPS Optimization:** Baked single-texture `pixel_font_atlas.png` (`256×6`, `0` mixels), added dirty-flag redraw gating on `HudLayer`/`MenuOverlay`/`PickupManager`, compact `O(active)` Kind-batched `BulletPool`/`FxPool`, shared hit-flash material in `EnemyManager`, and `F3` live `FPS / DC` micro-overlay.
  - **v6 Verification & Guardrails:** Real OpenGL 3.3 (`NVIDIA GT 650M`) `--bench-gl` measured **`24` draw calls** during **`217`** simultaneous enemy bullets (`<= 35` target); headless `--verify-all` `PASS=true` (`0.159 ms/frame` avg, `0.191 ms` p95, `peak_bullets = 209 >= 150`, `0` errors); rebuilt and verified Debian `.deb`, signed Android `.apk`, and iOS Xcode `.zip`; root `strikers1945.html` untouched.
- 2026-12-30 — **Milestone v7 (True 4× HD Edition for iPhone 16 & Android — 60–120 FPS)** met:
  - **Unified 4× HD Rendering & Asset Pipeline (`ASSET_SCALE = 4.0`):** Upgraded to `stretch/mode="canvas_items"`, `stretch/aspect="expand"`, `LINEAR` filtering, and sub-pixel 60–120 Hz motion; re-rendered all 16 Boss forms + 3D PBR Tank in Blender 4.0.2 (Cycles 24 samples + OpenImageDenoise + beveled metallic shaders); regenerated all 6 fighters (`560×128`), enemies, 12 seamless `896×1280` backdrops (bullet contrast `9.54:1–19.01:1`), silky volumetric clouds, 18 luminous 3-ring HD bullets/weapons, volumetric explosions & special VFX, sculpted metallic pickups, brushed-chrome HD title logo (`800×280`), `1024×1024` App Icon, Android Adaptive Icons, and 3× HD Launch Splash.
  - **iPhone 16 & Android Full-Screen Safe Area + MSDF HUD:** Embedded `hud_bold.ttf` with MSDF vector crispness and single-pass contiguous text batching; added dynamic Safe Area layout (`DisplayServer.get_display_safe_area()`) clearing iPhone 16 Dynamic Island / Home indicator and Android cutouts / gesture bars with edge-to-edge scrolling backdrops (zero black bars), ergonomic bottom cockpit deck (`[PAUSE]`, `[BGM]`, `SLIDE TO FLY` pad, `[CHARGE]`, `[BOMB]`), canvas-inverse touch mapping, and touch support for `CONTINUE`, `VICTORY` Loop 2, and `PAUSED`.
  - **v7 Verification & Mobile Packaging:** Enabled ETC2/ASTC VRAM compression + mipmaps on 54 large HD textures; real OpenGL 3.3 (`NVIDIA GT 650M`) `--sim-device=iphone16 --bench-gl` (`590×1278`, `213` enemy + `21` player bullets) measured **`27` draw calls** (`<= 35`) and **`170.2 FPS`** uncapped; headless `--verify-all` `PASS=true` (`0.177 ms/frame` avg, `0.218 ms` p95, `0` errors); exported and verified signed Android APK (`builds/android/strikers1945-godot-v7-hd.apk`) and iOS Xcode project `.zip` (`builds/ios/strikers1945-godot-v7-hd-ios-xcode.zip`, `CADisableMinimumFrameDurationOnPhone=true`, `performance_gaming_tier=true`); root `strikers1945.html` untouched.
- 2026-12-30 — **Milestone v8 (Star Trek Cinematic Sci-Fi Realism 4× HD Edition)** met:
  - **Red-Line Evolution & Unified Blender 4.0.2 Cycles `AgX` PBR Pipeline (`blender_scifi_pbr.py`):** Explicitly updated `PRINCIPLES.md` Principle #2 & #3 to unlock cinematic movie realism (`AgX - High Contrast`, `exposure = -0.82`, raking key + cool Starfleet cyan rim light, orbital HDRI reflection environment, large-scale Aztec hull paneling + AO cavity wear + meso/micro greebles, illuminated deck windows, glowing warp nacelles & deflector cores, Compositor `FOG_GLOW` + `STREAKS`, zero cartoon dark outlines, `<= 48` draw-call ceiling).
  - **Full 3D Cinematic Asset Upgrade:** Re-rendered all 16 Boss forms + 16 sub-pixel aligned `boss*_emissive.png` glow maps, all 6 playable fighters (5 banking frames each), enemies (`enemy_fighter`, `enemy_bomber`, `enemy_gunboat`), rotatable 3D tank & boss turret, 3D sci-fi backdrops (`bg_stage7_underground.png` `15.18:1` contrast, `bg_stage8_space.png` `18.46:1` contrast), brushed-chrome 3D `title_logo_hd.png`, and cinematic `1024×1024` `icon.png` + adaptive icons + `splash_hd.png`; configured `70` ETC2/ASTC VRAM + mipmap textures + `46` lossless bullets/UI.
  - **Surgical Godot Runtime Optical Layers:** Added `shaders/boss_scifi.gdshader` (restrained specular hit pop + Starfleet cyan deflector shield scanline ripple + Form 2 overheat pulse with zero hull whitewash), Boss `BLEND_MODE_ADD` emissive breathing pulse layer (`_glow_sp`), and `SpecialFxLayer` `BLEND_MODE_ADD` plasma child.
  - **v8 Verification, Exports & USB Install:** Solo real OpenGL 3.3 (`NVIDIA GT 650M`) `--sim-device=iphone16 --bench-gl` (`590×1278`, `213` enemy + `21` player bullets) measured **`28` draw calls** (`<= 48`, only `+1` over v7) and **`128.8 FPS`** (`> 2×` 60 FPS target); headless `--verify-all` `PASS=true` (`0.173 ms/frame` avg, `0.205 ms` p95, `peak_bullets = 209`, `0` errors); visually verified non-whitewashed Bosses across `v3_iphone16_godot_raw.png`, `v3_android_godot_raw.png`, `v3_stage4_godot_raw.png`, `v3_stage7_godot_raw.png`, `v3_stage8_godot_raw.png`; exported signed Android APK (`builds/android/strikers1945-godot-v8-scifi-hd.apk`, `86.10 MB`, `versionCode=8`, `versionName=6.0.0`), iOS Xcode `.zip` (`builds/ios/strikers1945-godot-v8-scifi-hd-ios-xcode.zip`, `138 MB`, `CADisableMinimumFrameDurationOnPhone=true`), pushed and installed via `adb install -r` (`Success`) onto USB phone `b287e0ef` (`model:OE106`); root `strikers1945.html` untouched.

## Changelog

- 2026-12-30 — Initial goals approved & signed off at Checkpoint #2 for Milestone v1.
- 2026-12-30 — All 3 Project Goals and 2 Subsystem Goals achieved and logged under Met Goals after full `--verify-all` and 6/6 visual round captures.
- 2026-12-30 — Milestone v2 (4-stage campaign, 6 stereo OPL4 BGM tracks, 10× `striker2.mp4` storyboards, and Krita 5.3.5 MCP layered rotatable tank) verified and logged under Met Goals (`docs/research/2026-12-30-v2-bgm-4stage-krita-acceptance.md`).
- 2026-12-30 — Milestone v3 (6 authentic fighters, differentiated firepower/missiles/charges/bombs, Title/Select screens, and God Mode) verified and logged under Met Goals (`docs/research/2026-12-30-v3-6fighters-menus-godmode-firepower.md`).
- 2026-12-30 — Milestone v4 (Phase A+B+C full 8-stage Loop 1 `striker2.mp4` alignment, 16 Boss forms, 11 OPL4 BGM tracks, real 4-wingman charge choreography, and pure pixel-art weapon/bomb VFX) verified and logged under Met Goals (`docs/research/2026-12-30-v4-full-8stage-6fighter-vfx-acceptance.md`).
- 2026-12-30 — Milestone v5 (deep authentic scoring/1UP/LV.0 power/red-supply/Rank/Continue/Loop 2 alignment, redesigned winged Psikyo icons, and verified Debian/Android/iOS packages) logged under Met Goals (`docs/research/2026-12-30-v5-authentic-rules-and-icons-audit.md`).
- 2026-12-30 — Milestone v6 (video-calibrated bullet speed & rhythmic Boss pacing, 3 Difficulty presets, Ace Kill Combo + `NO MISS` rewards, 5-point OpenGL 2D FPS/draw-call optimization down to `24` draw calls at `217` bullets, and rebuilt 3-platform installers) verified and logged under Met Goals (`docs/research/2026-12-30-v6-pacing-and-fps-optimization.md`).
- 2026-12-30 — Milestone v7 (Plan A True 4× HD Edition for iPhone 16 & Android: Blender 4.0.2 4× HD 16 Bosses & 3D Tank, 896×1280 seamless backdrops, MSDF single-pass batched HUD, Safe Area full-screen mobile cockpit, ETC2/ASTC VRAM optimization hitting `27` draw calls & `170.2 FPS` at `213` bullets, signed Android HD APK & iOS Xcode HD package) verified and logged under Met Goals (`docs/research/2026-12-30-v7-hd-iphone16-android.md`).
- 2026-12-30 — Milestone v8 (Star Trek Cinematic Sci-Fi Realism 4× HD Edition: updated `PRINCIPLES.md` red lines, Cycles `AgX` Aztec metallic PBR + greebles + Compositor glare + 16 aligned emissive maps across all 16 Bosses/fleet/3D scenes/chrome logo/icon, `boss_scifi.gdshader` + Additive optical layers hitting `28` draw calls & `128.8 FPS` solo at `213` bullets, signed Android APK installed on `b287e0ef` via `adb install -r` & iOS Xcode `.zip`) verified and logged under Met Goals (`docs/research/2026-12-30-v8-scifi-cinematic-hd.md`).
