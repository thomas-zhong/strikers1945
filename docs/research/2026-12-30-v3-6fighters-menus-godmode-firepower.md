# Empirical Analysis & Acceptance — 6-Fighter Arsenal, Title/Select Screens & God Mode (`v3`)

**Date:** 2026-12-30  
**Verdict:** **Adopt** — Empirically clarified the exact aircraft count in `striker.mp4` (**6 playable aircraft**, not 8), extracted the narrator's exact DPS/Charge/Bomb table (`05:27`), implemented all 6 aircraft with authentic differentiated missiles/charges/bombs, added arcade Title & 6-Plane Select screens plus God Mode (`G`) with stage/boss warp shortcuts, and passed full headless + OpenGL live inspection.

---

## 1. Empirical Verification of `striker.mp4` Roster Count

- **Question:** Does `striker.mp4` introduce 8 playable aircraft?
- **Primary Evidence (`reference/audio.mp3` @ `00:20`, `keyframes/01_select_6planes_p51.png`, `keyframes/15_damage_table_full.png` @ `05:27`):**
  - At `00:20`, the narrator explicitly states: *"投币进入游戏会有**六架飞机**可以选择"* (**6 playable aircraft** in *Strikers 1945 I*: `P-38`, `P-51`, `Spitfire`, `Bf-109`, `A6M Zero`, `J7W Shinden`).
  - The number **8** in `striker.mp4` corresponds to the **8 stages / 8 bosses** reviewed from `06:20` to `14:50`.
  - All **6 authentic aircraft** are now modeled in Blender 4.0.2 (`ORTHO`, 5 banking angles) and integrated via Single-Source-of-Truth `scripts/fighter_catalog.gd` (adding 2 extra *Strikers 1945 II* planes later to reach 8 would require only appending 2 entries to `FighterCatalog`).

---

## 2. Empirical Firepower & Missile Analysis (`striker.mp4` @ `05:27` vs Implemented `strikers1945-godot`)

| Aircraft | Base DPS | Max LV.4 DPS | Charge Power / Time | Bomb Power | Sub-Weapon / Missile Mechanic | Implemented in `strikers1945-godot` (`v3`) |
|---|---:|---:|---:|---:|---|---|
| **P-38 Lightning** | `1.00` | `3.55` | `0.14` / **`0.5s`** | `7.48` | Homing Missiles; stationary wingman lock; small-radius high-damage 1-Ton Bomb | `PLAYER_HOMING` real steering (`338` steers in test), `0.5s` Wingman Lock, localized `ONE-TON` blast |
| **P-51 Mustang** | `1.03` | `4.84` | `3.24` / `1.5s` | `5.48` | Straight forward rockets; **bullet-clearing spinning shield**; B-29 carpet bombing | `PLAYER_MISSILE`, `1.5s` bullet-clearing Spin Shield, 3-plane `B-29` full-screen clear |
| **Spitfire Mk-IX** | `1.05` | `3.79` | `3.98` / `0.6s` | `7.40` | Thermal/Napalm missiles (sustained burn); overhead fork burst; **Flame Blade** pillar | `PLAYER_NAPALM` (`2×` burn damage), `0.6s` Fork Burst, vertical `FLAME BLADE` fire column |
| **Bf-109 G-6** | **`1.08`** | `1.65` | `10.04` / `0.9s` | `4.25` | Auto-targeting wingman guns; **orbiting boss-focused charge**; Stuka dive-bombers | `autoaim` live enemy/boss lock-on, `0.9s` Orbit Focus high-DPS ring, 5-plane `STUKA` raid |
| **A6M5 Zero** | `1.05` | **`6.78`** | `4.34` / `0.7s` | `4.49` | **Short-range ultra-high-damage mini-bombs** (highest point-blank DPS); rush barrage; longest **Kamikaze** invuln | `PLAYER_ZERO_BOMB` (`3×` damage, `0.36s` / `~96px` point-blank range), `0.7s` Rush Barrage, `2.65s` `KAMIKAZE` hurricane |
| **J7W1 Shinden** | **`1.08`** | `3.19` | **`11.66`** / `1.2s` | **`19.23`** | Heavy straight rockets (slower cadence, high per-shot dmg); wide lateral sweep; **True Katana** mega-slash | `PLAYER_HEAVY_ROCKET` (`2×` damage), `1.2s` Twin-Side Wide Sweep, `TRUE KATANA` (`38` tick burst slash) |

**Key Firepower Insights:**
- **Why v2 felt uniform before this upgrade:** In v2, only P-51 and P-38 existed, both fired flat `dmg=1` straight shots, and `LV.1→LV.4` did not scale main vulcan spread/streams.
- **What v3 fixes:** `BulletPool` now tracks per-projectile `_dmg` and `_life` plus active target steering (`PLAYER_HOMING`), main vulcan scales across `LV.1→LV.4` (`twin_center`, `twin_tight`, `spread_fan`, `wide_fan`, `heavy_pierce`), and every fighter has visually unique missile sprites (`bullet_homing_missile.png`, `bullet_napalm_missile.png`, `bullet_zero_bomb.png`, `bullet_heavy_rocket.png`), charge effects, and bombs.

---

## 3. Reproducible Verification & Measured Results

```bash
/home/thomas/apps/godot/Godot_v4.3-stable_linux.x86_64 --headless \
  --path /home/thomas/Workspaces/helloworld/strikers1945-godot -- --verify-all
```
**Observed Output (Exit Code `0`, `0` Godot warnings/errors):**
```text
[VERIFY_MENUS_AND_ROSTER] menu_flow=true fighters_loaded=6/6
[VERIFY_GOD_MODE] invincible=true
[VERIFY_6FIGHTERS_ARSENAL] charges=6/6 bombs=6/6 p38_homing_steers=338
[VERIFY_BGM] loaded_ogg_tracks=6/6
[VERIFY_CORE_RULES] rule1=true rule2=true rule3=true
[VERIFY_4STAGE_CAMPAIGN] stages_cleared=4 bosses_transformed=4/4 victory=true \
  bgm_tracks_played=["stage1", "boss", "clear", "stage2", "stage3", "stage4"] \
  krita_tank_turret_aims=6885 peak_bullets=249 avg_cpu_ms=0.217 p95_cpu_ms=0.364 clean_restart=true
[VERIFY_ALL_SUMMARY] PASS=true
```
- **Visual Proofs Inspected at High Resolution:**
  - `reference/compare/all_6_fighters_preview.png` (all 6 Blender ORTHO silhouettes at 6× nearest)
  - `reference/compare/v3_title_select_godmode.png` (live OpenGL Title Screen, 6-Plane Select Screen with J7W1 Shinden & empirical stat bars, and God Mode live Shinden Wide Sweep combat).
- **Guardrails:** `0.217 ms/frame` avg CPU (`1.30%` of 60 FPS budget) at `249` peak active enemy bullets; `0` mixels; root `strikers1945.html` untouched.
