# Empirical Gap Audit — `striker2.mp4` Stages/Bosses & 6-Fighter Firepower/Charge VFX

**Date:** 2026-12-30  
**Trigger:** User audit request comparing current `strikers1945-godot` (`v3`) against primary reference recordings `reference/striker2.mp4` (Loop 1, 8 stages `00:00–16:36`) and `reference/striker.mp4` (6-fighter showcase `00:22–03:28`).  
**Primary Visual Evidence Inspected:**
- `reference/storyboards/stage_1-1.png` .. `stage_1-5_to_1-8.png` (498 frames @ 2s from `striker2.mp4`)
- `reference/compare/audit_6fighters_vfx_ref.png` (18-frame `6×3` VFX grid from `striker.mp4`)
- `reference/compare/v2_vs_ref_comparison.png`, `reference/compare/v3_title_select_godmode.png`

---

## 1. Executive Verdict

**Honest Assessment: Medium-Low Fidelity on Stage Narrative & Weapon/Charge VFX (Overall Alignment ~35%).**  
Core arcade rules, 60 FPS pooling (`0.217 ms/frame`), 6 aircraft silhouettes, and OPL4 BGM are solid, **but two major areas are NOT aligned with `striker2.mp4` / `striker.mp4`**:
1. **Stage Progression, Plot & Boss Archetypes (`striker2.mp4`):** Currently only 4 stages with single-loop backdrops, 18–20s mini-timelines, and similar rectangular bosses — missing `MISSION` briefing cards, multi-segment terrain storytelling, authentic `striker2.mp4` Boss 1–4 silhouettes/forms, and Stages `1-5` through `1-8`.
2. **Per-Fighter Firepower, Wingman Charge Animation & Bomb VFX (`striker.mp4` / `striker2.mp4`):** All 6 fighters share one tiny vulcan sprite, lack muzzle flashes & charging telegraphs, and 5 of 6 charge attacks use abstract `draw_line()` / `draw_arc()` placeholders instead of moving the actual 4 wingmen into formation and firing pixel-art energy streams.

---

## 2. Detailed Gap Matrix — `striker2.mp4` 8 Stages & Bosses

| Stage | `striker2.mp4` Real Story Beats & Landmarks | `striker2.mp4` Real Boss (Form 1 → Form 2) | Current `strikers1945-godot` (`v3`) | Alignment & Gap |
|---|---|---|---|---|
| **1-1** (`00:03–01:56`) | `MISSION 1` briefing card → 3-act scroll (coastal cliffs/bay → cloud fortress islands → high clouds) + 4-engine white bomber mid-boss | **Wide twin-hull green Flying Boat (`BVUM1 TypeD`, ~90% W)** → **Twin-winged crimson/olive Sky Mecha** (detachable wing pods, enraged red rush) | Single ocean loop tile, 18.5s waves, boxy green fortress → boxy mecha | **~35%**: Missing `MISSION 1` card, 3-act terrain transition, authentic wide flying-boat & winged mecha boss |
| **1-2** (`01:57–04:18`) | `MISSION 2` card → floating ice + diagonal cruisers → glacier turret coast → **surfacing white submarine (`02:51`)** → vertical deck traversal | **Vertical full-screen Icebreaker Carrier** (launching planes + fore/aft turrets) → **Heavy Amphibious Bridge-Walker Mech** | Static ice-floe loop, horizontal squat boss | **~25%**: Missing diagonal warships, submarine event, vertical carrier superstructure boss |
| **1-3** (`04:19–06:04`) | Arid canyon + **diagonal overpass armored train** → multi-track depot → sand-corridor pursuit (**white armored train bursts from smoke `#159–#165`**) | **Vertical multi-car Armored Train** → **Gold/Iron Mechanical Spider Rail-Mech** (`#166–#182`) | Straight rail loop only; horizontal ship-like Boss3 Form 1 | **~30%**: Missing canyon/overpass/depot transitions, vertical train cars, and smoke-burst spider mech |
| **1-4** (`06:05–08:40`) | `MISSION 4` card (`Land Cruiser`) → **ruined urban city street combat (`06:07–06:35`)** → dusty canyon → wide sand battlefield | **Long twin-tread Land Cruiser Super-Tank (`#220–#237`)** → **Unarmored Heavy Ground Combat Mech** | Desert highway loop only (no city ruins); Boss4 Form 2 is a twin-rotor helicopter (mismatched!) | **~25%**: Missing city ruins act; Boss4 Form 2 archetype does not match `striker2.mp4` |
| **1-5** (`08:41–10:15`) | `MISSION 5` card → desert compound → steel pipeline fortress → twin missile silos | Desert Heavy Fortress Core → Gold/Bronze Twin-Arm Mech (`#296–#308`) | **Not implemented** | **0%** |
| **1-6** (`10:16–12:15`) | Forest mountain road → **massive concrete dam spillway (`#335–#350`)** → river fleet pursuit | Giant Twin-Hull Hydrofoil Battleship → Rotating 6-Wing Core Mech (`#353–#368`) | **Not implemented** | **0%** |
| **1-7** (`12:16–14:25`) | **Vertical plunge into dark subterranean steel elevator/hangar (`#371–#395`)** with red warning lights & tank assembly bay | Subterranean 4-Legged Spider Mech → White Heavy Armored Mech (`#392–#434`) | **Not implemented** | **0%** |
| **1-8** (`14:26–16:36`) | **Space carrier deck ascent (`#437–#461`)** → pure-black space geometric danmaku → **fiery atmospheric re-entry / alien core finale (`#476–#497`)** | Cross-Wing Space Core → Multi-Petal Mechanical Core → Crimson Crystal Final Core | **Not implemented** | **0%** |

