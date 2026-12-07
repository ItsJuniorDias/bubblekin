class_name PantrySheet
extends Control
## The shop sells food, outfits, and coin packs. The pantry serves onto the selected plate.

## A plate of -1 indicates a purchase for the pantry.
signal chosen(food: String, plate: int)
signal outfit_chosen(outfit: String)
signal scene_active(active: bool)

enum Section { FOOD, OUTFITS, COINS }

const PAGE_SIZE := 6
const PRODUCT_COLUMNS := 3
const MARGIN := 28
const MINT := Color("DCEFE6")
const MINT_EDGE := Color("BBDDD1")
const LAVENDER := Color("EDE6F5")
const CHRISTMAS_EDGE := Color("CC8589")
const CHRISTMAS_PAPER := Color("FFF1E7")
const STAGES := [
	Color("CFEDDA"), Color("F2D9EE"), Color("F9DEBD"),
	Color("D9E9F9"), Color("F5E8BF"), Color("DFD8F6"),
]

var _content: MarginContainer
var _stage: ShopStage
var _product_layer: Control
var _shop_space: Control
var _header: PanelContainer
var _shelves: VBoxContainer
var _grid: GridContainer
var _tabs: HBoxContainer
var _title: Label
var _subtitle: Label
var _level: Label
var _coins: Label
var _stars: Label
var _footer_panel: PanelContainer
var _footer: VBoxContainer
var _message: Label
var _page_label: Label
var _previous: Button
var _next: Button
var _navigation: HBoxContainer
var _take_off: Button
var _inspection: HBoxContainer
var _selection_name: Label
var _selection_detail: Label
var _confirm: Button
var _store_line: HBoxContainer
var _store_status: Label
var _retry: Button
var _store_back: Button
var _top_up_item: Dictionary = {}
var _top_up_section := Section.FOOD
var _art_light: GradientTexture2D
var _plate := -1
var _page := 0
var _shop_pages := {}
var _section := Section.FOOD
var _christmas_active := false
var _snapshot: Array = []
var _shop_snapshot: Array = []
var _products: Array = []
var _targets: Array[Button] = []
var _selected := -1
var _swiping := false
var _swipe_origin := Vector2.ZERO


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP

	var background := ColorRect.new()
	background.color = UIStyle.CREAM
	background.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(background)
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_stage = ShopStage.new()
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.hide()
	add_child(_stage)
	_stage.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_stage.arrived.connect(_on_stage_arrived)
	_stage.resized.connect(func() -> void: _position_targets.call_deferred())
	_product_layer = Control.new()
	_product_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_product_layer)
	_product_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var gradient := Gradient.new()
	gradient.offsets = PackedFloat32Array([0.0, 0.62, 1.0])
	gradient.colors = PackedColorArray([Color(1, 1, 1, 0.72), Color(1, 1, 1, 0.24), Color(1, 1, 1, 0)])
	_art_light = GradientTexture2D.new()
	_art_light.gradient = gradient
	_art_light.fill = GradientTexture2D.FILL_RADIAL
	_art_light.fill_from = Vector2(0.5, 0.44)
	_art_light.fill_to = Vector2(1.0, 0.44)
	_art_light.width = 128
	_art_light.height = 128

	_content = MarginContainer.new()
	_content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_content)
	_content.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_layout_safe_area()
	resized.connect(_layout_safe_area)

	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation", 12)
	_content.add_child(column)
	_build_header(column)
	_build_tabs(column)

	_shelves = VBoxContainer.new()
	_shelves.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shelves.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_shelves.alignment = BoxContainer.ALIGNMENT_CENTER
	column.add_child(_shelves)
	_grid = GridContainer.new()
	_grid.columns = PRODUCT_COLUMNS
	_grid.add_theme_constant_override("h_separation", 16)
	_grid.add_theme_constant_override("v_separation", 18)
	_shelves.add_child(_grid)
	_shop_space = Control.new()
	_shop_space.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shop_space.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(_shop_space)
	_build_footer(column)
	Game.changed.connect(_on_game_changed)
	CoinStore.changed.connect(_on_store_changed)


func _layout_safe_area() -> void:
	var top := MARGIN
	var bottom := MARGIN
	if OS.has_feature("mobile"):
		var safe := DisplayServer.get_display_safe_area()
		var window_height := DisplayServer.window_get_size().y
		var scale := size.y / maxf(1.0, window_height)
		top += roundi(maxf(0.0, safe.position.y) * scale)
		bottom += roundi(maxf(0.0, window_height - safe.end.y) * scale)
	_content.add_theme_constant_override("margin_top", top)
	_content.add_theme_constant_override("margin_bottom", bottom)
	_content.add_theme_constant_override("margin_left", MARGIN)
	_content.add_theme_constant_override("margin_right", MARGIN)
	if _grid:
		for button: Button in _grid.get_children():
			button.custom_minimum_size.y = _card_height()


