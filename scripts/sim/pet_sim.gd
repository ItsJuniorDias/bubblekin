class_name PetSim
extends RefCounted
## The care rules: needs, sleep, potty, food, outfits, wallet and levels.
##
## Pure and deterministic: nothing here reads the clock, touches a node or rolls unseeded dice.
## Every call passes the time, so tests can replay any timeline. Between two events (waking up,
## an accident) every rate is constant, so time is integrated exactly, piece by piece: an hour
## processed at once matches sixty one-minute updates.

const SCHEMA := 1
const MAX_OFFLINE := 48.0 * 3600.0
const CHALLENGE_DAY_SECONDS := 86400.0
## Need points lost per hour while awake.
const DECAY := {"fun": 16.0, "food": 10.0, "clean": 7.0, "energy": 8.0}
## Asleep, fun, food, hygiene and the bladder slow down to this share.
const ASLEEP_FACTOR := 0.35
## Each mess on the floor costs this much hygiene per hour on top.
const POOP_DRAIN := 5.0
const SLEEP_GAIN := 45.0
const BLADDER_RATE := 40.0
const POTTY_READY := 35.0
## Eating raises the bladder by this share of the meal's fill, so the potty comes sooner after
## any meal and much sooner after a big one.
const MEAL_BLADDER := 0.5
## A meal raises the bladder no higher than this, so eating never causes an accident by itself.
const MEAL_BLADDER_CAP := 86.0
const MAX_POOPS := 3
const SLEEPY_BELOW := 85.0
const FULL := 99.5
const MIN_XP_CARE := 4.0
const MIN_FULL_BONUS_CARE := 6.0
const CRAVING_SECONDS := 3.0 * 3600.0
const URGENT_BELOW := 35.0
const BASIC_FOOD := "pear"
## The most of one dish the pantry holds.
const MAX_STOCK := 9
## Seconds of remaining sleep that one star skips.
const HURRY_SECONDS := 900.0
## Coins and stars for each level reached.
const LEVEL_COINS := 10
const LEVEL_STARS := 1
## Care pays experience only; coins come from cravings, chores, challenges and the streak.
const FILL_XP := 4
const POTTY_COINS := 2
const SCOOP_COINS := 1
const FAVORITE_COINS := 3
## Finishing every daily challenge pays this on top.
const ALL_CHALLENGES_BONUS := {"coins": 10, "stars": 1}
## One gift per UTC day. Coming back the next day moves along the week; missing a day restarts it.
const STREAK_REWARDS := [
	{"coins": 10, "stars": 0}, {"coins": 15, "stars": 0}, {"coins": 20, "stars": 0}, {"coins": 0, "stars": 1},
	{"coins": 30, "stars": 0}, {"coins": 40, "stars": 0}, {"coins": 50, "stars": 3},
]
## The first coin pack a player ever buys pays this many times its coins.
const FIRST_PURCHASE_MULTIPLIER := 2
const EPSILON := 1e-6

var data: Dictionary


func _init(save: Dictionary = {}) -> void:
	data = save


static func fresh(now: float, seed_value: int) -> PetSim:
	return PetSim.new({
		"schema": SCHEMA,
		"revision": 0,
		"created": now,
		"cursor": now,
		"seed": seed_value,
		"pet": {
			"name": "Bubbles",
			"needs": {"fun": 60.0, "food": 45.0, "clean": 70.0, "energy": 72.0},
			"bladder": 40.0,
			"poops": 0,
			"sleep": {},
			"craving_fed_slot": -1,
		},
		"wallet": {"coins": 40, "stars": 2},
		"store_purchases": {},
		"player": {"level": 1, "xp": 0},
		"pantry": {"pear": 2, "berry": 1},
		"wardrobe": {"owned": {}, "equipped": ""},
		"plates": ["", ""],
		"counters": {},
		"daily_challenges": _new_challenge_day(now),
		"streak": {"day": -1, "count": 0},
	})


