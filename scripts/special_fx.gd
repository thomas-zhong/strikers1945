class_name SpecialFxLayer
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")

# Pure Pixel-Art Special Effects Layer (zero flat vector draw_line/draw_arc placeholders!)
# Handles: on-plane charging telegraph, muzzle flash, P-51 4-frame pixel shield,
# smoke burst transitions, and all 6 authentic pixel-art Bombs!
var shield_active: bool = false
var shield_pos: Vector2 = Vector2.ZERO
var shield_t: float = 0.0
var shield_bullets_cleared: int = 0

var bomb_active: bool = false
var bomb_type: String = "p51_b29"
var bomb_t: float = 0.0
var bomb_dur: float = 1.9
var bomb_tick_dmg: int = 10
var _bomb_origin: Vector2 = Vector2(112.0, 240.0)
var _b29_y: float = 380.0
var _blast_cd: float = 0.0

var _muzzle_t: float = 0.0
var _muzzle_pos: Vector2 = Vector2.ZERO
var _charge_ratio: float = 0.0
var _charge_pos: Vector2 = Vector2.ZERO
var _charge_ready_flash: float = 0.0
var _smoke_bursts: Array[Dictionary] = []
var _anim_t: float = 0.0

var charges_triggered: Array[String] = []
var bombs_triggered: Array[String] = []

var _bomber_tex: Texture2D
var _fighter_tex: Texture2D
var _shinden_tex: Texture2D
var _tex_muzzle: Texture2D
var _tex_shield: Texture2D
var _tex_flame: Texture2D
var _tex_kamikaze: Texture2D
var _tex_katana: Texture2D
var _tex_smoke: Texture2D

func configure(textures: Dictionary) -> void:
	_bomber_tex = textures["bomber"]
	_fighter_tex = textures["fighter"]
	_shinden_tex = textures.get("shinden", _fighter_tex)
	_tex_muzzle = textures["muzzle"]
	_tex_shield = textures["shield"]
	_tex_flame = textures["flame"]
	_tex_kamikaze = textures["kamikaze"]
	_tex_katana = textures["katana"]
	_tex_smoke = textures["smoke"]
	z_index = 55
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

func clear_all() -> void:
	shield_active = false
	shield_t = 0.0
	bomb_active = false
	bomb_t = 0.0
	_muzzle_t = 0.0
	_charge_ratio = 0.0
	_charge_ready_flash = 0.0
	_smoke_bursts.clear()
	queue_redraw()

func trigger_muzzle(pos: Vector2) -> void:
	_muzzle_t = 0.055
	_muzzle_pos = pos

func set_charge_visual(ratio: float, pos: Vector2) -> void:
	if ratio >= 0.999 and _charge_ratio < 0.999:
		_charge_ready_flash = 0.22
	_charge_ratio = ratio
	_charge_pos = pos

func spawn_smoke_burst(pos: Vector2, scale_f: float = 1.4) -> void:
	_smoke_bursts.append({"pos": pos, "t": 0.0, "dur": 0.55, "s": scale_f})

func trigger_p51_shield(player_pos: Vector2) -> void:
	shield_active = true
	shield_t = SpecConfig.P51_SHIELD_DUR
	shield_pos = player_pos + Vector2(0.0, -28.0)
	if not charges_triggered.has("p51_shield"):
		charges_triggered.append("p51_shield")

func record_charge_triggered(ctype: String) -> void:
	if not charges_triggered.has(ctype):
		charges_triggered.append(ctype)

func trigger_b29_bomb() -> void:
	trigger_fighter_bomb("p51_b29", Vector2(112.0, 240.0), SpecConfig.BOMB_DURATION, 11)

func trigger_fighter_bomb(btype: String, player_pos: Vector2, dur: float, tick_dmg: int) -> void:
	bomb_active = true
	bomb_type = btype
	bomb_dur = dur
	bomb_t = dur
	bomb_tick_dmg = tick_dmg
	_bomb_origin = player_pos
	_b29_y = float(SpecConfig.VIEWPORT_H) + 46.0
	_blast_cd = 0.0
	if not bombs_triggered.has(btype):
		bombs_triggered.append(btype)

