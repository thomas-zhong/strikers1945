class_name SpecConfig
extends RefCounted

# Single Source of Truth mirroring strikers1945-godot/art-spec.md (v7 4x HD Mobile Edition)
const VIEWPORT_W: int = 224
const VIEWPORT_H: int = 320
const ASSET_SCALE: float = 4.0           # Unified 4x HD texel density (1 logical px = 4x4 HD texels)
const ASSET_INV_SCALE: float = 0.25      # Sprite2D scale so 4x textures occupy exact logical bounds

# Empirical dynamics from striker2.mp4 burst sampling
const CRUISE_SCROLL_SPEED: float = 66.6  # 20.8% H/s on 320px height
const CLOUD_SCROLL_SPEED: float = 95.0   # ~1.43x parallax over ocean
const BOSS_SCROLL_SPEED: float = 16.6    # 5.2% H/s

# Empirical Psikyo bullet speeds & pool capacities (re-measured from striker.mp4 & striker2.mp4!)
const ENEMY_BULLET_POOL_CAP: int = 512
const PLAYER_BULLET_POOL_CAP: int = 128
const BULLET_SPEED_RADIAL: float = 124.0 # Video-calibrated Stage 1-1 median (122.6-123.4 px/s)
const BULLET_SPEED_SNIPER: float = 152.0 # Aimed accent rounds (readable reaction window > 450 ms!)
const PLAYER_BULLET_SPEED: float = 420.0
const PLAYER_FIRE_INTERVAL: float = 0.085

# Difficulty presets: EASY (0), NORMAL (1, default), ARCADE (2, true Psikyo)
const DIFF_NAMES: Array[String] = ["EASY", "NORMAL", "ARCADE"]
const DIFF_SPEED_MULT: Array[float] = [0.68, 0.84, 1.02]
const DIFF_FIRE_CD_MULT: Array[float] = [1.45, 1.20, 1.00]
const DIFF_BOSS_HP_MULT: Array[float] = [0.78, 1.00, 1.20]
const DIFF_BOMB_DMG_MULT: Array[float] = [1.15, 1.00, 0.88]
const DIFF_REST_MULT: Array[float] = [1.25, 1.00, 0.78]
const DIFF_START_BOMBS: Array[int] = [3, 2, 2]
const BOMB_WEAPON_DMG_MULT: float = 0.35 # Player gun/missile dmg scale on Boss during active Bomb
const COMBO_WINDOW_SEC: float = 2.6      # Chaining kills within 2.6s builds Ace Combo bonus!

# Player P-51 movement & hitbox
const PLAYER_SPEED: float = 118.0
const PLAYER_HITBOX_PX: int = 4          # 4x4 core hitbox
const PLAYER_MARGIN_X: float = 14.0
const PLAYER_MARGIN_Y_TOP: float = 34.0
const PLAYER_MARGIN_Y_BOT: float = 28.0

# Top-left directional light -> bottom-right altitude shadow (+13.75%W, +7.50%H high / ~+10%W,+6%H mid)
const SHADOW_OFFSET: Vector2 = Vector2(24.0, 19.0)
const SHADOW_ALPHA: float = 0.55
const CLOUD_ALPHA: float = 0.50          # art-spec Z=30 translucent veil (0.35-0.55)

# Banking transition rate (frames per second toward target tilt -2..+2)
const BANK_RATE: float = 12.0

# Empirical hit-flash & explosion durations (art-spec.md Section 4)
const HIT_FLASH_DUR: float = 0.06        # ~2 frames @ 30fps pure solid white
const EXPLOSION_SMALL_DUR: float = 0.37  # 5-6 frames @ 15fps
const EXPLOSION_LARGE_DUR: float = 0.70  # 11 frames @ 15fps (0.40s bright + 0.30s smoke)

# Authentic Strikers 1945 charge durations verified from striker.mp4 audio
const P51_CHARGE_DUR: float = 1.50       # 1.5s -> bullet-clearing spinning shield
const P38_CHARGE_DUR: float = 0.50       # 0.5s -> stationary wingman rapid lock
const P51_SHIELD_DUR: float = 2.20
const P51_SHIELD_RADIUS: float = 30.0
const P38_LOCK_DUR: float = 1.60
const BOMB_DURATION: float = 1.80

# Authentic Strikers 1945 Arcade Rules (verified from striker.mp4 + Shmups Wiki)
const START_POWER_LEVEL: int = 0         # Start with 0 wingmen, base twin vulcan only!
const MAX_POWER_LEVEL: int = 4           # Up to 4 wingmen; extra P at MAX = +4000 pts
const MAX_POWER_BONUS: int = 4000
const START_BOMBS: int = 2               # Standard arcade default = 2 bombs, refill to 2 on respawn
const MAX_BOMBS: int = 5                 # Max bomb stock = 5; extra B at MAX = +10000 pts
const MAX_BOMB_BONUS: int = 10000
const START_LIVES: int = 3
const MAX_LIVES: int = 5
const EXTRA_LIFE_SCORE: int = 600000     # 1st Extend (1UP) at 600,000 pts (striker.mp4 12:52)
const EXTRA_LIFE_SCORE_2: int = 1200000  # 2nd Extend (Loop 2) at 1,200,000 pts
const RED_SUPPLY_INTERVAL: float = 6.5   # Auto red supply fighter spawns when power < 2 (03:50)

# Locked Z-order layers (art-spec.md Section 3)
const Z_BG: int = 0
const Z_GROUND: int = 10
const Z_SHADOW: int = 20
const Z_CLOUDS: int = 30
const Z_ENEMIES: int = 40
const Z_PLAYER_BULLETS: int = 48
const Z_PLAYER: int = 50
const Z_EXPLOSIONS: int = 60
const Z_ENEMY_BULLETS: int = 70
const Z_HITBOX_DEBUG: int = 75
const Z_HUD: int = 90
