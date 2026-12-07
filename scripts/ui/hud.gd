class_name Hud
extends CanvasLayer
## The interface over the rooms. Along the top: the level badge, ringed by the progress to the next
## level, the star and coin pills, and the round audio switches. The floating need tiles switch
## rooms and show their fill and percentage. The final tile opens the shop. Room actions sit
## above the tiles, with the forest-green primary action on the right.

const REASONS := {
	"asleep": "%s is asleep. Shh!",
	"full": "%s is full",
	"not_needed": "%s doesn't need to go",
	"not_sleepy": "%s isn't sleepy yet",
	"tired": "%s is too tired to play",
	"no_coins": "Not enough coins",
	"no_stars": "Not enough stars",
	"claimed": "Today's gift is already claimed",
	"nothing": "All clean already",
	"empty_plate": "That plate is empty",
	"plate_taken": "That plate already has a dish",
	"awake": "%s is already awake",
	"stocked": "The pantry is full of those",
	"unknown_food": "That food is unavailable",
	"unknown_outfit": "That outfit is unavailable",
	"season_closed": "The Christmas Market is closed",
	"already_owned": "That outfit is already in your wardrobe",
	"not_owned": "Buy that outfit before wearing it",
}
const FILLED := {"fun": "%s had so much fun!", "food": "%s is full and happy!", "clean": "Squeaky clean!", "energy": "%s feels rested!"}
const MARGIN := 20.0
const TILE_ROW := 168.0
const ACTION_GAP := 14.0
const MAIN_SIZE := 148.0
const SIDE_SIZE := 112.0
const TOP_BUTTON_HEIGHT := 84.0
const STATUS_FONT_SIZE := 24
const TOAST_FONT_SIZE := 26

var world: RoomWorld

var _root: Control
var _top: HBoxContainer
var _badge: LevelBadge
var _coins: Button
var _stars: Button
var _music: Button
var _sound: Button
var _challenges: Button
var _challenge_sheet: ChallengeSheet
var _need_row: HBoxContainer
var _tiles := {}
var _shop: NeedTile
var _primary: RoundAction
var _secondary_column: VBoxContainer
var _secondaries: Array[RoundAction] = []
var _status: PanelContainer
var _status_icon: TextureRect
var _status_label: Label
var _status_bar: ProgressBar
var _toast_holder: CenterContainer
var _toast: PanelContainer
var _toast_label: Label
var _toast_tween: Tween
var _bubble: ThoughtBubble
var _bubble_want := ""
var _banner: PanelContainer
var _banner_title: Label
var _banner_text: Label
var _banner_tween: Tween
var _pantry: PantrySheet
var _safe_insets := Vector4.ZERO
var _action_bottom := 0.0
var _reduced_motion := false
var _time := 0.0


func _ready() -> void:
	_root = Control.new()
	_root.theme = UIStyle.theme()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_reduced_motion = ReduceMotion.enabled()
	_build_top_bar()
	_build_challenge_button()
	_build_tiles()
	_build_actions()
	_build_bubble()
	_pantry = PantrySheet.new()
	_root.add_child(_pantry)
	_pantry.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pantry.chosen.connect(_on_food_chosen)
	_pantry.outfit_chosen.connect(_on_outfit_chosen)
	_pantry.scene_active.connect(_on_shop_scene_active)
	_build_toast()
	_build_banner()
	_challenge_sheet = ChallengeSheet.new()
	_challenge_sheet.z_index = 1
	_root.add_child(_challenge_sheet)
	_challenge_sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_challenge_sheet.closed.connect(_challenges.grab_focus)
	_challenge_sheet.room_requested.connect(func(room: String) -> void: world.go_to(room))
	_challenge_sheet.claim_requested.connect(_claim_streak)
	_top.resized.connect(_layout_toast)
	_root.resized.connect(_layout_hud)
	_layout_hud()


func setup(target: RoomWorld) -> void:
	world = target
	world.room_changed.connect(func(_room: String) -> void: _refresh())
	world.plate_requested.connect(open_pantry)
	world.feedback.connect(_on_feedback)
	world.bath_changed.connect(func(_phase: String, _progress: float) -> void: _refresh())
	Game.changed.connect(_refresh)
	Game.event.connect(_on_event)
	_refresh()


func open_pantry(plate: int) -> void:
	if plate < 0:
		show_toast("Both plates already have a dish")
		return
	Sfx.play("sfx-ui-journal")
	_pantry.open(plate)


func open_shop(section: PantrySheet.Section = PantrySheet.Section.FOOD) -> void:
	Sfx.play("sfx-ui-journal")
	_pantry.open(-1, section)


func _open_challenges() -> void:
	if world == null or _pantry.visible:
		return
	var sim := Game.sim
	Sfx.play("sfx-ui-journal")
	_challenge_sheet.set_mascot_outfit(sim.equipped_outfit())
	_challenge_sheet.open(sim.daily_challenges(), sim.daily_challenge_reset_at(), Game.now(), _can_visit_from_challenges(), _streak(sim))


func _streak(sim: PetSim) -> Dictionary:
	var now := Game.now()
	return {"position": maxi(1, sim.streak_position(now)), "can_claim": sim.can_claim_streak(now)}


func _claim_streak() -> void:
	var result := Game.perform("claim_streak")
	if not result.ok:
		Sfx.play("sfx-ui-deny")
		_explain(result)
		return
	var rewards: Dictionary = result.rewards
	Sfx.play("sfx-reward-stars" if int(rewards.stars) > 0 else "sfx-reward-coins")
	var parts := PackedStringArray()
	if int(rewards.coins) > 0:
		parts.append("+%d coins" % int(rewards.coins))
	if int(rewards.stars) > 0:
		parts.append("+%d %s" % [int(rewards.stars), "star" if int(rewards.stars) == 1 else "stars"])
	_challenge_sheet.celebrate(int(result.streak))
	show_toast("Day %d gift: %s" % [int(result.streak), "  ".join(parts)], 2.8)


