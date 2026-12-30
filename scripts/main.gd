extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const BulletPoolScript = preload("res://scripts/bullet_pool.gd")
const FxPoolScript = preload("res://scripts/fx_pool.gd")
const PickupManagerScript = preload("res://scripts/pickup_manager.gd")
const EnemyManagerScript = preload("res://scripts/enemy_manager.gd")
const BossControllerScript = preload("res://scripts/boss_controller.gd")
const HudLayerScript = preload("res://scripts/hud_layer.gd")
const SpecialFxScript = preload("res://scripts/special_fx.gd")
const MusicManagerScript = preload("res://scripts/music_manager.gd")
const StageCatalogScript = preload("res://scripts/stage_catalog.gd")
const FighterCatalogScript = preload("res://scripts/fighter_catalog.gd")
const MenuOverlayScript = preload("res://scripts/menu_overlay.gd")

var _bg_a: Sprite2D
var _bg_b: Sprite2D
var _cloud_a: Sprite2D
var _cloud_b: Sprite2D
var _player: Sprite2D
var _shadow: Sprite2D
var _hitbox_dot: Sprite2D
var _wingmen: Array[Sprite2D] = []
var _enemy_bullets: Node2D
var _player_bullets: Node2D
var _fx_pool: Node2D
var _pickup_mgr: Node2D
var _enemy_mgr: Node2D
var _boss: Node2D
var _hud: Node2D
var _menu: Node2D
var _special_fx: Node2D
var _music: Node
var _sfx_players: Dictionary = {}

var _fighters: Array[Dictionary] = []
var _fighter_sheets: Array[Texture2D] = []
var _fighter_shadows: Array[Texture2D] = []
var _fighter_idx: int = 1 # Default highlight: P-51 Mustang
var _fighter_id: String = "P-51"

var _bg_textures: Dictionary = {}
var _boss_tex_map: Dictionary = {}
var _story_prop_sp: Sprite2D
var _prop_textures: Dictionary = {}
var _prop_spawned: bool = false
var _prop_vel: Vector2 = Vector2.ZERO
var _act2_switched: bool = false
var _mission_t: float = 0.0
var _mission_data: Dictionary = {}

var _stages: Array[Dictionary] = []
var _stage_idx: int = 0
var _stage_t: float = 0.0
var _event_idx: int = 0
var _warning_shown: bool = false
var _boss_spawned: bool = false
var _stage_gold_count: int = 0
var _result_t: float = 0.0
var _result_data: Dictionary = {}
var _stages_cleared: int = 0

var _scroll_y: float = 0.0
var _cloud_y: float = 0.0
var _bank_val: float = 0.0
var _fire_cd: float = 0.0
var _missile_cd: float = 0.0

var _score: int = 0
var _extra_life_awarded: bool = false
var _power_level: int = 2
var _bombs: int = 3
var _lives: int = 3
var _god_mode: bool = false
var _invuln_t: float = 0.0
var _body_bump_cd: float = 0.0
var _wingman_anim_t: float = 0.0
var _charge_t: float = 0.0
var _was_holding_fire: bool = false
var _charge_mode: String = ""
var _charge_mode_t: float = 0.0
var _charge_fire_cd: float = 0.0
var _wingman_lock_positions: Array[Vector2] = []
var _wingman_charge_moved: int = 0
var _bomb_cd: float = 0.0

var _game_state: String = "TITLE" # TITLE / SELECT / PLAYING / STAGE_RESULT / VICTORY / GAME_OVER
var _banner_text: String = ""
var _banner_sub: String = ""
var _banner_t: float = 0.0

var _capture_tag: String = ""
var _verify_all_mode: bool = false
var _capture_frames: int = 0

# Edge-triggered key latches & mobile touch state
var _prev_keys: Dictionary = {}
var _touch_active: bool = false
var _touch_drag_id: int = -1
var _touch_delta: Vector2 = Vector2.ZERO
var _touch_ui_enabled: bool = false
var _touch_charge_release_queued: bool = false

func _ready() -> void:
	_stages = StageCatalogScript.get_stages()
	_fighters = FighterCatalogScript.get_fighters()
	_touch_ui_enabled = OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()
	var args := OS.get_cmdline_user_args()
	if "--verify-all" in args:
		_verify_all_mode = true
	else:
		for tag in ["title", "select", "fighters", "stage1", "stage2", "stage3", "stage4",
				"stage5", "stage6", "stage7", "stage8", "mission",
				"vfx_p38", "vfx_p51", "vfx_spitfire", "vfx_bf109", "vfx_zero", "vfx_shinden"]:
			if ("--capture-" + tag) in args:
				_capture_tag = tag

	_build_layers()
	_load_sfx()
	_music = MusicManagerScript.new()
	add_child(_music)
	_music.configure(_verify_all_mode or _capture_tag != "")

	if _verify_all_mode:
		_run_full_verification_suite()
	elif _capture_tag != "":
		_setup_capture()
	else:
		_enter_title()

func _just_pressed(code: int) -> bool:
	var now: bool = Input.is_key_pressed(code)
	var prev: bool = bool(_prev_keys.get(code, false))
	_prev_keys[code] = now
	return now and not prev

