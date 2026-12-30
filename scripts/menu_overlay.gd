class_name MenuOverlay
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const HudScript = preload("res://scripts/hud_layer.gd")

var mode: String = "TITLE" # "TITLE", "SELECT", "NONE"
var selected_idx: int = 1
var god_mode: bool = false
var bgm_muted: bool = false
var diff_label: String = "NORMAL"
var _fighters: Array[Dictionary] = []
var _sheets: Array[Texture2D] = []
var _tex_font: Texture2D = null
var _hd_font: Font = null
var _logo_tex: Texture2D = null
var _t: float = 0.0
var _last_sig: String = ""

# Full-screen Safe Area responsive layout (matching HudLayer & Main)
var vp_size: Vector2 = Vector2(224.0, 320.0)
var play_origin: Vector2 = Vector2.ZERO
var safe_top: float = 0.0
var safe_bottom: float = 0.0
var tall_mobile: bool = false

# Shared deterministic touch hitboxes for Title & Select screens
var title_start_rect: Rect2 = Rect2(20.0, 204.0, 184.0, 26.0)
var title_god_rect: Rect2 = Rect2(14.0, 236.0, 196.0, 16.0)
var title_diff_rect: Rect2 = Rect2(14.0, 252.0, 196.0, 16.0)
var title_bgm_rect: Rect2 = Rect2(14.0, 268.0, 196.0, 16.0)
var select_god_rect: Rect2 = Rect2(166.0, 4.0, 52.0, 18.0)
var select_diff_rect: Rect2 = Rect2(138.0, 300.0, 82.0, 18.0)
var select_roster_rect: Rect2 = Rect2(2.0, 234.0, 220.0, 56.0)
var select_launch_rect: Rect2 = Rect2(20.0, 324.0, 184.0, 30.0)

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
	title_start_rect = Rect2(px0 + 18.0, py0 + 202.0, 188.0, 26.0)
	title_god_rect = Rect2(px0 + 14.0, py0 + 234.0, 196.0, 17.0)
	title_diff_rect = Rect2(px0 + 14.0, py0 + 251.0, 196.0, 17.0)
	title_bgm_rect = Rect2(px0 + 14.0, py0 + 268.0, 196.0, 17.0)

	var sel_top: float = safe_top + 4.0 if tall_mobile else py0 + 4.0
	select_god_rect = Rect2(px0 + 164.0, sel_top, 54.0, 18.0)
	select_roster_rect = Rect2(px0 + 2.0, py0 + 232.0, 220.0, 56.0)
	select_diff_rect = Rect2(px0 + 136.0, py0 + 298.0, 82.0, 18.0)
	if tall_mobile:
		var ly: float = minf(py0 + 324.0, vp_size.y - safe_bottom - 36.0)
		select_launch_rect = Rect2(px0 + 22.0, ly, 180.0, 30.0)
	else:
		select_launch_rect = Rect2(0.0, 0.0, 0.0, 0.0)

func update_menu(m: String, sel: int, god: bool, muted: bool, delta: float, diff_name: String = "NORMAL") -> void:
	mode = m
	selected_idx = sel
	god_mode = god
	bgm_muted = muted
	diff_label = diff_name
	_t += delta
	visible = (mode != "NONE")
	if visible:
		# Dirty-flag + 15 Hz animation tick gating (eliminates redundant 60-120 Hz menu redraws!)
		var tick15: int = int(_t * 15.0)
		var sig: String = "%s|%d|%d|%d|%s|%d|%.0f" % [mode, selected_idx, 1 if god_mode else 0, 1 if bgm_muted else 0, diff_label, tick15, vp_size.y]
		if sig != _last_sig:
			_last_sig = sig
			queue_redraw()
	else:
		_last_sig = ""

func _draw() -> void:
	if mode == "TITLE":
		_draw_title()
	elif mode == "SELECT":
		_draw_select()