func _build_header(parent: VBoxContainer) -> void:
	_header = PanelContainer.new()
	_header.mouse_filter = Control.MOUSE_FILTER_STOP
	parent.add_child(_header)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	_header.add_child(column)

	var heading := HBoxContainer.new()
	heading.add_theme_constant_override("separation", 14)
	column.add_child(heading)
	var titles := VBoxContainer.new()
	titles.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	titles.add_theme_constant_override("separation", 2)
	heading.add_child(titles)
	_title = UIStyle.label("", 46)
	titles.add_child(_title)
	_subtitle = UIStyle.label("", 22, UIStyle.MUTED)
	_subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	titles.add_child(_subtitle)

	var dismiss := Button.new()
	UIStyle.paper_button(dismiss)
	dismiss.icon = UIStyle.icon("close")
	dismiss.add_theme_constant_override("icon_max_width", 32)
	dismiss.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	dismiss.custom_minimum_size = Vector2(68, 68)
	dismiss.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	dismiss.tooltip_text = "Close"
	dismiss.accessibility_name = "Close"
	_add_focus_ring(dismiss)
	dismiss.pressed.connect(close)
	heading.add_child(dismiss)

	var wallet := HBoxContainer.new()
	wallet.add_theme_constant_override("separation", 12)
	column.add_child(wallet)
	_level = _counter(wallet, "", UIStyle.PAPER)
	_coins = _counter(wallet, "coin", Color("FFF1C9"))
	_stars = _counter(wallet, "star", LAVENDER)


func _counter(parent: HBoxContainer, icon: String, fill: Color) -> Label:
	var pill := PanelContainer.new()
	pill.add_theme_stylebox_override("panel", UIStyle.box(fill, 999, 8))
	parent.add_child(pill)
	pill.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	pill.add_child(row)
	if not icon.is_empty():
		row.add_child(UIStyle.picture(UIStyle.icon(icon), 28))
	var value := UIStyle.label("", 24)
	row.add_child(value)
	return value


func _build_tabs(parent: VBoxContainer) -> void:
	_tabs = HBoxContainer.new()
	_tabs.add_theme_constant_override("separation", 12)
	parent.add_child(_tabs)
	var group := ButtonGroup.new()
	_tabs.add_child(_tab("Food", Section.FOOD, group))
	_tabs.add_child(_tab("Outfits", Section.OUTFITS, group))
	_tabs.add_child(_tab("Coin packs", Section.COINS, group))


func _tab(text: String, section: Section, group: ButtonGroup) -> Button:
	var button := Button.new()
	button.text = text
	button.toggle_mode = true
	button.button_group = group
	button.custom_minimum_size.y = 60
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UIStyle.paper_button(button)
	button.add_theme_font_size_override("font_size", 27)
	button.add_theme_stylebox_override("pressed", UIStyle.box(UIStyle.PLUM, 999, 12))
	button.add_theme_color_override("font_pressed_color", UIStyle.PAPER)
	button.add_theme_color_override("font_hover_pressed_color", UIStyle.PAPER)
	_add_focus_ring(button)
	button.pressed.connect(_show_tab.bind(section))
	return button


func _show_tab(section: Section) -> void:
	if _plate >= 0 or _section == section:
		return
	_shop_pages[_section] = _page
	_clear_selection()
	_section = section
	if section != Section.COINS:
		_top_up_item = {}
	_page = int(_shop_pages.get(section, 0))
	_set_tab_selection()
	_update_heading()
	show_feedback("")
	Sfx.play("sfx-ui-tap")
	refresh()
	_stage.show_station(_section)
	_update_shop_controls()
	if section == Section.COINS:
		CoinStore.refresh()


func _return_to_top_up_item() -> void:
	if _section != Section.COINS or _top_up_item.is_empty():
		return
	var item_id := String(_top_up_item.id)
	_show_tab(_top_up_section)
	_selected = _products.find_custom(func(item: Dictionary) -> bool: return item.id == item_id)
	_paint_selection()
	if not _stage.moving:
		_stage.select_product(_selected)
		_refresh_inspection()


