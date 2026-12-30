# Design Principles — Strikers 1945 Style (Godot 4.3)

The durable decision rules for `strikers1945-godot`, in strict priority order. When two principles conflict, the earlier one wins. Agents must load this file before proposing tradeoffs. **Humans approve changes to this file.**

## 1. 弹幕可读性与公平判定优先于视觉写实 (Bullet Readability & Fair Hitbox Over Visual Realism)

**Rule:** When bullet visibility or hitbox fairness conflicts with realistic military colors, bright ground detail, or full-sprite collision shapes, we choose 3-ring high-contrast glowing bullets (`#fffae1` white core → `#ff5c18` bright orange mid → `#b81808` dark-red contour), desaturated terrain backdrops, and a compact `4×4` core hitbox at the player fuselage center.
**Because:** At Psikyo bullet speeds (`46–59% H/s`, up to 150+ bullets on screen), players have < 300 ms to read gaps; camouflaged shells or wingtip hits turn skill into unfair deaths.
**Example:** Keep industrial ground (`#9d7b54`) and cloud puffs (`#96999c`) below bullet luminance and surround every enemy bullet with a dark-red outer ring so it remains readable even over sandy ground (rejects proposals like "use realistic metallic-gray cannon shells" or "enable pixel-exact wingtip collision").

## 2. 电影级写实科幻 PBR 与统一 4× HD 密度优先于单张拼凑 (Cinematic Sci-Fi PBR & Uniform 4× HD Density Over Mismatched Fluff)

**Rule:** Maintain unified `4× HD` logical-to-texel density (`ASSET_SCALE = 4.0`, `canvas_items`, `expand`, `LINEAR`, MSDF typography) and consistent top-left directional lighting (`+13.75%W, +7.50%H` shadow offset), while embracing full cinematic 3D realism: Blender Cycles `AgX` tone mapping, subtle telephoto 3D relief (`PERSP` 115–130mm), procedural Star Trek Aztec hull paneling + AO crevice wear + micro-greebles + illuminated deck windows, Cycles Compositor `FOG_GLOW` / restrained Anamorphic `STREAKS`, and physical rim lights instead of cartoon dark outlines.
**Because:** Clean untextured blocks with dark cartoon outlines look like plastic toys on 460 PPI OLED screens, whereas unified `AgX` PBR + micro-scale cues create true blockbuster sci-fi presence without breaking visual cohesion.
**Example:** Render all 16 Boss forms, 6 fighters, enemies, and key sci-fi backdrops through the shared `tools/blender_scifi_pbr.py` Cycles `AgX` material & lighting rig with separate `*_emissive.png` glow passes for Godot runtime Additive pulsing (rejects proposals like "mix cartoon black-outlined pixel blocks with photorealistic AI renders").

## 3. 稳定 60+ FPS 与轻量电影光学层优先于重型全屏后处理 (Locked 60+ FPS & Surgical Optical Layers Over Heavy Full-Screen Post-FX)

**Rule:** Hold `>= 60 FPS` (target `60–120 FPS` ProMotion, `<= 48` OpenGL draw calls under peak `>= 150` danmaku) on iPhone 16 & Android by baking 90% of cinematic lighting/reflections/glare offline in Blender Cycles and spending only a small runtime budget (`+2–5` DC) on high-impact optical layers (Boss Additive emissive pulse, Boss deflector-shield hit shader, Additive energy VFX) plus ETC2/ASTC VRAM compression.
**Because:** Full-screen `WorldEnvironment` 2D bloom or per-bullet `PointLight2D` wrecks mobile fill-rate and washes out danmaku readability, whereas offline PBR + surgical Additive layers deliver true movie polish at `100+ FPS`.
**Example:** Use a shared `BLEND_MODE_ADD` emissive sprite on Bosses (`+1` DC) and a lightweight `boss_scifi.gdshader` deflector ripple (`+0` DC) instead of real-time 2D normal-mapped dynamic lights on 200 bullets.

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
- 2026-12-30 — Principle #2 upgraded to unified 4× HD Texel Density (`canvas_items`, `ASSET_SCALE = 4.0`, MSDF HUD) and Principle #3 raised to 60+ FPS (60–120 Hz mobile ProMotion) per explicit user approval for Plan A (iPhone 16 & Android HD Edition).
- 2026-12-30 — Principle #2 & #3 adjusted per explicit user approval to unlock Star Trek–style cinematic sci-fi realism: Blender Cycles `AgX` PBR (Aztec hull paneling, AO crevices, meso/micro greebles, illuminated windows, telephoto 3D relief, Compositor Fog Glow + Anamorphic Streaks, no cartoon outlines) + lightweight mobile runtime optical layers (`<= 48` DC, `>= 60 FPS`).
