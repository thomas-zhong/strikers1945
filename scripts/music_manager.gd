class_name MusicManager
extends Node

const TRACK_PATHS: Dictionary = {
	"stage1": "res://assets/bgm/bgm_stage1.ogg",
	"stage2": "res://assets/bgm/bgm_stage2.ogg",
	"stage3": "res://assets/bgm/bgm_stage3.ogg",
	"stage4": "res://assets/bgm/bgm_stage4.ogg",
	"stage5": "res://assets/bgm/bgm_stage5.ogg",
	"stage6": "res://assets/bgm/bgm_stage6.ogg",
	"stage7": "res://assets/bgm/bgm_stage7.ogg",
	"stage8": "res://assets/bgm/bgm_stage8.ogg",
	"boss": "res://assets/bgm/bgm_boss.ogg",
	"final_boss": "res://assets/bgm/bgm_final_boss.ogg",
	"clear": "res://assets/bgm/bgm_clear.ogg",
}

var _streams: Dictionary = {}
var _p_a: AudioStreamPlayer
var _p_b: AudioStreamPlayer
var _active_is_a: bool = true
var _fade_t: float = 1.0
var _fade_dur: float = 0.5
var _silent_mode: bool = false

var muted: bool = false
var current_track: String = ""
var loaded_count: int = 0
var tracks_played: Array[String] = []

const TARGET_DB: float = -7.0
const SILENT_DB: float = -50.0

func configure(headless_silent: bool = false) -> void:
	_silent_mode = headless_silent
	_p_a = AudioStreamPlayer.new()
	_p_b = AudioStreamPlayer.new()
	_p_a.volume_db = SILENT_DB
	_p_b.volume_db = SILENT_DB
	add_child(_p_a)
	add_child(_p_b)

	loaded_count = 0
	for k in TRACK_PATHS.keys():
		var res_p: String = str(TRACK_PATHS[k])
		var st: AudioStream = null
		if ResourceLoader.exists(res_p):
			var loaded := load(res_p)
			if loaded is AudioStream:
				st = loaded
		if st == null:
			var bytes := FileAccess.get_file_as_bytes(res_p)
			if bytes.size() > 0:
				st = AudioStreamOggVorbis.load_from_buffer(bytes)
		if st != null:
			if st is AudioStreamOggVorbis:
				(st as AudioStreamOggVorbis).loop = (k != "clear")
			_streams[k] = st
			loaded_count += 1

func play_track(track_key: String, fade_sec: float = 0.45) -> void:
	if not _streams.has(track_key):
		return
	if current_track == track_key and _fade_t >= 1.0:
		return
	current_track = track_key
	if not tracks_played.has(track_key):
		tracks_played.append(track_key)
	if _silent_mode:
		return

	_active_is_a = not _active_is_a
	var incoming: AudioStreamPlayer = _p_a if _active_is_a else _p_b
	incoming.stream = _streams[track_key]
	incoming.volume_db = SILENT_DB
	incoming.play()
	_fade_dur = maxf(0.05, fade_sec)
	_fade_t = 0.0

func toggle_mute() -> bool:
	muted = not muted
	_apply_volumes()
	return muted

func step(delta: float) -> void:
	if _silent_mode:
		return
	if _fade_t < 1.0:
		_fade_t = minf(1.0, _fade_t + delta / _fade_dur)
		_apply_volumes()

func _apply_volumes() -> void:
	if _silent_mode:
		return
	var incoming: AudioStreamPlayer = _p_a if _active_is_a else _p_b
	var outgoing: AudioStreamPlayer = _p_b if _active_is_a else _p_a
	if muted:
		incoming.volume_db = SILENT_DB
		outgoing.volume_db = SILENT_DB
		return
	incoming.volume_db = lerpf(SILENT_DB, TARGET_DB, _fade_t)
	outgoing.volume_db = lerpf(TARGET_DB, SILENT_DB, _fade_t)
	if _fade_t >= 1.0 and outgoing.playing:
		outgoing.stop()
