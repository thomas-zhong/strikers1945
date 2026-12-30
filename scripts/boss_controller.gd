class_name BossController
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const BulletPoolScript = preload("res://scripts/bullet_pool.gd")

enum State {
	INACTIVE = 0,
	ENTERING = 1,
	FORM_1 = 2,
	TRANSFORMING = 3,
	FORM_2 = 4,
	DYING = 5,
	DEFEATED = 6,
}

var max_hp: int = 240
var form2_threshold: int = 120
var pattern_style: int = 0
const TURRET_MAX_HP: int = 24

var state: int = State.INACTIVE
var hp: int = 240
var pos: Vector2 = Vector2(112.0, -70.0)
var form_transformed: bool = false
var turrets_destroyed: int = 0
var patterns_fired: int = 0

var _body_sp: Sprite2D
var _body_mat: ShaderMaterial
var _shadow_sp: Sprite2D
var _turret_l: Sprite2D
var _turret_l_mat: ShaderMaterial
var _turret_r: Sprite2D
var _turret_r_mat: ShaderMaterial
var _turret_l_hp: int = TURRET_MAX_HP
var _turret_r_hp: int = TURRET_MAX_HP
var _turret_l_flash: float = 0.0
var _turret_r_flash: float = 0.0
var _body_flash: float = 0.0

var _tex: Dictionary = {}
var _bullets: Node2D
var _fx: Node2D

var _age: float = 0.0
var _state_t: float = 0.0
var _pattern_idx: int = 0
var _pattern_t: float = 0.0
var _fire_cd: float = 0.0
var _sniper_cd: float = 0.0
var _spiral_ang: float = 0.0
var _death_blast_cd: float = 0.0

func configure(textures: Dictionary, flash_shader: Shader, enemy_bullets: Node2D, fx_pool: Node2D) -> void:
	_tex = textures
	_bullets = enemy_bullets
	_fx = fx_pool

	_shadow_sp = Sprite2D.new()
	_shadow_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_shadow_sp.z_index = SpecConfig.Z_SHADOW
	_shadow_sp.modulate = Color(0.0, 0.0, 0.0, SpecConfig.SHADOW_ALPHA)
	_shadow_sp.visible = false
	add_child(_shadow_sp)

	_body_sp = Sprite2D.new()
	_body_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_body_sp.z_index = SpecConfig.Z_ENEMIES
	_body_mat = ShaderMaterial.new()
	_body_mat.shader = flash_shader
	_body_mat.set_shader_parameter("flash_amount", 0.0)
	_body_sp.material = _body_mat
	_body_sp.visible = false
	add_child(_body_sp)

	_turret_l_mat = ShaderMaterial.new()
	_turret_l_mat.shader = flash_shader
	_turret_l = _make_turret(textures["turret"], _turret_l_mat)
	add_child(_turret_l)

	_turret_r_mat = ShaderMaterial.new()
	_turret_r_mat.shader = flash_shader
	_turret_r = _make_turret(textures["turret"], _turret_r_mat)
	add_child(_turret_r)

func _make_turret(tex: Texture2D, mat: ShaderMaterial) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sp.z_index = SpecConfig.Z_ENEMIES + 1
	sp.material = mat
	sp.visible = false
	return sp

func reset() -> void:
	state = State.INACTIVE
	hp = max_hp
	form_transformed = false
	turrets_destroyed = 0
	patterns_fired = 0
	_turret_l_hp = TURRET_MAX_HP
	_turret_r_hp = TURRET_MAX_HP
	_body_sp.visible = false
	_shadow_sp.visible = false
	_turret_l.visible = false
	_turret_r.visible = false

func start_stage_boss(boss_textures: Dictionary, target_hp: int, style_idx: int) -> void:
	_tex = boss_textures
	max_hp = target_hp
	form2_threshold = target_hp / 2
	pattern_style = style_idx
	start_encounter()

func start_encounter() -> void:
	reset()
	state = State.ENTERING
	pos = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, -68.0)
	_age = 0.0
	_state_t = 0.0
	_pattern_idx = 0
	_pattern_t = 0.0
	_fire_cd = 0.35
	_sniper_cd = 0.55
	_body_sp.texture = _tex["form1"]
	_shadow_sp.texture = _tex["form1_shadow"]
	_body_sp.visible = true
	_shadow_sp.visible = true
	_turret_l.visible = true
	_turret_r.visible = true
	_sync_visuals()

func is_active() -> bool:
	return state != State.INACTIVE and state != State.DEFEATED

