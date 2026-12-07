class_name RoomWorld
extends Node3D
## The cottage: four Blender rooms side by side, a diorama camera that glides between them,
## the pet, and everything the player can tap. Care goes through Game.perform; this node only
## presents what the simulation decided.

signal room_changed(room: String)
signal plate_requested(plate: int)
signal feedback(result: Dictionary, at: Vector3)
signal bath_changed(phase: String, progress: float)

const ROOMS := ["den", "kitchen", "bath", "loft"]
const SPACING := 14.0
## Messes shrink away to this scale when scooped: never zero, which physics refuses.
const POP_SCALE := 0.02
const MODEL_PATH := "res://assets/rooms/blender/%s.glb"
const CAMERA_OFFSET := {"den": 0.38, "kitchen": 0.19, "bath": 0.58, "loft": 0.25}
const MESS_MARKERS := ["MessA", "MessB", "MessC"]
const DISH_SIDES := ["left", "right"]
## How high food sits above its dish.
const FOOD_Y := 0.085
## How long the camera takes to glide to another room.
const GLIDE := 0.65
## Daylight pairs a warm key with cool sky fill. The rim light draws the pet's outline.
const DAY := {
	"key_from": Vector3(-4.4, 6.8, 4.5), "key_color": Color("FFF0DA"), "key_energy": 1.02,
	"shadow_blur": 2.1, "rim_color": Color("FFF4EB"), "rim_energy": 0.55,
	"sky_top": Color("EDF3FF"), "sky_horizon": Color("E3EBF1"), "sky_bottom": Color("B2A9C6"),
	"ambient_energy": 0.48, "exposure": 1.27, "saturation": 1.23,
}
const NIGHT := {
	"key_from": Vector3(-3.1, 7.0, 5.6), "key_color": Color("B9C3FF"), "key_energy": 0.95 / 3.0,
	"shadow_blur": 1.5, "rim_color": Color("B9C3FF"), "rim_energy": 0.35,
	"sky_top": Color("8E95C8"), "sky_horizon": Color("6E6A9A"), "sky_bottom": Color("4A3F66"),
	"ambient_energy": 0.55, "exposure": 1.35, "saturation": 1.25,
}

var room := "den"
## "" when not bathing, then "scrub", "rinse" and "rinsing".
var bath_phase := ""
var scrub := 0.0
## True while a scripted moment (the potty, leaving the tub) runs; taps wait for it.
var busy := false
var pet: Pet
var camera: Camera3D
var effects: Effects
var ambience: Ambience

var _rooms := {}
var _loft_night: Node3D
var _room_animations: Dictionary[String, AnimationPlayer] = {}
var _active_room_animation: AnimationPlayer
var _mess_model: PackedScene
var _environment: Environment
var _light: DirectionalLight3D
var _rim: DirectionalLight3D
var _den_daylight: Node3D
var _sky: ProceduralSkyMaterial
var _plates: Array[Dictionary] = []
var _messes: Array[Node3D] = []
var _asleep := false
## The rooms wear their Christmas pieces while the Christmas Market is open.
var _christmas := false
var _pressing := false
var _press_position := Vector2.ZERO
var _press_id := ""
var _dragged := 0.0
var _glide: Tween
var _toy_bounce: Tween
## The player's Reduce Motion setting: no camera glides, bounces or drifting (art bible, section 12).
var _reduced_motion := false
var _wash_cooldown := 0.0
var _snooze_left := 1.0


func _ready() -> void:
	_reduced_motion = ReduceMotion.enabled()
	_build_environment()
	ambience = Ambience.new()
	ambience.reduced_motion = _reduced_motion
	add_child(ambience)
	for i in ROOMS.size():
		_rooms[ROOMS[i]] = _add_room(ROOMS[i], Vector3(i * SPACING, 0, 0))
	_build_den_daylight(_rooms.den)
	_loft_night = _add_room("loft-night", origin("loft"))
	_loft_night.visible = false
	_dress_rooms(Catalog.christmas_active(Game.now()))
	_mess_model = load(MODEL_PATH % "mess")
	_build_hotspots()
	_build_dishes()
	camera = Camera3D.new()
	camera.near = 0.05
	camera.far = 60.0
	add_child(camera)
	camera.make_current()
	pet = Pet.new()
	pet.reduced_motion = _reduced_motion
	add_child(pet)
	var pet_area := _area("pet", "", Vector3(1.35, 1.3, 1.15), Transform3D(Basis.IDENTITY, Vector3(0, 0.62, 0)))
	pet.add_child(pet_area)
	effects = Effects.new()
	add_child(effects)
	get_viewport().size_changed.connect(_reframe)
	bath_changed.connect(func(phase: String, _progress: float) -> void: ambience.bathing = phase != "")
	Game.changed.connect(_sync)
	Game.event.connect(_on_event)
	_asleep = Game.sim.is_asleep()
	_apply_night(_asleep)
	_enter("loft" if _asleep else "den", true)
	_sync()


