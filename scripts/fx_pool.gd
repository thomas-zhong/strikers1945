class_name FxPool
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")

enum Kind {
	SMALL_EXP = 0,
	LARGE_EXP = 1,
	HIT_SPARK = 2,
}

const CAP: int = 96

var _active: PackedByteArray
var _kind: PackedByteArray
var _pos: PackedVector2Array
var _age: PackedFloat32Array
var _dur: PackedFloat32Array
var _active_count: int = 0
var _cursor: int = 0

var _tex_small: Texture2D
var _tex_large: Texture2D
var _tex_spark: Texture2D

var _shake_time: float = 0.0
var _shake_max_time: float = 0.01
var _shake_amp: float = 0.0
var _shake_offset: Vector2 = Vector2.ZERO

func configure(textures: Dictionary) -> void:
	_active = PackedByteArray(); _active.resize(CAP); _active.fill(0)
	_kind = PackedByteArray(); _kind.resize(CAP); _kind.fill(0)
	_pos = PackedVector2Array(); _pos.resize(CAP)
	_age = PackedFloat32Array(); _age.resize(CAP)
	_dur = PackedFloat32Array(); _dur.resize(CAP)
	_active_count = 0
	_cursor = 0

	_tex_small = textures["exp_small"]
	_tex_large = textures["exp_large"]
	_tex_spark = textures["hit_spark"]
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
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
	return _active_count

func clear_all() -> void:
	_active.fill(0)
	_active_count = 0
	_shake_time = 0.0
	_shake_offset = Vector2.ZERO
	queue_redraw()

func _spawn_raw(pos: Vector2, k: int, dur: float) -> void:
	for _n in range(CAP):
		var idx: int = _cursor
		_cursor = (_cursor + 1) % CAP
		if _active[idx] == 0:
			_active[idx] = 1
			_kind[idx] = k
			_pos[idx] = pos
			_age[idx] = 0.0
			_dur[idx] = dur
			_active_count += 1
			return

func step(delta: float) -> void:
	if _shake_time > 0.0:
		_shake_time = maxf(0.0, _shake_time - delta)
		var decay: float = _shake_time / _shake_max_time
		var amp: float = _shake_amp * decay
		_shake_offset = Vector2(
			roundf(sin(_shake_time * 95.0) * amp),
			roundf(cos(_shake_time * 123.0) * amp)
		)
	else:
		_shake_offset = Vector2.ZERO

	if _active_count == 0:
		return
	for i in range(CAP):
		if _active[i] == 0:
			continue
		_age[i] += delta
		if _age[i] >= _dur[i]:
			_active[i] = 0
			_active_count -= 1
	queue_redraw()

func _draw() -> void:
	if _active_count == 0:
		return
	for i in range(CAP):
		if _active[i] == 0:
			continue
		var t: float = clampf(_age[i] / maxf(0.001, _dur[i]), 0.0, 0.999)
		var p: Vector2 = _pos[i].round()
		match _kind[i]:
			Kind.SMALL_EXP:
				var fi: int = mini(7, int(t * 8.0))
				draw_texture_rect_region(_tex_small, Rect2(p.x - 12.0, p.y - 12.0, 24.0, 24.0), Rect2(float(fi * 24), 0.0, 24.0, 24.0))
			Kind.LARGE_EXP:
				var fi: int = mini(11, int(t * 12.0))
				draw_texture_rect_region(_tex_large, Rect2(p.x - 28.0, p.y - 28.0, 56.0, 56.0), Rect2(float(fi * 56), 0.0, 56.0, 56.0))
			Kind.HIT_SPARK:
				var fi: int = mini(2, int(t * 3.0))
				draw_texture_rect_region(_tex_spark, Rect2(p.x - 5.0, p.y - 5.0, 10.0, 10.0), Rect2(float(fi * 10), 0.0, 10.0, 10.0))
