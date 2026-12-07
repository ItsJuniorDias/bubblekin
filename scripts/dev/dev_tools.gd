class_name DevTools
extends Node
## Debug builds only. F2 skips an hour, F3 skips ten minutes, F5 starts a new save.
##
## Scripted runs for screenshots, with arguments after `--`:
##   --fresh                    start from a new save
##   --needs=fun:20,energy:30   set needs (and bladder)
##   --poops=2  --coins=200  --stars=9  --level=3
##   --room=kitchen             go to a room
##   --do=sleep,bath,scrub,serve,rinse   run actions, one every half second
##   --open=pantry  --open=shop  open the pantry for the left plate, or the shop
##   --open=coins               open the shop's coin packs for StoreKit testing
##   --shot=/abs/path.png --frames=120   save a screenshot after n frames and quit
##   --nohud                    hide the interface, to look at the rooms alone

var world: RoomWorld
var hud: Hud
var _args := {}
var _frames := 0
var _steps: PackedStringArray = []


## Applies --fresh and the save edits. Main calls it before the rooms read the save, so a run
## always starts from the state its arguments describe.
static func prepare() -> void:
	var args := parse()
	if args.has("fresh"):
		Game.reset()
	var sim: PetSim = Game.sim
	if args.has("needs"):
		for pair in String(args.needs).split(","):
			var kv := pair.split(":")
			if kv[0] == "bladder":
				sim.data.pet.bladder = float(kv[1])
			else:
				sim.data.pet.needs[kv[0]] = float(kv[1])
	for key in ["coins", "stars"]:
		if args.has(key):
			sim.data.wallet[key] = int(args[key])
	if args.has("level"):
		sim.data.player.level = int(args.level)
	if args.has("poops"):
		sim.data.pet.poops = int(args.poops)


static func parse() -> Dictionary:
	var args := {}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--"):
			var parts := arg.substr(2).split("=", true, 1)
			args[parts[0]] = parts[1] if parts.size() > 1 else ""
	return args


func _ready() -> void:
	_args = parse()
	if _args.has("nohud"):
		hud.visible = false
	if _args.has("do"):
		_steps = String(_args.do).split(",")
	set_process(not _args.is_empty())


func _process(_delta: float) -> void:
	_frames += 1
	if _frames == 5 and _args.has("room"):
		world.go_to(_args.room)
	if _frames >= 50 and not _steps.is_empty() and _frames % 30 == 20:
		_run(_steps[0])
		_steps.remove_at(0)
	if _frames == 60 and _args.get("open", "") == "pantry":
		hud.open_pantry(0)
	if _frames == 60 and _args.get("open", "") == "shop":
		hud.open_shop()
	if _frames == 60 and _args.get("open", "") == "coins":
		hud.open_shop(PantrySheet.Section.COINS)
	if _args.has("shot") and _frames == int(_args.get("frames", "120")):
		get_viewport().get_texture().get_image().save_png(_args.shot)
		set_process(false)
		Sfx.quit_quietly()


func _run(step: String) -> void:
	match step:
		"sleep":
			world.lights_off()
		"wake":
			world.lights_on()
		"bath":
			world.start_bath()
		"scrub":
			world.scrub_tap()
		"rinse":
			world.rinse()
		"serve":
			world.serve(0, "pear")
		"eat":
			world.tap_plate(0)
		"play":
			world.play_toy()
		"potty":
			world.use_potty()
		"tickle":
			world._tap("pet")


func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return
	match key.keycode:
		KEY_F2:
			Game.skip(3600.0)
		KEY_F3:
			Game.skip(600.0)
		KEY_F5:
			Game.reset()
