class_name Pet
extends Node3D
## The mascot, animated in code by the art bible's rules (section 12).
##
## Idle layers never stop: breathing, a weight shift, a look-around that turns quickly and then
## holds, a blink every few seconds (often with a turn) and the tail star swaying, with bursts of
## wagging while the pet is content. Short cartoon clips play over them: an anticipation, a hold of
## 6–12 frames, a quick move with squash and stretch, then a settle. Every clip starts and ends on
## the rest pose; a new request waits for the current clip to finish, and only the latest request
## is kept. The star follows through on a spring whenever the body turns, jumps or lands. Asleep,
## it lies in the loft bed with its eyes shut.

enum Mode { STAND, SEAT, BED, TUB, POTTY }

const MODEL := preload("res://assets/mascot/mascot.glb")
const SKIN_SHADER := preload("res://assets/mascot/skin.gdshader")
const SKIN_SURFACES := ["Body", "Belly", "Inner Ear", "Star"]
const HEIGHT := 1.2
const CLOSED_EYE := 0.16
const BED_RECLINE := -0.3
const STAR_AXIS := Vector3(0.30, 0.10, 0.95)
const CLIP_LENGTH := {
	"cheer": 1.15, "nibble": 1.5, "shake": 1.0, "giggle": 0.75, "refuse": 0.9, "hop": 0.55,
	"land": 0.42, "stretch": 1.8, "glance": 1.4, "bounce": 0.85, "wiggle": 0.9, "tilt": 1.3,
	"snuggle": 1.6, "sigh": 1.5,
}
## When the mouth snaps shut on each bite of "nibble", so the food can shrink in step.
const BITES := [0.3, 0.46, 0.62]
## When "hop" touches down, so a hop can land on a beat.
const HOP_LANDING := 0.43
const AWAKE_FIDGETS := ["glance", "bounce", "wiggle", "tilt"]
## With a need running low, the pet fidgets without the happy bounce, and sighs.
const LOW_FIDGETS := ["glance", "tilt", "sigh"]
## How long a look-around turn takes, how long a burst of wagging lasts, and the crouch before a
## hop to a new spot.
const LOOK_TURN := 0.28
const WAG_BURST := 1.0
const CROUCH := 0.13
## How far the pet turns toward where it hops, at most.
const TRAVEL_TURN := 1.0
## The tail star's follow-through: a spring at about 2 Hz, lightly damped, flung against every
## change in the body's speed of turning (yaw), rocking (roll) and rising (lift).
const STAR_STIFFNESS := 160.0
const STAR_DAMPING := 7.0
const STAR_FLING := Vector3(0.12, 0.25, 0.35)
## The render layer of everything on the pet: the rim light lights only this layer, and the contact
## shadow skips it.
const LAYER := 2
## The clear coat of each material in Blender (art/mascot/tools/mascot.py), which the GLB leaves
## out: [coat, coat roughness]. It gives the body the sheen of a vinyl toy and the eyes their gloss.
const COATS := {
	"Body": [0.25, 0.22], "Belly": [0.15, 0.25], "Inner Ear": [0.15, 0.25], "Eye": [1.0, 0.03],
	"Tongue": [0.3, 0.1], "Star": [0.6, 0.1],
}
## Where soap suds sit on the body, in the pet's own space, and how big they grow.
const SUDS := [
	[Vector3(0.0, 1.22, 0.0), 0.16], [Vector3(-0.36, 1.08, 0.12), 0.13], [Vector3(0.38, 1.1, 0.05), 0.14],
	[Vector3(-0.55, 0.82, 0.22), 0.12], [Vector3(0.55, 0.78, 0.25), 0.12], [Vector3(-0.22, 1.2, -0.25), 0.12],
	[Vector3(0.25, 1.18, -0.3), 0.11], [Vector3(-0.6, 0.55, -0.1), 0.1], [Vector3(0.62, 0.52, -0.05), 0.1],
	[Vector3(0.12, 1.36, 0.1), 0.09],
]
## Mud smudges on a pet that needs a bath.
const SMUDGES := [
	[Vector3(0.36, 0.42, 0.5), Vector3(0.11, 0.08, 0.03)],
	[Vector3(-0.42, 0.66, 0.44), Vector3(0.09, 0.07, 0.03)],
	[Vector3(-0.18, 0.28, 0.56), Vector3(0.07, 0.05, 0.03)],
]

var asleep := false:
	set(value):
		asleep = value
		if asleep:
			_clip = ""
			_queued = ""
var dirty := false:
	set(value):
		dirty = value
		for smudge in _smudges:
			smudge.visible = value
## A need is running low: the pet droops, its eyes and blinks grow heavy and its tail stops wagging.
var low := false
var reduced_motion := false

