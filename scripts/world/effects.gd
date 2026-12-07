class_name Effects
extends Node3D
## Short, sparse effects (art bible, section 12): four-point sparkles, soap puffs, crumbs, rinse
## water and sleepy z's. Each is a handful of tweened pieces that free themselves.

const SPARKLE := preload("res://assets/icons/sparkle.svg")


## A burst of sparkles, one after another: each pops up past its size, flies out and shrinks away.
func sparkle(at: Vector3, count: int = 7) -> void:
	for i in count:
		var piece := Sprite3D.new()
		piece.texture = SPARKLE
		piece.pixel_size = 0.0022
		piece.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		piece.shaded = false
		piece.no_depth_test = true
		piece.scale = Vector3.ONE * 0.01
		add_child(piece)
		piece.global_position = at
		var direction := Vector3(randf_range(-1, 1), randf_range(0.1, 1), randf_range(-0.2, 0.5)).normalized()
		var size := randf_range(0.75, 1.2)
		var delay := i * 0.025
		var tween := create_tween().set_parallel()
		tween.tween_property(piece, "global_position", at + direction * randf_range(0.45, 0.85), 0.6) \
			.set_delay(delay).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_property(piece, "scale", Vector3.ONE * size, 0.14).set_delay(delay) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.tween_property(piece, "scale", Vector3.ONE * 0.01, 0.3).set_delay(delay + 0.3) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.chain().tween_callback(piece.queue_free)


## Soft cream puffs, for scooping a mess.
func puff(at: Vector3) -> void:
	for i in 7:
		var ball := _ball(Color("FFF7E7"), 0.09)
		ball.global_position = at + Vector3(randf_range(-0.15, 0.15), 0.1, randf_range(-0.1, 0.1))
		var tween := create_tween().set_parallel()
		tween.tween_property(ball, "global_position", ball.global_position + Vector3(randf_range(-0.35, 0.35), randf_range(0.2, 0.5), 0.1), 0.5)
		tween.tween_property(ball, "scale", Vector3.ONE * 2.2, 0.5)
		tween.tween_property(ball.material_override, "albedo_color:a", 0.0, 0.5)
		tween.chain().tween_callback(ball.queue_free)


## Crumbs that spray from the pet's mouth while it eats: a little hop up, then a fall.
func crumbs(at: Vector3) -> void:
	for i in 6:
		var ball := _ball(Color("E6AA63"), randf_range(0.022, 0.035))
		ball.global_position = at
		var away := Vector3(randf_range(-0.3, 0.3), 0, randf_range(0.0, 0.3))
		var tween := create_tween().set_parallel()
		tween.tween_method(_toss.bind(ball, at, away, randf_range(0.08, 0.2)), 0.0, 1.0, 0.5)
		tween.tween_property(ball.material_override, "albedo_color:a", 0.0, 0.2).set_delay(0.3)
		tween.chain().tween_callback(ball.queue_free)


## Rinse water falling over the pet for `seconds`.
func rain(at: Vector3, seconds: float = 1.1) -> void:
	var drops := int(seconds * 22)
	for i in drops:
		var ball := _ball(Color("A9D3EE"), 0.035)
		ball.scale = Vector3(1, 2.2, 1)
		var start := at + Vector3(randf_range(-0.45, 0.45), 1.1, randf_range(-0.25, 0.3))
		ball.global_position = start
		ball.visible = false
		var tween := create_tween()
		tween.tween_interval(seconds * float(i) / drops)
		tween.tween_callback(func() -> void: ball.visible = true)
		tween.tween_property(ball, "global_position", start - Vector3(0, 1.25, 0), 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.tween_callback(ball.queue_free)


## One sleepy "z" that drifts up and fades.
func snooze(at: Vector3) -> void:
	var label := Label3D.new()
	label.text = "z"
	label.font_size = 96
	label.outline_size = 18
	label.modulate = Color("FFF7E7")
	label.outline_modulate = Color("61406F")
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.pixel_size = 0.004
	add_child(label)
	label.global_position = at
	label.scale = Vector3.ONE * 0.3
	var tween := create_tween().set_parallel()
	tween.tween_method(_drift.bind(label, at), 0.0, 1.0, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "scale", Vector3.ONE * 1.6, 1.85).set_delay(0.35)
	tween.tween_property(label, "modulate:a", 0.0, 0.8).set_delay(1.4)
	tween.tween_property(label, "outline_modulate:a", 0.0, 0.8).set_delay(1.4)
	tween.chain().tween_callback(label.queue_free)


## A crumb's arc: out at an even speed, up by `pop`, then down below where it started.
func _toss(u: float, ball: MeshInstance3D, from: Vector3, away: Vector3, pop: float) -> void:
	ball.global_position = from + away * u + Vector3(0, 4.0 * pop * u * (1.0 - u) - 0.55 * u * u, 0)


## A "z" rises on a lazy zigzag.
func _drift(u: float, label: Label3D, from: Vector3) -> void:
	label.global_position = from + Vector3(0.35 * u + sin(u * TAU * 1.25) * 0.08, 0.7 * u, 0)


func _ball(color: Color, radius: float) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 10
	mesh.rings = 5
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness = 0.4
	var ball := MeshInstance3D.new()
	ball.mesh = mesh
	ball.material_override = material
	ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ball)
	return ball
