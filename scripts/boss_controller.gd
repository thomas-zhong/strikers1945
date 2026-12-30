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

const TRANSFORM_DUR: float = 1.20
const F1_BURST_DURS: Array[float] = [1.90, 2.00, 2.10, 2.20, 2.40, 2.60, 2.80, 3.00]
const F1_REST_DURS: Array[float] = [0.95, 0.85, 0.80, 0.72, 0.60, 0.52, 0.45, 0.40]
const F2_BURST_DURS: Array[float] = [2.00, 2.10, 2.20, 2.30, 2.60, 2.80, 3.20, 99.0]
const F2_REST_DURS: Array[float] = [0.90, 0.80, 0.75, 0.68, 0.55, 0.48, 0.30, 0.00]

var max_hp: int = 440
var form2_threshold: int = 242
var turret_max_hp: int = 32
var bomb_resist_mult: float = 0.90
var bomb_cap_pct: float = 0.55
var rest_mult: float = 1.0
var pattern_style: int = 0

var state: int = State.INACTIVE
var hp: int = 440
var pos: Vector2 = Vector2(112.0, -70.0)
var form_transformed: bool = false
var turrets_destroyed: int = 0
var patterns_fired: int = 0

var _body_sp: Sprite2D
var _body_mat: ShaderMaterial
var _glow_sp: Sprite2D
var _glow_mat: CanvasItemMaterial
var _shadow_sp: Sprite2D
var _turret_l: Sprite2D
var _turret_l_mat: ShaderMaterial
var _turret_r: Sprite2D
var _turret_r_mat: ShaderMaterial
var _turret_l_hp: int = 32
var _turret_r_hp: int = 32
var _turret_l_flash: float = 0.0
var _turret_r_flash: float = 0.0
var _body_flash: float = 0.0
var _shield_flash: float = 0.0
var _glow_flare: float = 0.0
var _body_dmg_frac: float = 0.0

# Phase-Gate & Bomb Anti-Spam / Phase-Cap State
var _phase_gate_bomb_id: int = -1
var _cur_bomb_id: int = -1
var _cur_bomb_dmg_dealt: int = 0
var _last_bomb_tick_age: float = -99.0
var _cur_bomb_spam_mult: float = 1.0

var _tex: Dictionary = {}
var _bullets: Node2D
var _fx: Node2D

var _age: float = 0.0
var _state_t: float = 0.0
var _pattern_idx: int = 0
var _pattern_t: float = 0.0
var _fire_cd: float = 0.0
var _sniper_cd: float = 0.0
var _rage_cd: float = 0.0
var _spiral_ang: float = 0.0
var _rage_ang: float = 0.0
var _burst_t: float = 0.0
var _resting: bool = false
var _death_blast_cd: float = 0.0

func configure(textures: Dictionary, flash_shader: Shader, enemy_bullets: Node2D, fx_pool: Node2D) -> void:
	_tex = textures
	_bullets = enemy_bullets
	_fx = fx_pool

	_shadow_sp = Sprite2D.new()
	_shadow_sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_shadow_sp.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
	_shadow_sp.z_index = SpecConfig.Z_SHADOW
	_shadow_sp.modulate = Color(0.0, 0.0, 0.0, SpecConfig.SHADOW_ALPHA)
	_shadow_sp.visible = false
	add_child(_shadow_sp)

	_body_sp = Sprite2D.new()
	_body_sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_body_sp.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
	_body_sp.z_index = SpecConfig.Z_ENEMIES
	_body_mat = ShaderMaterial.new()
	var scifi_sh: Shader = load("res://shaders/boss_scifi.gdshader")
	_body_mat.shader = scifi_sh if scifi_sh != null else flash_shader
	_body_mat.set_shader_parameter("flash_amount", 0.0)
	_body_mat.set_shader_parameter("shield_flash", 0.0)
	_body_mat.set_shader_parameter("overheat", 0.0)
	_body_sp.material = _body_mat
	_body_sp.visible = false
	add_child(_body_sp)

	# Star Trek Additive Emissive Pulse Layer (+1 DC: warp coils, deflector core, deck windows!)
	_glow_mat = CanvasItemMaterial.new()
	_glow_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow_sp = Sprite2D.new()
	_glow_sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_glow_sp.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
	_glow_sp.z_index = SpecConfig.Z_ENEMIES
	_glow_sp.material = _glow_mat
	_glow_sp.visible = false
	add_child(_glow_sp)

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
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	sp.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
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
	_turret_l_hp = turret_max_hp
	_turret_r_hp = turret_max_hp
	_body_sp.visible = false
	_glow_sp.visible = false
	_shadow_sp.visible = false
	_turret_l.visible = false
	_turret_r.visible = false
	_shield_flash = 0.0
	_glow_flare = 0.0
	_body_dmg_frac = 0.0
	_phase_gate_bomb_id = -1
	_cur_bomb_id = -1
	_cur_bomb_dmg_dealt = 0
	_last_bomb_tick_age = -99.0
	_cur_bomb_spam_mult = 1.0

