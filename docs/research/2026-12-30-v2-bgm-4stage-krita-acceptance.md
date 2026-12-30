# Empirical Acceptance Report — v2 BGM, 4-Stage Campaign & Krita MCP Assets

**Date:** 2026-12-30  
**Scope:** `strikers1945-godot/` v2 upgrade (10× dense storyboards, 6 original stereo OPL4 `.ogg` BGM tracks + `MusicManager`, 4-stage campaign `1-1..1-4` with 3 new seamless terrains & 3 new 2-form Blender bosses, Krita 5.3.5 MCP layered rotatable tank `tank_body` + `tank_turret`).  
**Verdict:** **Adopt** — All automated verification gates, visual side-by-side inspections, audio playback audits, and repository guardrails passed cleanly.

---

## 1. Guiding Principles Applied

- **Principle 1 (弹幕可读性与公平判定优先于视觉写实):** Every new stage terrain (`bg_stage2_arctic.png`, `bg_stage3_trainyard.png`, `bg_stage4_desert.png`) was luminance-capped so 3-ring glowing bullets retain high contrast even on brown railway/desert ground (`16.23:1`, `9.18:1`, `8.76:1`).
- **Principle 2 (像素网格与光影统一性优先于单张精细度):** All 3 new 2-form Blender bosses (`boss2`–`boss4`) used locked `ORTHO` camera + top-left directional lighting + `Image.NEAREST` downsampling; Krita 5.3.5 MCP `tank_body.kra` (`28×32`) and `tank_turret.kra` (`18×24`) were authored pixel-aligned on the same `224×320` grid with binary `[0, 255]` alpha and unified `assets/palette.txt`.
- **Principle 3 (稳定 60 FPS 与确定性手感优先于特效堆砌):** Full 4-stage campaign + Stage 1-4 Form 2 peak danmaku (`244` active bullets) holds **`0.155 ms/frame`** avg CPU (`0.290 ms` p95 = `0.93%` of 60 FPS budget) using pre-allocated pools and dual-player `MusicManager` crossfade.
- **Principle 4 (实证切片与对照验收优先于批量铺开):** Caught and fixed a silent Krita MCP `krita_draw_raster` parameter trap (`w`/`h` vs `width`/`height` causing blank PNGs) via static alpha/color audit before Godot integration, and verified all 4 live OpenGL stages side-by-side against `striker2.mp4` keyframes.
- **Principle 5 (单一真相规格优先于代码里拍脑袋改数):** All 4 stages' backdrops, cloud alphas, BGM keys, enemy wave timings, Boss HP, and attack styles live exclusively in `scripts/stage_catalog.gd`, and `krita-assets.md` was unified with `strikers1945-godot`'s `224×320` spec while keeping root `strikers1945.html` (`360×640`) strictly sealed.

---

## 2. Reproducible Verification Commands & Measured Results

### A. Automated Headless Full Campaign & Performance Suite (`--verify-all`)
```bash
/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --headless \
  --path /home/thomas/Workspaces/helloworld/strikers1945-godot -- --verify-all
```
**Observed Output (Exit Code `0`, `0` Godot errors/warnings):**
```text
[VERIFY_BGM] loaded_ogg_tracks=6/6
[VERIFY_CORE_RULES] rule1=true rule2=true rule3=true
[VERIFY_4STAGE_CAMPAIGN] stages_cleared=4 bosses_transformed=4/4 victory=true \
  bgm_tracks_played=["stage1", "boss", "clear", "stage2", "stage3", "stage4"] \
  krita_tank_turret_aims=6885 peak_bullets=244 avg_cpu_ms=0.155 p95_cpu_ms=0.29 clean_restart=true
[VERIFY_ALL_SUMMARY] PASS=true
```