func _draw_title() -> void:
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	var sc: float = SpecConfig.ASSET_SCALE

	# Full-screen rich atmospheric sky veil over live HD scrolling ocean + volumetric clouds
	draw_rect(Rect2(0.0, 0.0, vp_size.x, py0 + 148.0), Color(0.03, 0.10, 0.30, 0.74))
	draw_rect(Rect2(0.0, py0 + 148.0, vp_size.x, vp_size.y - (py0 + 148.0)), Color(0.02, 0.05, 0.14, 0.56))

	# Top arcade credit line (always clear of Dynamic Island / notch!)
	var top_y: float = safe_top + 6.0 if tall_mobile else py0 + 7.0
	_draw_text(px0 + 10.0, top_y, "1P: 0000000", Color(1.0, 0.88, 0.30), 1)
	_draw_text(px0 + 144.0, top_y, "HD EDITION", Color(0.48, 0.94, 1.0), 1)

	# Gorgeous Brushed-Chrome + Crimson-Beveled HD Title Logo!
	if _logo_tex != null:
		draw_texture_rect(_logo_tex, Rect2(px0 + 10.0, py0 + 36.0, 204.0, 72.0), false)
	else:
		_draw_text_centered(Rect2(px0 + 10.0, py0 + 44.0, 204.0, 44.0), "STRIKERS 1945", Color(1.0, 0.92, 0.36), 3)

	# Subtitle metallic ribbon
	draw_rect(Rect2(px0 + 16.0, py0 + 116.0, 192.0, 18.0), Color(0.04, 0.08, 0.18, 0.86))
	draw_rect(Rect2(px0 + 16.0, py0 + 116.0, 192.0, 1.2), Color(0.42, 0.78, 1.0, 0.90))
	draw_rect(Rect2(px0 + 16.0, py0 + 133.0, 192.0, 1.2), Color(0.42, 0.78, 1.0, 0.90))
	_draw_text_centered(Rect2(px0 + 16.0, py0 + 116.0, 192.0, 18.0), "8 STAGES  |  6 AIRCRAFT  |  4X HD  |  60+ FPS", Color(0.82, 0.94, 1.0), 1)

	# Formation preview showcase (3 iconic 4x HD Blender fighters flying smoothly!)
	if _sheets.size() >= 6:
		var preview_ids := [0, 1, 5]
		var xs := [54.0, 112.0, 170.0]
		var ys := [156.0, 146.0, 156.0]
		for i in range(3):
			var tex: Texture2D = _sheets[preview_ids[i]]
			var bob: float = sin(_t * 3.0 + float(i) * 1.2) * 3.5
			draw_texture_rect_region(tex, Rect2(px0 + xs[i] - 18.0, py0 + ys[i] + bob, 36.0, 41.0), Rect2(56.0 * sc, 0.0, 28.0 * sc, 32.0 * sc))

	# Pulsing glowing START button
	var pulse: float = 0.5 + 0.5 * sin(_t * 5.0)
	var start_bg := Color(0.14 + pulse * 0.10, 0.46 + pulse * 0.12, 0.74, 0.92)
	draw_rect(title_start_rect, start_bg)
	draw_rect(Rect2(title_start_rect.position.x, title_start_rect.position.y, title_start_rect.size.x, 1.6), Color(1.0, 0.92, 0.36))
	draw_rect(Rect2(title_start_rect.position.x, title_start_rect.end.y - 1.6, title_start_rect.size.x, 1.6), Color(0.45, 0.92, 1.0))
	var start_lbl: String = "TAP TO START" if tall_mobile else "PRESS SPACE TO START"
	_draw_text_centered(title_start_rect, start_lbl, Color(1.0, 0.98, 0.86) if pulse > 0.35 else Color(1.0, 0.84, 0.32), 2)

	# Interactive Settings Card: God Mode + Difficulty Preset + BGM
	draw_rect(Rect2(px0 + 14.0, py0 + 234.0, 196.0, 52.0), Color(0.04, 0.07, 0.16, 0.90))
	draw_rect(Rect2(px0 + 14.0, py0 + 234.0, 196.0, 1.2), Color(0.95, 0.80, 0.24, 0.82))
	var god_str: String = "ON  [INVINCIBLE]" if god_mode else "OFF [STANDARD]"
	var god_col := Color(1.0, 0.92, 0.26) if god_mode else Color(0.76, 0.84, 0.94)
	_draw_text(px0 + 22.0, py0 + 239.0, "[G] GOD MODE:  " + god_str, god_col, 1)
	var diff_col := Color(0.42, 0.96, 0.56) if diff_label == "EASY" else (Color(1.0, 0.44, 0.30) if diff_label == "ARCADE" else Color(0.42, 0.90, 1.0))
	_draw_text(px0 + 22.0, py0 + 256.0, "[D] DIFFICULTY:  " + diff_label, diff_col, 1)
	var bgm_str: String = "MUTE" if bgm_muted else "ON  [OPL4 STEREO]"
	var bgm_col := Color(1.0, 0.45, 0.35) if bgm_muted else Color(0.42, 0.94, 0.64)
	_draw_text(px0 + 22.0, py0 + 273.0, "[M] BGM AUDIO:  " + bgm_str, bgm_col, 1)

	# Controls footer
	var foot_y: float = py0 + 294.0
	if tall_mobile:
		_draw_text_centered(Rect2(px0 + 10.0, foot_y, 204.0, 12.0), "DRAG ANYWHERE TO PILOT  |  AUTO-FIRE", Color(0.80, 0.90, 1.0), 1)
		_draw_text_centered(Rect2(px0 + 10.0, foot_y + 13.0, 204.0, 12.0), "BOTTOM DECK: CHARGE  |  BOMB  |  PAUSE", Color(0.60, 0.78, 0.94), 1)
	else:
		_draw_text_centered(Rect2(px0 + 10.0, foot_y, 204.0, 12.0), "WASD/ARROWS: MOVE  |  Z/SPACE: FIRE", Color(0.80, 0.88, 0.98), 1)
		_draw_text_centered(Rect2(px0 + 10.0, foot_y + 12.0, 204.0, 12.0), "X: BOMB  |  HOLD: CHARGE  |  C: SWAP  |  F3: FPS", Color(0.62, 0.76, 0.90), 1)