var _body := Node3D.new()
var _outfit: Node3D
var _outfit_id := ""
var _skin_meshes: Array[MeshInstance3D] = []
var _shop_body_mesh: MeshInstance3D
var _shop_direction := 0.0
var _shop_heading := 0.0
var _shop_phase := 0.0
var _shop_last_x := 0.0
var _parts: Node3D
var _eyes: Array = []
var _mouth: Array = []
var _mouth_center := Vector3.ZERO
var _star: MeshInstance3D
var _star_center := Vector3.ZERO
var _suds: Array[MeshInstance3D] = []
var _smudges: Array[MeshInstance3D] = []
var _clip := ""
var _clip_time := 0.0
var _queued := ""
## Which way the current clip turns, 1 or -1, picked at random so fidgets don't repeat exactly.
var _side := 1.0
var _time := 0.0
var _blink_left := 3.0
var _blink_time := -1.0
var _rest_left := 5.0
var _drowse := 0.0
var _last_fidget := ""
## The look-around: where the head turned from and to (yaw, pitch), and when.
var _look := Vector2.ZERO
var _look_from := Vector2.ZERO
var _look_to := Vector2.ZERO
var _look_time := 1.0
var _look_left := 2.0
var _wag_left := 3.0
var _wag_time := -1.0
var _star_angle := 0.0
var _star_speed := 0.0
var _last_motion := Vector3.ZERO
var _last_velocity := Vector3.ZERO
var _tracking := false
## A hop to a new spot: the turn toward it, and the crouch, stretch and lean of the leap.
var _face := 0.0
var _leap_squash := 0.0
var _leap_pitch := 0.0
var _move: Tween

static var _contact: ImageTexture
static var _skin_materials := {}
static var _shop_body_material: ShaderMaterial


func _ready() -> void:
	add_child(_body)
	var model: Node3D = MODEL.instantiate()
	_body.add_child(model)
	var box := _bounds(model)
	var fit := HEIGHT / box.size.y
	model.scale = Vector3.ONE * fit
	model.position = Vector3(0, -box.position.y * fit, 0)
	_find_parts(model)
	_dress(model)
	_build_suds()
	_build_smudges()
	_build_contact_shadow()
	dirty = dirty
	_rest_left = randf_range(4.0, 9.0)
	_look_left = randf_range(1.5, 4.0)
	_wag_left = randf_range(1.0, 4.0)


## Outfit meshes are fitted to the mascot at HEIGHT, in the body's animated space.
func wear_outfit(id: String) -> void:
	if id == _outfit_id:
		return
	var item := Catalog.outfit(id)
	var model: PackedScene
	if not id.is_empty():
		if item.is_empty():
			return
		if item.kind != "Skin":
			model = load("res://assets/outfits/%s.glb" % id) as PackedScene
			if model == null:
				return
	if _outfit:
		_body.remove_child(_outfit)
		_outfit.queue_free()
		_outfit = null
	_outfit_id = id
	_apply_skin(id, Catalog.outfit_palette(id))
	if not is_zero_approx(_shop_direction):
		_prepare_shop_stride()
	if model == null:
		return
	_outfit = model.instantiate() as Node3D
	_outfit.name = "Outfit"
	_body.add_child(_outfit)
	for mesh in _meshes(_outfit):
		mesh.layers = LAYER


func _apply_skin(id: String, palette: Dictionary) -> void:
	var variants: Dictionary = _skin_materials.get(id, {})
	for mesh in _skin_meshes:
		if palette.is_empty():
			mesh.set_surface_override_material(0, null)
			continue
		var base := mesh.mesh.surface_get_material(0) as StandardMaterial3D
		var material_name := base.resource_name
		if not variants.has(material_name):
			if material_name == "Body":
				variants[material_name] = _body_material(base, palette)
			else:
				var tinted := base.duplicate() as StandardMaterial3D
				tinted.albedo_color = palette[material_name]
				variants[material_name] = tinted
		mesh.set_surface_override_material(0, variants[material_name])
	if not palette.is_empty():
		_skin_materials[id] = variants


static func _body_material(base: StandardMaterial3D, palette: Dictionary = {}) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SKIN_SHADER
	material.set_shader_parameter("body_map", base.albedo_texture)
	if not palette.is_empty():
		material.set_shader_parameter("use_palette", true)
		material.set_shader_parameter("shadow_color", palette.Body[0])
		material.set_shader_parameter("highlight_color", palette.Body[1])
		material.set_shader_parameter("cheek_color", palette.Body[2])
	return material


## The shop moves the pet through the gallery. The feet step in proportion to distance traveled.
func set_shop_walk(direction: float) -> void:
	direction = 0.0 if reduced_motion else signf(direction)
	if is_equal_approx(direction, _shop_direction):
		return
	if not is_zero_approx(direction) and is_zero_approx(_shop_direction):
		_shop_last_x = position.x
		_shop_phase = 0.0
		_clip = ""
		_queued = ""
		_prepare_shop_stride()
	elif is_zero_approx(direction) and _shop_body_mesh:
		_shop_body_mesh.set_instance_shader_parameter("walk_strength", 0.0)
		if _shop_body_mesh.get_surface_override_material(0) == _shop_body_material:
			_shop_body_mesh.set_surface_override_material(0, null)
	_shop_direction = direction


func _prepare_shop_stride() -> void:
	if not _shop_body_mesh or _shop_body_mesh.get_surface_override_material(0):
		return
	if _shop_body_material == null:
		_shop_body_material = _body_material(_shop_body_mesh.mesh.surface_get_material(0) as StandardMaterial3D)
	_shop_body_mesh.set_surface_override_material(0, _shop_body_material)


## Where the thought bubble and reward numbers start.
func head_position() -> Vector3:
	return global_transform * Vector3(0, HEIGHT * 1.05, 0.1)


## Where the mouth is right now, following the lean and squash of the playing clip.
func mouth_position() -> Vector3:
	if _mouth.is_empty():
		return head_position() - Vector3(0, 0.35, -0.2)
	return (_mouth[0] as Node3D).global_transform * _mouth_center


