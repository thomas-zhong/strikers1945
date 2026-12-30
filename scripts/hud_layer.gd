class_name HudLayer
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")

# Crisp 3x5 arcade pixel bitmap glyphs (1:1 texel locked on 224x320, zero blurry TTF!)
const GLYPHS: Dictionary = {
	"0": ["111", "101", "101", "101", "111"],
	"1": ["010", "110", "010", "010", "111"],
	"2": ["111", "001", "111", "100", "111"],
	"3": ["111", "001", "111", "001", "111"],
	"4": ["101", "101", "111", "001", "001"],
	"5": ["111", "100", "111", "001", "111"],
	"6": ["111", "100", "111", "101", "111"],
	"7": ["111", "001", "001", "010", "010"],
	"8": ["111", "101", "111", "101", "111"],
	"9": ["111", "101", "111", "001", "111"],
	"A": ["010", "101", "111", "101", "101"],
	"B": ["110", "101", "110", "101", "110"],
	"C": ["011", "100", "100", "100", "011"],
	"D": ["110", "101", "101", "101", "110"],
	"E": ["111", "100", "110", "100", "111"],
	"F": ["111", "100", "110", "100", "100"],
	"G": ["011", "100", "101", "101", "011"],
	"H": ["101", "101", "111", "101", "101"],
	"I": ["111", "010", "010", "010", "111"],
	"J": ["001", "001", "001", "101", "010"],
	"K": ["101", "101", "110", "101", "101"],
	"L": ["100", "100", "100", "100", "111"],
	"M": ["101", "111", "111", "101", "101"],
	"N": ["111", "101", "101", "101", "101"],
	"O": ["010", "101", "101", "101", "010"],
	"P": ["111", "101", "111", "100", "100"],
	"Q": ["010", "101", "101", "110", "011"],
	"R": ["110", "101", "110", "101", "101"],
	"S": ["011", "100", "010", "001", "110"],
	"T": ["111", "010", "010", "010", "010"],
	"U": ["101", "101", "101", "101", "111"],
	"V": ["101", "101", "101", "101", "010"],
	"W": ["101", "101", "111", "111", "101"],
	"X": ["101", "101", "010", "101", "101"],
	"Y": ["101", "101", "010", "010", "010"],
	"Z": ["111", "001", "010", "100", "111"],
	":": ["000", "010", "000", "010", "000"],
	"-": ["000", "000", "111", "000", "000"],
	"+": ["000", "010", "111", "010", "000"],
	"[": ["110", "100", "100", "100", "110"],
	"]": ["011", "001", "001", "001", "011"],
	"(": ["010", "100", "100", "100", "010"],
	")": ["010", "001", "001", "001", "010"],
	"!": ["010", "010", "010", "000", "010"],
	".": ["000", "000", "000", "000", "010"],
	"/": ["001", "001", "010", "100", "100"],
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
var touch_controls: bool = false
var _time: float = 0.0

func _ready() -> void:
	z_index = SpecConfig.Z_HUD
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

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
	touch_controls = bool(s.get("touch_controls", false))
	queue_redraw()

func _draw() -> void:
	# 1. Top arcade bar (y=4..24): 1P score + Stage + Fighter
	_draw_text(6.0, 5.0, "1P:", Color(1.0, 0.84, 0.22), 1)
	_draw_text(20.0, 5.0, "%07d" % score, Color(0.96, 0.98, 1.0), 1)
	_draw_text(98.0, 5.0, stage_label, Color(0.86, 0.92, 1.0), 1)
	_draw_text(172.0, 5.0, fighter_name, Color(0.45, 0.88, 1.0), 1)
	if god_mode:
		var gcol := Color(1.0, 0.94, 0.25) if (int(_time * 8.0) & 1) == 0 else Color(1.0, 0.62, 0.14)
		draw_rect(Rect2(132.0, 4.0, 34.0, 7.0), Color(0.18, 0.10, 0.02, 0.88))
		_draw_text(134.0, 5.0, "GOD MODE".substr(0, 8), gcol, 1)
	if bgm_muted:
		_draw_text(184.0, 13.0, "MUTE", Color(1.0, 0.45, 0.35), 1)

	# Life mini-plane icons below 1P score (y=13)
	for li in range(maxi(0, lives - 1)):
		var lx: float = 8.0 + float(li) * 11.0
		var ly: float = 13.0
		draw_rect(Rect2(lx + 3.0, ly, 2.0, 7.0), Color(0.82, 0.90, 0.96))
		draw_rect(Rect2(lx, ly + 3.0, 8.0, 2.0), Color(0.66, 0.78, 0.86))
		draw_rect(Rect2(lx + 1.0, ly + 6.0, 6.0, 1.0), Color(0.88, 0.28, 0.22))

	# Boss HP bar (y=22, centered 168px wide)
	if boss_active:
		var bx: float = 28.0
		var by: float = 22.0
		var bw: float = 168.0
		draw_rect(Rect2(bx - 1.0, by - 1.0, bw + 2.0, 6.0), Color(0.06, 0.08, 0.12, 0.90))
		draw_rect(Rect2(bx, by, bw, 4.0), Color(0.24, 0.10, 0.12, 0.90))
		var fill_w: float = roundf(bw * boss_hp_ratio)
		var bar_col := Color(0.98, 0.22, 0.26) if boss_is_form2 else Color(0.98, 0.74, 0.16)
		if fill_w > 0.0:
			draw_rect(Rect2(bx, by, fill_w, 4.0), bar_col)
			draw_rect(Rect2(bx, by, fill_w, 1.0), Color(1.0, 0.96, 0.78))
		# 50% transformation tick mark
		draw_rect(Rect2(bx + bw * 0.5, by - 1.0, 1.0, 6.0), Color(1.0, 1.0, 1.0, 0.85))

	# 2. Bottom arcade bar (y=302..316): Charge Gauge + Bomb stock icons
	var by_bot: float = 306.0
	_draw_text(6.0, by_bot, "LV.%d" % power_level, Color(1.0, 0.88, 0.28), 1)
	# Segmented Psikyo charge meter (16 segments x 3px)
	var gx: float = 26.0
	draw_rect(Rect2(gx - 1.0, by_bot - 1.0, 50.0, 7.0), Color(0.06, 0.08, 0.12, 0.85))
	var lit_segs: int = int(roundf(clampf(charge_ratio, 0.0, 1.0) * 16.0))
	var ready_blink: bool = charge_ratio >= 0.999 and (int(_time * 12.0) & 1) == 0
	for si in range(16):
		var sx: float = gx + float(si) * 3.0
		var col := Color(0.16, 0.20, 0.26)
		if si < lit_segs:
			if ready_blink:
				col = Color(1.0, 1.0, 0.85)
			elif si >= 12:
				col = Color(0.32, 0.92, 1.0)
			elif si >= 6:
				col = Color(1.0, 0.84, 0.22)
			else:
				col = Color(0.32, 0.88, 0.36)
		draw_rect(Rect2(sx, by_bot, 2.0, 5.0), col)

	# Bomb icons (right of charge bar, matching v2_01/v2_03)
	for bi in range(bombs):
		var bx_i: float = 84.0 + float(bi) * 10.0
		draw_rect(Rect2(bx_i, by_bot, 7.0, 5.0), Color(0.18, 0.44, 0.92))
		draw_rect(Rect2(bx_i + 1.0, by_bot + 1.0, 5.0, 2.0), Color(0.56, 0.86, 1.0))
		draw_rect(Rect2(bx_i + 6.0, by_bot + 1.0, 2.0, 3.0), Color(1.0, 0.78, 0.20))

	# Compact tactile buttons on Android/iOS touchscreens (bottom-right, never occludes center playfield)
	if touch_controls:
		# [CHG] button (x=154..184, y=296..314)
		var chg_ready: bool = charge_ratio >= 0.999
		var chg_bg := Color(0.16, 0.56, 0.72, 0.88) if chg_ready else Color(0.08, 0.14, 0.24, 0.78)
		draw_rect(Rect2(152.0, 296.0, 30.0, 18.0), chg_bg)
		draw_rect(Rect2(152.0, 296.0, 30.0, 1.0), Color(0.45, 0.92, 1.0))
		_draw_text(159.0, 302.0, "CHG", Color(1.0, 0.98, 0.85), 1)
		# [BOMB] button (x=186..218, y=296..314)
		draw_rect(Rect2(186.0, 296.0, 32.0, 18.0), Color(0.62, 0.16, 0.12, 0.85))
		draw_rect(Rect2(186.0, 296.0, 32.0, 1.0), Color(1.0, 0.72, 0.24))
		_draw_text(192.0, 302.0, "BOMB", Color(1.0, 0.94, 0.65), 1)

	# 3. Psikyo Stage Clear Result Card (modeled on striker2.mp4 f2_050!)
	if result_active:
		draw_rect(Rect2(20.0, 86.0, 184.0, 118.0), Color(0.04, 0.06, 0.12, 0.90))
		draw_rect(Rect2(20.0, 86.0, 184.0, 2.0), Color(1.0, 0.84, 0.22))
		draw_rect(Rect2(20.0, 202.0, 184.0, 2.0), Color(1.0, 0.84, 0.22))
		_draw_text(64.0, 96.0, "RESULT", Color(1.0, 0.90, 0.28), 2)
		_draw_text(34.0, 118.0, "STAGE " + str(result_data.get("stage", "1-1")) + " CLEAR", Color(0.45, 0.90, 1.0), 1)
		_draw_text(34.0, 134.0, "TIME:  %02d SEC" % int(result_data.get("time", 0)), Color(0.92, 0.96, 1.0), 1)
		_draw_text(34.0, 148.0, "GOLD:  %02d" % int(result_data.get("gold", 0)), Color(1.0, 0.86, 0.28), 1)
		_draw_text(34.0, 162.0, "KILLS: %03d" % int(result_data.get("kills", 0)), Color(0.92, 0.96, 1.0), 1)
		var medal: String = "GOLD MEDAL" if int(result_data.get("kills", 0)) >= 4 else "SILVER MEDAL"
		_draw_text(34.0, 178.0, medal, Color(1.0, 0.94, 0.45), 1)
		_draw_text(34.0, 192.0, "NEXT STAGE...", Color(0.70, 0.82, 0.95), 1)
	elif mission_active:
		# Authentic striker2.mp4 MISSION briefing card (#002, #059, #183, #261)!
		draw_rect(Rect2(16.0, 88.0, 192.0, 108.0), Color(0.05, 0.07, 0.14, 0.92))
		draw_rect(Rect2(16.0, 88.0, 192.0, 2.0), Color(1.0, 0.36, 0.18))
		draw_rect(Rect2(16.0, 194.0, 192.0, 2.0), Color(1.0, 0.84, 0.22))
		_draw_text(44.0, 98.0, "MISSION %d" % int(mission_data.get("num", 1)), Color(1.0, 0.42, 0.18), 2)
		_draw_text(26.0, 118.0, "STAGE " + str(mission_data.get("id", "1-1")) + " " + str(mission_data.get("title", "")), Color(1.0, 0.92, 0.36), 1)
		draw_rect(Rect2(26.0, 128.0, 172.0, 1.0), Color(0.45, 0.72, 1.0, 0.7))
		_draw_text(26.0, 136.0, "TARGET:", Color(1.0, 0.56, 0.24), 1)
		_draw_text(26.0, 148.0, str(mission_data.get("target_name", "")), Color(0.96, 0.98, 1.0), 1)
		_draw_text(26.0, 160.0, str(mission_data.get("target_desc", "")), Color(0.62, 0.86, 1.0), 1)
		_draw_text(26.0, 180.0, "DESTROY ENEMY CORE!", Color(1.0, 0.88, 0.28), 1)
	elif banner_text != "":
		var tw: float = float(banner_text.length() * 8 - 2)
		var tx: float = roundf((float(SpecConfig.VIEWPORT_W) - tw) * 0.5)
		var ty: float = 138.0
		draw_rect(Rect2(16.0, ty - 8.0, float(SpecConfig.VIEWPORT_W) - 32.0, 34.0), Color(0.04, 0.06, 0.12, 0.82))
		var b_col := Color(1.0, 0.28, 0.24) if "WARNING" in banner_text or "OVER" in banner_text else Color(1.0, 0.90, 0.28)
		_draw_text(tx, ty, banner_text, b_col, 2)
		if banner_sub != "":
			var sw: float = float(banner_sub.length() * 4 - 1)
			_draw_text(roundf((float(SpecConfig.VIEWPORT_W) - sw) * 0.5), ty + 15.0, banner_sub, Color(0.88, 0.94, 1.0), 1)

func _draw_text(x0: float, y0: float, text: String, col: Color, scale: int) -> void:
	var s: float = float(scale)
	var step_x: float = 4.0 * s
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
