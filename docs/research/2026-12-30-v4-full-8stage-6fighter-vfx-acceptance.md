# Empirical Acceptance Report — Milestone v4 (Phase A + B + C Full `striker2.mp4` 8-Stage & 6-Fighter VFX Alignment)

**Date:** 2026-12-30  
**Scope:** Complete execution of all three remediation phases from `docs/research/2026-12-30-gap-audit-striker2-stages-and-vfx.md`:
- **Phase A:** 6 distinct pixel-art main-shot sprites, 2-frame pixel muzzle flash, on-plane charging telegraph + ready flash, **real 4-wingman charge choreography** across all 6 fighters (`p38_lock` green lasers, `p51_shield` 4-frame pixel wheel + bullet-clear sparks, `spit_fork` overhead V-crest napalm, `bf109_orbit` orbiting boss-focus emerald stream, `zero_rush` forward point-blank bomblet barrage, `shinden_sweep` wide lateral rocket/jade sweep), and pure pixel-art bomb spritesheets (zero flat vector placeholders).
- **Phase B:** Authentic `MISSION 1–4` briefing cards, multi-act terrain transitions (`1-1` coastal bay → cloud ocean, `1-4` ruined urban city → desert), story landmark props (`1-2` surfacing white submarine, `1-3` diagonal overpass armored train + white smoke-burst boss transform), and remodeled Blender 4.0.2 ORTHO `boss1–boss4` silhouettes matching `striker2.mp4`.
- **Phase C:** Complete Loop 1 Stages `1-5..1-8` (`DESERT BASE`, `DAM & RIVER`, `DARK HANGAR`, `SPACE & CORE` + atmospheric re-entry sky), 4 new 2-form Blender bosses (`boss5–boss8`), 5 new stereo OPL4 `.ogg` BGM tracks (`bgm_stage5..8.ogg` + `bgm_final_boss.ogg` = `11/11`), and God Mode `1..8` stage warp + `N` boss warp shortcuts.

**Verdict:** **Adopt** — All automated verification gates, high-resolution live OpenGL visual inspections, and guardrails passed cleanly.

---

## 1. Reproducible Verification Command & Output

```bash
/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --headless \
  --path /home/thomas/Workspaces/helloworld/strikers1945-godot -- --verify-all
```
**Observed Output (Exit Code `0`, `0` Godot warnings/errors):**
```text
[VERIFY_MENUS_AND_ROSTER] menu_flow=true fighters_loaded=6/6
[VERIFY_GOD_MODE] invincible=true
[VERIFY_6FIGHTERS_ARSENAL] charges=6/6 bombs=6/6 p38_homing_steers=262
[VERIFY_BGM] loaded_ogg_tracks=11/11
[VERIFY_CORE_RULES] rule1=true rule2=true rule3=true
[VERIFY_8STAGE_CAMPAIGN] stages_cleared=8/8 bosses_transformed=8/8 victory=true \
  bgm_tracks_played=11/11 wingman_choreo_ticks=680 krita_tank_turret_aims=11527 \
  peak_bullets=303 avg_cpu_ms=0.241 p95_cpu_ms=0.401 clean_restart=true
[VERIFY_ALL_SUMMARY] PASS=true
```

---

## 2. Before / After Alignment Metrics & Guardrails

| Metric | Before (v3) | After (v4: Phase A+B+C) | Guardrail / Status |
|---|---:|---:|---|
| Playable Loop 1 Campaign Stages | 4 (`1-1..1-4`) | **8 (`1-1..1-8` + `MISSION 1–8` + `RESULT` + `ALL CLEAR!`)** | 100% `StageCatalog` SSOT — **PASS** |
| Authentic 2-Form Blender Bosses | 4 boxy bosses (1 mismatched Form 2) | **8/8 `striker2.mp4`-aligned Bosses (16 forms)** | Zero mixels, ORTHO top-left light — **PASS** |
| Original Stereo OPL4 `.ogg` BGM Tracks | 6 (`stage1..4, boss, clear`) | **11 (`stage1..8, boss, final_boss, clear`)** | `11/11` loaded & played — **PASS** |
| Per-Fighter Main-Shot Pixel Sprites | 1 shared `6×14` sprite | **7 distinct high-energy plasma bolts + muzzle flash** | `TEXTURE_FILTER_NEAREST` — **PASS** |
| Real 4-Wingman Charge Choreography | 1/6 (5 used flat `draw_line`) | **6/6 real wingman formations + charge halo** (`680` choreo ticks) | Zero flat vector placeholders — **PASS** |
| Pure Pixel-Art Bomb VFX | 2 sprites + 4 flat vectors | **6/6 animated pixel spritesheets / squadrons** | Uniform pixel grid (Principle #2) — **PASS** |
| Peak Active Enemy Bullets (Final Boss 8) | 249 (Stage 1-4) | **303** (Stage 1-8 Alien Core Form 2) | Target `≥ 150` — **PASS** |
| 300-Tick Peak Simulation CPU | 0.217 ms avg / 0.364 ms p95 | **0.241 ms avg / 0.401 ms p95** | **`1.45%`** of 60 FPS frame budget — **PASS** |
| Live Visual Proofs Inspected | 3 sheets | `v4_phaseA_6fighters_vfx.png`, `v4_all8_bosses_preview.png`, `v4_all8_stages_live.png`, `v3_mission_godot_raw.png` | High-res visual inspection passed — **PASS** |
| Sealed Root HTML5 (`strikers1945.html`) | Untouched | **Untouched** (`0` edits) | Gitignore hygiene clean — **PASS** |
