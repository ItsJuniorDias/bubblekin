extends SceneTree
## Checks the Christmas dressing of the rooms and the shop: every model has December pieces, and the
## season shows exactly one of each pair, such as the den's plant and its Christmas tree.
## Run: godot --headless --path . --script res://tests/test_rooms.gd

const ROOMS := ["den", "kitchen", "bath", "loft", "loft-night"]
const MODEL_PATH := "res://assets/rooms/blender/%s.glb"
## Markers the game reads stay outside the seasonal groups, so hiding one never moves gameplay.
const MARKERS := ["MessA", "MessB", "MessC"]
## The shop's camera stops, the host's spots and the product stands.
const SHOP_MARKERS := ["ShopCameraFood", "ShopAimOutfits", "ShopHostCoins", "Food01", "Outfits06", "Coins03"]
const SHOP_STATIONS := ["Food", "Outfits", "Coins"]

var _checks := 0
var _failures := 0


func _initialize() -> void:
	for key in ROOMS:
		_test_room_dresses_for_the_season(key, MARKERS)
	_test_room_dresses_for_the_season("shop", SHOP_MARKERS)
	_test_den_trades_its_plant_for_a_tree()
	_test_shop_signs_wear_their_snow()
	print("%d checks, %d failed" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _check(condition: bool, label: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error("FAIL: " + label)
		print("FAIL: " + label)


func _room(key: String) -> Node3D:
	return (load(MODEL_PATH % key) as PackedScene).instantiate() as Node3D


## Present, and visible itself and through every parent up to the room.
func _shown(node: Node) -> bool:
	if node == null:
		return false
	while node is Node3D:
		if not (node as Node3D).visible:
			return false
		node = node.get_parent()
	return true


func _test_room_dresses_for_the_season(key: String, markers: Array) -> void:
	var stage := _room(key)
	var christmas := stage.find_children("ChristmasDecor*", "Node3D", true, false)
	var everyday := stage.find_children("EverydayDecor*", "Node3D", true, false)
	_check(not christmas.is_empty(), "%s has Christmas pieces" % key)
	for december in [true, false]:
		SeasonalDecor.dress(stage, december)
		_check(christmas.all(func(node: Node) -> bool: return _shown(node) == december),
				"%s shows its Christmas pieces only in December (%s)" % [key, december])
		_check(everyday.all(func(node: Node) -> bool: return (node as Node3D).visible != december),
				"%s hides its everyday pieces only in December (%s)" % [key, december])
		for marker in markers:
			_check(_shown(stage.find_child(marker, true, false)), "%s keeps %s in every season" % [key, marker])
	stage.free()


func _test_den_trades_its_plant_for_a_tree() -> void:
	var den := _room("den")
	var plant := den.find_child("Pilea in a terracotta pot", true, false)
	var tree := den.find_child("Christmas tree", true, false)
	_check(plant != null and tree != null, "the den has both the plant and the tree")
	if plant and tree:
		SeasonalDecor.dress(den, true)
		_check(_shown(tree) and not _shown(plant), "in December the tree stands in the plant's corner")
		SeasonalDecor.dress(den, false)
		_check(_shown(plant) and not _shown(tree), "the rest of the year the plant is back")
	den.free()


## Each category sign carries its own snow and holly, so the dressing sways with the sign.
func _test_shop_signs_wear_their_snow() -> void:
	var shop := _room("shop")
	for station in SHOP_STATIONS:
		var sign := shop.find_child("%s moving category badge" % station, true, false)
		var dressing: Array[Node] = []
		if sign:
			dressing = sign.find_children("ChristmasDecor*", "Node3D", true, false)
		_check(dressing.size() == 1, "the %s sign wears its Christmas snow" % station)
	shop.free()
