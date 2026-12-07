class_name UIStyle
extends RefCounted
## The Playroom palette and the interface styles (art bible, sections 5.1 and 11): paper cards over
## the world, plum for selection, forest for the main action, rounded type.

const CREAM := Color("FFF7E7")
const PAPER := Color("FFFDF6")
const EDGE := Color("EEDFCB")
const INK := Color("392640")
const MUTED := Color("725D6B")
const PLUM := Color("61406F")
const FOREST := Color("347057")
const GOLD := Color("FFCF76")
const CORAL := Color("F8957F")
const ALERT := Color("C2414F")
const NEED_COLORS := {
	"fun": Color("E88A80"), "food": Color("D9A86C"), "clean": Color("4E9C9E"), "energy": Color("8C7BC8"),
}

static var _font: Font
static var _theme: Theme


static func font() -> Font:
	if _font == null:
		var system := SystemFont.new()
		system.font_names = PackedStringArray(["SF Pro Rounded", "SF Compact Rounded", "Arial Rounded MT Bold", "Nunito", "Helvetica Neue"])
		system.font_weight = 700
		_font = system
	return _font


static func icon(id: String) -> Texture2D:
	return load("res://assets/icons/%s.svg" % id)


static func box(color: Color, radius: int = 28, pad: int = 16, border: Color = EDGE, border_width: int = 0, shadow: bool = false) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	style.corner_detail = 12
	style.set_content_margin_all(pad)
	if border_width > 0:
		style.border_color = border
		style.set_border_width_all(border_width)
	if shadow:
		style.shadow_color = Color(PLUM, 0.16)
		style.shadow_size = 14
		style.shadow_offset = Vector2(0, 6)
	return style


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 28
	t.set_color("font_color", "Label", INK)
	t.set_stylebox("panel", "PanelContainer", box(PAPER, 36, 20, EDGE, 3, true))
	_button_colors(t, "Button", FOREST, CREAM)
	t.set_constant("h_separation", "Button", 12)
	t.set_constant("icon_max_width", "Button", 52)
	t.set_stylebox("background", "ProgressBar", box(EDGE, 999, 0))
	t.set_stylebox("fill", "ProgressBar", box(FOREST, 999, 0))
	_theme = t
	return t


static func _button_colors(t: Theme, type: String, color: Color, text: Color) -> void:
	t.set_stylebox("normal", type, box(color, 999, 22))
	t.set_stylebox("hover", type, box(color.lightened(0.08), 999, 22))
	t.set_stylebox("pressed", type, box(color.darkened(0.15), 999, 22))
	t.set_stylebox("disabled", type, box(Color(color, 0.45), 999, 22))
	t.set_stylebox("focus", type, StyleBoxEmpty.new())
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(state, type, text)
	t.set_color("font_disabled_color", type, Color(text, 0.7))


## A paper button, for secondary actions.
static func paper_button(button: Button, radius: int = 999) -> void:
	_style_button(button, PAPER, INK, radius, EDGE, 3)


## A round button floating over the world: a filled circle with a ring and a soft shadow.
static func round_button(button: Button, color: Color, ring: Color = EDGE, ring_width: int = 3) -> void:
	button.add_theme_stylebox_override("normal", box(color, 999, 10, ring, ring_width, true))
	button.add_theme_stylebox_override("hover", box(color.lightened(0.06), 999, 10, ring, ring_width, true))
	button.add_theme_stylebox_override("pressed", box(color.darkened(0.12), 999, 10, ring, ring_width))
	button.add_theme_stylebox_override("disabled", box(Color(color, 0.5), 999, 10, Color(ring, 0.5), ring_width))
	button.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	button.focus_mode = Control.FOCUS_NONE
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER


## A button that only shows its content, for tabs and need meters.
static func flat_button(button: Button, selected: bool = false) -> void:
	if selected:
		_style_button(button, PLUM, CREAM, 30)
	else:
		_style_button(button, Color(PAPER, 0.0), INK, 30)


static func _style_button(button: Button, color: Color, text: Color, radius: int, border: Color = EDGE, border_width: int = 0) -> void:
	button.add_theme_stylebox_override("normal", box(color, radius, 14, border, border_width))
	button.add_theme_stylebox_override("hover", box(color.lerp(EDGE, 0.25) if color.a > 0.0 else Color(EDGE, 0.35), radius, 14, border, border_width))
	button.add_theme_stylebox_override("pressed", box(color.darkened(0.1) if color.a > 0.0 else Color(EDGE, 0.6), radius, 14, border, border_width))
	button.add_theme_stylebox_override("disabled", box(Color(color, color.a * 0.5), radius, 14, border, border_width))
	button.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		button.add_theme_color_override(state, text)
	button.add_theme_color_override("font_disabled_color", Color(text, 0.45))


static func label(text: String, size: int = 28, color: Color = INK) -> Label:
	var item := Label.new()
	item.text = text
	item.add_theme_font_size_override("font_size", size)
	item.add_theme_color_override("font_color", color)
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return item


static func picture(texture: Texture2D, size: float) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = texture
	rect.custom_minimum_size = Vector2(size, size)
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return rect


static func bar(color: Color, height: float = 12.0) -> ProgressBar:
	var progress := ProgressBar.new()
	progress.show_percentage = false
	progress.custom_minimum_size = Vector2(0, height)
	progress.max_value = 100.0
	progress.mouse_filter = Control.MOUSE_FILTER_IGNORE
	progress.add_theme_stylebox_override("fill", box(color, 999, 0))
	return progress