func get_hp_ratio() -> float:
	return clampf(float(hp) / float(maxi(1, max_hp)), 0.0, 1.0)

func apply_bomb_damage(dmg: int, on_event: Callable) -> void:
	if state == State.FORM_1 or state == State.FORM_2:
		_damage_body(dmg, on_event)
		if state == State.FORM_1:
			if _turret_l_hp > 0:
				_damage_turret(true, dmg / 2, on_event)
			if _turret_r_hp > 0:
				_damage_turret(false, dmg / 2, on_event)

func step(delta: float, player_pos: Vector2, player_bullets: Node2D, on_event: Callable) -> void:
	if state == State.INACTIVE or state == State.DEFEATED:
		return
	_age += delta
	_state_t += delta

	# Decay hit-flashes (0.06s solid white)
	if _body_flash > 0.0:
		_body_flash = maxf(0.0, _body_flash - delta)
		_body_mat.set_shader_parameter("flash_amount", 1.0 if _body_flash > 0.0 else 0.0)
	if _turret_l_flash > 0.0:
		_turret_l_flash = maxf(0.0, _turret_l_flash - delta)
		_turret_l_mat.set_shader_parameter("flash_amount", 1.0 if _turret_l_flash > 0.0 else 0.0)
	if _turret_r_flash > 0.0:
		_turret_r_flash = maxf(0.0, _turret_r_flash - delta)
		_turret_r_mat.set_shader_parameter("flash_amount", 1.0 if _turret_r_flash > 0.0 else 0.0)

	match state:
		State.ENTERING:
			pos.y = move_toward(pos.y, 76.0, 62.0 * delta)
			if pos.y >= 76.0:
				state = State.FORM_1
				_state_t = 0.0
		State.FORM_1:
			pos.x = float(SpecConfig.VIEWPORT_W) * 0.5 + sin(_state_t * 0.9) * 24.0
			pos.y = 76.0 + sin(_state_t * 1.4) * 6.0
			_check_player_hits(player_bullets, on_event)
			_step_form1_patterns(delta, player_pos)
		State.TRANSFORMING:
			# Dramatic 0.90s Form 1 -> Form 2 mecha transformation
			_body_mat.set_shader_parameter("flash_amount", 1.0 if (int(_state_t * 22.0) & 1) == 0 else 0.0)
			_death_blast_cd -= delta
			if _death_blast_cd <= 0.0:
				_death_blast_cd = 0.16
				var off := Vector2(sin(_state_t * 37.0) * 44.0, cos(_state_t * 29.0) * 24.0)
				_fx.spawn_large(pos + off, 2.5)
			if _state_t >= 0.90:
				state = State.FORM_2
				form_transformed = true
				_state_t = 0.0
				_pattern_idx = 2
				_pattern_t = 0.0
				_fire_cd = 0.15
				_sniper_cd = 0.25
				_body_sp.texture = _tex["form2"]
				_shadow_sp.texture = _tex["form2_shadow"]
				_turret_l.visible = false
				_turret_r.visible = false
				_body_mat.set_shader_parameter("flash_amount", 0.0)
				_fx.spawn_large(pos, 4.0)
				on_event.call("transformed", 2500, pos)
		State.FORM_2:
			pos.x = float(SpecConfig.VIEWPORT_W) * 0.5 + sin(_state_t * 1.45) * 34.0
			pos.y = 82.0 + sin(_state_t * 2.1) * 10.0
			_check_player_hits(player_bullets, on_event)
			_step_form2_patterns(delta, player_pos)
		State.DYING:
			_death_blast_cd -= delta
			if _death_blast_cd <= 0.0:
				_death_blast_cd = 0.14
				var off := Vector2(sin(_state_t * 41.0) * 48.0, cos(_state_t * 33.0) * 34.0)
				_fx.spawn_large(pos + off, 3.5)
			if _state_t >= 1.15:
				state = State.DEFEATED
				_body_sp.visible = false
				_shadow_sp.visible = false
				_bullets.clear_all()
				on_event.call("defeated", 10000, pos)

	_sync_visuals()

func _check_player_hits(player_bullets: Node2D, on_event: Callable) -> void:
	if state == State.FORM_1:
		if _turret_l_hp > 0:
			var hl: int = player_bullets.hit_box_consume(_turret_l.position, Vector2(14.0, 16.0))
			if hl > 0:
				_damage_turret(true, hl, on_event)
		if _turret_r_hp > 0:
			var hr: int = player_bullets.hit_box_consume(_turret_r.position, Vector2(14.0, 16.0))
			if hr > 0:
				_damage_turret(false, hr, on_event)
	var half := Vector2(54.0, 38.0) if state == State.FORM_1 else Vector2(46.0, 36.0)
	var hb: int = player_bullets.hit_box_consume(pos, half)
	if hb > 0:
		_damage_body(hb, on_event)