func _build_layers() -> void:
	for st in _stages:
		var bp: String = str(st["backdrop"])
		_bg_textures[bp] = _load_pixel_tex(bp)
		if st.has("act2_backdrop"):
			var bp2: String = str(st["act2_backdrop"])
			_bg_textures[bp2] = _load_pixel_tex(bp2)
		if st.has("boss2_backdrop"):
			var bp3: String = str(st["boss2_backdrop"])
			_bg_textures[bp3] = _load_pixel_tex(bp3)

	var bg0: Texture2D = _bg_textures["res://assets/sprites/bg_ocean_tile.png"]
	_bg_a = _make_sprite(bg0, SpecConfig.Z_BG, false)
	_bg_b = _make_sprite(bg0, SpecConfig.Z_BG, false)
	_bg_a.position = Vector2(0.0, 0.0)
	_bg_b.position = Vector2(0.0, -float(SpecConfig.VIEWPORT_H))
	add_child(_bg_a)
	add_child(_bg_b)

	_prop_textures = {
		"white_sub": _load_pixel_tex("res://assets/sprites/prop_white_sub.png"),
		"overpass_train": _load_pixel_tex("res://assets/sprites/prop_overpass_train.png"),
	}
	_story_prop_sp = _make_sprite(_prop_textures["white_sub"], SpecConfig.Z_GROUND - 1, true)
	_story_prop_sp.visible = false
	add_child(_story_prop_sp)

	for f in _fighters:
		_fighter_sheets.append(_load_pixel_tex(str(f["sheet"])))
		_fighter_shadows.append(_load_pixel_tex(str(f["shadow"])))

	_shadow = _make_sprite(_fighter_shadows[_fighter_idx], SpecConfig.Z_SHADOW, true)
	_shadow.hframes = 5; _shadow.frame = 2
	_shadow.modulate = Color(0.0, 0.0, 0.0, SpecConfig.SHADOW_ALPHA)
	add_child(_shadow)

	var cloud_tex := _load_pixel_tex("res://assets/sprites/bg_clouds_tile.png")
	_cloud_a = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS, false)
	_cloud_b = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS, false)
	_cloud_a.position = Vector2(0.0, 0.0)
	_cloud_b.position = Vector2(0.0, -float(SpecConfig.VIEWPORT_H))
	add_child(_cloud_a)
	add_child(_cloud_b)

	_player = _make_sprite(_fighter_sheets[_fighter_idx], SpecConfig.Z_PLAYER, true)
	_player.hframes = 5; _player.frame = 2
	_player.position = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, 252.0)
	add_child(_player)

	_hitbox_dot = _make_sprite(_load_pixel_tex("res://assets/sprites/player_hitbox_core.png"), SpecConfig.Z_HITBOX_DEBUG, true)
	_hitbox_dot.visible = false
	add_child(_hitbox_dot)

	var b_tex := {
		"orb": _load_pixel_tex("res://assets/sprites/bullet_enemy_orb.png"),
		"cyan": _load_pixel_tex("res://assets/sprites/bullet_enemy_cyan.png"),
		"needle": _load_pixel_tex("res://assets/sprites/bullet_enemy_needle.png"),
		"big": _load_pixel_tex("res://assets/sprites/bullet_enemy_big.png"),
		"vulcan": _load_pixel_tex("res://assets/sprites/bullet_player_vulcan.png"),
		"vulcan_p38": _load_pixel_tex("res://assets/sprites/bullet_vulcan_p38.png"),
		"vulcan_p51": _load_pixel_tex("res://assets/sprites/bullet_vulcan_p51.png"),
		"vulcan_spitfire": _load_pixel_tex("res://assets/sprites/bullet_vulcan_spitfire.png"),
		"vulcan_bf109": _load_pixel_tex("res://assets/sprites/bullet_vulcan_bf109.png"),
		"vulcan_zero": _load_pixel_tex("res://assets/sprites/bullet_vulcan_zero.png"),
		"vulcan_shinden": _load_pixel_tex("res://assets/sprites/bullet_vulcan_shinden.png"),
		"green_laser": _load_pixel_tex("res://assets/sprites/bullet_p38_green_laser.png"),
		"missile": _load_pixel_tex("res://assets/sprites/bullet_player_missile.png"),
		"homing": _load_pixel_tex("res://assets/sprites/bullet_homing_missile.png"),
		"napalm": _load_pixel_tex("res://assets/sprites/bullet_napalm_missile.png"),
		"zero_bomb": _load_pixel_tex("res://assets/sprites/bullet_zero_bomb.png"),
		"heavy_rocket": _load_pixel_tex("res://assets/sprites/bullet_heavy_rocket.png"),
	}
	_player_bullets = BulletPoolScript.new()
	_player_bullets.configure(SpecConfig.PLAYER_BULLET_POOL_CAP, false, b_tex)
	add_child(_player_bullets)

	_enemy_bullets = BulletPoolScript.new()
	_enemy_bullets.configure(SpecConfig.ENEMY_BULLET_POOL_CAP, true, b_tex)
	add_child(_enemy_bullets)

	_fx_pool = FxPoolScript.new()
	_fx_pool.configure({
		"exp_small": _load_pixel_tex("res://assets/sprites/explosion_small_sheet.png"),
		"exp_large": _load_pixel_tex("res://assets/sprites/explosion_large_sheet.png"),
		"hit_spark": _load_pixel_tex("res://assets/sprites/hit_spark.png"),
	})
	add_child(_fx_pool)

	var wing_tex := _load_pixel_tex("res://assets/sprites/wingman_pod.png")
	for _w in range(4):
		var wsp := _make_sprite(wing_tex, SpecConfig.Z_PLAYER - 1, true)
		wsp.hframes = 2; wsp.visible = false
		add_child(wsp)
		_wingmen.append(wsp)

	_pickup_mgr = PickupManagerScript.new()
	_pickup_mgr.configure({
		"item_p": _load_pixel_tex("res://assets/sprites/item_power_p.png"),
		"item_gold": _load_pixel_tex("res://assets/sprites/item_gold_bar.png"),
		"item_b": _load_pixel_tex("res://assets/sprites/item_bomb_b.png"),
	})
	add_child(_pickup_mgr)

	var bomber_tex := _load_pixel_tex("res://assets/sprites/enemy_bomber.png")
	var fighter_tex := _load_pixel_tex("res://assets/sprites/enemy_fighter.png")
	var flash_sh: Shader = load("res://shaders/hit_flash.gdshader")
	_enemy_mgr = EnemyManagerScript.new()
	_enemy_mgr.configure({
		"fighter": fighter_tex,
		"fighter_shadow": _load_pixel_tex("res://assets/sprites/enemy_fighter_shadow.png"),
		"bomber": bomber_tex,
		"bomber_shadow": _load_pixel_tex("res://assets/sprites/enemy_bomber_shadow.png"),
		"gunboat": _load_pixel_tex("res://assets/sprites/enemy_gunboat.png"),
		"tank_body": _load_pixel_tex("res://assets/sprites/tank_body.png"),
		"tank_turret": _load_pixel_tex("res://assets/sprites/tank_turret.png"),
	}, flash_sh, _enemy_bullets, _fx_pool, _pickup_mgr)
	add_child(_enemy_mgr)

	var turret_tex := _load_pixel_tex("res://assets/sprites/boss1_turret.png")
	_boss_tex_map = {}
	for bi in range(1, 9):
		var bk: String = "boss%d" % bi
		var f2_name: String = "boss1_form2_mecha.png" if bi == 1 else ("boss%d_form2.png" % bi)
		_boss_tex_map[bk] = {
			"form1": _load_pixel_tex("res://assets/sprites/boss%d_form1.png" % bi),
			"form1_shadow": _load_pixel_tex("res://assets/sprites/boss%d_form1_shadow.png" % bi),
			"turret": turret_tex,
			"form2": _load_pixel_tex("res://assets/sprites/" + f2_name),
			"form2_shadow": _load_pixel_tex("res://assets/sprites/boss%d_form2_shadow.png" % bi),
		}
	_boss = BossControllerScript.new()
	_boss.configure(_boss_tex_map["boss1"], flash_sh, _enemy_bullets, _fx_pool)
	add_child(_boss)

	_special_fx = SpecialFxScript.new()
	_special_fx.configure({
		"bomber": bomber_tex,
		"fighter": fighter_tex,
		"shinden": _fighter_sheets[5],
		"muzzle": _load_pixel_tex("res://assets/sprites/vfx_muzzle_flash.png"),
		"shield": _load_pixel_tex("res://assets/sprites/vfx_p51_shield_sheet.png"),
		"flame": _load_pixel_tex("res://assets/sprites/vfx_flame_blade_sheet.png"),
		"kamikaze": _load_pixel_tex("res://assets/sprites/vfx_kamikaze_sheet.png"),
		"katana": _load_pixel_tex("res://assets/sprites/vfx_katana_sheet.png"),
		"smoke": _load_pixel_tex("res://assets/sprites/vfx_smoke_burst_sheet.png"),
	})
	add_child(_special_fx)

	_hud = HudLayerScript.new()
	add_child(_hud)

	_menu = MenuOverlayScript.new()
	_menu.configure(_fighters, _fighter_sheets)
	add_child(_menu)

	_set_fighter_idx(1)
	_sync_shadow()
	_sync_wingmen()

func _load_sfx() -> void:
	if _verify_all_mode or _capture_tag != "":
		return
	for key in ["shot", "exp_small", "exp_large", "pickup", "bomb", "warning"]:
		var res_p: String = "res://assets/sfx/" + str(key) + ".wav"
		var stream: AudioStream = null
		if ResourceLoader.exists(res_p):
			var loaded := load(res_p)
			if loaded is AudioStream:
				stream = loaded
		if stream == null:
			var bytes := FileAccess.get_file_as_bytes(res_p)
			if bytes.size() > 44:
				var wav := AudioStreamWAV.new()
				wav.format = AudioStreamWAV.FORMAT_16_BITS
				wav.mix_rate = 22050
				wav.stereo = false
				wav.data = bytes.slice(44)
				stream = wav
		if stream == null: continue
		var ap := AudioStreamPlayer.new()
		ap.stream = stream
		ap.volume_db = -9.0 if key == "shot" else -4.0
		add_child(ap)
		_sfx_players[key] = ap

func _play_sfx(key: String) -> void:
	if _sfx_players.has(key):
		var ap: AudioStreamPlayer = _sfx_players[key]
		if not ap.playing or key != "shot":
			ap.play()

func _load_pixel_tex(res_path: String) -> Texture2D:
	if ResourceLoader.exists(res_path):
		var loaded := load(res_path)
		if loaded is Texture2D:
			return loaded
	var img := Image.new()
	var bytes := FileAccess.get_file_as_bytes(res_path)
	if bytes.size() > 0:
		var err := img.load_png_from_buffer(bytes)
		assert(err == OK and not img.is_empty(), "Failed to decode PNG buffer: " + res_path)
	else:
		img = Image.load_from_file(ProjectSettings.globalize_path(res_path))
		assert(img != null and not img.is_empty(), "Failed to load sprite: " + res_path)
	return ImageTexture.create_from_image(img)

func _make_sprite(tex: Texture2D, z_val: int, is_centered: bool) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = is_centered
	sp.z_index = z_val
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return sp

func _get_fighter() -> Dictionary:
	return _fighters[_fighter_idx]

func _set_fighter_idx(idx: int) -> void:
	_fighter_idx = posmod(idx, _fighters.size())
	_fighter_id = str(_fighters[_fighter_idx]["id"])
	_player.texture = _fighter_sheets[_fighter_idx]
	_shadow.texture = _fighter_shadows[_fighter_idx]
	_charge_t = 0.0
	_charge_mode = ""
	_charge_mode_t = 0.0

func _set_fighter(fid: String) -> void:
	for i in range(_fighters.size()):
		if str(_fighters[i]["id"]) == fid:
			_set_fighter_idx(i)
			return

