# Research Acceptance: Round 0 — Minimal Falsifying Vertical Slice (P-51 + Ocean Backdrop)

- **Date:** 2026-12-30
- **Verdict:** **通过 (Adopt)** — Pipeline (`Blender 4.0.2 ORTHO → PIL Nearest/Palette → Godot 4.3 Live Viewport`) proven end-to-end; all `art-spec.md` numeric tolerances and `PRINCIPLES.md` guardrails met.
- **Comparison Artifact:** `strikers1945-godot/reference/compare/round0_slice.png`
- **Godot Live Capture:** `strikers1945-godot/reference/compare/round0_godot_raw.png`

## Principles & Goals Exercised

- **Principle 2 (Uniform Texel Density & Top-Left Lighting):** Both P-51 (`28×32`) and ocean tile (`224×320`) render on one exact `224×320` pixel grid (`TEXTURE_FILTER_NEAREST`, 0 mixels), with consistent top-left key light and down-right altitude shadow (`+24, +19 px`, `alpha 0.55`).
- **Principle 4 (Vertical Slice Over Bulk Production):** Built and verified 1 fighter + 1 seamless ocean tile before scaling up.
- **Principle 5 (Single Source of Truth):** All viewport, scroll speed (`66.6 px/s`), shadow offset, and Z-order constants live in `scripts/spec_config.gd`.
- **Goal #1 Progress:** `1/6` visual rounds passed (baseline `0/6` → `1/6`).

## Iteration Log (Empirical Fixes Caught Before Passing)

1. **Asset Polish Pass:** Initial visual inspection caught over-exposed P-51 wing highlights (`exposure = 0.25`) washing out invasion stripes/olive strip, and polar `sin(ang)` island height creating radial center spokes on `bg_ocean_tile.png`. Adjusted Blender exposure (`-0.45`) + deeper metallic alloy shaders and replaced polar islands with organic Gaussian metaball + periodic fBM noise (vertical seam avg RGB diff dropped `6.93 → 2.59`).
2. **GDScript Cold-Start Fail-Fast Catch:** Initial headless run caught unresolved `class_name SpecConfig` (no prior `.godot/` cache) and untyped `floor()`. Switched to explicit `const SpecConfig = preload("res://scripts/spec_config.gd")` and typed `floorf()`, achieving zero errors/warnings on clean launch.

## Quantitative Acceptance Results (`art-spec.md`)

Method:
- `/usr/bin/blender --background --python strikers1945-godot/tools/render_p51_blender.py`
- `/usr/bin/python3 strikers1945-godot/tools/postprocess_p51.py`
- `/usr/bin/python3 strikers1945-godot/tools/gen_ocean_tile.py`
- `/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --path strikers1945-godot -- --capture-round0`

| Metric | Measured Result | Spec Target / Tolerance | Pass |
|---|---|---|---|
| Godot live viewport | `224 × 320` | `224 × 320` (`Nearest`) | PASS |
| P-51 level-flight bbox | `28 × 28 px` (**`12.50% W × 8.75% H`**) | `11.0%–14.0% W` (ref `12.22% W`) | PASS |
| P-51 banking symmetry | `24 / 26 / 28 / 26 / 24 px` (`-30°..+30°`) | 5 symmetric tilt frames | PASS |
| P-51 alpha binarity | `{0, 255}` | Binary (0 edge halo) | PASS |
| P-51 unique colors | `10` colors | `≤ 16` cohesive palette | PASS |
| Ocean backdrop median hex | `#012339` | `#012339` (measured `v2_02`) | PASS |
| Bullet-core contrast vs BG median | **`15.39 : 1`** (worst sand pixel `4.18 : 1`) | `≥ 4.5 : 1` + dark-red bullet rim | PASS |
| Seamless vertical seam diff | `2.59` avg RGB diff at `y=0↔319` | Visually seamless (`scroll_y=82` verified) | PASS |
| Godot runtime errors | `0` (`save_err=0`, exit code `0`) | `0` errors | PASS |

## Next Round Recommendation (Pending Checkpoint #3 Approval)

- **Round 1:** Add translucent drifting cloud parallax layer (`Z=30`, `~95 px/s`, muted `#96999c` max brightness) + verify side-by-side against `v2_01_clouds_shadow_boss.png` and `v2_07_ocean_clouds_combat.png`.
