class_name MenuOverlay
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const HudScript = preload("res://scripts/hud_layer.gd")
const I18n = preload("res://scripts/i18n.gd")

var mode: String = "TITLE" # "TITLE", "SELECT", "NONE"
var selected_idx: int = 1
var god_mode: bool = false
var bgm_muted: bool = false
var diff_label: String = "NORMAL"
var exit_hint: bool = false
var _fighters: Array[Dictionary] = []
var _sheets: Array[Texture2D] = []
var _tex_font: Texture2D = null
var _hd_font: Font = null
var _logo_tex: Texture2D = null
var _t: float = 0.0
var _last_sig: String = ""

var vp_size: Vector2 = Vector2(224.0, 320.0)
var play_origin: Vector2 = Vector2.ZERO
var safe_top: float = 0.0
var safe_bottom: float = 0.0
var tall_mobile: bool = false

# Shared deterministic touch hitboxes for Title & Select screens (including [中文/EN] toggle!)
var title_start_rect: Rect2 = Rect2(18.0, 196.0, 188.0, 26.0)
var title_god_rect: Rect2 = Rect2(14.0, 226.0, 196.0, 16.0)
var title_diff_rect: Rect2 = Rect2(14.0, 242.0, 196.0, 16.0)
var title_bgm_rect: Rect2 = Rect2(14.0, 258.0, 196.0, 16.0)
var title_lang_rect: Rect2 = Rect2(14.0, 274.0, 196.0, 16.0)
var select_lang_rect: Rect2 = Rect2(118.0, 4.0, 42.0, 18.0)
var select_god_rect: Rect2 = Rect2(164.0, 4.0, 54.0, 18.0)
var select_diff_rect: Rect2 = Rect2(136.0, 298.0, 82.0, 18.0)
var select_roster_rect: Rect2 = Rect2(2.0, 232.0, 220.0, 56.0)
var select_launch_rect: Rect2 = Rect2(22.0, 324.0, 180.0, 30.0)

func configure(fighters: Array[Dictionary], sheets: Array[Texture2D], font_atlas: Texture2D = null, hd_font: Font = null, logo_tex: Texture2D = null) -> void:
	_fighters = fighters
	_sheets = sheets
	_tex_font = font_atlas
	_hd_font = hd_font
	_logo_tex = logo_tex
	_last_sig = ""
	z_index = SpecConfig.Z_HUD + 10
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_recompute_rects()

func set_layout(layout: Dictionary) -> void:
	vp_size = layout["vp_size"]
	play_origin = layout["play_origin"]
	safe_top = float(layout["safe_top"])
	safe_bottom = float(layout["safe_bottom"])
	tall_mobile = bool(layout["tall_mobile"])
	_recompute_rects()
	_last_sig = ""
	queue_redraw()

func _recompute_rects() -> void:
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	title_start_rect = Rect2(px0 + 18.0, py0 + 194.0, 188.0, 26.0)
	title_god_rect = Rect2(px0 + 14.0, py0 + 225.0, 196.0, 16.0)
	title_diff_rect = Rect2(px0 + 14.0, py0 + 241.0, 196.0, 16.0)
	title_bgm_rect = Rect2(px0 + 14.0, py0 + 257.0, 196.0, 16.0)
	title_lang_rect = Rect2(px0 + 14.0, py0 + 273.0, 196.0, 16.0)

	var sel_top: float = safe_top + 4.0 if tall_mobile else py0 + 4.0
	select_lang_rect = Rect2(px0 + 122.0, sel_top, 40.0, 17.0)
	select_god_rect = Rect2(px0 + 165.0, sel_top, 53.0, 17.0)
	select_roster_rect = Rect2(px0 + 2.0, py0 + 232.0, 220.0, 56.0)
	select_diff_rect = Rect2(px0 + 136.0, py0 + 298.0, 82.0, 18.0)
	if tall_mobile:
		var ly: float = minf(py0 + 324.0, vp_size.y - safe_bottom - 36.0)
		select_launch_rect = Rect2(px0 + 22.0, ly, 180.0, 30.0)
	else:
		select_launch_rect = Rect2(0.0, 0.0, 0.0, 0.0)