## Seconds before a clip requested now starts: the playing clip finishes first.
func time_to_next_clip() -> float:
	return maxf(0.0, float(CLIP_LENGTH[_clip]) - _clip_time) if _clip != "" else 0.0


func place(at: Vector3, mode: Mode = Mode.STAND) -> void:
	if _move:
		_move.kill()
	position = at
	rotation = Vector3(BED_RECLINE if mode == Mode.BED else 0.0, 0, 0)
	_face = 0.0
	_leap_squash = 0.0
	_leap_pitch = 0.0
	_tracking = false


## Hops to a new spot: a crouch while it turns toward the spot, a ballistic arc with the body
## stretched along it and leaning in, a squash on landing, then a turn back to the room.
func hop_to(at: Vector3, mode: Mode = Mode.STAND, duration: float = 0.45) -> void:
	if reduced_motion:
		place(at, mode)
		return
	if _move:
		_move.kill()
	var from := position
	var arc := 0.45 + maxf(0.0, at.y - from.y) * 0.6
	var away := Vector2(at.x - from.x, at.z - from.z)
	var heading := clampf(atan2(away.x, away.y), -TRAVEL_TURN, TRAVEL_TURN) if away.length() > 0.1 else 0.0
	rotation = Vector3.ZERO
	_move = create_tween()
	_move.tween_method(_crouch.bind(_face, heading), 0.0, 1.0, CROUCH)
	_move.tween_method(_fly.bind(from, at, arc), 0.0, 1.0, duration)
	_move.tween_callback(_touch_down.bind(mode))
	_move.tween_property(self, "_leap_pitch", 0.0, 0.2).set_trans(Tween.TRANS_SINE)
	_move.parallel().tween_property(self, "_face", 0.0, 0.35).set_delay(0.1) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)


## Asks for a clip. It waits for the current one to finish; only the latest request is kept.
func react(clip: String) -> void:
	if not CLIP_LENGTH.has(clip):
		return
	if asleep and clip != "snuggle":
		return
	if _queued == "stretch":
		return
	_queued = clip


## Soap suds from 0 (none) to 1 (covered); each bubble pops in at its own threshold.
func set_suds(amount: float) -> void:
	for i in _suds.size():
		var threshold := float(i) / _suds.size()
		var grow := clampf((amount - threshold) * _suds.size(), 0.0, 1.0)
		var size: float = SUDS[i][1]
		_suds[i].visible = grow > 0.01
		_suds[i].scale = Vector3.ONE * size * (0.4 + 0.6 * grow) * 2.0


func _process(delta: float) -> void:
	_time += delta
	var walking := not reduced_motion and not is_zero_approx(_shop_direction)
	if not walking:
		_advance_clip(delta)
	var pose: Dictionary = _pose(_clip, _clip_time, _side) if _clip != "" else {}
	var lift: float = pose.get("lift", 0.0)
	var squash_amount: float = pose.get("squash", 0.0) + _leap_squash
	var yaw: float = pose.get("yaw", 0.0)
	var pitch: float = pose.get("pitch", 0.0) + _leap_pitch
	var roll: float = pose.get("roll", 0.0)
	var spin: float = pose.get("spin", 0.0)
	var eyes: float = pose.get("eyes", 0.0)
	var mouth: float = pose.get("mouth", 0.0)
	var shine: float = pose.get("shine", 0.0)
	if walking:
		var distance := absf(position.x - _shop_last_x)
		_shop_last_x = position.x
		_shop_phase = fposmod(_shop_phase + distance * TAU / 0.95, TAU)
		var pace := clampf(distance / maxf(delta, 0.001) / 1.4, 0.0, 1.0)
		if _shop_body_mesh:
			_shop_body_mesh.set_instance_shader_parameter("walk_strength", pace)
			_shop_body_mesh.set_instance_shader_parameter("walk_phase", _shop_phase)
		lift += 0.035 * pace * absf(sin(_shop_phase))
		roll += 0.065 * pace * cos(_shop_phase)
		pitch += 0.08 * pace
	var target := 1.0 if asleep else 0.0
	_drowse = target + (_drowse - target) * exp(-(5.0 if asleep else 12.0) * delta)
	var heavy := 0.3 if low and not asleep else 0.0
	_look_around(delta)
	_show_face(maxf(maxf(_drowse, _blink(delta)), maxf(eyes, heavy)), mouth, shine)
	if reduced_motion:
		_body.transform = Transform3D.IDENTITY
		_show_star(0.0)
		_tracking = false
		return
	var breath := sin(_time * TAU / 4.4) * 0.03 if asleep else sin(_time * TAU / 2.8) * 0.016
	var stretch := breath - squash_amount
	var drift := 0.0 if asleep else sin(_time * TAU / 7.0) * 0.025
	var sway := 0.0 if asleep else sin(_time * TAU / 6.5) * 0.035 + sin(_time * TAU / 2.9) * 0.008
	var droop := 0.1 if low and not asleep else 0.0
	_shop_heading = move_toward(_shop_heading, _shop_direction * 1.08, delta * 7.0)
	var heading := _face + _look.x + drift + yaw + _shop_heading
	var tip := sway + roll
	var turn := Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, droop + _look.y + pitch) * Basis(Vector3.BACK, tip)
	var squash := Basis.from_scale(Vector3(1.0 - stretch / 2.0, 1.0 + stretch, 1.0 - stretch / 2.0))
	_body.transform = Transform3D(turn * squash, Vector3(0, lift, 0))
	_show_star(_wag(delta) + spin + _follow_through(Vector3(heading, tip, lift + position.y), delta))


