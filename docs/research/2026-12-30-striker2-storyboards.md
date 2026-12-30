# 10× Dense Storyboard & BGM Reference Analysis (`striker2.mp4`)

**Date:** 2026-12-30  
**Source Video (Local Reference Only, Gitignored):** `strikers1945-godot/reference/striker2.mp4` (`https://www.youtube.com/watch?v=YzXatNyuNjU`, `360×480` pure 3:4, 30 fps, 44.1 kHz stereo pure arcade audio, zero commentary)  
**Extraction Tool:** `strikers1945-godot/tools/extract_storyboards.py` (`fps=1/2`, 498 dense frames covering Loop 1 `00:00–16:36` -> 5 annotated contact sheets + 6 stereo BGM reference clips in `reference/bgm_ref/`).  
**Copyright Boundary:** Strictly used for pacing, stage beats, silhouette proportions, color contrast, and musical tempo/energy reference. Zero ripped frames, sprites, or audio samples are used in the game.

---

## 1. Stage-by-Stage 10× Storyboard Summary (Loop 1: `1-1` to `1-4`)

### Stage 1-1: Cloud Ocean & Sky Fortress (`00:01–01:59`, 60 frames @ 2s, `stage_1-1.png`)
- **Terrain & Atmosphere:** Deep coastal sea partially veiled by drifting translucent clouds (`cloud_alpha=0.50`), transitioning over coastal cliffs and harbor islands.
- **Wave Pacing:** Opening light fighter pincer (`00:05`) → twin heavy bombers with distinct ground shadows (`00:07–00:11`) → coastal bay fighters & gunboats (`00:13–00:15`) → **Mid-Boss** four-engine heavy bomber (`00:17–00:21`) → harbor warship/bunker runs → **WARNING!**
- **Boss Encounter:** Giant Sky Fortress (`Form 1`) with destructible wing turrets → dramatic **Form 2 Iron Mecha Core** transformation firing radial rings + aimed orange snipers → Stage Clear `RESULT` tally (`TIME / GOLD / KILLS`).
- **Mapped SSOT Entry:** `StageCatalog` Stage `"1-1" ("CLOUD OCEAN")`, `boss1`, `bgm_stage1.ogg` (`154 BPM`, D minor).

### Stage 1-2: Arctic Fleet & Icebreaker Carrier (`01:59–04:19`, 71 frames @ 2s, `stage_1-2.png`)
- **Terrain & Atmosphere:** Dark arctic sea (`#011e32` median) dotted with pale-blue/white drifting ice floes and fractured ice shelves (`cloud_alpha=0.28`, bullet contrast `16.23:1`).
- **Wave Pacing:** Ice floes + small fighters (`01:59`) → diagonal cruiser/gunboat convoys (`02:01–02:13`) → ice-shelf ground turret/tank emplacements (`02:15–02:35`) → **Mid-Boss** naval dreadnought → **WARNING!**
- **Boss Encounter:** Icebreaker Carrier (`boss2_form1.png`, `136×95`, `60.7% W`) → **Form 2 Amphibious Warship-Mech** (`boss2_form2.png`, `134×101`, `59.8% W`) unleashing dense cyan/magenta/orange curtain patterns (`pattern_style=1`).
- **Mapped SSOT Entry:** `StageCatalog` Stage `"1-2" ("ARCTIC FLEET")`, `boss2`, `bgm_stage2.ogg` (`158 BPM`, E minor).

### Stage 1-3: Iron Railway & Armored Rail Juggernaut (`04:19–06:05`, 66 frames @ 2s, `stage_1-3.png`)
- **Terrain & Atmosphere:** Industrial railway corridor & multi-track trainyard (`#524230` desaturated earth/ballast median, bullet contrast `9.18:1`, low cloud cover `0.14`).
- **Wave Pacing:** Cliff-side heavy **rotatable ground tanks** (`04:21–04:27`, authored as Krita layered `tank_body.png` + 360° aiming `tank_turret.png`) → diagonal rail overpass & multi-track armored convoys (`04:29–04:55`) → gold-bar depot jackpots → **Mid-Boss** gunship → **WARNING!**
- **Boss Encounter:** Twin-Track Rail Battleship (`boss3_form1.png`, `136×96`, `60.7% W`) → **Form 2 Golden Rail-Mech** (`boss3_form2.png`, `136×99`, `60.7% W`) with aimed multi-stream + fan danmaku (`pattern_style=2`).
- **Mapped SSOT Entry:** `StageCatalog` Stage `"1-3" ("IRON RAILWAY")`, `boss3`, `bgm_stage3.ogg` (`146 BPM`, G minor).

### Stage 1-4: Desert Fortress & Colossal Super-Tank (`06:29–08:49`, 71 frames @ 2s, `stage_1-4.png`)
- **Terrain & Atmosphere:** Red-brown desert canyon ridges, stone fortress ruins, and central desert highway (`#584430` warm-dark canyon median, bullet contrast `8.76:1`, `cloud_alpha=0.18`).
- **Wave Pacing:** Canyon fighter squadrons & heavy bombers (`06:29–06:39`) → desert road **rotatable tank platoons** & gold bar ruins (`06:41–07:05`) → **Mid-Boss** armored crawler → **WARNING!**
- **Boss Encounter:** Colossal Super-Tank (`boss4_form1.png`, `136×102`, `60.7% W`) → **Form 2 Twin-Rotor Hover-Gunship** (`boss4_form2.png`, `140×89`, `62.5% W`) delivering peak-density 223–244 bullet spiral/radial storms (`pattern_style=3`) → `ALL CLEAR!` Victory.
- **Mapped SSOT Entry:** `StageCatalog` Stage `"1-4" ("DESERT FORTRESS")`, `boss4`, `bgm_stage4.ogg` (`162 BPM`, C minor).

---

## 2. Arcade Audio Reference → Original OPL4 BGM Synthesis Mapping

Listening audit of `reference/bgm_ref/` confirmed Psikyo's signature high-tempo (`146–170 BPM`) FM-brass + slap-bass + crunchy snare/hi-hat arcade rock aesthetic. All 6 tracks in `assets/bgm/` were synthesized from scratch via `tools/gen_bgm.py` (NumPy stereo FM/OPL4 synthesizer → `ffmpeg` libvorbis `.ogg`, seamless loop boundaries verified by audio playback):

| Track File | Role | Tempo / Key | Duration | Size |
|---|---|---|---:|---:|
| `assets/bgm/bgm_stage1.ogg` | Stage 1-1 Cloud Ocean | 154 BPM, D minor | 24.94 s | 427 KB |
| `assets/bgm/bgm_stage2.ogg` | Stage 1-2 Arctic Fleet | 158 BPM, E minor | 24.30 s | 422 KB |
| `assets/bgm/bgm_stage3.ogg` | Stage 1-3 Iron Railway | 146 BPM, G minor | 26.30 s | 421 KB |
| `assets/bgm/bgm_stage4.ogg` | Stage 1-4 Desert Fortress | 162 BPM, C minor | 23.70 s | 428 KB |
| `assets/bgm/bgm_boss.ogg` | All Boss Encounters (`WARNING!`) | 170 BPM, F# minor | 11.29 s | 216 KB |
| `assets/bgm/bgm_clear.ogg` | Stage Clear `RESULT` Tally | 150 BPM, D major | 6.40 s | 103 KB |
| `assets/sfx/warning.wav` | Boss Warning Klaxon Siren | Dual-tone FM siren | 1.40 s | 62 KB |
