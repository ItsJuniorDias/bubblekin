extends SceneTree
## Run: godot --headless --path . --script res://tests/test_challenges.gd

const DAY := 86400.0
const MIDNIGHT := 20_000.0 * DAY

var _checks := 0
var _failures := 0


func _initialize() -> void:
	_test_play_survives_a_reload()
	_test_meals_and_baths_use_successful_care()
	_test_midnight_rollover()
	_test_legacy_save_has_fresh_challenges()
	_test_all_challenges_pay_a_bonus_once()
	_test_streak_moves_daily_and_resets()
	_test_first_store_purchase_pays_double()
	print("%d checks, %d failed" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _test_play_survives_a_reload() -> void:
	var sim := PetSim.fresh(MIDNIGHT, 42)
	var first := sim.perform("play", {}, MIDNIGHT)
	_check(_challenge(sim, "play").progress == 1 and _completions(first).is_empty(),
		"one turn marks progress without paying the challenge reward")
	sim = _reload(sim)
	var before := sim.coins()
	var second := sim.perform("play", {}, MIDNIGHT)
	var events := _completions(second)
	var promised := int(_challenge(sim, "play").coins)
	_check(events.size() == 1 and events[0].id == "play" and events[0].coins == promised,
		"counting resumes after saving and emits the advertised reward")
	_check(sim.coins() == before + promised + int(second.rewards.coins), "the challenge coins reach the wallet")
	sim = _reload(sim)
	var repeat := sim.perform("play", {}, MIDNIGHT)
	_check(_challenge(sim, "play").complete and _challenge(sim, "play").progress == 2 and _completions(repeat).is_empty(),
		"a completed challenge stays capped and cannot pay again after a reload")


func _test_meals_and_baths_use_successful_care() -> void:
	var sim := PetSim.fresh(MIDNIGHT, 42)
	_check(not sim.perform("eat", {"plate": 0}, MIDNIGHT).ok and _challenge(sim, "eat").progress == 0,
		"refused care cannot advance a challenge")
	_check(sim.perform("serve", {"plate": 0, "food": "pear"}, MIDNIGHT).ok and _challenge(sim, "eat").progress == 0,
		"serving a meal alone does not count as feeding")
	sim.perform("eat", {"plate": 0}, MIDNIGHT)
	sim.perform("serve", {"plate": 0, "food": "pear"}, MIDNIGHT)
	var meal := sim.perform("eat", {"plate": 0}, MIDNIGHT)
	_check(_challenge(sim, "eat").complete and _completions(meal).size() == 1, "two eaten meals complete the goal")
	var bath := sim.perform("bath", {}, MIDNIGHT)
	_check(_challenge(sim, "bath").complete and _completions(bath).size() == 1, "a rinsed bath completes the goal")


func _test_midnight_rollover() -> void:
	var before_midnight := MIDNIGHT + DAY - 2.0
	var sim := PetSim.fresh(before_midnight, 42)
	sim.perform("bath", {}, before_midnight)
	_check(sim.daily_challenge_reset_at() == MIDNIGHT + DAY, "daily challenges reset at midnight UTC")
	sim.advance(before_midnight + 1.0)
	_check(_challenge(sim, "bath").complete, "progress stays complete until midnight")
	var wallet := sim.coins()
	sim.advance(MIDNIGHT + DAY)
	_check(_challenge(sim, "bath").progress == 0 and sim.coins() == wallet, "rollover clears progress and leaves earned coins")
	sim.perform("bath", {}, MIDNIGHT + DAY)
	sim.advance(before_midnight)
	_check(sim.daily_challenge_reset_at() == MIDNIGHT + 2.0 * DAY and _challenge(sim, "bath").complete,
		"moving the clock backward cannot reopen an earlier day")
	sim.advance(MIDNIGHT + 4.0 * DAY + 1.0)
	_check(sim.daily_challenge_reset_at() == MIDNIGHT + 5.0 * DAY and _challenge(sim, "bath").progress == 0,
		"skipping multiple days refreshes to the current day")


func _test_all_challenges_pay_a_bonus_once() -> void:
	var sim := PetSim.fresh(MIDNIGHT, 42)
	sim.perform("play", {}, MIDNIGHT)
	sim.perform("play", {}, MIDNIGHT)
	sim.perform("serve", {"plate": 0, "food": "pear"}, MIDNIGHT)
	sim.perform("eat", {"plate": 0}, MIDNIGHT)
	sim.perform("serve", {"plate": 0, "food": "pear"}, MIDNIGHT)
	sim.perform("eat", {"plate": 0}, MIDNIGHT)
	var stars := sim.stars()
	var bath := sim.perform("bath", {}, MIDNIGHT)
	var bonus: Array = bath.events.filter(func(e: Dictionary) -> bool: return e.type == "challenges_bonus")
	_check(sim.all_challenges_complete() and bonus.size() == 1, "the last challenge of the day pays the all-done bonus")
	_check(sim.stars() == stars + int(PetSim.ALL_CHALLENGES_BONUS.stars), "the bonus star reaches the wallet")
	sim = _reload(sim)
	var again := sim.perform("bath", {}, MIDNIGHT)
	_check(again.events.filter(func(e: Dictionary) -> bool: return e.type == "challenges_bonus").is_empty(),
		"the bonus cannot pay twice in one day, even after a reload")


func _test_streak_moves_daily_and_resets() -> void:
	var sim := PetSim.fresh(MIDNIGHT, 42)
	_check(sim.can_claim_streak(MIDNIGHT) and sim.streak_position(MIDNIGHT) == 1, "a new player has day 1 waiting")
	var coins := sim.coins()
	var first := sim.perform("claim_streak", {}, MIDNIGHT)
	_check(first.ok and first.streak == 1 and sim.coins() == coins + int(PetSim.STREAK_REWARDS[0].coins), "day 1 pays its coins")
	_check(not sim.perform("claim_streak", {}, MIDNIGHT + 60.0).ok, "one gift per day")
	sim = _reload(sim)
	_check(not sim.can_claim_streak(MIDNIGHT + 120.0), "a claimed day stays claimed after a reload")
	for day in range(1, 7):
		sim.perform("claim_streak", {}, MIDNIGHT + day * DAY)
	_check(sim.data.streak.count == 7, "seven straight days reach the end of the week")
	var stars := sim.stars()
	_check(sim.stars() == stars and sim.streak_position(MIDNIGHT + 7.0 * DAY) == 1, "after day 7 the week starts again")
	var week_two := sim.perform("claim_streak", {}, MIDNIGHT + 7.0 * DAY)
	_check(week_two.streak == 1, "the next day after a full week pays day 1")
	sim.perform("claim_streak", {}, MIDNIGHT + 8.0 * DAY)
	_check(sim.streak_position(MIDNIGHT + 10.0 * DAY) == 1, "missing a day restarts the week")
	_check(not sim.can_claim_streak(MIDNIGHT + 3.0 * DAY), "moving the clock backward cannot reopen a gift")
	var legacy := PetSim.fresh(MIDNIGHT, 42).data
	legacy.erase("streak")
	_check(PetSim.from_save(legacy, MIDNIGHT).can_claim_streak(MIDNIGHT), "old saves start a fresh streak")


func _test_first_store_purchase_pays_double() -> void:
	var sim := PetSim.fresh(MIDNIGHT, 42)
	_check(sim.store_grant(100) == 100 * PetSim.FIRST_PURCHASE_MULTIPLIER, "the first pack pays double")
	sim.data.store_purchases["t1"] = true
	_check(sim.store_grant(100) == 100, "later packs pay their listed coins")


func _test_legacy_save_has_fresh_challenges() -> void:
	var legacy := PetSim.fresh(MIDNIGHT, 42).data
	legacy.erase("daily_challenges")
	legacy.counters.play = 20
	var sim := PetSim.from_save(legacy, MIDNIGHT)
	_check(sim.daily_challenges().size() == 3 and _challenge(sim, "play").progress == 0,
		"old saves start with fresh daily challenges and preserve lifetime counters")
	_check(sim.data.counters.play == 20, "migrating challenge progress preserves lifetime play count")


func _reload(sim: PetSim) -> PetSim:
	return PetSim.from_save(JSON.parse_string(JSON.stringify(sim.data)), MIDNIGHT)


func _challenge(sim: PetSim, id: String) -> Dictionary:
	for row: Dictionary in sim.daily_challenges():
		if row.id == id:
			return row
	return {}


func _completions(result: Dictionary) -> Array:
	return result.events.filter(func(item: Dictionary) -> bool: return item.type == "challenge_complete")


func _check(condition: bool, label: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error("FAIL: " + label)
