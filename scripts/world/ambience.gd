class_name Ambience
extends Node3D
## Gameplay particles complement the object loops in the Blender rooms. Only the room on
## screen spawns new particles, and motion respects the player's Reduce Motion setting.

const SPARKLE := preload("res://assets/icons/sparkle.svg")
const POLLEN := 12
const POLLEN_ROOMS := ["den", "kitchen", "loft"]
const POLLEN_COLOR := Color("FFF3CB")
## Where pollen floats, in room coordinates, and the clearing it keeps around the pet's spot.
const POLLEN_BOX := AABB(Vector3(-2.3, 0.5, -1.6), Vector3(4.6, 3.3, 2.8))
const PET_SPOT := Vector2(0.0, 0.52)
const PET_CLEARING := 1.0
const MIRROR_RADIUS := 0.47
const BUBBLES := 5
const BATH_BUBBLES := 9

var reduced_motion := false
## While the pet is in the tub, bubbles rise faster.
var bathing := false

var _key := ""
var _rooms := {}
var _pollen := {}
var _time := 0.0
var _bubbles := 0
var _bubble_left := 1.0
var _glint_left := 2.0
var _dot: GradientTexture2D
var _bubble_mesh: SphereMesh
var _bubble_material: StandardMaterial3D
var _tub: Vector3
var _mirror: Vector3


func _ready() -> void:
	var gradient := Gradient.new()
	gradient.set_color(0, Color(1, 1, 1, 1))
	gradient.set_color(1, Color(1, 1, 1, 0))
	_dot = GradientTexture2D.new()
	_dot.gradient = gradient
	_dot.fill = GradientTexture2D.FILL_RADIAL
	_dot.fill_from = Vector2(0.5, 0.5)
	_dot.fill_to = Vector2(1.0, 0.5)
	_dot.width = 64
	_dot.height = 64
	_bubble_mesh = SphereMesh.new()
	_bubble_mesh.radius = 0.5
	_bubble_mesh.height = 1.0
	_bubble_mesh.radial_segments = 16
	_bubble_mesh.rings = 8
	_bubble_material = StandardMaterial3D.new()
	_bubble_material.albedo_color = Color("EEF8FF", 0.55)
	_bubble_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_bubble_material.roughness = 0.05
	_bubble_material.rim_enabled = true
	_bubble_material.rim = 1.0
	_bubble_material.rim_tint = 0.3


## Register the room and its particle anchors.
func add_room(key: String, room: Node3D) -> void:
	_rooms[key] = room
	if key == "bath":
		_tub = room.to_local((room.find_child("TubBubbles", true, false) as Node3D).global_position)
		_mirror = room.to_local((room.find_child("MirrorGlint", true, false) as Node3D).global_position)
	if key not in POLLEN_ROOMS:
		return
	var motes: Array[Dictionary] = []
	for i in POLLEN:
		var mote := Sprite3D.new()
		mote.texture = _dot
		mote.pixel_size = 0.0007
		mote.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		mote.shaded = false
		mote.modulate = Color(POLLEN_COLOR, 0.0)
		mote.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mote.visible = not reduced_motion
		room.add_child(mote)
		var state := {"node": mote}
		_seed(state, randf())
		motes.append(state)
	_pollen[key] = motes


func show_room(room: String, night: bool) -> void:
	_key = "loft-night" if night and room == "loft" else room


func _process(delta: float) -> void:
	if reduced_motion or _key == "":
		return
	_time += delta
	for mote: Dictionary in _pollen.get(_key, []):
		_float(mote, delta)
	if _key != "bath":
		return
	_bubble_left -= delta
	if _bubble_left <= 0.0:
		_bubble_left = randf_range(0.35, 0.8) if bathing else randf_range(1.6, 3.2)
		if _bubbles < (BATH_BUBBLES if bathing else BUBBLES):
			_bubble()
	_glint_left -= delta
	if _glint_left <= 0.0:
		_glint_left = randf_range(3.5, 7.0)
		_glint()


