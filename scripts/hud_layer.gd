class_name HudLayer
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const I18n = preload("res://scripts/i18n.gd")

# Fallback 3x5 arcade bitmap glyphs (used only if native HD font is unavailable)
const GLYPHS: Dictionary = {
	"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
	"2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
	"4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
	"6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "001", "010", "010"],
	"8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
	"A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
	"C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
	"E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
	"G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"],
	"I": ["111", "010", "010", "010", "111"], "J": ["001", "001", "001", "101", "010"],
	"K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
	"M": ["101", "111", "111", "101", "101"], "N": ["111", "101", "101", "101", "101"],
	"O": ["010", "101", "101", "101", "010"], "P": ["111", "101", "111", "100", "100"],
	"Q": ["010", "101", "101", "110", "011"], "R": ["110", "101", "110", "101", "101"],
	"S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
	"U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
	"W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
	"Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
	":": ["000", "010", "000", "010", "000"], "-": ["000", "000", "111", "000", "000"],
	"+": ["000", "010", "111", "010", "000"], "[": ["110", "100", "100", "100", "110"],
	"]": ["011", "001", "001", "001", "011"], "(": ["010", "100", "100", "100", "010"],
	")": ["010", "001", "001", "001", "010"], "%": ["101", "001", "010", "100", "101"],
	"?": ["110", "001", "010", "000", "010"], "!": ["010", "010", "010", "000", "010"],
	".": ["000", "000", "000", "000", "010"], "/": ["001", "001", "010", "100", "100"],
	" ": ["000", "000", "000", "000", "000"],
}

var score: int = 0
var lives: int = 3
var bombs: int = 3
var power_level: int = 1
var stage_label: String = "1-1"
var fighter_name: String = "P-51"
var bgm_muted: bool = false
var god_mode: bool = false
var paused: bool = false
var charge_ratio: float = 0.0
var boss_active: bool = false
var boss_hp_ratio: float = 1.0
var boss_is_form2: bool = false
var banner_text: String = ""
var banner_sub: String = ""
var result_active: bool = false
var result_data: Dictionary = {}
var mission_active: bool = false
var mission_data: Dictionary = {}
var continue_active: bool = false
var continue_sec: int = 9
var victory_loop1: bool = false
var touch_controls: bool = false
var combo_count: int = 0
var show_perf: bool = false
var perf_fps: int = 60
var perf_dc: int = 0

var vp_size: Vector2 = Vector2(224.0, 320.0)
var play_origin: Vector2 = Vector2.ZERO
var safe_top: float = 0.0
var safe_bottom: float = 0.0
var tall_mobile: bool = false

# Shared interactive button hitboxes
var btn_chg_rect: Rect2 = Rect2(152.0, 296.0, 30.0, 18.0)
var btn_bomb_rect: Rect2 = Rect2(186.0, 296.0, 32.0, 18.0)
var btn_god_rect: Rect2 = Rect2(128.0, 2.0, 40.0, 16.0)
var btn_pause_rect: Rect2 = Rect2(0.0, 0.0, 0.0, 0.0)
var btn_mute_rect: Rect2 = Rect2(0.0, 0.0, 0.0, 0.0)
var btn_pause_lang_rect: Rect2 = Rect2(0.0, 0.0, 0.0, 0.0)
var btn_pause_menu_rect: Rect2 = Rect2(0.0, 0.0, 0.0, 0.0)
var btn_loop2_rect: Rect2 = Rect2(0.0, 0.0, 0.0, 0.0)
var btn_select_rect: Rect2 = Rect2(0.0, 0.0, 0.0, 0.0)

var _tex_bomb_icon: Texture2D = null
var _tex_font: Texture2D = null
var _hd_font: Font = null
var _time: float = 0.0
var _last_sig: String = ""
var _text_queue: Array = []

func configure_icons(bomb_icon: Texture2D, font_atlas: Texture2D = null, hd_font: Font = null) -> void:
	_tex_bomb_icon = bomb_icon
	_tex_font = font_atlas
	_hd_font = hd_font
	_last_sig = ""

