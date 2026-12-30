class_name BulletPool
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")

enum Kind {
	ENEMY_ORB = 0,
	ENEMY_CYAN = 1,
	ENEMY_NEEDLE = 2,
	ENEMY_BIG = 3,
	PLAYER_VULCAN = 4,
	PLAYER_MISSILE = 5,
	PLAYER_HOMING = 6,
	PLAYER_NAPALM = 7,
	PLAYER_ZERO_BOMB = 8,
	PLAYER_HEAVY_ROCKET = 9,
	PLAYER_VULCAN_P38 = 10,
	PLAYER_VULCAN_P51 = 11,
	PLAYER_VULCAN_SPIT = 12,
	PLAYER_VULCAN_BF109 = 13,
	PLAYER_VULCAN_ZERO = 14,
	PLAYER_VULCAN_SHINDEN = 15,
	PLAYER_GREEN_LASER = 16,
}

var _cap: int = 512
var _is_enemy: bool = true
var _active: PackedByteArray
var _kind: PackedByteArray
var _pos: PackedVector2Array
var _vel: PackedVector2Array
var _dmg: PackedInt32Array
var _life: PackedFloat32Array
var _active_count: int = 0
var _peak_count: int = 0
var _cursor: int = 0
var _anim_time: float = 0.0

var homing_steered_count: int = 0

var _tex_orb: Texture2D
var _tex_cyan: Texture2D
var _tex_needle: Texture2D
var _tex_big: Texture2D
var _tex_vulcan: Texture2D
var _tex_missile: Texture2D
var _tex_homing: Texture2D
var _tex_napalm: Texture2D
var _tex_zero_bomb: Texture2D
var _tex_heavy_rocket: Texture2D
var _tex_v_p38: Texture2D
var _tex_v_p51: Texture2D
var _tex_v_spit: Texture2D
var _tex_v_bf109: Texture2D
var _tex_v_zero: Texture2D
var _tex_v_shinden: Texture2D
var _tex_green_laser: Texture2D

func configure(capacity: int, is_enemy_pool: bool, textures: Dictionary) -> void:
	_cap = capacity
	_is_enemy = is_enemy_pool
	_active = PackedByteArray(); _active.resize(_cap); _active.fill(0)
	_kind = PackedByteArray(); _kind.resize(_cap); _kind.fill(0)
	_pos = PackedVector2Array(); _pos.resize(_cap)
	_vel = PackedVector2Array(); _vel.resize(_cap)
	_dmg = PackedInt32Array(); _dmg.resize(_cap); _dmg.fill(1)
	_life = PackedFloat32Array(); _life.resize(_cap); _life.fill(4.0)
	_active_count = 0
	_peak_count = 0
	_cursor = 0

	_tex_orb = textures["orb"]
	_tex_cyan = textures["cyan"]
	_tex_needle = textures["needle"]
	_tex_big = textures["big"]
	_tex_vulcan = textures["vulcan"]
	_tex_missile = textures["missile"]
	_tex_homing = textures.get("homing", _tex_missile)
	_tex_napalm = textures.get("napalm", _tex_missile)
	_tex_zero_bomb = textures.get("zero_bomb", _tex_missile)
	_tex_heavy_rocket = textures.get("heavy_rocket", _tex_missile)
	_tex_v_p38 = textures.get("vulcan_p38", _tex_vulcan)
	_tex_v_p51 = textures.get("vulcan_p51", _tex_vulcan)
	_tex_v_spit = textures.get("vulcan_spitfire", _tex_vulcan)
	_tex_v_bf109 = textures.get("vulcan_bf109", _tex_vulcan)
	_tex_v_zero = textures.get("vulcan_zero", _tex_vulcan)
	_tex_v_shinden = textures.get("vulcan_shinden", _tex_vulcan)
	_tex_green_laser = textures.get("green_laser", _tex_vulcan)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	z_index = SpecConfig.Z_ENEMY_BULLETS if _is_enemy else SpecConfig.Z_PLAYER_BULLETS

func spawn(pos: Vector2, vel: Vector2, kind: int, dmg: int = 1, max_life: float = 4.0) -> bool:
	for _n in range(_cap):
		var idx: int = _cursor
		_cursor = (_cursor + 1) % _cap
		if _active[idx] == 0:
			_active[idx] = 1
			_kind[idx] = kind
			_pos[idx] = pos
			_vel[idx] = vel
			_dmg[idx] = dmg
			_life[idx] = max_life
			_active_count += 1
			if _active_count > _peak_count:
				_peak_count = _active_count
			return true
	return false

func clear_all() -> int:
	var cleared: int = _active_count
	_active.fill(0)
	_active_count = 0
	_cursor = 0
	queue_redraw()
	return cleared

func clear_in_radius(center: Vector2, radius: float) -> int:
	if _active_count == 0:
		return 0
	var r2: float = radius * radius
	var cleared: int = 0
	for i in range(_cap):
		if _active[i] == 0:
			continue
		if _pos[i].distance_squared_to(center) <= r2:
			_active[i] = 0
			_active_count -= 1
			cleared += 1
	if cleared > 0:
		queue_redraw()
	return cleared

