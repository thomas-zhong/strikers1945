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
const I18n = preload("res://scripts/i18n.gd")

var _world: Node2D
var _bg_a: Sprite2D
var _bg_b: Sprite2D
var _bg_c: Sprite2D
var _cloud_a: Sprite2D
var _cloud_b: Sprite2D
var _cloud_c: Sprite2D
var _cloud2_a: Sprite2D
var _cloud2_b: Sprite2D
var _cloud2_c: Sprite2D
var _player: Sprite2D
var _player_glow: Sprite2D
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
var _hd_font: Font = null
var _logo_tex: Texture2D = null

# Responsive full-screen Safe Area layout (desktop 224x320, iPhone 16 19.5:9, Android 20:9)
var _vp_size: Vector2 = Vector2(224.0, 320.0)
var _play_origin: Vector2 = Vector2.ZERO
var _safe_top: float = 0.0
var _safe_bottom: float = 0.0
var _is_tall_mobile: bool = false
var _sim_device: String = ""
var _paused: bool = false

var _fighters: Array[Dictionary] = []
var _fighter_sheets: Array[Texture2D] = []
var _fighter_emissives: Array[Texture2D] = []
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
var _cloud2_y: float = 0.0
var _boss_dmg_fx_cd: float = 0.0
var _bank_val: float = 0.0
var _fire_cd: float = 0.0
var _missile_cd: float = 0.0

var _score: int = 0
var _extra_life_awarded: bool = false
var _extra_life_awarded_2: bool = false
var _power_level: int = 0
var _bombs: int = 2
var _lives: int = 3
var _loop_num: int = 1
var _continues_used: int = 0
var _continue_t: float = 0.0
var _rank: float = 0.0
var _low_power_supply_cd: float = 6.5
var _diff_idx: int = 1 # 0=EASY, 1=NORMAL (default), 2=ARCADE
var _combo_count: int = 0
var _combo_t: float = 0.0
var _stage_max_combo: int = 0
var _stage_no_miss: bool = true
var _show_perf: bool = false
var _perf_sample_t: float = 0.0
var _perf_fps_cached: int = 60
var _perf_dc_cached: int = 0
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
var _bench_gl_mode: bool = false
var _capture_frames: int = 0
var _bench_t0_usec: int = 0

# Edge-triggered key latches & mobile touch state
var _prev_keys: Dictionary = {}
var _touch_active: bool = false
var _touch_drag_id: int = -1
var _touch_delta: Vector2 = Vector2.ZERO
var _touch_ui_enabled: bool = false
var _touch_charge_release_queued: bool = false
var _back_exit_t: float = 0.0

func _ready() -> void:
	# Prevent Android Back key / edge-swipe gesture (KEYCODE_BACK) from killing the app mid-flight!
	get_tree().set_quit_on_go_back(false)
	_stages = StageCatalogScript.get_stages()
	_fighters = FighterCatalogScript.get_fighters()
	_touch_ui_enabled = OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()
	var args := OS.get_cmdline_user_args()
	if "--lang=zh" in args:
		I18n.init_locale("zh")
	elif "--lang=en" in args:
		I18n.init_locale("en")
	else:
		I18n.init_locale()
	if "--sim-device=iphone16" in args:
		_sim_device = "iphone16"
		_touch_ui_enabled = true
	elif "--sim-device=android" in args:
		_sim_device = "android"
		_touch_ui_enabled = true

	if "--verify-all" in args:
		_verify_all_mode = true
	elif "--bench-gl" in args:
		_bench_gl_mode = true
	else:
		for tag in ["title", "select", "fighters", "stage1", "stage2", "stage3", "stage4",
				"stage5", "stage6", "stage7", "stage8", "mission", "items",
				"vfx_p38", "vfx_p51", "vfx_spitfire", "vfx_bf109", "vfx_zero", "vfx_shinden",
				"iphone16", "android", "iphone16_title", "iphone16_select"]:
			if ("--capture-" + tag) in args:
				_capture_tag = tag

	_build_layers()
	_refresh_layout()
	get_viewport().size_changed.connect(_refresh_layout)
	_load_sfx()
	_music = MusicManagerScript.new()
	add_child(_music)
	_music.configure(_verify_all_mode or _capture_tag != "" or _bench_gl_mode)

	if _verify_all_mode:
		_run_full_verification_suite()
	elif _bench_gl_mode:
		_setup_bench_gl()
	elif _capture_tag != "":
		_setup_capture()
	else:
		_enter_title()

func _just_pressed(code: int) -> bool:
	var now: bool = Input.is_key_pressed(code)
	var prev: bool = bool(_prev_keys.get(code, false))
	_prev_keys[code] = now
	return now and not prev

func _refresh_layout() -> void:
	var vr: Vector2 = get_viewport_rect().size
	if vr.x < 100.0 or vr.y < 100.0 or _verify_all_mode:
		vr = Vector2(float(SpecConfig.VIEWPORT_W), float(SpecConfig.VIEWPORT_H))
	_vp_size = vr
	_is_tall_mobile = (_vp_size.y > 356.0)

	# Compute logical Safe Area insets for Dynamic Island (iPhone 16) / punch-hole (Android) / Home bar
	_safe_top = 0.0
	_safe_bottom = 0.0
	if _sim_device == "iphone16" or _capture_tag.begins_with("iphone16"):
		_safe_top = 34.0
		_safe_bottom = 19.0
		_touch_ui_enabled = true
	elif _sim_device == "android" or _capture_tag == "android":
		_safe_top = 20.0
		_safe_bottom = 14.0
		_touch_ui_enabled = true
	elif OS.has_feature("mobile"):
		var scr: Vector2i = DisplayServer.screen_get_size()
		var sa: Rect2i = DisplayServer.get_display_safe_area()
		if scr.y > 0 and sa.size.y > 0:
			var px_to_log: float = _vp_size.y / float(scr.y)
			_safe_top = maxf(0.0, float(sa.position.y) * px_to_log)
			_safe_bottom = maxf(0.0, float(scr.y - (sa.position.y + sa.size.y)) * px_to_log)

	var ox: float = (_vp_size.x - float(SpecConfig.VIEWPORT_W)) * 0.5
	var oy: float = 0.0
	if _is_tall_mobile:
		var top_hud_h: float = 26.0
		var min_deck_h: float = 68.0
		var avail_y0: float = _safe_top + top_hud_h
		var avail_y1: float = _vp_size.y - _safe_bottom - min_deck_h
		var extra: float = maxf(0.0, (avail_y1 - avail_y0) - float(SpecConfig.VIEWPORT_H))
		oy = avail_y0 + extra * 0.35
	_play_origin = Vector2(ox, oy)
	if _world != null:
		_world.position = _play_origin
	var layout := {
		"vp_size": _vp_size,
		"play_origin": _play_origin,
		"safe_top": _safe_top,
		"safe_bottom": _safe_bottom,
		"tall_mobile": _is_tall_mobile,
	}
	if _hud != null:
		_hud.set_layout(layout)
	if _menu != null:
		_menu.set_layout(layout)
	_sync_bg_tiles()

func _sync_bg_tiles() -> void:
	if _bg_a == null or _cloud_a == null:
		return
	var h: float = float(SpecConfig.VIEWPORT_H)
	var sy: float = _scroll_y
	_bg_a.position = Vector2(0.0, sy - h)
	_bg_b.position = Vector2(0.0, sy)
	_bg_c.position = Vector2(0.0, sy - 2.0 * h if sy > h * 0.5 else sy + h)
	var cy: float = _cloud_y
	_cloud_a.position = Vector2(0.0, cy - h)
	_cloud_b.position = Vector2(0.0, cy)
	_cloud_c.position = Vector2(0.0, cy - 2.0 * h if cy > h * 0.5 else cy + h)
	if _cloud2_a != null:
		var cy2: float = _cloud2_y
		_cloud2_a.position = Vector2(0.0, cy2 - h)
		_cloud2_b.position = Vector2(0.0, cy2)
		_cloud2_c.position = Vector2(0.0, cy2 - 2.0 * h if cy2 > h * 0.5 else cy2 + h)

func _load_hd_font() -> Font:
	var primary: FontFile = null
	var res_p := "res://assets/fonts/hud_bold.ttf"
	if ResourceLoader.exists(res_p):
		var loaded := load(res_p)
		if loaded is FontFile:
			primary = loaded
	if primary == null:
		var bytes := FileAccess.get_file_as_bytes(res_p)
		if bytes.size() > 0:
			primary = FontFile.new()
			primary.data = bytes
			primary.multichannel_signed_distance_field = true
			primary.msdf_pixel_range = 8
			primary.msdf_size = 48
	var cjk: FontFile = null
	var cjk_p := "res://assets/fonts/hud_cjk.ttf"
	if ResourceLoader.exists(cjk_p):
		var cloaded := load(cjk_p)
		if cloaded is FontFile:
			cjk = cloaded
	if cjk == null and FileAccess.file_exists(cjk_p):
		var cbytes := FileAccess.get_file_as_bytes(cjk_p)
		if cbytes.size() > 0:
			cjk = FontFile.new()
			cjk.data = cbytes
			cjk.multichannel_signed_distance_field = false
			cjk.oversampling = 4.0
	if primary != null and cjk != null:
		var cjk_bold := FontVariation.new()
		cjk_bold.base_font = cjk
		cjk_bold.variation_embolden = 0.28
		var fbs: Array[Font] = [cjk_bold]
		primary.fallbacks = fbs
		return primary
	return primary if primary != null else cjk