func origin(key: String) -> Vector3:
	return Vector3(ROOMS.find(key) * SPACING, 0, 0)


func screen_point(at: Vector3) -> Vector2:
	return camera.unproject_position(at)


func is_visible_point(at: Vector3) -> bool:
	return not camera.is_position_behind(at)


func first_empty_plate() -> int:
	return Game.sim.plates().find("")


func first_full_plate() -> int:
	for i in Game.sim.plates().size():
		if Game.sim.plates()[i] != "":
			return i
	return -1

# region Rooms and camera

func go_to(key: String) -> void:
	if key == room or busy or not ROOMS.has(key):
		return
	if _asleep and key != "loft":
		feedback.emit(PetSim._refused("asleep"), pet.head_position())
		return
	if bath_phase != "":
		cancel_bath()
	Sfx.play("sfx-ui-room")
	_enter(key, false)


func go_step(direction: int) -> void:
	var index := wrapi(ROOMS.find(room) + direction, 0, ROOMS.size())
	go_to(ROOMS[index])


func _enter(key: String, instant: bool) -> void:
	room = key
	_settle_pet()
	_place_messes()
	ambience.show_room(key, _asleep)
	_animate_room()
	var target := _camera_transform(key)
	if _glide:
		_glide.kill()
	if instant or _reduced_motion:
		camera.transform = target
	else:
		_glide = create_tween()
		_glide.tween_method(_swoop.bind(camera.transform, target), 0.0, 1.0, GLIDE) \
			.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
		# The pet hops as the room slides in and lands as the camera settles.
		_glide.parallel().tween_callback(pet.react.bind("hop")).set_delay(GLIDE - Pet.HOP_LANDING)
		_glide.finished.connect(_reframe)
	room_changed.emit(key)


## The glide along the cottage rises and pulls back a little on the way, like a swoop.
func _swoop(u: float, from: Transform3D, to: Transform3D) -> void:
	camera.transform = from.interpolate_with(to, u).translated_local(Vector3(0, 0.3, 0.8) * sin(PI * u))


## Maintain a clear portrait stage while preserving extra headroom on taller displays.
func _camera_transform(key: String) -> Transform3D:
	var size := get_viewport().get_visible_rect().size
	var aspect := size.x / maxf(1.0, size.y)
	var height := clampf(3.92 / aspect, 5.1, 10.8)
	camera.fov = rad_to_deg(2.0 * atan(height / 21.3))
	var aim := 2.05 + (height - 8.4) * 0.12
	var base := origin(key)
	var eye := base + Vector3(CAMERA_OFFSET[key], aim + 3.15, 10.8)
	return Transform3D(Basis.looking_at(base + Vector3(0, aim, 0.0) - eye, Vector3.UP), eye)


func _reframe() -> void:
	if _glide and _glide.is_running():
		return
	camera.transform = _camera_transform(room)


func _settle_pet() -> void:
	if _asleep:
		pet.place(_anchor("loft", "BedSleep"), Pet.Mode.BED)
	elif room == "kitchen":
		pet.place(_anchor("kitchen", "PetSeat"), Pet.Mode.SEAT)
	else:
		pet.place(_anchor(room, "PetSpot"))

# endregion

# region Input