func start_stage_boss(boss_textures: Dictionary, target_hp: int, style_idx: int, cfg: Dictionary = {}) -> void:
	_tex = boss_textures
	max_hp = maxi(40, target_hp)
	var f2_ratio: float = clampf(float(cfg.get("form2_ratio", 0.55)), 0.45, 0.65)
	form2_threshold = maxi(20, int(roundf(float(max_hp) * f2_ratio)))
	turret_max_hp = maxi(16, int(cfg.get("turret_hp", 32)))
	bomb_resist_mult = clampf(float(cfg.get("bomb_mult", 0.90)), 0.45, 1.35)
	bomb_cap_pct = clampf(float(cfg.get("bomb_cap_pct", 0.45)), 0.18, 0.80)
	rest_mult = clampf(float(cfg.get("rest_mult", 1.0)), 0.55, 1.50)
	pattern_style = clampi(style_idx, 0, 7)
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
	_rage_cd = 0.65
	_burst_t = 0.0
	_resting = false
	_body_sp.texture = _tex["form1"]
	_shadow_sp.texture = _tex["form1_shadow"]
	var em1: Texture2D = _tex.get("form1_emissive", null)
	_glow_sp.texture = em1
	_glow_sp.visible = (em1 != null)
	_body_sp.visible = true
	_shadow_sp.visible = true
	_turret_l.visible = true
	_turret_r.visible = true
	_sync_visuals()

func is_active() -> bool:
	return state != State.INACTIVE and state != State.DEFEATED

func get_hp_ratio() -> float:
	return clampf(float(hp) / float(maxi(1, max_hp)), 0.0, 1.0)

func get_form2_hp_ratio() -> float:
	if state == State.FORM_1 or state == State.ENTERING or state == State.TRANSFORMING:
		return 1.0
	return clampf(float(hp) / float(maxi(1, form2_threshold)), 0.0, 1.0)

# Gameplay Bomb damage: enforces Phase-Gate cross-phase lock, per-stage resistance,
# per-phase soft damage cap (Shinden +8% burst bonus), and 4s consecutive-bomb emergency armor!
func apply_bomb_damage(dmg: int, on_event: Callable, bomb_id: int = 0, is_shinden: bool = false) -> void:
	if state != State.FORM_1 and state != State.FORM_2:
		return
	if bomb_id > 0 and bomb_id == _phase_gate_bomb_id:
		return

	if bomb_id != _cur_bomb_id:
		if _last_bomb_tick_age > -50.0 and (_age - _last_bomb_tick_age) < 4.0:
			_cur_bomb_spam_mult = 0.65
		else:
			_cur_bomb_spam_mult = 1.0
		_cur_bomb_id = bomb_id
		_cur_bomb_dmg_dealt = 0
	_last_bomb_tick_age = _age

	var phase_hp: int = (max_hp - form2_threshold) if state == State.FORM_1 else form2_threshold
	var eff_cap_pct: float = bomb_cap_pct + (0.08 if is_shinden else 0.0)
	var cap_hp: int = maxi(20, int(roundf(float(phase_hp) * eff_cap_pct)))
	var scaled: int = maxi(1, int(roundf(float(dmg) * bomb_resist_mult * _cur_bomb_spam_mult)))
	var rem: int = maxi(0, cap_hp - _cur_bomb_dmg_dealt)
	var final_dmg: int = mini(scaled, rem)
	if final_dmg > 0:
		_cur_bomb_dmg_dealt += final_dmg
		_damage_body(final_dmg, on_event, bomb_id, true)
	else:
		# Visual feedback that Boss emergency armor absorbed excess Bomb tick
		_shield_flash = maxf(_shield_flash, 0.75)

	if state == State.FORM_1:
		var splash: int = maxi(1, int(roundf(float(dmg) * 0.35)))
		if _turret_l_hp > 0:
			_damage_turret(true, splash, on_event)
		if _turret_r_hp > 0:
			_damage_turret(false, splash, on_event)