func _enter_title() -> void:
	_game_state = "TITLE"
	_player.visible = false
	_shadow.visible = false
	_hitbox_dot.visible = false
	for w in _wingmen: w.visible = false
	_hud.visible = false
	_enemy_bullets.clear_all()
	_player_bullets.clear_all()
	_enemy_mgr.clear_all()
	_pickup_mgr.clear_all()
	_boss.reset()
	_special_fx.clear_all()
	var bg0: Texture2D = _bg_textures[str(_stages[0]["backdrop"])]
	_bg_a.texture = bg0; _bg_b.texture = bg0
	_cloud_a.modulate = Color(1.0, 1.0, 1.0, 0.52)
	_cloud_b.modulate = Color(1.0, 1.0, 1.0, 0.52)
	_music.play_track("stage1", 0.35)
	_menu.update_menu("TITLE", _fighter_idx, _god_mode, _music.muted, 0.0)

func _enter_select() -> void:
	_game_state = "SELECT"
	_player.visible = false
	_shadow.visible = false
	_hitbox_dot.visible = false
	for w in _wingmen: w.visible = false
	_hud.visible = false
	_menu.update_menu("SELECT", _fighter_idx, _god_mode, _music.muted, 0.0)

func _start_campaign_from_select() -> void:
	_hud.visible = true
	_menu.update_menu("NONE", _fighter_idx, _god_mode, _music.muted, 0.0)
	restart_game()

func _load_stage(idx: int) -> void:
	_stage_idx = clampi(idx, 0, _stages.size() - 1)
	var st: Dictionary = _stages[_stage_idx]
	var bg_tex: Texture2D = _bg_textures[str(st["backdrop"])]
	_bg_a.texture = bg_tex
	_bg_b.texture = bg_tex
	var ca: float = float(st["cloud_alpha"])
	_cloud_a.modulate = Color(1.0, 1.0, 1.0, ca)
	_cloud_b.modulate = Color(1.0, 1.0, 1.0, ca)

	_stage_t = 0.0
	_event_idx = 0
	_warning_shown = false
	_boss_spawned = false
	_act2_switched = false
	_prop_spawned = false
	_story_prop_sp.visible = false
	_stage_gold_count = 0
	_result_t = 0.0
	_game_state = "PLAYING"
	_mission_t = 1.65
	_mission_data = {
		"num": int(st["mission_num"]),
		"id": str(st["id"]),
		"title": str(st["title"]),
		"target_name": str(st["target_name"]),
		"target_desc": str(st["target_desc"]),
	}
	_banner_text = ""
	_banner_sub = ""
	_banner_t = 0.0

	_enemy_bullets.clear_all()
	_enemy_mgr.clear_all()
	_enemy_mgr.reset_stage_counters()
	_pickup_mgr.clear_all()
	_boss.reset()
	_music.play_track(str(st["bgm"]), 0.45)
	_push_hud(0.0)

func restart_game() -> void:
	_score = 0
	_extra_life_awarded = false
	_stages_cleared = 0
	_power_level = 2
	_bombs = 3
	_lives = 3
	_invuln_t = 1.5
	_body_bump_cd = 0.0
	_bomb_cd = 0.0
	_charge_t = 0.0
	_was_holding_fire = false
	_charge_mode = ""
	_charge_mode_t = 0.0
	_charge_fire_cd = 0.0
	_player.position = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, 252.0)
	_player.visible = true
	_shadow.visible = true
	_hud.visible = true
	_menu.update_menu("NONE", _fighter_idx, _god_mode, _music.muted, 0.0)
	_player_bullets.clear_all()
	_fx_pool.clear_all()
	_special_fx.clear_all()
	_load_stage(0)
	_sync_shadow()
	_sync_wingmen()

func _setup_capture() -> void:
	var dt: float = 1.0 / 60.0
	if _capture_tag == "title":
		_god_mode = true
		_enter_title()
		for _i in range(45):
			_scroll_menu_bg(dt)
		_menu.update_menu("TITLE", _fighter_idx, _god_mode, _music.muted, 0.25)
		return
	if _capture_tag == "select":
		_god_mode = true
		_set_fighter_idx(5) # Highlight J7W1 Shinden to showcase new fighter & maxed bars!
		_enter_select()
		for _i in range(30):
			_scroll_menu_bg(dt)
		_menu.update_menu("SELECT", _fighter_idx, _god_mode, _music.muted, 0.15)
		return
	if _capture_tag.begins_with("vfx_"):
		var fkey: String = _capture_tag.substr(4).to_upper()
		if fkey == "P38": fkey = "P-38"
		elif fkey == "P51": fkey = "P-51"
		elif fkey == "BF109": fkey = "BF-109"
		_god_mode = true
		_set_fighter(fkey)
		restart_game()
		_power_level = 4
		_banner_t = 0.0; _banner_text = ""; _banner_sub = ""
		_enemy_mgr.spawn(EnemyManagerScript.Kind.BOMBER, Vector2(68.0, 96.0), "G")
		_enemy_mgr.spawn(EnemyManagerScript.Kind.BOMBER, Vector2(156.0, 102.0), "P")
		# Charge up -> release authentic wingman choreography -> capture mid-volley!
		var req_ticks: int = int(ceilf(float(_get_fighter()["charge_dur"]) * 60.0)) + 3
		for _i in range(req_ticks):
			_step_simulation(dt, false, true)
		_step_simulation(dt, false, false) # release charge!
		# Move player slightly to showcase P-38 locked wingmen separation
		if fkey == "P-38":
			_player.position.x = 152.0
		for _i in range(18):
			_step_simulation(dt, false, true)
		# On Spitfire, Zero, Shinden also showcase pixel bomb on a separate angle? No, keep pure charge+fire here!
		return
	if _capture_tag == "fighters":
		# Showcase Shinden True Katana / Zero / Spitfire pixel bombs!
		_god_mode = true
		_set_fighter("SHINDEN")
		restart_game()
		_power_level = 4
		_banner_t = 0.0; _banner_text = ""; _banner_sub = ""
		_enemy_mgr.spawn(EnemyManagerScript.Kind.BOMBER, Vector2(64.0, 96.0), "G")
		_enemy_mgr.spawn(EnemyManagerScript.Kind.BOMBER, Vector2(160.0, 108.0), "P")
		for _i in range(20):
			_step_simulation(dt, false, true)
		trigger_bomb()
		for _i in range(16):
			_step_simulation(dt, false, true)
		return

	if _capture_tag == "mission":
		_set_fighter("P-38")
		restart_game()
		_load_stage(0)
		for _i in range(10):
			_step_simulation(dt, false, false)
		return
	var idx: int = int(_capture_tag.substr(5, 1)) - 1
	_set_fighter_idx(idx % _fighters.size())
	_god_mode = (idx >= 3)
	restart_game()
	_load_stage(idx)
	_mission_t = 0.0
	_score = (idx + 1) * 84500
	_power_level = 4
	_invuln_t = 99.0
	_banner_t = 0.0; _banner_text = ""; _banner_sub = ""
	var st: Dictionary = _stages[_stage_idx]
	if st.has("act2_backdrop"):
		var bg2: Texture2D = _bg_textures[str(st["act2_backdrop"])]
		_bg_a.texture = bg2; _bg_b.texture = bg2
		var ca2: float = float(st["act2_cloud_alpha"])
		_cloud_a.modulate = Color(1.0, 1.0, 1.0, ca2)
		_cloud_b.modulate = Color(1.0, 1.0, 1.0, ca2)
	_boss.start_stage_boss(_boss_tex_map[str(st["boss_key"])], int(st["boss_hp"]), int(st["pattern_style"]))
	_boss_spawned = true
	for _i in range(150):
		_step_simulation(dt, false, false)
	# Odd stages (1-1, 1-3, 1-5, 1-7) show Form 1 iconic boss; Even stages (1-2, 1-4, 1-6, 1-8) show Form 2 Mecha + Dense Danmaku!
	if (idx % 2) == 1:
		_boss.apply_bomb_damage(int(st["boss_hp"]) / 2 + 12, _on_boss_event)
		for _i in range(105):
			_step_simulation(dt, false, true)
		if idx < 7:
			_enemy_mgr.spawn(EnemyManagerScript.Kind.TANK, Vector2(34.0, 154.0), "G")
			_enemy_mgr.spawn(EnemyManagerScript.Kind.TANK, Vector2(190.0, 174.0), "G")
		_pickup_mgr.spawn_gold_bar(Vector2(66.0, 186.0), 0.0)
		for _i in range(40):
			_step_simulation(dt, false, true)
	else:
		_enemy_mgr.spawn(EnemyManagerScript.Kind.TANK, Vector2(34.0, 156.0), "G")
		_enemy_mgr.spawn(EnemyManagerScript.Kind.TANK, Vector2(190.0, 176.0), "G")
		_pickup_mgr.spawn_gold_bar(Vector2(66.0, 188.0), 0.0)
		for _i in range(45):
			_step_simulation(dt, false, true)

