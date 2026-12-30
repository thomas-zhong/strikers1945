class_name PickupManager
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")
const HudScript = preload("res://scripts/hud_layer.gd")

enum Kind {
	POWER_P = 0,
	GOLD_BAR = 1,
	BOMB_B = 2,
}

# Authentic Strikers 1945 Gold Bar timed score table (striker.mp4 05:52-06:06)
const GOLD_SCORES: Array[int] = [2000, 1000, 500, 200]
const GOLD_CYCLE_DUR: float = 1.6

var _items: Array[Dictionary] = []
var _popups: Array[Dictionary] = []
var _tex_p: Texture2D
var _tex_gold: Texture2D
var _tex_b: Texture2D
var _tex_font: Texture2D = null
var _hd_font: Font = null
var _time: float = 0.0
var _was_non_empty: bool = false

var gold_2000_hits: int = 0
var power_max_4000_hits: int = 0
var bomb_max_10000_hits: int = 0

func configure(textures: Dictionary) -> void:
	_tex_p = textures["item_p"]
	_tex_gold = textures["item_gold"]
	_tex_b = textures["item_b"]
	_tex_font = textures.get("font_atlas", null)
	_hd_font = textures.get("hd_font", null)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	z_index = 35

func clear_all() -> void:
	_items.clear()
	_popups.clear()
	if _was_non_empty:
		_was_non_empty = false
		queue_redraw()

func get_item_count() -> int:
	return _items.size()

func spawn_power_p(pos: Vector2, vx_override: float = 0.0) -> void:
	var vx: float = vx_override if absf(vx_override) > 0.1 else (34.0 if pos.x < float(SpecConfig.VIEWPORT_W) * 0.5 else -34.0)
	_items.append({"kind": Kind.POWER_P, "pos": pos, "vel": Vector2(vx, -36.0), "age": 0.0, "bounces": 0})

func spawn_gold_bar(pos: Vector2, start_phase: float = 0.0) -> void:
	_items.append({"kind": Kind.GOLD_BAR, "pos": pos, "vel": Vector2(0.0, SpecConfig.CRUISE_SCROLL_SPEED * 0.65), "age": start_phase, "bounces": 0})

func spawn_bomb_b(pos: Vector2) -> void:
	_items.append({"kind": Kind.BOMB_B, "pos": pos, "vel": Vector2(24.0, -28.0), "age": 0.0, "bounces": 0})

func spawn_popup(pos: Vector2, text: String, col: Color) -> void:
	_popups.append({"pos": pos, "text": text, "col": col, "age": 0.0, "dur": 0.85})

func step(delta: float, player_pos: Vector2, on_collect: Callable) -> void:
	_time += delta
	if _items.is_empty() and _popups.is_empty():
		if _was_non_empty:
			_was_non_empty = false
			queue_redraw()
		return
	_was_non_empty = true
	var w: float = float(SpecConfig.VIEWPORT_W)
	var h: float = float(SpecConfig.VIEWPORT_H)

	for i in range(_items.size() - 1, -1, -1):
		var it: Dictionary = _items[i]
		it["age"] = float(it["age"]) + delta
		var p: Vector2 = it["pos"]
		var v: Vector2 = it["vel"]

		if int(it["kind"]) == Kind.POWER_P or int(it["kind"]) == Kind.BOMB_B:
			v.y = minf(52.0, v.y + 42.0 * delta)
			p += v * delta
			if p.x < 12.0:
				p.x = 12.0; v.x = absf(v.x); it["bounces"] = int(it["bounces"]) + 1
			elif p.x > w - 12.0:
				p.x = w - 12.0; v.x = -absf(v.x); it["bounces"] = int(it["bounces"]) + 1
			if p.y < 24.0 and v.y < 0.0:
				p.y = 24.0; v.y = absf(v.y) * 0.7
			elif p.y > h - 24.0 and int(it["bounces"]) < 4:
				p.y = h - 24.0; v.y = -48.0; it["bounces"] = int(it["bounces"]) + 1
		else:
			p += v * delta

		it["pos"] = p
		it["vel"] = v

		if p.distance_to(player_pos) <= 19.0:
			var k: int = int(it["kind"])
			var gold_pts: int = 0
			if k == Kind.GOLD_BAR:
				var phase_idx: int = int(floorf(fmod(float(it["age"]), GOLD_CYCLE_DUR) / (GOLD_CYCLE_DUR / 4.0))) % 4
				gold_pts = GOLD_SCORES[phase_idx]
				if gold_pts == 2000:
					gold_2000_hits += 1
				var col := Color(1.0, 0.98, 0.72) if gold_pts == 2000 else Color(1.0, 0.82, 0.30)
				spawn_popup(p + Vector2(0.0, -8.0), str(gold_pts), col)
			on_collect.call(k, gold_pts, p)
			_items.remove_at(i)
			continue

		if p.y > h + 20.0 or p.y < -30.0:
			_items.remove_at(i)

	for j in range(_popups.size() - 1, -1, -1):
		var pop: Dictionary = _popups[j]
		pop["age"] = float(pop["age"]) + delta
		pop["pos"] = Vector2(pop["pos"]) + Vector2(0.0, -22.0 * delta)
		if float(pop["age"]) >= float(pop["dur"]):
			_popups.remove_at(j)

	queue_redraw()