func _can_visit_from_challenges() -> bool:
	return not Game.sim.is_asleep() and not world.busy and world.bath_phase == ""


func _on_shop_scene_active(active: bool) -> void:
	if is_instance_valid(world):
		world.visible = not active


func show_toast(text: String, duration := 1.9) -> void:
	_toast_label.text = text
	_layout_toast()
	if _toast_tween:
		_toast_tween.kill()
	_toast.modulate.a = 0.0
	_toast_tween = create_tween()
	_toast_tween.tween_property(_toast, "modulate:a", 1.0, 0.15)
	_toast_tween.tween_interval(duration)
	_toast_tween.tween_property(_toast, "modulate:a", 0.0, 0.3)


func _process(delta: float) -> void:
	if world == null:
		return
	_time += delta
	if _bubble.visible and not _pantry.visible and not _challenge_sheet.visible:
		_position_bubble()
	if Game.sim.is_asleep():
		var countdown := "Wakes in " + _clock(Game.sim.sleep_left(Game.now()))
		if countdown != _status_label.text:
			_status_label.text = countdown
	if not _reduced_motion:
		for key: String in Catalog.NEEDS:
			(_tiles[key] as NeedTile).wiggle(_time)

# region Refresh

func _refresh() -> void:
	if world == null:
		return
	var sim: PetSim = Game.sim
	var needed := PetSim.xp_needed(sim.level())
	_badge.show_level(sim.level(), float(sim.xp()) / float(needed))
	var level_text := "Level %d, %d of %d XP" % [sim.level(), sim.xp(), needed]
	_badge.tooltip_text = level_text
	_badge.accessibility_name = level_text
	_show_balance(_coins, sim.coins(), "coins")
	_show_balance(_stars, sim.stars(), "stars")
	_refresh_challenges(sim)
	_shop.show_shop(Catalog.christmas_active(Game.now()))
	var asleep := sim.is_asleep()
	for key: String in Catalog.NEEDS:
		var room: String = Catalog.NEED_ROOMS[key]
		var tile: NeedTile = _tiles[key]
		tile.set_state(room == world.room, asleep and room != "loft")
		tile.show_value(sim.need(key))
	_refresh_actions()
	_refresh_status()
	_refresh_bubble()


func _refresh_challenges(sim: PetSim) -> void:
	var challenges := sim.daily_challenges()
	var completed := 0
	for challenge in challenges:
		completed += int(challenge.complete)
	var gift_ready := sim.can_claim_streak(Game.now())
	var caption := "Rewards   %d/%d%s" % [completed, challenges.size(), "   •  Gift!" if gift_ready else ""]
	if _challenges.text != caption:
		_challenges.text = caption
		_challenges.tooltip_text = "%d of %d daily challenges complete%s" % [completed, challenges.size(), ". Daily gift ready" if gift_ready else ""]
		_challenges.accessibility_name = "Open daily rewards. " + _challenges.tooltip_text
	_challenge_sheet.refresh(challenges, sim.daily_challenge_reset_at(), Game.now(), _can_visit_from_challenges(), _streak(sim))


func _refresh_actions() -> void:
	var sim: PetSim = Game.sim
	var main: Array = []
	var side: Array[Array] = []
	match world.room:
		"den":
			main = ["Play", "fun", world.play_toy]
		"kitchen":
			var full := world.first_full_plate()
			var empty := world.first_empty_plate()
			var serve := ["Serve", "food", func() -> void: open_pantry(world.first_empty_plate())]
			if full >= 0:
				main = ["Eat", "food", func() -> void: world.tap_plate(world.first_full_plate())]
				if empty >= 0:
					side.append(serve)
			else:
				main = serve
		"bath":
			match world.bath_phase:
				"":
					main = ["Bath", "clean", world.start_bath]
					side.append(["Potty", "potty", world.use_potty])
				"scrub":
					main = ["Scrub", "clean", world.scrub_tap]
					side.append(["Stop", "close", world.cancel_bath])
				"rinse":
					main = ["Rinse", "clean", world.rinse]
		"loft":
			if sim.is_asleep():
				main = ["Lights on", "sun", world.lights_on]
				side.append(["Skip %d" % sim.hurry_cost(Game.now()), "star", world.hurry])
			else:
				main = ["Lights off", "rest", world.lights_off]
	_primary.show_action(main)
	for i in _secondaries.size():
		_secondaries[i].show_action(side[i] if i < side.size() else [])
	_layout_actions()


func _refresh_status() -> void:
	var sim: PetSim = Game.sim
	_status_bar.visible = false
	if sim.is_asleep():
		_status_icon.texture = UIStyle.icon("rest")
		_status_label.text = "Wakes in " + _clock(sim.sleep_left(Game.now()))
	elif world.bath_phase == "scrub":
		_status_icon.texture = UIStyle.icon("clean")
		_status_label.text = "Rub to scrub"
		_status_bar.visible = true
		_status_bar.value = world.scrub * 100.0
	elif world.bath_phase in ["rinse", "rinsing"]:
		_status_icon.texture = UIStyle.icon("clean")
		_status_label.text = "Rinse off!"
	elif world.room == "bath" and sim.bladder() >= PetSim.POTTY_READY:
		_status_icon.texture = UIStyle.icon("potty")
		_status_label.text = "Needs the potty"
	elif world.room == "kitchen" and sim.craving(Game.now()) != "":
		var craving := sim.craving(Game.now())
		_status_icon.texture = Catalog.food_icon(craving)
		_status_label.text = "Craving " + String(Catalog.food(craving).name)
	else:
		_status.visible = false
		return
	_status.visible = true
	_layout_status()


