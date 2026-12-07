class_name ReduceMotion
## The player's Reduce Motion setting. Godot reads it on macOS and Windows only; on iOS the
## BubblekinAccessibility plugin asks UIKit.

const PLUGIN := "BubblekinAccessibility"


static func enabled() -> bool:
	if Engine.has_singleton(PLUGIN):
		return Engine.get_singleton(PLUGIN).call("reduce_motion")
	return DisplayServer.accessibility_should_reduce_animation() == 1