func step(delta: float, player_pos: Vector2, enemy_bullets: Node2D, fx_pool: Node2D, on_special_dmg: Callable) -> void:
	_anim_t += delta
	var dirty: bool = (_charge_ratio > 0.12)
	if _muzzle_t > 0.0:
		_muzzle_t = maxf(0.0, _muzzle_t - delta)
		dirty = true
	if _charge_ready_flash > 0.0:
		_charge_ready_flash = maxf(0.0, _charge_ready_flash - delta)
		dirty = true

	for i in range(_smoke_bursts.size() - 1, -1, -1):
		dirty = true
		var sb: Dictionary = _smoke_bursts[i]
		sb["t"] = float(sb["t"]) + delta
		if float(sb["t"]) >= float(sb["dur"]):
			_smoke_bursts.remove_at(i)

	if shield_active:
		dirty = true
		shield_t -= delta
		shield_pos = player_pos + Vector2(0.0, -28.0)
		var c: int = enemy_bullets.clear_in_radius(shield_pos, SpecConfig.P51_SHIELD_RADIUS)
		if c > 0:
			shield_bullets_cleared += c
			fx_pool.spawn_spark(shield_pos + Vector2(sin(_anim_t * 31.0) * 16.0, cos(_anim_t * 27.0) * 14.0))
		if shield_t <= 0.0:
			shield_active = false

	if bomb_active:
		dirty = true
		bomb_t -= delta
		_b29_y -= 230.0 * delta
		if bomb_type == "p38_oneton":
			enemy_bullets.clear_in_radius(Vector2(_bomb_origin.x, maxf(76.0, _bomb_origin.y - 72.0)), 90.0)
		else:
			enemy_bullets.clear_all()

		_blast_cd -= delta
		if _blast_cd <= 0.0:
			if bomb_type == "shinden_katana":
				_blast_cd = 0.34
				fx_pool.spawn_large(Vector2(112.0, 118.0), 5.0)
				on_special_dmg.call(bomb_tick_dmg)
			elif bomb_type == "p38_oneton":
				_blast_cd = 0.16
				var cx: float = clampf(_bomb_origin.x, 48.0, 176.0)
				var cy: float = clampf(_bomb_origin.y - 76.0, 56.0, 200.0)
				fx_pool.spawn_large(Vector2(cx + sin(bomb_t * 25.0) * 26.0, cy + cos(bomb_t * 19.0) * 22.0), 3.5)
				on_special_dmg.call(bomb_tick_dmg)
			else:
				_blast_cd = 0.14
				var bx: float = 36.0 + fmod(absf(sin(bomb_t * 37.0)) * 152.0, 152.0)
				var by: float = clampf(_b29_y - 36.0, 32.0, 270.0) if bomb_type == "p51_b29" else (44.0 + fmod(absf(cos(bomb_t * 29.0)) * 184.0, 184.0))
				fx_pool.spawn_large(Vector2(bx, by), 3.0)
				on_special_dmg.call(bomb_tick_dmg)
		if bomb_t <= 0.0:
			bomb_active = false

	if dirty:
		queue_redraw()

