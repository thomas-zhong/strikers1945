# Empirical Research & Acceptance Note — Milestone v7: True 4× HD Edition (iPhone 16 & Android, 60–120 FPS)

- **Date:** 2026-12-30
- **Scope:** `strikers1945-godot/` (Plan A approved by user; root `strikers1945.html` sealed & untouched)
- **Design Principles Applied:**
  - **Principle #1 (Bullet Readability & Fair Hitbox Over Visual Realism):** All 12 `896×1280` HD backdrops audited at `9.54:1–19.01:1` bullet contrast (`>= 5.0:1` guardrail); luminous 3-ring glowing 4× enemy bullets preserve instant gap readability.
  - **Principle #2 (Uniform 4× HD Texel Density & Lighting):** Updated per user approval to unified `ASSET_SCALE = 4.0` (`canvas_items`, `expand`, `LINEAR`, MSDF vector typography, 0 mixels).
  - **Principle #3 (Locked 60+ FPS & Crisp Feel Over Heavy FX):** Single-pass contiguous HUD text batching (`_text_queue`), Kind-batched `BulletPool`/`FxPool`, and ETC2/ASTC VRAM compression + mipmaps on 54 large HD textures.

---

## 1. Key Upgrades Implemented

1. **4× HD Rendering Engine (`project.godot`, `scripts/spec_config.gd`, `scripts/*.gd`):**
   - Switched display stretch to `mode="canvas_items"`, `aspect="expand"`, `default_texture_filter=1` (`LINEAR`).
   - Kept `224×320` logical gameplay coordinate system intact inside `_world: Node2D` so hitboxes, bullet speeds, wave scripts, and `--verify-all` remain 100% deterministic.
   - Removed `.round()` / `floorf()` pixel snapping for silky sub-pixel motion at 60–120 Hz.
2. **Complete 4× HD Asset Pipeline (`tools/render_all8_bosses_hd_blender.py`, `tools/build_hd_assets.py`):**
   - Re-rendered all 16 Boss forms + 3D PBR Tank (`tank_body`, `tank_turret`) in Blender 4.0.2 (Cycles 24 samples, OpenImageDenoise, beveled metallic PBR materials).
   - Regenerated all 6 fighters (`560×128`), enemies, 12 seamless `896×1280` backdrops + C∞ smooth volumetric clouds, 18 luminous HD bullets/missiles, volumetric explosions & special VFX, sculpted metallic pickups, brushed-chrome `STRIKERS 1945` title logo (`800×280`), `1024×1024` opaque App Icon, Android Adaptive Icons (`432×432`), and `1024×1024` Launch Splash.
3. **iPhone 16 & Android Full-Screen Safe Area + Mobile Ergonomics (`scripts/main.gd`, `hud_layer.gd`, `menu_overlay.gd`):**
   - Dynamic Safe Area layout via `DisplayServer.get_display_safe_area()` clearing iPhone 16 Dynamic Island / Home Indicator and Android camera cutouts / gesture navigation bars.
   - Seamless 3-tile vertical background & cloud scrolling across full 19.5:9 / 20:9 screen height (zero black bars).
   - Ergonomic bottom mobile cockpit deck (`PAUSE`, `BGM ON/OFF`, `SLIDE TO FLY` thumb-glide pad, large pulsing `CHARGE` & `BOMB` buttons).
   - Fixed mobile touch handling for `CONTINUE`, `VICTORY` (`PLAY LOOP 2` / `AIRCRAFT`), `PAUSED`, and canvas-inverse coordinate mapping across all resolutions/DPIs.
   - Embedded `assets/fonts/hud_bold.ttf` with MSDF (`multichannel_signed_distance_field=true`).
4. **GPU Batching & Mobile VRAM Optimization (`tools/configure_hd_imports.py`):**
   - Compressed 54 large backdrops/bosses/VFX to ETC2/ASTC VRAM (`compress/mode=2`, `mipmaps/generate=true`); kept 46 crisp bullets/UI icons lossless.
   - Batched all MSDF HUD text draws in `HudLayer` into one contiguous GPU pass, cutting tall-mobile draw calls from `43` → **`27`** and lifting uncapped OpenGL FPS from `117.7` → **`170.2 FPS`**.

---

## 2. Empirical Measurements & Verification

| Check | Result | Target / Guardrail | Status |
|---|---|---|---|
| Headless `--verify-all` (7 suites) | `PASS=true`, `0` errors, `avg_cpu_ms=0.177`, `p95=0.218`, `peak_bullets=209` | `PASS=true`, `< 5.0 ms` | **PASS** |
| Real OpenGL 3.3 `--bench-gl` (`590×1278` iPhone 16, `213` enemy + `21` player bullets, GT 650M) | **`27` draw calls**, **`170.2 FPS`** uncapped | `<= 35` DC, `> 60 FPS` | **PASS** |
| 12 HD Backdrops (`896×1280`) Bullet Contrast | `9.54:1 – 19.01:1` (ocean `15.83:1`, space `19.01:1`) | `>= 5.0:1` | **PASS** |
| Live Visual Inspection | `v3_iphone16_godot_raw.png`, `v3_android_godot_raw.png`, `v3_iphone16_title_godot_raw.png`, `v3_iphone16_select_godot_raw.png`, `v3_stage4_godot_raw.png`, `v3_stage8_godot_raw.png` | Crisp 4× HD, 0 cloud rings, 0 HUD overlaps | **PASS** |
| Android Signed HD APK | `builds/android/strikers1945-godot-v7-hd.apk` (arm64 + armv7, ETC2, Adaptive Icons, edge-to-edge) | Signed & verified | **PASS** |
| iOS HD Xcode Package (iPhone 16) | `builds/ios/strikers1945-godot-v7-hd-ios-xcode.zip` (arm64, ASTC, 120Hz ProMotion, Game Mode, `1024×1024` icon) | Ready for macOS Xcode signing | **PASS** |