func set_layout(layout: Dictionary) -> void:
	vp_size = layout["vp_size"]
	play_origin = layout["play_origin"]
	safe_top = float(layout["safe_top"])
	safe_bottom = float(layout["safe_bottom"])
	tall_mobile = bool(layout["tall_mobile"])
	_recompute_button_rects()
	_last_sig = ""
	queue_redraw()

func _recompute_button_rects() -> void:
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	if tall_mobile:
		var deck_y: float = py0 + float(SpecConfig.VIEWPORT_H) + 2.0
		var deck_bot: float = vp_size.y - safe_bottom - 4.0
		var btn_y: float = clampf(deck_y + 20.0, deck_y + 18.0, maxf(deck_y + 18.0, deck_bot - 40.0))
		var btn_h: float = clampf(deck_bot - btn_y - 2.0, 32.0, 44.0)
		btn_chg_rect = Rect2(px0 + 114.0, btn_y, 50.0, btn_h)
		btn_bomb_rect = Rect2(px0 + 168.0, btn_y, 50.0, btn_h)
		btn_pause_rect = Rect2(px0 + 6.0, btn_y, 44.0, 18.0)
		btn_mute_rect = Rect2(px0 + 54.0, btn_y, 44.0, 18.0)
		btn_god_rect = Rect2(px0 + 126.0, safe_top + 2.0, 44.0, 14.0)
	else:
		btn_chg_rect = Rect2(px0 + 150.0, py0 + 294.0, 32.0, 20.0)
		btn_bomb_rect = Rect2(px0 + 185.0, py0 + 294.0, 34.0, 20.0)
		btn_god_rect = Rect2(px0 + 126.0, py0 + 2.0, 44.0, 14.0)
		btn_pause_rect = Rect2(0.0, 0.0, 0.0, 0.0)
		btn_mute_rect = Rect2(0.0, 0.0, 0.0, 0.0)
	btn_pause_lang_rect = Rect2(px0 + 48.0, py0 + 168.0, 128.0, 18.0)
	btn_pause_menu_rect = Rect2(px0 + 48.0, py0 + 191.0, 128.0, 18.0)
	btn_loop2_rect = Rect2(px0 + 24.0, py0 + 172.0, 84.0, 24.0)
	btn_select_rect = Rect2(px0 + 116.0, py0 + 172.0, 84.0, 24.0)

func _ready() -> void:
	z_index = SpecConfig.Z_HUD
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_recompute_button_rects()

func update_state(s: Dictionary, delta: float) -> void:
	_time += delta
	score = int(s["score"])
	lives = int(s["lives"])
	bombs = int(s["bombs"])
	power_level = int(s["power"])
	stage_label = str(s.get("stage", "1-1"))
	fighter_name = str(s["fighter"])
	bgm_muted = bool(s.get("muted", false))
	god_mode = bool(s.get("god_mode", false))
	paused = bool(s.get("paused", false))
	charge_ratio = float(s["charge"])
	boss_active = bool(s["boss_active"])
	boss_hp_ratio = float(s["boss_hp"])
	boss_is_form2 = bool(s["boss_form2"])
	banner_text = str(s["banner"])
	banner_sub = str(s["banner_sub"])
	result_active = bool(s.get("result_active", false))
	result_data = s.get("result_data", {})
	mission_active = bool(s.get("mission_active", false))
	mission_data = s.get("mission_data", {})
	continue_active = bool(s.get("continue_active", false))
	continue_sec = int(s.get("continue_sec", 9))
	victory_loop1 = bool(s.get("victory_loop1", false))
	touch_controls = bool(s.get("touch_controls", false))
	combo_count = int(s.get("combo", 0))
	show_perf = bool(s.get("show_perf", false))
	if show_perf:
		perf_fps = int(s.get("perf_fps", 60))
		perf_dc = int(s.get("perf_dc", 0))

	var boss_px: int = int(roundf(boss_hp_ratio * 168.0)) if boss_active else -1
	var lit_segs: int = int(roundf(clampf(charge_ratio, 0.0, 1.0) * 16.0)) if power_level > 0 else 0
	var blink_bit: int = 0
	if god_mode or combo_count >= 5:
		blink_bit |= (int(_time * 8.0) & 1)
	if power_level > 0 and charge_ratio >= 0.999:
		blink_bit |= ((int(_time * 12.0) & 1) << 1)
	var perf_sig: String = ("%d:%d" % [perf_fps, perf_dc]) if show_perf else ""
	var sig: String = "%s|%d|%d|%d|%d|%s|%s|%d|%d|%d|%d|%d|%d|%s|%s|%d|%d|%d|%d|%d|%d|%s|%.0f" % [
		I18n.lang, score, lives, bombs, power_level, stage_label, fighter_name,
		1 if bgm_muted else 0, 1 if god_mode else 0, 1 if paused else 0, lit_segs, boss_px,
		1 if boss_is_form2 else 0, banner_text, banner_sub,
		1 if result_active else 0, 1 if mission_active else 0,
		continue_sec if continue_active else -1, 1 if victory_loop1 else 0,
		combo_count, blink_bit, perf_sig, vp_size.y
	]
	if sig != _last_sig:
		_last_sig = sig
		queue_redraw()