func update_menu(m: String, sel: int, god: bool, muted: bool, delta: float, diff_name: String = "NORMAL", show_exit_hint: bool = false) -> void:
	mode = m
	selected_idx = sel
	god_mode = god
	bgm_muted = muted
	diff_label = diff_name
	exit_hint = show_exit_hint
	_t += delta
	visible = (mode != "NONE")
	if visible:
		var tick15: int = int(_t * 15.0)
		var sig: String = "%s|%s|%d|%d|%d|%s|%d|%d|%.0f" % [I18n.lang, mode, selected_idx, 1 if god_mode else 0, 1 if bgm_muted else 0, diff_label, 1 if exit_hint else 0, tick15, vp_size.y]
		if sig != _last_sig:
			_last_sig = sig
			queue_redraw()
	else:
		_last_sig = ""

func _draw_glass_panel(r: Rect2, bg: Color, accent: Color, corner_len: float = 5.0) -> void:
	draw_rect(r, bg)
	draw_rect(Rect2(r.position.x + 1.0, r.position.y + 1.0, maxf(0.0, r.size.x - 2.0), minf(5.0, r.size.y * 0.25)), Color(1.0, 1.0, 1.0, 0.055))
	var rim_dim := Color(accent.r, accent.g, accent.b, accent.a * 0.40)
	draw_rect(Rect2(r.position.x, r.position.y, r.size.x, 1.0), rim_dim)
	draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x, 1.0), rim_dim)
	draw_rect(Rect2(r.position.x, r.position.y, 1.0, r.size.y), rim_dim)
	draw_rect(Rect2(r.end.x - 1.0, r.position.y, 1.0, r.size.y), rim_dim)
	var cl: float = minf(corner_len, minf(r.size.x, r.size.y) * 0.35)
	draw_rect(Rect2(r.position.x, r.position.y, cl, 1.4), accent)
	draw_rect(Rect2(r.position.x, r.position.y, 1.4, cl), accent)
	draw_rect(Rect2(r.end.x - cl, r.position.y, cl, 1.4), accent)
	draw_rect(Rect2(r.end.x - 1.4, r.position.y, 1.4, cl), accent)
	draw_rect(Rect2(r.position.x, r.end.y - 1.4, cl, 1.4), accent)
	draw_rect(Rect2(r.position.x, r.end.y - cl, 1.4, cl), accent)
	draw_rect(Rect2(r.end.x - cl, r.end.y - 1.4, cl, 1.4), accent)
	draw_rect(Rect2(r.end.x - 1.4, r.end.y - cl, 1.4, cl), accent)

func _draw() -> void:
	if mode == "TITLE":
		_draw_title()
	elif mode == "SELECT":
		_draw_select()