func _build_footer(parent: VBoxContainer) -> void:
	_footer_panel = PanelContainer.new()
	_footer_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(_footer_panel)
	_footer = VBoxContainer.new()
	_footer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_footer.add_theme_constant_override("separation", 8)
	_footer_panel.add_child(_footer)
	_build_inspection(_footer)
	_message = UIStyle.label("", 22, UIStyle.ALERT)
	_message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_footer.add_child(_message)
	_build_store_status(_footer)
	_store_back = Button.new()
	UIStyle.paper_button(_store_back)
	_add_focus_ring(_store_back)
	_store_back.custom_minimum_size.y = 56
	_store_back.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_store_back.add_theme_font_size_override("font_size", 23)
	_store_back.text = "Back to item"
	_store_back.pressed.connect(_return_to_top_up_item)
	_store_back.hide()
	_footer.add_child(_store_back)

	_navigation = HBoxContainer.new()
	_navigation.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_navigation.add_theme_constant_override("separation", 12)
	_footer.add_child(_navigation)
	_previous = _page_button("Previous", -1)
	_navigation.add_child(_previous)
	_page_label = UIStyle.label("", 26, UIStyle.PLUM)
	_page_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_page_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_page_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_navigation.add_child(_page_label)
	_next = _page_button("Next", 1)
	_navigation.add_child(_next)
	_take_off = Button.new()
	UIStyle.paper_button(_take_off)
	_take_off.text = "Take off outfit"
	_take_off.custom_minimum_size = Vector2(218, 58)
	_take_off.add_theme_font_size_override("font_size", 26)
	_take_off.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_add_focus_ring(_take_off)
	_take_off.pressed.connect(func() -> void:
		if not _stage.moving:
			Sfx.play("sfx-ui-tap")
			outfit_chosen.emit(""))
	_footer.add_child(_take_off)


func _page_button(text: String, direction: int) -> Button:
	var button := Button.new()
	UIStyle.paper_button(button)
	button.add_theme_font_size_override("font_size", 26)
	button.custom_minimum_size = Vector2(136, 58)
	button.text = text
	_add_focus_ring(button)
	button.pressed.connect(func() -> void:
		_clear_selection()
		_page += direction
		show_feedback("")
		Sfx.play("sfx-ui-tap")
		refresh())
	return button


func open(plate: int, initial_section: Section = Section.FOOD) -> void:
	var was_shopping := visible and _plate < 0
	_clear_selection()
	_top_up_item = {}
	_plate = plate
	_page = 0
	_shop_pages.clear()
	if plate >= 0:
		_snapshot.clear()
	_section = initial_section if plate < 0 else Section.FOOD
	_christmas_active = Catalog.christmas_active(Game.now())
	_update_heading()
	_set_tab_selection()
	show_feedback("")
	visible = true
	refresh()
	if plate < 0:
		_stage.show_station(_section, true)
	if plate < 0 and _section == Section.COINS:
		CoinStore.refresh()
	if was_shopping != (plate < 0):
		scene_active.emit(plate < 0)


func _set_tab_selection() -> void:
	_tabs.visible = _plate < 0
	for tab: Button in _tabs.get_children():
		tab.set_pressed_no_signal(tab.get_index() == _section)


func _update_heading() -> void:
	var shopping := _plate < 0
	var festive := shopping and _section != Section.COINS and _christmas_active
	_stage.visible = shopping
	_stage.dress_for_christmas(_christmas_active)
	_product_layer.visible = shopping and not _stage.moving
	_shop_space.visible = shopping
	_shelves.visible = not shopping
	var header_fill := Color(MINT, 0.95) if shopping else MINT
	var header_edge := CHRISTMAS_EDGE if festive else MINT_EDGE
	_header.add_theme_stylebox_override("panel", UIStyle.box(header_fill, 32, 18, header_edge, 2, true))
	var footer_style: StyleBox = StyleBoxEmpty.new()
	if shopping:
		footer_style = UIStyle.box(Color(UIStyle.PAPER, 0.95), 27, 10, UIStyle.EDGE, 2, true)
	_footer_panel.add_theme_stylebox_override("panel", footer_style)
	if not shopping:
		_title.text = "Serve a dish"
		_subtitle.text = "Choose food for the %s plate" % ("left" if _plate == 0 else "right")
	elif festive:
		_title.text = "Christmas Market"
		var selection := "Christmas outfits" if _section == Section.OUTFITS else "Christmas treats"
		_subtitle.text = "%s through %s" % [selection, Catalog.CHRISTMAS_END_LABEL]
	elif _section == Section.COINS:
		_title.text = "Coin packs"
		_update_coin_summary()
	elif _section == Section.OUTFITS:
		_title.text = "Outfit shop"
		_subtitle.text = "Choose an outfit for %s" % String(Game.sim.data.pet.name)
	else:
		_title.text = "Food shop"
		_subtitle.text = "Stock your pantry for later"


func _update_coin_summary() -> void:
	if _top_up_item.is_empty():
		_subtitle.text = "Use coins for food and outfits. Earn more through care and daily challenges."
		if Game.sim.store_grant(1) > 1:
			_subtitle.text = "First purchase bonus: your first pack pays double coins!"
		return
	var shortfall := int(_top_up_item.price) - Game.sim.coins()
	if shortfall > 0:
		_subtitle.text = "You’re %s short of buying %s. Earn coins through care and daily challenges." % [_coin_count(shortfall), _top_up_item.name]
	else:
		_subtitle.text = "You have enough coins for %s." % _top_up_item.name


func _coin_count(amount: int) -> String:
	return "%d %s" % [amount, "coin" if amount == 1 else "coins"]