func _scroll_menu_bg(delta: float) -> void:
	_scroll_y = fmod(_scroll_y + 42.0 * delta, float(SpecConfig.VIEWPORT_H))
	var sy: float = floorf(_scroll_y)
	_bg_a.position.y = sy
	_bg_b.position.y = sy - float(SpecConfig.VIEWPORT_H)
	_cloud_y = fmod(_cloud_y + 68.0 * delta, float(SpecConfig.VIEWPORT_H))
	var cy: float = floorf(_cloud_y)
	_cloud_a.position.y = cy
	_cloud_b.position.y = cy - float(SpecConfig.VIEWPORT_H)

func _unhandled_input(event: InputEvent) -> void:
	if _verify_all_mode or _capture_tag != "":
		return
	if event is InputEventScreenTouch:
		_touch_ui_enabled = true
		var te: InputEventScreenTouch = event
		var vp_pos: Vector2 = te.position
		if te.pressed:
			if _game_state == "TITLE":
				if vp_pos.y >= 242.0 and vp_pos.y <= 259.0:
					_god_mode = not _god_mode
					_play_sfx("pickup")
				elif vp_pos.y > 259.0 and vp_pos.y <= 282.0:
					_music.toggle_mute()
				else:
					_play_sfx("pickup")
					_enter_select()
				return
			if _game_state == "SELECT":
				if vp_pos.y <= 22.0 and vp_pos.x >= 165.0:
					_god_mode = not _god_mode
					_play_sfx("pickup")
				elif vp_pos.y >= 234.0 and vp_pos.y <= 290.0:
					var picked: int = clampi(int((vp_pos.x - 2.0) / 36.5), 0, _fighters.size() - 1)
					if picked == _fighter_idx:
						_play_sfx("pickup")
						_start_campaign_from_select()
					else:
						_set_fighter_idx(picked)
						_play_sfx("shot")
				else:
					_play_sfx("pickup")
					_start_campaign_from_select()
				return
			if _game_state == "GAME_OVER" or _game_state == "VICTORY":
				_enter_select()
				return
			if _game_state == "PLAYING":
				# Top GOD pill tap toggles God Mode; bottom-right [BOMB] & [CHG] buttons
				if vp_pos.y <= 18.0 and vp_pos.x >= 128.0 and vp_pos.x <= 170.0:
					_god_mode = not _god_mode
					_play_sfx("pickup")
				elif vp_pos.y >= 292.0 and vp_pos.x >= 184.0:
					trigger_bomb()
				elif vp_pos.y >= 292.0 and vp_pos.x >= 150.0 and vp_pos.x < 184.0:
					if _charge_t >= float(_get_fighter()["charge_dur"]):
						_touch_charge_release_queued = true
				elif _touch_drag_id == -1:
					_touch_drag_id = te.index
					_touch_active = true
		else:
			if te.index == _touch_drag_id:
				_touch_drag_id = -1
				_touch_active = false
	elif event is InputEventScreenDrag:
		var de: InputEventScreenDrag = event
		if de.index == _touch_drag_id and _game_state == "PLAYING":
			_touch_delta += de.relative

func _process(delta: float) -> void:
	if _verify_all_mode:
		return
	if _capture_tag != "":
		_capture_frames += 1
		if _capture_frames == 3:
			_save_capture()
		return

	var dt: float = minf(delta, 0.05)
	_music.step(dt)

	# Global toggles available everywhere: M = Mute BGM, G = Toggle God Mode
	if _just_pressed(KEY_M):
		_music.toggle_mute()
	if _just_pressed(KEY_G):
		_god_mode = not _god_mode
		_play_sfx("pickup")

	if _game_state == "TITLE":
		_scroll_menu_bg(dt)
		_menu.update_menu("TITLE", _fighter_idx, _god_mode, _music.muted, dt)
		if _just_pressed(KEY_SPACE) or _just_pressed(KEY_ENTER) or _just_pressed(KEY_Z):
			_play_sfx("pickup")
			_enter_select()
		return

	if _game_state == "SELECT":
		_scroll_menu_bg(dt)
		if _just_pressed(KEY_LEFT) or _just_pressed(KEY_A):
			_set_fighter_idx(_fighter_idx - 1)
			_play_sfx("shot")
		elif _just_pressed(KEY_RIGHT) or _just_pressed(KEY_D):
			_set_fighter_idx(_fighter_idx + 1)
			_play_sfx("shot")
		elif _just_pressed(KEY_ESCAPE):
			_enter_title()
			return
		elif _just_pressed(KEY_SPACE) or _just_pressed(KEY_ENTER) or _just_pressed(KEY_Z):
			_play_sfx("pickup")
			_start_campaign_from_select()
			return
		_menu.update_menu("SELECT", _fighter_idx, _god_mode, _music.muted, dt)
		return

	# Active gameplay hotkeys
	if _just_pressed(KEY_C):
		_set_fighter_idx(_fighter_idx + 1)
		_play_sfx("pickup")

	if _just_pressed(KEY_ESCAPE):
		_enter_select()
		return

	# God Mode inspection shortcuts: keys 1..8 warp to Stage 1-1..1-8; N jumps straight to Boss!
	if _god_mode and _game_state == "PLAYING":
		if _just_pressed(KEY_1): _load_stage(0)
		elif _just_pressed(KEY_2): _load_stage(1)
		elif _just_pressed(KEY_3): _load_stage(2)
		elif _just_pressed(KEY_4): _load_stage(3)
		elif _just_pressed(KEY_5): _load_stage(4)
		elif _just_pressed(KEY_6): _load_stage(5)
		elif _just_pressed(KEY_7): _load_stage(6)
		elif _just_pressed(KEY_8): _load_stage(7)
		elif _just_pressed(KEY_N) and not _boss_spawned:
			var st_cur: Dictionary = _stages[_stage_idx]
			_stage_t = float(st_cur["warning_t"])

	if _just_pressed(KEY_R) and (_game_state == "GAME_OVER" or _game_state == "VICTORY"):
		_enter_select()
		return

	if (_just_pressed(KEY_X) or _just_pressed(KEY_B) or _just_pressed(KEY_K)) and _game_state == "PLAYING":
		trigger_bomb()

	var firing: bool = Input.is_key_pressed(KEY_SPACE) or Input.is_key_pressed(KEY_Z) or Input.is_key_pressed(KEY_J) or _touch_active
	if _touch_charge_release_queued:
		_touch_charge_release_queued = false
		_release_charge_attack()
		_charge_t = 0.0
	_step_simulation(dt, true, firing)

func trigger_bomb() -> bool:
	if (_bombs <= 0 and not _god_mode) or _special_fx.bomb_active or _bomb_cd > 0.0:
		return false
	if not _god_mode:
		_bombs -= 1
	var f: Dictionary = _get_fighter()
	var bdur: float = float(f["bomb_dur"])
	_bomb_cd = bdur
	_invuln_t = maxf(_invuln_t, bdur + 0.5)
	if str(f["bomb_type"]) != "p38_oneton":
		_enemy_bullets.clear_all()
	_special_fx.trigger_fighter_bomb(str(f["bomb_type"]), _player.position, bdur, int(f["bomb_tick_dmg"]))
	_play_sfx("bomb")
	return true

func _get_nearest_combat_target(from_pos: Vector2) -> Dictionary:
	var best: Dictionary = _enemy_mgr.get_nearest_target(from_pos)
	if _boss.is_active():
		var bd2: float = from_pos.distance_squared_to(_boss.pos)
		if not bool(best["found"]) or bd2 < from_pos.distance_squared_to(best["pos"]):
			return {"found": true, "pos": _boss.pos}
	return best

func _get_vulcan_kind(fid: String) -> int:
	match fid:
		"P-38":     return BulletPoolScript.Kind.PLAYER_VULCAN_P38
		"P-51":     return BulletPoolScript.Kind.PLAYER_VULCAN_P51
		"SPITFIRE": return BulletPoolScript.Kind.PLAYER_VULCAN_SPIT
		"BF-109":   return BulletPoolScript.Kind.PLAYER_VULCAN_BF109
		"ZERO":     return BulletPoolScript.Kind.PLAYER_VULCAN_ZERO
		"SHINDEN":  return BulletPoolScript.Kind.PLAYER_VULCAN_SHINDEN
		_:          return BulletPoolScript.Kind.PLAYER_VULCAN