func _build_layers() -> void:
	_world = Node2D.new()
	add_child(_world)

	_hd_font = _load_hd_font()
	_logo_tex = _load_pixel_tex("res://assets/sprites/title_logo_hd.png")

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
	_bg_c = _make_sprite(bg0, SpecConfig.Z_BG, false)
	_world.add_child(_bg_a)
	_world.add_child(_bg_b)
	_world.add_child(_bg_c)

	_prop_textures = {
		"white_sub": _load_pixel_tex("res://assets/sprites/prop_white_sub.png"),
		"overpass_train": _load_pixel_tex("res://assets/sprites/prop_overpass_train.png"),
	}
	_story_prop_sp = _make_sprite(_prop_textures["white_sub"], SpecConfig.Z_GROUND - 1, true)
	_story_prop_sp.visible = false
	_world.add_child(_story_prop_sp)

	for f in _fighters:
		var sh_p: String = str(f["sheet"])
		_fighter_sheets.append(_load_pixel_tex(sh_p))
		_fighter_emissives.append(_load_optional_tex(sh_p.replace("_sheet.png", "_emissive.png")))
		_fighter_shadows.append(_load_pixel_tex(str(f["shadow"])))

	_shadow = _make_sprite(_fighter_shadows[_fighter_idx], SpecConfig.Z_SHADOW, true)
	_shadow.hframes = 5; _shadow.frame = 2
	_shadow.modulate = Color(0.0, 0.0, 0.0, SpecConfig.SHADOW_ALPHA)
	_world.add_child(_shadow)

	var cloud_tex := _load_pixel_tex("res://assets/sprites/bg_clouds_tile.png")
	_cloud_a = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS, false)
	_cloud_b = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS, false)
	_cloud_c = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS, false)
	_world.add_child(_cloud_a)
	_world.add_child(_cloud_b)
	_world.add_child(_cloud_c)

	# 2nd High-Altitude Fast Parallax Volumetric Cloud Deck (reuses same texture!)
	_cloud2_a = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS + 1, false)
	_cloud2_b = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS + 1, false)
	_cloud2_c = _make_sprite(cloud_tex, SpecConfig.Z_CLOUDS + 1, false)
	_cloud2_a.flip_h = true; _cloud2_b.flip_h = true; _cloud2_c.flip_h = true
	_world.add_child(_cloud2_a)
	_world.add_child(_cloud2_b)
	_world.add_child(_cloud2_c)

	_player = _make_sprite(_fighter_sheets[_fighter_idx], SpecConfig.Z_PLAYER, true)
	_player.hframes = 5; _player.frame = 2
	_player.position = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, 252.0)
	_world.add_child(_player)

	# Player Fighter Additive Emissive Afterburner & Wingtip Nav-Light Layer
	_player_glow = Sprite2D.new()
	_player_glow.centered = true
	_player_glow.hframes = 5; _player_glow.frame = 2
	_player_glow.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var pg_mat := CanvasItemMaterial.new()
	pg_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_player_glow.material = pg_mat
	_player.add_child(_player_glow)

	_hitbox_dot = _make_sprite(_load_pixel_tex("res://assets/sprites/player_hitbox_core.png"), SpecConfig.Z_HITBOX_DEBUG, true)
	_hitbox_dot.visible = false
	_world.add_child(_hitbox_dot)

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
	_world.add_child(_player_bullets)

	_enemy_bullets = BulletPoolScript.new()
	_enemy_bullets.configure(SpecConfig.ENEMY_BULLET_POOL_CAP, true, b_tex)
	_world.add_child(_enemy_bullets)

	_fx_pool = FxPoolScript.new()
	_fx_pool.configure({
		"exp_small": _load_pixel_tex("res://assets/sprites/explosion_small_sheet.png"),
		"exp_large": _load_pixel_tex("res://assets/sprites/explosion_large_sheet.png"),
		"hit_spark": _load_pixel_tex("res://assets/sprites/hit_spark.png"),
	})
	_world.add_child(_fx_pool)

	var wing_tex := _load_pixel_tex("res://assets/sprites/wingman_pod.png")
	for _w in range(4):
		var wsp := _make_sprite(wing_tex, SpecConfig.Z_PLAYER - 1, true)
		wsp.hframes = 2; wsp.visible = false
		_world.add_child(wsp)
		_wingmen.append(wsp)

	var font_atlas := _load_pixel_tex("res://assets/sprites/pixel_font_atlas.png")
	_pickup_mgr = PickupManagerScript.new()
	_pickup_mgr.configure({
		"item_p": _load_pixel_tex("res://assets/sprites/item_power_p.png"),
		"item_gold": _load_pixel_tex("res://assets/sprites/item_gold_bar.png"),
		"item_b": _load_pixel_tex("res://assets/sprites/item_bomb_b.png"),
		"font_atlas": font_atlas,
		"hd_font": _hd_font,
	})
	_world.add_child(_pickup_mgr)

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
	_world.add_child(_enemy_mgr)

	var turret_tex := _load_pixel_tex("res://assets/sprites/boss1_turret.png")
	_boss_tex_map = {}
	for bi in range(1, 9):
		var bk: String = "boss%d" % bi
		var f2_name: String = "boss1_form2_mecha.png" if bi == 1 else ("boss%d_form2.png" % bi)
		var em1_path: String = "res://assets/sprites/boss%d_form1_emissive.png" % bi
		var em2_path: String = "res://assets/sprites/boss%d_form2_emissive.png" % bi
		_boss_tex_map[bk] = {
			"form1": _load_pixel_tex("res://assets/sprites/boss%d_form1.png" % bi),
			"form1_shadow": _load_pixel_tex("res://assets/sprites/boss%d_form1_shadow.png" % bi),
			"form1_emissive": _load_optional_tex(em1_path),
			"turret": turret_tex,
			"form2": _load_pixel_tex("res://assets/sprites/" + f2_name),
			"form2_shadow": _load_pixel_tex("res://assets/sprites/boss%d_form2_shadow.png" % bi),
			"form2_emissive": _load_optional_tex(em2_path),
		}
	_boss = BossControllerScript.new()
	_boss.configure(_boss_tex_map["boss1"], flash_sh, _enemy_bullets, _fx_pool)
	_world.add_child(_boss)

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
	_world.add_child(_special_fx)

	_hud = HudLayerScript.new()
	_hud.configure_icons(_load_pixel_tex("res://assets/sprites/hud_bomb_icon.png"), font_atlas, _hd_font)
	add_child(_hud)

	_menu = MenuOverlayScript.new()
	_menu.configure(_fighters, _fighter_sheets, font_atlas, _hd_font, _logo_tex)
	add_child(_menu)

	_set_fighter_idx(1)
	_sync_bg_tiles()
	_sync_shadow()
	_sync_wingmen()

func _load_sfx() -> void:
	if _verify_all_mode or _capture_tag != "" or _bench_gl_mode:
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

func _load_optional_tex(res_path: String) -> Texture2D:
	if ResourceLoader.exists(res_path):
		var loaded := load(res_path)
		if loaded is Texture2D:
			return loaded
	if FileAccess.file_exists(res_path):
		return _load_pixel_tex(res_path)
	return null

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
	sp.scale = Vector2.ONE * SpecConfig.ASSET_INV_SCALE
	sp.z_index = z_val
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	return sp

func _get_fighter() -> Dictionary:
	return _fighters[_fighter_idx]

func _set_fighter_idx(idx: int) -> void:
	_fighter_idx = posmod(idx, _fighters.size())
	_fighter_id = str(_fighters[_fighter_idx]["id"])
	_player.texture = _fighter_sheets[_fighter_idx]
	_shadow.texture = _fighter_shadows[_fighter_idx]
	if _player_glow != null and _fighter_idx < _fighter_emissives.size():
		var etex: Texture2D = _fighter_emissives[_fighter_idx]
		_player_glow.texture = etex
		_player_glow.visible = (etex != null)
	_charge_t = 0.0
	_charge_mode = ""
	_charge_mode_t = 0.0

func _set_fighter(fid: String) -> void:
	for i in range(_fighters.size()):
		if str(_fighters[i]["id"]) == fid:
			_set_fighter_idx(i)
			return

func _diff_name() -> String:
	return SpecConfig.DIFF_NAMES[_diff_idx]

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
	_bg_a.texture = bg0; _bg_b.texture = bg0; _bg_c.texture = bg0
	_cloud_a.modulate = Color(1.0, 1.0, 1.0, 0.52)
	_cloud_b.modulate = Color(1.0, 1.0, 1.0, 0.52)
	_cloud_c.modulate = Color(1.0, 1.0, 1.0, 0.52)
	_set_cloud2_alpha(0.52)
	_music.play_track("stage1", 0.35)
	_menu.update_menu("TITLE", _fighter_idx, _god_mode, _music.muted, 0.0, _diff_name())

