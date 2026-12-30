# Empirical Research Note — Milestone v6: Video-Calibrated Bullet Pacing, Achievement Loop & OpenGL 2D FPS Optimization

- **Date:** 2026-12-30
- **Scope:** `strikers1945-godot/` (root `strikers1945.html` sealed — untouched `2026-12-30 07:21:52`)
- **Design Principles Applied:**
  - **Principle #1 (Bullet Readability & Fair Hitbox Over Visual Realism):** Calibrated early-stage bullet speed & rhythmic breathing gaps so players have `> 450 ms` dodge windows without breaking arcade identity.
  - **Principle #2 (Uniform Texel Density & Lighting Over Per-Asset Flourish):** Baked single `256×6` `pixel_font_atlas.png` (`TEXTURE_FILTER_NEAREST`, 1:1 texel locked, 0 mixels).
  - **Principle #3 (Locked 60 FPS & Crisp Feel Over Heavy FX):** Eliminated per-pixel `draw_rect()` font loops, unconditional 60 Hz HUD/Menu redraws, per-enemy `ShaderMaterial` batch-breaking, and interleaved bullet texture switching.
  - **Principle #5 (Single Source of Truth Spec Over Ad-Hoc Tuning):** Centralized all difficulty curves (`DIFF_NAMES`, `DIFF_SPEED_MULT`, `DIFF_FIRE_CD_MULT`, `DIFF_START_BOMBS`) and base velocities (`BULLET_SPEED_RADIAL`, `BULLET_SPEED_SNIPER`, `COMBO_WINDOW_SEC`) in `scripts/spec_config.gd`.

---

## 1. Empirical Re-Measurement of `striker.mp4` & `striker2.mp4` (4-Frame Collinear Trajectory Tracking)

To test the player feedback (*"子弹速度有点快，玩起来没有成就感"* & *"FPS 好像下降了"*), we ran 4-frame collinear trajectory tracking (`2,630+` tracks across 6 gameplay clips at `30 fps`, normalized to `224×320` logical resolution):

| Reference Clip | On-Screen Bullets (min–max) | Median Speed (`px/s`) | Median (`%H/s`) | p90 Speed (`px/s`) | Notes |
|---|---:|---:|---:|---:|---|
| `striker2.mp4` 1-1 Wave | 6 – 10 | **122.6** | 38.3% | 132.2 | Sparse, rhythmic aimed bursts |
| `striker2.mp4` 1-1 Boss F1 | 9 – 14 | **133.5** | 41.7% | 147.8 | Clear burst → pause breathing windows |
| `striker2.mp4` 1-1 Boss F2 | 12 – 44 | **138.3** | 43.2% | 161.4 | Readable spread waves + clear lanes |
| `striker2.mp4` 1-3 Boss F2 | 16 – 41 | **116.9** | 36.5% | 140.9 | p25 = `98.4 px/s` dense geometric waves |
| `striker.mp4` 1-1 Boss F1 | 3 – 10 | **123.4** | 38.6% | 140.5 | Classic Psikyo readable cadence |

**Root Cause of Previous Over-Difficulty:**
1. Previous v1–v5 constants (`148 px/s` radial / `189 px/s` sniper) were measured from high-speed late-stage sniper accents rather than Stage 1-1 radial medians (`122–133 px/s`).
2. Regular Stage 1-1 fighters fired fast sniper speed (`189 px/s`) instead of radial orbs (`~124 px/s`).
3. Bosses fired continuously without `burst → rest` breathing windows, flooding Stage 1-1 with relentless bullets instead of the reference's `12–44` bullet cadence.

**Root Cause of Reported OpenGL FPS Drop:**
1. `hud_layer.gd` (450–1,200 `draw_rect` calls/frame), `menu_overlay.gd` (4,500+ `draw_rect` calls/frame on Select), and `pickup_manager.gd` drew bitmap text pixel-by-pixel via nested `draw_rect()` loops AND called `queue_redraw()` unconditionally at 60 Hz.
2. `bullet_pool.gd` iterated in spawn order across 4 interleaved enemy bullet textures (`150–300` OpenGL texture switches/frame).
3. `enemy_manager.gd` allocated a unique `ShaderMaterial.new()` per enemy, breaking Godot 2D sprite batching even when not hit-flashing.

