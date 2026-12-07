#import <UIKit/UIKit.h>

#include "core/config/engine.h"
#include "core/object/class_db.h"

namespace {

// Godot reads the system's Reduce Motion setting on macOS and Windows only, so on iOS the game
// asks UIKit through this singleton.
class BubblekinAccessibility : public Object {
	GDCLASS(BubblekinAccessibility, Object);

protected:
	static void _bind_methods() {
		ClassDB::bind_method(D_METHOD("reduce_motion"), &BubblekinAccessibility::reduce_motion);
	}

public:
	bool reduce_motion() const {
		return UIAccessibilityIsReduceMotionEnabled();
	}
};

BubblekinAccessibility *accessibility = nullptr;

} // namespace

void init_bubblekin_accessibility() {
	ClassDB::register_class<BubblekinAccessibility>();
	accessibility = memnew(BubblekinAccessibility);
	Engine::get_singleton()->add_singleton(Engine::Singleton("BubblekinAccessibility", accessibility));
}

void deinit_bubblekin_accessibility() {
	Engine::get_singleton()->remove_singleton("BubblekinAccessibility");
	memdelete(accessibility);
	accessibility = nullptr;
}