func _draw() -> void:
	# 1. Crisp 2-frame pixel Muzzle Flash at gun barrels
	if _muzzle_t > 0.0:
		var mf_idx: int = int(_anim_t * 45.0) & 1
		var mp := _muzzle_pos.round()
		draw_texture_rect_region(_tex_muzzle, Rect2(mp.x - 8.0, mp.y - 10.0, 16.0, 12.0), Rect2(float(mf_idx * 16), 0.0, 16.0, 12.0))

	# 2. On-Plane Pixel Charging Telegraph (converging 8 pixel nodes + full-charge flash!)
	if _charge_ratio > 0.15:
		var cp := _charge_pos.round()
		var rad: float = 28.0 * (1.0 - _charge_ratio) + 9.0
		var ready: bool = _charge_ratio >= 0.999
		var col := Color(1.0, 0.98, 0.72, 0.95) if (ready and (int(_anim_t * 18.0) & 1) == 0) else Color(0.38, 0.92, 1.0, 0.85)
		for k in range(8):
			var a: float = _anim_t * (10.0 if ready else 5.5) + float(k) * TAU / 8.0
			var np := (cp + Vector2(cos(a) * rad, sin(a) * rad)).round()
			var sz: float = 3.0 if ready else 2.0
			draw_rect(Rect2(np.x - 1.0, np.y - 1.0, sz, sz), col)
	if _charge_ready_flash > 0.0:
		var cp2 := _charge_pos.round()
		draw_rect(Rect2(cp2.x - 18.0, cp2.y - 2.0, 36.0, 4.0), Color(1.0, 1.0, 0.86, 0.90))
		draw_rect(Rect2(cp2.x - 2.0, cp2.y - 18.0, 4.0, 36.0), Color(1.0, 1.0, 0.86, 0.90))

	# 3. P-51 4-Frame Pixel Spinning Metallic-Cyan Shield!
	if shield_active:
		var sp := shield_pos.round()
		var sf: int = int(_anim_t * 22.0) % 4
		draw_texture_rect_region(_tex_shield, Rect2(sp.x - 28.0, sp.y - 28.0, 56.0, 56.0), Rect2(float(sf * 56), 0.0, 56.0, 56.0))

	# 4. Billowing White Steam/Smoke Bursts (Stage 1-3 Train Transform & Zero Point-Blank)
	for sb in _smoke_bursts:
		var p: Vector2 = sb["pos"]
		var prog: float = clampf(float(sb["t"]) / float(sb["dur"]), 0.0, 0.99)
		var fi: int = int(prog * 4.0)
		var w: float = roundf(64.0 * float(sb["s"]))
		draw_texture_rect_region(_tex_smoke, Rect2(p.x - w * 0.5, p.y - w * 0.5, w, w), Rect2(float(fi * 64), 0.0, 64.0, 64.0))

	# 5. All 6 Authentic Pixel-Art Bombs!
	if bomb_active:
		var prog: float = 1.0 - clampf(bomb_t / maxf(0.1, bomb_dur), 0.0, 1.0)
		var flash_a: float = clampf((1.0 - prog) * 0.22, 0.0, 0.22)
		match bomb_type:
			"p51_b29":
				draw_rect(Rect2(0.0, 0.0, float(SpecConfig.VIEWPORT_W), float(SpecConfig.VIEWPORT_H)), Color(1.0, 0.92, 0.65, flash_a))
				var offsets: Array[Vector2] = [Vector2(112.0, _b29_y), Vector2(46.0, _b29_y + 34.0), Vector2(178.0, _b29_y + 34.0)]
				for bp in offsets:
					draw_set_transform(bp.round(), 0.0, Vector2(0.95, -0.95))
					draw_texture(_bomber_tex, Vector2(-36.0, -28.0), Color(0.95, 0.98, 1.0, 0.92))
				draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			"p38_oneton":
				# Dense localized shockwave detonation with expanding white-gold smoke crown
				var c := Vector2(clampf(_bomb_origin.x, 48.0, 176.0), clampf(_bomb_origin.y - 76.0, 56.0, 200.0)).round()
				var fi: int = mini(3, int(prog * 4.0))
				var sz: float = roundf(76.0 + prog * 72.0)
				draw_texture_rect_region(_tex_smoke, Rect2(c.x - sz * 0.5, c.y - sz * 0.5, sz, sz), Rect2(float(fi * 64), 0.0, 64.0, 64.0), Color(1.0, 0.84, 0.42, 0.90))
			"spit_flame":
				# Authentic 4-Frame Pixel Flame Blade roaring vertically from Spitfire!
				var px: float = roundf(clampf(_bomb_origin.x, 40.0, 184.0))
				var ff: int = int(_anim_t * 20.0) % 4
				draw_rect(Rect2(0.0, 0.0, float(SpecConfig.VIEWPORT_W), float(SpecConfig.VIEWPORT_H)), Color(1.0, 0.56, 0.16, flash_a * 0.8))
				draw_texture_rect_region(_tex_flame, Rect2(px - 32.0, 0.0, 64.0, 160.0), Rect2(float(ff * 48), 0.0, 48.0, 160.0))
				draw_texture_rect_region(_tex_flame, Rect2(px - 32.0, 160.0, 64.0, 160.0), Rect2(float(((ff + 2) % 4) * 48), 0.0, 48.0, 160.0))
			"bf109_stuka":
				draw_rect(Rect2(0.0, 0.0, float(SpecConfig.VIEWPORT_W), float(SpecConfig.VIEWPORT_H)), Color(0.75, 0.88, 1.0, flash_a))
				var sy: float = float(SpecConfig.VIEWPORT_H) + 20.0 - prog * 400.0
				for k in range(-2, 3):
					var sp := Vector2(112.0 + float(k) * 38.0, sy + absf(float(k)) * 18.0).round()
					draw_set_transform(sp, 0.0, Vector2(1.2, -1.2))
					draw_texture(_fighter_tex, Vector2(-9.0, -9.0), Color(0.95, 0.96, 1.0, 0.95))
				draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			"zero_kamikaze":
				# Authentic 4-Frame Pixel Electric-Blue Lightning & Blazing Wind Cyclone!
				draw_rect(Rect2(0.0, 0.0, float(SpecConfig.VIEWPORT_W), float(SpecConfig.VIEWPORT_H)), Color(0.14, 0.52, 0.96, 0.16))
				var kf: int = int(_anim_t * 16.0) % 4
				draw_texture_rect_region(_tex_kamikaze, Rect2(16.0, 64.0, 192.0, 192.0), Rect2(float(kf * 160), 0.0, 160.0, 160.0))
			"shinden_katana":
				# Authentic J7W True Katana: Jet afterimages slicing upward + Giant Silver-Crimson Crescent Wave!
				draw_rect(Rect2(0.0, 0.0, float(SpecConfig.VIEWPORT_W), float(SpecConfig.VIEWPORT_H)), Color(0.92, 0.24, 0.42, flash_a * 1.2))
				var ktf: int = mini(3, int(prog * 4.0))
				draw_texture_rect_region(_tex_katana, Rect2(16.0, 48.0, 192.0, 160.0), Rect2(float(ktf * 192), 0.0, 192.0, 160.0))
				draw_texture_rect_region(_tex_katana, Rect2(16.0, 118.0, 192.0, 160.0), Rect2(float(((ktf + 1) % 4) * 192), 0.0, 192.0, 160.0), Color(0.85, 0.92, 1.0, 0.72))
				# 3 Shinden jet afterimages streaking upward across the slash!
				var dash_y: float = 280.0 - prog * 260.0
				for ai in range(3):
					var ay: float = dash_y + float(ai) * 24.0
					draw_texture_rect_region(_shinden_tex, Rect2(112.0 - 14.0, roundf(ay), 28.0, 32.0), Rect2(56.0, 0.0, 28.0, 32.0), Color(0.75, 0.94, 1.0, 0.80 - float(ai) * 0.22))