## Restores a save read from JSON, where every number comes back as a float. Missing fields take
## their defaults. Returns null for a save from a newer version of the game.
static func from_save(save: Dictionary, now: float) -> PetSim:
	if int(save.get("schema", 0)) > SCHEMA:
		return null
	var defaults := fresh(now, 0).data
	var merged := _merge(defaults, save)
	merged.schema = SCHEMA
	for key: String in ["revision", "seed"]:
		merged[key] = int(merged[key])
	if not merged.streak is Dictionary:
		merged.streak = defaults.streak
	merged.streak.day = int(merged.streak.get("day", -1))
	merged.streak.count = clampi(int(merged.streak.get("count", 0)), 0, STREAK_REWARDS.size())
	merged.pet.poops = int(merged.pet.poops)
	merged.pet.craving_fed_slot = int(merged.pet.craving_fed_slot)
	merged.wallet.coins = int(merged.wallet.coins)
	merged.wallet.stars = int(merged.wallet.stars)
	if not merged.store_purchases is Dictionary:
		merged.store_purchases = {}
	merged.player.level = int(merged.player.level)
	merged.player.xp = int(merged.player.xp)
	for id: String in merged.pantry.keys():
		merged.pantry[id] = int(merged.pantry[id])
	for key: String in merged.counters.keys():
		merged.counters[key] = int(merged.counters[key])
	merged.daily_challenges = _restore_challenges(save.get("daily_challenges"), float(merged.cursor))
	if not merged.wardrobe is Dictionary:
		merged.wardrobe = defaults.wardrobe
	else:
		var wardrobe: Dictionary = merged.wardrobe
		if not wardrobe.owned is Dictionary:
			wardrobe.owned = {}
		var equipped: Variant = wardrobe.equipped
		if not equipped is String or not wardrobe.owned.get(equipped, false) or Catalog.outfit(equipped).is_empty():
			wardrobe.equipped = ""
	return PetSim.new(merged)


static func _merge(base: Dictionary, over: Dictionary) -> Dictionary:
	var out := base.duplicate(true)
	for key: Variant in over:
		if out.get(key) is Dictionary and over[key] is Dictionary and not (out[key] as Dictionary).is_empty():
			out[key] = _merge(out[key], over[key])
		else:
			out[key] = over[key]
	return out


# region Reading

func need(key: String) -> float:
	return float(data.pet.needs[key])


func lowest_need() -> float:
	var low := 100.0
	for key: String in Catalog.NEEDS:
		low = minf(low, need(key))
	return low


func coins() -> int:
	return int(data.wallet.coins)


func stars() -> int:
	return int(data.wallet.stars)


func level() -> int:
	return int(data.player.level)


func xp() -> int:
	return int(data.player.xp)


static func xp_needed(for_level: int) -> int:
	return 30 + for_level * 20


func is_asleep() -> bool:
	return not (data.pet.sleep as Dictionary).is_empty()


func sleep_left(now: float) -> float:
	return maxf(0.0, float(data.pet.sleep.deadline) - now) if is_asleep() else 0.0


func hurry_cost(now: float) -> int:
	return maxi(1, ceili(sleep_left(now) / HURRY_SECONDS))


func bladder() -> float:
	return float(data.pet.bladder)


func poops() -> int:
	return int(data.pet.poops)


func plates() -> Array:
	return data.plates


func stock(id: String) -> int:
	return int(data.pantry.get(id, 0))


## A player who's run out of food money can still put a basic meal on the plate.
func can_serve_free_food(id: String) -> bool:
	return id == BASIC_FOOD and stock(id) == 0 and coins() < int(Catalog.food(id).price)


func owns_outfit(id: String) -> bool:
	return bool(data.wardrobe.owned.get(id, false))


func equipped_outfit() -> String:
	return data.wardrobe.equipped


## The current day's objectives and their progress, in display order.
func daily_challenges() -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	var progress: Dictionary = data.daily_challenges.progress
	for id: String in Catalog.DAILY_CHALLENGES:
		var row: Dictionary = Catalog.DAILY_CHALLENGES[id].duplicate()
		row.id = id
		row.progress = int(progress.get(id, 0))
		row.complete = row.progress >= row.target
		rows.append(row)
	return rows