func _build_inspection(parent: VBoxContainer) -> void:
	_inspection = HBoxContainer.new()
	_inspection.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_inspection.add_theme_constant_override("separation", 12)
	parent.add_child(_inspection)
	var copy := VBoxContainer.new()
	copy.mouse_filter = Control.MOUSE_FILTER_IGNORE
	copy.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	copy.add_theme_constant_override("separation", 3)
	_inspection.add_child(copy)
	_selection_name = UIStyle.label("", 28)
	_selection_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	copy.add_child(_selection_name)
	_selection_detail = UIStyle.label("", 20, UIStyle.MUTED)
	_selection_detail.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	copy.add_child(_selection_detail)

	_confirm = Button.new()
	_confirm.custom_minimum_size = Vector2(140, 62)
	_confirm.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_confirm.add_theme_font_size_override("font_size", 24)
	_add_focus_ring(_confirm)
	_confirm.pressed.connect(_confirm_selection)
	_inspection.add_child(_confirm)


func _build_store_status(parent: VBoxContainer) -> void:
	_store_line = HBoxContainer.new()
	_store_line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_store_line.add_theme_constant_override("separation", 10)
	parent.add_child(_store_line)
	_store_status = UIStyle.label("", 20, UIStyle.MUTED)
	_store_status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_store_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_store_status.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_store_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_store_line.add_child(_store_status)
	_retry = Button.new()
	UIStyle.paper_button(_retry)
	_add_focus_ring(_retry)
	_retry.custom_minimum_size = Vector2(138, 52)
	_retry.add_theme_font_size_override("font_size", 21)
	_retry.text = "Retry prices"
	_retry.pressed.connect(func() -> void:
		Sfx.play("sfx-ui-tap")
		CoinStore.refresh())
	_store_line.add_child(_retry)


func _set_navigation(pages: int) -> void:
	var moving := _plate < 0 and _stage.moving
	_page_label.text = "Page %d of %d" % [_page + 1, pages]
	_navigation.visible = pages > 1
	_previous.disabled = moving or _page == 0
	_next.disabled = moving or _page + 1 == pages


func _update_footer_visibility() -> void:
	_footer_panel.visible = _inspection.visible or _message.visible or _store_line.visible or _store_back.visible or _navigation.visible or _take_off.visible


func show_feedback(text: String, failed: bool = false) -> void:
	_message.text = text
	_message.visible = not text.is_empty()
	_message.add_theme_color_override("font_color", UIStyle.ALERT if failed else UIStyle.FOREST)
	_update_footer_visibility()


func react_mascot(clip: String) -> void:
	if visible and _plate < 0:
		_stage.react_mascot(clip)


func refresh() -> void:
	var sim: PetSim = Game.sim
	var coins := sim.coins()
	var stars := sim.stars()
	_level.text = "Level %d" % sim.level()
	_coins.text = str(coins)
	_coins.accessibility_name = "%d coins" % coins
	_stars.text = str(stars)
	_stars.accessibility_name = "%d stars" % stars
	if _plate < 0:
		_refresh_shop()
		return
	var inventory := Catalog.shop_inventory(Catalog.FOODS, sim.level(), sim.data.pantry, Game.now())
	var products: Array = inventory.items.filter(func(item: Dictionary) -> bool: return int(item.level) <= sim.level())
	var pages := maxi(1, ceili(float(products.size()) / PAGE_SIZE))
	_page = clampi(_page, 0, pages - 1)
	var first := _page * PAGE_SIZE
	var last := mini(first + PAGE_SIZE, products.size())
	var state: Array = [_section, _page, _plate, sim.level(), coins, stars]
	for i in range(first, last):
		var id := String(products[i].id)
		state.append(id)
		state.append(sim.stock(id))
	if state == _snapshot:
		return
	_snapshot = state
	_set_navigation(pages)
	_inspection.hide()
	_store_line.hide()
	_store_back.hide()
	_take_off.hide()
	_update_footer_visibility()
	var focused := get_viewport().gui_get_focus_owner()
	var focused_index := focused.get_index() if focused and focused.get_parent() == _grid else -1
	for child in _grid.get_children():
		_grid.remove_child(child)
		child.queue_free()
	for i in range(first, last):
		var tint: Color = STAGES[i % STAGES.size()]
		_grid.add_child(_food_card(products[i], tint))
	if focused_index >= 0 and focused_index < _grid.get_child_count():
		var item_button := _grid.get_child(focused_index) as Button
		if not item_button.disabled:
			item_button.grab_focus()


