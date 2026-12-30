class_name MenuOverlay
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const HudScript = preload("res://scripts/hud_layer.gd")

var mode: String = "TITLE" # "TITLE", "SELECT", "NONE"
var selected_idx: int = 1
var god_mode: bool = false
var bgm_muted: bool = false
var _fighters: Array[Dictionary] = []
var _sheets: Array[Texture2D] = []
var _t: float = 0.0

func configure(fighters: Array[Dictionary], sheets: Array[Texture2D]) -> void:
	_fighters = fighters
	_sheets = sheets
	z_index = SpecConfig.Z_HUD + 10
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

func update_menu(m: String, sel: int, god: bool, muted: bool, delta: float) -> void:
	mode = m
	selected_idx = sel
	god_mode = god
	bgm_muted = muted
	_t += delta
	visible = (mode != "NONE")
	if visible:
		queue_redraw()

func _draw() -> void:
	if mode == "TITLE":
		_draw_title()
	elif mode == "SELECT":
		_draw_select()

func _draw_title() -> void:
	# Deep sky gradient veil over live scrolling ocean + drifting clouds (matching 00_title_screen.png)
	draw_rect(Rect2(0.0, 0.0, 224.0, 145.0), Color(0.04, 0.12, 0.34, 0.72))
	draw_rect(Rect2(0.0, 145.0, 224.0, 175.0), Color(0.02, 0.06, 0.16, 0.48))

	# Top arcade credit line
	_draw_text(10.0, 8.0, "1P:0000000", Color(1.0, 0.86, 0.28), 1)
	_draw_text(142.0, 8.0, "CREDIT 09", Color(0.86, 0.94, 1.0), 1)

	# Bold Chrome-Silver + Crimson-Outlined "STRIKERS" / "1945" Arcade Logo
	_draw_chrome_logo(14.0, 38.0, "STRIKERS", 6)
	# Metallic divider bar with red outline
	draw_rect(Rect2(12.0, 74.0, 200.0, 5.0), Color(0.76, 0.10, 0.10))
	draw_rect(Rect2(13.0, 75.0, 198.0, 3.0), Color(0.88, 0.94, 1.0))
	draw_rect(Rect2(13.0, 75.0, 198.0, 1.0), Color(1.0, 1.0, 1.0))
	_draw_chrome_logo(44.0, 84.0, "1945", 8)

	# Subtitle plate
	draw_rect(Rect2(18.0, 134.0, 188.0, 18.0), Color(0.05, 0.08, 0.18, 0.82))
	draw_rect(Rect2(18.0, 134.0, 188.0, 1.0), Color(0.38, 0.72, 1.0, 0.85))
	draw_rect(Rect2(18.0, 151.0, 188.0, 1.0), Color(0.38, 0.72, 1.0, 0.85))
	_draw_text(30.0, 140.0, "8 STAGES  6 AIRCRAFT  OPL4", Color(0.78, 0.92, 1.0), 1)

	# Formation preview silhouette strip (3 iconic planes flying across mid-screen)
	if _sheets.size() >= 6:
		var preview_ids := [0, 1, 5]
		var xs := [56.0, 112.0, 168.0]
		var ys := [176.0, 166.0, 176.0]
		for i in range(3):
			var tex: Texture2D = _sheets[preview_ids[i]]
			var bob: float = roundf(sin(_t * 3.0 + float(i) * 1.2) * 3.0)
			draw_texture_rect_region(tex, Rect2(xs[i] - 14.0, ys[i] + bob, 28.0, 32.0), Rect2(56.0, 0.0, 28.0, 32.0))

	# Blinking PRESS START arcade call-to-action
	if (int(_t * 3.2) & 1) == 0:
		_draw_text(36.0, 218.0, "PRESS SPACE START", Color(1.0, 0.92, 0.28), 2)
	else:
		_draw_text(36.0, 218.0, "PRESS SPACE START", Color(1.0, 0.56, 0.16), 2)

	# Interactive Toggle Box: God Mode + BGM
	draw_rect(Rect2(18.0, 242.0, 188.0, 38.0), Color(0.04, 0.07, 0.14, 0.86))
	draw_rect(Rect2(18.0, 242.0, 188.0, 1.0), Color(0.95, 0.80, 0.24, 0.75))
	var god_str: String = "ON  [INVINCIBLE]" if god_mode else "OFF [NORMAL]"
	var god_col := Color(1.0, 0.92, 0.26) if god_mode else Color(0.70, 0.78, 0.88)
	_draw_text(26.0, 249.0, "[G] GOD MODE: " + god_str, god_col, 1)
	var bgm_str: String = "MUTE" if bgm_muted else "ON  [OPL4]"
	var bgm_col := Color(1.0, 0.45, 0.35) if bgm_muted else Color(0.42, 0.92, 0.62)
	_draw_text(26.0, 263.0, "[M] BGM AUDIO: " + bgm_str, bgm_col, 1)

	# Controls footer
	_draw_text(16.0, 290.0, "WASD/ARROWS:MOVE  Z/SPC:FIRE", Color(0.78, 0.86, 0.96), 1)
	_draw_text(26.0, 302.0, "X:BOMB  HOLD:CHG  C:SWAP", Color(0.62, 0.74, 0.88), 1)

