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

const KIND_COUNT: int = 17

# Compact O(active) dense arrays + Kind-batched drawing (<=4 OpenGL draw calls for 300+ bullets!)
var _cap: int = 512
var _is_enemy: bool = true
var _count: int = 0
var _peak_count: int = 0
var _kind: PackedByteArray
var _pos: PackedVector2Array
var _vel: PackedVector2Array
var _dmg: PackedInt32Array
var _life: PackedFloat32Array
var _anim_time: float = 0.0
var _was_non_empty: bool = false

var homing_steered_count: int = 0

# Reusable per-kind bucket lists for zero-allocation GPU texture batching
var _buckets: Array = []
var _textures: Array[Texture2D] = []

func configure(capacity: int, is_enemy_pool: bool, textures: Dictionary) -> void:
	_cap = capacity
	_is_enemy = is_enemy_pool
	_count = 0
	_peak_count = 0
	_kind = PackedByteArray(); _kind.resize(_cap)
	_pos = PackedVector2Array(); _pos.resize(_cap)
	_vel = PackedVector2Array(); _vel.resize(_cap)
	_dmg = PackedInt32Array(); _dmg.resize(_cap)
	_life = PackedFloat32Array(); _life.resize(_cap)

	_buckets.clear()
	for _k in range(KIND_COUNT):
		_buckets.append(PackedInt32Array())

	var fallback_v: Texture2D = textures["vulcan"]
	var fallback_m: Texture2D = textures["missile"]
	_textures = [
		textures["orb"],
		textures["cyan"],
		textures["needle"],
		textures["big"],
		fallback_v,
		fallback_m,
		textures.get("homing", fallback_m),
		textures.get("napalm", fallback_m),
		textures.get("zero_bomb", fallback_m),
		textures.get("heavy_rocket", fallback_m),
		textures.get("vulcan_p38", fallback_v),
		textures.get("vulcan_p51", fallback_v),
		textures.get("vulcan_spitfire", fallback_v),
		textures.get("vulcan_bf109", fallback_v),
		textures.get("vulcan_zero", fallback_v),
		textures.get("vulcan_shinden", fallback_v),
		textures.get("green_laser", fallback_v),
	]
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	z_index = SpecConfig.Z_ENEMY_BULLETS if _is_enemy else SpecConfig.Z_PLAYER_BULLETS

func spawn(pos: Vector2, vel: Vector2, kind: int, dmg: int = 1, max_life: float = 4.0) -> bool:
	if _count >= _cap:
		return false
	var idx: int = _count
	_count += 1
	_kind[idx] = kind
	_pos[idx] = pos
	_vel[idx] = vel
	_dmg[idx] = dmg
	_life[idx] = max_life
	if _count > _peak_count:
		_peak_count = _count
	return true

func _remove_swap(i: int) -> void:
	_count -= 1
	if i < _count:
		_kind[i] = _kind[_count]
		_pos[i] = _pos[_count]
		_vel[i] = _vel[_count]
		_dmg[i] = _dmg[_count]
		_life[i] = _life[_count]

func clear_all() -> int:
	var cleared: int = _count
	_count = 0
	if cleared > 0 or _was_non_empty:
		_was_non_empty = false
		queue_redraw()
	return cleared

func clear_in_radius(center: Vector2, radius: float) -> int:
	if _count == 0:
		return 0
	var r2: float = radius * radius
	var cleared: int = 0
	var i: int = _count - 1
	while i >= 0:
		if _pos[i].distance_squared_to(center) <= r2:
			_remove_swap(i)
			cleared += 1
		i -= 1
	if cleared > 0:
		queue_redraw()
	return cleared

func hit_box_consume(center: Vector2, half_size: Vector2) -> int:
	if _count == 0:
		return 0
	var dmg_total: int = 0
	var i: int = _count - 1
	while i >= 0:
		var p: Vector2 = _pos[i]
		if absf(p.x - center.x) <= half_size.x and absf(p.y - center.y) <= half_size.y:
			dmg_total += _dmg[i]
			_remove_swap(i)
		i -= 1
	if dmg_total > 0:
		queue_redraw()
	return dmg_total

func check_point_hit(center: Vector2, half_core: float) -> bool:
	if _count == 0:
		return false
	var i: int = _count - 1
	while i >= 0:
		var p: Vector2 = _pos[i]
		var br: float = 4.5 if _kind[i] == Kind.ENEMY_BIG else 2.5
		if absf(p.x - center.x) <= (half_core + br) and absf(p.y - center.y) <= (half_core + br):
			_remove_swap(i)
			queue_redraw()
			return true
		i -= 1
	return false