func _refresh_shop() -> void:
	var sim: PetSim = Game.sim
	var now := Game.now()
	var active := Catalog.christmas_active(now)
	if active != _christmas_active:
		_christmas_active = active
		_update_heading()
	var inventory: Array
	match _section:
		Section.FOOD:
			inventory = _shop_inventory(Catalog.FOODS, now)
		Section.OUTFITS:
			inventory = _shop_inventory(Catalog.OUTFITS, now, sim.data.wardrobe.owned)
		Section.COINS:
			_update_coin_summary()
			inventory = CoinStore.offers()
	var pages := maxi(1, ceili(float(inventory.size()) / PAGE_SIZE))
	_page = clampi(_page, 0, pages - 1)
	var products := inventory.slice(_page * PAGE_SIZE, (_page + 1) * PAGE_SIZE)
	if _selected >= 0 and (_selected >= products.size() or products[_selected].id != _products[_selected].id):
		_clear_selection()
	_products = products
	_stage.set_mascot_outfit(sim.equipped_outfit())
	_stage.set_products(_section, _products)
	if _selected >= 0:
		_stage.select_product(_selected)

	var state: Array = [_section, _page, sim.level(), sim.coins(), sim.stars(), sim.equipped_outfit()]
	for item: Dictionary in _products:
		var id := String(item.id)
		state.append(id)
		match _section:
			Section.FOOD:
				state.append(sim.stock(id))
			Section.OUTFITS:
				state.append(sim.owns_outfit(id))
			Section.COINS:
				state.append(item.price)
	if _section == Section.COINS:
		state.append_array([CoinStore.available, CoinStore.loading, CoinStore.busy, sim.store_grant(1)])
	if state != _shop_snapshot:
		_shop_snapshot = state
		_rebuild_targets()
	_set_navigation(pages)
	_update_shop_controls()


func _shop_inventory(catalog: Array, now: float, owned: Dictionary = {}) -> Array:
	var stock := Catalog.shop_inventory(catalog, Game.sim.level(), owned, now)
	if not _christmas_active:
		_subtitle.text = "%d unlocked · Next at level %d" % [stock.unlocked, stock.next_level] if stock.next_level > 0 else "All %d unlocked" % stock.unlocked
	return stock.items


func _update_shop_controls() -> void:
	var moving := _stage.moving
	_product_layer.visible = _plate < 0 and visible and not moving
	if moving:
		_previous.disabled = true
		_next.disabled = true
	_refresh_inspection()
	_refresh_store_status()
	_position_targets.call_deferred()


func _on_stage_arrived() -> void:
	if visible and _plate < 0:
		_refresh_shop.call_deferred()


func _on_store_changed() -> void:
	if visible and _plate < 0 and _section == Section.COINS:
		_refresh_shop()


func _refresh_store_status() -> void:
	_store_line.visible = false
	_store_back.visible = _section == Section.COINS and not _top_up_item.is_empty()
	if _section != Section.COINS:
		_update_footer_visibility()
		return
	if _store_back.visible:
		_store_back.accessibility_name = "Back to %s" % _top_up_item.name
	var missing_price := _products.any(func(item: Dictionary) -> bool: return String(item.price).is_empty())
	var status := CoinStore.message
	if not CoinStore.available:
		status = "Coin purchases are unavailable in this build." if OS.has_feature("ios") else "Coin packs are available on iPhone and iPad."
	elif CoinStore.loading:
		status = "Loading prices…"
	elif CoinStore.busy and status.is_empty():
		status = "Waiting for purchase confirmation…"
	elif missing_price and status.is_empty():
		status = "Some prices couldn’t load."
	_retry.visible = CoinStore.available and missing_price and not CoinStore.loading and not CoinStore.busy
	_store_status.text = status
	_store_line.visible = not status.is_empty() or _retry.visible
	_update_footer_visibility()


func _rebuild_targets() -> void:
	var focused := get_viewport().gui_get_focus_owner()
	var focused_index := _targets.find(focused) if focused else -1
	for button: Button in _targets:
		_product_layer.remove_child(button)
		button.queue_free()
	_targets.clear()
	for i in _products.size():
		var state := _describe_product(_products[i])
		var button := Button.new()
		for style: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
			button.add_theme_stylebox_override(style, StyleBoxEmpty.new())
		_add_focus_ring(button, 24)
		button.tooltip_text = "%s · %s" % [state.name, state.tag]
		button.accessibility_name = state.name
		button.accessibility_description = state.detail
		button.pressed.connect(_inspect.bind(i))
		_product_layer.add_child(button)
		button.add_child(_product_tag(state, bool(_products[i].get("christmas", false))))
		_targets.append(button)
	_paint_selection()
	if focused_index >= 0 and focused_index < _targets.size() and not _stage.moving:
		_targets[focused_index].grab_focus()


func _product_tag(state: Dictionary, christmas: bool) -> PanelContainer:
	var tag := PanelContainer.new()
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation", 0)
	tag.add_child(column)
	var title := UIStyle.label(state.name, 21)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	if christmas:
		title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		title.max_lines_visible = 2
		title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		title.add_theme_constant_override("line_spacing", 0)
		title.custom_minimum_size.y = ceilf(UIStyle.font().get_height(21) * 2.0)
	column.add_child(title)
	var price := HBoxContainer.new()
	price.alignment = BoxContainer.ALIGNMENT_CENTER
	price.mouse_filter = Control.MOUSE_FILTER_IGNORE
	price.add_theme_constant_override("separation", 5)
	column.add_child(price)
	if not String(state.icon).is_empty():
		price.add_child(UIStyle.picture(UIStyle.icon(state.icon), 20))
	var ink := UIStyle.FOREST if state.allowed else UIStyle.MUTED
	if state.get("top_up", false):
		ink = UIStyle.ALERT
	price.add_child(UIStyle.label(state.tag, 19, ink))
	return tag