func hit_box_consume(center: Vector2, half_size: Vector2) -> int:
	if _active_count == 0:
		return 0
	var dmg_total: int = 0
	for i in range(_cap):
		if _active[i] == 0:
			continue
		var p: Vector2 = _pos[i]
		if absf(p.x - center.x) <= half_size.x and absf(p.y - center.y) <= half_size.y:
			dmg_total += _dmg[i]
			_active[i] = 0
			_active_count -= 1
	if dmg_total > 0:
		queue_redraw()
	return dmg_total

func check_point_hit(center: Vector2, half_core: float) -> bool:
	if _active_count == 0:
		return false
	for i in range(_cap):
		if _active[i] == 0:
			continue
		var p: Vector2 = _pos[i]
		var br: float = 4.5 if _kind[i] == Kind.ENEMY_BIG else 2.5
		if absf(p.x - center.x) <= (half_core + br) and absf(p.y - center.y) <= (half_core + br):
			_active[i] = 0
			_active_count -= 1
			queue_redraw()
			return true
	return false

func get_active_count() -> int:
	return _active_count

func get_peak_count() -> int:
	return _peak_count

func step(delta: float, has_target: bool = false, target_pos: Vector2 = Vector2.ZERO) -> void:
	_anim_time += delta
	if _active_count == 0:
		return
	var min_x: float = -16.0
	var max_x: float = float(SpecConfig.VIEWPORT_W) + 16.0
	var min_y: float = -22.0
	var max_y: float = float(SpecConfig.VIEWPORT_H) + 20.0

	for i in range(_cap):
		if _active[i] == 0:
			continue
		var l: float = _life[i] - delta
		_life[i] = l
		if l <= 0.0:
			_active[i] = 0
			_active_count -= 1
			continue

		var v: Vector2 = _vel[i]
		if not _is_enemy and _kind[i] == Kind.PLAYER_HOMING and has_target:
			var desired := (target_pos - _pos[i]).normalized()
			var spd: float = v.length()
			var cur_dir := v / maxf(spd, 1.0)
			var new_dir := cur_dir.lerp(desired, minf(1.0, delta * 9.5)).normalized()
			v = new_dir * spd
			_vel[i] = v
			homing_steered_count += 1

		var p: Vector2 = _pos[i] + v * delta
		if p.x < min_x or p.x > max_x or p.y < min_y or p.y > max_y:
			_active[i] = 0
			_active_count -= 1
		else:
			_pos[i] = p
	queue_redraw()

func _draw() -> void:
	if _active_count == 0:
		return
	var shimmer: int = int(_anim_time * 12.0) & 1
	for i in range(_cap):
		if _active[i] == 0:
			continue
		var p: Vector2 = _pos[i].round()
		var k: int = _kind[i]
		match k:
			Kind.ENEMY_ORB:
				draw_texture_rect_region(_tex_orb, Rect2(p.x - 4.0, p.y - 4.0, 8.0, 8.0), Rect2(float(shimmer * 8), 0.0, 8.0, 8.0))
			Kind.ENEMY_CYAN:
				draw_texture_rect_region(_tex_cyan, Rect2(p.x - 4.0, p.y - 4.0, 8.0, 8.0), Rect2(float(shimmer * 8), 0.0, 8.0, 8.0))
			Kind.ENEMY_NEEDLE:
				draw_texture(_tex_needle, Vector2(p.x - 2.0, p.y - 4.0))
			Kind.ENEMY_BIG:
				draw_texture_rect_region(_tex_big, Rect2(p.x - 6.0, p.y - 6.0, 12.0, 12.0), Rect2(float(shimmer * 12), 0.0, 12.0, 12.0))
			Kind.PLAYER_VULCAN:
				draw_texture(_tex_vulcan, Vector2(p.x - 3.0, p.y - 7.0))
			Kind.PLAYER_VULCAN_P38:
				draw_texture(_tex_v_p38, Vector2(p.x - 5.0, p.y - 9.0))
			Kind.PLAYER_VULCAN_P51:
				draw_texture(_tex_v_p51, Vector2(p.x - 4.0, p.y - 8.0))
			Kind.PLAYER_VULCAN_SPIT:
				draw_texture(_tex_v_spit, Vector2(p.x - 4.0, p.y - 7.0))
			Kind.PLAYER_VULCAN_BF109:
				draw_texture(_tex_v_bf109, Vector2(p.x - 4.0, p.y - 8.0))
			Kind.PLAYER_VULCAN_ZERO:
				draw_texture(_tex_v_zero, Vector2(p.x - 3.0, p.y - 7.0))
			Kind.PLAYER_VULCAN_SHINDEN:
				draw_texture(_tex_v_shinden, Vector2(p.x - 5.0, p.y - 9.0))
			Kind.PLAYER_GREEN_LASER:
				draw_texture(_tex_green_laser, Vector2(p.x - 3.0, p.y - 11.0))
			Kind.PLAYER_MISSILE:
				draw_texture(_tex_missile, Vector2(p.x - 3.0, p.y - 6.0))
			Kind.PLAYER_HOMING:
				draw_texture(_tex_homing, Vector2(p.x - 3.0, p.y - 6.0))
			Kind.PLAYER_NAPALM:
				draw_texture(_tex_napalm, Vector2(p.x - 3.0, p.y - 6.0))
			Kind.PLAYER_ZERO_BOMB:
				draw_texture(_tex_zero_bomb, Vector2(p.x - 4.0, p.y - 5.0))
			Kind.PLAYER_HEAVY_ROCKET:
				draw_texture(_tex_heavy_rocket, Vector2(p.x - 4.0, p.y - 7.0))
