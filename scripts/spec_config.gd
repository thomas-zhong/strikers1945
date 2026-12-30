class_name SpecConfig
extends RefCounted

# Single Source of Truth mirroring strikers1945-godot/art-spec.md (Frozen Checkpoint #2)
const VIEWPORT_W: int = 224
const VIEWPORT_H: int = 320

# Empirical dynamics from striker2.mp4 burst sampling
const CRUISE_SCROLL_SPEED: float = 66.6  # 20.8% H/s on 320px height
const CLOUD_SCROLL_SPEED: float = 95.0   # ~1.43x parallax over ocean
const BOSS_SCROLL_SPEED: float = 16.6    # 5.2% H/s

# Empirical Psikyo bullet speeds & pool capacities (art-spec.md Section 4 & GOALS.md)
const ENEMY_BULLET_POOL_CAP: int = 512
const PLAYER_BULLET_POOL_CAP: int = 128
const BULLET_SPEED_RADIAL: float = 148.0 # 46.4% H/s median
const BULLET_SPEED_SNIPER: float = 189.0 # 59.1% H/s p90 aimed sniper
const PLAYER_BULLET_SPEED: float = 380.0
const PLAYER_FIRE_INTERVAL: float = 0.085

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
const EXTRA_LIFE_SCORE: int = 600000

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