func _advance_clip(delta: float) -> void:
	if _clip != "":
		_clip_time += delta
		if _clip_time >= CLIP_LENGTH[_clip]:
			_clip = ""
	if _clip != "":
		return
	if _queued != "":
		var next := _queued
		_queued = ""
		if not asleep or next == "snuggle":
			_start(next)
	elif not reduced_motion:
		_rest_left -= delta
		if _rest_left <= 0.0:
			var fidgets: Array = LOW_FIDGETS if low else AWAKE_FIDGETS
			var choices := ["snuggle"] if asleep else fidgets.filter(func(c: String) -> bool: return c != _last_fidget)
			_last_fidget = choices.pick_random()
			_start(_last_fidget)


func _start(clip: String) -> void:
	_clip = clip
	_clip_time = 0.0
	_side = 1.0 if randf() < 0.5 else -1.0
	_rest_left = randf_range(8.0, 15.0) if asleep else randf_range(4.0, 9.0)


func _crouch(u: float, from_heading: float, heading: float) -> void:
	var settle := 1.0 - (1.0 - u) * (1.0 - u)
	_face = lerpf(from_heading, heading, settle)
	_leap_squash = 0.2 * settle
	_leap_pitch = 0.08 * settle


## Even speed across and a parabola up and down; stretched most at takeoff and before landing,
## round at the top, leaning forward on the way up and back to land feet first.
func _fly(u: float, from: Vector3, at: Vector3, arc: float) -> void:
	position = from.lerp(at, u) + Vector3(0, 4.0 * arc * u * (1.0 - u), 0)
	var stretch := -0.16 * absf(1.0 - 2.0 * u)
	_leap_squash = lerpf(0.2, stretch, u / 0.1) if u < 0.1 else stretch
	_leap_pitch = 0.14 * (1.0 - 2.0 * u)


func _touch_down(mode: Mode) -> void:
	rotation = Vector3(BED_RECLINE if mode == Mode.BED else 0.0, 0, 0)
	_leap_squash = 0.0
	_start("land")


