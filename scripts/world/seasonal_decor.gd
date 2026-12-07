class_name SeasonalDecor
extends RefCounted
## The Christmas dressing of the rooms and the shop. Each Blender model keeps its December pieces under
## ChristmasDecor nodes and the pieces they replace (the den's plant, the green garden views) under
## EverydayDecor.


## Shows a model's Christmas pieces and hides what they replace, or the other way round.
static func dress(stage: Node, christmas: bool) -> void:
	for node in stage.find_children("ChristmasDecor*", "Node3D", true, false):
		(node as Node3D).visible = christmas
	for node in stage.find_children("EverydayDecor*", "Node3D", true, false):
		(node as Node3D).visible = not christmas
