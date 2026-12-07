class_name CoinPacks
extends ScrollContainer

var _buttons: Dictionary[String, Button] = {}
var _status: Label
var _retry: Button


func _ready() -> void:
	hide()
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	follow_focus = true

	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_theme_constant_override("separation", 18)
	add_child(column)
	for offer: Dictionary in CoinStore.offers():
		_add_pack(column, String(offer.id), int(offer.coins))

	_status = UIStyle.label("", 24, UIStyle.MUTED)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_status)
	_retry = Button.new()
	UIStyle.paper_button(_retry)
	_add_focus_ring(_retry)
	_retry.text = "Retry prices"
	_retry.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_retry.custom_minimum_size.y = 74
	_retry.pressed.connect(func() -> void:
		Sfx.play("sfx-ui-tap")
		CoinStore.refresh())
	column.add_child(_retry)

	CoinStore.changed.connect(_refresh)
	visibility_changed.connect(_on_visibility_changed)


func _add_pack(parent: VBoxContainer, product_id: String, coins: int) -> void:
	var card := PanelContainer.new()
	card.custom_minimum_size.y = 114
	card.add_theme_stylebox_override("panel", UIStyle.box(UIStyle.PAPER, 30, 18, UIStyle.EDGE, 2))
	parent.add_child(card)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	card.add_child(row)
	var badge := PanelContainer.new()
	badge.add_theme_stylebox_override("panel", UIStyle.box(Color("FFF1C9"), 999, 11))
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	badge.add_child(UIStyle.picture(UIStyle.icon("coin"), 46))
	row.add_child(badge)
	var name_label := UIStyle.label("%d coins" % coins, 36)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(name_label)
	var price := Button.new()
	price.custom_minimum_size = Vector2(154, 76)
	price.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	price.add_theme_font_size_override("font_size", 26)
	_add_focus_ring(price)
	price.pressed.connect(func() -> void:
		Sfx.play("sfx-ui-tap")
		CoinStore.purchase(product_id))
	row.add_child(price)
	_buttons[product_id] = price


func _refresh() -> void:
	if not is_visible_in_tree():
		return
	var missing_price := false
	for offer: Dictionary in CoinStore.offers():
		var button := _buttons[String(offer.id)]
		var price := String(offer.price)
		missing_price = missing_price or price.is_empty()
		button.disabled = not CoinStore.available or CoinStore.loading or CoinStore.busy or price.is_empty()
		if price.is_empty():
			button.text = "…" if CoinStore.loading else "—"
			button.accessibility_name = "Price unavailable for %d coins" % int(offer.coins)
		else:
			button.text = price
			button.accessibility_name = "Buy %d coins for %s" % [int(offer.coins), price]
	_status.text = _status_text(missing_price)
	_status.visible = not _status.text.is_empty()
	_retry.visible = CoinStore.available and missing_price and not CoinStore.loading and not CoinStore.busy


func _status_text(missing_price: bool) -> String:
	if not CoinStore.available:
		return "Coin purchases are unavailable in this build." if OS.has_feature("ios") else "Coin packs are available on iPhone and iPad."
	if CoinStore.loading:
		return "Loading prices…"
	if not CoinStore.message.is_empty():
		return CoinStore.message
	if CoinStore.busy:
		return "Opening checkout…"
	if missing_price:
		return "Some prices couldn’t load."
	return ""


func _on_visibility_changed() -> void:
	if is_visible_in_tree():
		_refresh()
		CoinStore.refresh()


func _add_focus_ring(button: Button) -> void:
	var focus := UIStyle.box(UIStyle.PAPER, 999, 0, UIStyle.PLUM, 4)
	focus.draw_center = false
	button.add_theme_stylebox_override("focus", focus)
