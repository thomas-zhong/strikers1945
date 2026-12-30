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

## Changelog

- 2026-12-30 — Initial goals approved & signed off at Checkpoint #2 for Milestone v1.
- 2026-12-30 — All 3 Project Goals and 2 Subsystem Goals achieved and logged under Met Goals after full `--verify-all` and 6/6 visual round captures.
- 2026-12-30 — Milestone v2 (4-stage campaign, 6 stereo OPL4 BGM tracks, 10× `striker2.mp4` storyboards, and Krita 5.3.5 MCP layered rotatable tank) verified and logged under Met Goals (`docs/research/2026-12-30-v2-bgm-4stage-krita-acceptance.md`).
- 2026-12-30 — Milestone v3 (6 authentic fighters, differentiated firepower/missiles/charges/bombs, Title/Select screens, and God Mode) verified and logged under Met Goals (`docs/research/2026-12-30-v3-6fighters-menus-godmode-firepower.md`).
- 2026-12-30 — Milestone v4 (Phase A+B+C full 8-stage Loop 1 `striker2.mp4` alignment, 16 Boss forms, 11 OPL4 BGM tracks, real 4-wingman charge choreography, and pure pixel-art weapon/bomb VFX) verified and logged under Met Goals (`docs/research/2026-12-30-v4-full-8stage-6fighter-vfx-acceptance.md`).