func _refresh_bubble() -> void:
	var want := Game.sim.urgent(Game.now())
	if want == "" or world.busy or world.bath_phase != "":
		_bubble.visible = false
		return
	_bubble_want = want
	var craving := Game.sim.craving(Game.now())
	_bubble.picture = Catalog.food_icon(craving) if want == "craving" else UIStyle.icon(Catalog.NEED_ICONS[want])
	var destination: String = "kitchen" if want == "craving" else Catalog.NEED_ROOMS[want]
	var reason := "Needs the potty" if want == "potty" else String(Catalog.NEED_NAMES.get(want, ""))
	if want == "craving":
		reason = "Craving " + String(Catalog.food(craving).name)
	_bubble.tooltip_text = reason
	_bubble.accessibility_name = reason + ". Go to " + String(Catalog.ROOM_NAMES[destination])
	_bubble.visible = true
	_bubble.queue_redraw()

# endregion

# region Input and feedback

func _on_tile_pressed(key: String) -> void:
	var room: String = Catalog.NEED_ROOMS[key]
	if room != world.room:
		world.go_to(room)
		return
	Sfx.play("sfx-ui-tap")
	show_toast("%s %d%%" % [Catalog.NEED_NAMES[key], roundi(Game.sim.need(key))])


func _on_badge_pressed() -> void:
	var sim: PetSim = Game.sim
	Sfx.play("sfx-ui-tap")
	show_toast("%d XP to level %d" % [PetSim.xp_needed(sim.level()) - sim.xp(), sim.level() + 1])


func _on_stars_pressed() -> void:
	Sfx.play("sfx-ui-tap")
	show_toast("Earn stars by leveling up.\nSpend them on special food and outfits.", 3.5)


func _on_food_chosen(food: String, plate: int) -> void:
	if plate >= 0:
		world.serve(plate, food)
		return
	var result := Game.perform("buy", {"food": food})
	if result.ok:
		Sfx.play("sfx-purchase")
		_pantry.show_feedback("%s added to the pantry" % String(Catalog.food(food).name))
		_pantry.react_mascot("giggle")
	else:
		Sfx.play("sfx-ui-deny")
		_pantry.show_feedback(_reason_text(result), true)


func _on_outfit_chosen(outfit: String) -> void:
	var already_owned := outfit.is_empty() or Game.sim.owns_outfit(outfit)
	var command := "equip_outfit" if already_owned else "buy_outfit"
	var result := Game.perform(command, {"outfit": outfit})
	if not result.ok:
		Sfx.play("sfx-ui-deny")
		_pantry.show_feedback(_reason_text(result), true)
		return
	Sfx.play("sfx-outfit-equip")
	_pantry.show_feedback("Outfit removed" if outfit.is_empty() else "Wearing %s" % String(Catalog.outfit(outfit).name))
	_pantry.react_mascot("bounce")


func _on_feedback(result: Dictionary, at: Vector3) -> void:
	if not result.ok:
		_explain(result)
		return
	var pet_name := _pet_name()
	var from := world.screen_point(at)
	var delay := 0.0
	var spent: Dictionary = result.get("spent", {})
	for currency: String in spent:
		_float("-%d" % int(spent[currency]), "coin" if currency == "coins" else "star", from + Vector2(-60, 40), delay, UIStyle.MUTED)
		delay += 0.15
	var rewards: Dictionary = result.rewards
	if int(rewards.coins) > 0:
		_float("+%d" % int(rewards.coins), "coin", from, delay)
		delay += 0.18
	if int(rewards.stars) > 0:
		_float("+%d" % int(rewards.stars), "star", from, delay)
		delay += 0.18
	if int(rewards.xp) > 0:
		_float("+%d XP" % int(rewards.xp), "", from + Vector2(20, 0), delay, UIStyle.PLUM)
	if result.get("favorite", false):
		show_toast("Its favorite! Bonus coins")
	elif result.has("filled"):
		var text: String = FILLED[result.filled]
		show_toast(text % pet_name if text.contains("%s") else text)
	elif result.command == "sleep":
		show_toast("Good night, %s" % pet_name)


func _explain(result: Dictionary) -> void:
	var text := _reason_text(result)
	if not text.is_empty():
		show_toast(text)


func _reason_text(result: Dictionary) -> String:
	var reason := String(result.reason)
	if reason == "locked":
		return "Unlocks at level %d" % int(result.level)
	var text: String = REASONS.get(reason, "")
	return text % _pet_name() if text.contains("%s") else text


func _on_event(item: Dictionary) -> void:
	match item.type:
		"level_up":
			_show_level_up(item)
		"accident":
			show_toast("Oops! %s couldn't wait. Tap the mess to clean it." % _pet_name())
		"woke":
			show_toast("%s woke up rested" % _pet_name())
		"challenge_complete":
			show_toast.call_deferred("%s complete! +%d coins" % [String(item.title), int(item.coins)], 2.8)
		"challenges_bonus":
			show_toast.call_deferred("All challenges done! +%d coins  +%d star" % [int(item.coins), int(item.stars)], 3.2)


func _float(text: String, icon: String, at: Vector2, delay: float, color: Color = UIStyle.INK) -> void:
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 6)
	if icon != "":
		row.add_child(UIStyle.picture(UIStyle.icon(icon), 42))
	var label := UIStyle.label(text, 32, color)
	label.add_theme_color_override("font_outline_color", UIStyle.PAPER)
	label.add_theme_constant_override("outline_size", 12)
	row.add_child(label)
	_root.add_child(row)
	row.position = at - Vector2(40, 30)
	row.modulate.a = 0.0
	var tween := create_tween()
	tween.tween_interval(delay)
	tween.tween_property(row, "modulate:a", 1.0, 0.12)
	tween.parallel().tween_property(row, "position:y", at.y - 170.0, 1.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(row, "modulate:a", 0.0, 0.3)
	tween.tween_callback(row.queue_free)


func _show_level_up(item: Dictionary) -> void:
	Sfx.play("sting-level-up")
	var level := int(item.level)
	_banner_title.text = "Level %d!" % level
	_banner_text.text = "+%d stars   +%d coins" % [int(item.stars), int(item.coins)]
	var unlocks := func(product: Dictionary) -> bool:
		return int(product.level) == level and not product.get("christmas", false)
	var food_count := Catalog.FOODS.filter(unlocks).size()
	var outfit_count := Catalog.OUTFITS.filter(unlocks).size()
	if food_count > 0 or outfit_count > 0:
		var new_items := PackedStringArray()
		if food_count > 0:
			new_items.append("%d new %s" % [food_count, "food" if food_count == 1 else "foods"])
		if outfit_count > 0:
			new_items.append("%d new %s" % [outfit_count, "look" if outfit_count == 1 else "looks"])
		_banner_text.text += "\n%s in the shop" % " · ".join(new_items)
	if _banner_tween:
		_banner_tween.kill()
	_banner.modulate.a = 0.0
	_banner.get_parent().visible = true
	_banner_tween = create_tween()
	_banner_tween.tween_property(_banner, "modulate:a", 1.0, 0.2)
	_banner_tween.tween_interval(2.6)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.35)
	_banner_tween.tween_callback(func() -> void: _banner.get_parent().visible = false)


