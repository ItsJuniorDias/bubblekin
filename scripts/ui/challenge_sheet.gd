class_name ChallengeSheet
extends Control
## The daily rewards journal: the week's check-in gift, live challenge progress and room shortcuts.

signal closed
signal room_requested(room: String)
signal claim_requested

const MARGIN := 26
const PAGE_WIDTH := 626.0
const PAGE_PADDING := 22
const MINT := Color("DCEFE6")
const LAVENDER := Color("F1E9F4")
## The share of the screen the journal may take while the rewards hall shows above it.
const STAGE_SHARE := 0.56

var _frame: MarginContainer
var _stage: RewardsStage
var _shade: ColorRect
var _column: VBoxContainer
var _days: HBoxContainer
var _panel: PanelContainer
var _scroll: ScrollContainer
var _page: VBoxContainer
var _cards: VBoxContainer
var _reset: Label
var _dismiss: Button
var _entries: Array[ChallengeCard] = []
var _streak_caption: Label
var _streak_tiles: Array[PanelContainer] = []
var _claim: Button
var _bonus: Label


func _ready() -> void:
	hide()
	mouse_filter = Control.MOUSE_FILTER_STOP
	_stage = RewardsStage.new()
	_stage.hide()
	add_child(_stage)
	_stage.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shade = ColorRect.new()
	_shade.color = Color(UIStyle.INK, 0.52)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_frame = MarginContainer.new()
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_frame)
	_frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_column = VBoxContainer.new()
	_column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_column.alignment = BoxContainer.ALIGNMENT_CENTER
	_frame.add_child(_column)
	_panel = PanelContainer.new()
	_panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_panel.add_theme_stylebox_override("panel", UIStyle.box(UIStyle.PAPER, 36, PAGE_PADDING, UIStyle.EDGE, 3, true))
	_column.add_child(_panel)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_panel.add_child(_scroll)
	_page = VBoxContainer.new()
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_theme_constant_override("separation", 14)
	_scroll.add_child(_page)
	_build_header()
	_build_streak()
	_cards = VBoxContainer.new()
	_cards.add_theme_constant_override("separation", 12)
	_page.add_child(_cards)
	_bonus = UIStyle.label("", 23, UIStyle.PLUM)
	_bonus.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_bonus.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_page.add_child(_bonus)
	_frame.resized.connect(_layout_page)
	_page.minimum_size_changed.connect(_layout_page)


func set_safe_insets(insets: Vector4) -> void:
	_frame.add_theme_constant_override("margin_left", MARGIN + ceili(insets.x))
	_frame.add_theme_constant_override("margin_top", MARGIN + ceili(insets.y))
	_frame.add_theme_constant_override("margin_right", MARGIN + ceili(insets.z))
	_frame.add_theme_constant_override("margin_bottom", MARGIN + ceili(insets.w))
	_layout_page()


## `streak` holds the week position (1 to 7) and whether today's gift is waiting.
func open(challenges: Array[Dictionary], reset_at: float, now: float, can_visit: bool, streak: Dictionary) -> void:
	_use_stage(_stage.ensure_stage())
	show()
	refresh(challenges, reset_at, now, can_visit, streak)
	_scroll.scroll_vertical = 0
	_dismiss.grab_focus()


func refresh(challenges: Array[Dictionary], reset_at: float, now: float, can_visit: bool, streak: Dictionary) -> void:
	if not visible:
		return
	_show_streak(int(streak.position), bool(streak.can_claim))
	if _stage.visible:
		_stage.show_week(int(streak.position), bool(streak.can_claim))
	var all_done := challenges.all(func(row: Dictionary) -> bool: return row.complete)
	var bonus := "+%d coins and +%d star" % [int(PetSim.ALL_CHALLENGES_BONUS.coins), int(PetSim.ALL_CHALLENGES_BONUS.stars)]
	_bonus.text = ("All done! Bonus earned: " if all_done else "Finish all three for a bonus: ") + bonus
	_bonus.add_theme_color_override("font_color", UIStyle.FOREST if all_done else UIStyle.PLUM)
	var minutes := maxi(1, ceili((reset_at - now) / 60.0))
	_reset.text = "Resets in %d h %02d min" % [floori(minutes / 60.0), minutes % 60] if minutes >= 60 else "Resets in %d min" % minutes
	while _entries.size() > challenges.size():
		var entry: ChallengeCard = _entries.pop_back()
		_cards.remove_child(entry)
		entry.queue_free()
	while _entries.size() < challenges.size():
		var entry := ChallengeCard.new()
		entry.room_requested.connect(_visit_room)
		_cards.add_child(entry)
		_entries.append(entry)
	var focus_order: Array[Button] = [_dismiss]
	if _claim.visible:
		focus_order.append(_claim)
	for i in challenges.size():
		var entry := _entries[i]
		entry.show_challenge(challenges[i], can_visit)
		if entry.visit.visible and not entry.visit.disabled:
			focus_order.append(entry.visit)
	var focus_owner := get_viewport().gui_get_focus_owner()
	if not focus_owner is Button or not focus_order.has(focus_owner):
		_dismiss.grab_focus()
	for i in focus_order.size():
		var button := focus_order[i]
		var previous := button.get_path_to(focus_order[wrapi(i - 1, 0, focus_order.size())])
		var next := button.get_path_to(focus_order[wrapi(i + 1, 0, focus_order.size())])
		button.focus_previous = previous
		button.focus_next = next
		button.focus_neighbor_top = previous
		button.focus_neighbor_bottom = next
		button.focus_neighbor_left = previous
		button.focus_neighbor_right = next
	_layout_page()


