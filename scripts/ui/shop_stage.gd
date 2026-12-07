class_name ShopStage
extends SubViewportContainer
## The Blender shop is rendered separately so its camera can travel without moving the pet's room.

signal arrived

const SHOP_MODEL := "res://assets/rooms/blender/shop.glb"
const FOOD_MODEL := "res://assets/rooms/blender/food-%s.glb"
const STATIONS := ["Food", "Outfits", "Coins"]
const SLOT_COUNTS := [6, 6, 3]
const CENTER_HEIGHTS := [0.30, 0.34, 0.28]
const CAMERA_FOV := 50.0
const PORTRAIT_ASPECT := 0.46
const MASCOT_SCALE := 0.75

var moving := false

var _view: SubViewport
var _world: Node3D
var _model: Node3D
var _camera: Camera3D
var _ambient: AnimationPlayer
var _travel: Tween
var _halo: MeshInstance3D
var _highlight: Tween
var _lifted: Node3D
var _mascot: Pet
var _mascot_outfit := ""
var _selected := -1
var _station := -1
var _reduced_motion := false
var _christmas := false
var _slots := [[], [], []]
var _stock_ids := [[], [], []]
var _stock_nodes := [[], [], []]


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	focus_mode = Control.FOCUS_NONE
	stretch = true
	_reduced_motion = ReduceMotion.enabled()
	visibility_changed.connect(_update_visibility)


func show_station(section: int, instant: bool = false) -> void:
	if section < 0 or section >= STATIONS.size() or not _ensure_stage():
		return
	var position_marker := _marker("ShopCamera" + STATIONS[section])
	var aim_marker := _marker("ShopAim" + STATIONS[section])
	if not is_instance_valid(position_marker) or not is_instance_valid(aim_marker):
		return
	var stop := Transform3D(
		Basis.looking_at(aim_marker.global_position - position_marker.global_position),
		position_marker.global_position)
	var first_stop := _station == -1
	if section != _station:
		select_product(-1)
	_station = section
	_cancel_travel()
	var host_marker := _marker("ShopHost" + STATIONS[section])
	var host_end := host_marker.global_position if host_marker else Vector3.ZERO
	if host_marker and not _mascot.visible:
		_mascot.place(host_end)
	_mascot.visible = host_marker != null
	_mascot.set_process(is_visible_in_tree() and _mascot.visible)
	if instant or first_stop or _reduced_motion or _camera.global_position.is_equal_approx(stop.origin):
		_camera.global_transform = stop
		if host_marker:
			_mascot.place(host_end)
		arrived.emit()
		return
	var start := _camera.global_transform
	var distance := start.origin.distance_to(stop.origin)
	var host_start := _mascot.position
	if host_marker:
		_mascot.set_shop_walk(signf(host_end.x - host_start.x))
	moving = true
	_travel = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_travel.tween_method(_travel_step.bind(start, stop, host_start, host_end), 0.0, 1.0,
		clampf(0.40 + distance * 0.24, 0.70, 3.0))
	_travel.tween_callback(_arrive.bind(stop, host_end))


func set_products(section: int, products: Array) -> void:
	if section < 0 or section >= STATIONS.size() or not _ensure_stage():
		return
	# The coin displays are authored directly in Blender.
	if section == 2:
		return
	var keys: Array[String] = []
	for i in mini(SLOT_COUNTS[section], products.size()):
		keys.append(String(products[i].id))
	if keys == _stock_ids[section]:
		return
	if _station == section:
		select_product(-1)
	for node: Node3D in _stock_nodes[section]:
		if is_instance_valid(node):
			node.get_parent().remove_child(node)
			node.queue_free()
	_stock_nodes[section] = []
	_stock_ids[section] = keys
	for index in keys.size():
		var pedestal: Node3D = _slots[section][index]
		var display: Node3D
		if is_instance_valid(pedestal):
			display = _show_food(pedestal, keys[index]) if section == 0 else _show_outfit(pedestal, keys[index])
		_stock_nodes[section].append(display)


func product_point(index: int) -> Vector2:
	return _project_product(index, CENTER_HEIGHTS[_station]) if _station >= 0 else Vector2(-1, -1)


