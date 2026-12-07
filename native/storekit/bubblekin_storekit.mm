#import "BubblekinStoreKit-Swift.h"

#include "core/config/engine.h"
#include "core/object/class_db.h"
#include "core/variant/variant.h"

namespace {

String from_ns_string(NSString *value) {
	return String::utf8(value.UTF8String);
}

NSString *to_ns_string(const String &value) {
	return [NSString stringWithUTF8String:value.utf8().get_data()];
}

class BubblekinStoreKit : public Object {
	GDCLASS(BubblekinStoreKit, Object);

	BubblekinStoreKitService *service = nil;

protected:
	static void _bind_methods() {
		ClassDB::bind_method(D_METHOD("start", "product_ids"), &BubblekinStoreKit::start);
		ClassDB::bind_method(D_METHOD("request_products"), &BubblekinStoreKit::request_products);
		ClassDB::bind_method(D_METHOD("purchase", "product_id"), &BubblekinStoreKit::purchase);
		ClassDB::bind_method(D_METHOD("finish_transaction", "transaction_id"), &BubblekinStoreKit::finish_transaction);

		ADD_SIGNAL(MethodInfo("products_loaded", PropertyInfo(Variant::DICTIONARY, "prices")));
		ADD_SIGNAL(MethodInfo("products_failed"));
		ADD_SIGNAL(MethodInfo("purchase_state", PropertyInfo(Variant::STRING, "product_id"), PropertyInfo(Variant::STRING, "state")));
		ADD_SIGNAL(MethodInfo("transaction_ready", PropertyInfo(Variant::STRING, "transaction_id"), PropertyInfo(Variant::STRING, "product_id"), PropertyInfo(Variant::INT, "quantity")));
	}

public:
	~BubblekinStoreKit() override {
		[service stop];
	}

	// Godot's iOS game loop calls these methods on the main thread. The Swift callbacks
	// run on MainActor and defer signals so Godot receives them in the game loop.
	void start(const PackedStringArray &product_ids) {
		if (service != nil) {
			return;
		}
		NSMutableArray<NSString *> *ids = [NSMutableArray arrayWithCapacity:product_ids.size()];
		for (const String &product_id : product_ids) {
			[ids addObject:to_ns_string(product_id)];
		}

		const ObjectID instance_id = get_instance_id();
		service = [[BubblekinStoreKitService alloc]
				initWithProductIDs:ids
				productsLoaded:^(NSDictionary<NSString *, NSString *> *prices) {
					Object *plugin = ObjectDB::get_instance(instance_id);
					if (plugin == nullptr) {
						return;
					}
					if (prices == nil) {
						plugin->call_deferred(SNAME("emit_signal"), SNAME("products_failed"));
						return;
					}
					Dictionary localized_prices;
					for (NSString *product_id in prices) {
						localized_prices[from_ns_string(product_id)] = from_ns_string(prices[product_id]);
					}
					plugin->call_deferred(SNAME("emit_signal"), SNAME("products_loaded"), localized_prices);
				}
				purchaseState:^(NSString *product_id, NSString *state) {
					if (Object *plugin = ObjectDB::get_instance(instance_id)) {
						plugin->call_deferred(SNAME("emit_signal"), SNAME("purchase_state"), from_ns_string(product_id), from_ns_string(state));
					}
				}
				transactionReady:^(NSString *transaction_id, NSString *product_id, NSInteger quantity) {
					if (Object *plugin = ObjectDB::get_instance(instance_id)) {
						plugin->call_deferred(SNAME("emit_signal"), SNAME("transaction_ready"), from_ns_string(transaction_id), from_ns_string(product_id), int64_t(quantity));
					}
				}];
		[service start];
	}

	void request_products() {
		[service requestProducts];
	}

	void purchase(const String &product_id) {
		[service purchaseProduct:to_ns_string(product_id)];
	}

	void finish_transaction(const String &transaction_id) {
		[service finishTransaction:to_ns_string(transaction_id)];
	}
};

BubblekinStoreKit *storekit = nullptr;

} // namespace

void init_bubblekin_storekit() {
	ClassDB::register_class<BubblekinStoreKit>();
	storekit = memnew(BubblekinStoreKit);
	Engine::get_singleton()->add_singleton(Engine::Singleton("BubblekinStoreKit", storekit));
}

void deinit_bubblekin_storekit() {
	Engine::get_singleton()->remove_singleton("BubblekinStoreKit");
	memdelete(storekit);
	storekit = nullptr;
}