func _enter_select() -> void:
	_game_state = "SELECT"
	_paused = false
	_player.visible = false
	_shadow.visible = false
	_hitbox_dot.visible = false
	for w in _wingmen: w.visible = false
	_hud.visible = false
	_menu.update_menu("SELECT", _fighter_idx, _god_mode, _music.muted, 0.0, _diff_name())

func _start_campaign_from_select() -> void:
	_hud.visible = true
	_menu.update_menu("NONE", _fighter_idx, _god_mode, _music.muted, 0.0, _diff_name())
	restart_game()

func _load_stage(idx: int) -> void:
	_stage_idx = clampi(idx, 0, _stages.size() - 1)
	var st: Dictionary = _stages[_stage_idx]
	var bg_tex: Texture2D = _bg_textures[str(st["backdrop"])]
	_bg_a.texture = bg_tex
	_bg_b.texture = bg_tex
	_bg_c.texture = bg_tex
	var ca: float = float(st["cloud_alpha"])
	_cloud_a.modulate = Color(1.0, 1.0, 1.0, ca)
	_cloud_b.modulate = Color(1.0, 1.0, 1.0, ca)
	_cloud_c.modulate = Color(1.0, 1.0, 1.0, ca)
	_set_cloud2_alpha(ca)

	_stage_t = 0.0
	_event_idx = 0
	_warning_shown = false
	_boss_spawned = false
	_act2_switched = false
	_prop_spawned = false
	_story_prop_sp.visible = false
	_stage_gold_count = 0
	_combo_count = 0
	_combo_t = 0.0
	_stage_max_combo = 0
	_stage_no_miss = true
	_result_t = 0.0
	_game_state = "PLAYING"
	_mission_t = 1.65
	var loop2_tag: String = (" (二周目)" if I18n.is_zh() else " (LOOP 2)") if _loop_num > 1 else ""
	_mission_data = {
		"num": int(st["mission_num"]),
		"id": "%d-%d" % [_loop_num, _stage_idx + 1],
		"title": I18n.stage_field(st, "title") + loop2_tag,
		"target_name": I18n.stage_field(st, "target_name"),
		"target_desc": I18n.stage_field(st, "target_desc"),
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
	_paused = false
	_score = 0
	_extra_life_awarded = false
	_extra_life_awarded_2 = false
	_stages_cleared = 0
	_loop_num = 1
	_continues_used = 0
	_continue_t = 0.0
	_rank = 0.0
	_low_power_supply_cd = SpecConfig.RED_SUPPLY_INTERVAL
	_power_level = SpecConfig.START_POWER_LEVEL # Authentic LV.0: 0 wingmen, base twin vulcan!
	_bombs = SpecConfig.DIFF_START_BOMBS[_diff_idx] # EASY=3, NORMAL/ARCADE=2 starting bombs!
	_lives = SpecConfig.START_LIVES             # Authentic 3 starting lives!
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
	_menu.update_menu("NONE", _fighter_idx, _god_mode, _music.muted, 0.0, _diff_name())
	_player_bullets.clear_all()
	_fx_pool.clear_all()
	_special_fx.clear_all()
	_load_stage(0)
	_sync_shadow()
	_sync_wingmen()

func _start_boss_for_stage(st: Dictionary) -> void:
	var hp_mult: float = SpecConfig.DIFF_BOSS_HP_MULT[_diff_idx] * (1.35 if _loop_num > 1 else 1.0)
	var bomb_diff_mult: float = SpecConfig.DIFF_BOMB_DMG_MULT[_diff_idx] * (0.90 if _loop_num > 1 else 1.0)
	var rest_m: float = SpecConfig.DIFF_REST_MULT[_diff_idx] * (0.75 if _loop_num > 1 else 1.0)
	var scaled_hp: int = maxi(80, int(roundf(float(st["boss_hp"]) * hp_mult)))
	var scaled_turret: int = maxi(16, int(roundf(float(st.get("turret_hp", 32)) * hp_mult)))
	var cfg := {
		"form2_ratio": float(st.get("form2_ratio", 0.55)),
		"turret_hp": scaled_turret,
		"bomb_mult": float(st.get("bomb_mult", 0.90)) * bomb_diff_mult,
		"bomb_cap_pct": float(st.get("bomb_cap_pct", 0.45)),
		"rest_mult": rest_m,
	}
	_boss.start_stage_boss(_boss_tex_map[str(st["boss_key"])], scaled_hp, int(st["pattern_style"]), cfg)

func _setup_bench_gl() -> void:
	# Peak Stage 1-8 Form 2 danmaku scene for real OpenGL draw-call & batching verification!
	var dt: float = 1.0 / 60.0
	_diff_idx = 1
	_god_mode = true
	_show_perf = true
	_set_fighter("SHINDEN")
	restart_game()
	_load_stage(7)
	_mission_t = 0.0
	_power_level = 4
	_combo_count = 15
	_combo_t = 2.0
	_sync_wingmen()
	var st: Dictionary = _stages[7]
	_start_boss_for_stage(st)
	_boss_spawned = true
	for _i in range(155):
		_step_simulation(dt, false, false)
	_boss.apply_true_damage(_boss.max_hp, _on_boss_event)
	for _i in range(210):
		_step_simulation(dt, false, false)
	for _i in range(6):
		_step_simulation(dt, false, true)
	_pickup_mgr.spawn_gold_bar(Vector2(66.0, 186.0), 0.0)
	_pickup_mgr.spawn_popup(Vector2(112.0, 150.0), "10 ACE!", Color(1.0, 0.94, 0.36))
	_push_hud(dt)

func _setup_capture() -> void:
	var dt: float = 1.0 / 60.0
	if _capture_tag == "title" or _capture_tag == "iphone16_title":
		_god_mode = true
		_enter_title()
		for _i in range(45):
			_scroll_menu_bg(dt)
		_menu.update_menu("TITLE", _fighter_idx, _god_mode, _music.muted, 0.25, _diff_name())
		return
	if _capture_tag == "select" or _capture_tag == "iphone16_select":
		_god_mode = true
		_set_fighter_idx(5) # Highlight J7W1 Shinden to showcase new fighter & maxed bars!
		_enter_select()
		for _i in range(30):
			_scroll_menu_bg(dt)
		_menu.update_menu("SELECT", _fighter_idx, _god_mode, _music.muted, 0.15, _diff_name())
		return
	if _capture_tag == "iphone16" or _capture_tag == "android":
		_touch_ui_enabled = true
		_set_fighter("P-51")
		restart_game()
		_load_stage(0)
		_mission_t = 0.0
		_score = 128400
		_power_level = 3
		_bombs = 3
		_combo_count = 14
		_combo_t = 5.0
		_invuln_t = 99.0
		_show_perf = true
		_perf_fps_cached = 120 if _capture_tag == "iphone16" else 90
		_perf_dc_cached = 24
		var st_m: Dictionary = _stages[0]
		var bg_o: Texture2D = _bg_textures[str(st_m["act2_backdrop"])]
		_bg_a.texture = bg_o; _bg_b.texture = bg_o; _bg_c.texture = bg_o
		_cloud_a.modulate = Color(1.0, 1.0, 1.0, 0.50)
		_cloud_b.modulate = Color(1.0, 1.0, 1.0, 0.50)
		_cloud_c.modulate = Color(1.0, 1.0, 1.0, 0.50)
		_start_boss_for_stage(st_m)
		_boss_spawned = true
		for _i in range(150):
			_step_simulation(dt, false, false)
		_pickup_mgr.spawn_power_p(Vector2(58.0, 178.0), 0.1)
		_pickup_mgr.spawn_gold_bar(Vector2(168.0, 194.0), 0.0)
		_charge_t = float(_get_fighter()["charge_dur"])
		for _i in range(32):
			_step_simulation(dt, false, true)
		_push_hud(dt)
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

	if _capture_tag == "items":
		# Showcase redesigned winged P, winged B, 3D Gold Bar, sculpted HUD bomb icons, & LV.0->LV.1!
		_set_fighter("P-51")
		restart_game()
		_mission_t = 0.0
		_power_level = 2
		_bombs = 4
		_pickup_mgr.spawn_power_p(Vector2(68.0, 146.0), 0.1)
		_pickup_mgr.spawn_bomb_b(Vector2(156.0, 146.0))
		_pickup_mgr.spawn_gold_bar(Vector2(94.0, 192.0), 0.0)
		_pickup_mgr.spawn_gold_bar(Vector2(130.0, 192.0), 0.45)
		_pickup_mgr.spawn_popup(Vector2(112.0, 224.0), "POWER UP", Color(1.0, 0.92, 0.36))
		_enemy_mgr.spawn(EnemyManagerScript.Kind.FIGHTER, Vector2(64.0, 88.0), "P")
		_enemy_mgr.spawn(EnemyManagerScript.Kind.FIGHTER, Vector2(160.0, 88.0), "")
		for _i in range(6):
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
		_bg_a.texture = bg2; _bg_b.texture = bg2; _bg_c.texture = bg2
		var ca2: float = float(st["act2_cloud_alpha"])
		_cloud_a.modulate = Color(1.0, 1.0, 1.0, ca2)
		_cloud_b.modulate = Color(1.0, 1.0, 1.0, ca2)
		_cloud_c.modulate = Color(1.0, 1.0, 1.0, ca2)
	if idx == 0:
		_combo_count = 12
		_combo_t = 5.0
		_show_perf = true
		_perf_fps_cached = 60
		_perf_dc_cached = 22
	_start_boss_for_stage(st)
	_boss_spawned = true
	for _i in range(150):
		_step_simulation(dt, false, false)
	# Odd stages (1-1, 1-3, 1-5, 1-7) show Form 1 iconic boss; Even stages (1-2, 1-4, 1-6, 1-8) show Form 2 Mecha + Dense Danmaku!
	if (idx % 2) == 1:
		_boss.apply_true_damage(_boss.max_hp, _on_boss_event)
		for _i in range(120):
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

func _set_cloud2_alpha(ca: float) -> void:
	if _cloud2_a == null:
		return
	var a2: float = ca * 0.42
	_cloud2_a.modulate = Color(0.92, 0.96, 1.0, a2)
	_cloud2_b.modulate = Color(0.92, 0.96, 1.0, a2)
	_cloud2_c.modulate = Color(0.92, 0.96, 1.0, a2)

func _scroll_menu_bg(delta: float) -> void:
	_scroll_y = fmod(_scroll_y + 42.0 * delta, float(SpecConfig.VIEWPORT_H))
	_cloud_y = fmod(_cloud_y + 68.0 * delta, float(SpecConfig.VIEWPORT_H))
	_cloud2_y = fmod(_cloud2_y + 112.0 * delta, float(SpecConfig.VIEWPORT_H))
	_sync_bg_tiles()

func _clear_touch_state() -> void:
	_touch_active = false
	_touch_drag_id = -1
	_touch_delta = Vector2.ZERO
	_touch_charge_release_queued = false

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_clear_touch_state()
		if _game_state == "PLAYING":
			_paused = not _paused
			_play_sfx("pickup")
		elif _game_state == "SELECT":
			_play_sfx("pickup")
			_enter_title()
		elif _game_state == "GAME_OVER" or _game_state == "VICTORY":
			_play_sfx("pickup")
			_enter_select()
		elif _game_state == "TITLE":
			if _back_exit_t > 0.0:
				get_tree().quit(0)
			else:
				_back_exit_t = 2.0
				_play_sfx("pickup")
	elif what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_clear_touch_state()
		_prev_keys.clear()
		if _game_state == "PLAYING" and not _paused and _capture_tag == "" and not _bench_gl_mode:
			_paused = true

func _unhandled_input(event: InputEvent) -> void:
	if _verify_all_mode or _capture_tag != "" or _bench_gl_mode:
		return
	var inv_xform: Transform2D = get_canvas_transform().affine_inverse()
	if event is InputEventScreenTouch:
		_touch_ui_enabled = true
		var te: InputEventScreenTouch = event
		var vp_pos: Vector2 = inv_xform * te.position
		if te.pressed:
			if _game_state == "TITLE":
				if _menu.title_god_rect.has_point(vp_pos):
					_god_mode = not _god_mode
					_play_sfx("pickup")
				elif _menu.title_diff_rect.has_point(vp_pos):
					_diff_idx = (_diff_idx + 1) % SpecConfig.DIFF_NAMES.size()
					_play_sfx("pickup")
				elif _menu.title_bgm_rect.has_point(vp_pos):
					_music.toggle_mute()
				elif _menu.title_lang_rect.has_point(vp_pos):
					I18n.toggle_lang()
					_play_sfx("pickup")
				else:
					_play_sfx("pickup")
					_enter_select()
				return
			if _game_state == "SELECT":
				if _menu.select_lang_rect.has_point(vp_pos):
					I18n.toggle_lang()
					_play_sfx("pickup")
				elif _menu.select_god_rect.has_point(vp_pos):
					_god_mode = not _god_mode
					_play_sfx("pickup")
				elif _menu.select_diff_rect.has_point(vp_pos):
					_diff_idx = (_diff_idx + 1) % SpecConfig.DIFF_NAMES.size()
					_play_sfx("pickup")
				elif _menu.select_launch_rect.size.x > 0.0 and _menu.select_launch_rect.has_point(vp_pos):
					_play_sfx("pickup")
					_start_campaign_from_select()
				elif _menu.select_roster_rect.has_point(vp_pos):
					var local_x: float = vp_pos.x - _play_origin.x
					var picked: int = clampi(int((local_x - 2.0) / 36.5), 0, _fighters.size() - 1)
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
			if _game_state == "CONTINUE":
				_play_sfx("pickup")
				_use_continue()
				return
			if _game_state == "VICTORY":
				if _loop_num == 1 and _hud.btn_loop2_rect.has_point(vp_pos):
					_loop_num = 2
					_load_stage(0)
				else:
					_enter_select()
				return
			if _game_state == "GAME_OVER":
				_enter_select()
				return
			if _game_state == "PLAYING":
				if _hud.btn_pause_rect.size.x > 0.0 and _hud.btn_pause_rect.has_point(vp_pos):
					_paused = not _paused
					_play_sfx("pickup")
					return
				if _paused:
					if _hud.btn_pause_lang_rect.has_point(vp_pos):
						I18n.toggle_lang()
						_play_sfx("pickup")
						return
					if _hud.btn_pause_menu_rect.has_point(vp_pos):
						_paused = false
						_clear_touch_state()
						_play_sfx("pickup")
						_enter_select()
						return
					_paused = false
					_play_sfx("pickup")
					return
				if _hud.btn_mute_rect.size.x > 0.0 and _hud.btn_mute_rect.has_point(vp_pos):
					_music.toggle_mute()
					return
				if _hud.btn_god_rect.has_point(vp_pos):
					_god_mode = not _god_mode
					_play_sfx("pickup")
				elif _hud.btn_bomb_rect.has_point(vp_pos):
					trigger_bomb()
				elif _hud.btn_chg_rect.has_point(vp_pos):
					if _power_level > 0 and _charge_t >= float(_get_fighter()["charge_dur"]):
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
		if de.index == _touch_drag_id and _game_state == "PLAYING" and not _paused:
			_touch_delta += inv_xform.basis_xform(de.relative)

func _process(delta: float) -> void:
	if _verify_all_mode:
		return
	if _bench_gl_mode:
		if _capture_frames == 0:
			_bench_t0_usec = Time.get_ticks_usec()
		_capture_frames += 1
		_step_simulation(1.0 / 60.0, false, true)
		if _capture_frames >= 30:
			var elapsed_s: float = maxf(0.001, float(Time.get_ticks_usec() - _bench_t0_usec) / 1000000.0)
			var meas_fps: float = float(_capture_frames) / elapsed_s
			var dc: int = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
			var prims: int = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
			var objs: int = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME)
			var eb: int = _enemy_bullets.get_active_count()
			var pb: int = _player_bullets.get_active_count()
			var ok_gl: bool = (dc <= 48 and eb >= 150)
			print("[BENCH_GL] draw_calls=", dc, " primitives=", prims, " objects=", objs,
				" active_enemy=", eb, " active_player=", pb, " avg_fps=", snappedf(meas_fps, 0.1),
				" eng_fps=", Engine.get_frames_per_second(), " PASS=", ok_gl)
			get_tree().quit(0 if ok_gl else 1)
		return
	if _capture_tag != "":
		_capture_frames += 1
		if _capture_frames == 3:
			_save_capture()
		return

	var dt: float = minf(delta, 0.05)
	_music.step(dt)

	# Global toggles available everywhere: M = Mute BGM, G = Toggle God Mode, L = Language (中/EN), F3 = Live FPS/DC HUD
	if _just_pressed(KEY_M):
		_music.toggle_mute()
	if _just_pressed(KEY_G):
		_god_mode = not _god_mode
		_play_sfx("pickup")
	if _just_pressed(KEY_L):
		I18n.toggle_lang()
		_play_sfx("pickup")
	if _just_pressed(KEY_F3):
		_show_perf = not _show_perf

	if _game_state == "TITLE":
		if _back_exit_t > 0.0:
			_back_exit_t = maxf(0.0, _back_exit_t - dt)
		_scroll_menu_bg(dt)
		if _just_pressed(KEY_D):
			_diff_idx = (_diff_idx + 1) % SpecConfig.DIFF_NAMES.size()
			_play_sfx("pickup")
		_menu.update_menu("TITLE", _fighter_idx, _god_mode, _music.muted, dt, _diff_name(), _back_exit_t > 0.0)
		if _just_pressed(KEY_SPACE) or _just_pressed(KEY_ENTER) or _just_pressed(KEY_Z):
			_play_sfx("pickup")
			_enter_select()
		return

	if _game_state == "SELECT":
		_scroll_menu_bg(dt)
		if _just_pressed(KEY_LEFT):
			_set_fighter_idx(_fighter_idx - 1)
			_play_sfx("shot")
		elif _just_pressed(KEY_RIGHT):
			_set_fighter_idx(_fighter_idx + 1)
			_play_sfx("shot")
		elif _just_pressed(KEY_D):
			_diff_idx = (_diff_idx + 1) % SpecConfig.DIFF_NAMES.size()
			_play_sfx("pickup")
		elif _just_pressed(KEY_ESCAPE):
			_enter_title()
			return
		elif _just_pressed(KEY_SPACE) or _just_pressed(KEY_ENTER) or _just_pressed(KEY_Z):
			_play_sfx("pickup")
			_start_campaign_from_select()
			return
		_menu.update_menu("SELECT", _fighter_idx, _god_mode, _music.muted, dt, _diff_name())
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

	if _game_state == "CONTINUE":
		_continue_t -= dt
		if _just_pressed(KEY_SPACE) or _just_pressed(KEY_ENTER) or _just_pressed(KEY_Z):
			_use_continue()
			return
		if _continue_t <= 0.0:
			_game_state = "GAME_OVER"
			_banner_text = I18n.t("GAME_OVER")
			_banner_sub = I18n.t("GAME_OVER_SUB")
			_banner_t = 99.0
		_push_hud(dt)
		return

	if _game_state == "VICTORY" and _loop_num == 1 and (_just_pressed(KEY_SPACE) or _just_pressed(KEY_ENTER)):
		_loop_num = 2
		_load_stage(0)
		return

	if _just_pressed(KEY_R) and (_game_state == "GAME_OVER" or _game_state == "VICTORY"):
		_enter_select()
		return

	if _just_pressed(KEY_P) and _game_state == "PLAYING":
		_paused = not _paused
		_play_sfx("pickup")
	if _paused and _game_state == "PLAYING":
		_push_hud(dt)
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
	# Authentic 5-tier scaling: LV.0 = base twin vulcan only; LV.1..LV.4 progressively widen/intensify!
	_player_bullets.spawn(p + Vector2(-5.0, -14.0), v_up, vkind, 1)
	_player_bullets.spawn(p + Vector2(5.0, -14.0), v_up, vkind, 1)
	if _power_level <= 0:
		return
	match pat:
		"spread_fan", "wide_fan":
			var ang_step: float = 0.14 if pat == "wide_fan" else 0.10
			if _power_level >= 1:
				_player_bullets.spawn(p + Vector2(0.0, -16.0), v_up, vkind, 1)
			if _power_level >= 2:
				_player_bullets.spawn(p + Vector2(-10.0, -10.0), v_up.rotated(-ang_step), vkind, 1)
				_player_bullets.spawn(p + Vector2(10.0, -10.0), v_up.rotated(ang_step), vkind, 1)
			if _power_level >= 4:
				_player_bullets.spawn(p + Vector2(-14.0, -6.0), v_up.rotated(-ang_step * 1.7), vkind, 1)
				_player_bullets.spawn(p + Vector2(14.0, -6.0), v_up.rotated(ang_step * 1.7), vkind, 1)
		"heavy_pierce":
			if _power_level >= 1:
				_player_bullets.spawn(p + Vector2(0.0, -17.0), v_up * 1.06, vkind, 1 if _power_level < 3 else 2)
			if _power_level >= 3:
				_player_bullets.spawn(p + Vector2(-12.0, -9.0), v_up, vkind, 1)
				_player_bullets.spawn(p + Vector2(12.0, -9.0), v_up, vkind, 1)
		_:
			if _power_level >= 2:
				_player_bullets.spawn(p + Vector2(-12.0, -10.0), v_up.rotated(-0.04), vkind, 1)
				_player_bullets.spawn(p + Vector2(12.0, -10.0), v_up.rotated(0.04), vkind, 1)
			if _power_level >= 3:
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
	var c_spd: float = SpecConfig.CLOUD_SCROLL_SPEED if not _boss.is_active() else 42.0
	_cloud_y = fmod(_cloud_y + c_spd * delta, float(SpecConfig.VIEWPORT_H))
	_cloud2_y = fmod(_cloud2_y + c_spd * 1.65 * delta, float(SpecConfig.VIEWPORT_H))
	_sync_bg_tiles()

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
				if _continues_used == 0 and _loop_num > 1:
					_banner_text = I18n.t("ALL_CLEAR_1CC")
				elif _loop_num == 1:
					_banner_text = ("一币 " if (_continues_used == 0 and I18n.is_zh()) else ("1CC " if _continues_used == 0 else "")) + I18n.t("LOOP1_CLEAR")
				else:
					_banner_text = I18n.t("ALL_CLEAR")
				_banner_sub = ("空格:二周目  R:选机" if I18n.is_zh() else "SPACE:LOOP 2  R:SELECT") if _loop_num == 1 else I18n.t("GAME_OVER_SUB")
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

		_bank_val = move_toward(_bank_val, move.x * 2.0, SpecConfig.BANK_RATE * delta)
		var frame_idx: int = clampi(int(round(_bank_val)) + 2, 0, 4)
		_player.frame = frame_idx
		_shadow.frame = frame_idx
		if _player_glow != null and _player_glow.visible:
			_player_glow.frame = frame_idx
			var jet_pulse: float = 0.68 + 0.32 * sin(_wingman_anim_t * 32.0)
			_player_glow.modulate = Color(1.0, 1.0, 1.0, jet_pulse)
		_invuln_t = maxf(0.0, _invuln_t - delta)
		_player.modulate.a = 0.45 if (not _god_mode and _invuln_t > 0.0 and _invuln_t < 10.0 and (int(_invuln_t * 20.0) & 1) == 0) else 1.0
		_hitbox_dot.visible = Input.is_key_pressed(KEY_SHIFT) or (_capture_tag != "" and _capture_tag != "title" and _capture_tag != "select")
		_sync_shadow()

		# Psikyo Rank gently climbs while surviving with high power!
		_rank = minf(1.0, _rank + (0.004 + float(_power_level) * 0.002) * delta)

		# Authentic striker.mp4 00:40 rule: Charge Attack requires at least 1 wingman (_power_level > 0)!
		var req_charge: float = float(f["charge_dur"])
		if _power_level > 0:
			if firing:
				_charge_t = minf(req_charge, _charge_t + delta)
			elif _was_holding_fire and _charge_t >= req_charge:
				_release_charge_attack()
				_charge_t = 0.0
			else:
				_charge_t = maxf(0.0, _charge_t - delta * 2.5)
		else:
			_charge_t = 0.0
		_was_holding_fire = firing
		_special_fx.set_charge_visual(clampf(_charge_t / maxf(0.1, req_charge), 0.0, 1.0) if _power_level > 0 else 0.0, _player.position)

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
	if _combo_t > 0.0:
		_combo_t = maxf(0.0, _combo_t - delta)
		if _combo_t <= 0.0:
			_combo_count = 0
	_wingman_anim_t += delta
	_sync_wingmen()

	# Smooth Difficulty x Stage-Escalation x Rank speed & cadence scaling (calibrated to striker.mp4/striker2.mp4!)
	var stage_spd_scale: float = 0.90 + float(_stage_idx) * 0.04
	var eff_rank: float = maxf(_rank, 0.45) if _loop_num > 1 else _rank
	var rank_spd_scale: float = (0.95 + eff_rank * 0.10) if _diff_idx == 0 else ((0.94 + eff_rank * 0.20) if _diff_idx == 1 else (0.96 + eff_rank * 0.24))
	var spd_mult: float = SpecConfig.DIFF_SPEED_MULT[_diff_idx] * stage_spd_scale * rank_spd_scale * (1.20 if _loop_num > 1 else 1.0)
	var rank_cd_scale: float = 1.0
	if _boss.state == BossControllerScript.State.FORM_2:
		if _diff_idx == 1: rank_cd_scale = 1.0 - eff_rank * 0.10
		elif _diff_idx == 2: rank_cd_scale = 1.0 - eff_rank * 0.15
	var fire_cd_mult: float = SpecConfig.DIFF_FIRE_CD_MULT[_diff_idx] * rank_cd_scale * (0.88 if _loop_num > 1 else 1.0)
	var boss_wpn_mult: float = SpecConfig.BOMB_WEAPON_DMG_MULT if _special_fx.bomb_active else 1.0
	var homing_tgt: Dictionary = _get_nearest_combat_target(_player.position)
	_player_bullets.step(delta, bool(homing_tgt["found"]), homing_tgt["pos"])
	_enemy_mgr.step(delta, _player.position, _player_bullets, _on_enemy_killed, _on_enemy_body_bump, spd_mult, _loop_num > 1, fire_cd_mult)
	_boss.step(delta, _player.position, _player_bullets, _on_boss_event, spd_mult, fire_cd_mult, boss_wpn_mult)
	# Cinematic Boss Low-HP Battle Damage Sparks & Smoke (0 extra draw calls — reuses existing pools!)
	if _boss.is_active() and _boss.get_hp_ratio() < 0.48:
		_boss_dmg_fx_cd -= delta
		if _boss_dmg_fx_cd <= 0.0:
			_boss_dmg_fx_cd = 0.24 if _boss.get_hp_ratio() < 0.25 else 0.42
			var ox: float = sin(_stage_t * 17.3) * 34.0
			var oy: float = cos(_stage_t * 13.7) * 16.0
			_fx_pool.spawn_spark(_boss.pos + Vector2(ox, oy))
			if _boss.get_hp_ratio() < 0.28:
				_special_fx.spawn_smoke_burst(_boss.pos + Vector2(-ox * 0.7, oy * 0.6), 0.72)
	_pickup_mgr.step(delta, _player.position, _on_pickup_collected)
	_special_fx.step(delta, _player.position, _enemy_bullets, _fx_pool, _on_special_damage_tick)
	_enemy_bullets.step(delta)
	_fx_pool.step(delta)
	_world.position = _play_origin + _fx_pool.get_shake_offset()

	if _game_state == "PLAYING" and not _god_mode and _invuln_t <= 0.0:
		if _enemy_bullets.check_point_hit(_player.position, float(SpecConfig.PLAYER_HITBOX_PX) * 0.5):
			_on_player_killed()

	if not _extra_life_awarded and _score >= SpecConfig.EXTRA_LIFE_SCORE:
		_extra_life_awarded = true
		_lives = mini(SpecConfig.MAX_LIVES, _lives + 1)
		_play_sfx("pickup")
		_pickup_mgr.spawn_popup(_player.position + Vector2(0.0, -14.0), "1UP!", Color(0.4, 1.0, 0.5))
	elif not _extra_life_awarded_2 and _score >= SpecConfig.EXTRA_LIFE_SCORE_2:
		_extra_life_awarded_2 = true
		_lives = mini(SpecConfig.MAX_LIVES, _lives + 1)
		_play_sfx("pickup")
		_pickup_mgr.spawn_popup(_player.position + Vector2(0.0, -14.0), "1UP!", Color(0.4, 1.0, 0.5))

	_push_hud(delta)

