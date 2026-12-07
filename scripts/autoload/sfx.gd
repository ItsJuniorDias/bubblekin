extends Node
## Sound effects and music from art/audio. Effects share a small pool of players; music loops and
## changes with a short fade. The sound and music switches are kept on the device.

const MUSIC_DB := -12.0
const POOL := 8
const SETTINGS := "user://settings.cfg"

var sound_on := true
var music_on := true
var _players: Array[AudioStreamPlayer] = []
var _music: AudioStreamPlayer
var _music_tween: Tween
var _cache := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	for i in POOL:
		var player := AudioStreamPlayer.new()
		add_child(player)
		_players.append(player)
	_music = AudioStreamPlayer.new()
	_music.volume_db = MUSIC_DB
	_music.finished.connect(_music.play)
	add_child(_music)
	var config := ConfigFile.new()
	if config.load(SETTINGS) == OK:
		sound_on = bool(config.get_value("audio", "sound", true))
		music_on = bool(config.get_value("audio", "music", true))


## Quits once the audio server has let go of every playback, so none is left over at exit. The
## window's close button comes here too.
func quit_quietly() -> void:
	if _music_tween:
		_music_tween.kill()
	for player: AudioStreamPlayer in _players + [_music]:
		player.stop()
	await get_tree().create_timer(0.15, true, false, true).timeout
	get_tree().quit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		quit_quietly()


func set_sound(on: bool) -> void:
	sound_on = on
	_keep()


func set_music(on: bool) -> void:
	music_on = on
	if not on:
		_music.stop()
	elif _music.stream and not _music.playing:
		_music.volume_db = MUSIC_DB
		_music.play()
	_keep()


func _keep() -> void:
	var config := ConfigFile.new()
	config.set_value("audio", "sound", sound_on)
	config.set_value("audio", "music", music_on)
	var error := config.save(SETTINGS)
	if error != OK:
		push_warning("Could not keep the sound settings: %s" % error_string(error))


func play(id: String, pitch: float = 1.0, volume_db: float = 0.0) -> void:
	if not sound_on:
		return
	var stream := _stream(id)
	if stream == null:
		return
	for player in _players:
		if not player.playing:
			player.stream = stream
			player.pitch_scale = pitch
			player.volume_db = volume_db
			player.play()
			return


func music(id: String) -> void:
	var stream := _stream(id)
	if stream == null or (_music.stream == stream and _music.playing):
		return
	if _music_tween:
		_music_tween.kill()
	_music_tween = create_tween()
	if _music.playing:
		_music_tween.tween_property(_music, "volume_db", -40.0, 0.6)
	_music_tween.tween_callback(func() -> void:
		_music.stream = stream
		_music.volume_db = -40.0
		if music_on:
			_music.play())
	_music_tween.tween_property(_music, "volume_db", MUSIC_DB, 0.8)


func _stream(id: String) -> AudioStream:
	if not _cache.has(id):
		var path := "res://assets/audio/%s.wav" % id
		_cache[id] = load(path) if ResourceLoader.exists(path) else null
	return _cache[id]