func _paint_selection() -> void:
	for i in _targets.size():
		var tag := _targets[i].get_child(0) as PanelContainer
		var picked := i == _selected
		var paper := UIStyle.PAPER
		var edge := UIStyle.EDGE
		if _products[i].get("christmas", false):
			paper = CHRISTMAS_PAPER
			edge = CHRISTMAS_EDGE
		var fill := Color(MINT, 0.98) if picked else Color(paper, 0.94)
		tag.add_theme_stylebox_override("panel", UIStyle.box(fill, 18, 7, UIStyle.FOREST if picked else edge, 3 if picked else 2, true))


func _position_targets() -> void:
	if not visible or _plate >= 0 or _stage.moving or size.x < 100.0:
		return
	var standard_width := clampf(size.x * 0.235, 124.0, 206.0)
	var reach := clampf(size.x * 0.16, 74.0, 124.0)
	var previous_row_end := -INF
	var row_end := -INF
	for i in _targets.size():
		if i % PRODUCT_COLUMNS == 0:
			previous_row_end = row_end
			row_end = -INF
		var button := _targets[i]
		var model := _stage.product_point(i)
		var plate_point := _stage.product_label_point(i)
		button.visible = model.x >= 0.0 and plate_point.x >= 0.0
		if not button.visible:
			continue
		var tag := button.get_child(0) as PanelContainer
		var tag_minimum := tag.get_combined_minimum_size()
		var width := maxf(standard_width, tag_minimum.x)
		var target_x := clampf(model.x - width * 0.5, 8.0, size.x - width - 8.0)
		var target_y := minf(model.y - reach, plate_point.y)
		# On shorter screens, the next row's touch padding can cover the labels above it.
		target_y = maxf(target_y, minf(previous_row_end + 4.0, model.y - 1.0))
		var tag_y := plate_point.y - target_y
		button.position = Vector2(target_x, target_y)
		button.size = Vector2(width, tag_y + tag_minimum.y + 2.0)
		tag.position = Vector2(0.0, tag_y)
		tag.size = Vector2(width, tag_minimum.y)
		row_end = maxf(row_end, target_y + button.size.y)


func _describe_product(product: Dictionary) -> Dictionary:
	if _section == Section.COINS:
		var price := String(product.price)
		var listed := int(product.coins)
		var pack_coins := Game.sim.store_grant(listed)
		var available := CoinStore.available and not CoinStore.loading and not CoinStore.busy and not price.is_empty()
		var tag := price
		var detail := _coin_pack_detail(pack_coins)
		if price.is_empty():
			tag = "Loading…" if CoinStore.loading else "Unavailable"
			detail = "Loading prices…" if CoinStore.loading else "Price unavailable"
		return {
			"name": _coin_count(pack_coins) if pack_coins == listed else "%s (×2)" % _coin_count(pack_coins), "tag": tag, "icon": "coin",
			"detail": detail,
			"action": "Buy %s" % price if not price.is_empty() else "Unavailable",
			"allowed": available,
		}

	var sim: PetSim = Game.sim
	var id := String(product.id)
	var outfits := _section == Section.OUTFITS
	var owned := outfits and sim.owns_outfit(id)
	var currency := String(product.currency)
	var cost := int(product.price)
	var balance := sim.coins() if currency == "coins" else sim.stars()
	var stock := 0 if outfits else sim.stock(id)
	var details := String(product.kind) if outfits else "Food +%d" % int(product.fill)
	if not outfits:
		if int(product.fun) > 0:
			details += " · Fun +%d" % int(product.fun)
		details += " · %d in stock" % stock
	if product.get("christmas", false):
		details = "Christmas · %s" % details
	var state := {
		"name": String(product.name), "tag": str(cost),
		"icon": "coin" if currency == "coins" else "star", "detail": details,
		"action": "Buy", "allowed": true,
	}
	if not owned and sim.level() < int(product.level):
		state.tag = "Level %d" % int(product.level)
		state.icon = "lock"
		state.detail = "Unlocks at level %d" % int(product.level)
		if outfits:
			state.detail = "%s · %s" % [details, state.detail]
		state.action = "Locked"
		state.allowed = false
	elif owned:
		var wearing := sim.equipped_outfit() == id
		state.tag = "Wearing" if wearing else "Owned"
		state.icon = ""
		state.detail = "%s · %s" % [details, "Currently wearing" if wearing else "In your wardrobe"]
		state.action = "Remove" if wearing else "Wear"
	elif stock >= PetSim.MAX_STOCK:
		state.tag = "Stock full"
		state.icon = ""
		state.detail = "Your pantry holds %d of this dish" % stock
		state.action = "Stock full"
		state.allowed = false
	elif balance < cost:
		var more := cost - balance
		var units := currency.trim_suffix("s") if more == 1 else currency
		state.detail = "%s · Need %d more %s" % [details, more, units]
		state.allowed = currency == "coins"
		if state.allowed:
			state.action = "View packs"
			state.top_up = true
	else:
		var units := currency.trim_suffix("s") if cost == 1 else currency
		state.detail = "%s · %d %s" % [details, cost, units]
	return state