func _draw_title() -> void:
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	var sc: float = SpecConfig.ASSET_SCALE

	# Full-screen atmospheric veil over live 3D scrolling naval bay + volumetric clouds
	draw_rect(Rect2(0.0, 0.0, vp_size.x, py0 + 148.0), Color(0.02, 0.08, 0.24, 0.72))
	draw_rect(Rect2(0.0, py0 + 148.0, vp_size.x, vp_size.y - (py0 + 148.0)), Color(0.01, 0.04, 0.12, 0.54))

	var top_y: float = safe_top + 6.0 if tall_mobile else py0 + 7.0
	_draw_text(px0 + 10.0, top_y, "1P: 0000000", Color(1.0, 0.88, 0.30), 1)
	var ed_txt: String = I18n.t("HD_EDITION")
	var ed_w: float = _measure_text(ed_txt, 1)
	_draw_text(px0 + 214.0 - ed_w, top_y, ed_txt, Color(0.45, 0.94, 1.0), 1)

	# 3D Brushed-Chrome Title Logo
	if _logo_tex != null:
		draw_texture_rect(_logo_tex, Rect2(px0 + 10.0, py0 + 32.0, 204.0, 72.0), false)
	else:
		_draw_text_centered(Rect2(px0 + 10.0, py0 + 40.0, 204.0, 44.0), "STRIKERS 1945", Color(1.0, 0.92, 0.36), 3)

	# Subtitle Starfleet metallic glass ribbon
	_draw_glass_panel(Rect2(px0 + 14.0, py0 + 110.0, 196.0, 18.0), Color(0.03, 0.07, 0.18, 0.88), Color(0.42, 0.84, 1.0), 5.0)
	_draw_text_centered(Rect2(px0 + 14.0, py0 + 110.0, 196.0, 18.0), I18n.t("TITLE_SUB"), Color(0.84, 0.95, 1.0), 1)

	# Live 3D fighter formation showcase
	if _sheets.size() >= 6:
		var preview_ids := [0, 1, 5]
		var xs := [54.0, 112.0, 170.0]
		var ys := [148.0, 138.0, 148.0]
		for i in range(3):
			var tex: Texture2D = _sheets[preview_ids[i]]
			var bob: float = sin(_t * 3.0 + float(i) * 1.2) * 3.5
			draw_texture_rect_region(tex, Rect2(px0 + xs[i] - 18.0, py0 + ys[i] + bob, 36.0, 41.0), Rect2(56.0 * sc, 0.0, 28.0 * sc, 32.0 * sc))

	# Pulsing glowing START CTA button
	var pulse: float = 0.5 + 0.5 * sin(_t * 5.0)
	var start_bg := Color(0.12 + pulse * 0.10, 0.44 + pulse * 0.12, 0.74, 0.94)
	_draw_glass_panel(title_start_rect, start_bg, Color(1.0, 0.92, 0.36) if pulse > 0.4 else Color(0.45, 0.94, 1.0), 7.0)
	var start_lbl: String = I18n.t("TAP_TO_START") if tall_mobile else I18n.t("PRESS_START")
	_draw_text_centered(title_start_rect, start_lbl, Color(1.0, 0.98, 0.88) if pulse > 0.35 else Color(1.0, 0.84, 0.32), 2)

	# Glassmorphic Interactive Settings Card: God Mode + Difficulty + BGM + Language [中/EN]!
	_draw_glass_panel(Rect2(px0 + 14.0, py0 + 224.0, 196.0, 67.0), Color(0.03, 0.06, 0.16, 0.92), Color(0.95, 0.80, 0.24, 0.88), 6.0)
	var god_str: String = I18n.t("GOD_ON_TAG") if god_mode else I18n.t("GOD_OFF_TAG")
	var god_col := Color(1.0, 0.92, 0.26) if god_mode else Color(0.76, 0.84, 0.94)
	_draw_text(px0 + 22.0, py0 + 229.0, I18n.t("GOD_MODE_PREFIX") + god_str, god_col, 1)
	var diff_col := Color(0.42, 0.96, 0.56) if diff_label == "EASY" else (Color(1.0, 0.44, 0.30) if diff_label == "ARCADE" else Color(0.42, 0.90, 1.0))
	_draw_text(px0 + 22.0, py0 + 245.0, I18n.t("DIFF_PREFIX") + I18n.diff_name(diff_label), diff_col, 1)
	var bgm_str: String = I18n.t("BGM_MUTE_TAG") if bgm_muted else I18n.t("BGM_ON_TAG")
	var bgm_col := Color(1.0, 0.45, 0.35) if bgm_muted else Color(0.42, 0.94, 0.64)
	_draw_text(px0 + 22.0, py0 + 261.0, I18n.t("BGM_PREFIX") + bgm_str, bgm_col, 1)
	_draw_text(px0 + 22.0, py0 + 277.0, I18n.t("LANG_PREFIX") + I18n.t("LANG_VAL"), Color(0.54, 0.94, 1.0), 1)

	# Controls footer
	var foot_y: float = py0 + 296.0
	if tall_mobile:
		_draw_text_centered(Rect2(px0 + 10.0, foot_y, 204.0, 12.0), I18n.t("CTRL_MOBILE_1"), Color(0.80, 0.90, 1.0), 1)
		_draw_text_centered(Rect2(px0 + 10.0, foot_y + 12.0, 204.0, 12.0), I18n.t("CTRL_MOBILE_2"), Color(0.60, 0.78, 0.94), 1)
	else:
		_draw_text_centered(Rect2(px0 + 10.0, foot_y, 204.0, 12.0), I18n.t("CTRL_PC_1"), Color(0.80, 0.88, 0.98), 1)
		_draw_text_centered(Rect2(px0 + 10.0, foot_y + 12.0, 204.0, 12.0), I18n.t("CTRL_PC_2"), Color(0.62, 0.76, 0.90), 1)

	if exit_hint:
		var toast_y: float = minf(py0 + 324.0, vp_size.y - safe_bottom - 24.0) if tall_mobile else (py0 + 294.0)
		var toast_r := Rect2(px0 + 24.0, toast_y, 176.0, 18.0)
		_draw_glass_panel(toast_r, Color(0.18, 0.05, 0.08, 0.95), Color(1.0, 0.56, 0.28), 4.0)
		_draw_text_centered(toast_r, I18n.t("BACK_EXIT_HINT"), Color(1.0, 0.92, 0.72), 1)

