extends Node
## The native store supplies prices and verified transactions. Game owns the wallet and saves it.

signal changed

const STORE_SINGLETON := "BubblekinStoreKit"
const PACKS := {
	"com.tamagotchi.stars_micro_50": 100,
	"com.tamagotchi.stars_starter_200": 350,
	"com.tamagotchi.pacotebasico_500": 900,
}
const LEGACY_PACKS := {
	"com.alexandrejunior.bubblekin.coins.100": 100,
	"com.alexandrejunior.bubblekin.coins.350": 350,
	"com.alexandrejunior.bubblekin.coins.900": 900,
}

var available: bool:
	get:
		return _store != null
var loading := false
var busy: bool:
	get:
		return not _checkout_product.is_empty()
var message: String:
	get:
		if not _undelivered.is_empty():
			return "Your purchase is waiting to be saved. Bubblekin will retry."
		if busy:
			return "Waiting for purchase confirmation…"
		return _checkout_message if not _checkout_message.is_empty() else _catalog_message

var _store: Object
var _prices := {}
var _catalog_message := ""
var _checkout_message := ""
var _checkout_product := ""
var _undelivered := {}
var _delivery_retry: Timer


func _ready() -> void:
	_store = Engine.get_singleton(STORE_SINGLETON) if Engine.has_singleton(STORE_SINGLETON) else null
	if _store == null:
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	_delivery_retry = Timer.new()
	_delivery_retry.wait_time = 10.0
	_delivery_retry.one_shot = true
	_delivery_retry.timeout.connect(_retry_delivery)
	add_child(_delivery_retry)
	_store.connect("products_loaded", _on_products_loaded)
	_store.connect("products_failed", _on_products_failed)
	_store.connect("purchase_state", _on_purchase_state)
	_store.connect("transaction_ready", _on_transaction_ready)
	_store.call("start", PackedStringArray(PACKS.keys() + LEGACY_PACKS.keys()))


func offers() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id: String in PACKS:
		result.append({"id": id, "coins": PACKS[id], "price": _prices.get(id, "")})
	return result


func refresh() -> void:
	if not available or loading or busy:
		return
	loading = true
	_catalog_message = ""
	_checkout_message = ""
	changed.emit()
	_retry_delivery()
	_store.call("request_products")


func purchase(product_id: String) -> void:
	if not available or loading or busy or str(_prices.get(product_id, "")).is_empty():
		return
	_checkout_product = product_id
	_checkout_message = ""
	changed.emit()
	_store.call("purchase", product_id)


func _on_products_loaded(prices: Dictionary) -> void:
	_prices.clear()
	for id: String in PACKS:
		var price: Variant = prices.get(id)
		if price is String and not price.is_empty():
			_prices[id] = price
	loading = false
	if _prices.is_empty():
		_catalog_message = "Coin packs are currently unavailable."
	elif _prices.size() < PACKS.size():
		_catalog_message = "Some coin packs are currently unavailable."
	changed.emit()


func _on_products_failed() -> void:
	_prices.clear()
	loading = false
	_catalog_message = "Couldn’t load coin prices. Check your connection and try again."
	changed.emit()


func _on_purchase_state(product_id: String, state: String) -> void:
	if not busy or product_id != _checkout_product:
		return
	_checkout_product = ""
	match state:
		"completed":
			pass
		"pending":
			_checkout_message = "Purchase pending. Your coins will arrive after approval."
		"cancelled":
			_checkout_message = "Purchase cancelled."
		"unverified":
			_checkout_message = "Bubblekin couldn’t verify this purchase."
		_:
			_checkout_message = "The purchase couldn’t be completed. Try again."
	changed.emit()


func _on_transaction_ready(transaction_id: String, product_id: String, quantity: int) -> void:
	var pack_coins: int = PACKS.get(product_id, LEGACY_PACKS.get(product_id, 0))
	if pack_coins == 0 or transaction_id.is_empty() or quantity <= 0:
		return
	_undelivered[transaction_id] = pack_coins * quantity
	_retry_delivery()


func _retry_delivery() -> void:
	if _undelivered.is_empty():
		return
	for id: String in _undelivered.keys():
		var coins: int = _undelivered[id]
		var previous_balance := Game.sim.coins()
		if Game.credit_store_purchase(id, coins):
			_undelivered.erase(id)
			_store.call("finish_transaction", id)
			if Game.sim.coins() > previous_balance:
				_checkout_message = "%s coins added to your wallet." % (Game.sim.coins() - previous_balance)
	if not _undelivered.is_empty():
		_delivery_retry.start()
	changed.emit()
