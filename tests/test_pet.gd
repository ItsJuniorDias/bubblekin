extends SceneTree
## Checks the mascot's clips against the art bible's animation rules (section 12).
## Run: godot --headless --path . --script res://tests/test_pet.gd

const ANGLES := ["yaw", "pitch", "roll", "spin"]

var _checks := 0
var _failures := 0


func _initialize() -> void:
	_test_clips_start_and_end_at_rest()
	_test_eases_land_on_their_keys()
	_test_beats_match_the_clips()
	print("%d checks, %d failed" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _check(condition: bool, label: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error("FAIL: " + label)
		print("FAIL: " + label)


## Every clip starts and ends on the rest pose, either way round; a whole turn counts as rest.
func _test_clips_start_and_end_at_rest() -> void:
	for clip: String in Pet.CLIP_LENGTH:
		var length: float = Pet.CLIP_LENGTH[clip]
		for side: float in [1.0, -1.0]:
			for t: float in [0.0, length]:
				var pose := Pet._pose(clip, t, side)
				_check(not pose.is_empty(), "%s has a pose" % clip)
				for channel: String in pose:
					var value: float = pose[channel]
					var off := absf(wrapf(value, -PI, PI)) if channel in ANGLES else absf(value)
					_check(off < 0.001, "%s is at rest at %.2f s, but its %s is %.3f" % [clip, t, channel, value])


func _test_eases_land_on_their_keys() -> void:
	for kind: String in ["", "in", "out", "back"]:
		var keys: Array = [[0, 0], [1, 2, kind]] if kind != "" else [[0, 0], [1, 2]]
		_check(is_zero_approx(Pet._keys(0.0, keys)) and is_equal_approx(Pet._keys(1.0, keys), 2.0),
			"the '%s' ease starts and lands on its keys" % kind)
	_check(Pet._keys(0.5, [[0, 0], [1, 1, "in"]]) < 0.5, "an ease in starts slow")
	_check(Pet._keys(0.5, [[0, 0], [1, 1, "out"]]) > 0.5, "an ease out starts fast")
	var peak := 0.0
	for i in 101:
		peak = maxf(peak, Pet._keys(i / 100.0, [[0, 0], [1, 1, "back"]]))
	_check(peak > 1.02 and peak < 1.08, "a back ease overshoots a little (%.3f)" % peak)


## The world times the food's bites and the hop between rooms to these beats.
func _test_beats_match_the_clips() -> void:
	for bite: float in Pet.BITES:
		var pose := Pet._pose("nibble", bite, 1.0)
		_check(is_zero_approx(pose.mouth), "the mouth snaps shut on the bite at %.2f s" % bite)
	_check(is_zero_approx(Pet._pose("hop", Pet.HOP_LANDING, 1.0).lift), "a hop touches down at HOP_LANDING")
	_check(Pet._pose("hop", Pet.HOP_LANDING - 0.1, 1.0).lift > 0.1, "a hop is in the air before HOP_LANDING")
