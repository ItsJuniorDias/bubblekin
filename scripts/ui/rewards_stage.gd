class_name RewardsStage
extends SubViewportContainer
## The Blender rewards hall behind the daily rewards sheet. Each day of the week's check-in has its
## own gift: claimed gifts stand open with their tissue paper showing, today's gift bobs on a glowing ring and the rest stay wrapped.

const MODEL := "res://assets/rooms/blender/rewards.glb"
const DAYS := 7
const CAMERA_FOV := 50.0
const PORTRAIT_ASPECT := 0.46
const MASCOT_SCALE := 0.75

var _view: SubViewport
var _world: Node3D
var _model: Node3D
var _camera: Camera3D
var _ambient: AnimationPlayer
var _mascot: Pet
var _mascot_outfit := ""
var _halo: MeshInstance3D
var _gifts: Array[Node3D] = []
var _lids: Array[Node3D] = []
var _closed: Array[Transform3D] = []
var _bases: Array[Vector3] = []
var _sizes: Array[float] = []
var _bob: Tween
var _pop: Tween
var _celebrating := -1
var _reduced_motion := false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	focus_mode = Control.FOCUS_NONE
	stretch = true
	_reduced_motion = ReduceMotion.enabled()
	visibility_changed.connect(_update_visibility)


## True once the Blender model is loaded, so the sheet can make room for it.
func ensure_stage() -> bool:
	if _view != null:
		return true
	if not ResourceLoader.exists(MODEL, "PackedScene"):
		return false
	var scene := load(MODEL) as PackedScene
	_view = SubViewport.new()
	_view.name = "RewardsViewport"
	_view.world_3d = World3D.new()
	_view.msaa_3d = Viewport.MSAA_2X
	_view.gui_disable_input = true
	add_child(_view)
	_world = Node3D.new()
	_view.add_child(_world)
	_model = scene.instantiate() as Node3D
	_world.add_child(_model)
	for shape in _model.find_children("Shadowless*", "MeshInstance3D", true, false):
		(shape as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for day in DAYS:
		var gift := _marker("RewardGift%02d" % (day + 1))
		var lid := _marker("RewardGiftLid%02d" % (day + 1))
		_gifts.append(gift)
		_lids.append(lid)
		_closed.append(lid.transform if lid else Transform3D())
		_bases.append(gift.position if gift else Vector3.ZERO)
		_sizes.append(0.78 if day == DAYS - 1 else 0.5)
	ShopStage.add_lights(_world)
	_build_halo()
	_build_mascot()
	_camera = Camera3D.new()
	_camera.far = 42.0
	_camera.keep_aspect = Camera3D.KEEP_HEIGHT
	_world.add_child(_camera)
	_camera.make_current()
	var eye := _marker("RewardsCamera")
	var aim := _marker("RewardsAim")
	if eye and aim:
		_camera.global_transform = Transform3D(Basis.looking_at(aim.global_position - eye.global_position), eye.global_position)
	_view.size_changed.connect(_frame_camera)
	_frame_camera()
	_prepare_ambient()
	_update_visibility()
	return true


## `position` is the week day (1 to 7) shown in the sheet; it's waiting when `can_claim` is set.
func show_week(position: int, can_claim: bool) -> void:
	if not ensure_stage():
		return
	var claimed_through := position - 1 if can_claim else position
	for day in DAYS:
		if day == _celebrating:
			continue
		_set_open(day, day < claimed_through)
	_spotlight(position - 1 if can_claim else -1)


## Pops today's lid off, spinning away, and lets the host cheer.
func celebrate(position: int) -> void:
	var day := position - 1
	if not ensure_stage() or day < 0 or day >= DAYS or _lids[day] == null:
		return
	_spotlight(-1)
	if _mascot.visible:
		_mascot.react("cheer")
	if _reduced_motion:
		_set_open(day, true)
		return
	if _pop and _pop.is_valid():
		_pop.kill()
		_set_open(_celebrating, true)
	_celebrating = day
	var lid := _lids[day]
	var start := _closed[day]
	var peak := start.translated_local(Vector3(0.0, 0.9 * _sizes[day], 0.0)).rotated_local(Vector3.UP, 0.6)
	_set_open(day, false)
	var gift := _gifts[day]
	_pop = create_tween()
	_pop.tween_property(gift, "scale", Vector3(1.12, 0.86, 1.12), 0.10).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_pop.tween_property(gift, "scale", Vector3.ONE, 0.32).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	_pop.parallel().tween_method(func(t: float) -> void: lid.transform = start.interpolate_with(peak, t), 0.0, 1.0, 0.22)\
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_pop.tween_method(func(t: float) -> void:
		lid.transform = peak.rotated_local(Vector3.UP, t * 2.4).scaled_local(Vector3.ONE * maxf(0.01, 1.0 - t)), 0.0, 1.0, 0.34)\
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	_pop.tween_callback(func() -> void:
		_celebrating = -1
		_set_open(day, true))


func set_mascot_outfit(id: String) -> void:
	_mascot_outfit = id
	if _mascot:
		_mascot.wear_outfit(id)


func _set_open(day: int, open: bool) -> void:
	var lid := _lids[day]
	if lid:
		lid.transform = _closed[day]
		lid.visible = not open


## Lifts the waiting gift onto a glowing ring; -1 clears it.
func _spotlight(day: int) -> void:
	if _bob and _bob.is_valid():
		_bob.kill()
	for i in DAYS:
		if _gifts[i]:
			_gifts[i].position = _bases[i]
	_halo.visible = day >= 0 and _gifts[day] != null
	if not _halo.visible:
		return
	var gift := _gifts[day]
	var ring := 0.84 * _sizes[day] / 0.5
	_halo.global_position = gift.global_position + Vector3(0.0, 0.012, 0.0)
	_halo.scale = Vector3(ring, 1.0, ring)
	if _reduced_motion:
		return
	var base := _bases[day].y
	_bob = create_tween().set_loops()
	_bob.tween_property(gift, "position:y", base + 0.07, 0.55).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_bob.tween_property(gift, "position:y", base, 0.55).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _marker(marker_name: String) -> Node3D:
	return _model.find_child(marker_name, true, false) as Node3D


func _frame_camera() -> void:
	var aspect := float(_view.size.x) / maxf(1.0, _view.size.y)
	var ratio := PORTRAIT_ASPECT / maxf(0.30, aspect)
	_camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(CAMERA_FOV * 0.5)) * maxf(1.0, ratio)))