func all_challenges_complete() -> bool:
	for row in daily_challenges():
		if not row.complete:
			return false
	return true


## True once today's streak gift is waiting. A clock moved backwards can't reopen a claimed day.
func can_claim_streak(now: float) -> bool:
	return _day(now) > int(data.streak.day)


## The week position (1 to 7) that today's gift pays, or would have paid once claimed.
func streak_position(now: float) -> int:
	var last := int(data.streak.day)
	var count := int(data.streak.count)
	if not can_claim_streak(now):
		return count
	if last == _day(now) - 1:
		return count % STREAK_REWARDS.size() + 1
	return 1


## Coins a verified store pack delivers: the very first purchase pays double.
func store_grant(coins: int) -> int:
	return coins * (FIRST_PURCHASE_MULTIPLIER if (data.store_purchases as Dictionary).is_empty() else 1)


static func _day(now: float) -> int:
	return floori(now / CHALLENGE_DAY_SECONDS)


func daily_challenge_reset_at() -> float:
	return (int(data.daily_challenges.day) + 1) * CHALLENGE_DAY_SECONDS


## The food the pet asks for right now, or "" once it has had it. It changes every few hours and
## depends only on the save's seed and the time, so it needs no saved state.
func craving(now: float) -> String:
	var slot := _slot(now)
	if slot == int(data.pet.craving_fed_slot):
		return ""
	var foods := Catalog.everyday_foods(level(), now)
	if foods.is_empty():
		return ""
	var rng := RandomNumberGenerator.new()
	rng.seed = int(data.seed) * 7919 + slot
	return foods[rng.randi_range(0, foods.size() - 1)].id


## What the pet's thought bubble asks for: the lowest pressing need, then the potty, then a craving.
func urgent(now: float) -> String:
	if is_asleep():
		return ""
	var pick := ""
	var low := URGENT_BELOW
	for key: String in Catalog.NEEDS:
		if need(key) < low:
			low = need(key)
			pick = key
	if pick != "":
		return pick
	if bladder() >= 75.0:
		return "potty"
	if need("food") < 75.0 and craving(now) != "":
		return "craving"
	return ""


func _slot(now: float) -> int:
	return floori((now - float(data.created)) / CRAVING_SECONDS)

# endregion

# region Time

## Moves the pet's clock to `now` and returns what happened on the way. A clock that went
## backwards changes nothing, and an absence longer than MAX_OFFLINE counts as MAX_OFFLINE.
func advance(now: float) -> Array:
	var events: Array = []
	var cursor := float(data.cursor)
	if now <= cursor:
		return events
	var t := maxf(cursor, now - MAX_OFFLINE)
	var guard := 0
	while t < now - EPSILON and guard < 10000:
		guard += 1
		var step := now - t
		var sleep: Dictionary = data.pet.sleep
		if not sleep.is_empty():
			step = minf(step, maxf(0.0, float(sleep.deadline) - t))
		step = minf(step, maxf(0.0, (100.0 - bladder()) / (BLADDER_RATE * _factor()) * 3600.0))
		_integrate(step)
		t += step
		if not sleep.is_empty() and t >= float(sleep.deadline) - EPSILON:
			data.pet.needs.energy = 100.0
			data.pet.sleep = {}
			events.append({"type": "woke", "at": t})
		if bladder() >= 100.0 - EPSILON:
			data.pet.bladder = 0.0
			data.pet.poops = mini(poops() + 1, MAX_POOPS)
			events.append({"type": "accident", "at": t})
	data.cursor = now
	if now >= daily_challenge_reset_at():
		data.daily_challenges = _new_challenge_day(now)
	return events


func _factor() -> float:
	return ASLEEP_FACTOR if is_asleep() else 1.0


