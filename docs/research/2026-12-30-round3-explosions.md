# Research Acceptance: Round 3 — Pooled 4-Stage Explosions (`Z=60`) & Hit-Flash (`0.06s`)

- **Date:** 2026-12-30
- **Verdict:** **改完再过 (Adapt → Pass)** — 4-stage fireball-to-smoke sheets (`0.37s` small `24×24×8`, `0.70s` large `56×56×12`, `0.08s` hit spark `10×10×3`) and `hit_flash.gdshader` (`0.06s` solid white) verified live in Godot 4.3 at `Z=60` cleanly beneath `Z=70` enemy bullets (`265` bullets + `6` simultaneous explosions, `0` errors). Visual inspection caught stray noise specks in ignition frames `0–1`; gated turbulence by `field > 0.04` radial mask and re-generated clean sheets.
- **Comparison Artifact:** `strikers1945-godot/reference/compare/round3_slice.png`
- **Goal #1 Progress:** `3/6 → 4/6` visual rounds passed.