## Offsets from the rest pose: lift, squash (positive squashes), yaw, pitch, roll, spin of the star,
## eyes (0 open, 1 shut), mouth (0 shut, 1 open) and shine (bigger eye highlights). `side`, 1 or
## -1, mirrors the clip.
static func _pose(clip: String, t: float, side: float) -> Dictionary:
	match clip:
		"cheer":
			# Crouches and holds, launches into a spinning jump, lands hard, rebounds and settles.
			return {
				"squash": _keys(t, [[0, 0], [0.12, 0.24, "out"], [0.22, 0.26], [0.3, -0.2, "out"], [0.5, 0],
					[0.74, -0.12, "in"], [0.8, 0.24, "out"], [0.9, -0.07], [1.0, 0.03], [1.15, 0]]),
				"lift": _keys(t, [[0, 0], [0.26, 0], [0.5, 0.62, "out"], [0.76, 0, "in"], [1.15, 0]]),
				"yaw": _keys(t, [[0, 0], [0.3, 0], [0.72, TAU * side], [1.15, TAU * side]]),
				"pitch": _keys(t, [[0, 0], [0.12, 0.1, "out"], [0.24, 0.1], [0.34, -0.1, "out"], [0.6, 0], [1.15, 0]]),
				"mouth": _keys(t, [[0, 0], [0.24, 0], [0.32, 1, "out"], [0.9, 1], [1.05, 0]]),
				"eyes": _keys(t, [[0, 0], [0.12, 0.55, "out"], [0.24, 0.55], [0.3, 0, "out"], [0.45, 0.45],
					[0.92, 0.45], [1.1, 0]]),
				"spin": _keys(t, [[0, 0], [0.3, 0], [0.62, 1.2 * side], [0.9, -0.25 * side], [1.15, 0]]),
				"shine": _keys(t, [[0, 0], [0.3, 0], [0.45, 1], [0.92, 1], [1.1, 0]]),
			}
		"nibble":
			# Leans back, dives at the food, three chomps, savors it with the eyes shut, then a
			# little happy hop.
			return {
				"pitch": _keys(t, [[0, 0], [0.1, -0.08, "out"], [0.2, 0.22, "out"], [0.68, 0.22], [0.82, -0.04],
					[0.92, 0], [1.5, 0]]),
				"mouth": _keys(t, [[0, 0], [0.1, 0.5, "out"], [0.2, 1], [0.3, 0, "in"], [0.38, 1, "out"],
					[0.46, 0, "in"], [0.54, 1, "out"], [0.62, 0, "in"], [1.5, 0]]),
				"squash": _keys(t, [[0, 0], [0.1, -0.05], [0.2, 0.02], [0.3, 0.12, "in"], [0.38, 0.02],
					[0.46, 0.12, "in"], [0.54, 0.02], [0.62, 0.12, "in"], [0.74, 0], [1.08, 0], [1.16, 0.14, "out"],
					[1.22, 0.14], [1.28, -0.1, "out"], [1.42, 0.06, "in"], [1.5, 0]]),
				"lift": _keys(t, [[0, 0], [1.24, 0], [1.33, 0.2, "out"], [1.42, 0, "in"], [1.5, 0]]),
				"eyes": _keys(t, [[0, 0], [0.7, 0], [0.8, 0.75, "out"], [1.05, 0.75], [1.12, 0, "out"], [1.5, 0]]),
				"roll": _keys(t, [[0, 0], [0.85, 0], [0.92, 0.07 * side], [0.99, -0.07 * side], [1.06, 0], [1.5, 0]]),
				"shine": _keys(t, [[0, 0], [1.1, 0], [1.2, 1], [1.4, 1], [1.5, 0]]),
			}
		"shake":
			# Crouches with its eyes squeezed shut, shakes the water off fast, then blinks.
			var shiver := _keys(t, [[0, 0], [0.14, 0], [0.24, 1, "out"], [0.68, 1], [0.86, 0, "in"], [1.0, 0]])
			var phase := (t - 0.14) * TAU * 7.5
			return {
				"roll": sin(phase) * 0.3 * shiver * side,
				"yaw": sin(phase + 1.2) * 0.12 * shiver,
				"lift": absf(sin(phase)) * 0.03 * shiver,
				"squash": _keys(t, [[0, 0], [0.1, 0.14, "out"], [0.16, 0.14], [0.24, -0.06, "out"], [0.8, 0],
					[0.88, 0.08], [1.0, 0]]) + absf(sin(phase)) * 0.05 * shiver,
				"eyes": _keys(t, [[0, 0], [0.1, 0.9, "out"], [0.84, 0.9], [0.9, 0, "out"], [0.94, 1, "in"],
					[1.0, 0, "out"]]),
				"mouth": 0.35 * shiver,
				"spin": sin(phase) * 0.9 * shiver,
			}
		"giggle":
			# Flinches, then shakes with laughter, eyes squeezed and mouth wide.
			var laugh := _keys(t, [[0, 0], [0.08, 1, "out"], [0.55, 1], [0.75, 0]])
			return {
				"roll": sin(t * TAU * 9.0) * 0.12 * laugh * side,
				"squash": _keys(t, [[0, 0], [0.06, 0.12, "out"], [0.14, 0]]) + absf(sin(t * TAU * 6.0)) * 0.08 * laugh,
				"lift": absf(sin(t * TAU * 6.0)) * 0.035 * laugh,
				"eyes": 0.7 * laugh,
				"mouth": 0.85 * laugh,
				"spin": sin(t * TAU * 9.0) * 0.4 * laugh,
			}
		"refuse":
			# Pulls back with a pout, shakes its head, then tosses it: hmph.
			var no := _keys(t, [[0, 0], [0.14, 0], [0.2, 1, "out"], [0.6, 1], [0.74, 0, "in"], [0.9, 0]])
			return {
				"yaw": sin((t - 0.14) * TAU * 3.6) * 0.42 * no * side,
				"pitch": _keys(t, [[0, 0], [0.12, -0.12, "out"], [0.7, -0.08], [0.9, 0]]),
				"squash": _keys(t, [[0, 0], [0.12, 0.08, "out"], [0.2, 0], [0.9, 0]]),
				"roll": _keys(t, [[0, 0], [0.7, 0], [0.78, 0.08 * side, "out"], [0.9, 0]]),
				"eyes": _keys(t, [[0, 0], [0.12, 0.35, "out"], [0.76, 0.35], [0.9, 0]]),
			}
		"hop":
			return {
				"squash": _keys(t, [[0, 0], [0.08, 0.16, "out"], [0.13, 0.17], [0.19, -0.14, "out"], [0.3, 0],
					[0.4, -0.06, "in"], [0.46, 0.15, "out"], [0.51, -0.03], [0.55, 0]]),
				"lift": _keys(t, [[0, 0], [0.15, 0], [0.29, 0.3, "out"], [HOP_LANDING, 0, "in"], [0.55, 0]]),
				"mouth": _keys(t, [[0, 0], [0.13, 0], [0.2, 0.5, "out"], [0.42, 0.5], [0.52, 0]]),
				"eyes": _keys(t, [[0, 0], [0.15, 0], [0.25, 0.35], [0.4, 0.35], [0.5, 0]]),
			}
		"land":
			# The thump of a landing: a hard squash, a rebound and a blink.
			return {
				"squash": _keys(t, [[0, 0], [0.05, 0.22, "out"], [0.16, -0.08], [0.27, 0.04], [0.35, -0.01], [0.42, 0]]),
				"eyes": _keys(t, [[0, 0], [0.05, 0.6, "out"], [0.18, 0], [0.42, 0]]),
			}
		"stretch":
			# Waking: gathers, stretches up into a big yawn with a tremble, snaps back, shakes it off.
			var tremble := _keys(t, [[0, 0], [0.65, 0], [0.75, 1], [1.0, 1], [1.08, 0], [1.8, 0]])
			return {
				"squash": _keys(t, [[0, 0], [0.25, 0.1], [0.65, -0.2, "out"], [1.05, -0.22], [1.17, 0.14, "out"],
					[1.32, -0.05], [1.45, 0.03], [1.8, 0]]),
				"lift": _keys(t, [[0, 0], [0.65, 0.04, "out"], [1.05, 0.05], [1.17, 0, "in"], [1.8, 0]]),
				"pitch": _keys(t, [[0, 0], [0.65, -0.12], [1.05, -0.14], [1.2, 0.04], [1.35, 0], [1.8, 0]]),
				"roll": _keys(t, [[0, 0], [0.65, 0.1 * side], [1.05, 0.12 * side], [1.2, 0], [1.3, -0.08 * side],
					[1.4, 0.06 * side], [1.5, 0], [1.8, 0]]) + sin(t * TAU * 14.0) * 0.012 * tremble,
				"mouth": _keys(t, [[0, 0], [0.3, 0], [0.7, 1], [1.05, 1], [1.17, 0, "out"], [1.8, 0]]),
				"eyes": _keys(t, [[0, 0], [0.12, 0.9], [1.2, 0.9], [1.3, 0.2, "out"], [1.38, 1, "in"],
					[1.46, 0, "out"], [1.8, 0]]),
			}
		"glance":
			# A look to one side: a small turn the other way first, a snap with a blink, a hold, back.
			return {
				"yaw": _keys(t, [[0, 0], [0.1, -0.08 * side, "out"], [0.26, 0.6 * side, "back"], [0.95, 0.62 * side],
					[1.2, 0], [1.4, 0]]),
				"roll": _keys(t, [[0, 0], [0.26, 0.05 * side], [0.95, 0.05 * side], [1.2, 0]]),
				"pitch": _keys(t, [[0, 0], [0.26, -0.04], [0.95, -0.04], [1.2, 0]]),
				"eyes": _keys(t, [[0, 0], [0.1, 0], [0.15, 1, "in"], [0.22, 0, "out"], [0.98, 0], [1.03, 1, "in"],
					[1.1, 0, "out"], [1.4, 0]]),
			}
		"bounce":
			# Two happy hops, the second smaller.
			return {
				"squash": _keys(t, [[0, 0], [0.08, 0.12, "out"], [0.12, 0.12], [0.17, -0.1, "out"], [0.27, 0],
					[0.35, -0.04, "in"], [0.4, 0.13, "out"], [0.46, 0.1], [0.52, -0.06, "out"], [0.6, 0],
					[0.66, -0.02, "in"], [0.7, 0.08, "out"], [0.78, -0.02], [0.85, 0]]),
				"lift": _keys(t, [[0, 0], [0.14, 0], [0.26, 0.2, "out"], [0.38, 0, "in"], [0.48, 0], [0.57, 0.11, "out"],
					[0.66, 0, "in"], [0.85, 0]]),
				"mouth": _keys(t, [[0, 0], [0.1, 0.4], [0.7, 0.4], [0.85, 0]]),
				"eyes": _keys(t, [[0, 0], [0.12, 0.35], [0.7, 0.35], [0.85, 0]]),
			}
		"wiggle":
			# A side-to-side wiggle, the star wagging double time.
			var wiggle := _keys(t, [[0, 0], [0.1, 1, "out"], [0.7, 1], [0.9, 0]])
			return {
				"roll": sin(t * TAU * 4.0) * 0.16 * wiggle * side,
				"yaw": -sin(t * TAU * 4.0) * 0.1 * wiggle * side,
				"squash": absf(sin(t * TAU * 4.0)) * 0.05 * wiggle,
				"spin": sin(t * TAU * 8.0) * 0.7 * wiggle,
				"eyes": 0.3 * wiggle,
			}
		"tilt":
			# A curious tilt of the head: a dip the other way, a snap with a blink, a hold, back.
			return {
				"roll": _keys(t, [[0, 0], [0.1, -0.06 * side, "out"], [0.26, 0.3 * side, "back"], [1.0, 0.29 * side],
					[1.25, 0], [1.3, 0]]),
				"squash": _keys(t, [[0, 0], [0.1, 0.06, "out"], [0.24, -0.04, "out"], [0.36, 0], [1.3, 0]]),
				"pitch": _keys(t, [[0, 0], [0.26, -0.05], [1.0, -0.05], [1.25, 0]]),
				"eyes": _keys(t, [[0, 0], [0.18, 0], [0.24, 1, "in"], [0.32, 0, "out"], [1.3, 0]]),
			}
		"snuggle":
			# Asleep: nuzzles into the pillow and settles.
			return {
				"squash": _keys(t, [[0, 0], [0.45, 0.08], [1.0, 0.06], [1.6, 0]]),
				"roll": _keys(t, [[0, 0], [0.4, 0.07 * side], [0.8, -0.05 * side], [1.2, 0.02 * side], [1.6, 0]]),
				"yaw": _keys(t, [[0, 0], [0.5, 0.08 * side], [1.1, -0.04 * side], [1.6, 0]]),
				"mouth": _keys(t, [[0, 0], [0.5, 0.2], [1.0, 0.2], [1.6, 0]]),
			}
		"sigh":
			# Low on something: a slow breath in, a short hold, a heavy breath out that droops.
			return {
				"squash": _keys(t, [[0, 0], [0.55, -0.06], [0.72, -0.07], [0.95, 0.1, "out"], [1.5, 0]]),
				"lift": _keys(t, [[0, 0], [0.55, 0.03], [0.72, 0.03], [0.95, 0, "in"], [1.5, 0]]),
				"pitch": _keys(t, [[0, 0], [0.55, -0.08], [0.72, -0.09], [0.95, 0.12, "out"], [1.15, 0.12], [1.5, 0]]),
				"roll": _keys(t, [[0, 0], [0.72, 0], [0.95, 0.05 * side, "out"], [1.15, 0.05 * side], [1.5, 0]]),
				"eyes": _keys(t, [[0, 0], [0.55, 0.2], [0.95, 0.6, "out"], [1.2, 0.6], [1.5, 0]]),
				"mouth": _keys(t, [[0, 0], [0.72, 0], [0.85, 0.4, "out"], [1.1, 0.1], [1.3, 0]]),
			}
	return {}