func _paint_switches() -> void:
	_music.icon = UIStyle.icon("music" if Sfx.music_on else "music-off")
	_music.tooltip_text = "Music is on" if Sfx.music_on else "Music is off"
	_music.accessibility_name = _music.tooltip_text
	_music.set_pressed_no_signal(not Sfx.music_on)
	_sound.icon = UIStyle.icon("sound" if Sfx.sound_on else "sound-off")
	_sound.tooltip_text = "Sound is on" if Sfx.sound_on else "Sound is off"
	_sound.accessibility_name = _sound.tooltip_text
	_sound.set_pressed_no_signal(not Sfx.sound_on)


func _pet_name() -> String:
	return String(Game.sim.data.pet.name)


static func _clock(seconds: float) -> String:
	var total := ceili(seconds)
	if total >= 3600:
		return "%d:%02d:%02d" % [total / 3600, (total / 60) % 60, total % 60]
	return "%d:%02d" % [total / 60, total % 60]

# endregion

# region Building

func _layout_hud() -> void:
	_safe_insets = _read_safe_area()
	var left := MARGIN + _safe_insets.x
	var right := MARGIN + _safe_insets.z
	_top.offset_left = left
	_top.offset_right = -right
	_top.offset_top = 14.0 + _safe_insets.y
	_top.offset_bottom = _top.offset_top + _top.get_combined_minimum_size().y
	_challenges.offset_left = left
	_challenges.offset_right = left + _challenges.get_combined_minimum_size().x
	_challenges.offset_top = _top.offset_bottom + 12.0
	_challenges.offset_bottom = _challenges.offset_top + _challenges.get_combined_minimum_size().y
	_challenge_sheet.set_safe_insets(_safe_insets)
	_need_row.offset_left = left
	_need_row.offset_right = -right
	_need_row.offset_bottom = -(22.0 + _safe_insets.w)
	_need_row.offset_top = _need_row.offset_bottom - TILE_ROW
	_action_bottom = _need_row.offset_top - 18.0
	_layout_actions()
	_layout_status()
	_layout_toast()


func _layout_actions() -> void:
	var left := MARGIN + _safe_insets.x
	var right := MARGIN + _safe_insets.z
	_primary.offset_left = -right - MAIN_SIZE
	_primary.offset_right = -right
	_primary.offset_bottom = _action_bottom
	_primary.offset_top = _action_bottom - _primary._button.custom_minimum_size.y
	var height := 0.0
	for action: RoundAction in _secondaries:
		if action.visible:
			height += action._button.custom_minimum_size.y + ACTION_GAP
	_secondary_column.offset_left = left
	_secondary_column.offset_right = left + SIDE_SIZE
	_secondary_column.offset_bottom = _action_bottom
	_secondary_column.offset_top = _action_bottom - maxf(0.0, height - ACTION_GAP)


func _read_safe_area() -> Vector4:
	if not OS.has_feature("mobile"):
		return Vector4.ZERO
	var safe := DisplayServer.get_display_safe_area()
	var window := DisplayServer.window_get_size()
	var content := get_viewport().get_visible_rect().size
	var unit := content / Vector2(maxi(1, window.x), maxi(1, window.y))
	return Vector4(
		maxf(0.0, safe.position.x) * unit.x,
		maxf(0.0, safe.position.y) * unit.y,
		maxf(0.0, window.x - safe.end.x) * unit.x,
		maxf(0.0, window.y - safe.end.y) * unit.y)


func _layout_status() -> void:
	var side_width := maxf(MAIN_SIZE + _safe_insets.z, SIDE_SIZE + _safe_insets.x)
	var available := maxf(128.0, _root.size.x - 2.0 * (side_width + MARGIN + 12.0))
	var text_width := UIStyle.font().get_string_size(_status_label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, STATUS_FONT_SIZE).x
	var width := minf(available, maxf(170.0, text_width + 76.0))
	_status.offset_left = -width * 0.5
	_status.offset_right = width * 0.5
	_status.offset_bottom = _action_bottom
	_status.offset_top = _action_bottom - _status.get_combined_minimum_size().y


func _layout_toast() -> void:
	_toast_holder.offset_left = MARGIN + _safe_insets.x
	_toast_holder.offset_right = -(MARGIN + _safe_insets.z)
	_toast_holder.offset_top = _challenges.offset_bottom + 14.0
	_toast_holder.offset_bottom = _toast_holder.offset_top
	var text_width := 0.0
	for line in _toast_label.text.split("\n"):
		var width := UIStyle.font().get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, TOAST_FONT_SIZE).x
		text_width = maxf(text_width, width)
	var available := maxf(0.0, _root.size.x - 2.0 * MARGIN - _safe_insets.x - _safe_insets.z)
	_toast.custom_minimum_size.x = minf(available, minf(560.0, text_width + 40.0))