## A mote drifts and wanders, fading in and out over its life, then starts again somewhere else.
func _float(mote: Dictionary, delta: float) -> void:
	var age: float = mote.age + delta
	var life: float = mote.life
	if age >= life:
		_seed(mote, 0.0)
		return
	mote.age = age
	var phase: float = mote.phase
	var at: Vector3 = mote.at
	var drift: Vector3 = mote.drift
	var size: float = mote.size
	var wander := Vector3(sin(_time * 0.8 + phase) * 0.12, sin(_time * 0.6 + phase * 1.7) * 0.06, cos(_time * 0.5 + phase) * 0.05)
	var node: Sprite3D = mote.node
	node.position = at + drift * age + wander
	node.modulate.a = 0.7 * sin(PI * age / life)
	node.scale = Vector3.ONE * size


## Starts a mote at a random spot away from the pet, `progress` of the way through its life.
func _seed(mote: Dictionary, progress: float) -> void:
	var at := POLLEN_BOX.position
	for attempt in 4:
		at = POLLEN_BOX.position + POLLEN_BOX.size * Vector3(randf(), randf(), randf())
		if at.y > 2.0 or Vector2(at.x, at.z).distance_to(PET_SPOT) > PET_CLEARING:
			break
	mote.at = at
	mote.drift = Vector3(randf_range(-0.05, 0.05), randf_range(0.01, 0.05), randf_range(-0.02, 0.02))
	mote.life = randf_range(6.0, 10.0)
	mote.age = progress * float(mote.life)
	mote.phase = randf() * TAU
	mote.size = randf_range(0.6, 1.3)


## A soap bubble rises from the tub, wobbling and growing a little, and pops.
func _bubble() -> void:
	var room: Node3D = _rooms.get("bath")
	if room == null:
		return
	_bubbles += 1
	var bubble := MeshInstance3D.new()
	bubble.mesh = _bubble_mesh
	bubble.material_override = _bubble_material
	bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bubble.scale = Vector3.ONE * 0.01
	room.add_child(bubble)
	var start := _tub + Vector3(randf_range(-0.45, 0.45), randf_range(0.0, 0.3) if bathing else 0.0, randf_range(-0.25, 0.25))
	var size := randf_range(0.14, 0.24)
	var tween := bubble.create_tween()
	tween.tween_method(_rise.bind(bubble, start, randf_range(0.6, 1.1), size, randf() * TAU), 0.0, 1.0, randf_range(2.4, 3.6))
	tween.tween_property(bubble, "scale", Vector3.ONE * size * 1.5, 0.06)
	tween.tween_callback(_pop.bind(bubble))


func _rise(u: float, bubble: MeshInstance3D, start: Vector3, height: float, size: float, phase: float) -> void:
	bubble.position = start + Vector3(sin(u * TAU * 1.5 + phase) * 0.06, height * (1.0 - (1.0 - u) * (1.0 - u)), 0)
	bubble.scale = Vector3.ONE * size * minf(1.0, 0.1 + u * 8.0) * (1.0 + 0.15 * u)


func _pop(bubble: MeshInstance3D) -> void:
	_bubbles -= 1
	bubble.queue_free()


## A four-point glint pops on the bath mirror and turns as it goes.
func _glint() -> void:
	var room: Node3D = _rooms.get("bath")
	if room == null:
		return
	var glint := Sprite3D.new()
	glint.texture = SPARKLE
	glint.pixel_size = 0.0024
	glint.shaded = false
	glint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var angle := randf_range(0.6, 2.6)
	glint.position = _mirror + Vector3(cos(angle), sin(angle), 0) * randf_range(0.2, MIRROR_RADIUS)
	glint.scale = Vector3.ONE * 0.01
	room.add_child(glint)
	var tween := glint.create_tween().set_parallel()
	tween.tween_property(glint, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(glint, "rotation:z", 0.8, 0.6)
	tween.tween_property(glint, "scale", Vector3.ONE * 0.01, 0.25).set_delay(0.35) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(glint.queue_free)
