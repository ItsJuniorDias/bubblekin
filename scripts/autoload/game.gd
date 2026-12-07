extends Node
## The one writer of the save. Gameplay commands advance the simulation and save before they
## announce changes. StoreKit grants commit the transaction ID together with the new balance.

signal changed
signal event(data: Dictionary)

const SAVE_PATH := "user://save.json"
const AUTOSAVE_SECONDS := 15.0

var sim: PetSim
## Debug builds can push the clock forward to watch needs drain.
var time_offset := 0.0
var _since_save := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	sim = _load()
	var offline := sim.advance(now())
	_save(sim.data)
	var timer := Timer.new()
	timer.wait_time = 1.0
	timer.timeout.connect(tick)
	add_child(timer)
	timer.start()
	_announce.call_deferred(offline)


func now() -> float:
	return Time.get_unix_time_from_system() + time_offset


func tick() -> void:
	var events := sim.advance(now())
	_since_save += 1.0
	if _since_save >= AUTOSAVE_SECONDS or not events.is_empty():
		_save(sim.data)
	_announce(events)


func perform(command: String, args: Dictionary = {}) -> Dictionary:
	var result := sim.perform(command, args, now())
	_save(sim.data)
	_announce(result.events)
	return result


## The StoreKit bridge can finish a verified transaction only after this returns true.
func credit_store_purchase(transaction_id: String, coins: int) -> bool:
	if sim == null or transaction_id.is_empty() or coins <= 0:
		return false
	if sim.data.store_purchases.has(transaction_id):
		return true
	var updated := sim.data.duplicate(true)
	updated.wallet.coins = sim.coins() + sim.store_grant(coins)
	updated.store_purchases[transaction_id] = true
	updated.revision = int(updated.revision) + 1
	if not _save(updated):
		return false
	sim.data = updated
	changed.emit()
	return true


func skip(seconds: float) -> void:
	time_offset += seconds
	tick()


func reset() -> void:
	time_offset = 0.0
	var store_purchases: Dictionary = sim.data.store_purchases
	sim = PetSim.fresh(now(), randi())
	sim.data.store_purchases = store_purchases
	_save(sim.data)
	changed.emit()


func _announce(events: Array) -> void:
	for item: Dictionary in events:
		event.emit(item)
	changed.emit()


func _load() -> PetSim:
	if FileAccess.file_exists(SAVE_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
		if parsed is Dictionary:
			var loaded := PetSim.from_save(parsed, now())
			if loaded != null:
				return loaded
		push_warning("Could not read %s; keeping it as save.bad.json and starting over." % SAVE_PATH)
		DirAccess.copy_absolute(_path(SAVE_PATH), _path("user://save.bad.json"))
	return PetSim.fresh(now(), randi())


## A temporary file keeps the old save intact until its complete replacement is ready.
func _save(data: Dictionary) -> bool:
	var temporary := SAVE_PATH + ".tmp"
	var file := FileAccess.open(temporary, FileAccess.WRITE)
	if file == null:
		push_warning("Could not write the save: %s" % error_string(FileAccess.get_open_error()))
		return false
	var contents := JSON.stringify(data, "", false, true)
	var written := file.store_string(contents)
	file.close()
	# A buffered write may fail on close even when store_string reported success.
	if not written or FileAccess.get_file_as_string(temporary) != contents:
		push_warning("Could not write the complete save.")
		return false
	var error := DirAccess.rename_absolute(_path(temporary), _path(SAVE_PATH))
	if error != OK:
		push_warning("Could not replace the save: %s" % error_string(error))
		return false
	_since_save = 0.0
	return true


func _path(path: String) -> String:
	return ProjectSettings.globalize_path(path)


func _notification(what: int) -> void:
	if sim == null:
		return
	match what:
		NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			_save(sim.data)
		NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN:
			tick()