func _integrate(seconds: float) -> void:
	if seconds <= 0.0:
		return
	var hours := seconds / 3600.0
	var slow := _factor()
	var needs: Dictionary = data.pet.needs
	needs.fun = clampf(float(needs.fun) - DECAY.fun * hours * slow, 0.0, 100.0)
	needs.food = clampf(float(needs.food) - DECAY.food * hours * slow, 0.0, 100.0)
	needs.clean = clampf(float(needs.clean) - (DECAY.clean + POOP_DRAIN * poops()) * hours * slow, 0.0, 100.0)
	var energy_rate := SLEEP_GAIN if is_asleep() else -DECAY.energy
	needs.energy = clampf(float(needs.energy) + energy_rate * hours, 0.0, 100.0)
	data.pet.bladder = clampf(bladder() + BLADDER_RATE * hours * slow, 0.0, 100.0)

# endregion

# region Commands

## Catches up to `now`, then validates and applies one command. A refused command changes
## nothing but the clock. The result lists the rewards and every event, in order.
func perform(command: String, args: Dictionary, now: float) -> Dictionary:
	var events := advance(now)
	var result: Dictionary
	match command:
		"tickle":
			result = _tickle()
		"play":
			result = _play()
		"serve":
			result = _serve(args, now)
		"buy":
			result = _buy(args, now)
		"buy_outfit":
			result = _buy_outfit(args, now)
		"equip_outfit":
			result = _equip_outfit(args)
		"eat":
			result = _eat(args, now)
		"bath":
			result = _bath()
		"potty":
			result = _potty()
		"scoop":
			result = _scoop()
		"sleep":
			result = _sleep(now)
		"wake":
			result = _wake()
		"hurry":
			result = _hurry(now)
		"claim_streak":
			result = _claim_streak(now)
		_:
			result = _refused("unknown")
	if result.ok:
		data.revision = int(data.revision) + 1
		var counters: Dictionary = data.counters
		counters[command] = int(counters.get(command, 0)) + 1
		_level_up(result)
		_track_challenge(command, result)
	events.append_array(result.events)
	result.events = events
	result.command = command
	return result


func _tickle() -> Dictionary:
	if is_asleep():
		return _refused("asleep")
	var result := _ok()
	_care(result, "fun", 7.0, 1)
	return result


func _play() -> Dictionary:
	if is_asleep():
		return _refused("asleep")
	if need("energy") < 10.0:
		return _refused("tired")
	var result := _ok()
	_care(result, "fun", 15.0, 3)
	data.pet.needs.energy = maxf(0.0, need("energy") - 3.0)
	return result


func _serve(args: Dictionary, now: float) -> Dictionary:
	var plate := int(args.get("plate", -1))
	var id := String(args.get("food", ""))
	if plate < 0 or plate >= plates().size():
		return _refused("no_plate")
	if plates()[plate] != "":
		return _refused("plate_taken")
	var item := Catalog.food(id)
	if item.is_empty():
		return _refused("unknown_food")
	if level() < int(item.level):
		return _refused("locked", {"level": int(item.level)})
	var result := _ok()
	if stock(id) > 0:
		data.pantry[id] = stock(id) - 1
		result.from_stock = true
	elif not can_serve_free_food(id):
		if not Catalog.in_season(item, now):
			return _refused("season_closed")
		var currency := String(item.currency)
		if int(data.wallet[currency]) < int(item.price):
			return _refused("no_" + currency)
		data.wallet[currency] = int(data.wallet[currency]) - int(item.price)
		result.spent = {currency: int(item.price)}
	data.plates[plate] = id
	return result


## Buys one dish into the pantry, to serve later at no cost. The pet can be asleep.
func _buy(args: Dictionary, now: float) -> Dictionary:
	var id := String(args.get("food", ""))
	var item := Catalog.food(id)
	if item.is_empty():
		return _refused("unknown_food")
	if not Catalog.in_season(item, now):
		return _refused("season_closed")
	if level() < int(item.level):
		return _refused("locked", {"level": int(item.level)})
	if stock(id) >= MAX_STOCK:
		return _refused("stocked")
	var currency := String(item.currency)
	if int(data.wallet[currency]) < int(item.price):
		return _refused("no_" + currency)
	data.wallet[currency] = int(data.wallet[currency]) - int(item.price)
	data.pantry[id] = stock(id) + 1
	var result := _ok()
	result.spent = {currency: int(item.price)}
	result.food = id
	return result