# Verification / Benchmark true-damage helper: bypasses Bomb resistance & soft cap while keeping Phase-Gate!
func apply_true_damage(dmg: int, on_event: Callable) -> void:
	if state == State.FORM_1 or state == State.FORM_2:
		_damage_body(dmg, on_event, -1, true)

func step(delta: float, player_pos: Vector2, player_bullets: Node2D, on_event: Callable, speed_mult: float = 1.0, fire_cd_mult: float = 1.0, weapon_dmg_mult: float = 1.0) -> void:
	if state == State.INACTIVE or state == State.DEFEATED:
		return
	_age += delta
	_state_t += delta

	# Smooth shader decay (zero whitewash under continuous auto-fire!)
	_body_mat.set_shader_parameter("time_sec", _age)
	if _body_flash > 0.0:
		_body_flash = maxf(0.0, _body_flash - delta)
		_body_mat.set_shader_parameter("flash_amount", clampf(_body_flash / maxf(0.01, SpecConfig.HIT_FLASH_DUR), 0.0, 1.0))
	if _shield_flash > 0.0:
		_shield_flash = maxf(0.0, _shield_flash - delta * 6.5)
		_body_mat.set_shader_parameter("shield_flash", _shield_flash)
	var oh: float = 0.0
	if state == State.FORM_2:
		oh = clampf((0.40 - get_hp_ratio()) / 0.35, 0.0, 1.0)
	_body_mat.set_shader_parameter("overheat", oh)
	if _glow_flare > 0.0:
		_glow_flare = maxf(0.0, _glow_flare - delta * 2.8)
	if _glow_sp.visible:
		var pulse_a: float = 0.58 + 0.28 * sin(_age * 4.4) + _glow_flare * 0.55
		_glow_sp.modulate = Color(1.0, 1.0, 1.0, clampf(pulse_a, 0.25, 1.45))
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
			_check_player_hits(player_bullets, on_event, weapon_dmg_mult)
			_step_form1_patterns(delta, player_pos, speed_mult, fire_cd_mult)
		State.TRANSFORMING:
			# Dramatic 1.20s Form 1 -> Form 2 mecha transformation (full invulnerability + bullet clear!)
			_body_mat.set_shader_parameter("flash_amount", 1.0 if (int(_state_t * 22.0) & 1) == 0 else 0.0)
			_death_blast_cd -= delta
			if _death_blast_cd <= 0.0:
				_death_blast_cd = 0.16
				var off := Vector2(sin(_state_t * 37.0) * 44.0, cos(_state_t * 29.0) * 24.0)
				_fx.spawn_large(pos + off, 2.5)
			if _state_t >= TRANSFORM_DUR:
				state = State.FORM_2
				form_transformed = true
				_state_t = 0.0
				_pattern_idx = 2
				_pattern_t = 0.0
				_fire_cd = 0.15
				_sniper_cd = 0.28
				_rage_cd = 0.45
				_burst_t = 0.0
				_resting = false
				_cur_bomb_dmg_dealt = 0
				_bullets.clear_all()
				_body_sp.texture = _tex["form2"]
				_shadow_sp.texture = _tex["form2_shadow"]
				var em2: Texture2D = _tex.get("form2_emissive", null)
				_glow_sp.texture = em2
				_glow_sp.visible = (em2 != null)
				_glow_flare = 1.2
				_turret_l.visible = false
				_turret_r.visible = false
				_body_mat.set_shader_parameter("flash_amount", 0.0)
				_fx.spawn_large(pos, 4.0)
				on_event.call("transformed", 2500, pos)
		State.FORM_2:
			var sway_x: float = 34.0 if pattern_style < 6 else 40.0
			pos.x = float(SpecConfig.VIEWPORT_W) * 0.5 + sin(_state_t * 1.45) * sway_x
			# Stage 1-7 Boss periodically presses down into the elevator shaft to pressure Bomb decisions!
			if pattern_style == 6:
				var press: float = maxf(0.0, sin(_state_t * 0.72)) * 32.0
				pos.y = 82.0 + press + sin(_state_t * 2.2) * 6.0
			else:
				pos.y = 82.0 + sin(_state_t * 2.1) * 10.0
			_check_player_hits(player_bullets, on_event, weapon_dmg_mult)
			_step_form2_patterns(delta, player_pos, speed_mult, fire_cd_mult)
		State.DYING:
			_death_blast_cd -= delta
			if _death_blast_cd <= 0.0:
				_death_blast_cd = 0.14
				var off := Vector2(sin(_state_t * 41.0) * 48.0, cos(_state_t * 33.0) * 34.0)
				_fx.spawn_large(pos + off, 3.5)
			if _state_t >= 1.15:
				state = State.DEFEATED
				_body_sp.visible = false
				_glow_sp.visible = false
				_shadow_sp.visible = false
				_bullets.clear_all()
				var defeat_pts: int = 50000 if pattern_style == 7 else (15000 if pattern_style >= 5 else 10000)
				if turrets_destroyed >= 2:
					defeat_pts += 10000
				on_event.call("defeated", defeat_pts, pos)

	_sync_visuals()

