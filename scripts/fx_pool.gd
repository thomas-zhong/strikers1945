class_name FxPool
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")

enum Kind {
	SMALL_EXP = 0,
	LARGE_EXP = 1,
	HIT_SPARK = 2,
}

const CAP: int = 96

# Compact O(active) dense arrays + Kind-batched drawing (<=3 OpenGL draw calls!)
var _count: int = 0
var _kind: PackedByteArray
var _pos: PackedVector2Array
var _age: PackedFloat32Array
var _dur: PackedFloat32Array
var _was_non_empty: bool = false

var _tex_small: Texture2D
var _tex_large: Texture2D
var _tex_spark: Texture2D

var _shake_time: float = 0.0
var _shake_max_time: float = 0.01
var _shake_amp: float = 0.0
var _shake_offset: Vector2 = Vector2.ZERO

func configure(textures: Dictionary) -> void:
	_count = 0
	_kind = PackedByteArray(); _kind.resize(CAP)
	_pos = PackedVector2Array(); _pos.resize(CAP)
	_age = PackedFloat32Array(); _age.resize(CAP)
	_dur = PackedFloat32Array(); _dur.resize(CAP)

	_tex_small = textures["exp_small"]
	_tex_large = textures["exp_large"]
	_tex_spark = textures["hit_spark"]
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	z_index = SpecConfig.Z_EXPLOSIONS

func spawn_small(pos: Vector2) -> void:
	_spawn_raw(pos, Kind.SMALL_EXP, SpecConfig.EXPLOSION_SMALL_DUR)

func spawn_large(pos: Vector2, shake: float = 3.0) -> void:
	_spawn_raw(pos, Kind.LARGE_EXP, SpecConfig.EXPLOSION_LARGE_DUR)
	if shake > 0.0:
		add_shake(shake, 0.22)

func spawn_spark(pos: Vector2) -> void:
	_spawn_raw(pos, Kind.HIT_SPARK, 0.08)

func add_shake(amplitude: float, duration: float) -> void:
	if amplitude >= _shake_amp or _shake_time <= 0.0:
		_shake_amp = amplitude
		_shake_time = duration
		_shake_max_time = maxf(0.01, duration)

func get_shake_offset() -> Vector2:
	return _shake_offset

func get_active_count() -> int:
	return _count

func clear_all() -> void:
	_count = 0
	_shake_time = 0.0
	_shake_offset = Vector2.ZERO
	if _was_non_empty:
		_was_non_empty = false
		queue_redraw()

func _spawn_raw(pos: Vector2, k: int, dur: float) -> void:
	if _count >= CAP:
		return
	var idx: int = _count
	_count += 1
	_kind[idx] = k
	_pos[idx] = pos
	_age[idx] = 0.0
	_dur[idx] = dur

func step(delta: float) -> void:
	if _shake_time > 0.0:
		_shake_time = maxf(0.0, _shake_time - delta)
		var decay: float = _shake_time / _shake_max_time
		var amp: float = _shake_amp * decay
		_shake_offset = Vector2(
			sin(_shake_time * 95.0) * amp,
			cos(_shake_time * 123.0) * amp
		)
	else:
		_shake_offset = Vector2.ZERO

	if _count == 0:
		if _was_non_empty:
			_was_non_empty = false
			queue_redraw()
		return
	_was_non_empty = true
	var i: int = _count - 1
	while i >= 0:
		_age[i] += delta
		if _age[i] >= _dur[i]:
			_count -= 1
			if i < _count:
				_kind[i] = _kind[_count]
				_pos[i] = _pos[_count]
				_age[i] = _age[_count]
				_dur[i] = _dur[_count]
		i -= 1
	queue_redraw()

func _draw() -> void:
	if _count == 0:
		return
	var sc: float = SpecConfig.ASSET_SCALE
	# Batched by texture Kind (<= 3 draw calls total!)
	for i in range(_count):
		if _kind[i] == Kind.SMALL_EXP:
			var t: float = clampf(_age[i] / maxf(0.001, _dur[i]), 0.0, 0.999)
			var p: Vector2 = _pos[i]
			var fi: int = mini(7, int(t * 8.0))
			draw_texture_rect_region(_tex_small, Rect2(p.x - 12.0, p.y - 12.0, 24.0, 24.0), Rect2(float(fi * 24) * sc, 0.0, 24.0 * sc, 24.0 * sc))
	for i in range(_count):
		if _kind[i] == Kind.LARGE_EXP:
			var t: float = clampf(_age[i] / maxf(0.001, _dur[i]), 0.0, 0.999)
			var p: Vector2 = _pos[i]
			var fi: int = mini(11, int(t * 12.0))
			draw_texture_rect_region(_tex_large, Rect2(p.x - 28.0, p.y - 28.0, 56.0, 56.0), Rect2(float(fi * 56) * sc, 0.0, 56.0 * sc, 56.0 * sc))
	for i in range(_count):
		if _kind[i] == Kind.HIT_SPARK:
			var t: float = clampf(_age[i] / maxf(0.001, _dur[i]), 0.0, 0.999)
			var p: Vector2 = _pos[i]
			var fi: int = mini(2, int(t * 3.0))
			draw_texture_rect_region(_tex_spark, Rect2(p.x - 5.0, p.y - 5.0, 10.0, 10.0), Rect2(float(fi * 10) * sc, 0.0, 10.0 * sc, 10.0 * sc))
