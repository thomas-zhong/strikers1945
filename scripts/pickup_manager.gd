class_name PickupManager
extends Node2D

const SpecConfig = preload("res://scripts/spec_config.gd")

enum Kind {
	POWER_P = 0,
	GOLD_BAR = 1,
	BOMB_B = 2,
}

# Authentic Strikers 1945 Gold Bar timed score table (striker.mp4 05:52-06:06)
const GOLD_SCORES: Array[int] = [2000, 1000, 500, 200]
const GOLD_CYCLE_DUR: float = 1.6  # full 4-phase shimmer cycle

# Crisp 3x5 arcade pixel font for floating score popups (zero blurry TTF scaling)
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
	"U": ["101", "101", "101", "101", "111"],
	"P": ["111", "101", "111", "100", "100"],
	"+": ["000", "010", "111", "010", "000"],
}

var _items: Array[Dictionary] = []
var _popups: Array[Dictionary] = []
var _tex_p: Texture2D
var _tex_gold: Texture2D
var _tex_b: Texture2D
var _time: float = 0.0

var gold_2000_hits: int = 0
var power_max_4000_hits: int = 0

func configure(textures: Dictionary) -> void:
	_tex_p = textures["item_p"]
	_tex_gold = textures["item_gold"]
	_tex_b = textures["item_b"]
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	z_index = 35

func clear_all() -> void:
	_items.clear()
	_popups.clear()
	queue_redraw()

func spawn_power_p(pos: Vector2) -> void:
	var vx: float = 34.0 if pos.x < float(SpecConfig.VIEWPORT_W) * 0.5 else -34.0
	_items.append({"kind": Kind.POWER_P, "pos": pos, "vel": Vector2(vx, -26.0), "age": 0.0, "bounces": 0})

func spawn_gold_bar(pos: Vector2, start_phase: float = 0.0) -> void:
	_items.append({"kind": Kind.GOLD_BAR, "pos": pos, "vel": Vector2(0.0, SpecConfig.CRUISE_SCROLL_SPEED * 0.65), "age": start_phase, "bounces": 0})

func spawn_bomb_b(pos: Vector2) -> void:
	_items.append({"kind": Kind.BOMB_B, "pos": pos, "vel": Vector2(24.0, -20.0), "age": 0.0, "bounces": 0})

func spawn_popup(pos: Vector2, text: String, col: Color) -> void:
	_popups.append({"pos": pos, "text": text, "col": col, "age": 0.0, "dur": 0.75})

func step(delta: float, player_pos: Vector2, on_collect: Callable) -> void:
	_time += delta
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
			if p.x < 10.0:
				p.x = 10.0; v.x = absf(v.x); it["bounces"] = int(it["bounces"]) + 1
			elif p.x > w - 10.0:
				p.x = w - 10.0; v.x = -absf(v.x); it["bounces"] = int(it["bounces"]) + 1
			if p.y < 24.0 and v.y < 0.0:
				p.y = 24.0; v.y = absf(v.y) * 0.7
			elif p.y > h - 22.0 and int(it["bounces"]) < 4:
				p.y = h - 22.0; v.y = -48.0; it["bounces"] = int(it["bounces"]) + 1
		else:
			p += v * delta

		it["pos"] = p
		it["vel"] = v

		if p.distance_to(player_pos) <= 18.0:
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
	var p_frame: int = int(_time * 8.0) & 1
	for it in _items:
		var p: Vector2 = Vector2(it["pos"]).round()
		match int(it["kind"]):
			Kind.POWER_P:
				draw_texture_rect_region(_tex_p, Rect2(p.x - 7.0, p.y - 7.0, 14.0, 14.0), Rect2(float(p_frame * 14), 0.0, 14.0, 14.0))
			Kind.BOMB_B:
				draw_texture(_tex_b, Vector2(p.x - 7.0, p.y - 7.0))
			Kind.GOLD_BAR:
				var fi: int = int(floorf(fmod(float(it["age"]), GOLD_CYCLE_DUR) / (GOLD_CYCLE_DUR / 4.0))) % 4
				draw_texture_rect_region(_tex_gold, Rect2(p.x - 7.0, p.y - 5.0, 14.0, 10.0), Rect2(float(fi * 14), 0.0, 14.0, 10.0))

	# Draw crisp 3x5 pixel score popups with 1px dark shadow
	for pop in _popups:
		var txt: String = pop["text"]
		var col: Color = pop["col"]
		var base: Vector2 = Vector2(pop["pos"]).round()
		var total_w: int = txt.length() * 4 - 1
		var x0: float = base.x - float(total_w) * 0.5
		for ci in range(txt.length()):
			var ch: String = txt.substr(ci, 1)
			if not GLYPHS.has(ch):
				continue
			var rows: Array = GLYPHS[ch]
			for ry in range(5):
				var row_s: String = rows[ry]
				for rx in range(3):
					if row_s.substr(rx, 1) == "1":
						var gx: float = x0 + float(ci * 4 + rx)
						var gy: float = base.y + float(ry)
						draw_rect(Rect2(gx + 1.0, gy + 1.0, 1.0, 1.0), Color(0.05, 0.06, 0.10, 0.9))
						draw_rect(Rect2(gx, gy, 1.0, 1.0), col)