func get_active_count() -> int:
	return _count

func get_peak_count() -> int:
	return _peak_count

func get_avg_speed() -> float:
	if _count == 0:
		return 0.0
	var s: float = 0.0
	for i in range(_count):
		s += _vel[i].length()
	return s / float(_count)

func step(delta: float, has_target: bool = false, target_pos: Vector2 = Vector2.ZERO) -> void:
	_anim_time += delta
	if _count == 0:
		if _was_non_empty:
			_was_non_empty = false
			queue_redraw()
		return
	_was_non_empty = true
	var min_x: float = -16.0
	var max_x: float = float(SpecConfig.VIEWPORT_W) + 16.0
	var min_y: float = -22.0
	var max_y: float = float(SpecConfig.VIEWPORT_H) + 20.0

	var i: int = _count - 1
	while i >= 0:
		var l: float = _life[i] - delta
		if l <= 0.0:
			_remove_swap(i)
			i -= 1
			continue
		_life[i] = l

		var v: Vector2 = _vel[i]
		if not _is_enemy and _kind[i] == Kind.PLAYER_HOMING and has_target:
			var desired := (target_pos - _pos[i]).normalized()
			var spd: float = v.length()
			var cur_dir := v / maxf(spd, 1.0)
			v = cur_dir.lerp(desired, minf(1.0, delta * 9.5)).normalized() * spd
			_vel[i] = v
			homing_steered_count += 1

		var p: Vector2 = _pos[i] + v * delta
		if p.x < min_x or p.x > max_x or p.y < min_y or p.y > max_y:
			_remove_swap(i)
		else:
			_pos[i] = p
		i -= 1
	queue_redraw()

func _draw() -> void:
	if _count == 0:
		return
	var shimmer: int = int(_anim_time * 12.0) & 1

	# Group active bullets by texture Kind so Godot batches all same-texture quads into 1 GPU draw call!
	var k_start: int = 0 if _is_enemy else 4
	var k_end: int = 4 if _is_enemy else KIND_COUNT
	for k in range(k_start, k_end):
		var b: PackedInt32Array = _buckets[k]
		b.clear()
		_buckets[k] = b
	for i in range(_count):
		var k: int = _kind[i]
		var b: PackedInt32Array = _buckets[k]
		b.append(i)
		_buckets[k] = b

	var sc: float = SpecConfig.ASSET_SCALE
	var inv_sc: float = SpecConfig.ASSET_INV_SCALE
	if _is_enemy:
		# At most 4 GPU draw calls total regardless of whether 20 or 300 enemy bullets are on screen!
		var orb_src := Rect2(float(shimmer * 8) * sc, 0.0, 8.0 * sc, 8.0 * sc)
		var tex0: Texture2D = _textures[Kind.ENEMY_ORB]
		for idx in _buckets[Kind.ENEMY_ORB]:
			var p: Vector2 = _pos[idx]
			draw_texture_rect_region(tex0, Rect2(p.x - 4.0, p.y - 4.0, 8.0, 8.0), orb_src)
		var tex1: Texture2D = _textures[Kind.ENEMY_CYAN]
		for idx in _buckets[Kind.ENEMY_CYAN]:
			var p: Vector2 = _pos[idx]
			draw_texture_rect_region(tex1, Rect2(p.x - 4.0, p.y - 4.0, 8.0, 8.0), orb_src)
		var tex2: Texture2D = _textures[Kind.ENEMY_NEEDLE]
		var sz2: Vector2 = tex2.get_size() * inv_sc
		var half2: Vector2 = sz2 * 0.5
		for idx in _buckets[Kind.ENEMY_NEEDLE]:
			var p: Vector2 = _pos[idx]
			draw_texture_rect(tex2, Rect2(p - half2, sz2), false)
		var big_src := Rect2(float(shimmer * 12) * sc, 0.0, 12.0 * sc, 12.0 * sc)
		var tex3: Texture2D = _textures[Kind.ENEMY_BIG]
		for idx in _buckets[Kind.ENEMY_BIG]:
			var p: Vector2 = _pos[idx]
			draw_texture_rect_region(tex3, Rect2(p.x - 6.0, p.y - 6.0, 12.0, 12.0), big_src)
	else:
		for k in range(k_start, k_end):
			var bucket: PackedInt32Array = _buckets[k]
			if bucket.is_empty():
				continue
			var tex: Texture2D = _textures[k]
			var sz: Vector2 = tex.get_size() * inv_sc
			var half: Vector2 = sz * 0.5
			for idx in bucket:
				draw_texture_rect(tex, Rect2(_pos[idx] - half, sz), false)