## Keyframes: [[time, value], ...], eased in and out between neighbors. A third item eases the move
## into that key instead: "out" decelerates into it (a snap or a rise), "in" accelerates into it (a
## fall) and "back" overshoots it by about 5% and settles.
static func _keys(t: float, keys: Array) -> float:
	if t <= float(keys[0][0]):
		return float(keys[0][1])
	for i in range(1, keys.size()):
		var key: Array = keys[i]
		if t <= float(key[0]):
			var start: Array = keys[i - 1]
			var u := (t - float(start[0])) / maxf(0.0001, float(key[0]) - float(start[0]))
			return lerpf(float(start[1]), float(key[1]), _ease(u, String(key[2]) if key.size() > 2 else ""))
	return float(keys[-1][1])


static func _ease(u: float, kind: String) -> float:
	match kind:
		"in":
			return u * u
		"out":
			return 1.0 - (1.0 - u) * (1.0 - u)
		"back":
			var v := u - 1.0
			return 1.0 + v * v * (2.2 * v + 1.2)
	return u * u * (3.0 - 2.0 * u)


## Looks somewhere new every few seconds while idle: a quick turn that eases into a hold, often
## with a blink, and back to the player about half the time. Asleep, it looks straight ahead.
func _look_around(delta: float) -> void:
	_look_time += delta
	if asleep or reduced_motion:
		if _look_to != Vector2.ZERO:
			_look_from = _look
			_look_to = Vector2.ZERO
			_look_time = 0.0
	elif _clip == "":
		_look_left -= delta
		if _look_left <= 0.0:
			_look_from = _look
			if _look_to != Vector2.ZERO and randf() < 0.55:
				_look_to = Vector2.ZERO
			else:
				_look_to = Vector2(randf_range(0.15, 0.4) * (1.0 if randf() < 0.5 else -1.0), randf_range(-0.07, 0.05))
			_look_time = 0.0
			_look_left = randf_range(1.6, 4.5)
			if randf() < 0.6:
				_start_blink()
	var u := clampf(_look_time / LOOK_TURN, 0.0, 1.0)
	_look = _look_from.lerp(_look_to, 1.0 - pow(1.0 - u, 3.0))