## Taps act on what is under the finger; a horizontal swipe changes rooms; rubbing the pet in the
## tub scrubs it. Touch arrives as emulated mouse events.
func _unhandled_input(event: InputEvent) -> void:
	var button := event as InputEventMouseButton
	if button and button.button_index == MOUSE_BUTTON_LEFT:
		if button.pressed:
			_pressing = true
			_press_position = button.position
			_dragged = 0.0
			_press_id = _pick(button.position)
			if _press_id == "pet" and bath_phase == "scrub":
				_scrub_by(0.07)
		elif _pressing:
			_pressing = false
			var travel := button.position - _press_position
			if absf(travel.x) > 110.0 and absf(travel.x) > absf(travel.y) * 1.5 and bath_phase == "":
				go_step(-1 if travel.x > 0.0 else 1)
			elif _dragged < 30.0:
				_tap(_press_id)
		return
	var motion := event as InputEventMouseMotion
	if motion and _pressing:
		_dragged += motion.relative.length()
		if bath_phase == "scrub" and _pick(motion.position) == "pet":
			_scrub_by(motion.relative.length() / 1500.0)


func _pick(at: Vector2) -> String:
	var from := camera.project_ray_origin(at)
	var query := PhysicsRayQueryParameters3D.create(from, from + camera.project_ray_normal(at) * 22.0)
	query.collide_with_areas = true
	query.collide_with_bodies = false
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return ""
	var area: Object = hit.collider
	var area_room := String(area.get_meta("room", ""))
	if area_room != "" and area_room != room:
		return ""
	return String(area.get_meta("id", ""))


func _tap(id: String) -> void:
	if id == "" or busy:
		return
	if id == "pet":
		if bath_phase == "scrub":
			return
		if _asleep:
			pet.react("snuggle")
			feedback.emit(PetSim._refused("asleep"), pet.head_position())
			return
		_act("tickle", {}, "giggle", "sfx-care-pet")
	elif id == "toy":
		play_toy()
	elif id.begins_with("plate:"):
		tap_plate(int(id.get_slice(":", 1)))
	elif id == "tub":
		start_bath()
	elif id == "potty":
		use_potty()
	elif id == "bed":
		lights_off()
	elif id.begins_with("mess:"):
		_scoop(int(id.get_slice(":", 1)))

# endregion

# region Care

func play_toy() -> void:
	if busy or _asleep:
		return
	var result := _act("play", {}, "cheer", "sfx-care-play")
	if result.ok and room == "den" and not _reduced_motion:
		var ball := _marker("den", "PlayBall")
		var height := ball.get_parent_node_3d().to_local(_anchor("den", "Toy")).y
		if _toy_bounce:
			_toy_bounce.kill()
		_toy_bounce = ball.create_tween().set_trans(Tween.TRANS_QUAD)
		_toy_bounce.tween_property(ball, "position:y", height + 0.29, 0.19).set_ease(Tween.EASE_OUT)
		_toy_bounce.tween_property(ball, "position:y", height, 0.22).set_ease(Tween.EASE_IN)


