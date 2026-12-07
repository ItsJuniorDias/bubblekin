extends Node
## Puts the cottage and the interface together.


func _ready() -> void:
	if OS.is_debug_build():
		DevTools.prepare()
	var world := RoomWorld.new()
	add_child(world)
	var hud := Hud.new()
	add_child(hud)
	hud.setup(world)
	if OS.is_debug_build():
		var tools := DevTools.new()
		tools.world = world
		tools.hud = hud
		add_child(tools)