func _step_stage_events(delta: float) -> void:
	_stage_t += delta
	var st: Dictionary = _stages[_stage_idx]
	# Multi-act terrain progression (e.g., 1-1 Coastal Bay -> Cloud Ocean; 1-4 Ruined City -> Desert!)
	var act2_t: float = float(st.get("act2_t", -1.0))
	if act2_t > 0.0 and not _act2_switched and _stage_t >= act2_t:
		_act2_switched = true
		var bg2: Texture2D = _bg_textures[str(st["act2_backdrop"])]
		_bg_a.texture = bg2; _bg_b.texture = bg2; _bg_c.texture = bg2
		var ca2: float = float(st["act2_cloud_alpha"])
		_cloud_a.modulate = Color(1.0, 1.0, 1.0, ca2)
		_cloud_b.modulate = Color(1.0, 1.0, 1.0, ca2)
		_cloud_c.modulate = Color(1.0, 1.0, 1.0, ca2)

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

	# Authentic striker.mp4 03:50 Red Supply Carrier: when power < 2, dispatch crimson P-dropping fighter!
	if _power_level < 2:
		_low_power_supply_cd -= delta
		if _low_power_supply_cd <= 0.0:
			_low_power_supply_cd = SpecConfig.RED_SUPPLY_INTERVAL
			var sx: float = 52.0 if (int(_stage_t) & 1) == 0 else 172.0
			_enemy_mgr.spawn(EnemyManagerScript.Kind.FIGHTER, Vector2(sx, -16.0), "P")
	else:
		_low_power_supply_cd = SpecConfig.RED_SUPPLY_INTERVAL

	var events: Array = st["events"]
	while _event_idx < events.size() and _stage_t >= float(events[_event_idx]["t"]):
		var spawns: Array = events[_event_idx]["spawns"]
		for s in spawns:
			_enemy_mgr.spawn_by_name(str(s["k"]), Vector2(float(s["x"]), float(s["y"])), str(s.get("d", "")))
		_event_idx += 1

	if not _warning_shown and _stage_t >= float(st["warning_t"]):
		_warning_shown = true
		_banner_text = I18n.t("WARNING")
		_banner_sub = I18n.stage_field(st, "boss_name")
		_banner_t = 2.0
		_play_sfx("warning")
		_music.play_track(str(st.get("boss_bgm", "boss")), 0.35)

	if not _boss_spawned and _stage_t >= float(st["boss_t"]):
		_boss_spawned = true
		_start_boss_for_stage(st)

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
	_boss.apply_bomb_damage(dmg, _on_boss_event, _special_fx.bomb_instance_id, _special_fx.bomb_type == "shinden_katana")