func _fire_main_vulcan(f: Dictionary) -> void:
	var fid: String = str(f["id"])
	var pat: String = str(f["vulcan_pattern"])
	var vkind: int = _get_vulcan_kind(fid)
	var spd: float = SpecConfig.PLAYER_BULLET_SPEED
	var v_up := Vector2(0.0, -spd)
	var p: Vector2 = _player.position
	_special_fx.trigger_muzzle(p + Vector2(0.0, -14.0))
	match pat:
		"spread_fan", "wide_fan":
			var ang_step: float = 0.14 if pat == "wide_fan" else 0.10
			_player_bullets.spawn(p + Vector2(-5.0, -14.0), v_up, vkind, 1)
			_player_bullets.spawn(p + Vector2(5.0, -14.0), v_up, vkind, 1)
			if _power_level >= 2:
				_player_bullets.spawn(p + Vector2(-10.0, -10.0), v_up.rotated(-ang_step), vkind, 1)
				_player_bullets.spawn(p + Vector2(10.0, -10.0), v_up.rotated(ang_step), vkind, 1)
			if _power_level >= 4:
				_player_bullets.spawn(p + Vector2(0.0, -17.0), v_up, vkind, 1)
				_player_bullets.spawn(p + Vector2(-14.0, -6.0), v_up.rotated(-ang_step * 1.7), vkind, 1)
				_player_bullets.spawn(p + Vector2(14.0, -6.0), v_up.rotated(ang_step * 1.7), vkind, 1)
		"heavy_pierce":
			_player_bullets.spawn(p + Vector2(-6.0, -14.0), v_up, vkind, 1)
			_player_bullets.spawn(p + Vector2(6.0, -14.0), v_up, vkind, 1)
			if _power_level >= 2:
				_player_bullets.spawn(p + Vector2(0.0, -17.0), v_up * 1.06, vkind, 2)
			if _power_level >= 4:
				_player_bullets.spawn(p + Vector2(-13.0, -8.0), v_up, vkind, 1)
				_player_bullets.spawn(p + Vector2(13.0, -8.0), v_up, vkind, 1)
		_:
			# Thick arcade plasma twin/quad columns (P-38 iconic wide violet stream / P-51 / Bf-109 emerald!)
			_player_bullets.spawn(p + Vector2(-5.0, -14.0), v_up, vkind, 1)
			_player_bullets.spawn(p + Vector2(5.0, -14.0), v_up, vkind, 1)
			if _power_level >= 2:
				_player_bullets.spawn(p + Vector2(-12.0, -10.0), v_up.rotated(-0.04), vkind, 1)
				_player_bullets.spawn(p + Vector2(12.0, -10.0), v_up.rotated(0.04), vkind, 1)
			if _power_level >= 4:
				_player_bullets.spawn(p + Vector2(0.0, -17.0), v_up * 1.05, vkind, 1)

func _fire_wingman_subweapons(f: Dictionary) -> void:
	var mtype: String = str(f["missile_type"])
	var mdmg: int = int(f["missile_dmg"])
	var spd: float = SpecConfig.PLAYER_BULLET_SPEED * 0.86
	for wi in range(mini(_power_level, 4)):
		if not _wingmen[wi].visible:
			continue
		var wp: Vector2 = _wingmen[wi].position + Vector2(0.0, -8.0)
		match mtype:
			"homing":
				# P-38 true homing seeker missiles!
				var init_v := Vector2((wi - 1.5) * 42.0, -spd * 0.72)
				_player_bullets.spawn(wp, init_v, BulletPoolScript.Kind.PLAYER_HOMING, mdmg, 2.2)
			"straight":
				# P-51 high-cadence straight rockets
				_player_bullets.spawn(wp, Vector2(0.0, -spd), BulletPoolScript.Kind.PLAYER_MISSILE, mdmg, 1.8)
			"napalm":
				# Spitfire thermal incendiary missiles (2x burn damage!)
				_player_bullets.spawn(wp, Vector2(0.0, -spd * 0.90), BulletPoolScript.Kind.PLAYER_NAPALM, mdmg, 1.8)
			"autoaim":
				# Bf-109 auto-aiming wingman cannons (aim right at nearest threat!)
				var tgt: Dictionary = _get_nearest_combat_target(wp)
				var dir := Vector2(0.0, -1.0)
				if bool(tgt["found"]):
					dir = (tgt["pos"] - wp).normalized()
				_player_bullets.spawn(wp, dir * (spd * 1.05), BulletPoolScript.Kind.PLAYER_VULCAN, mdmg, 1.8)
			"short_bomb":
				# A6M Zero short-range ultra-high-damage bomblets (0.34s life = ~96px point-blank, 3x damage!)
				_player_bullets.spawn(wp, Vector2(0.0, -280.0), BulletPoolScript.Kind.PLAYER_ZERO_BOMB, mdmg, 0.36)
			"heavy_rocket":
				# J7W Shinden large heavy armor-piercing rockets (2x damage!)
				_player_bullets.spawn(wp, Vector2(0.0, -spd * 0.85), BulletPoolScript.Kind.PLAYER_HEAVY_ROCKET, mdmg, 2.0)

func _step_simulation(delta: float, run_campaign: bool, firing: bool) -> void:
	_music.step(delta)
	var scroll_spd: float = SpecConfig.BOSS_SCROLL_SPEED if _boss.is_active() else SpecConfig.CRUISE_SCROLL_SPEED
	_scroll_y = fmod(_scroll_y + scroll_spd * delta, float(SpecConfig.VIEWPORT_H))
	var sy: float = floorf(_scroll_y)
	_bg_a.position.y = sy
	_bg_b.position.y = sy - float(SpecConfig.VIEWPORT_H)

	_cloud_y = fmod(_cloud_y + (SpecConfig.CLOUD_SCROLL_SPEED if not _boss.is_active() else 42.0) * delta, float(SpecConfig.VIEWPORT_H))
	var cy: float = floorf(_cloud_y)
	_cloud_a.position.y = cy
	_cloud_b.position.y = cy - float(SpecConfig.VIEWPORT_H)

	if _mission_t > 0.0:
		_mission_t = maxf(0.0, _mission_t - delta)
		if firing and _mission_t < 1.35:
			_mission_t = 0.0
	if _story_prop_sp.visible:
		_story_prop_sp.position += _prop_vel * delta
		if _story_prop_sp.position.y > float(SpecConfig.VIEWPORT_H) + 80.0 or _story_prop_sp.position.x > 300.0:
			_story_prop_sp.visible = false
	if _banner_t > 0.0:
		_banner_t = maxf(0.0, _banner_t - delta)
		if _banner_t <= 0.0 and _game_state == "PLAYING":
			_banner_text = ""
			_banner_sub = ""

	if _game_state == "STAGE_RESULT":
		_result_t += delta
		if _result_t >= 3.2 or (firing and _result_t >= 0.8):
			if _stage_idx + 1 < _stages.size():
				_load_stage(_stage_idx + 1)
			else:
				_game_state = "VICTORY"
				_banner_text = "ALL CLEAR!"
				_banner_sub = "PRESS R FOR SELECT"
				_banner_t = 99.0
		_fx_pool.step(delta)
		_push_hud(delta)
		return

	if run_campaign and _game_state == "PLAYING":
		_step_stage_events(delta)

	var f: Dictionary = _get_fighter()
	if _game_state == "PLAYING":
		var move := Vector2.ZERO
		if run_campaign:
			if Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A): move.x -= 1.0
			if Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D): move.x += 1.0
			if Input.is_action_pressed("ui_up") or Input.is_key_pressed(KEY_W): move.y -= 1.0
			if Input.is_action_pressed("ui_down") or Input.is_key_pressed(KEY_S): move.y += 1.0
		if move.length_squared() > 1.0:
			move = move.normalized()
		_player.position += move * float(f["speed"]) * delta
		if _touch_delta != Vector2.ZERO:
			_player.position += _touch_delta * 1.15
			_bank_val = move_toward(_bank_val, clampf(_touch_delta.x * 0.5, -2.0, 2.0), SpecConfig.BANK_RATE * delta * 2.0)
			_touch_delta = Vector2.ZERO
		_player.position.x = clampf(_player.position.x, SpecConfig.PLAYER_MARGIN_X, float(SpecConfig.VIEWPORT_W) - SpecConfig.PLAYER_MARGIN_X)
		_player.position.y = clampf(_player.position.y, SpecConfig.PLAYER_MARGIN_Y_TOP, float(SpecConfig.VIEWPORT_H) - SpecConfig.PLAYER_MARGIN_Y_BOT)
		_player.position = _player.position.round()

		_bank_val = move_toward(_bank_val, move.x * 2.0, SpecConfig.BANK_RATE * delta)
		var frame_idx: int = clampi(int(round(_bank_val)) + 2, 0, 4)
		_player.frame = frame_idx
		_shadow.frame = frame_idx
		_invuln_t = maxf(0.0, _invuln_t - delta)
		_player.modulate.a = 0.45 if (not _god_mode and _invuln_t > 0.0 and _invuln_t < 10.0 and (int(_invuln_t * 20.0) & 1) == 0) else 1.0
		_hitbox_dot.visible = Input.is_key_pressed(KEY_SHIFT) or (_capture_tag != "" and _capture_tag != "title" and _capture_tag != "select")
		_sync_shadow()

		var req_charge: float = float(f["charge_dur"])
		if firing:
			_charge_t = minf(req_charge, _charge_t + delta)
		elif _was_holding_fire and _charge_t >= req_charge:
			_release_charge_attack()
			_charge_t = 0.0
		else:
			_charge_t = maxf(0.0, _charge_t - delta * 2.5)
		_was_holding_fire = firing
		_special_fx.set_charge_visual(clampf(_charge_t / maxf(0.1, req_charge), 0.0, 1.0), _player.position)

		_fire_cd = maxf(0.0, _fire_cd - delta)
		_missile_cd = maxf(0.0, _missile_cd - delta)
		_bomb_cd = maxf(0.0, _bomb_cd - delta)
		if firing and _fire_cd <= 0.0:
			_fire_cd = float(f["fire_interval"])
			_fire_main_vulcan(f)
			_play_sfx("shot")
		if firing and _charge_mode_t <= 0.0 and _missile_cd <= 0.0:
			_missile_cd = float(f["missile_interval"])
			_fire_wingman_subweapons(f)

	_step_wingman_charge_choreography(delta)
	_body_bump_cd = maxf(0.0, _body_bump_cd - delta)
	_wingman_anim_t += delta
	_sync_wingmen()

	var homing_tgt: Dictionary = _get_nearest_combat_target(_player.position)
	_player_bullets.step(delta, bool(homing_tgt["found"]), homing_tgt["pos"])
	_enemy_mgr.step(delta, _player.position, _player_bullets, _on_enemy_killed, _on_enemy_body_bump)
	_boss.step(delta, _player.position, _player_bullets, _on_boss_event)
	_pickup_mgr.step(delta, _player.position, _on_pickup_collected)
	_special_fx.step(delta, _player.position, _enemy_bullets, _fx_pool, _on_special_damage_tick)
	_enemy_bullets.step(delta)
	_fx_pool.step(delta)
	position = _fx_pool.get_shake_offset()

	if _game_state == "PLAYING" and not _god_mode and _invuln_t <= 0.0:
		if _enemy_bullets.check_point_hit(_player.position, float(SpecConfig.PLAYER_HITBOX_PX) * 0.5):
			_on_player_killed()

	if not _extra_life_awarded and _score >= SpecConfig.EXTRA_LIFE_SCORE:
		_extra_life_awarded = true
		_lives += 1
		_pickup_mgr.spawn_popup(_player.position + Vector2(0.0, -14.0), "1UP", Color(0.4, 1.0, 0.5))

	_push_hud(delta)

