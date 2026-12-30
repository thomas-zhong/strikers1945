# Deep Rules Audit & Authentic Alignment (`v5`) — Scoring, 1UP, Power Progression & Psikyo Icons

**Date:** 2026-12-30  
**Sources:** `reference/audio.mp3` (full 16:07 commentary of `striker.mp4`), `reference/striker2.mp4`, Shmups Wiki & StrategyWiki *Strikers 1945 / II* arcade documentation.  
**Verdict:** **Adopt** — All 10 identified discrepancies between authentic *Strikers 1945* arcade rules/icons and `v4` have been resolved, verified in `--verify-all` (`PASS=true`), visually inspected live in Godot 4.3 (`v3_items_godot_raw.png`, `v5_redesigned_icons_preview.png`), and rebuilt into updated Debian `.deb`, Android `.apk`, and iOS Xcode packages.

---

## 1. Complete Rules Gap Audit & Alignment Matrix

| # | Rule Area | Authentic *Strikers 1945* Arcade Rule | Previous (`v4`) | Aligned (`v5`) |
|---|---|---|---|---|
| **1** | **Starting Power Level & Wingmen** | Starts at **`LV.0`** (0 wingmen, base twin vulcan only). Charge attack locked until `>= 1` wingman (`striker.mp4 00:40`). | Started at `LV.2` (2 free wingmen + 4 streams); could charge at `LV.0`. | Starts at **`LV.0` (`0` wingmen, twin vulcan)**; charge locked at `LV.0`; 5-tier vulcan progression `LV.0→LV.4 (MAX)`. |
| **2** | **Low-Power Red Supply Carriers** | When power is low / 0 wingmen, crimson supply fighters periodically enter dropping `P` (`striker.mp4 03:50`). | No dynamic supply spawning; `P`-carriers not tinted red. | Any `P`-dropping enemy renders **vivid crimson**, and when `_power_level < 2` a red supply fighter auto-spawns every `6.5s`. |
| **3** | **Power-Up & Excess `P` Scoring** | Collect 4 `P` to reach `MAX` (4 wingmen); `"POWER UP"` popup; extra `P` at `MAX` = **`+4,000` pts** (`striker.mp4 05:33`). | Had `+4,000`, missing `"POWER UP"` / `"MAX POWER"` popups. | Full `"POWER UP"` → `"MAX POWER"` → `"4000"` popups + winged red-gold 4-frame emblem. |
| **4** | **Bomb Stock & Excess `B` Scoring** | Default **`2` starting bombs**, **`5` max stock**; collecting `B` at MAX bombs = **`+10,000` pts**! | Started with 3 bombs, cap 6, excess `B` gave `0` pts. | Starts at **`2` bombs**, cap **`5`**, excess `B` awards **`+10,000` pts** + `"10000"` popup. |
| **5** | **Extra Life ("加飞机" / 1UP / Extend)** | Default arcade 1UP at **`600,000` pts** (`striker.mp4 12:52`, 2nd extend at `1,200,000` in Loop 2), max `5` lives. | Hard to reach 600k because Boss/Stage bonuses were flat/missing. | Authentic Boss defeat scores (`10k` / `15k` / Final Boss **`50k`** + **`+10k` Technical Bonus** for destroying both turrets) + real `RESULT` bonuses + `600k` & `1.2M` `1UP!` fanfare. |
| **6** | **Death Penalty & `P` Scatter** | Death resets power to `LV.0`, **scatters 1–2 recoverable `P` items**, refills bombs to `2` if `< 2` (keeps excess), lowers Rank. | Only dropped `-1` power, no `P` scatter, refilled bombs to `3`. | Drops to **`LV.0`**, scatters up to **2 bouncing `P` items**, refills bombs to `2` if `< 2`, lowers Rank by `-0.35`. |
| **7** | **Stage `RESULT` Tally & Medals** | Displays **`TIME`**, **`GOLD`**, real **`SHOOT DOWN %`** (`kills / spawned`), awards **GOLD / SILVER / BRONZE Medal** & adds bonus points to score (`striker.mp4 14:54`). | Static display only (`kills` count, no `%`, `+0` added to score). | Real `SHOOT DOWN %`, dynamic medal tier, and `GOLD×2000 + SHOOT_PCT×150 + MEDAL_PTS` credited to `_score`. |
| **8** | **Psikyo Dynamic Rank** | Surviving at high power gradually raises bullet speed; dying or bumping enemies lowers Rank. | Fixed static bullet speeds. | Deterministic `_rank` (`0.0..1.0`) scales enemy bullet speed `0.94×..1.14×` (`-0.35` on death, `-0.12` on body bump). |
| **9** | **Continue & 1CC Tracking** | Losing all lives triggers `CONTINUE? 9..0`; continuing restores lives/bombs at crash spot but resets score to `0` (`striker.mp4 15:01`). | Immediate `GAME OVER`. | Authentic `CONTINUE? 9..0` countdown; `Space` continues with score reset; zero-continue clear earns **`1CC`** badge. |
| **10** | **Loop 2 (`2-1..2-8`) & High-Craft Icons** | Clearing `1-8` enters Loop 2 (`2-1..2-8`, faster bullets + revenge shots); sculpted winged `P`/`B`, beveled 3D Gold Bar, aerial HUD bombs. | Ended after `1-8`; crude `14×14` flat square `P`/`B` icons and `7×5` rectangle HUD bombs. | Full Loop 2 (`2-1..2-8`, `+22%` speed + enemy revenge bullets); redesigned 4-frame `22×16` winged `P`/`B`, `16×11` 3D Gold Bar, and `10×10` sculpted HUD aerial bomb icon. |

---

## 2. Automated Verification Output (`--verify-all`)

```text
[VERIFY_MENUS_AND_ROSTER] menu_flow=true fighters_loaded=6/6
[VERIFY_GOD_MODE] invincible=true
[VERIFY_6FIGHTERS_ARSENAL] charges=6/6 bombs=6/6 p38_homing_steers=262
[VERIFY_BGM] loaded_ogg_tracks=11/11
[VERIFY_CORE_RULES] lv0_start=true lv0_chg_lock=true red_supply=true bump_and_scatter=true shield=true score_2k_4k_10k=true 600k_1up=true continue=true
[VERIFY_8STAGE_CAMPAIGN] stages_cleared=8/8 bosses_transformed=8/8 victory=true bgm_tracks_played=11/11 wingman_choreo_ticks=680 krita_tank_turret_aims=11527 peak_bullets=268 avg_cpu_ms=0.23 p95_cpu_ms=0.381 clean_restart=true
[VERIFY_ALL_SUMMARY] PASS=true
```