func _check_player_hits(player_bullets: Node2D, on_event: Callable, weapon_dmg_mult: float = 1.0) -> void:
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
		var eff: float = float(hb) * weapon_dmg_mult + _body_dmg_frac
		var idmg: int = int(floorf(eff))
		_body_dmg_frac = eff - float(idmg)
		if idmg > 0:
			_damage_body(idmg, on_event, -1, false)
		else:
			_body_flash = SpecConfig.HIT_FLASH_DUR * 0.5
			_fx.spawn_spark(pos + Vector2(0.0, 22.0))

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

func _damage_body(dmg: int, on_event: Callable, source_bomb_id: int = -1, ignore_turret_dr: bool = false) -> void:
	if state != State.FORM_1 and state != State.FORM_2:
		return
	if state == State.FORM_2 and source_bomb_id > 0 and source_bomb_id == _phase_gate_bomb_id:
		return

	var eff_dmg: int = dmg
	# Turret Armor Coupling in FORM_1: each surviving turret grants +15% hull DR (70% / 85% / 100%!)
	if state == State.FORM_1 and not ignore_turret_dr:
		var alive_t: int = (1 if _turret_l_hp > 0 else 0) + (1 if _turret_r_hp > 0 else 0)
		if alive_t > 0:
			var dr_mult: float = 1.0 - float(alive_t) * 0.15
			var f_eff: float = float(dmg) * dr_mult + _body_dmg_frac
			eff_dmg = int(floorf(f_eff))
			_body_dmg_frac = f_eff - float(eff_dmg)
			if eff_dmg <= 0:
				_shield_flash = maxf(_shield_flash, 0.85)
				_fx.spawn_spark(pos + Vector2(0.0, 22.0))
				return

	_body_flash = SpecConfig.HIT_FLASH_DUR
	_shield_flash = 1.0
	_glow_flare = maxf(_glow_flare, 0.45)
	_body_mat.set_shader_parameter("flash_amount", 1.0)
	_body_mat.set_shader_parameter("shield_flash", 1.0)
	_fx.spawn_spark(pos + Vector2(0.0, 22.0))

	if state == State.FORM_1:
		# PHASE-GATE CLAMP: excess overkill damage NEVER bleeds into Form 2!
		if hp - eff_dmg <= form2_threshold:
			hp = form2_threshold
			if source_bomb_id > 0:
				_phase_gate_bomb_id = source_bomb_id
			state = State.TRANSFORMING
			_state_t = 0.0
			_death_blast_cd = 0.0
			_bullets.clear_all()
			_fx.spawn_large(pos, 3.5)
		else:
			hp -= eff_dmg
	elif state == State.FORM_2:
		hp = maxi(0, hp - eff_dmg)
		if hp <= 0:
			state = State.DYING
			_state_t = 0.0
			_death_blast_cd = 0.0
			_bullets.clear_all()
			on_event.call("dying", 0, pos)