## A blink every 3–6 seconds while awake, sometimes two in a row: a fast close, a short hold and a
## softer open. Heavy and slow when a need is low.
func _blink(delta: float) -> float:
	if _blink_time >= 0.0:
		_blink_time += delta
		var slow := 1.6 if low else 1.0
		var closure := _keys(_blink_time / slow, [[0, 0], [0.05, 1, "in"], [0.09, 1], [0.19, 0, "out"]])
		if _blink_time >= 0.19 * slow:
			_blink_time = -1.0
		return closure
	_blink_left -= delta
	if _blink_left <= 0.0:
		_start_blink()
	return 0.0


func _start_blink() -> void:
	if _blink_time >= 0.0:
		return
	_blink_time = -1.0 if asleep else 0.0
	_blink_left = 0.3 if randf() < 0.2 else randf_range(3.0, 6.0)


## The tail star sways lazily; while the pet is content it breaks into bursts of three quick wags.
func _wag(delta: float) -> float:
	if asleep:
		_wag_time = -1.0
		return 0.0
	var lazy := sin(_time * TAU / 2.4) * 0.1
	if _wag_time >= 0.0:
		_wag_time += delta
		if _wag_time < WAG_BURST:
			return lazy + sin(_wag_time * TAU * 3.0 / WAG_BURST) * 0.4 * sin(PI * _wag_time / WAG_BURST)
		_wag_time = -1.0
	elif not low:
		_wag_left -= delta
		if _wag_left <= 0.0:
			_wag_time = 0.0
			_wag_left = randf_range(3.0, 7.0)
	return lazy


## The star lags behind the body and overshoots: a spring flung against every change in the
## body's speed, so it whips around in a spin and bobs after a landing.
func _follow_through(motion: Vector3, delta: float) -> float:
	var step := clampf(delta, 0.001, 0.05)
	var moved := Vector3(wrapf(motion.x - _last_motion.x, -PI, PI), motion.y - _last_motion.y, motion.z - _last_motion.z)
	var velocity := moved / step if _tracking else Vector3.ZERO
	var change := velocity - _last_velocity if _tracking else Vector3.ZERO
	_tracking = true
	_last_motion = motion
	_last_velocity = velocity
	_star_speed -= change.dot(STAR_FLING)
	_star_speed += (-STAR_STIFFNESS * _star_angle - STAR_DAMPING * _star_speed) * step
	_star_angle = clampf(_star_angle + _star_speed * step, -1.2, 1.2)
	return _star_angle