func product_label_point(index: int) -> Vector2:
	return _project_product(index, -0.16)


func mascot_point() -> Vector2:
	if not is_instance_valid(_mascot) or not _mascot.is_visible_in_tree():
		return Vector2(-1, -1)
	return _project_point(_mascot.to_global(Vector3(0.0, 0.69, 0.15)))


func set_mascot_outfit(id: String) -> void:
	_mascot_outfit = id
	if _mascot:
		_mascot.wear_outfit(id)


func react_mascot(clip: String) -> void:
	if _mascot and _mascot.is_visible_in_tree() and not moving:
		_mascot.react(clip)


func select_product(index: int) -> void:
	if _halo == null or _selected == index:
		return
	if _highlight and _highlight.is_valid():
		_highlight.kill()
	if is_instance_valid(_lifted):
		_lifted.position.y = 0.0
	_lifted = null
	_selected = index
	_halo.hide()
	var pedestal := _pedestal(index)
	if not is_instance_valid(pedestal):
		return
	_halo.global_position = pedestal.global_position + Vector3(0.0, 0.018, 0.0)
	_halo.show()
	react_mascot("glance")
	if _reduced_motion or index >= _stock_nodes[_station].size():
		return
	_lifted = _stock_nodes[_station][index]
	if is_instance_valid(_lifted):
		_highlight = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		_highlight.tween_property(_lifted, "position:y", 0.10, 0.20)


## The shop wears its Christmas dressing while the Christmas Market is open.
func dress_for_christmas(active: bool) -> void:
	if active == _christmas:
		return
	_christmas = active
	if _model:
		SeasonalDecor.dress(_model, active)


func _ensure_stage() -> bool:
	if _view != null:
		return true
	if not ResourceLoader.exists(SHOP_MODEL, "PackedScene"):
		return false
	var scene := load(SHOP_MODEL) as PackedScene
	_view = SubViewport.new()
	_view.name = "ShopViewport"
	_view.world_3d = World3D.new()
	_view.msaa_3d = Viewport.MSAA_2X
	_view.gui_disable_input = true
	add_child(_view)
	_world = Node3D.new()
	_view.add_child(_world)
	_model = scene.instantiate() as Node3D
	_world.add_child(_model)
	SeasonalDecor.dress(_model, _christmas)
	for shape in _model.find_children("Shadowless*", "MeshInstance3D", true, false):
		(shape as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for section in STATIONS.size():
		for index in SLOT_COUNTS[section]:
			_slots[section].append(_marker("%s%02d" % [STATIONS[section], index + 1]))
	add_lights(_world)
	_build_halo()
	_build_mascot()
	_camera = Camera3D.new()
	_camera.far = 42.0
	_camera.keep_aspect = Camera3D.KEEP_HEIGHT
	_world.add_child(_camera)
	_camera.make_current()
	_view.size_changed.connect(_frame_camera)
	_frame_camera()
	_prepare_ambient()
	_update_visibility()
	return true


func _marker(marker_name: String) -> Node3D:
	return _model.find_child(marker_name, true, false) as Node3D


func _pedestal(index: int) -> Node3D:
	if _station < 0 or index < 0 or index >= _slots[_station].size():
		return null
	return _slots[_station][index] as Node3D


func _project_product(index: int, offset_y: float) -> Vector2:
	var pedestal := _pedestal(index)
	if not is_instance_valid(pedestal):
		return Vector2(-1, -1)
	return _project_point(pedestal.global_position + Vector3(0.0, offset_y, 0.0))


func _project_point(point: Vector3) -> Vector2:
	if not _camera or _camera.is_position_behind(point):
		return Vector2(-1, -1)
	return _camera.unproject_position(point) * (size / Vector2(_view.size))


func _frame_camera() -> void:
	var aspect := float(_view.size.x) / maxf(1.0, _view.size.y)
	var ratio := PORTRAIT_ASPECT / maxf(0.30, aspect)
	_camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(CAMERA_FOV * 0.5)) * maxf(1.0, ratio)))


func _cancel_travel() -> void:
	if _travel and _travel.is_valid():
		_travel.kill()
	if _mascot:
		_mascot.set_shop_walk(0.0)
	moving = false