func _position_bubble() -> void:
	var head := world.screen_point(world.pet.head_position())
	var spot := head + Vector2(16, -_bubble.size.y - 18)
	var top := _challenges.offset_bottom + 12.0
	var bottom := _need_row.position.y - 14.0
	if _primary.visible:
		bottom = minf(bottom, _primary.position.y - 8.0)
	if _secondaries.any(func(action: RoundAction) -> bool: return action.visible):
		bottom = minf(bottom, _secondary_column.position.y - 8.0)
	var left := MARGIN + _safe_insets.x
	var right := maxf(left, _root.size.x - _bubble.size.x - MARGIN - _safe_insets.z)
	_bubble.position = Vector2(clampf(spot.x, left, right), clampf(spot.y, top, maxf(top, bottom - _bubble.size.y)))


func _build_top_bar() -> void:
	_top = HBoxContainer.new()
	_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top.add_theme_constant_override("separation", 10)
	_root.add_child(_top)
	_top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_badge = LevelBadge.new()
	_badge.pressed.connect(_on_badge_pressed)
	_top.add_child(_badge)
	_stars = _wallet_button("star", "How to earn and spend stars", _on_stars_pressed)
	_coins = _wallet_button("coin", "Open coin shop", open_shop.bind(PantrySheet.Section.COINS))
	var spacer := Control.new()
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_top.add_child(spacer)
	_music = _switch(func() -> void: Sfx.set_music(not Sfx.music_on))
	_sound = _switch(func() -> void: Sfx.set_sound(not Sfx.sound_on))
	_paint_switches()


func _build_challenge_button() -> void:
	_challenges = Button.new()
	UIStyle.paper_button(_challenges, 24)
	_challenges.icon = UIStyle.icon("sparkle")
	_challenges.custom_minimum_size.y = 70
	_challenges.add_theme_font_size_override("font_size", 25)
	_challenges.add_theme_constant_override("icon_max_width", 33)
	var focus := UIStyle.box(UIStyle.PAPER, 24, 0, UIStyle.PLUM, 4)
	focus.draw_center = false
	_challenges.add_theme_stylebox_override("focus", focus)
	_challenges.pressed.connect(_open_challenges)
	_root.add_child(_challenges)


func _wallet_button(icon: String, hint: String, action: Callable) -> Button:
	var is_coin := icon == "coin"
	var pill := Button.new()
	UIStyle.paper_button(pill)
	var paper := Color("FFF8E7") if is_coin else Color("FCF7FC")
	var border := Color("E9D3A7") if is_coin else Color("E7D9E9")
	var style := UIStyle.box(paper, 999, 6, border, 2, true)
	style.content_margin_left = 12
	style.content_margin_right = 57 if is_coin else 12
	style.shadow_size = 8
	style.shadow_offset = Vector2(0, 4)
	pill.add_theme_stylebox_override("normal", style)
	var hover := style.duplicate() as StyleBoxFlat
	hover.bg_color = paper.lerp(border, 0.26)
	pill.add_theme_stylebox_override("hover", hover)
	var pressed := style.duplicate() as StyleBoxFlat
	pressed.bg_color = paper.lerp(border, 0.54)
	pressed.shadow_size = 4
	pressed.shadow_offset = Vector2(0, 2)
	pill.add_theme_stylebox_override("pressed", pressed)
	var focus := UIStyle.box(UIStyle.PAPER, 999, 0, UIStyle.PLUM, 4)
	focus.draw_center = false
	pill.add_theme_stylebox_override("focus", focus)
	pill.add_theme_constant_override("h_separation", 7)
	pill.add_theme_constant_override("icon_max_width", 40 if is_coin else 38)
	pill.custom_minimum_size = Vector2(178 if is_coin else 126, TOP_BUTTON_HEIGHT)
	pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pill.icon = UIStyle.icon(icon)
	pill.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT
	pill.alignment = HORIZONTAL_ALIGNMENT_CENTER
	pill.text = "0"
	pill.tooltip_text = hint
	pill.accessibility_description = hint
	pill.pressed.connect(action)
	_top.add_child(pill)
	if is_coin:
		var accent := Panel.new()
		accent.mouse_filter = Control.MOUSE_FILTER_IGNORE
		accent.add_theme_stylebox_override("panel", UIStyle.box(UIStyle.FOREST, 999, 0))
		pill.add_child(accent)
		accent.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
		accent.offset_left = -54
		accent.offset_right = -9
		accent.offset_top = -22.5
		accent.offset_bottom = 22.5
		var add := UIStyle.label("+", 31, UIStyle.CREAM)
		add.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		add.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		accent.add_child(add)
		add.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return pill


func _show_balance(pill: Button, amount: int, currency: String) -> void:
	var balance := str(amount)
	if amount >= 100000:
		var suffixes := ["K", "M", "B", "T", "Qa", "Qi"]
		var scale := float(amount) / 1000.0
		var index := 0
		while scale >= 999.95 and index < suffixes.size() - 1:
			scale /= 1000.0
			index += 1
		balance = (("%.0f" if scale >= 100.0 else "%.1f") % scale) + suffixes[index]
	pill.text = balance
	var preferred := 30
	var symbol_width := mini(pill.icon.get_width(), pill.get_theme_constant("icon_max_width"))
	var margins := pill.get_theme_stylebox("normal").get_minimum_size().x
	var available := pill.custom_minimum_size.x - margins - symbol_width - pill.get_theme_constant("h_separation") - 4.0
	var measured := UIStyle.font().get_string_size(balance, HORIZONTAL_ALIGNMENT_LEFT, -1, preferred).x
	var font_size := clampi(floori(preferred * available / maxf(1.0, measured)), 18, preferred)
	pill.add_theme_font_size_override("font_size", font_size)
	pill.accessibility_name = "%d %s" % [amount, currency]
	pill.tooltip_text = pill.accessibility_name + "\n" + pill.accessibility_description