### B. Live OpenGL 3.3 Captures (Sequential GPU Renders, NVIDIA GeForce GT 650M)
```bash
G=/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64
P=/home/thomas/Workspaces/helloworld/strikers1945-godot
$G --path $P -- --capture-stage1 && $G --path $P -- --capture-stage2 && \
$G --path $P -- --capture-stage3 && $G --path $P -- --capture-stage4
```
- Stage `1-1` (`v2_stage1_godot_raw.png`): `224×320`, `save_err=0`, `active_enemy=40`, `boss_state=2` (Form 1 Sky Fortress + Krita Tanks + Gold Bar)
- Stage `1-2` (`v2_stage2_godot_raw.png`): `224×320`, `save_err=0`, `active_enemy=194`, `boss_state=4` (Form 2 Amphibious Mech + Dense Danmaku + Krita Tanks)
- Stage `1-3` (`v2_stage3_godot_raw.png`): `224×320`, `save_err=0`, `active_enemy=40`, `boss_state=2` (Form 1 Rail Battleship + Krita Tanks + Gold Bar)
- Stage `1-4` (`v2_stage4_godot_raw.png`): `224×320`, `save_err=0`, `active_enemy=223`, `boss_state=4` (Form 2 Twin-Rotor Gunship + Dense Danmaku + Krita Tanks)
- Side-by-side proof images visually inspected at high resolution:
  - `reference/compare/v2_4stages_live.png`
  - `reference/compare/v2_vs_ref_comparison.png`
  - `reference/compare/krita_tank_preview.png`

### C. Asset & Krita 5.3.5 MCP Audit
- **Krita 5.3.5 MCP Bridge (`1.5.5`, port `5678`)**: Genuine layered `.kra` files authored with 4 unmerged layers (`base`, `shade`, `highlight`, `outline`, deleted opaque `"背景"`):
  - `assets/krita/tank_body.kra` → `assets/sprites/tank_body.png`: `28×32`, RGBA, binary alpha `[0, 255]`, transparent corners, 9 colors.
  - `assets/krita/tank_turret.kra` → `assets/sprites/tank_turret.png`: `18×24`, RGBA, binary alpha `[0, 255]`, transparent corners, 10 colors, barrel aligned `+Y` for 360° tracking (`6,885` aim updates verified in `--verify-all` and visually confirmed aiming diagonally at P-51 in all 4 stage screenshots).
- **Blender 4.0.2 Campaign Bosses (`boss2`–`boss4`)**:
  - `boss2_form1.png` (`136×95`, `60.7% W`) → `boss2_form2.png` (`134×101`, `59.8% W`)
  - `boss3_form1.png` (`136×96`, `60.7% W`) → `boss3_form2.png` (`136×99`, `60.7% W`)
  - `boss4_form1.png` (`136×102`, `60.7% W`) → `boss4_form2.png` (`140×89`, `62.5% W`)
- **Stage Backdrops**:
  - `bg_stage2_arctic.png`: `224×320`, `seam_diff=2.98`, median `#011e32`, bullet contrast `16.23:1`
  - `bg_stage3_trainyard.png`: `224×320`, median `#524230`, bullet contrast `9.18:1`
  - `bg_stage4_desert.png`: `224×320`, `seam_diff=3.64`, median `#584430`, bullet contrast `8.76:1`

---

## 3. Before / After Metric Table & Guardrails

| Metric | Before (v1) | After (v2) | Guardrail / Status |
|---|---:|---:|---|
| Playable Campaign Stages | 1 (`1-1`) | **4** (`1-1`..`1-4` + `RESULT` + `VICTORY`) | SSOT `StageCatalog`, clean restart `true` |
| Unique 2-Form Transforming Bosses | 1 (`boss1`) | **4** (`boss1`–`boss4`, 4/4 transformed) | `59.8–62.5% W`, 0 mixels, top-left shadows |
| Original Stereo OPL4 BGM Tracks | 0 | **6 `.ogg` + `warning.wav`** (`6/6` loaded & played) | 100% original synthesis, `M` mute + crossfade |
| Krita 5.3.5 MCP Layered Assets | 0 | **2 `.kra` → 2 `.png`** (`tank_body` + `tank_turret`) | Binary alpha `[0, 255]`, `6,885` live turret aims |
| Peak Active Enemy Bullets | 249 (Stage 1-1) | **244** (Stage 1-4 Form 2) | Target `≥ 150` — **PASS** |
| Simulation CPU Cost (300-tick Peak) | 0.186 ms avg / 0.323 ms p95 | **0.155 ms avg / 0.290 ms p95** | `< 1%` of 16.67 ms 60 FPS frame budget — **PASS** |
| Terrain Bullet Contrast (Min across 4 stages) | 15.20:1 (Ocean) | **8.76:1** (Desert) – **16.23:1** (Arctic) | High contrast readable across all 4 biomes — **PASS** |
| Root HTML5 v2 (`strikers1945.html`) Isolation | Sealed (`07:21` mtime) | **Untouched** (`0` edits in v2) | Gitignored `reference/`, `.godot/`, `*cookies*.txt` — **PASS** |