func _draw_select() -> void:
	# Authentic Psikyo Royal-Blue Aircraft Select layout (modeled on 01_select_6planes_p51.png!)
	draw_rect(Rect2(0.0, 0.0, 224.0, 134.0), Color(0.04, 0.10, 0.36, 0.94))
	draw_rect(Rect2(0.0, 134.0, 224.0, 96.0), Color(0.08, 0.14, 0.26, 0.52))
	draw_rect(Rect2(0.0, 230.0, 224.0, 90.0), Color(0.04, 0.10, 0.36, 0.95))
	draw_rect(Rect2(0.0, 133.0, 224.0, 2.0), Color(0.46, 0.76, 1.0))
	draw_rect(Rect2(0.0, 229.0, 224.0, 2.0), Color(0.46, 0.76, 1.0))

	# Top Header
	_draw_text(8.0, 6.0, "SELECT AIRCRAFT", Color(1.0, 0.88, 0.28), 2)
	if god_mode:
		draw_rect(Rect2(174.0, 5.0, 44.0, 11.0), Color(0.10, 0.07, 0.02, 0.94))
		draw_rect(Rect2(174.0, 5.0, 44.0, 1.0), Color(1.0, 0.88, 0.24))
		draw_rect(Rect2(174.0, 15.0, 44.0, 1.0), Color(1.0, 0.88, 0.24))
		_draw_text(184.0, 8.0, "GOD ON", Color(1.0, 0.94, 0.28), 1)
	else:
		_draw_text(170.0, 8.0, "[G] GOD", Color(0.62, 0.76, 0.94), 1)

	if _fighters.is_empty():
		return
	var f: Dictionary = _fighters[selected_idx]
	var tex: Texture2D = _sheets[selected_idx]

	# Left Showcase Panel: 3x NEAREST zoomed live banking preview (84x96 px, zero mixels!)
	draw_rect(Rect2(8.0, 26.0, 92.0, 100.0), Color(0.02, 0.06, 0.20, 0.85))
	draw_rect(Rect2(8.0, 26.0, 92.0, 1.0), Color(0.32, 0.64, 0.96))
	draw_rect(Rect2(8.0, 125.0, 92.0, 1.0), Color(0.32, 0.64, 0.96))
	var bank_cycle := [2, 2, 1, 2, 3, 2]
	var bframe: int = bank_cycle[int(_t * 2.2) % bank_cycle.size()]
	draw_texture_rect_region(tex, Rect2(12.0, 28.0, 84.0, 96.0), Rect2(float(bframe * 28), 0.0, 28.0, 32.0))
	_draw_text(12.0, 117.0, str(f["nation"]), Color(1.0, 0.86, 0.28), 1)

	# Right Spec Panel: Name, Weapons, Charge Duration
	_draw_text(106.0, 28.0, str(f["name"]), Color(1.0, 0.94, 0.42), 1)
	draw_rect(Rect2(106.0, 36.0, 110.0, 1.0), Color(0.45, 0.75, 1.0, 0.70))
	_draw_text(106.0, 42.0, "SUB:", Color(0.54, 0.82, 1.0), 1)
	_draw_text(106.0, 50.0, str(f["missile_label"]), Color(0.96, 0.98, 1.0), 1)
	_draw_text(106.0, 62.0, "CHG: %.1fS" % float(f["charge_dur"]), Color(0.54, 0.82, 1.0), 1)
	_draw_text(106.0, 70.0, str(f["charge_label"]), Color(0.42, 0.96, 0.82), 1)
	_draw_text(106.0, 82.0, "BOMB:", Color(0.54, 0.82, 1.0), 1)
	_draw_text(106.0, 90.0, str(f["bomb_label"]), Color(1.0, 0.62, 0.30), 1)

	# Extra note for special highlight
	var tip: String = ""
	match str(f["id"]):
		"P-38":     tip = "FAST 0.5S LOCK"
		"P-51":     tip = "SHIELD CLEARS BULLET"
		"SPITFIRE": tip = "BURN MISSILE + FLAME"
		"BF-109":   tip = "AUTO-AIM BOSS KILLER"
		"ZERO":     tip = "MAX POINT-BLANK DPS!"
		"SHINDEN":  tip = "MAX CHG + KATANA!"
	_draw_text(106.0, 112.0, tip, Color(1.0, 0.86, 0.36), 1)

	# Middle Empirical Performance Bars Panel (directly from striker.mp4 05:27 damage table!)
	draw_rect(Rect2(12.0, 142.0, 200.0, 78.0), Color(0.03, 0.06, 0.16, 0.84))
	draw_rect(Rect2(12.0, 142.0, 200.0, 1.0), Color(0.95, 0.80, 0.28, 0.70))
	_draw_text(20.0, 148.0, "COMBAT RATING (STRIKER.MP4)", Color(0.76, 0.88, 1.0), 1)
	_draw_stat_bar(20.0, 162.0, "FIRE", int(f["stat_fire"]), Color(0.32, 0.92, 0.44))
	_draw_stat_bar(20.0, 175.0, "SUB ", int(f["stat_sub"]),  Color(0.32, 0.82, 1.0))
	_draw_stat_bar(20.0, 188.0, "CHG ", int(f["stat_chg"]),  Color(1.0, 0.82, 0.24))
	_draw_stat_bar(20.0, 201.0, "BOMB", int(f["stat_bomb"]), Color(1.0, 0.34, 0.28))

	# Bottom 6-Fighter Roster Strip (exact 01_select_6planes_p51.png layout!)
	for i in range(_fighters.size()):
		var cx: float = 20.0 + float(i) * 36.5
		var cy: float = 266.0
		var is_sel: bool = (i == selected_idx)
		if is_sel:
			# Flashing 1P label + crisp selection brackets
			var bcol := Color(1.0, 0.92, 0.28) if (int(_t * 8.0) & 1) == 0 else Color(0.36, 0.92, 1.0)
			_draw_text(cx - 5.0, 236.0, "1P", bcol, 1)
			draw_rect(Rect2(cx - 17.0, cy - 19.0, 34.0, 38.0), Color(0.14, 0.28, 0.68, 0.55))
			# 4 corner brackets
			draw_rect(Rect2(cx - 17.0, cy - 19.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx - 17.0, cy - 19.0, 2.0, 7.0), bcol)
			draw_rect(Rect2(cx + 10.0, cy - 19.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx + 15.0, cy - 19.0, 2.0, 7.0), bcol)
			draw_rect(Rect2(cx - 17.0, cy + 17.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx - 17.0, cy + 12.0, 2.0, 7.0), bcol)
			draw_rect(Rect2(cx + 10.0, cy + 17.0, 7.0, 2.0), bcol)
			draw_rect(Rect2(cx + 15.0, cy + 12.0, 2.0, 7.0), bcol)
		var stex: Texture2D = _sheets[i]
		draw_texture_rect_region(stex, Rect2(roundf(cx - 14.0), roundf(cy - 16.0), 28.0, 32.0), Rect2(56.0, 0.0, 28.0, 32.0))

	# Bottom instructions
	_draw_text(10.0, 294.0, "LEFT/RIGHT:PICK  SPACE:PLAY", Color(1.0, 0.92, 0.36), 1)
	_draw_text(16.0, 306.0, "G:GOD MODE  M:BGM  ESC:BACK", Color(0.72, 0.84, 0.96), 1)