func set_mascot_outfit(id: String) -> void:
	_stage.set_mascot_outfit(id)


## Plays the gift opening in the rewards hall after a successful claim.
func celebrate(position: int) -> void:
	if _stage.visible:
		_stage.celebrate(position)


## With the rewards hall loaded, the journal sits at the bottom and the hall shows the week's gifts, so
## the flat day strip steps aside. Without it the journal stays centered over a shade.
func _use_stage(active: bool) -> void:
	_stage.visible = active
	_shade.visible = not active
	_days.visible = not active
	_column.alignment = BoxContainer.ALIGNMENT_END if active else BoxContainer.ALIGNMENT_CENTER


func close() -> void:
	if visible:
		hide()
		closed.emit()


func _visit_room(room: String) -> void:
	close()
	room_requested.emit(room)


func _unhandled_key_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func _layout_page() -> void:
	var available := _frame.size - Vector2(_frame.get_theme_constant("margin_left") + _frame.get_theme_constant("margin_right"),
		_frame.get_theme_constant("margin_top") + _frame.get_theme_constant("margin_bottom"))
	_panel.custom_minimum_size.x = clampf(available.x, 0.0, PAGE_WIDTH)
	var room := available.y * (STAGE_SHARE if _stage.visible else 1.0)
	_scroll.custom_minimum_size.y = minf(_page.get_combined_minimum_size().y, maxf(0.0, room - 2 * PAGE_PADDING))


func _build_header() -> void:
	var heading := HBoxContainer.new()
	heading.add_theme_constant_override("separation", 12)
	_page.add_child(heading)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_theme_constant_override("separation", 4)
	heading.add_child(words)
	var title := UIStyle.label("Daily rewards", 42, UIStyle.PLUM)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(title)
	_reset = UIStyle.label("", 22, UIStyle.MUTED)
	words.add_child(_reset)
	_dismiss = Button.new()
	UIStyle.paper_button(_dismiss)
	_dismiss.custom_minimum_size = Vector2(68, 68)
	_dismiss.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_dismiss.icon = UIStyle.icon("close")
	_dismiss.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_dismiss.add_theme_constant_override("icon_max_width", 30)
	_dismiss.tooltip_text = "Close challenges"
	_dismiss.accessibility_name = _dismiss.tooltip_text
	_add_focus_ring(_dismiss)
	_dismiss.pressed.connect(close)
	heading.add_child(_dismiss)


func _build_streak() -> void:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UIStyle.box(LAVENDER, 24, 14))
	_page.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	panel.add_child(column)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	column.add_child(top)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_theme_constant_override("separation", 2)
	top.add_child(words)
	words.add_child(UIStyle.label("Daily gift", 30, UIStyle.PLUM))
	_streak_caption = UIStyle.label("", 21, UIStyle.MUTED)
	_streak_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(_streak_caption)
	_claim = Button.new()
	UIStyle.paper_button(_claim, 20)
	_claim.text = "Claim"
	_claim.custom_minimum_size = Vector2(124, 62)
	_claim.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_claim.add_theme_font_size_override("font_size", 24)
	_claim.add_theme_color_override("font_color", UIStyle.FOREST)
	_add_focus_ring(_claim)
	_claim.pressed.connect(func() -> void: claim_requested.emit())
	top.add_child(_claim)
	_days = HBoxContainer.new()
	_days.add_theme_constant_override("separation", 6)
	column.add_child(_days)
	for i in PetSim.STREAK_REWARDS.size():
		var gift: Dictionary = PetSim.STREAK_REWARDS[i]
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_days.add_child(tile)
		var stack := VBoxContainer.new()
		stack.alignment = BoxContainer.ALIGNMENT_CENTER
		stack.add_theme_constant_override("separation", 0)
		tile.add_child(stack)
		var day := UIStyle.label("Day %d" % (i + 1), 17, UIStyle.MUTED)
		day.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		stack.add_child(day)
		var star_gift := int(gift.stars) > 0
		var picture := UIStyle.picture(UIStyle.icon("star" if star_gift else "coin"), 30)
		picture.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		stack.add_child(picture)
		var amount := UIStyle.label("+%d" % int(gift.stars if star_gift else gift.coins), 20)
		amount.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		stack.add_child(amount)
		if star_gift and int(gift.coins) > 0:
			var extra := UIStyle.label("+%d coins" % int(gift.coins), 14, UIStyle.MUTED)
			extra.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			stack.add_child(extra)
		_streak_tiles.append(tile)


