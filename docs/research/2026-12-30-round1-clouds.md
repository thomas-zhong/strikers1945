# Research Acceptance: Round 1 — Translucent Drifting Cloud Parallax Layer (`Z=30`)

- **Date:** 2026-12-30
- **Verdict:** **改完再过 (Adapt → Pass)** — Initial 5-step quantized cloud alpha showed subtle oval banding rings against `v2_01`/`v2_07`; switched to continuous domain-warped multi-octave billowy turbulence (`coverage 35.7%`), re-captured in Godot 4.3, and verified clean depth separation & high bullet-readability headroom.
- **Comparison Artifact:** `strikers1945-godot/reference/compare/round1_slice.png`
- **Godot Live Capture:** `strikers1945-godot/reference/compare/round1_godot_raw.png`

## Principles & Goals Exercised

- **Principle 1 (Bullet Readability Over Realism):** Cloud layer luminance kept muted (`alpha = 0.50`, max cloud pixel `#a6aeb4` compositing softly over `#012339` ocean) so median rendered backdrop stays `#042439` (`15.20:1` vs bullet white core `#fffae1`).
- **Principle 2 (Uniform Texel Density & Top-Left Lighting):** Cloud billows lit from top-left (`#a6aeb4` crest → `#7c868e` mid → `#4a5862` bottom-right underside) on exact `224×320` grid (`TEXTURE_FILTER_NEAREST`).
- **Principle 5 (Single Source of Truth):** Added `CLOUD_SCROLL_SPEED = 95.0`, `CLOUD_ALPHA = 0.50`, `Z_CLOUDS = 30` to `scripts/spec_config.gd`.
- **Goal #1 Progress:** `1/6 → 2/6` visual rounds passed.

## Quantitative Acceptance Results

Method:
- `/usr/bin/python3 strikers1945-godot/tools/gen_clouds_tile.py`
- `/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --path strikers1945-godot -- --capture-round1`

| Metric | Before (Round 0) | After (Round 1 Live) | Spec Target | Pass |
|---|---|---|---|---|
| Parallax speed ratio | `66.6 px/s` (1 layer) | Ocean `66.6 px/s` + Clouds `95.0 px/s` (`1.43×`, `scroll_y=81.71`, `cloud_y=116.55`) | `~95 px/s` (`Z=30`) | PASS |
| Cloud visible coverage | `0%` | **`35.7%`** | `25–45%` wispy veil | PASS |
| Rendered BG median hex | `#012339` (`15.39:1`) | **`#042439` (`15.20:1`)** | `≥ 4.5:1` vs `#fffae1` | PASS |
| Rendered BG max brightness | `#88765a` (`4.18:1`) | `#969083` (`3.03:1` on beach+cloud overlap, mitigated by `#b81808` bullet contour) | Below pure white `#ffffff` | PASS |
| Godot runtime errors | `0` | **`0`** (`save_err=0`, exit code `0`) | `0` errors | PASS |

## Next Round Recommendation (Pending Checkpoint #3 Approval)

- **Round 2 (Bullets & High-Speed Danmaku Pool):** Implement pooled enemy bullets (`capacity = 512`, `Z=70`) with locked 3-ring `8×8 px` orb (`#fffae1` white core + `#ff5c18` orange mid + `#b81808` dark-red contour) + `5×9 px` needle + `12×12 px` heavy orb at exact measured Psikyo speeds (`148 px/s` radial, `189 px/s` aimed sniper), plus P-51 primary twin laser + straight missiles (`Z=50`). Side-by-side compare against `v2_03_trainyard_danmaku.png` & `v2_06_space_geometric_bullets.png` and verify `≥ 150` simultaneous bullets at `≥ 58 FPS`!