func _travel_step(amount: float, start: Transform3D, stop: Transform3D, host_start: Vector3, host_end: Vector3) -> void:
	var pose := start.interpolate_with(stop, amount)
	pose.origin += Vector3(0.0, 0.15, 0.56) * sin(amount * PI)
	_camera.global_transform = pose
	if _mascot.visible:
		_mascot.position = host_start.lerp(host_end, amount)


func _arrive(stop: Transform3D, host_end: Vector3) -> void:
	_camera.global_transform = stop
	if _mascot.visible:
		_mascot.position = host_end
		_mascot.set_shop_walk(0.0)
	moving = false
	arrived.emit()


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
	_mascot.set_process(active and _mascot.visible)
	if active:
		_view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
		if _ambient:
			_ambient.play()
	else:
		_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		_cancel_travel()
		select_product(-1)
		if _ambient:
			_ambient.pause()


func _build_mascot() -> void:
	_mascot = Pet.new()
	_mascot.name = "ShopMascot"
	_mascot.reduced_motion = _reduced_motion
	_mascot.scale = Vector3.ONE * MASCOT_SCALE
	_mascot.hide()
	_world.add_child(_mascot)
	_mascot.wear_outfit(_mascot_outfit)


func _show_food(pedestal: Node3D, id: String) -> Node3D:
	var packed := load(FOOD_MODEL % id) as PackedScene
	if packed == null:
		return null
	var stand := Node3D.new()
	pedestal.add_child(stand)
	var food := packed.instantiate() as Node3D
	stand.add_child(food)
	var inverse := stand.global_transform.affine_inverse()
	var bounds := AABB()
	var first := true
	for child in food.find_children("*", "MeshInstance3D", true, false):
		var mesh := child as MeshInstance3D
		var shape := (inverse * mesh.global_transform) * mesh.get_aabb()
		bounds = shape if first else bounds.merge(shape)
		first = false
	var fit := minf(1.6, 0.75 / maxf(0.01, bounds.size[bounds.size.max_axis_index()]))
	food.scale = Vector3.ONE * fit
	var middle := bounds.get_center()
	food.position = -Vector3(middle.x, bounds.position.y, middle.z) * fit
	return stand


func _show_outfit(pedestal: Node3D, id: String) -> Node3D:
	var mannequin := Pet.new()
	mannequin.reduced_motion = true
	pedestal.add_child(mannequin)
	mannequin.wear_outfit(id)
	mannequin.set_process(false)
	mannequin.scale = Vector3.ONE * 0.56
	return mannequin


func _build_halo() -> void:
	var ring := TorusMesh.new()
	ring.inner_radius = 0.42
	ring.outer_radius = 0.452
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


## The market's warm lighting, shared with the rewards hall.
static func add_lights(world: Node3D) -> void:
	var settings := Environment.new()
	settings.background_mode = Environment.BG_COLOR
	settings.background_color = Color("F4DCCB")
	settings.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	settings.ambient_light_color = Color("FFF6F4")
	settings.ambient_light_energy = 0.65
	settings.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	settings.tonemap_white = 6.0
	settings.tonemap_exposure = 1.24
	settings.adjustment_enabled = true
	settings.adjustment_contrast = 1.04
	settings.adjustment_saturation = 1.24
	var environment := WorldEnvironment.new()
	environment.environment = settings
	world.add_child(environment)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("FFF1D8")
	sun.light_energy = 0.98
	sun.shadow_enabled = true
	sun.shadow_blur = 2.2
	sun.shadow_opacity = 0.52
	sun.directional_shadow_max_distance = 23.0
	world.add_child(sun)
	sun.look_at_from_position(Vector3(-2.4, 8.0, 6.0), Vector3(0.0, 1.0, -1.0))
	var fill := DirectionalLight3D.new()
	fill.light_color = Color("D9E5FF")
	fill.light_energy = 0.32
	fill.light_specular = 0.15
	world.add_child(fill)
	fill.look_at_from_position(Vector3(4.0, 4.0, 1.0), Vector3(0.0, 1.0, 0.0))