# Starfleet Tactical Glassmorphic Panel Helper (0 extra textures, crisp cyan/gold rim + corner brackets!)
func _draw_glass_panel(r: Rect2, bg: Color, accent: Color, corner_len: float = 5.0) -> void:
	draw_rect(r, bg)
	# Subtle upper glass specular sheen
	draw_rect(Rect2(r.position.x + 1.0, r.position.y + 1.0, maxf(0.0, r.size.x - 2.0), minf(5.0, r.size.y * 0.25)), Color(1.0, 1.0, 1.0, 0.055))
	# Thin outer hairline rim
	var rim_dim := Color(accent.r, accent.g, accent.b, accent.a * 0.38)
	draw_rect(Rect2(r.position.x, r.position.y, r.size.x, 1.0), rim_dim)
	draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x, 1.0), rim_dim)
	draw_rect(Rect2(r.position.x, r.position.y, 1.0, r.size.y), rim_dim)
	draw_rect(Rect2(r.end.x - 1.0, r.position.y, 1.0, r.size.y), rim_dim)
	# Bright Starfleet tactical corner brackets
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
	_text_queue.clear()
	var px0: float = play_origin.x
	var py0: float = play_origin.y
	var pw: float = float(SpecConfig.VIEWPORT_W)
	var ph: float = float(SpecConfig.VIEWPORT_H)

	# Full-screen mobile Starfleet tactical glass header & bottom cockpit deck
	var top_y: float = safe_top + 4.0 if tall_mobile else py0 + 4.0
	if tall_mobile:
		draw_rect(Rect2(0.0, 0.0, vp_size.x, py0), Color(0.02, 0.05, 0.12, 0.86))
		draw_rect(Rect2(0.0, py0 - 1.4, vp_size.x, 1.4), Color(0.32, 0.82, 1.0, 0.72))
		draw_rect(Rect2(0.0, py0 - 3.0, vp_size.x, 1.0), Color(0.32, 0.82, 1.0, 0.18))
		var deck_top: float = py0 + ph
		draw_rect(Rect2(0.0, deck_top, vp_size.x, vp_size.y - deck_top), Color(0.02, 0.05, 0.12, 0.90))
		draw_rect(Rect2(0.0, deck_top, vp_size.x, 1.4), Color(0.32, 0.82, 1.0, 0.72))
		draw_rect(Rect2(0.0, deck_top + 2.0, vp_size.x, 1.0), Color(0.32, 0.82, 1.0, 0.18))

	# 1. Top Arcade Telemetry Bar
	_draw_text(px0 + 6.0, top_y, "1P", Color(1.0, 0.86, 0.28), 1)
	_draw_text(px0 + 20.0, top_y, "%07d" % score, Color(0.96, 0.98, 1.0), 1)
	_draw_text(px0 + 96.0, top_y, stage_label, Color(0.86, 0.94, 1.0), 1)
	var f_short: String = I18n.fighter_short(fighter_name)
	var fw: float = _measure_text(f_short, 1)
	_draw_text(px0 + pw - fw - 5.0, top_y, f_short, Color(0.45, 0.92, 1.0), 1)

	if god_mode:
		var gcol := Color(1.0, 0.94, 0.28) if (int(_time * 8.0) & 1) == 0 else Color(1.0, 0.62, 0.14)
		var gtxt: String = I18n.t("GOD_PILL")
		var gw: float = _measure_text(gtxt, 1) + 6.0
		var gx_p: float = px0 + 124.0
		_draw_glass_panel(Rect2(gx_p, top_y - 1.5, gw, 10.0), Color(0.20, 0.11, 0.02, 0.90), gcol, 3.0)
		_draw_text(gx_p + 3.0, top_y, gtxt, gcol, 1)

	# Life mini-plane icons below 1P score
	var life_y: float = top_y + 10.5
	for li in range(maxi(0, lives - 1)):
		var lx: float = px0 + 8.0 + float(li) * 11.0
		draw_rect(Rect2(lx + 3.0, life_y, 2.0, 7.0), Color(0.86, 0.94, 1.0))
		draw_rect(Rect2(lx, life_y + 3.0, 8.0, 2.0), Color(0.66, 0.84, 0.94))
		draw_rect(Rect2(lx + 1.0, life_y + 6.0, 6.0, 1.0), Color(0.94, 0.32, 0.24))

	if bgm_muted:
		var mtxt: String = I18n.t("MUTE")
		var mw: float = _measure_text(mtxt, 1)
		_draw_text(px0 + pw - mw - 5.0, life_y, mtxt, Color(1.0, 0.45, 0.35), 1)

	if combo_count >= 2 and not result_active and not mission_active:
		var cy_c: float = (life_y) if tall_mobile else (21.0 if bgm_muted else 14.0)
		var c_hot: bool = combo_count >= 10 and (int(_time * 8.0) & 1) == 0
		var c_col := Color(1.0, 0.98, 0.56) if c_hot else (Color(0.36, 0.96, 1.0) if combo_count >= 10 else Color(1.0, 0.84, 0.24))
		var c_txt: String = I18n.t("COMBO_FMT") % combo_count
		var cw: float = _measure_text(c_txt, 1) + 8.0
		var cx: float = (px0 + pw - cw - 36.0) if (tall_mobile and bgm_muted) else (px0 + pw - cw - 5.0)
		_draw_glass_panel(Rect2(cx, cy_c - 1.5, cw, 10.0), Color(0.04, 0.08, 0.18, 0.86), c_col, 3.0)
		_draw_text(cx + 4.0, cy_c, c_txt, c_col, 1)

	# Boss HP Bar (Sleek Sci-Fi Tactical Gauge)
	if boss_active:
		var bx: float = px0 + 28.0
		var by: float = (py0 + 6.0) if tall_mobile else (py0 + 22.0)
		var bw: float = 168.0
		var rim_b := Color(1.0, 0.32, 0.30) if boss_is_form2 else Color(1.0, 0.78, 0.24)
		_draw_glass_panel(Rect2(bx - 2.0, by - 1.5, bw + 4.0, 7.5), Color(0.04, 0.06, 0.12, 0.92), rim_b, 4.0)
		draw_rect(Rect2(bx, by, bw, 4.5), Color(0.22, 0.08, 0.12, 0.90))
		var fill_w: float = bw * boss_hp_ratio
		var bar_col := Color(0.98, 0.24, 0.28) if boss_is_form2 else Color(0.98, 0.74, 0.18)
		if fill_w > 0.0:
			draw_rect(Rect2(bx, by, fill_w, 4.5), bar_col)
			draw_rect(Rect2(bx, by, fill_w, 1.4), Color(1.0, 0.96, 0.80, 0.92))
		draw_rect(Rect2(bx + bw * 0.5, by - 1.5, 1.2, 7.5), Color(1.0, 1.0, 1.0, 0.90))

	# 2. Bottom Power / Charge Gauge / 3D Torpedo Bomb Stock
	var by_bot: float = (py0 + ph + 7.0) if tall_mobile else (py0 + 305.0)
	var lv_txt: String = "MAX" if power_level >= 4 else ("LV.%d" % power_level)
	var lv_col := Color(1.0, 0.96, 0.42) if power_level >= 4 else (Color(0.70, 0.78, 0.88) if power_level == 0 else Color(1.0, 0.88, 0.28))
	_draw_text(px0 + 6.0, by_bot, lv_txt, lv_col, 1)

	var gx: float = px0 + 28.0
	var chg_rim := Color(0.38, 0.94, 1.0) if (power_level > 0 and charge_ratio >= 0.999) else Color(0.32, 0.62, 0.88, 0.65)
	_draw_glass_panel(Rect2(gx - 1.5, by_bot - 1.5, 51.0, 9.0), Color(0.05, 0.08, 0.15, 0.90), chg_rim, 3.0)
	var lit_segs: int = int(roundf(clampf(charge_ratio, 0.0, 1.0) * 16.0)) if power_level > 0 else 0
	var ready_blink: bool = power_level > 0 and charge_ratio >= 0.999 and (int(_time * 12.0) & 1) == 0
	for si in range(16):
		var sx: float = gx + float(si) * 3.0
		var col := Color(0.14, 0.19, 0.28) if power_level > 0 else Color(0.10, 0.10, 0.15)
		if si < lit_segs:
			if ready_blink:
				col = Color(1.0, 1.0, 0.90)
			elif si >= 12:
				col = Color(0.32, 0.94, 1.0)
			elif si >= 6:
				col = Color(1.0, 0.84, 0.24)
			else:
				col = Color(0.30, 0.92, 0.42)
		draw_rect(Rect2(sx, by_bot, 2.2, 6.0), col)

	for bi in range(bombs):
		var bx_i: float = px0 + 84.0 + float(bi) * 11.5
		if _tex_bomb_icon != null:
			draw_texture_rect(_tex_bomb_icon, Rect2(bx_i, by_bot - 2.0, 10.0, 10.0), false)
		else:
			draw_rect(Rect2(bx_i, by_bot, 7.0, 5.0), Color(0.18, 0.44, 0.92))

	# 3. Starfleet Glassmorphic Mobile Tactile Controls
	if tall_mobile:
		var deck_bot: float = vp_size.y - safe_bottom - 4.0
		_draw_glass_panel(btn_pause_rect, Color(0.08, 0.15, 0.28, 0.90), Color(0.42, 0.84, 1.0), 4.0)
		_draw_text_centered(btn_pause_rect, I18n.t("RESUME") if paused else I18n.t("PAUSE"), Color(0.92, 0.97, 1.0), 1)

		var mute_acc := Color(1.0, 0.48, 0.36) if bgm_muted else Color(0.42, 0.94, 0.68)
		_draw_glass_panel(btn_mute_rect, Color(0.08, 0.15, 0.28, 0.90), mute_acc, 4.0)
		_draw_text_centered(btn_mute_rect, I18n.t("BGM_OFF") if bgm_muted else I18n.t("BGM_ON"), mute_acc, 1)

		var pad_y: float = btn_pause_rect.position.y + btn_pause_rect.size.y + 4.0
		var pad_h: float = maxf(14.0, deck_bot - pad_y - 2.0)
		var pad_r := Rect2(px0 + 6.0, pad_y, 92.0, pad_h)
		_draw_glass_panel(pad_r, Color(0.05, 0.10, 0.20, 0.72), Color(0.32, 0.68, 0.96, 0.62), 5.0)
		_draw_text_centered(pad_r, I18n.t("SLIDE_FLY"), Color(0.60, 0.82, 0.98, 0.85), 1)

		var chg_ready: bool = power_level > 0 and charge_ratio >= 0.999
		var chg_bg := Color(0.10, 0.46, 0.68, 0.94) if chg_ready else Color(0.06, 0.13, 0.25, 0.90)
		var chg_acc := Color(1.0, 0.96, 0.52) if (chg_ready and ready_blink) else Color(0.42, 0.92, 1.0)
		_draw_glass_panel(btn_chg_rect, chg_bg, chg_acc, 6.0)
		_draw_text_centered(Rect2(btn_chg_rect.position.x, btn_chg_rect.position.y + 4.0, btn_chg_rect.size.x, 14.0), I18n.t("CHARGE"), Color(1.0, 0.98, 0.90), 1)
		_draw_text_centered(Rect2(btn_chg_rect.position.x, btn_chg_rect.position.y + 18.0, btn_chg_rect.size.x, 12.0), I18n.t("READY") if chg_ready else ("%d%%" % int(charge_ratio * 100.0)), Color(1.0, 0.94, 0.36) if chg_ready else Color(0.64, 0.84, 0.98), 1)

		var has_bomb: bool = bombs > 0 or god_mode
		var b_bg := Color(0.56, 0.14, 0.12, 0.92) if has_bomb else Color(0.20, 0.09, 0.12, 0.75)
		var b_acc := Color(1.0, 0.76, 0.28) if has_bomb else Color(0.50, 0.32, 0.26)
		_draw_glass_panel(btn_bomb_rect, b_bg, b_acc, 6.0)
		_draw_text_centered(Rect2(btn_bomb_rect.position.x, btn_bomb_rect.position.y + 4.0, btn_bomb_rect.size.x, 14.0), I18n.t("BOMB"), Color(1.0, 0.94, 0.70), 1)
		_draw_text_centered(Rect2(btn_bomb_rect.position.x, btn_bomb_rect.position.y + 18.0, btn_bomb_rect.size.x, 12.0), I18n.t("INF") if god_mode else ("X %d" % bombs), Color(1.0, 0.84, 0.38), 1)
	elif touch_controls:
		var chg_ready: bool = power_level > 0 and charge_ratio >= 0.999
		_draw_glass_panel(btn_chg_rect, Color(0.14, 0.50, 0.68, 0.92) if chg_ready else Color(0.07, 0.13, 0.24, 0.86), Color(0.45, 0.92, 1.0), 4.0)
		_draw_text_centered(btn_chg_rect, I18n.t("CHG_SHORT"), Color(1.0, 0.98, 0.85), 1)
		_draw_glass_panel(btn_bomb_rect, Color(0.56, 0.14, 0.12, 0.90), Color(1.0, 0.72, 0.24), 4.0)
		_draw_text_centered(btn_bomb_rect, I18n.t("BOMB"), Color(1.0, 0.94, 0.65), 1)

	if show_perf:
		var ptxt: String = "FPS:%02d DC:%02d" % [perf_fps, perf_dc]
		var pw_p: float = _measure_text(ptxt, 1) + 6.0
		var py: float = (by_bot) if tall_mobile else (py0 + 284.0 if touch_controls else py0 + 304.0)
		var px_p: float = px0 + pw - pw_p - 5.0
		draw_rect(Rect2(px_p, py - 1.0, pw_p, 9.0), Color(0.03, 0.08, 0.06, 0.90))
		_draw_text(px_p + 3.0, py, ptxt, Color(0.42, 0.98, 0.52), 1)

	# 4. Centered Combat Modals (Glassmorphic Starfleet Dialogs)
	if paused:
		_draw_glass_panel(Rect2(px0 + 20.0, py0 + 106.0, 184.0, 114.0), Color(0.03, 0.06, 0.15, 0.95), Color(0.42, 0.88, 1.0), 7.0)
		_draw_text_centered(Rect2(px0 + 20.0, py0 + 114.0, 184.0, 22.0), I18n.t("PAUSED"), Color(1.0, 0.92, 0.34), 2)
		_draw_text_centered(Rect2(px0 + 20.0, py0 + 142.0, 184.0, 16.0), I18n.t("PAUSE_HINT"), Color(0.84, 0.92, 1.0), 1)
		_draw_glass_panel(btn_pause_lang_rect, Color(0.08, 0.16, 0.32, 0.94), Color(1.0, 0.86, 0.28), 4.0)
		_draw_text_centered(btn_pause_lang_rect, I18n.t("LANG_VAL"), Color(1.0, 0.96, 0.72), 1)
		_draw_glass_panel(btn_pause_menu_rect, Color(0.22, 0.09, 0.12, 0.94), Color(1.0, 0.46, 0.36), 4.0)
		_draw_text_centered(btn_pause_menu_rect, I18n.t("PAUSE_MENU_BTN"), Color(1.0, 0.86, 0.80), 1)
	elif result_active:
		_draw_glass_panel(Rect2(px0 + 14.0, py0 + 62.0, 196.0, 168.0), Color(0.03, 0.06, 0.15, 0.95), Color(1.0, 0.84, 0.24), 7.0)
		_draw_text_centered(Rect2(px0 + 14.0, py0 + 68.0, 196.0, 20.0), I18n.t("STAGE_RESULT"), Color(1.0, 0.90, 0.28), 2)
		var st_clr: String = ("第 " + str(result_data.get("stage", "1-1")) + " 关 突破") if I18n.is_zh() else ("STAGE " + str(result_data.get("stage", "1-1")) + " CLEAR")
		_draw_text(px0 + 26.0, py0 + 94.0, st_clr, Color(0.45, 0.92, 1.0), 1)
		_draw_text(px0 + 26.0, py0 + 108.0, ("%s: %02d S" % ["耗时" if I18n.is_zh() else "TIME", int(result_data.get("time", 0))]), Color(0.92, 0.96, 1.0), 1)
		_draw_text(px0 + 26.0, py0 + 121.0, ("%s: %02d" % [I18n.t("GOLD_MEDAL"), int(result_data.get("gold", 0))]), Color(1.0, 0.86, 0.28), 1)
		_draw_text(px0 + 26.0, py0 + 134.0, ("%s: %03d%%" % [I18n.t("SHOOT_DOWN"), int(result_data.get("shoot_pct", 0))]), Color(0.92, 0.96, 1.0), 1)
		_draw_text(px0 + 26.0, py0 + 147.0, ("%s: X%d" % [I18n.t("MAX_COMBO"), int(result_data.get("max_combo", 0))]), Color(0.42, 0.94, 1.0), 1)
		if bool(result_data.get("no_miss", false)):
			_draw_text(px0 + 26.0, py0 + 160.0, I18n.t("NO_MISS") + " +15000", Color(1.0, 0.96, 0.42), 1)
		else:
			_draw_text(px0 + 26.0, py0 + 160.0, I18n.t("NO_MISS") + " ---", Color(0.56, 0.62, 0.72), 1)
		_draw_text(px0 + 26.0, py0 + 176.0, ("%s: +%d" % [I18n.t("CLEAR_BONUS"), int(result_data.get("bonus", 0))]), Color(0.42, 0.96, 0.62), 1)
		var medal: String = str(result_data.get("medal", "SILVER MEDAL"))
		var medal_disp: String = medal
		if I18n.is_zh():
			if "GOLD" in medal: medal_disp = "★ 黄金王牌勋章"
			elif "SILVER" in medal: medal_disp = "★ 白银战功勋章"
			else: medal_disp = "★ 青铜作战勋章"
		var mcol := Color(1.0, 0.94, 0.36) if "GOLD" in medal else Color(0.82, 0.88, 0.96)
		_draw_text(px0 + 26.0, py0 + 193.0, medal_disp, mcol, 1)
		_draw_text(px0 + 26.0, py0 + 210.0, "即将进入下一关..." if I18n.is_zh() else "NEXT STAGE...", Color(0.70, 0.82, 0.95), 1)
	elif continue_active:
		_draw_glass_panel(Rect2(px0 + 18.0, py0 + 92.0, 188.0, 114.0), Color(0.06, 0.04, 0.12, 0.95), Color(1.0, 0.34, 0.26), 7.0)
		_draw_text_centered(Rect2(px0 + 18.0, py0 + 102.0, 188.0, 20.0), I18n.t("CONTINUE_Q"), Color(1.0, 0.34, 0.24), 2)
		_draw_text_centered(Rect2(px0 + 18.0, py0 + 128.0, 188.0, 28.0), str(continue_sec), Color(1.0, 0.94, 0.32), 3)
		_draw_text_centered(Rect2(px0 + 18.0, py0 + 166.0, 188.0, 14.0), I18n.t("TAP_CONT"), Color(0.94, 0.98, 1.0), 1)
		_draw_text_centered(Rect2(px0 + 18.0, py0 + 182.0, 188.0, 14.0), I18n.t("SCORE_RESET_WARN"), Color(0.72, 0.80, 0.92), 1)
	elif mission_active:
		_draw_glass_panel(Rect2(px0 + 14.0, py0 + 84.0, 196.0, 116.0), Color(0.04, 0.07, 0.16, 0.95), Color(1.0, 0.44, 0.20), 7.0)
		_draw_text_centered(Rect2(px0 + 14.0, py0 + 92.0, 196.0, 20.0), I18n.t("MISSION_FMT") % int(mission_data.get("num", 1)), Color(1.0, 0.46, 0.20), 2)
		var st_title: String = str(mission_data.get("id", "1-1")) + "  " + str(mission_data.get("title", ""))
		_draw_text(px0 + 24.0, py0 + 118.0, st_title, Color(1.0, 0.92, 0.36), 1)
		draw_rect(Rect2(px0 + 24.0, py0 + 130.0, 176.0, 1.0), Color(0.45, 0.78, 1.0, 0.72))
		_draw_text(px0 + 24.0, py0 + 138.0, I18n.t("TARGET_PREFIX") + str(mission_data.get("target_name", "")), Color(1.0, 0.62, 0.26), 1)
		_draw_text(px0 + 24.0, py0 + 153.0, str(mission_data.get("target_desc", "")), Color(0.68, 0.88, 1.0), 1)
		_draw_text(px0 + 24.0, py0 + 176.0, I18n.t("GET_READY"), Color(1.0, 0.90, 0.32), 1)
	elif banner_text != "":
		var ty: float = py0 + 130.0
		var bh: float = 72.0 if victory_loop1 else 40.0
		var is_warn: bool = ("WARNING" in banner_text or "OVER" in banner_text or "警报" in banner_text or "失败" in banner_text)
		var b_col := Color(1.0, 0.30, 0.26) if is_warn else Color(1.0, 0.90, 0.28)
		_draw_glass_panel(Rect2(px0 + 14.0, ty - 6.0, pw - 28.0, bh), Color(0.03, 0.06, 0.15, 0.92), b_col, 6.0)
		_draw_text_centered(Rect2(px0 + 14.0, ty, pw - 28.0, 20.0), banner_text, b_col, 2)
		if banner_sub != "":
			_draw_text_centered(Rect2(px0 + 14.0, ty + 21.0, pw - 28.0, 12.0), banner_sub, Color(0.88, 0.94, 1.0), 1)
		if victory_loop1:
			_draw_glass_panel(btn_loop2_rect, Color(0.12, 0.48, 0.72, 0.94), Color(0.45, 0.94, 1.0), 5.0)
			_draw_text_centered(btn_loop2_rect, I18n.t("START_LOOP2"), Color(1.0, 0.98, 0.86), 1)
			_draw_glass_panel(btn_select_rect, Color(0.14, 0.18, 0.34, 0.94), Color(1.0, 0.84, 0.28), 5.0)
			_draw_text_centered(btn_select_rect, I18n.t("SELECT_PLANE"), Color(0.94, 0.96, 1.0), 1)

	_flush_text_queue()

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
	_text_queue.append([x0, y0, text, col, scale])