---

## 3. Detailed Gap Matrix — Per-Fighter Firepower, Charge Mode & Bomb VFX

| Aspect | Reference (`striker.mp4` / `striker2.mp4`) | Current `strikers1945-godot` (`v3`) | Gap Severity |
|---|---|---|---|
| **Main Vulcan Aesthetics** | Distinct color, width & cadence per plane (P-38 thick violet-blue plasma bolts, Bf-109 chunky emerald bolts, P-51 bright cyan-white chains, Shinden heavy green cannon) + crisp muzzle flashes | All 6 fighters share one identical `6×14` blue-white `bullet_player_vulcan.png`; zero muzzle flash | **High** |
| **Charging Telegraph** | Visible converging energy ring / glow pulse around fuselage + wingman ready flash when charge threshold hits | Only tiny bottom-left HUD bar fills; zero on-plane visual feedback | **High** |
| **Wingman Charge Choreography** | The **4 actual wingmen physically fly into formation** and fire real pixel projectiles:<br>• `P-38`: lock in place firing green laser streams<br>• `P-51`: converge ahead into spinning metallic ring + bullet-clear sparks<br>• `Spitfire`: gather **above nose** firing forked flame streams (`01:55`)<br>• `Bf-109`: orbit rapidly focusing blue-cyan stream onto Boss (`02:18`)<br>• `Zero`: **dash forward point-blank** into enemies with explosion puffs (`02:44`)<br>• `Shinden`: spread laterally **sweeping cross-fire volleys** (`03:12`) | Only `P-38` moves wingmen (stays locked without custom laser VFX); the other 5 leave wingmen glued beside player while drawing flat `draw_line()` / `draw_arc()` vector placeholders (`violates Principle #2`) | **Critical** |
| **Bomb Pixel VFX** | Animated pixel-art flame column (`Spitfire`), blue lightning + fire vortex (`Zero` `02:49`), jet afterimage slash + crescent wave (`Shinden` `03:20`) | `Spitfire` = 3 flat `draw_rect`, `Zero` = 4 thin `draw_arc`, `Shinden` = 2 `draw_line` (clashes with pixel-art grid) | **High** |

---

## 4. Recommended Phased Remediation Plan

- **Phase A (Fastest Visual Impact — Player Firepower, Wingman Charge Choreography & Pixel Bomb VFX):**
  1. Author 6 distinct pixel-art main-shot sprites + muzzle flashes + on-plane charge-gathering halo + ready flash.
  2. Drive the actual 4 `_wingmen` nodes via a real state machine during charge attacks (Spitfire overhead fork, Bf-109 orbit-focus, Zero point-blank rush with blast puffs, Shinden wide lateral sweep firing real projectile bursts, P-38 green twin lasers, P-51 multi-frame pixel spinning shield with clear-sparks).
  3. Replace flat vector bomb shapes (`Spitfire Flame Blade`, `Zero Lightning Kamikaze`, `Shinden Katana Slash Wave`) with animated pixel-art spritesheets (100% `TEXTURE_FILTER_NEAREST`).
- **Phase B (Align Stages `1-1..1-4` Story Beats & Boss Silhouettes to `striker2.mp4`):**
  1. Add authentic `MISSION X` briefing cards before each stage + 3-act scrolling landmark transitions (1-1 coastal bay→clouds, 1-2 ice floes→surfacing sub→carrier deck, 1-3 canyon/overpass→rail depot, 1-4 ruined city→desert battlefield).
  2. Remodel `boss1–boss4` in Blender ORTHO to match `striker2.mp4` exact silhouettes & multi-part forms (1-1 wide twin-hull flying boat→winged sky mecha; 1-2 vertical full-deck carrier→bridge mech; 1-3 vertical multi-car armored train→gold spider mech; 1-4 long twin-tread Land Cruiser→ground combat mech).
- **Phase C (Full 8-Stage Loop 1 Campaign `1-5..1-8`):**
  Add Stages `1-5` (Desert Fortress), `1-6` (Dam & River Hydrofoil), `1-7` (Subterranean Elevator & Hangar), and `1-8` (Space Carrier & Atmospheric Alien Core Finale) + matching BGM tracks.