func _draw_select() -> void:
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	var sc: float = SpecConfig.ASSET_SCALE

	# Full-screen Royal-Blue Psikyo Hangar Backdrop (zero black bars!)
	draw_rect(Rect2(0.0, 0.0, vp_size.x, py0 + 134.0), Color(0.04, 0.10, 0.34, 0.95))
	draw_rect(Rect2(0.0, py0 + 134.0, vp_size.x, 96.0), Color(0.06, 0.12, 0.24, 0.62))
	draw_rect(Rect2(0.0, py0 + 230.0, vp_size.x, vp_size.y - (py0 + 230.0)), Color(0.04, 0.10, 0.34, 0.96))
	draw_rect(Rect2(0.0, py0 + 133.0, vp_size.x, 1.8), Color(0.46, 0.78, 1.0))
	draw_rect(Rect2(0.0, py0 + 229.0, vp_size.x, 1.8), Color(0.46, 0.78, 1.0))

	# Top Header (Safe Area aware)
	var hdr_y: float = safe_top + 4.0 if tall_mobile else py0 + 5.0
	_draw_text(px0 + 8.0, hdr_y, "SELECT AIRCRAFT", Color(1.0, 0.90, 0.30), 2)
	if god_mode:
		draw_rect(select_god_rect, Color(0.16, 0.10, 0.02, 0.94))
		draw_rect(Rect2(select_god_rect.position.x, select_god_rect.position.y, select_god_rect.size.x, 1.2), Color(1.0, 0.88, 0.24))
		_draw_text_centered(select_god_rect, "GOD ON", Color(1.0, 0.94, 0.28), 1)
	else:
		draw_rect(select_god_rect, Color(0.08, 0.14, 0.30, 0.80))
		_draw_text_centered(select_god_rect, "[G] GOD", Color(0.68, 0.82, 0.98), 1)

	if _fighters.is_empty():
		return
	var f: Dictionary = _fighters[selected_idx]
	var tex: Texture2D = _sheets[selected_idx]

	# Left Showcase Panel: Crisp 4x HD live banking preview!
	draw_rect(Rect2(px0 + 8.0, py0 + 24.0, 92.0, 102.0), Color(0.02, 0.06, 0.20, 0.88))
	draw_rect(Rect2(px0 + 8.0, py0 + 24.0, 92.0, 1.2), Color(0.36, 0.68, 1.0))
	draw_rect(Rect2(px0 + 8.0, py0 + 125.0, 92.0, 1.2), Color(0.36, 0.68, 1.0))
	var bank_cycle := [2, 2, 1, 2, 3, 2]
	var bframe: int = bank_cycle[int(_t * 2.2) % bank_cycle.size()]
	draw_texture_rect_region(tex, Rect2(px0 + 12.0, py0 + 26.0, 84.0, 96.0), Rect2(float(bframe * 28) * sc, 0.0, 28.0 * sc, 32.0 * sc))
	_draw_text(px0 + 14.0, py0 + 114.0, str(f["nation"]), Color(1.0, 0.88, 0.30), 1)

	# Right Spec Panel
	_draw_text(px0 + 106.0, py0 + 26.0, str(f["name"]), Color(1.0, 0.94, 0.42), 1)
	draw_rect(Rect2(px0 + 106.0, py0 + 37.0, 110.0, 1.0), Color(0.45, 0.78, 1.0, 0.75))
	_draw_text(px0 + 106.0, py0 + 42.0, "SUB WEAPON:", Color(0.54, 0.84, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 52.0, str(f["missile_label"]), Color(0.96, 0.98, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 65.0, "CHARGE: %.1fS" % float(f["charge_dur"]), Color(0.54, 0.84, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 75.0, str(f["charge_label"]), Color(0.42, 0.96, 0.82), 1)
	_draw_text(px0 + 106.0, py0 + 88.0, "BOMB:", Color(0.54, 0.84, 1.0), 1)
	_draw_text(px0 + 106.0, py0 + 98.0, str(f["bomb_label"]), Color(1.0, 0.64, 0.30), 1)

	var tip: String = ""
	match str(f["id"]):
		"P-38":     tip = "FAST 0.5S LOCK"
		"P-51":     tip = "SHIELD CLEARS BULLET"
		"SPITFIRE": tip = "BURN MISSILE + FLAME"
		"BF-109":   tip = "AUTO-AIM BOSS KILLER"
		"ZERO":     tip = "MAX POINT-BLANK DPS!"
		"SHINDEN":  tip = "MAX CHG + KATANA!"
	_draw_text(px0 + 106.0, py0 + 114.0, tip, Color(1.0, 0.88, 0.36), 1)

	# Middle Empirical Performance Bars Panel
	draw_rect(Rect2(px0 + 12.0, py0 + 140.0, 200.0, 82.0), Color(0.03, 0.06, 0.16, 0.88))
	draw_rect(Rect2(px0 + 12.0, py0 + 140.0, 200.0, 1.2), Color(0.95, 0.80, 0.28, 0.78))
	_draw_text(px0 + 20.0, py0 + 145.0, "COMBAT RATING", Color(0.76, 0.90, 1.0), 1)
	_draw_stat_bar(px0 + 20.0, py0 + 160.0, "FIRE", int(f["stat_fire"]), Color(0.32, 0.92, 0.44))
	_draw_stat_bar(px0 + 20.0, py0 + 174.0, "SUB ", int(f["stat_sub"]),  Color(0.32, 0.84, 1.0))
	_draw_stat_bar(px0 + 20.0, py0 + 188.0, "CHG ", int(f["stat_chg"]),  Color(1.0, 0.84, 0.24))
	_draw_stat_bar(px0 + 20.0, py0 + 202.0, "BOMB", int(f["stat_bomb"]), Color(1.0, 0.36, 0.28))

	# Bottom 6-Fighter Roster Strip (4x HD fighters!)
	for i in range(_fighters.size()):
		var cx: float = px0 + 20.0 + float(i) * 36.5
		var cy: float = py0 + 266.0
		var is_sel: bool = (i == selected_idx)
		if is_sel:
			var bcol := Color(1.0, 0.92, 0.28) if (int(_t * 8.0) & 1) == 0 else Color(0.36, 0.94, 1.0)
			_draw_text(cx - 5.0, py0 + 234.0, "1P", bcol, 1)
			draw_rect(Rect2(cx - 17.0, cy - 19.0, 34.0, 38.0), Color(0.14, 0.30, 0.72, 0.60))
			draw_rect(Rect2(cx - 17.0, cy - 19.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx - 17.0, cy - 19.0, 2.0, 7.0), bcol)
			draw_rect(Rect2(cx + 10.0, cy - 19.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx + 15.0, cy - 19.0, 2.0, 7.0), bcol)
			draw_rect(Rect2(cx - 17.0, cy + 17.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx - 17.0, cy + 12.0, 2.0, 7.0), bcol)
			draw_rect(Rect2(cx + 10.0, cy + 17.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx + 15.0, cy + 12.0, 2.0, 7.0), bcol)
		var stex: Texture2D = _sheets[i]
		draw_texture_rect_region(stex, Rect2(cx - 14.0, cy - 16.0, 28.0, 32.0), Rect2(56.0 * sc, 0.0, 28.0 * sc, 32.0 * sc))

	# Difficulty pill + Controls
	var d_col := Color(0.42, 0.96, 0.56) if diff_label == "EASY" else (Color(1.0, 0.44, 0.30) if diff_label == "ARCADE" else Color(0.42, 0.90, 1.0))
	draw_rect(select_diff_rect, Color(0.06, 0.12, 0.28, 0.88))
	draw_rect(Rect2(select_diff_rect.position.x, select_diff_rect.position.y, select_diff_rect.size.x, 1.0), d_col)
	_draw_text_centered(select_diff_rect, "DIFF: " + diff_label, d_col, 1)

	if tall_mobile:
		_draw_text(px0 + 10.0, py0 + 303.0, "TAP PLANE TO PICK", Color(0.76, 0.88, 1.0), 1)
		# Big ergonomic LAUNCH MISSION CTA button in the bottom safe area!
		draw_rect(select_launch_rect, Color(0.14, 0.54, 0.80, 0.95))
		draw_rect(Rect2(select_launch_rect.position.x, select_launch_rect.position.y, select_launch_rect.size.x, 1.8), Color(1.0, 0.92, 0.36))
		draw_rect(Rect2(select_launch_rect.position.x, select_launch_rect.end.y - 1.8, select_launch_rect.size.x, 1.8), Color(0.45, 0.94, 1.0))
		_draw_text_centered(select_launch_rect, "LAUNCH MISSION", Color(1.0, 0.98, 0.88), 2)
	else:
		_draw_text(px0 + 10.0, py0 + 292.0, "LEFT/RIGHT: PICK  |  SPACE: PLAY", Color(1.0, 0.92, 0.36), 1)
		_draw_text(px0 + 10.0, py0 + 304.0, "G: GOD  |  M: BGM  |  ESC: BACK", Color(0.72, 0.84, 0.96), 1)

func _draw_stat_bar(x0: float, y0: float, label: String, val: int, col: Color) -> void:
	_draw_text(x0, y0, label, Color(0.90, 0.95, 1.0), 1)
	var bx: float = x0 + 30.0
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