func tap_plate(index: int) -> void:
	if busy or index < 0 or index >= _plates.size() or _plates[index].eating:
		return
	_squash(_plates[index].look)
	if Game.sim.plates()[index] == "":
		plate_requested.emit(index)
		return
	if _asleep:
		return
	var meal: Node3D = _plates[index].food
	var food := meal.get_child(0) as Node3D
	_plates[index].eating = true
	var result := _act("eat", {"plate": index}, "nibble", "sfx-care-feed")
	if not result.ok:
		_plates[index].eating = false
		return
	var tween := create_tween()
	# The pet finishes whatever it is doing first, so the bites wait for its nibble to start.
	var clock := -pet.time_to_next_clip()
	for bite in Pet.BITES.size():
		# Each bite lands as the pet's mouth snaps shut: crumbs fly from it, the food squashes,
		# then shrinks a size.
		var left := 1.0 - float(bite) / Pet.BITES.size()
		var after := 1.0 - float(bite + 1) / Pet.BITES.size()
		tween.tween_interval(maxf(0.01, float(Pet.BITES[bite]) - clock))
		tween.tween_callback(func() -> void: effects.crumbs(pet.mouth_position()))
		tween.tween_property(food, "scale", Vector3(left * 1.15, left * 0.8, left), 0.04)
		tween.tween_property(food, "scale", Vector3.ONE * after, 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		clock = float(Pet.BITES[bite]) + 0.12
	tween.tween_callback(func() -> void:
		_plates[index].eating = false
		_sync_plates())


func serve(plate: int, food: String) -> void:
	_act("serve", {"plate": plate, "food": food}, "hop", "sfx-purchase")


func start_bath() -> void:
	if busy or _asleep or bath_phase != "":
		return
	bath_phase = "scrub"
	scrub = 0.0
	pet.hop_to(_anchor("bath", "TubSeat"), Pet.Mode.TUB)
	Sfx.play("sfx-pet-hop")
	bath_changed.emit(bath_phase, scrub)


## Scrubbing by tapping instead of rubbing.
func scrub_tap() -> void:
	if bath_phase == "scrub":
		_scrub_by(0.16)


func _scrub_by(amount: float) -> void:
	scrub = minf(1.0, scrub + amount)
	pet.set_suds(scrub)
	if _wash_cooldown <= 0.0:
		Sfx.play("sfx-care-wash", randf_range(0.95, 1.1), -4.0)
		_wash_cooldown = 0.45
		pet.react("giggle")
	if scrub >= 1.0:
		bath_phase = "rinse"
	bath_changed.emit(bath_phase, scrub)


func rinse() -> void:
	if bath_phase != "rinse":
		return
	bath_phase = "rinsing"
	bath_changed.emit(bath_phase, 1.0)
	effects.rain(pet.global_position + Vector3(0, 0.5, 0))
	Sfx.play("sfx-care-wash")
	var tween := create_tween()
	tween.tween_method(func(u: float) -> void: pet.set_suds(1.0 - u), 0.0, 1.0, 1.0)
	await tween.finished
	_act("bath", {}, "shake", "")
	await get_tree().create_timer(1.0).timeout
	_leave_tub()


func cancel_bath() -> void:
	if bath_phase == "" or bath_phase == "rinsing":
		return
	pet.set_suds(0.0)
	_leave_tub()


func _leave_tub() -> void:
	bath_phase = ""
	scrub = 0.0
	bath_changed.emit(bath_phase, scrub)
	if room == "bath" and not _asleep:
		pet.hop_to(_anchor("bath", "PetSpot"))


func use_potty() -> void:
	if busy or _asleep or bath_phase != "":
		return
	var result: Dictionary = Game.perform("potty")
	if not result.ok:
		_present(result, "", "")
		return
	busy = true
	_move_potty_lid(true)
	pet.hop_to(_anchor("bath", "PottySeat"), Pet.Mode.POTTY)
	await get_tree().create_timer(0.9).timeout
	Sfx.play("sfx-care-potty")
	pet.react("wiggle")
	await get_tree().create_timer(1.3).timeout
	pet.hop_to(_anchor("bath", "PetSpot"))
	await get_tree().create_timer(0.5).timeout
	_move_potty_lid(false)
	busy = false
	effects.sparkle(pet.head_position())
	_present(result, "bounce", "sfx-pet-happy")


func lights_off() -> void:
	if busy or _asleep:
		return
	_act("sleep", {}, "", "sfx-care-sleep")


func lights_on() -> void:
	if _asleep:
		_act("wake", {}, "", "sfx-care-wake")


func hurry() -> void:
	if _asleep:
		_act("hurry", {}, "", "sfx-reward-stars")


func _scoop(index: int) -> void:
	if index < 0 or index >= _messes.size():
		return
	var mess: Node3D = _messes[index]
	_messes.remove_at(index)
	_relabel_messes()
	effects.puff(mess.global_position)
	var tween := create_tween()
	tween.tween_property(mess, "scale", Vector3.ONE * POP_SCALE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	tween.tween_callback(mess.queue_free)
	_act("scoop", {}, "bounce", "sfx-ui-tap")


func _act(command: String, args: Dictionary, reaction: String, sound: String) -> Dictionary:
	var result: Dictionary = Game.perform(command, args)
	_present(result, reaction, sound)
	return result


func _present(result: Dictionary, reaction: String, sound: String) -> void:
	if result.ok:
		if reaction != "":
			pet.react(reaction)
		if sound != "":
			Sfx.play(sound)
		if result.has("filled") or result.get("favorite", false):
			effects.sparkle(pet.head_position())
			Sfx.play("sfx-pet-happy")
		if int(result.rewards.coins) > 0:
			Sfx.play("sfx-reward-coins", 1.0, -8.0)
	else:
		if result.reason in ["full", "not_needed", "not_sleepy", "tired"]:
			pet.react("refuse")
		Sfx.play("sfx-ui-deny")
	feedback.emit(result, pet.head_position())

# endregion

# region State

func _sync() -> void:
	var sim: PetSim = Game.sim
	if sim.is_asleep() != _asleep:
		_asleep = sim.is_asleep()
		_apply_night(_asleep)
		if _asleep:
			cancel_bath()
			if room != "loft":
				_enter("loft", false)
			else:
				_settle_pet()
		else:
			_settle_pet()
			pet.react("stretch")
		room_changed.emit(room)
	var christmas := Catalog.christmas_active(Game.now())
	if christmas != _christmas:
		_dress_rooms(christmas)
	_sync_plates()
	_sync_messes(sim.poops())
	pet.wear_outfit(sim.equipped_outfit())
	pet.dirty = sim.need("clean") < 30.0 and bath_phase == ""
	pet.low = sim.lowest_need() < 20.0


func _apply_night(night: bool) -> void:
	var look: Dictionary = NIGHT if night else DAY
	_rooms.loft.visible = not night
	_loft_night.visible = night
	_light.look_at_from_position(look.key_from, Vector3(0, 0.5, 0))
	_light.light_color = look.key_color
	_light.light_energy = look.key_energy
	_light.shadow_blur = look.shadow_blur
	_rim.light_color = look.rim_color
	_rim.light_energy = look.rim_energy
	_den_daylight.visible = not night
	_sky.sky_top_color = look.sky_top
	_sky.sky_horizon_color = look.sky_horizon
	_sky.ground_horizon_color = look.sky_horizon
	_sky.ground_bottom_color = look.sky_bottom
	_environment.ambient_light_energy = look.ambient_energy
	_environment.tonemap_exposure = look.exposure
	_environment.adjustment_saturation = look.saturation
	pet.asleep = night
	_snooze_left = 1.0
	Sfx.music("music-home-night" if night else "music-home-day")
	ambience.show_room(room, night)
	_animate_room()


func _on_event(item: Dictionary) -> void:
	match item.type:
		"accident":
			Sfx.play("sfx-ui-notice")
			if not _asleep:
				pet.react("tilt")


func _process(delta: float) -> void:
	_wash_cooldown -= delta
	if _asleep:
		_snooze_left -= delta
		if _snooze_left <= 0.0:
			_snooze_left = 1.7
			effects.snooze(pet.head_position() + Vector3(0.25, -0.1, 0))


func _sync_plates() -> void:
	var held: Array = Game.sim.plates()
	for i in _plates.size():
		var plate: Dictionary = _plates[i]
		if plate.eating:
			continue
		var id: String = held[i]
		var food: Node3D = plate.food
		var marker: Sprite3D = plate.marker
		marker.visible = id == ""
		if id == plate.id:
			continue
		plate.id = id
		for previous in food.get_children():
			food.remove_child(previous)
			previous.queue_free()
		if id != "":
			food.add_child(_instantiate_model("food-" + id))
			_plop(food, 0.45, _squash.bind(plate.look))


func _sync_messes(count: int) -> void:
	while _messes.size() > count:
		_messes.pop_back().queue_free()
	while _messes.size() < count:
		var mess := _make_mess()
		add_child(mess)
		_messes.append(mess)
		var look: Node3D = mess.get_node("Look")
		_plop(look, 0.6, _jiggle.bind(look))
	_place_messes()
	_relabel_messes()


## Messes follow the pet from room to room, on spots each room keeps clear.
func _place_messes() -> void:
	var key := "loft" if _asleep else room
	for i in _messes.size():
		_messes[i].global_position = _anchor(key, MESS_MARKERS[i % MESS_MARKERS.size()])

func _relabel_messes() -> void:
	for i in _messes.size():
		var area: Area3D = _messes[i].get_node("Hit")
		area.set_meta("id", "mess:%d" % i)


## Drops a live piece in from above: stretched as it falls, squashed as it lands (when `landed`
## runs), then settled with a little overshoot.
func _plop(look: Node3D, height: float, landed: Callable) -> void:
	if _reduced_motion:
		return
	var rest := look.position
	look.position = rest + Vector3(0, height, 0)
	look.scale = Vector3(0.8, 1.3, 0.8)
	var tween := look.create_tween()
	tween.tween_property(look, "position", rest, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_callback(landed)
	tween.tween_property(look, "scale", Vector3(1.3, 0.7, 1.3), 0.05)
	tween.tween_property(look, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## A tapped prop squashes 5% and settles within 0.2 seconds (art bible, section 12).
func _squash(look: Node3D) -> void:
	if _reduced_motion:
		return
	var tween := look.create_tween()
	tween.tween_property(look, "scale", Vector3(1.05, 0.95, 1.05), 0.06).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(look, "scale", Vector3.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## A mess quivers now and then, like the soft heap it is.
func _jiggle(look: Node3D) -> void:
	var tween := look.create_tween().set_loops()
	tween.tween_interval(randf_range(2.5, 5.0))
	tween.tween_property(look, "scale", Vector3(1.08, 0.9, 1.08), 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(look, "scale", Vector3(0.96, 1.06, 0.96), 0.1).set_trans(Tween.TRANS_SINE)
	tween.tween_property(look, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

# endregion

# region Building

## The Blender models supply both the artwork and the named attachment points.
func _add_room(key: String, at: Vector3) -> Node3D:
	var node := _instantiate_model(key)
	node.position = at
	add_child(node)
	for mesh in node.find_children("Shadowless*", "MeshInstance3D", true, false):
		(mesh as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_room_animations[key] = _idle_player(node)
	ambience.add_room(key, node)
	return node


## Every December the rooms trade their everyday pieces for Christmas ones, and change back in January.
func _dress_rooms(christmas: bool) -> void:
	_christmas = christmas
	for stage: Node3D in _rooms.values():
		SeasonalDecor.dress(stage, christmas)
	SeasonalDecor.dress(_loft_night, christmas)


func _instantiate_model(key: String) -> Node3D:
	var model: PackedScene = load(MODEL_PATH % key)
	return model.instantiate() as Node3D


func _marker(key: String, name: String) -> Node3D:
	var stage: Node3D = _loft_night if key == "loft" and _asleep else _rooms[key]
	return stage.find_child(name, true, false) as Node3D


func _anchor(key: String, name: String) -> Vector3:
	return _marker(key, name).global_position


func _idle_player(node: Node3D) -> AnimationPlayer:
	if _reduced_motion:
		return null
	var players := node.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty():
		return null
	var player := players[0] as AnimationPlayer
	for clip in player.get_animation_list():
		if clip != "RESET":
			player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
			player.assigned_animation = clip
			return player
	return null


func _animate_room() -> void:
	var key := "loft-night" if room == "loft" and _asleep else room
	var player: AnimationPlayer = _room_animations[key]
	if player == _active_room_animation:
		return
	if _active_room_animation:
		_active_room_animation.pause()
	_active_room_animation = player
	if player:
		player.play()


func _build_environment() -> void:
	_sky = ProceduralSkyMaterial.new()
	var sky := Sky.new()
	sky.sky_material = _sky
	_environment = Environment.new()
	_environment.background_mode = Environment.BG_COLOR
	_environment.background_color = Color("F3E6D8")
	_environment.sky = sky
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.tonemap_white = 6.0
	_environment.adjustment_enabled = true
	_environment.adjustment_contrast = 1.04
	# Subtle bloom: only what glows, and the brightest highlights such as the eye glints.
	_environment.glow_enabled = true
	_environment.glow_intensity = 0.45
	_environment.glow_bloom = 0.0
	_environment.glow_hdr_threshold = 1.2
	_environment.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var world_environment := WorldEnvironment.new()
	world_environment.environment = _environment
	add_child(world_environment)
	_light = DirectionalLight3D.new()
	_light.shadow_enabled = true
	_light.shadow_opacity = 0.8
	_light.directional_shadow_max_distance = 14.0
	add_child(_light)
	_rim = DirectionalLight3D.new()
	_rim.light_cull_mask = Pet.LAYER
	_rim.light_specular = 0.8
	add_child(_rim)
	_rim.look_at_from_position(Vector3(2.6, 3.8, -4.2), Vector3(0, 0.6, 0))


func _build_den_daylight(den: Node3D) -> void:
	_den_daylight = Node3D.new()
	_den_daylight.name = "Daylight"
	den.add_child(_den_daylight)
	# Sunlight falls from the window across the rug and catches the pet from behind.
	var from := den.to_local(_anchor("den", "WindowLight"))
	var toward := Vector3(-0.35, 0.05, 0.7) - from
	var beam := SpotLight3D.new()
	beam.transform = Transform3D(Basis.looking_at(toward), from)
	beam.light_color = Color("FFE7C0")
	beam.light_energy = 2.65
	beam.light_specular = 0.25
	beam.spot_range = 7.0
	beam.spot_attenuation = 0.9
	beam.spot_angle = 34.0
	beam.spot_angle_attenuation = 1.6
	_den_daylight.add_child(beam)
	# Bounce from the window lifts the wall and trim on the left.
	var bounce := OmniLight3D.new()
	bounce.position = from + Vector3(0.3, 0.8, 1.35)
	bounce.light_color = Color("E5F2FF")
	bounce.light_energy = 0.85
	bounce.light_specular = 0.0
	bounce.omni_range = 4.5
	_den_daylight.add_child(bounce)


func _build_hotspots() -> void:
	_hotspot("den", "toy", "Toy", Vector3(0.62, 0.67, 0.62))
	_hotspot("bath", "tub", "TubHit", Vector3(2.15, 1.13, 1.34))
	_hotspot("bath", "potty", "PottyHit", Vector3(1.02, 1.35, 1.23))
	_hotspot("loft", "bed", "BedHit", Vector3(2.1, 1.28, 2.36))


func _hotspot(key: String, id: String, name: String, size: Vector3) -> void:
	add_child(_area(id, key, size, Transform3D(Basis.IDENTITY, _anchor(key, name))))


func _move_potty_lid(open: bool) -> void:
	var lid := _marker("bath", "PottyLid")
	var angle := -0.86 if open else 0.0
	if _reduced_motion:
		lid.rotation.x = angle
	else:
		create_tween().tween_property(lid, "rotation:x", angle, 0.24).set_trans(Tween.TRANS_SINE)


func _area(id: String, key: String, size: Vector3, where: Transform3D) -> Area3D:
	var area := Area3D.new()
	area.name = "Hit"
	area.transform = where
	area.monitoring = false
	area.set_meta("id", id)
	area.set_meta("room", key)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	area.add_child(shape)
	return area


## The Blender plates stay separate from the table so food and plates can animate together.
func _build_dishes() -> void:
	for i in DISH_SIDES.size():
		var side: String = DISH_SIDES[i]
		var dish := Node3D.new()
		dish.position = _anchor("kitchen", "Plate" + side.capitalize())
		add_child(dish)
		var look := _instantiate_model("plate-" + side)
		dish.add_child(look)
		var food := Node3D.new()
		food.position = Vector3(0, FOOD_Y, 0)
		look.add_child(food)
		var marker := Sprite3D.new()
		marker.texture = UIStyle.icon("plus")
		marker.pixel_size = 0.0018
		marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		marker.shaded = false
		marker.position = Vector3(0, 0.2, 0.1)
		dish.add_child(marker)
		if not _reduced_motion:
			var bob := create_tween().set_loops()
			bob.tween_property(marker, "position:y", 0.28, 0.7).set_trans(Tween.TRANS_SINE)
			bob.tween_property(marker, "position:y", 0.2, 0.7).set_trans(Tween.TRANS_SINE)
		var area := _area("plate:%d" % i, "kitchen", Vector3(0.8, 0.6, 0.7), Transform3D(Basis.IDENTITY, Vector3(0, 0.22, 0)))
		dish.add_child(area)
		_plates.append({"look": look, "food": food, "marker": marker, "id": "", "eating": false})


## The model's scent curls animate independently of the plop and cleanup interactions.
func _make_mess() -> Node3D:
	var mess := Node3D.new()
	var look := _mess_model.instantiate() as Node3D
	look.name = "Look"
	mess.add_child(look)
	var idle := _idle_player(look)
	if idle:
		idle.play()
	mess.add_child(_area("mess", "", Vector3(0.55, 0.5, 0.55), Transform3D(Basis.IDENTITY, Vector3(0, 0.2, 0))))
	var shadow := Decal.new()
	shadow.texture_albedo = Pet.contact_shadow()
	shadow.size = Vector3(0.78, 0.2, 0.66)
	shadow.position = Vector3(0, -0.05, 0)
	mess.add_child(shadow)
	return mess

# endregion