func _show_streak(position: int, can_claim: bool) -> void:
	var claimed_through := position - 1 if can_claim else position
	for i in _streak_tiles.size():
		var day := i + 1
		var style: StyleBoxFlat
		if day <= claimed_through:
			style = UIStyle.box(MINT, 16, 6, Color("BBDDD1"), 2)
		elif day == position and can_claim:
			style = UIStyle.box(UIStyle.PAPER, 16, 6, UIStyle.PLUM, 3)
		else:
			style = UIStyle.box(UIStyle.CREAM, 16, 6, UIStyle.EDGE, 2)
		_streak_tiles[i].add_theme_stylebox_override("panel", style)
	var gift: Dictionary = PetSim.STREAK_REWARDS[position - 1]
	var parts := PackedStringArray()
	if int(gift.coins) > 0:
		parts.append("%d coins" % int(gift.coins))
	if int(gift.stars) > 0:
		parts.append("%d %s" % [int(gift.stars), "star" if int(gift.stars) == 1 else "stars"])
	if can_claim:
		_streak_caption.text = "Day %d of 7 is ready: %s. Miss a day and the week starts over." % [position, " and ".join(parts)]
	else:
		_streak_caption.text = "Day %d claimed. Come back tomorrow for the next gift." % position
	_claim.visible = can_claim
	_claim.accessibility_name = "Claim day %d gift: %s" % [position, " and ".join(parts)]


static func _add_focus_ring(button: Button) -> void:
	var focus := UIStyle.box(UIStyle.PAPER, 28, 0, UIStyle.PLUM, 4)
	focus.draw_center = false
	button.add_theme_stylebox_override("focus", focus)


class ChallengeCard extends PanelContainer:
	signal room_requested(room: String)

	var visit: Button
	var _picture: TextureRect
	var _title: Label
	var _description: Label
	var _progress: ProgressBar
	var _count: Label
	var _reward: Label
	var _earned: Label
	var _room := ""
	var _icon := ""
	var _pending_style := UIStyle.box(UIStyle.CREAM, 24, 12, UIStyle.EDGE, 2)
	var _complete_style := UIStyle.box(MINT, 24, 12, Color("BBDDD1"), 2)

	func _ready() -> void:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		add_child(row)
		var icon_panel := PanelContainer.new()
		icon_panel.add_theme_stylebox_override("panel", UIStyle.box(LAVENDER, 20, 8))
		icon_panel.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		row.add_child(icon_panel)
		_picture = UIStyle.picture(null, 44)
		icon_panel.add_child(_picture)

		var words := VBoxContainer.new()
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.add_theme_constant_override("separation", 3)
		row.add_child(words)
		_title = UIStyle.label("", 29)
		_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		words.add_child(_title)
		_description = UIStyle.label("", 22, UIStyle.MUTED)
		_description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		words.add_child(_description)
		var meter := HBoxContainer.new()
		meter.add_theme_constant_override("separation", 8)
		words.add_child(meter)
		_progress = UIStyle.bar(UIStyle.FOREST, 10)
		_progress.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_progress.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		meter.add_child(_progress)
		_count = UIStyle.label("", 22, UIStyle.FOREST)
		meter.add_child(_count)

		var actions := VBoxContainer.new()
		actions.custom_minimum_size.x = 118
		actions.alignment = BoxContainer.ALIGNMENT_CENTER
		actions.add_theme_constant_override("separation", 6)
		row.add_child(actions)
		var payout := HBoxContainer.new()
		payout.alignment = BoxContainer.ALIGNMENT_CENTER
		payout.add_theme_constant_override("separation", 5)
		actions.add_child(payout)
		payout.add_child(UIStyle.picture(UIStyle.icon("coin"), 27))
		_reward = UIStyle.label("", 24, UIStyle.PLUM)
		payout.add_child(_reward)
		_earned = UIStyle.label("Earned", 21, UIStyle.FOREST)
		_earned.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		actions.add_child(_earned)
		visit = Button.new()
		UIStyle.paper_button(visit, 20)
		visit.custom_minimum_size.y = 62
		visit.add_theme_font_size_override("font_size", 22)
		ChallengeSheet._add_focus_ring(visit)
		visit.pressed.connect(func() -> void: room_requested.emit(_room))
		actions.add_child(visit)

	func show_challenge(challenge: Dictionary, can_visit: bool) -> void:
		var complete := bool(challenge.complete)
		var progress := int(challenge.progress)
		var target := int(challenge.target)
		var coins := int(challenge.coins)
		if _icon != String(challenge.icon):
			_icon = String(challenge.icon)
			_picture.texture = UIStyle.icon(_icon)
		_title.text = String(challenge.title)
		_description.text = String(challenge.description)
		_progress.value = 100.0 * progress / maxi(1, target)
		_count.text = "%d/%d" % [progress, target]
		_reward.text = "+%d" % coins
		_earned.visible = complete
		visit.visible = not complete
		visit.disabled = not can_visit
		_room = String(challenge.room)
		var room_name: String = Catalog.ROOM_NAMES[_room]
		visit.text = room_name + " ›"
		visit.accessibility_name = "%s, %d of %d, %d coins. Go to %s" % [_title.text, progress, target, coins, room_name]
		add_theme_stylebox_override("panel", _complete_style if complete else _pending_style)