func _on_boss_event(ev: String, pts: int, p: Vector2) -> void:
	_score += pts
	var st: Dictionary = _stages[_stage_idx]
	if ev == "turret_destroyed":
		_pickup_mgr.spawn_popup(p, "2000", Color(1.0, 0.85, 0.30))
		_play_sfx("exp_large")
	elif ev == "transformed":
		_banner_text = I18n.stage_field(st, "boss_form2_name")
		_banner_sub = I18n.t("BOSS_TRANSFORM")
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
			_bg_a.texture = bg_re; _bg_b.texture = bg_re; _bg_c.texture = bg_re
	elif ev == "dying":
		_play_sfx("exp_large")
	elif ev == "defeated":
		_stages_cleared += 1
		_game_state = "STAGE_RESULT"
		_result_t = 0.0
		var spawned: int = maxi(1, _enemy_mgr.stage_spawned)
		var shoot_pct: int = clampi(int(roundf(float(_enemy_mgr.stage_kills) / float(spawned) * 100.0)), 0, 100)
		var medal: String = "GOLD MEDAL" if shoot_pct >= 80 else ("SILVER MEDAL" if shoot_pct >= 50 else "BRONZE MEDAL")
		var medal_pts: int = 10000 if shoot_pct >= 80 else (5000 if shoot_pct >= 50 else 2000)
		var no_miss_pts: int = 15000 if _stage_no_miss else 0
		var stage_bonus: int = _stage_gold_count * 2000 + shoot_pct * 150 + medal_pts + no_miss_pts
		_score += stage_bonus
		_result_data = {
			"stage": "%d-%d" % [_loop_num, _stage_idx + 1],
			"time": int(_stage_t),
			"gold": _stage_gold_count,
			"shoot_pct": shoot_pct,
			"max_combo": _stage_max_combo,
			"no_miss": _stage_no_miss,
			"bonus": stage_bonus,
			"medal": medal,
		}
		_music.play_track("clear", 0.25)