func _draw_select() -> void:
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	var sc: float = SpecConfig.ASSET_SCALE

	draw_rect(Rect2(0.0, 0.0, vp_size.x, py0 + 134.0), Color(0.03, 0.08, 0.26, 0.94))
	draw_rect(Rect2(0.0, py0 + 134.0, vp_size.x, 96.0), Color(0.04, 0.09, 0.20, 0.64))
	draw_rect(Rect2(0.0, py0 + 230.0, vp_size.x, vp_size.y - (py0 + 230.0)), Color(0.03, 0.08, 0.26, 0.96))
	draw_rect(Rect2(0.0, py0 + 133.0, vp_size.x, 1.6), Color(0.42, 0.84, 1.0, 0.85))
	draw_rect(Rect2(0.0, py0 + 229.0, vp_size.x, 1.6), Color(0.42, 0.84, 1.0, 0.85))

	var hdr_y: float = safe_top + 4.0 if tall_mobile else py0 + 5.0
	_draw_text(px0 + 8.0, hdr_y, I18n.t("SELECT_TITLE"), Color(1.0, 0.90, 0.30), 2)

	# Bilingual [中/EN] toggle pill + [GOD] pill
	_draw_glass_panel(select_lang_rect, Color(0.07, 0.16, 0.32, 0.92), Color(0.45, 0.92, 1.0), 3.0)
	_draw_text_centered(select_lang_rect, I18n.t("LANG_BTN"), Color(0.84, 0.98, 1.0), 1)

	if god_mode:
		_draw_glass_panel(select_god_rect, Color(0.18, 0.11, 0.02, 0.94), Color(1.0, 0.88, 0.24), 3.0)
		_draw_text_centered(select_god_rect, I18n.t("GOD_ON_SHORT"), Color(1.0, 0.94, 0.28), 1)
	else:
		_draw_glass_panel(select_god_rect, Color(0.08, 0.14, 0.30, 0.85), Color(0.54, 0.78, 0.98), 3.0)
		_draw_text_centered(select_god_rect, I18n.t("GOD_BTN"), Color(0.72, 0.86, 0.98), 1)

	if _fighters.is_empty():
		return
	var f: Dictionary = _fighters[selected_idx]
	var tex: Texture2D = _sheets[selected_idx]

	# Left Showcase Glass Panel: 4x HD live banking preview
	_draw_glass_panel(Rect2(px0 + 8.0, py0 + 24.0, 92.0, 102.0), Color(0.02, 0.05, 0.18, 0.90), Color(0.38, 0.78, 1.0), 6.0)
	var bank_cycle := [2, 2, 1, 2, 3, 2]
	var bframe: int = bank_cycle[int(_t * 2.2) % bank_cycle.size()]
	draw_texture_rect_region(tex, Rect2(px0 + 12.0, py0 + 26.0, 84.0, 96.0), Rect2(float(bframe * 28) * sc, 0.0, 28.0 * sc, 32.0 * sc))
	_draw_text(px0 + 14.0, py0 + 114.0, I18n.fighter_field(f, "nation"), Color(1.0, 0.88, 0.30), 1)

	# Right Spec Panel (Full Bilingual!)
	_draw_text(px0 + 106.0, py0 + 26.0, I18n.fighter_name(f), Color(1.0, 0.94, 0.42), 1)
	draw_rect(Rect2(px0 + 106.0, py0 + 37.0, 110.0, 1.0), Color(0.45, 0.78, 1.0, 0.75))
	_draw_text(px0 + 106.0, py0 + 42.0, I18n.t("SUB_WEAPON"), Color(0.54, 0.84, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 52.0, I18n.fighter_field(f, "missile_label"), Color(0.96, 0.98, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 65.0, I18n.t("CHARGE_FMT") % float(f["charge_dur"]), Color(0.54, 0.84, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 75.0, I18n.fighter_field(f, "charge_label"), Color(0.42, 0.96, 0.82), 1)
	_draw_text(px0 + 106.0, py0 + 88.0, I18n.t("BOMB_LBL"), Color(0.54, 0.84, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 98.0, I18n.fighter_field(f, "bomb_label"), Color(1.0, 0.64, 0.30), 1)
	_draw_text(px0 + 106.0, py0 + 114.0, I18n.fighter_tip(str(f["id"])), Color(1.0, 0.88, 0.36), 1)

	# Middle Combat Rating Bars Panel
	_draw_glass_panel(Rect2(px0 + 12.0, py0 + 140.0, 200.0, 82.0), Color(0.03, 0.06, 0.16, 0.90), Color(0.95, 0.80, 0.28, 0.82), 6.0)
	_draw_text(px0 + 20.0, py0 + 145.0, I18n.t("COMBAT_RATING"), Color(0.76, 0.90, 1.0), 1)
	_draw_stat_bar(px0 + 20.0, py0 + 160.0, I18n.t("STAT_FIRE"), int(f["stat_fire"]), Color(0.32, 0.92, 0.44))
	_draw_stat_bar(px0 + 20.0, py0 + 174.0, I18n.t("STAT_SUB"),  int(f["stat_sub"]),  Color(0.32, 0.84, 1.0))
	_draw_stat_bar(px0 + 20.0, py0 + 188.0, I18n.t("STAT_CHG"),  int(f["stat_chg"]),  Color(1.0, 0.84, 0.24))
	_draw_stat_bar(px0 + 20.0, py0 + 202.0, I18n.t("STAT_BOMB"), int(f["stat_bomb"]), Color(1.0, 0.36, 0.28))

	# Bottom 6-Fighter Roster Strip
	for i in range(_fighters.size()):
		var cx: float = px0 + 20.0 + float(i) * 36.5
		var cy: float = py0 + 266.0
		var is_sel: bool = (i == selected_idx)
		if is_sel:
			var bcol := Color(1.0, 0.92, 0.28) if (int(_t * 8.0) & 1) == 0 else Color(0.36, 0.94, 1.0)
			_draw_text(cx - 5.0, py0 + 234.0, "1P", bcol, 1)
			_draw_glass_panel(Rect2(cx - 17.0, cy - 19.0, 34.0, 38.0), Color(0.12, 0.28, 0.68, 0.62), bcol, 7.0)
		var stex: Texture2D = _sheets[i]
		draw_texture_rect_region(stex, Rect2(cx - 14.0, cy - 16.0, 28.0, 32.0), Rect2(56.0 * sc, 0.0, 28.0 * sc, 32.0 * sc))

	var d_col := Color(0.42, 0.96, 0.56) if diff_label == "EASY" else (Color(1.0, 0.44, 0.30) if diff_label == "ARCADE" else Color(0.42, 0.90, 1.0))
	_draw_glass_panel(select_diff_rect, Color(0.05, 0.11, 0.26, 0.92), d_col, 4.0)
	_draw_text_centered(select_diff_rect, I18n.t("DIFF_SHORT") + I18n.diff_name(diff_label), d_col, 1)

	if tall_mobile:
		_draw_text(px0 + 10.0, py0 + 303.0, I18n.t("TAP_PICK"), Color(0.76, 0.88, 1.0), 1)
		_draw_glass_panel(select_launch_rect, Color(0.12, 0.50, 0.78, 0.95), Color(1.0, 0.92, 0.36), 7.0)
		_draw_text_centered(select_launch_rect, I18n.t("LAUNCH_MISSION"), Color(1.0, 0.98, 0.88), 2)
	else:
		_draw_text(px0 + 10.0, py0 + 292.0, I18n.t("SEL_PC_1"), Color(1.0, 0.92, 0.36), 1)
		_draw_text(px0 + 10.0, py0 + 304.0, I18n.t("SEL_PC_2"), Color(0.72, 0.84, 0.96), 1)

func _draw_stat_bar(x0: float, y0: float, label: String, val: int, col: Color) -> void:
	_draw_text(x0, y0, label, Color(0.90, 0.95, 1.0), 1)
	var bx: float = x0 + 32.0
	for s in range(10):
		var sx: float = bx + float(s) * 14.0
		var c := col if s < val else Color(0.14, 0.18, 0.28)
		draw_rect(Rect2(sx, y0 + 0.5, 11.5, 7.5), c)
		if s < val:
			draw_rect(Rect2(sx, y0 + 0.5, 11.5, 2.0), Color(1.0, 1.0, 1.0, 0.45))

func _font_px(scale: int) -> int:
	if scale >= 3: return 22
	if scale == 2: return 13
	return 8

func _measure_text(text: String, scale: int) -> float:
	if _hd_font != null:
		return _hd_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, _font_px(scale)).x
	return float(text.length() * 4 * scale)

func _draw_text_centered(r: Rect2, text: String, col: Color, scale: int) -> void:
	var tw: float = _measure_text(text, scale)
	var th: float = float(_font_px(scale)) if _hd_font != null else float(5 * scale)
	var x0: float = r.position.x + (r.size.x - tw) * 0.5
	var y0: float = r.position.y + (r.size.y - th) * 0.5
	_draw_text(x0, y0, text, col, scale)

func _draw_text(x0: float, y0: float, text: String, col: Color, scale: int) -> void:
	if _hd_font != null:
		var fsz: int = _font_px(scale)
		var base_y: float = y0 + float(fsz) * 0.84
		var off: float = 0.7 if scale == 1 else 1.1
		draw_string(_hd_font, Vector2(x0 + off, base_y + off), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, Color(0.03, 0.04, 0.09, 0.95))
		draw_string(_hd_font, Vector2(x0, base_y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, col)
		return
	var s: float = float(scale)
	var step_x: float = 4.0 * s
	if _tex_font != null:
		var gw: float = 3.0 * s
		var gh: float = 5.0 * s
		var sh_col := Color(0.03, 0.04, 0.08, 0.95)
		for ci in range(text.length()):
			var code: int = text.unicode_at(ci)
			if code >= 97 and code <= 122:
				code -= 32
			if code <= 32 or code > 95:
				continue
			var src := Rect2(float((code - 32) * 4), 0.0, 3.0, 5.0)
			var gx: float = x0 + float(ci) * step_x
			draw_texture_rect_region(_tex_font, Rect2(gx + 1.0, y0 + 1.0, gw, gh), src, sh_col)
			draw_texture_rect_region(_tex_font, Rect2(gx, y0, gw, gh), src, col)
		return
	for ci in range(text.length()):
		var ch: String = text.substr(ci, 1).to_upper()
		if not HudScript.GLYPHS.has(ch):
			continue
		var rows: Array = HudScript.GLYPHS[ch]
		for ry in range(5):
			var row_s: String = rows[ry]
			for rx in range(3):
				if row_s.substr(rx, 1) == "1":
					var gx: float = x0 + float(ci) * step_x + float(rx) * s
					var gy: float = y0 + float(ry) * s
					draw_rect(Rect2(gx + 1.0, gy + 1.0, s, s), Color(0.03, 0.04, 0.08, 0.95))
					draw_rect(Rect2(gx, gy, s, s), col)
