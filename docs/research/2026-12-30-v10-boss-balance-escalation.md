# Milestone v10 Acceptance Report — Authentic Stage 1→8 Boss Difficulty Escalation & Phase-Gate Rebalance

Date: 2026-12-30
Project: `/home/thomas/Workspaces/helloworld/strikers1945-godot`
Empirical Reference: `reference/keyframes/15_damage_table_full.png` (`striker.mp4 @ 05:27`) & `reference/striker2.mp4` (`frames2_dense/` Stages 1-1..1-8)

## 1. Problem Resolved
Previously, Stages 5–8 Bosses had only `330–420` total HP (`165–210` Form 2 HP), while a maxed `LV.4` fighter + 1 Bomb dealt `190–429` damage inside a single Bomb invulnerability window—allowing players to 1-Bomb-skip late-stage Bosses (and bleed overkill across Form 1 → Form 2).

## 2. Structural & Quantitative Rebalance Implemented
1. **Form 1 → Form 2 Phase-Gate (`scripts/boss_controller.gd`, `scripts/special_fx.gd`):**
   - Asymmetric Form 1 / Form 2 HP split (`45%/55%` on 1-1..1-5, `44%/56%` on 1-6, `42%/58%` on 1-7, `40%/60%` on 1-8).
   - Strict Phase-Gate HP clamp (`hp = form2_threshold`, zero overkill bleed).
   - `1.20s` `TRANSFORMING` invulnerability + bullet clears on start and end.
   - Same-Bomb cross-phase immunity via `SpecialFxLayer.bomb_instance_id`.
2. **Bomb & Weapon Coupling (`scripts/fighter_catalog.gd`, `scripts/spec_config.gd`, `scripts/main.gd`):**
   - Re-calibrated 6-fighter `bomb_tick_dmg` to match `striker.mp4 @ 05:27` (Shinden `#1` True Katana `4×75 = 300`, P-38/Spitfire `216`, P-51 `180`, Zero/Bf-109 `144`).
   - Added `BOMB_WEAPON_DMG_MULT = 0.35` scaling on Boss body hits during active Bomb (fractional accumulator prevents rounding loss).
   - Added per-stage Bomb resistance (`0.90 → 0.82`), per-phase soft Bomb cap (`55% → 30%`, Shinden `+8%` burst allowance), and `4.0s` consecutive-Bomb emergency armor (`0.65×`).
3. **Turret Armor Coupling & Stage 1→8 Pattern Escalation (`scripts/stage_catalog.gd`, `scripts/boss_controller.gd`):**
   - Scaled `boss_hp` (`440 → 620 → 820 → 1040 → 1280 → 1520 → 1780 → 2160`) and `turret_hp` (`32 → 156`).
   - Form 1 surviving turrets grant `+15%` hull DR each (`70% / 85% / 100%` damage taken), rewarding part destruction; Bomb splash to turrets tuned to `0.35×`.
   - Coupled `EASY / NORMAL / ARCADE` Boss HP (`0.78× / 1.00× / 1.20×`), Bomb damage (`1.15× / 1.00× / 0.88×`), Rest windows (`1.25× / 1.00× / 0.78×`), Dynamic Rank Form 2 cadence tightening, and Loop 2 multipliers (`×1.35 HP`).
   - Added dedicated escalating Form 2 signatures: Stage 1-5 alternating reverse spiral + needle pincer, Stage 1-6 6-wing petal curtain + 5-way sniper, Stage 1-7 18-way needle curtain + vertical shaft pressure (`82→114px`), Stage 1-8 `<25% HP` counter-rotating slow big-orb rage web.

## 3. Automated Verification & Solo OpenGL Benchmark
- **`--headless --verify-all` (now 8 Suites):** `PASS=true`, `0` errors
  - **`[VERIFY_BOSS_BALANCE]`**: `gate_clamp=true`, `cross_phase_lock=true`, `mono_hp=true`, `st5_shinden_f2_rem=0.58`, `st8_shinden_f2_rem=0.79`, `st8_zero_f2_rem=0.86`, `PASS=true`
  - **`[VERIFY_PACING]`**: `easy_px_s=76.7`, `normal_px_s=94.2`, `arcade_px_s=116.5`, `st1_f2_peak_bullets=59`, `diff_order=true`, `st1_readable=true`
  - **`[VERIFY_8STAGE_CAMPAIGN]`**: `stages_cleared=8/8`, `bosses_transformed=8/8`, `peak_bullets=204`, `avg_cpu_ms=0.176 ms`, `p95_cpu_ms=0.205 ms`
- **Solo OpenGL 3.3 Mobile Benchmark (`--sim-device=iphone16 --bench-gl`):**
  - `draw_calls = 40` (`0` extra DC added, `<= 48` target)
  - **`avg_fps = 323.6 FPS`**, `active_enemy = 189`, `active_player = 21`, `PASS=true`