func _step_stage_events(delta: float) -> void:
	_stage_t += delta
	var st: Dictionary = _stages[_stage_idx]
	# Multi-act terrain progression (e.g., 1-1 Coastal Bay -> Cloud Ocean; 1-4 Ruined City -> Desert!)
	var act2_t: float = float(st.get("act2_t", -1.0))
	if act2_t > 0.0 and not _act2_switched and _stage_t >= act2_t:
		_act2_switched = true
		var bg2: Texture2D = _bg_textures[str(st["act2_backdrop"])]
		_bg_a.texture = bg2; _bg_b.texture = bg2
		var ca2: float = float(st["act2_cloud_alpha"])
		_cloud_a.modulate = Color(1.0, 1.0, 1.0, ca2)
		_cloud_b.modulate = Color(1.0, 1.0, 1.0, ca2)

	# Story landmark props (1-2 Surfacing White Submarine; 1-3 Diagonal Overpass Armored Train!)
	var pe: String = str(st.get("prop_event", ""))
	if pe != "" and not _prop_spawned and _stage_t >= float(st.get("prop_t", 99.0)):
		_prop_spawned = true
		_story_prop_sp.texture = _prop_textures[pe]
		_story_prop_sp.visible = true
		if pe == "white_sub":
			_story_prop_sp.position = Vector2(56.0, -60.0)
			_prop_vel = Vector2(0.0, SpecConfig.CRUISE_SCROLL_SPEED * 0.72)
		else:
			_story_prop_sp.position = Vector2(-48.0, 110.0)
			_prop_vel = Vector2(72.0, 32.0)

	var events: Array = st["events"]
	while _event_idx < events.size() and _stage_t >= float(events[_event_idx]["t"]):
		var spawns: Array = events[_event_idx]["spawns"]
		for s in spawns:
			_enemy_mgr.spawn_by_name(str(s["k"]), Vector2(float(s["x"]), float(s["y"])), str(s.get("d", "")))
		_event_idx += 1

	if not _warning_shown and _stage_t >= float(st["warning_t"]):
		_warning_shown = true
		_banner_text = "WARNING!!"
		_banner_sub = str(st["boss_name"])
		_banner_t = 2.0
		_play_sfx("warning")
		_music.play_track(str(st.get("boss_bgm", "boss")), 0.35)

	if not _boss_spawned and _stage_t >= float(st["boss_t"]):
		_boss_spawned = true
		_boss.start_stage_boss(_boss_tex_map[str(st["boss_key"])], int(st["boss_hp"]), int(st["pattern_style"]))

func _release_charge_attack() -> void:
	_play_sfx("bomb")
	var ctype: String = str(_get_fighter()["charge_type"])
	_special_fx.record_charge_triggered(ctype)
	_charge_mode = ctype
	_charge_fire_cd = 0.0
	match ctype:
		"p38_lock":
			_charge_mode_t = SpecConfig.P38_LOCK_DUR
			_wingman_lock_positions.clear()
			for i in range(4):
				_wingman_lock_positions.append(_wingmen[i].position)
		"p51_shield":
			_charge_mode_t = SpecConfig.P51_SHIELD_DUR
			_special_fx.trigger_p51_shield(_player.position)
		"spit_fork":
			_charge_mode_t = 1.25
		"bf109_orbit":
			_charge_mode_t = 1.45
		"zero_rush":
			_charge_mode_t = 1.15
		"shinden_sweep":
			_charge_mode_t = 1.35

func _step_wingman_charge_choreography(delta: float) -> void:
	if _charge_mode_t <= 0.0:
		_charge_mode = ""
		return
	_charge_mode_t = maxf(0.0, _charge_mode_t - delta)
	_charge_fire_cd -= delta
	if _charge_fire_cd > 0.0:
		return
	var active_w: int = maxi(2, mini(_power_level, 4))
	var spd: float = SpecConfig.PLAYER_BULLET_SPEED
	match _charge_mode:
		"p38_lock":
			# Locked stationary wingmen rapid-fire bright GREEN laser streams (striker.mp4 00:44!)
			_charge_fire_cd = 0.11
			for wi in range(active_w):
				var wp: Vector2 = _wingmen[wi].position + Vector2(0.0, -10.0)
				_player_bullets.spawn(wp, Vector2(0.0, -spd * 1.15), BulletPoolScript.Kind.PLAYER_GREEN_LASER, 1, 1.5)
		"p51_shield":
			# Wingmen orbit inside the pixel spinning shield; shield handles bullet clearing!
			_charge_fire_cd = 0.18
		"spit_fork":
			# Wingmen gathered ABOVE nose firing iconic V-forked thermal flame streams (striker.mp4 01:55!)
			_charge_fire_cd = 0.10
			var fork_angs: Array[float] = [-0.42, -0.18, 0.18, 0.42]
			for wi in range(active_w):
				var wp: Vector2 = _wingmen[wi].position + Vector2(0.0, -8.0)
				var dir := Vector2(0.0, -1.0).rotated(fork_angs[wi])
				_player_bullets.spawn(wp, dir * (spd * 0.98), BulletPoolScript.Kind.PLAYER_NAPALM, 2, 1.5)
		"bf109_orbit":
			# Rapidly orbiting wingmen focus-firing emerald-cyan boss killer stream (striker.mp4 02:18!)
			_charge_fire_cd = 0.085
			for wi in range(active_w):
				var wp: Vector2 = _wingmen[wi].position
				var tgt: Dictionary = _get_nearest_combat_target(wp)
				var dir := Vector2(0.0, -1.0)
				if bool(tgt["found"]):
					dir = (tgt["pos"] - wp).normalized()
				_player_bullets.spawn(wp, dir * (spd * 1.12), BulletPoolScript.Kind.PLAYER_VULCAN_BF109, 2, 1.5)
		"zero_rush":
			# Wingmen rush FORWARD point-blank right into enemies firing explosive mini-bombs (striker.mp4 02:44!)
			_charge_fire_cd = 0.09
			for wi in range(active_w):
				var wp: Vector2 = _wingmen[wi].position + Vector2(0.0, -8.0)
				_player_bullets.spawn(wp, Vector2(0.0, -300.0), BulletPoolScript.Kind.PLAYER_ZERO_BOMB, 3, 0.42)
				_fx_pool.spawn_spark(wp + Vector2(0.0, -14.0))
		"shinden_sweep":
			# Wide laterally sweeping wingmen unleashing crossed heavy rockets & jade energy (striker.mp4 03:12!)
			_charge_fire_cd = 0.095
			var sweep_ang: float = sin(_charge_mode_t * 6.5) * 0.55
			for wi in range(active_w):
				var wp: Vector2 = _wingmen[wi].position + Vector2(0.0, -8.0)
				var side_sign: float = -1.0 if (wi % 2 == 0) else 1.0
				var dir := Vector2(0.0, -1.0).rotated(side_sign * (0.28 + sweep_ang * 0.5))
				var bk: int = BulletPoolScript.Kind.PLAYER_HEAVY_ROCKET if (wi < 2) else BulletPoolScript.Kind.PLAYER_VULCAN_SHINDEN
				_player_bullets.spawn(wp, dir * (spd * 1.02), bk, 2, 1.7)