func _damage_turret(is_left: bool, dmg: int, on_event: Callable) -> void:
	if is_left:
		_turret_l_hp -= dmg
		_turret_l_flash = SpecConfig.HIT_FLASH_DUR
		_turret_l_mat.set_shader_parameter("flash_amount", 1.0)
		_fx.spawn_spark(_turret_l.position + Vector2(0.0, 8.0))
		if _turret_l_hp <= 0:
			_turret_l.visible = false
			turrets_destroyed += 1
			_fx.spawn_large(_turret_l.position, 2.5)
			on_event.call("turret_destroyed", 2000, _turret_l.position)
	else:
		_turret_r_hp -= dmg
		_turret_r_flash = SpecConfig.HIT_FLASH_DUR
		_turret_r_mat.set_shader_parameter("flash_amount", 1.0)
		_fx.spawn_spark(_turret_r.position + Vector2(0.0, 8.0))
		if _turret_r_hp <= 0:
			_turret_r.visible = false
			turrets_destroyed += 1
			_fx.spawn_large(_turret_r.position, 2.5)
			on_event.call("turret_destroyed", 2000, _turret_r.position)

func _damage_body(dmg: int, on_event: Callable) -> void:
	hp = maxi(0, hp - dmg)
	_body_flash = SpecConfig.HIT_FLASH_DUR
	_body_mat.set_shader_parameter("flash_amount", 1.0)
	_fx.spawn_spark(pos + Vector2(0.0, 22.0))
	if state == State.FORM_1 and hp <= form2_threshold:
		state = State.TRANSFORMING
		_state_t = 0.0
		_death_blast_cd = 0.0
		_bullets.clear_all()
		_fx.spawn_large(pos, 3.5)
	elif state == State.FORM_2 and hp <= 0:
		state = State.DYING
		_state_t = 0.0
		_death_blast_cd = 0.0
		_bullets.clear_all()
		on_event.call("dying", 0, pos)

func _step_form1_patterns(delta: float, player_pos: Vector2) -> void:
	_pattern_t += delta
	if _pattern_t >= 4.0:
		_pattern_t = 0.0
		_pattern_idx = 1 - _pattern_idx

	_fire_cd -= delta
	if _fire_cd <= 0.0:
		patterns_fired |= (1 << _pattern_idx)
		if _pattern_idx == 0:
			# Pattern 1A: 16-way radial core burst (148 px/s)
			_fire_cd = 0.42
			var core_p := pos + Vector2(0.0, 12.0)
			for i in range(16):
				var ang: float = _spiral_ang + float(i) * TAU / 16.0
				_bullets.spawn(core_p, Vector2(cos(ang), sin(ang)) * SpecConfig.BULLET_SPEED_RADIAL, BulletPoolScript.Kind.ENEMY_ORB)
			_spiral_ang += 0.22
		else:
			# Pattern 1B: Twin-prow sweeping needle fan + magenta big orbs
			_fire_cd = 0.30
			for sx in [-44.0, 44.0]:
				var p_gun := pos + Vector2(sx, 36.0)
				var base_a: float = (player_pos - p_gun).angle()
				for j in [-2, -1, 0, 1, 2]:
					var a: float = base_a + float(j) * 0.14
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if j == 0 else BulletPoolScript.Kind.ENEMY_NEEDLE
					_bullets.spawn(p_gun, Vector2(cos(a), sin(a)) * SpecConfig.BULLET_SPEED_RADIAL, k)

	# Side destructible turrets fire high-speed aimed cyan sniper rounds (189 px/s)
	_sniper_cd -= delta
	if _sniper_cd <= 0.0:
		_sniper_cd = 0.65
		if _turret_l_hp > 0:
			var dl := (player_pos - _turret_l.position).normalized()
			_bullets.spawn(_turret_l.position + Vector2(0.0, 14.0), dl * SpecConfig.BULLET_SPEED_SNIPER, BulletPoolScript.Kind.ENEMY_CYAN)
		if _turret_r_hp > 0:
			var dr := (player_pos - _turret_r.position).normalized()
			_bullets.spawn(_turret_r.position + Vector2(0.0, 14.0), dr * SpecConfig.BULLET_SPEED_SNIPER, BulletPoolScript.Kind.ENEMY_CYAN)