func _step_form1_patterns(delta: float, player_pos: Vector2, speed_mult: float = 1.0, fire_cd_mult: float = 1.0) -> void:
	_pattern_t += delta
	if _pattern_t >= 3.8:
		_pattern_t = 0.0
		_pattern_idx = 1 - _pattern_idx

	var burst_dur: float = F1_BURST_DURS[pattern_style]
	var rest_dur: float = F1_REST_DURS[pattern_style] * rest_mult
	_burst_t += delta
	if _resting:
		if _burst_t >= rest_dur:
			_resting = false
			_burst_t = 0.0
		return
	elif _burst_t >= burst_dur:
		_resting = true
		_burst_t = 0.0
		return

	var spd_r: float = SpecConfig.BULLET_SPEED_RADIAL * speed_mult
	var spd_s: float = SpecConfig.BULLET_SPEED_SNIPER * speed_mult
	_fire_cd -= delta
	if _fire_cd <= 0.0:
		patterns_fired |= (1 << _pattern_idx)
		if _pattern_idx == 0:
			_fire_cd = maxf(0.32, (0.62 - float(pattern_style) * 0.032)) * fire_cd_mult
			var core_p := pos + Vector2(0.0, 12.0)
			var n1: int = 10 + (pattern_style / 2) * 2 # 10 -> 16 way across stages 1-1..1-8
			for i in range(n1):
				var ang: float = _spiral_ang + float(i) * TAU / float(n1)
				var k1: int = BulletPoolScript.Kind.ENEMY_CYAN if (pattern_style >= 4 and (i % 2 == 1)) else BulletPoolScript.Kind.ENEMY_ORB
				_bullets.spawn(core_p, Vector2(cos(ang), sin(ang)) * spd_r, k1)
			_spiral_ang += 0.22 + float(pattern_style) * 0.02
		else:
			_fire_cd = maxf(0.30, (0.54 - float(pattern_style) * 0.028)) * fire_cd_mult
			var fan_half: int = 1 if pattern_style < 4 else 2 # 3-way early -> 5-way Stages 1-5..1-8!
			for sx in [-44.0, 44.0]:
				var p_gun := pos + Vector2(sx, 36.0)
				var base_a: float = (player_pos - p_gun).angle()
				for j in range(-fan_half, fan_half + 1):
					var a: float = base_a + float(j) * 0.14
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if j == 0 else BulletPoolScript.Kind.ENEMY_NEEDLE
					_bullets.spawn(p_gun, Vector2(cos(a), sin(a)) * spd_r, k)

	_sniper_cd -= delta
	if _sniper_cd <= 0.0:
		_sniper_cd = maxf(0.50, (0.98 - float(pattern_style) * 0.055)) * fire_cd_mult
		if _turret_l_hp > 0:
			var dl := (player_pos - _turret_l.position).normalized()
			_bullets.spawn(_turret_l.position + Vector2(0.0, 14.0), dl * spd_s, BulletPoolScript.Kind.ENEMY_CYAN)
		if _turret_r_hp > 0:
			var dr := (player_pos - _turret_r.position).normalized()
			_bullets.spawn(_turret_r.position + Vector2(0.0, 14.0), dr * spd_s, BulletPoolScript.Kind.ENEMY_CYAN)