func _coin_pack_detail(pack_coins: int) -> String:
	var total := Game.sim.coins() + pack_coins
	if _top_up_item.is_empty():
		return "Your wallet would hold %s. Confirm in the App Store." % _coin_count(total)
	var remainder := total - int(_top_up_item.price)
	if remainder < 0:
		return "You’d still be %s short of buying %s." % [_coin_count(-remainder), _top_up_item.name]
	return "Buying %s afterward would leave %s in your wallet." % [_top_up_item.name, _coin_count(remainder)]


func _inspect(index: int) -> void:
	if _plate >= 0 or _stage.moving or index >= _products.size():
		return
	_selected = index
	_stage.select_product(index)
	show_feedback("")
	Sfx.play("sfx-ui-tap")
	_paint_selection()
	_refresh_inspection()


func _clear_selection() -> void:
	_selected = -1
	if _stage.visible:
		_stage.select_product(-1)
	_paint_selection()
	_inspection.hide()


func _refresh_inspection() -> void:
	var ready := _plate < 0 and not _stage.moving
	_inspection.visible = ready and _selected >= 0 and _selected < _products.size()
	if _inspection.visible:
		var state := _describe_product(_products[_selected])
		_selection_name.text = state.name
		_selection_detail.text = state.detail
		_confirm.text = state.action
		_confirm.accessibility_name = "View coin packs for %s" % state.name if state.get("top_up", false) else "%s %s" % [state.action, state.name]
		_confirm.disabled = not state.allowed
	_take_off.visible = ready and _section == Section.OUTFITS and _selected < 0 and not Game.sim.equipped_outfit().is_empty()
	_update_footer_visibility()


func _confirm_selection() -> void:
	if _plate >= 0 or _stage.moving or _selected < 0 or _selected >= _products.size():
		return
	var item: Dictionary = _products[_selected]
	var state := _describe_product(item)
	if not state.allowed:
		return
	if state.get("top_up", false):
		_top_up_item = item
		_top_up_section = _section
		_show_tab(Section.COINS)
		return
	show_feedback("")
	Sfx.play("sfx-ui-tap")
	var id := String(item.id)
	match _section:
		Section.FOOD:
			chosen.emit(id, -1)
		Section.OUTFITS:
			outfit_chosen.emit("" if Game.sim.equipped_outfit() == id else id)
		Section.COINS:
			CoinStore.purchase(id)


func _on_game_changed() -> void:
	if visible:
		refresh.call_deferred()


func close() -> void:
	var was_shopping := visible and _plate < 0
	_clear_selection()
	_top_up_item = {}
	_swiping = false
	visible = false
	_stage.hide()
	_product_layer.hide()
	if was_shopping:
		scene_active.emit(false)


func _unhandled_key_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func _gui_input(event: InputEvent) -> void:
	if _plate >= 0:
		return
	var pointer := event as InputEventMouseButton
	if not pointer or pointer.button_index != MOUSE_BUTTON_LEFT:
		return
	if pointer.pressed:
		_swiping = true
		_swipe_origin = pointer.position
	elif _swiping:
		_swiping = false
		var travel := pointer.position - _swipe_origin
		if absf(travel.x) > 84.0 and absf(travel.x) > 1.5 * absf(travel.y):
			var direction := 1 if travel.x < 0.0 else -1
			_show_tab(clampi(_section + direction, Section.FOOD, Section.COINS) as Section)
		elif travel.length() < 36.0 and pointer.position.distance_to(_stage.mascot_point()) < size.x * 0.13:
			react_mascot("giggle")
	accept_event()


func _card_height() -> float:
	return clampf((size.y - 560.0) * 0.47, 330.0, 430.0)


func _add_focus_ring(button: Button, radius: int = 999) -> void:
	var focus := UIStyle.box(UIStyle.PAPER, radius, 0, UIStyle.PLUM, 4)
	focus.draw_center = false
	button.add_theme_stylebox_override("focus", focus)


func _product_button(name_text: String, disabled: bool) -> Button:
	var button := Button.new()
	UIStyle.paper_button(button, 28)
	button.custom_minimum_size = Vector2(0, _card_height())
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.size_flags_vertical = Control.SIZE_EXPAND_FILL
	button.disabled = disabled
	button.accessibility_name = name_text
	_add_focus_ring(button, 28)
	return button