func _use_continue() -> void:
	_continues_used += 1
	_score = 0
	_extra_life_awarded = false
	_extra_life_awarded_2 = false
	_lives = SpecConfig.START_LIVES
	_bombs = SpecConfig.START_BOMBS
	_power_level = SpecConfig.START_POWER_LEVEL
	_rank = maxf(0.0, _rank - 0.5)
	_game_state = "PLAYING"
	_player.visible = true
	_shadow.visible = true
	_player.position = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, 266.0)
	_invuln_t = 2.5
	_enemy_bullets.clear_all()
	_banner_text = ""
	_banner_sub = ""
	_banner_t = 0.0
	_sync_wingmen()

func _on_player_killed() -> void:
	var crash_pos: Vector2 = _player.position
	_fx_pool.spawn_large(crash_pos, 4.0)
	_play_sfx("exp_large")
	_lives -= 1
	_stage_no_miss = false
	_combo_count = 0
	_combo_t = 0.0
	_enemy_bullets.clear_all()
	# Authentic Strikers 1945 death penalty: power drops to LV.0 + scatter up to 2 recoverable P items + lower Rank!
	var dropped_p: int = mini(2, _power_level)
	_power_level = SpecConfig.START_POWER_LEVEL
	_charge_t = 0.0
	_charge_mode = ""
	_charge_mode_t = 0.0
	_rank = maxf(0.0, _rank - 0.35)
	for pi in range(dropped_p):
		var vx: float = -36.0 if pi == 0 else 36.0
		_pickup_mgr.spawn_power_p(crash_pos + Vector2(vx * 0.25, -8.0), vx)
	_sync_wingmen()
	if _lives <= 0:
		_game_state = "CONTINUE"
		_continue_t = 9.9
		_player.visible = false
		_shadow.visible = false
	else:
		_player.position = Vector2(float(SpecConfig.VIEWPORT_W) * 0.5, 266.0)
		_invuln_t = 2.2
		_bombs = maxi(_bombs, SpecConfig.START_BOMBS)

func _sync_shadow() -> void:
	_shadow.position = _player.position + SpecConfig.SHADOW_OFFSET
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
						wsp.position = _wingman_lock_positions[i]
				"p51_shield":
					var a_s: float = _wingman_anim_t * 14.0 + float(i) * PI * 0.5
					wsp.position = _special_fx.shield_pos + Vector2(cos(a_s) * 19.0, sin(a_s) * 19.0)
				"spit_fork":
					var crest: Array[Vector2] = [Vector2(-18.0, -24.0), Vector2(-6.0, -32.0), Vector2(6.0, -32.0), Vector2(18.0, -24.0)]
					wsp.position = _player.position + crest[i]
				"bf109_orbit":
					var a_o: float = _wingman_anim_t * 10.5 + float(i) * PI * 0.5
					wsp.position = _player.position + Vector2(cos(a_o) * 28.0, sin(a_o) * 18.0 - 16.0)
				"zero_rush":
					var rush_x: Array[float] = [-24.0, -8.0, 8.0, 24.0]
					var rush_y: float = clampf(_player.position.y - 96.0, 74.0, 220.0)
					wsp.position = Vector2(_player.position.x + rush_x[i], rush_y + absf(rush_x[i]) * 0.35)
				"shinden_sweep":
					var sw: float = 0.55 + 0.45 * absf(sin(_charge_mode_t * 5.0))
					var sx: Array[float] = [-34.0, 34.0, -64.0, 64.0]
					var sy: Array[float] = [-16.0, -16.0, -6.0, -6.0]
					wsp.position = Vector2(clampf(_player.position.x + sx[i] * sw, 14.0, 210.0), _player.position.y + sy[i])
		else:
			wsp.position = _player.position + offsets[i] + Vector2(0.0, bob)

