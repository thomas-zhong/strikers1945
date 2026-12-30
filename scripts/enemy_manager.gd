class_name EnemyManager
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const BulletPoolScript = preload("res://scripts/bullet_pool.gd")

enum Kind {
	FIGHTER = 0,
	BOMBER = 1,
	GUNBOAT = 2,
	TANK = 3,
	MIDBOSS = 4,
}

var _enemies: Array[Dictionary] = []
var _tex: Dictionary = {}
var _flash_mat: ShaderMaterial
var _bullet_pool: Node2D
var _fx_pool: Node2D
var _pickup_mgr: Node2D

var kills_total: int = 0
var stage_kills: int = 0
var stage_spawned: int = 0
var hit_flashes_triggered: int = 0
var tanks_turret_rotated: int = 0
var red_supply_spawned: int = 0

func configure(textures: Dictionary, flash_shader: Shader, enemy_bullets: Node2D, fx_pool: Node2D, pickups: Node2D) -> void:
	_tex = textures
	# Single shared ShaderMaterial (only mounted during 0.06s hit-flash so normal enemies 100% batch!)
	_flash_mat = ShaderMaterial.new()
	_flash_mat.shader = flash_shader
	_flash_mat.set_shader_parameter("flash_amount", 1.0)
	_bullet_pool = enemy_bullets
	_fx_pool = fx_pool
	_pickup_mgr = pickups

func clear_all() -> void:
	for e in _enemies:
		if is_instance_valid(e["sprite"]):
			e["sprite"].queue_free()
		if is_instance_valid(e["shadow"]):
			e["shadow"].queue_free()
		if is_instance_valid(e["turret"]):
			e["turret"].queue_free()
	_enemies.clear()

func reset_stage_counters() -> void:
	stage_kills = 0
	stage_spawned = 0

func get_active_count() -> int:
	return _enemies.size()

func get_nearest_target(from_pos: Vector2) -> Dictionary:
	var best_d2: float = 1e12
	var best_pos := Vector2.ZERO
	var found: bool = false
	for e in _enemies:
		var p: Vector2 = e["pos"]
		if p.y < 8.0 or p.y > float(SpecConfig.VIEWPORT_H) - 8.0:
			continue
		var d2: float = from_pos.distance_squared_to(p)
		if d2 < best_d2:
			best_d2 = d2
			best_pos = p
			found = true
	return {"found": found, "pos": best_pos}

func spawn_by_name(kind_name: String, pos: Vector2, drop: String = "") -> void:
	match kind_name:
		"fighter": spawn(Kind.FIGHTER, pos, drop)
		"bomber":  spawn(Kind.BOMBER, pos, drop)
		"gunboat": spawn(Kind.GUNBOAT, pos, drop)
		"tank":    spawn(Kind.TANK, pos, drop)
		"midboss": spawn(Kind.MIDBOSS, pos, drop)

func spawn(kind: int, pos: Vector2, drop: String = "") -> void:
	var sp := Sprite2D.new()
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	sp.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
	# Default material = null for 100% automatic Godot 2D sprite batching!

	var sh: Sprite2D = null
	var tur: Sprite2D = null
	var hp: int = 2
	var half: Vector2 = Vector2(8.0, 8.0)
	var vel := Vector2(0.0, 74.0)
	var score_val: int = 300
	var fire_cd: float = 0.65

	match kind:
		Kind.FIGHTER:
			sp.texture = _tex["fighter"]
			sp.z_index = SpecConfig.Z_ENEMIES
			sh = _make_shadow(_tex["fighter_shadow"])
			hp = 2; half = Vector2(9.0, 9.0); vel = Vector2(0.0, 72.0); score_val = 400; fire_cd = 0.85
		Kind.BOMBER:
			sp.texture = _tex["bomber"]
			sp.z_index = SpecConfig.Z_ENEMIES
			sh = _make_shadow(_tex["bomber_shadow"])
			hp = 12; half = Vector2(32.0, 22.0); vel = Vector2(0.0, 30.0); score_val = 2500; fire_cd = 0.92
		Kind.MIDBOSS:
			sp.texture = _tex["bomber"]
			sp.z_index = SpecConfig.Z_ENEMIES + 1
			sp.modulate = Color(1.08, 0.96, 0.88)
			sh = _make_shadow(_tex["bomber_shadow"])
			hp = 28; half = Vector2(34.0, 24.0); vel = Vector2(0.0, 26.0); score_val = 5000; fire_cd = 0.72
		Kind.GUNBOAT:
			sp.texture = _tex["gunboat"]
			sp.z_index = SpecConfig.Z_GROUND
			hp = 7; half = Vector2(14.0, 20.0); vel = Vector2(0.0, SpecConfig.CRUISE_SCROLL_SPEED * 0.65); score_val = 1500; fire_cd = 1.05
		Kind.TANK:
			# Krita-authored 2-layer rotatable-turret ground tank!
			sp.texture = _tex["tank_body"]
			sp.z_index = SpecConfig.Z_GROUND
			tur = Sprite2D.new()
			tur.texture = _tex["tank_turret"]
			tur.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
			tur.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
			tur.z_index = SpecConfig.Z_GROUND + 1
			tur.position = pos
			add_child(tur)
			hp = 6; half = Vector2(13.0, 15.0); vel = Vector2(0.0, SpecConfig.CRUISE_SCROLL_SPEED * 0.82); score_val = 1200; fire_cd = 0.98

	sp.position = pos
	# Authentic Psikyo Red Supply Carrier highlight: any enemy dropping "P" glows vivid crimson!
	if drop == "P":
		sp.modulate = Color(1.32, 0.52, 0.52)
		red_supply_spawned += 1
	add_child(sp)
	if sh != null:
		sh.position = pos + SpecConfig.SHADOW_OFFSET
		add_child(sh)

	stage_spawned += 1
	_enemies.append({
		"kind": kind, "pos": pos, "vel": vel, "hp": hp, "half": half,
		"score": score_val, "fire_cd": fire_cd, "flash_t": 0.0, "age": 0.0,
		"drop": drop, "sprite": sp, "shadow": sh, "turret": tur,
	})