func _switch(toggle: Callable) -> Button:
	var button := Button.new()
	UIStyle.round_button(button, UIStyle.PAPER)
	button.add_theme_stylebox_override("pressed", UIStyle.box(UIStyle.EDGE, 999, 10, UIStyle.EDGE, 3))
	var focus := UIStyle.box(UIStyle.PAPER, 999, 0, UIStyle.PLUM, 4)
	focus.draw_center = false
	button.add_theme_stylebox_override("focus", focus)
	button.custom_minimum_size = Vector2(TOP_BUTTON_HEIGHT, TOP_BUTTON_HEIGHT)
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.add_theme_constant_override("icon_max_width", 43)
	button.toggle_mode = true
	button.focus_mode = Control.FOCUS_ALL
	button.pressed.connect(func() -> void:
		toggle.call()
		_paint_switches()
		Sfx.play("sfx-ui-tap"))
	_top.add_child(button)
	return button


func _build_tiles() -> void:
	_need_row = HBoxContainer.new()
	_need_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_need_row.add_theme_constant_override("separation", 12)
	_root.add_child(_need_row)
	_need_row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_need_row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	for key: String in Catalog.NEEDS:
		var tile := NeedTile.new(UIStyle.icon(Catalog.NEED_ICONS[key]), UIStyle.NEED_COLORS[key], Catalog.NEED_NAMES[key])
		tile.reduced_motion = _reduced_motion
		tile.pressed.connect(_on_tile_pressed.bind(key))
		_need_row.add_child(tile)
		_tiles[key] = tile
	_shop = NeedTile.new(UIStyle.icon("shop"), UIStyle.CORAL, "Shop")
	_shop.reduced_motion = _reduced_motion
	_shop.pressed.connect(open_shop)
	_need_row.add_child(_shop)


func _build_actions() -> void:
	_primary = RoundAction.new(MAIN_SIZE, true)
	_root.add_child(_primary)
	_primary.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_primary.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_primary.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_secondary_column = VBoxContainer.new()
	_secondary_column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_secondary_column.add_theme_constant_override("separation", int(ACTION_GAP))
	_root.add_child(_secondary_column)
	_secondary_column.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_secondary_column.grow_vertical = Control.GROW_DIRECTION_BEGIN
	for i in 2:
		var action := RoundAction.new(SIDE_SIZE, false)
		_secondary_column.add_child(action)
		_secondaries.append(action)
	_status = PanelContainer.new()
	_status.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var status_style := UIStyle.box(UIStyle.PAPER, 26, 10, UIStyle.EDGE, 2, true)
	status_style.content_margin_left = 14
	status_style.content_margin_right = 14
	status_style.shadow_size = 8
	status_style.shadow_offset = Vector2(0, 4)
	_status.add_theme_stylebox_override("panel", status_style)
	_root.add_child(_status)
	_status.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_status.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_status.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var status_row := HBoxContainer.new()
	status_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	status_row.add_theme_constant_override("separation", 10)
	_status.add_child(status_row)
	_status_icon = UIStyle.picture(null, 34)
	_status_icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	status_row.add_child(_status_icon)
	var status_text := VBoxContainer.new()
	status_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	status_text.alignment = BoxContainer.ALIGNMENT_CENTER
	status_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status_text.add_theme_constant_override("separation", 5)
	status_row.add_child(status_text)
	_status_label = UIStyle.label("", STATUS_FONT_SIZE)
	_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status_text.add_child(_status_label)
	_status_bar = UIStyle.bar(UIStyle.NEED_COLORS.clean, 12)
	status_text.add_child(_status_bar)


func _build_bubble() -> void:
	_bubble = ThoughtBubble.new()
	_bubble.visible = false
	_bubble.pressed.connect(func() -> void:
		Sfx.play("sfx-ui-tap")
		world.go_to("kitchen" if _bubble_want == "craving" else Catalog.NEED_ROOMS[_bubble_want]))
	_root.add_child(_bubble)


func _build_toast() -> void:
	_toast_holder = CenterContainer.new()
	_toast_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_toast_holder)
	_toast_holder.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_toast = PanelContainer.new()
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast.add_theme_stylebox_override("panel", UIStyle.box(UIStyle.PLUM, 30, 18, UIStyle.EDGE, 0, true))
	_toast.modulate.a = 0.0
	_toast_holder.add_child(_toast)
	_toast_label = UIStyle.label("", TOAST_FONT_SIZE, UIStyle.CREAM)
	_toast_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.add_child(_toast_label)


func _build_banner() -> void:
	var holder := CenterContainer.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.visible = false
	_root.add_child(holder)
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_banner = PanelContainer.new()
	_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_banner.add_theme_stylebox_override("panel", UIStyle.box(UIStyle.PAPER, 44, 36, UIStyle.GOLD, 5, true))
	holder.add_child(_banner)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_banner.add_child(column)
	column.add_child(UIStyle.picture(UIStyle.icon("star"), 96))
	_banner_title = UIStyle.label("", 52, UIStyle.PLUM)
	_banner_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_banner_title)
	_banner_text = UIStyle.label("", 26, UIStyle.MUTED)
	_banner_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_banner_text)

# endregion