func _push_hud(delta: float) -> void:
	if _show_perf:
		_perf_sample_t += delta
		if _perf_sample_t >= 0.25:
			_perf_sample_t = 0.0
			_perf_fps_cached = int(Engine.get_frames_per_second())
			_perf_dc_cached = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	var req_charge: float = float(_get_fighter()["charge_dur"])
	_hud.update_state({
		"score": _score,
		"lives": _lives,
		"bombs": _bombs,
		"power": _power_level,
		"stage": "%d-%d" % [_loop_num, _stage_idx + 1],
		"fighter": _fighter_id,
		"muted": _music.muted if _music != null else false,
		"god_mode": _god_mode,
		"paused": _paused,
		"charge": clampf(_charge_t / maxf(0.1, req_charge), 0.0, 1.0) if _power_level > 0 else 0.0,
		"boss_active": _boss.is_active(),
		"boss_hp": _boss.get_hp_ratio(),
		"boss_form2": _boss.state == BossControllerScript.State.FORM_2,
		"banner": _banner_text,
		"banner_sub": _banner_sub,
		"result_active": _game_state == "STAGE_RESULT",
		"result_data": _result_data,
		"mission_active": _mission_t > 0.0 and _game_state == "PLAYING",
		"mission_data": _mission_data,
		"continue_active": _game_state == "CONTINUE",
		"continue_sec": maxi(0, int(ceilf(_continue_t))),
		"victory_loop1": _game_state == "VICTORY" and _loop_num == 1,
		"touch_controls": _touch_ui_enabled,
		"combo": _combo_count,
		"show_perf": _show_perf,
		"perf_fps": _perf_fps_cached,
		"perf_dc": _perf_dc_cached,
	}, delta)

func _on_enemy_killed(pts: int, pos: Vector2) -> void:
	_combo_count += 1
	_combo_t = SpecConfig.COMBO_WINDOW_SEC
	if _combo_count > _stage_max_combo:
		_stage_max_combo = _combo_count
	var mult: float = 1.0 + minf(1.0, float(_combo_count / 5) * 0.20)
	_score += int(roundf(float(pts) * mult))
	if _combo_count == 5:
		_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), "5 连击!" if I18n.is_zh() else "5 HIT!", Color(1.0, 0.90, 0.34))
	elif _combo_count == 10:
		_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), I18n.t("POP_COMBO_10"), Color(0.42, 0.96, 1.0))
	elif _combo_count == 20:
		_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), I18n.t("POP_COMBO_20"), Color(1.0, 0.96, 0.56))
	elif _combo_count == 35:
		_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), "无双 35连击!" if I18n.is_zh() else "35 LEGEND!", Color(1.0, 0.56, 0.24))
	_play_sfx("exp_small")

func _on_enemy_body_bump(_pos: Vector2) -> void:
	if _god_mode or _body_bump_cd > 0.0:
		return
	_body_bump_cd = 1.0
	if _power_level > 0:
		_power_level -= 1
		_rank = maxf(0.0, _rank - 0.12)
		_sync_wingmen()
	_fx_pool.spawn_spark(_player.position)

func _on_pickup_collected(kind: int, gold_pts: int, pos: Vector2) -> void:
	_play_sfx("pickup")
	match kind:
		PickupManagerScript.Kind.POWER_P:
			if _power_level < SpecConfig.MAX_POWER_LEVEL:
				_power_level += 1
				_sync_wingmen()
				var lbl: String = I18n.t("POP_POWER_UP")
				if _power_level == SpecConfig.MAX_POWER_LEVEL:
					lbl = "满级火力!" if I18n.is_zh() else "MAX POWER"
				_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), lbl, Color(1.0, 0.92, 0.36))
			else:
				_score += SpecConfig.MAX_POWER_BONUS
				_pickup_mgr.power_max_4000_hits += 1
				_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), "4000", Color(1.0, 0.85, 0.25))
		PickupManagerScript.Kind.GOLD_BAR:
			_score += gold_pts
			_stage_gold_count += 1
		PickupManagerScript.Kind.BOMB_B:
			if _bombs < SpecConfig.MAX_BOMBS:
				_bombs += 1
				_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), "BOMB+", Color(0.45, 0.92, 1.0))
			else:
				_score += SpecConfig.MAX_BOMB_BONUS
				_pickup_mgr.bomb_max_10000_hits += 1
				_pickup_mgr.spawn_popup(pos + Vector2(0.0, -10.0), "10000", Color(1.0, 0.96, 0.42))