## Shuts the eyes by squashing them into a line about their centers (highlights hide once they are
## mostly shut, and grow about their own centers with `shine`) and opens the mouth by stretching it
## down about its center.
func _show_face(closure: float, mouth_open: float, shine: float) -> void:
	var squash := 1.0 - closure * (1.0 - CLOSED_EYE)
	var glint := 1.0 + 0.35 * shine
	for eye: Dictionary in _eyes:
		var center: Vector3 = eye.center
		var lid := Vector3(1, squash, 1)
		for part: MeshInstance3D in eye.parts:
			part.transform = Transform3D(Basis.from_scale(lid), center - center * lid + Vector3(0, 0, 0.02 * closure))
		for highlight: Dictionary in eye.highlights:
			var mesh: MeshInstance3D = highlight.mesh
			var own: Vector3 = highlight.center
			mesh.visible = closure < 0.6
			mesh.transform = Transform3D(Basis.from_scale(lid * glint), center - center * lid + lid * own * (1.0 - glint))
	var open := Vector3(1.0 + 0.15 * mouth_open, 1.0 + 0.9 * mouth_open, 1.0)
	for part: MeshInstance3D in _mouth:
		part.transform = Transform3D(Basis.from_scale(open), _mouth_center - _mouth_center * open)


func _show_star(spin: float) -> void:
	if _star == null:
		return
	var turn := Basis(STAR_AXIS.normalized(), spin)
	_star.transform = Transform3D(turn, _star_center - turn * _star_center)


func _find_parts(model: Node3D) -> void:
	var by_name := {}
	for mesh in _meshes(model):
		by_name[String(mesh.name).replace("_", ".")] = mesh
	for side in ["L", "R"]:
		var eye: MeshInstance3D = by_name.get("Eye." + side)
		if eye == null:
			continue
		_parts = eye.get_parent()
		var highlights: Array[Dictionary] = []
		for index in ["1", "2"]:
			var highlight: MeshInstance3D = by_name.get("Highlight%s.%s" % [index, side])
			if highlight:
				highlights.append({"mesh": highlight, "center": highlight.get_aabb().get_center()})
		_eyes.append({"parts": [eye], "highlights": highlights, "center": eye.get_aabb().get_center()})
	for key in ["Mouth", "Tongue"]:
		if by_name.has(key):
			_mouth.append(by_name[key])
	if by_name.has("Mouth"):
		_mouth_center = (by_name.Mouth as MeshInstance3D).get_aabb().get_center()
	_star = by_name.get("Star")
	if _star:
		_star_center = _star.get_aabb().get_center()


func _build_suds() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(1, 1, 1, 0.88)
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness = 0.15
	material.rim_enabled = true
	material.rim = 0.6
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	mesh.radial_segments = 16
	mesh.rings = 8
	for spec: Array in SUDS:
		var bubble := MeshInstance3D.new()
		bubble.mesh = mesh
		bubble.material_override = material
		bubble.position = spec[0]
		bubble.visible = false
		bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bubble.layers = LAYER
		_body.add_child(bubble)
		_suds.append(bubble)


func _build_smudges() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("8F6B52")
	material.roughness = 0.95
	var mesh := SphereMesh.new()
	mesh.radius = 1.0
	mesh.height = 2.0
	for spec: Array in SMUDGES:
		var smudge := MeshInstance3D.new()
		smudge.mesh = mesh
		smudge.material_override = material
		smudge.position = spec[0]
		smudge.scale = spec[1]
		smudge.visible = false
		smudge.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		smudge.layers = LAYER
		_body.add_child(smudge)
		_smudges.append(smudge)


## A soft round shadow, darkest in the middle and tinted plum (art bible, section 5.3), for
## anything that has to sit on the floor.
static func contact_shadow() -> ImageTexture:
	if _contact == null:
		var size := 64
		var image := Image.create(size, size, false, Image.FORMAT_RGBA8)
		for y in size:
			for x in size:
				var r := Vector2(x + 0.5, y + 0.5).distance_to(Vector2(size, size) / 2.0) / (size / 2.0)
				image.set_pixel(x, y, Color(0.22, 0.13, 0.25, 0.85 * (1.0 - smoothstep(0.3, 1.0, r))))
		_contact = ImageTexture.create_from_image(image)
	return _contact


func _dress(model: Node3D) -> void:
	for mesh in _meshes(model):
		mesh.layers = LAYER
		var material := mesh.get_active_material(0) as StandardMaterial3D
		if material and COATS.has(material.resource_name):
			var coat: Array = COATS[material.resource_name]
			material.clearcoat_enabled = true
			material.clearcoat = coat[0]
			material.clearcoat_roughness = coat[1]
			if material.resource_name in SKIN_SURFACES:
				_skin_meshes.append(mesh)
			if material.resource_name == "Body":
				_shop_body_mesh = mesh


## The contact shadow under the feet. Its box reaches well below them, so the shadow stays on the
## floor through a hop, fading as the pet rises.
func _build_contact_shadow() -> void:
	var shadow := Decal.new()
	shadow.texture_albedo = contact_shadow()
	shadow.size = Vector3(1.8, 1.6, 1.4)
	shadow.position = Vector3(0, 0, 0.12)
	shadow.cull_mask = 0xFFFFF & ~LAYER
	shadow.upper_fade = 1.0
	shadow.lower_fade = 1.0
	shadow.normal_fade = 0.6
	add_child(shadow)


static func _meshes(root: Node) -> Array[MeshInstance3D]:
	var found: Array[MeshInstance3D] = []
	for child in root.find_children("*", "MeshInstance3D", true, false):
		found.append(child as MeshInstance3D)
	return found


## The model's bounds in its own space, before it is fitted to the pet's height.
static func _bounds(model: Node3D) -> AABB:
	var box := AABB()
	var first := true
	var to_model := model.global_transform.affine_inverse()
	for mesh in _meshes(model):
		var part := (to_model * mesh.global_transform) * mesh.get_aabb()
		box = part if first else box.merge(part)
		first = false
	return box
