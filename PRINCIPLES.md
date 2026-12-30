# Design Principles — Strikers 1945 Style (Godot 4.3)

The durable decision rules for `strikers1945-godot`, in strict priority order. When two principles conflict, the earlier one wins. Agents must load this file before proposing tradeoffs. **Humans approve changes to this file.**

## 1. 弹幕可读性与公平判定优先于视觉写实 (Bullet Readability & Fair Hitbox Over Visual Realism)

**Rule:** When bullet visibility or hitbox fairness conflicts with realistic military colors, bright ground detail, or full-sprite collision shapes, we choose 3-ring high-contrast glowing bullets (`#fffae1` white core → `#ff5c18` bright orange mid → `#b81808` dark-red contour), desaturated terrain backdrops, and a compact `4×4` core hitbox at the player fuselage center.
**Because:** At Psikyo bullet speeds (`46–59% H/s`, up to 150+ bullets on screen), players have < 300 ms to read gaps; camouflaged shells or wingtip hits turn skill into unfair deaths.
**Example:** Keep industrial ground (`#9d7b54`) and cloud puffs (`#96999c`) below bullet luminance and surround every enemy bullet with a dark-red outer ring so it remains readable even over sandy ground (rejects proposals like "use realistic metallic-gray cannon shells" or "enable pixel-exact wingtip collision").

## 2. 像素网格与光影统一性优先于单张精细度 (Uniform Texel Density & Lighting Over Per-Asset Flourish)

**Rule:** When adding high-resolution detail, smooth rotation, or per-asset lighting to a single sprite conflicts with maintaining one locked `224×320` pixel grid (`1 logical px = 1 sprite px`, `Nearest` filter) and one top-left directional light (`+13.75%W, +7.50%H` down-right shadow offset), we choose strict pixel-grid and lighting uniformity.
**Because:** Mixed pixel densities (mixels) and inconsistent shadow directions immediately destroy arcade cohesion and make assets look pasted together from unrelated sources.
**Example:** Render all Blender 3D ships with an orthographic (`ORTHO`) top-down camera, downsample via `Image.NEAREST` to exact `art-spec.md` pixel boxes (`28×32` player, `16×16` small enemy, `160×112` Boss), and quantize to the project palette (rejects proposals like "import a crisp 512×512 AI portrait directly as a Sprite2D with linear filtering").

## 3. 稳定 60 FPS 与确定性手感优先于特效堆砌 (Locked 60 FPS & Crisp Feel Over Heavy FX)

**Rule:** When dynamic shaders, heavy real-time 2D lights, or unpooled per-frame node spawning conflict with holding ≥ 58 FPS (target 60 FPS) under peak danmaku (`≥ 150` active bullets), we choose pre-baked sprites, pooled bullets/explosions, and lightweight CanvasItem rendering.
**Because:** A single stutter during a `59% H/s` aimed sniper volley breaks dodge rhythm and destroys arcade feel.
**Example:** Pre-allocate fixed pools for enemy bullets and explosion animations instead of calling `PackedScene.instantiate()` 40 times per second during Boss bursts (rejects proposals like "attach a `PointLight2D` shadow caster to every enemy bullet").

## 4. 实证切片与对照验收优先于批量铺开 (Vertical Slice & Side-by-Side Proof Over Bulk Production)

**Rule:** When producing all 6 fighters and 4+ stages in one pass conflicts with proving one minimal vertical slice (1 player plane + 1 ground tile) end-to-end against side-by-side reference frames, we choose the minimal slice first and iterate one asset per round.
**Because:** Pipeline bugs (wrong scale, mixels, bad palette, broken contrast) multiply 10× if discovered after generating dozens of assets.
**Example:** Complete Round 0 (P-51 5-frame banking + seamless ground tile in Godot, side-by-side verified against `v2_01`/`v2_03`) before modeling any additional fighter or Boss (rejects proposals like "batch-generate all 6 fighters and 8 bosses before opening Godot").

## 5. 单一真相规格优先于代码里拍脑袋改数 (Single Source of Truth Spec Over Ad-Hoc Tuning)

**Rule:** When tweaking sizes, speeds, timers, or colors directly inside scene files conflicts with updating `art-spec.md` and shared data resources (`res://data/`), we update the spec/data source first and drive scenes from it.
**Because:** Hardcoded numbers scattered across `.tscn` and `.gd` files drift out of sync with acceptance criteria and make regression checks impossible.
**Example:** Define bullet speed (`148 px/s` standard, `189 px/s` sniper), scroll speed (`66.6 px/s`), and charge durations (`P-38: 0.5s`, `P-51: 1.5s`) in one Godot Resource / config script mirroring `art-spec.md` (rejects proposals like "tweak bullet speed directly on Boss2's scene instance inspector").

## Changelog

- 2026-12-30 — Initial 5 principles approved & signed off at Checkpoint #2.