func _save_capture() -> void:
	var lang_suf: String = "_zh" if ("--lang=zh" in OS.get_cmdline_user_args()) else ""
	var out_abs := ProjectSettings.globalize_path("res://reference/compare/v3_" + _capture_tag + lang_suf + "_godot_raw.png")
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

	# 5. Core Psikyo Rules (LV.0 start, charge locked at LV.0, red supply spawn, non-lethal bump, death scatter,
	#    P-51 shield, Gold 2000, MAX P +4000, MAX B +10000, 600k 1UP Extend, Continue score reset!)
	restart_game(); _set_fighter("P-51")
	var start_lv0_ok: bool = (_power_level == 0 and _bombs == 2 and _lives == 3)
	for _i in range(40): _step_simulation(dt, false, true)
	var charge_locked_lv0_ok: bool = (_charge_t == 0.0) # Cannot charge without wingmen!
	# Verify red supply carrier spawns automatically when power < 2!
	var red0: int = _enemy_mgr.red_supply_spawned
	for _i in range(420): _step_simulation(dt, true, false)
	var red_supply_ok: bool = (_enemy_mgr.red_supply_spawned > red0)

	restart_game(); _set_fighter("P-51")
	_invuln_t = 0.0; _power_level = 2; _sync_wingmen()
	var lb: int = _lives
	_on_enemy_body_bump(_player.position)
	var r1_ok: bool = (_power_level == 1 and _lives == lb)
	_enemy_bullets.spawn(_player.position, Vector2.ZERO, BulletPoolScript.Kind.ENEMY_ORB)
	_step_simulation(dt, false, false)
	# Death drops power to 0 & scatters P!
	r1_ok = r1_ok and (_lives == lb - 1 and _power_level == 0 and _pickup_mgr.get_item_count() >= 1)

	restart_game(); _set_fighter("P-51"); _invuln_t = 99.0; _power_level = 1; _sync_wingmen()
	for _i in range(95): _step_simulation(dt, false, true)
	_step_simulation(dt, false, false)
	for _k in range(12): _enemy_bullets.spawn(_special_fx.shield_pos, Vector2.ZERO, BulletPoolScript.Kind.ENEMY_ORB)
	_step_simulation(dt, false, false)
	var r2_ok: bool = _special_fx.shield_active and (_special_fx.shield_bullets_cleared >= 12)

	restart_game(); _invuln_t = 99.0; _power_level = 4; _bombs = 5
	var s0: int = _score
	_pickup_mgr.spawn_gold_bar(_player.position, 0.0)
	_pickup_mgr.spawn_power_p(_player.position)
	_pickup_mgr.spawn_bomb_b(_player.position)
	_step_simulation(dt, false, false)
	var r3_ok: bool = (_pickup_mgr.gold_2000_hits >= 1 and _pickup_mgr.power_max_4000_hits >= 1 and _pickup_mgr.bomb_max_10000_hits >= 1 and (_score - s0) == 16000)

	# Verify 600,000 pts 1UP Extend & Continue score reset!
	_score = 599500
	var l_before_1up: int = _lives
	_on_enemy_killed(1000, _player.position)
	_step_simulation(dt, false, false)
	var extend_1up_ok: bool = (_lives == l_before_1up + 1 and _extra_life_awarded)
	_use_continue()
	var cont_ok: bool = (_score == 0 and _continues_used == 1 and _lives == 3 and _bombs == 2 and _power_level == 0)

	ok = ok and start_lv0_ok and charge_locked_lv0_ok and red_supply_ok and r1_ok and r2_ok and r3_ok and extend_1up_ok and cont_ok
	print("[VERIFY_CORE_RULES] lv0_start=", start_lv0_ok, " lv0_chg_lock=", charge_locked_lv0_ok,
		" red_supply=", red_supply_ok, " bump_and_scatter=", r1_ok, " shield=", r2_ok,
		" score_2k_4k_10k=", r3_ok, " 600k_1up=", extend_1up_ok, " continue=", cont_ok)

	# 6. Full 8-Stage Loop 1 Campaign Walkthrough (1-1 -> 1-8 -> VICTORY) + Peak Final Boss CPU Benchmark
	restart_game(); _set_fighter("SHINDEN"); _god_mode = true; _power_level = 4
	var bosses_transformed: int = 0
	var peak_bullets_all: int = 0
	var perf_avg_ms: float = 0.0
	var perf_p95_ms: float = 0.0

	for st_i in range(8):
		var guard_t: int = 0
		while _boss.state != BossControllerScript.State.FORM_1 and guard_t < 1800:
			_step_simulation(dt, true, false)
			guard_t += 1
		_boss.apply_true_damage(_boss.max_hp, _on_boss_event)
		for _t in range(85): _step_simulation(dt, false, false)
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
		_boss.apply_true_damage(_boss.max_hp, _on_boss_event)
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
	# 7. Video-Calibrated Bullet Speed, Rhythmic Stage 1-1 Pacing, 3 Difficulties & Ace Kill Combo!
	var diff_speeds: Array[float] = []
	var st1_peak_bullets: int = 0
	var st1_normal_spd: float = 0.0
	for di in range(3):
		_diff_idx = di
		_god_mode = true
		restart_game()
		var st0: Dictionary = _stages[0]
		_start_boss_for_stage(st0)
		_boss_spawned = true
		for _i in range(155): _step_simulation(dt, false, false)
		_boss.apply_true_damage(_boss.max_hp, _on_boss_event)
		for _i in range(85): _step_simulation(dt, false, false)
		var local_peak: int = 0
		var spd_sum: float = 0.0
		var spd_n: int = 0
		for _i in range(220):
			_step_simulation(dt, false, false)
			var cnt: int = _enemy_bullets.get_active_count()
			if cnt > local_peak: local_peak = cnt
			if cnt > 0:
				spd_sum += _enemy_bullets.get_avg_speed()
				spd_n += 1
		var avg_s: float = spd_sum / float(maxi(1, spd_n))
		diff_speeds.append(avg_s)
		if di == 1:
			st1_peak_bullets = local_peak
			st1_normal_spd = avg_s
	_diff_idx = 1
	_god_mode = false
	var diff_order_ok: bool = (diff_speeds[0] < diff_speeds[1] and diff_speeds[1] < diff_speeds[2])
	var st1_pacing_ok: bool = (st1_normal_spd >= 75.0 and st1_normal_spd <= 125.0 and st1_peak_bullets >= 12 and st1_peak_bullets <= 68)
	# Verify Ace Kill Combo multiplier & decay
	restart_game()
	var sc_pre: int = _score
	for _c in range(6):
		_on_enemy_killed(100, _player.position)
	var combo_bonus_ok: bool = (_combo_count == 6 and (_score - sc_pre) > 600)
	for _t in range(180):
		_step_simulation(dt, false, false)
	var combo_decay_ok: bool = (_combo_count == 0)
	var pacing_ok: bool = diff_order_ok and st1_pacing_ok and combo_bonus_ok and combo_decay_ok
	ok = ok and pacing_ok
	print("[VERIFY_PACING] easy_px_s=", snappedf(diff_speeds[0], 0.1), " normal_px_s=", snappedf(diff_speeds[1], 0.1),
		" arcade_px_s=", snappedf(diff_speeds[2], 0.1), " st1_f2_peak_bullets=", st1_peak_bullets,
		" diff_order=", diff_order_ok, " st1_readable=", st1_pacing_ok,
		" combo_mult=", combo_bonus_ok, " combo_decay=", combo_decay_ok)

	# 8. Boss Difficulty Escalation & Anti-1-Bomb-Skip Verification (VERIFY_BOSS_BALANCE)
	_diff_idx = 1
	_god_mode = true
	# 8a. Phase-Gate HP clamp: 9999 overkill in FORM_1 clamps cleanly to form2_threshold!
	restart_game(); _set_fighter("SHINDEN"); _power_level = 4; _sync_wingmen()
	_start_boss_for_stage(_stages[0]); _boss_spawned = true
	for _i in range(155): _step_simulation(dt, false, false)
	_boss.apply_true_damage(9999, _on_boss_event)
	var gate_clamp_ok: bool = (_boss.state == BossControllerScript.State.TRANSFORMING and _boss.hp == _boss.form2_threshold)
	# 8b. Same-bomb cross-phase immunity: bomb that triggered Form 1->2 cannot damage Form 2!
	restart_game(); _set_fighter("P-51"); _power_level = 4; _sync_wingmen()
	_start_boss_for_stage(_stages[0]); _boss_spawned = true
	for _i in range(155): _step_simulation(dt, false, false)
	_boss.hp = _boss.form2_threshold + 4
	_boss.apply_bomb_damage(50, _on_boss_event, 777, false)
	for _i in range(85): _step_simulation(dt, false, false)
	var hp_f2_pre: int = _boss.hp
	_boss.apply_bomb_damage(100, _on_boss_event, 777, false)
	var cross_phase_lock_ok: bool = (_boss.state == BossControllerScript.State.FORM_2 and _boss.hp == hp_f2_pre)
	# 8c. Stage 1-5 & 1-8 Form 2 MUST survive 1 Bomb + continuous LV.4 gunfire (zero 1B-KO!)
	var st5_rem_shinden: float = 0.0
	var st8_rem_shinden: float = 0.0
	var st8_rem_zero: float = 0.0
	for test_case in [[4, "SHINDEN"], [7, "SHINDEN"], [7, "ZERO"]]:
		restart_game(); _set_fighter(str(test_case[1])); _power_level = 4; _bombs = 3; _sync_wingmen()
		_load_stage(int(test_case[0])); _mission_t = 0.0
		_start_boss_for_stage(_stages[int(test_case[0])]); _boss_spawned = true
		for _i in range(155): _step_simulation(dt, false, false)
		_boss.apply_true_damage(_boss.max_hp, _on_boss_event)
		for _i in range(85): _step_simulation(dt, false, false)
		_player.position = Vector2(_boss.pos.x, 220.0)
		trigger_bomb()
		var sim_ticks: int = int(ceilf(float(_get_fighter()["bomb_dur"]) * 60.0)) + 6
		for _i in range(sim_ticks): _step_simulation(dt, false, true)
		var rem_r: float = _boss.get_form2_hp_ratio()
		if int(test_case[0]) == 4: st5_rem_shinden = rem_r
		elif str(test_case[1]) == "SHINDEN": st8_rem_shinden = rem_r
		else: st8_rem_zero = rem_r
	# 8d. Monotonic Stage 1->8 HP scaling
	var mono_hp_ok: bool = true
	for si in range(7):
		if int(_stages[si]["boss_hp"]) >= int(_stages[si + 1]["boss_hp"]):
			mono_hp_ok = false
	var boss_bal_ok: bool = gate_clamp_ok and cross_phase_lock_ok and mono_hp_ok and (st5_rem_shinden > 0.50) and (st8_rem_shinden > 0.65) and (st8_rem_zero > 0.65)
	_god_mode = false
	ok = ok and boss_bal_ok
	print("[VERIFY_BOSS_BALANCE] gate_clamp=", gate_clamp_ok, " cross_phase_lock=", cross_phase_lock_ok,
		" mono_hp=", mono_hp_ok, " st5_shinden_f2_rem=", snappedf(st5_rem_shinden, 0.01),
		" st8_shinden_f2_rem=", snappedf(st8_rem_shinden, 0.01),
		" st8_zero_f2_rem=", snappedf(st8_rem_zero, 0.01), " PASS=", boss_bal_ok)

	# 9. Android Back-Key & App-Pause Lifecycle Guard (VERIFY_ANDROID_LIFECYCLE)
	var no_auto_quit_back: bool = (not get_tree().is_quit_on_go_back())
	restart_game(); _paused = false; _touch_active = true; _touch_drag_id = 1
	_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	var back_pauses_play: bool = (_game_state == "PLAYING" and _paused and not _touch_active)
	_paused = false; _touch_active = true; _touch_drag_id = 2
	_notification(NOTIFICATION_APPLICATION_PAUSED)
	var app_pause_guards: bool = (_game_state == "PLAYING" and _paused and not _touch_active)
	_paused = false
	_enter_select()
	_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	var back_select_to_title: bool = (_game_state == "TITLE")
	_back_exit_t = 0.0
	_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	var first_back_title_warns: bool = (_game_state == "TITLE" and _back_exit_t > 0.0)
	_back_exit_t = 0.0
	var android_life_ok: bool = no_auto_quit_back and back_pauses_play and app_pause_guards and back_select_to_title and first_back_title_warns
	ok = ok and android_life_ok
	print("[VERIFY_ANDROID_LIFECYCLE] no_quit_on_back=", no_auto_quit_back,
		" back_pauses_play=", back_pauses_play, " app_pause_guards=", app_pause_guards,
		" back_select_title=", back_select_to_title, " title_double_back=", first_back_title_warns,
		" PASS=", android_life_ok)

	print("[VERIFY_8STAGE_CAMPAIGN] stages_cleared=", final_stages_cleared, "/8 bosses_transformed=", bosses_transformed,
		"/8 victory=", victory_ok, " bgm_tracks_played=", _music.tracks_played.size(), "/11",
		" wingman_choreo_ticks=", _wingman_charge_moved,
		" krita_tank_turret_aims=", _enemy_mgr.tanks_turret_rotated,
		" peak_bullets=", peak_bullets_all, " avg_cpu_ms=", snappedf(perf_avg_ms, 0.001),
		" p95_cpu_ms=", snappedf(perf_p95_ms, 0.001), " clean_restart=", restart_ok)
	print("[VERIFY_ALL_SUMMARY] PASS=", ok)
	get_tree().quit(0 if ok else 1)