## Buys permanent ownership and equips the outfit in the same transaction.
func _buy_outfit(args: Dictionary, now: float) -> Dictionary:
	var id := String(args.get("outfit", ""))
	var item := Catalog.outfit(id)
	if item.is_empty():
		return _refused("unknown_outfit")
	if owns_outfit(id):
		return _refused("already_owned")
	if not Catalog.in_season(item, now):
		return _refused("season_closed")
	if level() < int(item.level):
		return _refused("locked", {"level": int(item.level)})
	var currency := String(item.currency)
	var cost := int(item.price)
	var balance := int(data.wallet[currency])
	if balance < cost:
		return _refused("no_" + currency)
	data.wallet[currency] = balance - cost
	data.wardrobe.owned[id] = true
	data.wardrobe.equipped = id
	var result := _ok()
	result.spent = {currency: cost}
	result.outfit = id
	return result


func _equip_outfit(args: Dictionary) -> Dictionary:
	var id := String(args.get("outfit", ""))
	if id != "":
		if Catalog.outfit(id).is_empty():
			return _refused("unknown_outfit")
		if not owns_outfit(id):
			return _refused("not_owned")
	data.wardrobe.equipped = id
	var result := _ok()
	result.outfit = id
	return result


func _eat(args: Dictionary, now: float) -> Dictionary:
	if is_asleep():
		return _refused("asleep")
	var plate := int(args.get("plate", -1))
	if plate < 0 or plate >= plates().size() or plates()[plate] == "":
		return _refused("empty_plate")
	if need("food") >= 95.0:
		return _refused("full")
	var id: String = plates()[plate]
	var item := Catalog.food(id)
	var favorite := craving(now) == id
	var portion := float(item.fill) * (1.5 if favorite else 1.0)
	var result := _ok()
	data.plates[plate] = ""
	_care(result, "food", portion, int(item.xp))
	data.pet.needs.fun = minf(100.0, need("fun") + float(item.fun))
	data.pet.bladder = maxf(bladder(), minf(bladder() + portion * MEAL_BLADDER, MEAL_BLADDER_CAP))
	if favorite:
		_reward(result, FAVORITE_COINS, 2)
		data.pet.craving_fed_slot = _slot(now)
		result.favorite = true
	result.food = id
	return result


func _bath() -> Dictionary:
	if is_asleep():
		return _refused("asleep")
	var result := _ok()
	if need("clean") < 90.0:
		_care(result, "clean", 100.0, 5)
	else:
		data.pet.needs.clean = 100.0
	return result


func _potty() -> Dictionary:
	if is_asleep():
		return _refused("asleep")
	if bladder() < POTTY_READY:
		return _refused("not_needed")
	var result := _ok()
	data.pet.bladder = 0.0
	_reward(result, POTTY_COINS, 4)
	return result


func _scoop() -> Dictionary:
	if poops() <= 0:
		return _refused("nothing")
	var result := _ok()
	data.pet.poops = poops() - 1
	_reward(result, SCOOP_COINS, 2)
	return result


func _sleep(now: float) -> Dictionary:
	if is_asleep():
		return _refused("asleep")
	if need("energy") >= SLEEPY_BELOW:
		return _refused("not_sleepy")
	var hours := (100.0 - need("energy")) / SLEEP_GAIN
	data.pet.sleep = {"start": now, "deadline": now + hours * 3600.0}
	return _ok()


func _wake() -> Dictionary:
	if not is_asleep():
		return _refused("awake")
	data.pet.sleep = {}
	return _ok()


func _hurry(now: float) -> Dictionary:
	if not is_asleep():
		return _refused("awake")
	var cost := hurry_cost(now)
	if stars() < cost:
		return _refused("no_stars", {"cost": cost})
	var result := _ok()
	data.wallet.stars = stars() - cost
	data.pet.needs.energy = 100.0
	data.pet.sleep = {}
	result.spent = {"stars": cost}
	return result