func _on_special_damage_tick(dmg: int) -> void:
	_enemy_mgr.damage_all(dmg, _on_enemy_killed)
	_boss.apply_bomb_damage(dmg, _on_boss_event)

func _on_boss_event(ev: String, pts: int, p: Vector2) -> void:
	_score += pts
	var st: Dictionary = _stages[_stage_idx]
	if ev == "turret_destroyed":
		_pickup_mgr.spawn_popup(p, "2000", Color(1.0, 0.85, 0.30))
		_play_sfx("exp_large")
	elif ev == "transformed":
		_banner_text = str(st["boss_form2_name"])
		_banner_sub = "FORM 2 ENGAGED"
		_banner_t = 1.4
		_play_sfx("exp_large")
		# Stage 1-3 Armored Train billowing white steam/smoke burst on Spider Mech reveal!
		if _stage_idx == 2:
			_special_fx.spawn_smoke_burst(p, 1.8)
			_special_fx.spawn_smoke_burst(p + Vector2(-28.0, 14.0), 1.3)
			_special_fx.spawn_smoke_burst(p + Vector2(28.0, 14.0), 1.3)
		# Stage 1-8 Atmospheric Re-entry Crimson Sky transformation for Final Alien Core!
		if st.has("boss2_backdrop"):
			var bg_re: Texture2D = _bg_textures[str(st["boss2_backdrop"])]
			_bg_a.texture = bg_re; _bg_b.texture = bg_re
	elif ev == "dying":
		_play_sfx("exp_large")
	elif ev == "defeated":
		_stages_cleared += 1
		_game_state = "STAGE_RESULT"
		_result_t = 0.0
		_result_data = {
			"stage": str(st["id"]),
			"time": int(_stage_t),
			"gold": _stage_gold_count,
			"kills": _enemy_mgr.stage_kills,
		}
		_music.play_track("clear", 0.25)

func _on_player_killed() -> void:
	_fx_pool.spawn_large(_player.position, 4.0)
	_play_sfx("exp_large")
	_lives -= 1
	_enemy_bullets.clear_all()
	_power_level = maxi(1, _power_level - 1)
	if _lives <= 0:
		_game_state = "GAME_OVER"
		_player.visible = false
		_shadow.visible = false
		_banner_text = "GAME OVER"
		_banner_sub = "PRESS R FOR SELECT"
		_banner_t = 99.0
	else:
		_player.position = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, 266.0)
		_invuln_t = 2.2
		_bombs = maxi(_bombs, 3)

func _sync_shadow() -> void:
	_shadow.position = (_player.position + SpecConfig.SHADOW_OFFSET).round()
	_hitbox_dot.position = _player.position

func _sync_wingmen() -> void:
	var offsets: Array[Vector2] = [Vector2(-18.0, 4.0), Vector2(18.0, 4.0), Vector2(-30.0, 12.0), Vector2(30.0, 12.0)]
	var wf: int = int(_wingman_anim_t * 14.0) & 1
	var bob: float = sin(_wingman_anim_t * 5.0) * 1.5
	var active_count: int = maxi(2, mini(_power_level, 4)) if _charge_mode_t > 0.0 else _power_level
	for i in range(4):
		var wsp: Sprite2D = _wingmen[i]
		wsp.visible = (i < active_count) and (_game_state == "PLAYING" or _game_state == "STAGE_RESULT")
		wsp.frame = wf
		if _charge_mode_t > 0.0:
			_wingman_charge_moved += 1
			match _charge_mode:
				"p38_lock":
					if i < _wingman_lock_positions.size():
						wsp.position = _wingman_lock_positions[i].round()
				"p51_shield":
					var a_s: float = _wingman_anim_t * 14.0 + float(i) * PI * 0.5
					wsp.position = (_special_fx.shield_pos + Vector2(cos(a_s) * 19.0, sin(a_s) * 19.0)).round()
				"spit_fork":
					# Gather directly ABOVE Spitfire nose in crisp V-wing crest!
					var crest: Array[Vector2] = [Vector2(-18.0, -24.0), Vector2(-6.0, -32.0), Vector2(6.0, -32.0), Vector2(18.0, -24.0)]
					wsp.position = (_player.position + crest[i]).round()
				"bf109_orbit":
					# High-speed orbiting formation around Bf-109 focusing Boss!
					var a_o: float = _wingman_anim_t * 10.5 + float(i) * PI * 0.5
					wsp.position = (_player.position + Vector2(cos(a_o) * 28.0, sin(a_o) * 18.0 - 16.0)).round()
				"zero_rush":
					# Aggressive forward rush ~90px ahead into point-blank range!
					var rush_x: Array[float] = [-24.0, -8.0, 8.0, 24.0]
					var rush_y: float = clampf(_player.position.y - 96.0, 74.0, 220.0)
					wsp.position = Vector2(_player.position.x + rush_x[i], rush_y + absf(rush_x[i]) * 0.35).round()
				"shinden_sweep":
					# Wide lateral sweep stretching across both flanks of the screen!
					var sw: float = 0.55 + 0.45 * absf(sin(_charge_mode_t * 5.0))
					var sx: Array[float] = [-34.0, 34.0, -64.0, 64.0]
					var sy: Array[float] = [-16.0, -16.0, -6.0, -6.0]
					wsp.position = Vector2(clampf(_player.position.x + sx[i] * sw, 14.0, 210.0), _player.position.y + sy[i]).round()
		else:
			wsp.position = (_player.position + offsets[i] + Vector2(0.0, bob)).round()

func _push_hud(delta: float) -> void:
	var req_charge: float = float(_get_fighter()["charge_dur"])
	_hud.update_state({
		"score": _score,
		"lives": _lives,
		"bombs": _bombs,
		"power": _power_level,
		"stage": str(_stages[_stage_idx]["id"]),
		"fighter": _fighter_id,
		"muted": _music.muted if _music != null else false,
		"god_mode": _god_mode,
		"charge": clampf(_charge_t / maxf(0.1, req_charge), 0.0, 1.0),
		"boss_active": _boss.is_active(),
		"boss_hp": _boss.get_hp_ratio(),
		"boss_form2": _boss.state == BossControllerScript.State.FORM_2,
		"banner": _banner_text,
		"banner_sub": _banner_sub,
		"result_active": _game_state == "STAGE_RESULT",
		"result_data": _result_data,
		"mission_active": _mission_t > 0.0 and _game_state == "PLAYING",
		"mission_data": _mission_data,
		"touch_controls": _touch_ui_enabled,
	}, delta)

func _on_enemy_killed(pts: int, _pos: Vector2) -> void:
	_score += pts
	_play_sfx("exp_small")

func _on_enemy_body_bump(_pos: Vector2) -> void:
	if _god_mode or _body_bump_cd > 0.0:
		return
	_body_bump_cd = 1.0
	if _power_level > 0:
		_power_level -= 1
		_sync_wingmen()
	_fx_pool.spawn_spark(_player.position)

func _on_pickup_collected(kind: int, gold_pts: int, pos: Vector2) -> void:
	_play_sfx("pickup")
	match kind:
		PickupManagerScript.Kind.POWER_P:
			if _power_level < 4:
				_power_level += 1
				_sync_wingmen()
			else:
				_score += 4000
				_pickup_mgr.power_max_4000_hits += 1
				_pickup_mgr.spawn_popup(pos + Vector2(0.0, -8.0), "4000", Color(1.0, 0.85, 0.25))
		PickupManagerScript.Kind.GOLD_BAR:
			_score += gold_pts
			_stage_gold_count += 1
		PickupManagerScript.Kind.BOMB_B:
			_bombs = mini(6, _bombs + 1)

