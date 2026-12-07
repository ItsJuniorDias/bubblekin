extends SceneTree
## Replays the care rules against fixed timelines.
## Run: godot --headless --path . --script res://tests/test_sim.gd

const T0 := 1_800_000_000.0
const HOUR := 3600.0

var _checks := 0
var _failures := 0


func _initialize() -> void:
	_test_batch_matches_small_steps()
	_test_clock_going_backwards_changes_nothing()
	_test_long_absence_is_capped()
	_test_accident_leaves_a_mess()
	_test_sleep_completes_once_offline()
	_test_waking_early_keeps_earned_rest()
	_test_hurry_costs_stars()
	_test_serve_uses_stock_then_coins()
	_test_free_pear_when_coins_run_out()
	_test_buying_stocks_the_pantry()
	_test_christmas_market_schedule()
	_test_christmas_purchases_through_rollover()
	_test_refused_command_changes_nothing()
	_test_eating_and_cravings()
	_test_potty_and_scoop()
	_test_meals_bring_the_potty_sooner()
	_test_care_pays_once_when_full()
	_test_level_up()
	_test_save_round_trip()
	_test_store_purchase_save_migration()
	print("%d checks, %d failed" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _sim() -> PetSim:
	return PetSim.fresh(T0, 42)


func _check(condition: bool, label: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error("FAIL: " + label)
		print("FAIL: " + label)


func _near(a: float, b: float, label: String, tolerance: float = 1e-6) -> void:
	_check(absf(a - b) <= tolerance, "%s (%f vs %f)" % [label, a, b])


func _test_batch_matches_small_steps() -> void:
	var batch := _sim()
	var steps := _sim()
	batch.data.pet.bladder = 80.0
	steps.data.pet.bladder = 80.0
	var batch_events := batch.advance(T0 + 9 * HOUR)
	var step_events: Array = []
	for minute in range(1, 9 * 60 + 1):
		step_events.append_array(steps.advance(T0 + minute * 60.0))
	for key: String in Catalog.NEEDS:
		_near(batch.need(key), steps.need(key), "batch and steps agree on " + key)
	_near(batch.bladder(), steps.bladder(), "batch and steps agree on the bladder")
	_check(batch.poops() == steps.poops(), "batch and steps agree on the mess")
	_check(batch_events.size() == step_events.size(), "batch and steps raise the same events")


func _test_clock_going_backwards_changes_nothing() -> void:
	var sim := _sim()
	var before := JSON.stringify(sim.data)
	_check(sim.advance(T0 - HOUR).is_empty(), "no events when the clock goes back")
	_check(JSON.stringify(sim.data) == before, "state unchanged when the clock goes back")


func _test_long_absence_is_capped() -> void:
	var long := _sim()
	var capped := _sim()
	long.advance(T0 + 1000 * HOUR)
	capped.advance(T0 + PetSim.MAX_OFFLINE)
	for key: String in Catalog.NEEDS:
		_near(long.need(key), capped.need(key), "a long absence counts as the cap for " + key)
	_near(float(long.data.cursor), T0 + 1000 * HOUR, "the cursor still reaches now")


func _test_accident_leaves_a_mess() -> void:
	var sim := _sim()
	sim.data.pet.bladder = 90.0
	var events := sim.advance(T0 + HOUR)
	_check(events.size() == 1 and events[0].type == "accident", "one accident")
	var fills := 10.0 / PetSim.BLADDER_RATE * HOUR
	_near(float(events[0].at), T0 + fills, "the accident happens when the bladder fills", 1e-3)
	_check(sim.poops() == 1, "the accident leaves one mess")
	_near(sim.bladder(), (HOUR - fills) / HOUR * PetSim.BLADDER_RATE, "the bladder restarts after the accident")


func _test_sleep_completes_once_offline() -> void:
	var sim := _sim()
	sim.data.pet.needs.energy = 10.0
	sim.data.pet.bladder = 0.0
	_check(sim.perform("sleep", {}, T0).ok, "a tired pet goes to sleep")
	_near(sim.sleep_left(T0), 2 * HOUR, "the night lasts until energy is full")
	sim.advance(T0 + HOUR)
	_near(sim.need("energy"), 55.0, "energy recovers while asleep")
	_near(sim.bladder(), PetSim.BLADDER_RATE * PetSim.ASLEEP_FACTOR, "the bladder still fills more slowly during a nap")
	var events := sim.advance(T0 + 10 * HOUR)
	var woke := events.filter(func(item: Dictionary) -> bool: return item.type == "woke")
	_check(woke.size() == 1, "sleep completes exactly once")
	_check(not sim.is_asleep(), "the pet is awake after its deadline")
	_near(sim.need("energy"), 100.0 - 8 * PetSim.DECAY.energy, "energy drains again after waking")
	_check(sim.advance(T0 + 11 * HOUR).filter(func(item: Dictionary) -> bool: return item.type == "woke").is_empty(),
		"no second wake-up")


func _test_waking_early_keeps_earned_rest() -> void:
	var sim := _sim()
	sim.data.pet.needs.energy = 10.0
	sim.perform("sleep", {}, T0)
	_check(sim.perform("wake", {}, T0 + 0.5 * HOUR).ok, "the pet can be woken early")
	_near(sim.need("energy"), 32.5, "waking early keeps the rest earned so far")
	_check(sim.perform("sleep", {}, T0 + 0.5 * HOUR).ok, "a still-tired pet can sleep again")


func _test_hurry_costs_stars() -> void:
	var sim := _sim()
	sim.data.pet.needs.energy = 10.0
	sim.perform("sleep", {}, T0)
	var cost := sim.hurry_cost(T0)
	_check(cost == ceili(2.0 * HOUR / PetSim.HURRY_SECONDS), "two hours of sleep cost a star per hurry step")
	var refused := sim.perform("hurry", {}, T0)
	_check(not refused.ok and refused.reason == "no_stars", "hurrying needs enough stars")
	sim.data.wallet.stars = 10
	_check(sim.perform("hurry", {}, T0).ok, "hurrying with enough stars works")
	_check(sim.stars() == 10 - cost and not sim.is_asleep() and sim.need("energy") == 100.0, "hurrying wakes a rested pet")


func _test_serve_uses_stock_then_coins() -> void:
	var sim := _sim()
	var first := sim.perform("serve", {"plate": 0, "food": "pear"}, T0)
	_check(first.ok and first.get("from_stock", false), "the first pear comes from the pantry")
	var start: int = sim.data.wallet.coins
	_check(sim.stock("pear") == 1 and sim.coins() == start, "stock goes down, coins stay")
	_check(not sim.perform("serve", {"plate": 0, "food": "pear"}, T0).ok, "a plate holds one dish")
	var bought := sim.perform("serve", {"plate": 1, "food": "carrotBun"}, T0)
	_check(bought.ok and sim.coins() == start - int(Catalog.food("carrotBun").price), "a dish not in stock is bought with coins")
	_check(sim.plates() == ["pear", "carrotBun"], "both plates hold their dishes")
	var locked := _sim().perform("serve", {"plate": 0, "food": "oatCake"}, T0)
	_check(not locked.ok and locked.reason == "locked" and locked.level == 3, "locked food names its level")


func _test_free_pear_when_coins_run_out() -> void:
	var sim := _sim()
	sim.data.wallet.coins = 0
	sim.data.pantry.pear = 0
	var pear := {"plate": 0, "food": "pear"}
	_check(sim.can_serve_free_food("pear"), "a player without coins or pear stock can serve a pear")
	_check(sim.perform("serve", pear, T0).ok and sim.coins() == 0, "serving the recovery meal costs no coins")
	_check(sim.perform("eat", {"plate": 0}, T0).ok and sim.need("food") > 45.0, "the recovery meal meets hunger")
	_check(sim.perform("buy", pear, T0).reason == "no_coins", "stocking the pantry still costs coins")
	_check(sim.perform("serve", {"plate": 0, "food": "carrotBun"}, T0).reason == "no_coins", "other dishes retain their prices")
	var pear_price := int(Catalog.food("pear").price)
	sim.data.wallet.coins = pear_price
	_check(not sim.can_serve_free_food("pear"), "a player with enough coins sees the standard pear price")
	_check(sim.perform("serve", pear, T0).spent == {"coins": pear_price}, "serving a pear with enough coins charges its price")


func _test_buying_stocks_the_pantry() -> void:
	var sim := _sim()
	var price := int(Catalog.food("carrotBun").price)
	var left := sim.coins() - price
	var bought := sim.perform("buy", {"food": "carrotBun"}, T0)
	_check(bought.ok and sim.stock("carrotBun") == 1 and sim.coins() == left, "buying adds one dish and costs its price")
	_check(bought.spent == {"coins": price}, "a purchase names what it spent")
	var served := sim.perform("serve", {"plate": 0, "food": "carrotBun"}, T0)
	_check(served.ok and served.get("from_stock", false) and sim.coins() == left, "a bought dish is served for free")
	_check(sim.perform("buy", {"food": "oatCake"}, T0).reason == "locked", "locked dishes can't be bought")
	sim.data.player.level = 2
	sim.data.wallet.stars = int(Catalog.food("moonberryJam").price)
	var jam := sim.perform("buy", {"food": "moonberryJam"}, T0)
	_check(jam.ok and sim.stars() == 0 and sim.stock("moonberryJam") == 1, "star dishes cost stars")
	_check(sim.perform("buy", {"food": "moonberryJam"}, T0).reason == "no_stars", "buying needs enough stars")
	_check(sim.perform("buy", {"food": "nope"}, T0).reason == "unknown_food", "unknown dishes are refused")
	sim.data.pantry.pear = PetSim.MAX_STOCK
	var before := JSON.stringify(sim.data)
	_check(sim.perform("buy", {"food": "pear"}, T0).reason == "stocked", "the pantry holds nine of a dish")
	_check(JSON.stringify(sim.data) == before, "a refused purchase changes nothing")
	_check(sim.perform("sleep", {}, T0).ok and sim.perform("buy", {"food": "berry"}, T0).ok, "shopping works while the pet sleeps")


func _test_christmas_market_schedule() -> void:
	var opens := float(Time.get_unix_time_from_datetime_string("2026-12-01T00:00:00"))
	var closes := float(Time.get_unix_time_from_datetime_string("2027-01-01T00:00:00"))
	_check(not Catalog.christmas_active(opens - 0.25), "the market is closed just before December")
	_check(Catalog.christmas_active(opens), "the market opens at the start of December UTC")
	_check(Catalog.christmas_active(closes - 0.25), "the market is open through the last instant of December")
	_check(not Catalog.christmas_active(closes), "the market closes at the start of January UTC")
	var next_year := float(Time.get_unix_time_from_datetime_string("2027-12-01T00:00:00"))
	_check(Catalog.christmas_active(next_year), "the market returns next December")
	var foods: Array = Catalog.shop_inventory(Catalog.FOODS, 1, {}, opens).items
	var outfits: Array = Catalog.shop_inventory(Catalog.OUTFITS, 1, {}, opens).items
	_check(foods.slice(0, 3).map(func(item: Dictionary) -> String: return item.id) == ["gingerbreadCookie", "peppermintCocoa", "yuleLog"], "the market features all three foods at level one")
	_check(outfits.slice(0, 3).map(func(item: Dictionary) -> String: return item.id) == ["santaPaws", "hollyReindeer", "snowflakeElf"], "the market features all three outfits at level one")
	var seasonal := func(item: Dictionary) -> bool: return item.get("christmas", false)
	_check(Catalog.everyday_foods(1, opens).filter(seasonal).size() == 3, "the pet can crave Christmas foods during the market")
	_check(not Catalog.everyday_foods(1, closes).any(seasonal), "Christmas cravings end with the market")
	_check(not Catalog.shop_inventory(Catalog.FOODS, 10, {}, closes).items.any(seasonal), "seasonal foods leave the shop in January")
	var owned := {"santaPaws": true}
	var remaining: Array = Catalog.shop_inventory(Catalog.OUTFITS, 1, owned, closes).items.filter(seasonal)
	_check(remaining.size() == 1 and remaining[0].id == "santaPaws", "only owned Christmas outfits stay in the shop after December")


func _test_christmas_purchases_through_rollover() -> void:
	var closes := float(Time.get_unix_time_from_datetime_string("2027-01-01T00:00:00"))
	var active := closes - 1.0
	var sim := PetSim.fresh(active, 42)
	sim.data.wallet.coins = 200
	var cookie := {"food": "gingerbreadCookie", "plate": 0}
	var cocoa := {"food": "peppermintCocoa", "plate": 1}
	var santa := {"outfit": "santaPaws"}
	_check(sim.perform("buy", cookie, active).ok and sim.stock(cookie.food) == 1, "Christmas food can be bought into the pantry")
	_check(sim.perform("serve", cocoa, active).ok and sim.plates()[1] == cocoa.food, "the pantry can buy and plate Christmas food directly")
	_check(sim.perform("buy_outfit", santa, active).ok and sim.equipped_outfit() == santa.outfit, "buying a Christmas outfit equips it")
	var reloaded := PetSim.from_save(JSON.parse_string(JSON.stringify(sim.data)), closes)
	_check(reloaded.equipped_outfit() == santa.outfit, "the equipped outfit survives reloading out of season")
	var balance := reloaded.coins()
	_check(reloaded.perform("buy", cookie, closes).reason == "season_closed", "stock cannot be replenished out of season")
	_check(reloaded.perform("buy_outfit", {"outfit": "hollyReindeer"}, closes).reason == "season_closed", "unowned Christmas outfits cannot be bought out of season")
	var plate := reloaded.perform("serve", cookie, closes)
	_check(plate.ok and plate.get("from_stock", false), "stocked Christmas food can be served after the market")
	_check(reloaded.perform("eat", {"plate": 1}, closes).ok, "a Christmas dish plated during the market can be eaten later")
	_check(reloaded.perform("eat", cookie, closes).ok, "Christmas food served from stock can be eaten later")
	_check(reloaded.perform("serve", cookie, closes).reason == "season_closed", "empty stock cannot trigger an out-of-season purchase")
	_check(reloaded.coins() >= balance, "using existing Christmas food after the season deducts no coins")
	_check(reloaded.perform("equip_outfit", {}, closes).ok and reloaded.perform("equip_outfit", santa, closes).ok, "an owned Christmas outfit can be put back on any time")


func _test_refused_command_changes_nothing() -> void:
	var sim := _sim()
	sim.data.wallet.coins = 3
	var before := JSON.stringify(sim.data)
	var result := sim.perform("serve", {"plate": 0, "food": "carrotBun"}, T0)
	_check(not result.ok and result.reason == "no_coins", "not enough coins")
	_check(JSON.stringify(sim.data) == before, "a refused purchase changes nothing")


func _test_eating_and_cravings() -> void:
	var sim := _sim()
	# Leave room for both dishes so this test isolates the craving reward.
	sim.data.pet.needs.food = 25.0
	var wanted := sim.craving(T0)
	_check(wanted != "", "the pet craves something")
	var other := "pear" if wanted != "pear" else "berry"
	sim.data.plates = [other, wanted]
	var food_before := sim.need("food")
	var plain := sim.perform("eat", {"plate": 0}, T0)
	_check(plain.ok and not plain.get("favorite", false), "eating a plain dish")
	_near(sim.need("food"), food_before + float(Catalog.food(other).fill), "a plain dish fills its value")
	_check(sim.plates()[0] == "", "the plate is empty after eating")
	var favorite := sim.perform("eat", {"plate": 1}, T0)
	_check(favorite.ok and favorite.favorite, "eating the craved dish")
	_check(favorite.rewards.coins == 3, "the craved dish pays a bonus")
	_check(sim.craving(T0) == "", "the craving is satisfied until the next one")
	_check(sim.craving(T0 + PetSim.CRAVING_SECONDS) != "", "a new craving comes later")
	sim.data.pet.needs.food = 97.0
	sim.data.plates = ["pear", ""]
	var full := sim.perform("eat", {"plate": 0}, T0)
	_check(not full.ok and full.reason == "full" and sim.plates()[0] == "pear", "a full pet leaves the dish")


func _test_potty_and_scoop() -> void:
	var sim := _sim()
	sim.data.pet.bladder = 20.0
	_check(sim.perform("potty", {}, T0).reason == "not_needed", "no potty when it does not need to go")
	sim.data.pet.bladder = 60.0
	var potty := sim.perform("potty", {}, T0)
	_check(potty.ok and sim.bladder() == 0.0 and potty.rewards.coins == PetSim.POTTY_COINS, "the potty empties the bladder and pays")
	_check(sim.perform("scoop", {}, T0).reason == "nothing", "nothing to scoop")
	sim.data.pet.poops = 2
	_check(sim.perform("scoop", {}, T0).ok and sim.poops() == 1, "scooping removes one mess")
	var ready := PetSim.POTTY_READY / PetSim.BLADDER_RATE * HOUR
	_check(sim.perform("potty", {}, T0 + ready - 5 * 60.0).reason == "not_needed", "the pet still needs time between potty trips")
	_check(sim.perform("potty", {}, T0 + ready + 60.0).ok, "the pet can use the potty again once the bladder refills")


func _test_meals_bring_the_potty_sooner() -> void:
	# Avoid the craved dish, whose bigger portion would blur the comparison.
	var wanted := _sim().craving(T0)
	var snack := "pear" if wanted != "pear" else "berry"
	var feast := "cocoaRoll" if wanted != "cocoaRoll" else "veggieSushi"
	var empty_wait := PetSim.POTTY_READY / PetSim.BLADDER_RATE * HOUR
	var waits: Array[float] = []
	for dish: String in [snack, feast]:
		var sim := _sim()
		sim.data.pet.needs.food = 10.0
		sim.data.pet.bladder = 0.0
		sim.data.plates = [dish, ""]
		_check(sim.perform("eat", {"plate": 0}, T0).ok, "eating " + dish)
		_near(sim.bladder(), float(Catalog.food(dish).fill) * PetSim.MEAL_BLADDER, dish + " raises the bladder by its share of the meal")
		var wait := (PetSim.POTTY_READY - sim.bladder()) / PetSim.BLADDER_RATE * HOUR
		_check(sim.perform("potty", {}, T0 + wait - 60.0).reason == "not_needed", "no potty just before the wait after " + dish)
		_check(sim.perform("potty", {}, T0 + wait + 60.0).ok, "the potty is ready right after the wait after " + dish)
		waits.append(wait)
	_check(waits[0] < empty_wait - 6.0 / PetSim.BLADDER_RATE * HOUR, "a snack brings the potty trip sooner")
	_check(waits[1] < waits[0] - 12.0 / PetSim.BLADDER_RATE * HOUR, "a big meal brings it much sooner than a snack")
	var capped := _sim()
	capped.data.pet.needs.food = 10.0
	capped.data.pet.bladder = 85.0
	capped.data.plates = [feast, snack]
	_check(capped.perform("eat", {"plate": 0}, T0).ok and capped.bladder() == PetSim.MEAL_BLADDER_CAP, "a meal raises the bladder only up to the cap")
	_check(capped.advance(T0 + 20 * 60.0).is_empty() and capped.poops() == 0, "a meal leaves time to reach the potty")
	capped.data.pet.bladder = 95.0
	_check(capped.perform("eat", {"plate": 1}, T0 + 20 * 60.0).ok and capped.bladder() == 95.0, "a meal never lowers a fuller bladder")


func _test_care_pays_once_when_full() -> void:
	var sim := _sim()
	sim.data.pet.needs.fun = 93.0
	var filling := sim.perform("tickle", {}, T0)
	_check(filling.ok and filling.filled == "fun" and filling.rewards.coins == 0 and filling.rewards.xp == 1 + PetSim.FILL_XP,
		"filling a need pays bonus experience, not coins")
	var again := sim.perform("tickle", {}, T0)
	_check(again.ok and again.rewards.coins == 0 and again.rewards.xp == 0, "a full need pays nothing more")
	var top_up := sim.perform("tickle", {}, T0 + 5.0 * 60.0)
	_check(top_up.ok and top_up.rewards.coins == 0 and top_up.rewards.xp == 0, "small top-ups restore fun without paying rewards")
	var needed := sim.perform("tickle", {}, T0 + 29.0 * 60.0)
	_check(needed.ok and needed.rewards.coins == 0 and needed.rewards.xp == 1 + PetSim.FILL_XP, "substantial care earns the experience bonus")


func _test_level_up() -> void:
	var sim := _sim()
	sim.data.player.xp = PetSim.xp_needed(1) - 1
	sim.data.pet.needs.fun = 10.0
	var result := sim.perform("tickle", {}, T0)
	var ups: Array = result.events.filter(func(item: Dictionary) -> bool: return item.type == "level_up")
	_check(ups.size() == 1 and sim.level() == 2, "experience raises the level")
	_check(sim.stars() == 2 + PetSim.LEVEL_STARS and sim.xp() == 0, "a level pays stars and carries the remainder")


func _test_save_round_trip() -> void:
	var sim := _sim()
	sim.perform("serve", {"plate": 0, "food": "pear"}, T0)
	sim.data.pet.needs.energy = 20.0
	sim.perform("sleep", {}, T0 + 60.0)
	var text := JSON.stringify(sim.data, "", false, true)
	var restored := PetSim.from_save(JSON.parse_string(text), T0)
	_check(restored != null, "a save loads")
	_check(JSON.stringify(restored.data) == JSON.stringify(sim.data), "a save loads unchanged")
	_check(typeof(restored.data.wallet.coins) == TYPE_INT, "numbers come back as integers")
	_check(restored.is_asleep(), "a sleeping pet is still asleep after loading")
	var newer := sim.data.duplicate(true)
	newer.schema = PetSim.SCHEMA + 1
	_check(PetSim.from_save(newer, T0) == null, "a save from a newer game is not loaded")


func _test_store_purchase_save_migration() -> void:
	var legacy := _sim().data
	legacy.erase("store_purchases")
	legacy.wallet.coins = 243
	var migrated := PetSim.from_save(legacy, T0)
	_check(migrated.coins() == 243 and migrated.data.store_purchases.is_empty(),
		"an older save keeps its coins and starts with an empty purchase history")
	const TRANSACTION_ID := "18446744073709551615"
	migrated.data.store_purchases[TRANSACTION_ID] = true
	var restored := PetSim.from_save(JSON.parse_string(JSON.stringify(migrated.data)), T0)
	_check(restored.data.store_purchases.has(TRANSACTION_ID),
		"a StoreKit transaction ID round trips without losing integer precision")