## The level in a paper badge, ringed in plum by the progress to the next level.
class LevelBadge extends Button:
	var _level := 1
	var _progress := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(100, 100)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		for state in ["normal", "hover", "pressed", "disabled", "focus"]:
			add_theme_stylebox_override(state, StyleBoxEmpty.new())

	func show_level(level: int, progress: float) -> void:
		if level != _level or not is_equal_approx(progress, _progress):
			_level = level
			_progress = clampf(progress, 0.0, 1.0)
			queue_redraw()

	func _draw() -> void:
		var center := size / 2.0
		var radius := minf(size.x, size.y) / 2.0 - 4.0
		var ring := radius - 10.5
		draw_circle(center + Vector2(0, 4), radius, Color(UIStyle.PLUM, 0.13), true, -1.0, true)
		draw_circle(center, radius, UIStyle.EDGE, true, -1.0, true)
		var paper := UIStyle.PAPER.darkened(0.06) if button_pressed else UIStyle.PAPER
		draw_circle(center, radius - 2.0, paper, true, -1.0, true)
		draw_arc(center, ring, 0.0, TAU, 72, UIStyle.EDGE, 7.0, true)
		if _progress > 0.0:
			var start := -PI / 2.0
			var finish := start + TAU * _progress
			draw_arc(center, ring, start, finish, 72, UIStyle.PLUM, 7.0, true)
			for end in [start, finish]:
				draw_circle(center + Vector2.from_angle(end) * ring, 3.5, UIStyle.PLUM, true, -1.0, true)
		if has_focus():
			draw_arc(center, radius - 1.5, 0.0, TAU, 72, UIStyle.PLUM, 3.0, true)
		var font := UIStyle.font()
		var digits := str(_level)
		var font_size := maxi(18, 44 - (digits.length() - 1) * 8)
		var width := font.get_string_size(digits, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
		var baseline := center.y + (font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
		draw_string(font, Vector2(center.x - width / 2.0, baseline), digits, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, UIStyle.PLUM)


## A rounded tile that fills with its need's color up to the need's level, with the value above it.
## Low needs turn their value red and wiggle their icon now and then.
class NeedTile extends VBoxContainer:
	signal pressed

	var reduced_motion := false

	var _title := ""
	var _value: Label
	var _button: Button
	var _fill: ColorRect
	var _frame: Panel
	var _icon: TextureRect
	var _amount := -1.0
	var _selected := false
	var _low := false
	var _fill_tween: Tween

	func _init(icon: Texture2D, color: Color, title: String) -> void:
		_title = title
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		add_theme_constant_override("separation", 6)
		_value = UIStyle.label(title, 26)
		_value.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_value.add_theme_color_override("font_outline_color", UIStyle.PAPER)
		_value.add_theme_constant_override("outline_size", 10)
		add_child(_value)
		_button = Button.new()
		_button.custom_minimum_size = Vector2(0, 124)
		_button.size_flags_vertical = Control.SIZE_EXPAND_FILL
		_button.focus_mode = Control.FOCUS_NONE
		_button.tooltip_text = title
		_button.accessibility_name = title
		for state in ["normal", "hover", "pressed", "disabled", "focus"]:
			_button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		_button.pressed.connect(func() -> void: pressed.emit())
		_button.button_down.connect(_squeeze.bind(0.93))
		_button.button_up.connect(_squeeze.bind(1.0))
		add_child(_button)
		_layer(UIStyle.box(UIStyle.PAPER, 34, 0, UIStyle.EDGE, 0, true))
		var mask := _layer(UIStyle.box(UIStyle.PAPER, 34, 0))
		mask.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
		_fill = ColorRect.new()
		_fill.color = color.lerp(UIStyle.PAPER, 0.45)
		_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		mask.add_child(_fill)
		_fill.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_set_fill(1.0)
		_frame = _layer(null)
		_icon = UIStyle.picture(icon, 76)
		_button.add_child(_icon)
		_icon.set_anchors_preset(Control.PRESET_CENTER)
		_icon.offset_left = -38
		_icon.offset_top = -38
		_icon.offset_right = 38
		_icon.offset_bottom = 38
		_icon.pivot_offset = Vector2(38, 38)
		_paint()

	## Shows a need's value: the tile fills to it and the value shows above.
	func show_value(value: float) -> void:
		value = clampf(value, 0.0, 100.0)
		if is_equal_approx(value, _amount):
			return
		var top := 1.0 - value / 100.0
		if _fill_tween:
			_fill_tween.kill()
		if not reduced_motion and _amount >= 0.0 and absf(value - _amount) > 2.0:
			_fill_tween = create_tween()
			_fill_tween.tween_method(_set_fill, _fill.anchor_top, top, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		else:
			_set_fill(top)
		_amount = value
		_low = value < 25.0
		_value.text = "%d%%" % roundi(value)
		_button.tooltip_text = "%s %d%%" % [_title, roundi(value)]
		_button.accessibility_name = _button.tooltip_text
		_paint()

	func show_shop(christmas: bool) -> void:
		var caption := "Christmas" if christmas else _title
		if _value.text == caption:
			return
		_value.text = caption
		_value.add_theme_color_override("font_color", UIStyle.ALERT if christmas else UIStyle.INK)
		_button.tooltip_text = "Christmas Market through %s" % Catalog.CHRISTMAS_END_LABEL if christmas else _title
		_button.accessibility_name = "Open Christmas Market" if christmas else _title
		_button.accessibility_description = "Through %s" % Catalog.CHRISTMAS_END_LABEL if christmas else ""
		_fill.color = Color("DCEFE6")
		_set_fill(0.0 if christmas else 1.0)

	func set_state(selected: bool, disabled: bool) -> void:
		_button.disabled = disabled
		_button.accessibility_description = "Current room" if selected else ""
		modulate.a = 0.45 if disabled else 1.0
		if selected != _selected:
			_selected = selected
			_paint()

	func wiggle(time: float) -> void:
		var phase := fmod(time, 2.4)
		if not reduced_motion and _low and not _button.disabled and phase < 0.6:
			_icon.rotation = sin(phase * 18.0) * 0.16 * (1.0 - phase / 0.6)
		else:
			_icon.rotation = 0.0

	func _paint() -> void:
		var ring := UIStyle.box(UIStyle.PAPER, 34, 0, UIStyle.PLUM if _selected else UIStyle.EDGE, 6 if _selected else 3)
		ring.draw_center = false
		_frame.add_theme_stylebox_override("panel", ring)
		var color := UIStyle.ALERT if _low else (UIStyle.PLUM if _selected else UIStyle.INK)
		_value.add_theme_color_override("font_color", color)

	## Moves the top of the fill, as a share of the tile's height, leaving its offset at zero.
	func _set_fill(top: float) -> void:
		_fill.set_anchor(SIDE_TOP, top, true)

	func _layer(style: StyleBox) -> Panel:
		var panel := Panel.new()
		panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
		panel.add_theme_stylebox_override("panel", style if style else StyleBoxEmpty.new())
		_button.add_child(panel)
		panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		return panel

	func _squeeze(amount: float) -> void:
		if reduced_motion:
			return
		_button.pivot_offset = _button.size / 2.0
		create_tween().tween_property(_button, "scale", Vector2.ONE * amount, 0.08)


## The round face and its caption share one accessible action button.
class RoundAction extends VBoxContainer:
	const CAPTION_HEIGHT := 36.0
	const CAPTION_EXTENSION := 24.0

	var _button: Button
	var _caption: Label
	var _face: Panel
	var _face_styles: Dictionary
	var _face_mode := -1
	var _icon_id := ""
	var _action := Callable()

	func _init(diameter: float, main: bool) -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		_button = Button.new()
		_button.custom_minimum_size = Vector2(diameter, diameter + CAPTION_EXTENSION)
		_button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_button.add_theme_constant_override("icon_max_width", int(diameter * 0.5))
		_button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		# Put the icon at the center of the disc while the button itself extends to the caption.
		var clear := StyleBoxEmpty.new()
		clear.content_margin_bottom = CAPTION_EXTENSION
		for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
			_button.add_theme_stylebox_override(state, clear)
		var focus := UIStyle.box(UIStyle.PAPER, int(diameter * 0.5), 0, UIStyle.PLUM, 4)
		focus.draw_center = false
		_button.add_theme_stylebox_override("focus", focus)
		_button.pressed.connect(func() -> void:
			if not main:
				Sfx.play("sfx-ui-tap")
			if _action.is_valid():
				_action.call())
		add_child(_button)

		var fill := UIStyle.FOREST if main else UIStyle.PAPER
		var trim := UIStyle.CREAM if main else UIStyle.EDGE
		var width := 5 if main else 3
		var hover := fill.lightened(0.09) if main else fill.lerp(UIStyle.EDGE, 0.35)
		var pressed_style := UIStyle.box(fill.darkened(0.12), 999, 0, trim, width)
		_face_styles = {
			BaseButton.DRAW_NORMAL: UIStyle.box(fill, 999, 0, trim, width, true),
			BaseButton.DRAW_HOVER: UIStyle.box(hover, 999, 0, trim, width, true),
			BaseButton.DRAW_PRESSED: pressed_style,
			BaseButton.DRAW_HOVER_PRESSED: pressed_style,
			BaseButton.DRAW_DISABLED: UIStyle.box(fill.lerp(UIStyle.EDGE, 0.5), 999, 0, trim, width),
		}
		_face = Panel.new()
		_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_face.show_behind_parent = true
		_button.add_child(_face)
		_face.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
		_face.offset_bottom = diameter
		_button.draw.connect(_sync_face)
		_sync_face()

		var pill := PanelContainer.new()
		pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var style := UIStyle.box(UIStyle.PAPER, 999, 3, UIStyle.EDGE, 2, true)
		style.shadow_size = 8
		style.shadow_offset = Vector2(0, 3)
		pill.add_theme_stylebox_override("panel", style)
		_button.add_child(pill)
		pill.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		pill.offset_left = 7
		pill.offset_right = -7
		pill.offset_top = -CAPTION_HEIGHT
		_caption = UIStyle.label("", 23 if main else 21, UIStyle.FOREST if main else UIStyle.INK)
		_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_caption.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		pill.add_child(_caption)

	func _sync_face() -> void:
		var mode := _button.get_draw_mode()
		if mode != _face_mode:
			_face_mode = mode
			_face.add_theme_stylebox_override("panel", _face_styles[mode])

	## Shows [name, icon id, callable], or hides the button for an empty spec.
	func show_action(spec: Array) -> void:
		visible = not spec.is_empty()
		if spec.is_empty():
			_action = Callable()
			return
		var label := String(spec[0])
		_caption.text = label
		_button.tooltip_text = label
		_button.accessibility_name = label
		var icon_id := String(spec[1])
		if icon_id != _icon_id:
			_icon_id = icon_id
			_button.icon = UIStyle.icon(icon_id)
		_action = spec[2]


## A paper thought bubble over the pet's head, showing what it wants. Tapping it goes there.
class ThoughtBubble extends Button:
	const CENTER := Vector2(67, 55)
	const RADIUS := 53.0
	const BIG_DOT := Vector2(21, 113)
	const SMALL_DOT := Vector2(7, 130)
	var picture: Texture2D

	func _init() -> void:
		custom_minimum_size = Vector2(122, 137)
		size = custom_minimum_size
		for state in ["normal", "hover", "pressed", "disabled", "focus"]:
			add_theme_stylebox_override(state, StyleBoxEmpty.new())

	func _draw() -> void:
		draw_circle(CENTER + Vector2(0, 4), RADIUS, Color(UIStyle.PLUM, 0.13), true, -1.0, true)
		draw_circle(BIG_DOT, 12, UIStyle.EDGE, true, -1.0, true)
		draw_circle(BIG_DOT, 9, UIStyle.PAPER, true, -1.0, true)
		draw_circle(SMALL_DOT, 7, UIStyle.EDGE, true, -1.0, true)
		draw_circle(SMALL_DOT, 5, UIStyle.PAPER, true, -1.0, true)
		draw_circle(CENTER, RADIUS, UIStyle.EDGE, true, -1.0, true)
		draw_circle(CENTER, RADIUS - 2.5, UIStyle.PAPER, true, -1.0, true)
		if has_focus():
			draw_arc(CENTER, RADIUS - 1.5, 0, TAU, 72, UIStyle.PLUM, 3, true)
		if picture:
			draw_texture_rect(picture, Rect2(CENTER - Vector2(34, 34), Vector2(68, 68)), false)

	func _has_point(point: Vector2) -> bool:
		return point.distance_squared_to(CENTER) <= RADIUS * RADIUS \
			or point.distance_squared_to(BIG_DOT) <= 144.0 or point.distance_squared_to(SMALL_DOT) <= 49.0