func _save_capture() -> void:
	var out_abs := ProjectSettings.globalize_path("res://reference/compare/v3_" + _capture_tag + "_godot_raw.png")
	var vp_img := get_viewport().get_texture().get_image()
	var err := vp_img.save_png(out_abs)
	print("[V3_", _capture_tag.to_upper(), "_CAPTURE] save_err=", err, " vp=", vp_img.get_width(), "x", vp_img.get_height(),
		" state=", _game_state, " fighter=", _fighter_id, " god=", _god_mode, " active_enemy=", _enemy_bullets.get_active_count())
	get_tree().quit(0 if err == OK else 1)

func _run_full_verification_suite() -> void:
	var dt: float = 1.0 / 60.0
	var ok: bool = true

	# 1. Menu Flow (TITLE -> SELECT -> PLAYING) & 6-Fighter Roster Loading
	_enter_title()
	var menu_ok: bool = (_game_state == "TITLE" and _menu.mode == "TITLE")
	_enter_select()
	menu_ok = menu_ok and (_game_state == "SELECT" and _menu.mode == "SELECT" and _fighters.size() == 6 and _fighter_sheets.size() == 6)
	_start_campaign_from_select()
	menu_ok = menu_ok and (_game_state == "PLAYING" and _menu.mode == "NONE")
	ok = ok and menu_ok
	print("[VERIFY_MENUS_AND_ROSTER] menu_flow=", menu_ok, " fighters_loaded=", _fighters.size(), "/6")

	# 2. God Mode Invincibility Verification (direct bullet hit + body bump = ZERO damage & ZERO wingman loss)
	restart_game()
	_god_mode = true
	_invuln_t = 0.0; _power_level = 3
	var gl0: int = _lives
	var gp0: int = _power_level
	_on_enemy_body_bump(_player.position)
	for _k in range(10):
		_enemy_bullets.spawn(_player.position, Vector2.ZERO, BulletPoolScript.Kind.ENEMY_ORB)
	_step_simulation(dt, false, false)
	var god_ok: bool = (_lives == gl0 and _power_level == gp0 and _game_state == "PLAYING")
	_god_mode = false
	ok = ok and god_ok
	print("[VERIFY_GOD_MODE] invincible=", god_ok)

	# 3. All 6 Fighters Weapons, Homing/Special Missiles, 6 Charge Attacks & 6 Bombs!
	_special_fx.charges_triggered.clear()
	_special_fx.bombs_triggered.clear()
	for fi in range(_fighters.size()):
		restart_game()
		_set_fighter_idx(fi)
		_invuln_t = 99.0; _power_level = 4; _sync_wingmen()
		_enemy_mgr.spawn(EnemyManagerScript.Kind.BOMBER, Vector2(148.0, 96.0), "")
		var req_ticks: int = int(ceilf(float(_get_fighter()["charge_dur"]) * 60.0)) + 4
		for _i in range(req_ticks):
			_step_simulation(dt, false, true)
		_step_simulation(dt, false, false) # release charge!
		for _i in range(12):
			_step_simulation(dt, false, false)
		trigger_bomb()
		for _i in range(15):
			_step_simulation(dt, false, false)
	var all6_ok: bool = (_special_fx.charges_triggered.size() == 6 and _special_fx.bombs_triggered.size() == 6 and _player_bullets.homing_steered_count > 0)
	ok = ok and all6_ok
	print("[VERIFY_6FIGHTERS_ARSENAL] charges=", _special_fx.charges_triggered.size(), "/6 bombs=",
		_special_fx.bombs_triggered.size(), "/6 p38_homing_steers=", _player_bullets.homing_steered_count)

	# 4. BGM OGG loading check (all 11 tracks: stage1..8 + boss + final_boss + clear!)
	var bgm_loaded_ok: bool = (_music.loaded_count == 11)
	ok = ok and bgm_loaded_ok
	print("[VERIFY_BGM] loaded_ogg_tracks=", _music.loaded_count, "/11")

	# 5. Core Psikyo Rules (normal mode: non-lethal bump, 4x4 bullet kill, P-51 shield, Gold 2000, MAX P +4000)
	restart_game(); _set_fighter("P-51")
	_invuln_t = 0.0; _power_level = 1
	var lb: int = _lives
	_on_enemy_body_bump(_player.position)
	var r1_ok: bool = (_power_level == 0 and _lives == lb)
	_enemy_bullets.spawn(_player.position, Vector2.ZERO, BulletPoolScript.Kind.ENEMY_ORB)
	_step_simulation(dt, false, false)
	r1_ok = r1_ok and (_lives == lb - 1)

	restart_game(); _set_fighter("P-51"); _invuln_t = 99.0
	for _i in range(95): _step_simulation(dt, false, true)
	_step_simulation(dt, false, false)
	for _k in range(12): _enemy_bullets.spawn(_special_fx.shield_pos, Vector2.ZERO, BulletPoolScript.Kind.ENEMY_ORB)
	_step_simulation(dt, false, false)
	var r2_ok: bool = _special_fx.shield_active and (_special_fx.shield_bullets_cleared >= 12)

	restart_game(); _invuln_t = 99.0; _power_level = 4
	var s0: int = _score
	_pickup_mgr.spawn_gold_bar(_player.position, 0.0)
	_pickup_mgr.spawn_power_p(_player.position)
	_step_simulation(dt, false, false)
	var r3_ok: bool = (_pickup_mgr.gold_2000_hits >= 1 and _pickup_mgr.power_max_4000_hits >= 1 and (_score - s0) == 6000)
	ok = ok and r1_ok and r2_ok and r3_ok
	print("[VERIFY_CORE_RULES] rule1=", r1_ok, " rule2=", r2_ok, " rule3=", r3_ok)

	# 6. Full 8-Stage Loop 1 Campaign Walkthrough (1-1 -> 1-8 -> VICTORY) + Peak Final Boss CPU Benchmark
	restart_game(); _set_fighter("SHINDEN"); _god_mode = true; _power_level = 4
	var bosses_transformed: int = 0
	var peak_bullets_all: int = 0
	var perf_avg_ms: float = 0.0
	var perf_p95_ms: float = 0.0

	for st_i in range(8):
		var st_cfg: Dictionary = _stages[st_i]
		var guard_t: int = 0
		while _boss.state != BossControllerScript.State.FORM_1 and guard_t < 1800:
			_step_simulation(dt, true, false)
			guard_t += 1
		_boss.apply_bomb_damage(int(st_cfg["boss_hp"]) / 2 + 15, _on_boss_event)
		for _t in range(70): _step_simulation(dt, false, false)
		if _boss.form_transformed and _boss.state == BossControllerScript.State.FORM_2:
			bosses_transformed += 1
		if st_i == 7:
			var times_us: Array[int] = []
			var sum_us: int = 0
			for _b in range(300):
				var t0: int = Time.get_ticks_usec()
				_step_simulation(dt, false, false)
				var el: int = Time.get_ticks_usec() - t0
				times_us.append(el); sum_us += el
			times_us.sort()
			perf_avg_ms = (float(sum_us) / 300.0) / 1000.0
			perf_p95_ms = float(times_us[285]) / 1000.0
			peak_bullets_all = _enemy_bullets.get_peak_count()
		_boss.apply_bomb_damage(int(st_cfg["boss_hp"]) + 40, _on_boss_event)
		for _t in range(95): _step_simulation(dt, false, false)
		for _t in range(205): _step_simulation(dt, false, false)

	var final_stages_cleared: int = _stages_cleared
	var victory_ok: bool = (_game_state == "VICTORY" and final_stages_cleared == 8)
	var bgm_all_played: bool = (_music.tracks_played.size() == 11)
	var tank_rot_ok: bool = (_enemy_mgr.tanks_turret_rotated > 0)
	var wingman_choreo_ok: bool = (_wingman_charge_moved > 0)
	var perf_ok: bool = (peak_bullets_all >= 150 and perf_avg_ms < 5.0)
	_god_mode = false
	restart_game()
	var restart_ok: bool = (_game_state == "PLAYING" and _stage_idx == 0 and _score == 0 and _enemy_bullets.get_active_count() == 0)

	ok = ok and (bosses_transformed == 8) and victory_ok and bgm_all_played and tank_rot_ok and wingman_choreo_ok and perf_ok and restart_ok
	print("[VERIFY_8STAGE_CAMPAIGN] stages_cleared=", final_stages_cleared, "/8 bosses_transformed=", bosses_transformed,
		"/8 victory=", victory_ok, " bgm_tracks_played=", _music.tracks_played.size(), "/11",
		" wingman_choreo_ticks=", _wingman_charge_moved,
		" krita_tank_turret_aims=", _enemy_mgr.tanks_turret_rotated,
		" peak_bullets=", peak_bullets_all, " avg_cpu_ms=", snappedf(perf_avg_ms, 0.001),
		" p95_cpu_ms=", snappedf(perf_p95_ms, 0.001), " clean_restart=", restart_ok)
	print("[VERIFY_ALL_SUMMARY] PASS=", ok)
	get_tree().quit(0 if ok else 1)