func _prepare_ambient() -> void:
	if _reduced_motion:
		return
	for child in _model.find_children("*", "AnimationPlayer", true, false):
		var player := child as AnimationPlayer
		for clip in player.get_animation_list():
			if clip != "RESET":
				player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
				player.assigned_animation = clip
				_ambient = player
				return


func _update_visibility() -> void:
	if _view == null:
		return
	var active := is_visible_in_tree()
	_mascot.set_process(active)
	_view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE if active else SubViewport.UPDATE_DISABLED
	if _ambient:
		if active:
			_ambient.play()
		else:
			_ambient.pause()


func _build_mascot() -> void:
	_mascot = Pet.new()
	_mascot.name = "RewardsMascot"
	_mascot.reduced_motion = _reduced_motion
	_mascot.scale = Vector3.ONE * MASCOT_SCALE
	_world.add_child(_mascot)
	_mascot.wear_outfit(_mascot_outfit)
	var host := _marker("RewardsHost")
	_mascot.place(host.global_position if host else Vector3.ZERO)


func _build_halo() -> void:
	var ring := TorusMesh.new()
	ring.inner_radius = 0.42
	ring.outer_radius = 0.46
	ring.rings = 32
	ring.ring_segments = 8
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color("FCE6A0")
	ring.material = glow
	_halo = MeshInstance3D.new()
	_halo.mesh = ring
	_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_halo.hide()
	_world.add_child(_halo)