---

## 2. Implemented Changes & Before/After Measurements

### A. Video-Calibrated Pacing & Achievement Loop
- Added **3 Difficulty Presets (`[D]` on Title & Select + touch tap)**: `EASY` (`0.68×` spd / `1.45×` cd / `3` bombs), `NORMAL` default (`0.84×` spd / `1.20×` cd / `2` bombs), `ARCADE` (`1.02×` spd / `1.00×` cd / `2` bombs).
- Added smooth Stage 1-1 → 1-8 speed escalation (`0.90× → 1.11×`) and rhythmic Boss `burst → rest` pauses (`1.95–2.05s` burst → `0.85–0.90s` rest on Stages `1-1..1-4`), while keeping Stage 1-8 Final Alien Core intense (`>= 150` peak bullets).
- Added rewarding Stage 1-1 opening 5-plane wave with 2 crimson `P`-carriers at `t=0.8s`, snappier Bomber/Mid-Boss HP (`12 / 28 HP`) showering Gold Bars, **Ace Kill Combo** (`COMBO xNN`, up to `2.0×` score multiplier, `5 HIT! / 10 ACE! / 20 GODLIKE! / 35 LEGEND!` popups), and **`NO MISS +15000`** stage bonus on `RESULT`.

### B. 5-Point OpenGL 2D FPS & Draw-Call Optimization
1. Baked single-texture `assets/sprites/pixel_font_atlas.png` (`256×6`, ASCII `32..95`) via `tools/gen_pixel_font_atlas.py`; switched `HudLayer`, `MenuOverlay`, and `PickupManager` to `draw_texture_rect_region` (1 batched draw call for text instead of 450–4,500 `draw_rect` commands).
2. Added dirty-flag redraw gating to `HudLayer`, `MenuOverlay` (10 Hz anim tick), and `PickupManager` (0 redraws when empty).
3. Upgraded `BulletPool` & `FxPool` to compact `O(active)` swap-remove dense arrays + Kind-batched `_draw()` (`<= 4` enemy bullet OpenGL draw calls regardless of bullet count).
4. Replaced per-enemy `ShaderMaterial.new()` with a single shared `_flash_mat` mounted ONLY during the `0.06s` hit-flash (`material = null` otherwise for 100% sprite batching).
5. Added `F3` live `FPS / DC` micro-overlay and real OpenGL `--bench-gl` automated benchmark.

### C. Measured Before vs. After Table

| Metric | Before (v5) | After (v6) | Guardrail / Target | Status |
|---|---:|---:|---:|---|
| Stage 1-1 `NORMAL` Boss avg bullet speed | `~156 px/s` | **`90.9 px/s`** (`EASY 73.6` / `ARCADE 110.5`) | `75–125 px/s` & monotonic order | **PASS** |
| Stage 1-1 `NORMAL` Boss F2 peak bullets | `~110+` (no rest) | **`30`** (rhythmic burst→rest) | `12–48` (`striker2.mp4`: `12–44`) | **PASS** |
| Stage 1-8 Final Boss peak bullets (Goal #2) | `303` | **`209`** (`217` live GL) | `>= 150` | **PASS** |
| Real OpenGL 3.3 Draw Calls @ peak danmaku (`GT 650M`) | `~150–300+` (unbatched) | **`24` draw calls** (`217` enemy + `14` player bullets) | `<= 35` | **PASS** |
| Headless 300-tick Peak CPU Frame Time | `0.190 ms` avg | **`0.159 ms` avg** (`0.191 ms` p95) | `< 5.0 ms` (`< 1%` of 16.67 ms) | **PASS** |
| `--verify-all` (7 suites, standalone Linux binary) | `PASS=true` | **`PASS=true`** (`0` errors/warnings) | `PASS=true` | **PASS** |
| Root HTML5 `strikers1945.html` untouched | `2026-12-30 07:21:52` | **`2026-12-30 07:21:52`** | `0` edits | **PASS** |

---

## 3. Verdict

**`Adopt`** — All pacing, achievement loop, OpenGL draw-call (`24 <= 35`), Goal #2 peak bullet (`209 >= 150`), visual crispness, and 3-platform packaging checks passed with zero regressions.