## Raises a need. Rewards depend on how much care the pet actually received so topping up a
## nearly full need stays optional.
func _care(result: Dictionary, key: String, amount: float, xp_gain: int) -> void:
	var before := need(key)
	var after := clampf(before + amount, 0.0, 100.0)
	data.pet.needs[key] = after
	var restored := after - before
	if restored >= MIN_XP_CARE:
		_reward(result, 0, xp_gain)
	if after >= FULL and restored >= MIN_FULL_BONUS_CARE:
		_reward(result, 0, FILL_XP)
		result.filled = key


func _reward(result: Dictionary, coin_gain: int, xp_gain: int, star_gain: int = 0) -> void:
	data.wallet.coins = coins() + coin_gain
	data.wallet.stars = stars() + star_gain
	data.player.xp = xp() + xp_gain
	var rewards: Dictionary = result.rewards
	rewards.coins += coin_gain
	rewards.xp += xp_gain
	rewards.stars += star_gain


func _level_up(result: Dictionary) -> void:
	while xp() >= xp_needed(level()):
		data.player.xp = xp() - xp_needed(level())
		data.player.level = level() + 1
		data.wallet.stars = stars() + LEVEL_STARS
		data.wallet.coins = coins() + LEVEL_COINS
		result.events.append({"type": "level_up", "level": level(), "stars": LEVEL_STARS, "coins": LEVEL_COINS})


func _claim_streak(now: float) -> Dictionary:
	if not can_claim_streak(now):
		return _refused("claimed")
	var position := streak_position(now)
	var gift: Dictionary = STREAK_REWARDS[position - 1]
	data.streak = {"day": _day(now), "count": position}
	var result := _ok()
	_reward(result, int(gift.coins), 0, int(gift.stars))
	result.streak = position
	return result


static func _ok() -> Dictionary:
	return {"ok": true, "reason": "", "rewards": {"coins": 0, "xp": 0, "stars": 0}, "events": []}


static func _refused(reason: String, extra: Dictionary = {}) -> Dictionary:
	var result := {"ok": false, "reason": reason, "rewards": {"coins": 0, "xp": 0, "stars": 0}, "events": []}
	result.merge(extra)
	return result

# endregion

# region Daily challenges

static func _new_challenge_day(now: float) -> Dictionary:
	return {"day": floori(now / CHALLENGE_DAY_SECONDS), "progress": {}}


static func _restore_challenges(saved: Variant, cursor: float) -> Dictionary:
	var daily := _new_challenge_day(cursor)
	if saved is not Dictionary or saved.get("day") != daily.day:
		return daily
	var saved_progress: Variant = saved.get("progress")
	if saved_progress is not Dictionary:
		return daily
	for id: String in Catalog.DAILY_CHALLENGES:
		var count: Variant = saved_progress.get(id, 0)
		if (count is int or count is float) and count > 0:
			daily.progress[id] = mini(int(count), int(Catalog.DAILY_CHALLENGES[id].target))
	return daily


func _track_challenge(command: String, result: Dictionary) -> void:
	if not Catalog.DAILY_CHALLENGES.has(command):
		return
	var challenge: Dictionary = Catalog.DAILY_CHALLENGES[command]
	var progress: Dictionary = data.daily_challenges.progress
	var count := int(progress.get(command, 0))
	var target := int(challenge.target)
	if count >= target:
		return
	progress[command] = count + 1
	if count + 1 == target:
		var coins_earned := int(challenge.coins)
		data.wallet.coins = coins() + coins_earned
		result.events.append({"type": "challenge_complete", "id": command, "title": challenge.title, "coins": coins_earned})
		if all_challenges_complete():
			var bonus_coins := int(ALL_CHALLENGES_BONUS.coins)
			var bonus_stars := int(ALL_CHALLENGES_BONUS.stars)
			data.wallet.coins = coins() + bonus_coins
			data.wallet.stars = stars() + bonus_stars
			result.events.append({"type": "challenges_bonus", "coins": bonus_coins, "stars": bonus_stars})

# endregion