func _flush_text_queue() -> void:
	if _hd_font != null:
		for item in _text_queue:
			var x0: float = item[0]
			var y0: float = item[1]
			var text: String = item[2]
			var col: Color = item[3]
			var scale: int = item[4]
			var fsz: int = _font_px(scale)
			var base_y: float = y0 + float(fsz) * 0.84
			var off: float = 0.7 if scale == 1 else 1.1
			draw_string(_hd_font, Vector2(x0 + off, base_y + off), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, Color(0.03, 0.04, 0.09, 0.94))
			draw_string(_hd_font, Vector2(x0, base_y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, col)
		return
	for item in _text_queue:
		var x0: float = item[0]
		var y0: float = item[1]
		var text: String = item[2]
		var col: Color = item[3]
		var scale: int = item[4]
		var s: float = float(scale)
		var step_x: float = 4.0 * s
		if _tex_font != null:
			var gw: float = 3.0 * s
			var gh: float = 5.0 * s
			var sh_col := Color(0.04, 0.05, 0.08, 0.92)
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
		else:
			for ci in range(text.length()):
				var ch: String = text.substr(ci, 1).to_upper()
				if not GLYPHS.has(ch):
					continue
				var rows: Array = GLYPHS[ch]
				for ry in range(5):
					var row_s: String = rows[ry]
					for rx in range(3):
						if row_s.substr(rx, 1) == "1":
							var gx: float = x0 + float(ci) * step_x + float(rx) * s
							var gy: float = y0 + float(ry) * s
							draw_rect(Rect2(gx + 1.0, gy + 1.0, s, s), Color(0.04, 0.05, 0.08, 0.92))
							draw_rect(Rect2(gx, gy, s, s), col)