func _draw_stat_bar(x0: float, y0: float, label: String, val: int, col: Color) -> void:
	_draw_text(x0, y0 + 1.0, label, Color(0.90, 0.94, 1.0), 1)
	var bx: float = x0 + 26.0
	for s in range(10):
		var sx: float = bx + float(s) * 14.0
		var c := col if s < val else Color(0.14, 0.18, 0.28)
		draw_rect(Rect2(sx, y0, 11.0, 7.0), c)
		if s < val:
			draw_rect(Rect2(sx, y0, 11.0, 2.0), Color(1.0, 1.0, 1.0, 0.45))

func _draw_chrome_logo(x0: float, y0: float, text: String, scale: int) -> void:
	var s: float = float(scale)
	var step_x: float = 4.0 * s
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
					# Crimson arcade outline + drop shadow
					draw_rect(Rect2(gx - 1.0, gy - 1.0, s + 2.0, s + 2.0), Color(0.78, 0.10, 0.10))
					# Brushed chrome horizontal gradient per row
					var shade := Color(0.92, 0.95, 0.98) if (ry == 0 or ry == 2) else (Color(0.68, 0.74, 0.80) if ry == 1 else Color(0.56, 0.62, 0.70))
					draw_rect(Rect2(gx, gy, s, s), shade)
					draw_rect(Rect2(gx, gy, s, 1.0), Color(1.0, 1.0, 1.0, 0.85))

func _draw_text(x0: float, y0: float, text: String, col: Color, scale: int) -> void:
	var s: float = float(scale)
	var step_x: float = 4.0 * s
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