func _step_form2_patterns(delta: float, player_pos: Vector2) -> void:
	# Stage-themed Form 2 Mecha bullet patterns across all 8 striker2.mp4 stages!
	_fire_cd -= delta
	if _fire_cd <= 0.0:
		patterns_fired |= (1 << 2)
		var core_p := pos + Vector2(0.0, 8.0)
		match pattern_style:
			5:
				# Stage 1-6 Rotating 6-Wing Star-Core: 6 concentrated star-arms spinning!
				_fire_cd = 0.10
				for arm in range(6):
					var base_a: float = _spiral_ang + float(arm) * TAU / 6.0
					for sub in [-0.07, 0.0, 0.07]:
						var k: int = BulletPoolScript.Kind.ENEMY_CYAN if sub == 0.0 else BulletPoolScript.Kind.ENEMY_ORB
						_bullets.spawn(core_p, Vector2(cos(base_a + sub), sin(base_a + sub)) * SpecConfig.BULLET_SPEED_RADIAL, k)
				_spiral_ang += 0.24
			6:
				# Stage 1-7 White Armored Hangar Mech: alternating twin cross-curtains!
				_fire_cd = 0.13
				for i in range(20):
					var a: float = _spiral_ang + float(i) * TAU / 20.0
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if (i % 5 == 0) else BulletPoolScript.Kind.ENEMY_NEEDLE
					_bullets.spawn(core_p, Vector2(cos(a), sin(a)) * (SpecConfig.BULLET_SPEED_RADIAL * 1.08), k)
				_spiral_ang -= 0.19
			7:
				# Stage 1-8 Crimson Alien Crystal Final Core: dual counter-rotating 28-way spiral storm!
				_fire_cd = 0.11
				for i in range(28):
					var a: float = _spiral_ang + float(i) * TAU / 28.0
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if (i % 4 == 0) else (BulletPoolScript.Kind.ENEMY_CYAN if (i % 2 == 0) else BulletPoolScript.Kind.ENEMY_ORB)
					_bullets.spawn(core_p, Vector2(cos(a), sin(a)) * (SpecConfig.BULLET_SPEED_RADIAL * 1.06), k)
				_spiral_ang += 0.29
			_:
				_fire_cd = 0.12 if pattern_style != 2 else 0.15
				var n_way: int = 24 if pattern_style != 1 else 20
				var ang_step: float = 0.18 + float(pattern_style) * 0.05
				for i in range(n_way):
					var ang: float = _spiral_ang + float(i) * TAU / float(n_way)
					var k: int = BulletPoolScript.Kind.ENEMY_ORB
					if pattern_style == 1 and (i % 3 == 0):
						k = BulletPoolScript.Kind.ENEMY_CYAN
					elif pattern_style == 2 and (i % 2 == 0):
						k = BulletPoolScript.Kind.ENEMY_BIG
					elif i % 4 == 0:
						k = BulletPoolScript.Kind.ENEMY_BIG
					_bullets.spawn(core_p, Vector2(cos(ang), sin(ang)) * SpecConfig.BULLET_SPEED_RADIAL, k)
				_spiral_ang += ang_step

	_sniper_cd -= delta
	if _sniper_cd <= 0.0:
		_sniper_cd = 0.24
		for sx in [-48.0, 48.0]:
			var arm_p := pos + Vector2(sx, 36.0)
			var base_a: float = (player_pos - arm_p).angle()
			for j in [-1, 0, 1]:
				var a: float = base_a + float(j) * 0.12
				var k: int = BulletPoolScript.Kind.ENEMY_CYAN if j == 0 else BulletPoolScript.Kind.ENEMY_NEEDLE
				_bullets.spawn(arm_p, Vector2(cos(a), sin(a)) * SpecConfig.BULLET_SPEED_SNIPER, k)

func _sync_visuals() -> void:
	var p := pos.round()
	_body_sp.position = p
	_shadow_sp.position = (pos + SpecConfig.SHADOW_OFFSET * 1.15).round()
	# Place turrets nicely according to boss width (narrow vertical carriers/trains vs wide fortresses)
	var tx_off: float = 28.0 if (pattern_style == 1 or pattern_style == 2 or pattern_style == 3) else 44.0
	_turret_l.position = (p + Vector2(-tx_off, 18.0)).round()
	_turret_r.position = (p + Vector2(tx_off, 18.0)).round()