func _step_form2_patterns(delta: float, player_pos: Vector2, speed_mult: float = 1.0, fire_cd_mult: float = 1.0) -> void:
	# Stage 1-1..1-7 use progressively tighter Burst/Rest cadence; Stage 1-8 Final Core is continuous!
	var rest_dur: float = F2_REST_DURS[pattern_style] * rest_mult
	if rest_dur > 0.01:
		var burst_dur: float = F2_BURST_DURS[pattern_style]
		_burst_t += delta
		if _resting:
			if _burst_t >= rest_dur:
				_resting = false
				_burst_t = 0.0
			return
		elif _burst_t >= burst_dur:
			_resting = true
			_burst_t = 0.0
			return

	var spd_r: float = SpecConfig.BULLET_SPEED_RADIAL * speed_mult
	var spd_s: float = SpecConfig.BULLET_SPEED_SNIPER * speed_mult
	_fire_cd -= delta
	if _fire_cd <= 0.0:
		patterns_fired |= (1 << 2)
		var core_p := pos + Vector2(0.0, 8.0)
		match pattern_style:
			4:
				# Stage 1-5 Gold Armor Mech: bidirectional alternating spiral + fast needle pincer!
				_fire_cd = 0.23 * fire_cd_mult
				var dir_sign: float = 1.0 if (int(_state_t * 0.65) & 1) == 0 else -1.0
				for i in range(16):
					var a: float = _spiral_ang + float(i) * TAU / 16.0
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if (i % 4 == 0) else (BulletPoolScript.Kind.ENEMY_NEEDLE if (i % 2 == 1) else BulletPoolScript.Kind.ENEMY_ORB)
					_bullets.spawn(core_p, Vector2(cos(a), sin(a)) * (spd_r * 1.02), k)
				_spiral_ang += 0.26 * dir_sign
			5:
				# Stage 1-6 Six-Wing Core Mech: 6-wing rotating petal curtain (3 shots/arm)!
				_fire_cd = 0.21 * fire_cd_mult
				for arm in range(6):
					var base_a: float = _spiral_ang + float(arm) * TAU / 6.0
					for sub in [-0.075, 0.0, 0.075]:
						var k: int = BulletPoolScript.Kind.ENEMY_CYAN if sub == 0.0 else BulletPoolScript.Kind.ENEMY_ORB
						_bullets.spawn(core_p, Vector2(cos(base_a + sub), sin(base_a + sub)) * spd_r, k)
				_spiral_ang += 0.24
			6:
				# Stage 1-7 White Armor Mech: 18-way reverse high-speed needle & big-orb curtain!
				_fire_cd = 0.18 * fire_cd_mult
				for i in range(18):
					var a: float = _spiral_ang + float(i) * TAU / 18.0
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if (i % 6 == 0) else BulletPoolScript.Kind.ENEMY_NEEDLE
					_bullets.spawn(core_p, Vector2(cos(a), sin(a)) * (spd_r * 1.06), k)
				_spiral_ang -= 0.20
			7:
				# Stage 1-8 Final Crimson Alien Core: 24-way geometric vortex climax (>=180 peak bullets!)
				_fire_cd = 0.14 * fire_cd_mult
				for i in range(24):
					var a: float = _spiral_ang + float(i) * TAU / 24.0
					var k: int = BulletPoolScript.Kind.ENEMY_BIG if (i % 4 == 0) else (BulletPoolScript.Kind.ENEMY_CYAN if (i % 2 == 0) else BulletPoolScript.Kind.ENEMY_ORB)
					_bullets.spawn(core_p, Vector2(cos(a), sin(a)) * (spd_r * 1.04), k)
				_spiral_ang += 0.29
			_:
				# Stages 1-1..1-4: crisp striker2.mp4 12-48 bullet dodge lanes escalating smoothly!
				_fire_cd = (0.34 - float(pattern_style) * 0.026) * fire_cd_mult
				var n_way: int = 10 + pattern_style * 2
				var ang_step: float = 0.20 + float(pattern_style) * 0.04
				for i in range(n_way):
					var ang: float = _spiral_ang + float(i) * TAU / float(n_way)
					var k: int = BulletPoolScript.Kind.ENEMY_ORB
					if pattern_style == 1 and (i % 3 == 0):
						k = BulletPoolScript.Kind.ENEMY_CYAN
					elif pattern_style == 2 and (i % 2 == 0):
						k = BulletPoolScript.Kind.ENEMY_BIG
					elif i % 4 == 0:
						k = BulletPoolScript.Kind.ENEMY_BIG
					_bullets.spawn(core_p, Vector2(cos(ang), sin(ang)) * spd_r, k)
				_spiral_ang += ang_step

	# Stage 1-8 Rage Phase (<42% of Form 2 HP = <25% total HP): counter-rotating slow Big-Orb web!
	if pattern_style == 7 and get_form2_hp_ratio() < 0.42:
		_rage_cd -= delta
		if _rage_cd <= 0.0:
			_rage_cd = 0.48 * fire_cd_mult
			var core_r := pos + Vector2(0.0, 8.0)
			for i in range(12):
				var ra: float = _rage_ang + float(i) * TAU / 12.0
				_bullets.spawn(core_r, Vector2(cos(ra), sin(ra)) * (spd_r * 0.68), BulletPoolScript.Kind.ENEMY_BIG)
			_rage_ang -= 0.23

	_sniper_cd -= delta
	if _sniper_cd <= 0.0:
		_sniper_cd = (0.68 if pattern_style < 4 else (0.48 if pattern_style < 6 else 0.34)) * fire_cd_mult
		var s_half: int = 2 if (pattern_style == 3 or pattern_style == 5) else 1
		for sx in [-48.0, 48.0]:
			var arm_p := pos + Vector2(sx, 36.0)
			var base_a: float = (player_pos - arm_p).angle()
			for j in range(-s_half, s_half + 1):
				var a: float = base_a + float(j) * 0.14
				var k: int = BulletPoolScript.Kind.ENEMY_CYAN if j == 0 else BulletPoolScript.Kind.ENEMY_NEEDLE
				_bullets.spawn(arm_p, Vector2(cos(a), sin(a)) * spd_s, k)

func _sync_visuals() -> void:
	_body_sp.position = pos
	_glow_sp.position = pos
	_shadow_sp.position = pos + SpecConfig.SHADOW_OFFSET * 1.15
	var tx_off: float = 28.0 if (pattern_style == 1 or pattern_style == 2 or pattern_style == 3) else 44.0
	_turret_l.position = pos + Vector2(-tx_off, 18.0)
	_turret_r.position = pos + Vector2(tx_off, 18.0)