func _product_column(button: Button) -> VBoxContainer:
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation", 8)
	button.add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 8
	column.offset_right = -8
	column.offset_top = 8
	column.offset_bottom = -8
	return column


func _product_title(name_text: String) -> Label:
	var title := UIStyle.label(name_text, 25)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.custom_minimum_size.y = 56
	return title


func _food_card(item: Dictionary, tint: Color) -> Button:
	var sim: PetSim = Game.sim
	var id := String(item.id)
	var name_text := String(item.name)
	var locked := sim.level() < int(item.level)
	var owned := sim.stock(id)
	var currency := String(item.currency)
	var shortfall := int(item.price) - int(sim.data.wallet[currency])
	var serves_free := owned > 0 or sim.can_serve_free_food(id)
	var affordable := serves_free or shortfall <= 0

	var button := _product_button(name_text, locked)
	button.pressed.connect(_choose_food.bind(id, shortfall if not affordable else 0, currency))
	var column := _product_column(button)
	column.add_child(_artwork(Catalog.food_icon(id), tint, locked, owned))
	column.add_child(_product_title(name_text))
	var effect := "Food +%d" % int(item.fill)
	if float(item.fun) > 0.0:
		effect += "  Fun +%d" % int(item.fun)
	var detail := UIStyle.label(effect, 18, UIStyle.MUTED)
	detail.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(detail)
	var amount := str(int(item.price))
	var icon := "coin" if currency == "coins" else "star"
	var stripe := Color("FFE9B2") if currency == "coins" else LAVENDER
	var text_color := UIStyle.INK
	if locked:
		amount = "Level %d" % int(item.level)
		icon = "lock"
		stripe = LAVENDER
		text_color = UIStyle.MUTED
	elif serves_free:
		amount = "Serve free"
		icon = ""
		stripe = MINT
		text_color = UIStyle.FOREST
	elif not affordable:
		stripe = Color("FADED7")
		text_color = UIStyle.ALERT
	column.add_child(_price_strip(amount, icon, stripe, text_color))

	var price_text := "%d %s" % [int(item.price), currency] if icon in ["coin", "star"] else amount
	button.tooltip_text = "%s · %s" % [name_text, price_text]
	button.accessibility_description = "%s. %d in stock. %s." % [effect, owned, price_text]
	return button


func _artwork(texture: Texture2D, tint: Color, locked: bool, owned: int = 0) -> Panel:
	var art := Panel.new()
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	art.size_flags_vertical = Control.SIZE_EXPAND_FILL
	art.custom_minimum_size.y = 145
	var fill := tint.lerp(UIStyle.EDGE, 0.32) if locked else tint
	art.add_theme_stylebox_override("panel", UIStyle.box(fill, 23, 0))

	var glow := UIStyle.picture(_art_light, 0)
	glow.stretch_mode = TextureRect.STRETCH_SCALE
	art.add_child(glow)
	glow.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	glow.offset_left = 5
	glow.offset_right = -5
	glow.offset_top = 5
	glow.offset_bottom = -5
	var picture := UIStyle.picture(texture, 0)
	if locked:
		picture.modulate.a = 0.56
	art.add_child(picture)
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	picture.offset_left = 8
	picture.offset_right = -8
	picture.offset_top = 6
	picture.offset_bottom = -6

	if owned > 0:
		var stock := PanelContainer.new()
		stock.mouse_filter = Control.MOUSE_FILTER_IGNORE
		stock.add_theme_stylebox_override("panel", UIStyle.box(UIStyle.PAPER, 999, 6))
		art.add_child(stock)
		stock.add_child(UIStyle.label("%d in stock" % owned, 18, UIStyle.FOREST))
		stock.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		stock.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		stock.offset_left = -8
		stock.offset_right = -8
		stock.offset_top = 8
	return art


func _price_strip(text: String, icon: String, fill: Color, ink: Color) -> PanelContainer:
	var strip := PanelContainer.new()
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.custom_minimum_size.y = 58
	strip.add_theme_stylebox_override("panel", UIStyle.box(fill, 18, 6))
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	strip.add_child(row)
	if not icon.is_empty():
		row.add_child(UIStyle.picture(UIStyle.icon(icon), 28))
	row.add_child(UIStyle.label(text, 25, ink))
	return strip


func _choose_food(id: String, shortfall: int, currency: String) -> void:
	if _show_shortfall(shortfall, currency):
		return
	show_feedback("")
	close()
	chosen.emit(id, _plate)


func _show_shortfall(shortfall: int, currency: String) -> bool:
	if shortfall <= 0:
		return false
	Sfx.play("sfx-ui-deny")
	var units := currency.trim_suffix("s") if shortfall == 1 else currency
	show_feedback("You need %d more %s" % [shortfall, units], true)
	return true