func _draw() -> void:
	var sc: float = SpecConfig.ASSET_SCALE
	var f4: int = int(_time * 8.0) % 4
	for it in _items:
		var p: Vector2 = Vector2(it["pos"])
		match int(it["kind"]):
			Kind.POWER_P:
				draw_texture_rect_region(_tex_p, Rect2(p.x - 11.0, p.y - 8.0, 22.0, 16.0), Rect2(float(f4 * 22) * sc, 0.0, 22.0 * sc, 16.0 * sc))
			Kind.BOMB_B:
				draw_texture_rect_region(_tex_b, Rect2(p.x - 11.0, p.y - 8.0, 22.0, 16.0), Rect2(float(f4 * 22) * sc, 0.0, 22.0 * sc, 16.0 * sc))
			Kind.GOLD_BAR:
				var fi: int = int(floorf(fmod(float(it["age"]), GOLD_CYCLE_DUR) / (GOLD_CYCLE_DUR / 4.0))) % 4
				draw_texture_rect_region(_tex_gold, Rect2(p.x - 8.0, p.y - 5.5, 16.0, 11.0), Rect2(float(fi * 16) * sc, 0.0, 16.0 * sc, 11.0 * sc))

	# Crisp native HD MSDF score/POWER UP/1UP/COMBO popups!
	if _hd_font != null:
		var fsz: int = 8
		var sh_col := Color(0.04, 0.05, 0.10, 0.94)
		for pop in _popups:
			var txt: String = str(pop["text"]).to_upper()
			var col: Color = pop["col"]
			var base: Vector2 = Vector2(pop["pos"])
			var sz: Vector2 = _hd_font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz)
			var x0: float = clampf(base.x - sz.x * 0.5, 4.0, float(SpecConfig.VIEWPORT_W) - sz.x - 4.0)
			var by: float = base.y + 6.0
			draw_string(_hd_font, Vector2(x0 + 0.8, by + 0.8), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, sh_col)
			draw_string(_hd_font, Vector2(x0, by), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, col)
		return
	if _tex_font != null:
		var sh_col := Color(0.05, 0.06, 0.10, 0.92)
		for pop in _popups:
			var txt: String = str(pop["text"]).to_upper()
			var col: Color = pop["col"]
			var base: Vector2 = Vector2(pop["pos"]).round()
			var total_w: int = txt.length() * 4 - 1
			var x0: float = clampf(base.x - float(total_w) * 0.5, 4.0, float(SpecConfig.VIEWPORT_W) - float(total_w) - 4.0)
			for ci in range(txt.length()):
				var code: int = txt.unicode_at(ci)
				if code <= 32 or code > 95:
					continue
				var src := Rect2(float((code - 32) * 4), 0.0, 3.0, 5.0)
				var gx: float = x0 + float(ci * 4)
				draw_texture_rect_region(_tex_font, Rect2(gx + 1.0, base.y + 1.0, 3.0, 5.0), src, sh_col)
				draw_texture_rect_region(_tex_font, Rect2(gx, base.y, 3.0, 5.0), src, col)
		return
	for pop in _popups:
		var txt: String = str(pop["text"]).to_upper()
		var col: Color = pop["col"]
		var base: Vector2 = Vector2(pop["pos"]).round()
		var total_w: int = txt.length() * 4 - 1
		var x0: float = clampf(base.x - float(total_w) * 0.5, 4.0, float(SpecConfig.VIEWPORT_W) - float(total_w) - 4.0)
		for ci in range(txt.length()):
			var ch: String = txt.substr(ci, 1)
			if not HudScript.GLYPHS.has(ch):
				continue
			var rows: Array = HudScript.GLYPHS[ch]
			for ry in range(5):
				var row_s: String = rows[ry]
				for rx in range(3):
					if row_s.substr(rx, 1) == "1":
						var gx: float = x0 + float(ci * 4 + rx)
						var gy: float = base.y + float(ry)
						draw_rect(Rect2(gx + 1.0, gy + 1.0, 1.0, 1.0), Color(0.05, 0.06, 0.10, 0.92))
						draw_rect(Rect2(gx, gy, 1.0, 1.0), col)
