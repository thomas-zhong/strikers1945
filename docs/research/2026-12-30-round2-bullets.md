# Research Acceptance: Round 2 — High-Speed Pooled Danmaku (`Z=70`) & P-51 Firepower (`Z=48`)

- **Date:** 2026-12-30
- **Verdict:** **通过 (Adopt)** — All bullet readability, scale, speed (`148 px/s` radial, `189 px/s` sniper), peak density (`294` simultaneous enemy bullets), zero-GC performance (`0.169 ms/frame`), and zero-leak clear guardrails passed cleanly.
- **Comparison Artifact:** `strikers1945-godot/reference/compare/round2_slice.png`
- **Godot Live Capture:** `strikers1945-godot/reference/compare/round2_godot_raw.png`

## Principles & Goals Exercised

- **Principle 1 (Bullet Readability & Fair Hitbox Over Realism):** Every enemy bullet uses 3-ring construction (white core + vivid mid glow + dark contour `#b81808`/`#084c8a`/`#8a084c`) on `Z=70` strictly above clouds (`Z=30`), player fire (`Z=48`), and player (`Z=50`); verified crisp on both `#012339` ocean and `#969083` brightest cloud/sand swatch. Player keeps visible `4×4 px` core hitbox at fuselage center.
- **Principle 3 (Locked 60 FPS Over Heavy FX):** `scripts/bullet_pool.gd` uses pre-allocated `PackedByteArray`/`PackedVector2Array` pools (`512` enemy + `128` player) rendered in a single `Node2D._draw()` pass (`0` per-frame node allocations).
- **Goal #1 Progress:** `2/6 → 3/6` visual rounds passed.
- **Goal #2 & Subsystem Bullet Pool Progress:** Peak `294` enemy bullets (`≥ 150` target met), `0.169 ms/frame` avg CPU (`p95 = 0.290 ms`), `clear_all()` `272 → 0` (`0` leaked slots), `0` runtime errors.

## Quantitative Acceptance Results

Methods:
- `/usr/bin/python3 strikers1945-godot/tools/gen_bullets.py`
- `/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --headless --path strikers1945-godot -- --bench-round2`
- `/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --path strikers1945-godot -- --capture-round2`

| Metric | Measured Result | Spec / Goal Target | Pass |
|---|---|---|---|
| Enemy orb size | `8 × 8 px` (**`3.57% W`**), 1:1 square pixel | `3.0%–4.2% W` (ref `3.89% W`) | PASS |
| Enemy needle / big orb | `5 × 9 px` / `12 × 12 px` | `5×9 px` / `12×12 px` | PASS |
| Player core hitbox | `4 × 4 px` | `≤ 6×6 px` (spec `4×4 px`) | PASS |
| Bullet speeds (`spec_config.gd`) | Radial `148 px/s` (`46.4% H/s`), Sniper `189 px/s` (`59.1% H/s`) | `130–165` / `175–210 px/s` | PASS |
| Peak simultaneous enemy bullets | **`294`** (300-frame avg **`273.6`**; capture frame **`258`**) | `≥ 150` (pool cap `512`) | PASS |
| CPU update cost @ peak danmaku | **`0.169 ms/frame`** avg (**`1.02%`** of 60 FPS budget), p95 **`0.290 ms`** | `<< 16.67 ms` (`≥ 58 FPS`) | PASS |
| Bomb / shield clear pool leak check | `cleared = 272 → after_clear = 0` | `0` leaked slots | PASS |
| Godot runtime errors | **`0`** (`save_err=0`, exit code `0`) | `0` errors | PASS |

*(Note: Direct X11 GPU swap was throttled to 1 Hz by NVIDIA 470 driver while display is blanked/DPMS-off; deterministic 300-tick headless CPU profiling + GPU viewport capture isolated engine performance accurately.)*

## Next Round Recommendation (Pending Checkpoint #3 Approval)

- **Round 3 (Explosions & Hit-Flash Feedback, `Z=60`):** Implement pooled multi-stage arcade explosion sprite animations (`0.37 s` small enemy blast + `0.70 s` large bomber blast matching `explosion_strip.png` four-stage `#faf7ad → #fbf081 → #ff5c18 → #5c1a14` fire-to-smoke decay) + `0.06 s` solid-white hit-flash shader/modulate, verified side-by-side against `v2_05_mega_explosion_blast.png`, `v2_07_ocean_clouds_combat.png`, and `explosion_strip.png`!