func _make_shadow(tex: Texture2D) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex
	s.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
	s.z_index = SpecConfig.Z_SHADOW
	s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	s.modulate = Color(0.0, 0.0, 0.0, SpecConfig.SHADOW_ALPHA)
	return s

func damage_all(dmg: int, on_kill: Callable) -> void:
	for i in range(_enemies.size() - 1, -1, -1):
		var e: Dictionary = _enemies[i]
		e["hp"] = int(e["hp"]) - dmg
		e["flash_t"] = SpecConfig.HIT_FLASH_DUR
		var sp: Sprite2D = e["sprite"]
		sp.material = _flash_mat
		var tur: Sprite2D = e["turret"]
		if tur != null: tur.material = _flash_mat
		if int(e["hp"]) <= 0:
			_destroy_enemy(i, on_kill)

func step(delta: float, player_pos: Vector2, player_bullets: Node2D, on_kill: Callable, on_body_bump: Callable, speed_mult: float = 1.0, loop2_revenge: bool = false, fire_cd_mult: float = 1.0) -> void:
	for i in range(_enemies.size() - 1, -1, -1):
		var e: Dictionary = _enemies[i]
		e["age"] = float(e["age"]) + delta
		var p: Vector2 = e["pos"]
		var v: Vector2 = e["vel"]
		var k: int = int(e["kind"])

		if k == Kind.FIGHTER:
			p.x += sin(float(e["age"]) * 3.2) * 34.0 * delta
		elif (k == Kind.BOMBER or k == Kind.MIDBOSS) and p.y > 72.0 and float(e["age"]) < 5.5:
			v.y = 6.0 if k == Kind.MIDBOSS else 8.0
			if k == Kind.MIDBOSS:
				p.x += cos(float(e["age"]) * 1.6) * 28.0 * delta
		p += v * delta
		e["pos"] = p

		var sp: Sprite2D = e["sprite"]
		sp.position = p
		var sh: Sprite2D = e["shadow"]
		if sh != null:
			sh.position = p + SpecConfig.SHADOW_OFFSET
		var tur: Sprite2D = e["turret"]
		if tur != null:
			tur.position = p
			# Turret barrel natively points DOWN (+Y, angle PI/2), so subtract PI/2 to aim directly at player!
			var aim_a: float = (player_pos - p).angle() - PI * 0.5
			tur.rotation = aim_a
			if absf(aim_a) > 0.05:
				tanks_turret_rotated += 1

		var ft: float = float(e["flash_t"])
		if ft > 0.0:
			ft = maxf(0.0, ft - delta)
			e["flash_t"] = ft
			if ft <= 0.0:
				sp.material = null
				if tur != null: tur.material = null

		var half: Vector2 = e["half"]
		var hits: int = player_bullets.hit_box_consume(p, half)
		if hits > 0:
			e["hp"] = int(e["hp"]) - hits
			e["flash_t"] = SpecConfig.HIT_FLASH_DUR
			sp.material = _flash_mat
			if tur != null: tur.material = _flash_mat
			hit_flashes_triggered += 1
			_fx_pool.spawn_spark(p + Vector2(0.0, half.y * 0.45))
			if int(e["hp"]) <= 0:
				if loop2_revenge and (k == Kind.FIGHTER or k == Kind.BOMBER):
					var rdir := (player_pos - p).normalized()
					_bullet_pool.spawn(p, rdir * (SpecConfig.BULLET_SPEED_RADIAL * speed_mult), BulletPoolScript.Kind.ENEMY_CYAN)
				_destroy_enemy(i, on_kill)
				continue

		# Air enemies body-bump drops 1 wingman (NO instant death)
		if k != Kind.GUNBOAT and k != Kind.TANK:
			if absf(p.x - player_pos.x) <= (half.x + 6.0) and absf(p.y - player_pos.y) <= (half.y + 6.0):
				on_body_bump.call(p)

		var fcd: float = float(e["fire_cd"]) - delta
		if fcd <= 0.0 and p.y > 16.0 and p.y < 235.0:
			var aim_dir := (player_pos - p).normalized()
			var spd_r: float = SpecConfig.BULLET_SPEED_RADIAL * speed_mult
			var spd_s: float = SpecConfig.BULLET_SPEED_SNIPER * speed_mult
			match k:
				Kind.FIGHTER:
					# Regular fighters shoot readable radial-speed orbs (not cheap fast snipers!)
					fcd = 1.45 * fire_cd_mult
					_bullet_pool.spawn(p + Vector2(0.0, 8.0), aim_dir * spd_r, BulletPoolScript.Kind.ENEMY_ORB)
				Kind.BOMBER:
					fcd = 1.15 * fire_cd_mult
					var base_a: float = aim_dir.angle()
					for j in range(-2, 3):
						var ang: float = base_a + float(j) * 0.22
						_bullet_pool.spawn(p + Vector2(0.0, 14.0), Vector2(cos(ang), sin(ang)) * spd_r, BulletPoolScript.Kind.ENEMY_ORB)
					_bullet_pool.spawn(p + Vector2(-20.0, 6.0), aim_dir * spd_s, BulletPoolScript.Kind.ENEMY_CYAN)
					_bullet_pool.spawn(p + Vector2(20.0, 6.0), aim_dir * spd_s, BulletPoolScript.Kind.ENEMY_CYAN)
				Kind.MIDBOSS:
					fcd = 0.88 * fire_cd_mult
					var base_m: float = aim_dir.angle()
					for j in range(-3, 4):
						var ang: float = base_m + float(j) * 0.18
						var bk: int = BulletPoolScript.Kind.ENEMY_BIG if j == 0 else BulletPoolScript.Kind.ENEMY_ORB
						_bullet_pool.spawn(p + Vector2(0.0, 14.0), Vector2(cos(ang), sin(ang)) * spd_r, bk)
				Kind.GUNBOAT:
					fcd = 1.35 * fire_cd_mult
					var ba: float = aim_dir.angle()
					for j in [-1, 0, 1]:
						var a: float = ba + float(j) * 0.18
						_bullet_pool.spawn(p + Vector2(0.0, 6.0), Vector2(cos(a), sin(a)) * spd_r, BulletPoolScript.Kind.ENEMY_NEEDLE)
				Kind.TANK:
					fcd = 1.25 * fire_cd_mult
					_bullet_pool.spawn(p + aim_dir * 10.0, aim_dir * spd_r, BulletPoolScript.Kind.ENEMY_ORB)
					_bullet_pool.spawn(p + aim_dir * 8.0, aim_dir.rotated(0.20) * (spd_r * 0.92), BulletPoolScript.Kind.ENEMY_NEEDLE)
					_bullet_pool.spawn(p + aim_dir * 8.0, aim_dir.rotated(-0.20) * (spd_r * 0.92), BulletPoolScript.Kind.ENEMY_NEEDLE)
		e["fire_cd"] = fcd

		if p.y > float(SpecConfig.VIEWPORT_H) + 56.0:
			sp.queue_free()
			if sh != null: sh.queue_free()
			if tur != null: tur.queue_free()
			_enemies.remove_at(i)

func _destroy_enemy(idx: int, on_kill: Callable) -> void:
	var e: Dictionary = _enemies[idx]
	var p: Vector2 = e["pos"]
	var k: int = int(e["kind"])
	if k == Kind.BOMBER or k == Kind.GUNBOAT or k == Kind.MIDBOSS:
		_fx_pool.spawn_large(p, 3.0 if k == Kind.MIDBOSS else 2.0)
	else:
		_fx_pool.spawn_small(p)

	var drop: String = e["drop"]
	if drop == "P":
		_pickup_mgr.spawn_power_p(p)
	elif drop == "G":
		_pickup_mgr.spawn_gold_bar(p, 0.0)
	elif drop == "B":
		_pickup_mgr.spawn_bomb_b(p)

	# Rewarding treasure shower on big kills (Bombers & Mid-Bosses drop bonus gleaming Gold Bars!)
	if k == Kind.MIDBOSS:
		_pickup_mgr.spawn_gold_bar(p + Vector2(-18.0, 4.0), 0.0)
		_pickup_mgr.spawn_gold_bar(p + Vector2(18.0, 4.0), 0.0)
	elif k == Kind.BOMBER and drop != "G":
		_pickup_mgr.spawn_gold_bar(p + Vector2(12.0, 0.0), 0.0)

	kills_total += 1
	stage_kills += 1
	on_kill.call(int(e["score"]), p)
	e["sprite"].queue_free()
	if e["shadow"] != null: e["shadow"].queue_free()
	if e["turret"] != null: e["turret"].queue_free()
	_enemies.remove_at(idx)
