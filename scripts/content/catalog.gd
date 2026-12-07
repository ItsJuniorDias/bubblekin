class_name Catalog
extends RefCounted
## Content definitions. Saves store the stable ids; names and numbers live here.

const ROOMS := ["den", "kitchen", "bath", "loft"]
const ROOM_NAMES := {"den": "Den", "kitchen": "Kitchen", "bath": "Bath", "loft": "Loft"}
const NEEDS := ["fun", "food", "clean", "energy"]
const NEED_NAMES := {"fun": "Fun", "food": "Food", "clean": "Clean", "energy": "Rest"}
## The room that fills each need, and the icon both share.
const NEED_ROOMS := {"fun": "den", "food": "kitchen", "clean": "bath", "energy": "loft", "potty": "bath"}
const ROOM_ICONS := {"den": "fun", "kitchen": "food", "bath": "clean", "loft": "rest"}
const NEED_ICONS := {"fun": "fun", "food": "food", "clean": "clean", "energy": "rest", "potty": "potty"}
const CHRISTMAS_END_LABEL := "Dec 31"

const DAILY_CHALLENGES := {
	"play": {"title": "Playtime", "description": "Play with the toy twice", "icon": "fun", "room": "den", "target": 2, "coins": 8},
	"eat": {"title": "Mealtime", "description": "Feed your pet two meals", "icon": "food", "room": "kitchen", "target": 2, "coins": 10},
	"bath": {"title": "Squeaky Clean", "description": "Finish a bath", "icon": "clean", "room": "bath", "target": 1, "coins": 8},
}

## In unlock order so the food shop presents earlier options first.
## fill: food points, fun: extra fun points, xp: experience, level: player level that unlocks it.
const FOODS := [
	{"id": "pear", "name": "Pear", "price": 9, "currency": "coins", "fill": 18.0, "fun": 0.0, "xp": 2, "level": 1},
	{"id": "berry", "name": "Berry Bunch", "price": 10, "currency": "coins", "fill": 20.0, "fun": 2.0, "xp": 2, "level": 1},
	{"id": "carrotBun", "name": "Carrot Bun", "price": 15, "currency": "coins", "fill": 30.0, "fun": 0.0, "xp": 3, "level": 1},
	{"id": "honeyToast", "name": "Honey Toast", "price": 16, "currency": "coins", "fill": 25.0, "fun": 3.0, "xp": 3, "level": 1},
	{"id": "strawberry", "name": "Strawberry", "price": 12, "currency": "coins", "fill": 21.0, "fun": 4.0, "xp": 2, "level": 1},
	{"id": "cloverCookie", "name": "Clover Cookie", "price": 14, "currency": "coins", "fill": 16.0, "fun": 8.0, "xp": 3, "level": 2},
	{"id": "moonberryJam", "name": "Moonberry Jam", "price": 3, "currency": "stars", "fill": 50.0, "fun": 12.0, "xp": 6, "level": 2},
	{"id": "matchaMochi", "name": "Matcha Mochi", "price": 18, "currency": "coins", "fill": 23.0, "fun": 10.0, "xp": 4, "level": 2},
	{"id": "bananaMuffin", "name": "Banana Muffin", "price": 16, "currency": "coins", "fill": 28.0, "fun": 5.0, "xp": 3, "level": 2},
	{"id": "oatCake", "name": "Oat Cake", "price": 18, "currency": "coins", "fill": 36.0, "fun": 0.0, "xp": 4, "level": 3},
	{"id": "appleTart", "name": "Apple Tart", "price": 20, "currency": "coins", "fill": 30.0, "fun": 7.0, "xp": 4, "level": 3},
	{"id": "tomatoFlatbread", "name": "Tomato Flatbread", "price": 21, "currency": "coins", "fill": 37.0, "fun": 4.0, "xp": 4, "level": 3},
	{"id": "pumpkinSoup", "name": "Pumpkin Soup", "price": 22, "currency": "coins", "fill": 43.0, "fun": 0.0, "xp": 5, "level": 4},
	{"id": "blueberryMuffin", "name": "Blueberry Muffin", "price": 21, "currency": "coins", "fill": 32.0, "fun": 9.0, "xp": 5, "level": 4},
	{"id": "starPudding", "name": "Star Pudding", "price": 3, "currency": "stars", "fill": 53.0, "fun": 14.0, "xp": 6, "level": 4},
	{"id": "citrusJelly", "name": "Citrus Jelly", "price": 22, "currency": "coins", "fill": 34.0, "fun": 12.0, "xp": 5, "level": 4},
	{"id": "gardenSandwich", "name": "Garden Sandwich", "price": 26, "currency": "coins", "fill": 48.0, "fun": 2.0, "xp": 6, "level": 5},
	{"id": "plumDumplings", "name": "Plum Dumplings", "price": 24, "currency": "coins", "fill": 38.0, "fun": 10.0, "xp": 6, "level": 5},
	{"id": "mapleWaffle", "name": "Maple Waffle", "price": 27, "currency": "coins", "fill": 44.0, "fun": 11.0, "xp": 6, "level": 5},
	{"id": "coconut", "name": "Coconut", "price": 26, "currency": "coins", "fill": 42.0, "fun": 8.0, "xp": 6, "level": 5},
	{"id": "crescentCroissant", "name": "Crescent Croissant", "price": 28, "currency": "coins", "fill": 49.0, "fun": 9.0, "xp": 7, "level": 6},
	{"id": "starfruitRoll", "name": "Starfruit Roll", "price": 32, "currency": "coins", "fill": 50.0, "fun": 13.0, "xp": 7, "level": 6},
	{"id": "peachSundae", "name": "Peach Sundae", "price": 4, "currency": "stars", "fill": 65.0, "fun": 20.0, "xp": 8, "level": 6},
	{"id": "berryParfait", "name": "Berry Parfait", "price": 33, "currency": "coins", "fill": 53.0, "fun": 15.0, "xp": 7, "level": 7},
	{"id": "veggieSushi", "name": "Veggie Sushi", "price": 36, "currency": "coins", "fill": 58.0, "fun": 10.0, "xp": 8, "level": 8},
	{"id": "cocoaRoll", "name": "Cocoa Roll", "price": 39, "currency": "coins", "fill": 60.0, "fun": 16.0, "xp": 8, "level": 9},
	{"id": "rainbowDonut", "name": "Rainbow Donut", "price": 5, "currency": "stars", "fill": 72.0, "fun": 25.0, "xp": 10, "level": 10},
	{"id": "gingerbreadCookie", "name": "Gingerbread Cookie", "price": 14, "currency": "coins", "fill": 20.0, "fun": 7.0, "xp": 3, "level": 1, "christmas": true},
	{"id": "peppermintCocoa", "name": "Peppermint Cocoa", "price": 20, "currency": "coins", "fill": 30.0, "fun": 9.0, "xp": 4, "level": 1, "christmas": true},
	{"id": "yuleLog", "name": "Yule Log Slice", "price": 27, "currency": "coins", "fill": 42.0, "fun": 11.0, "xp": 5, "level": 1, "christmas": true},
]

const OUTFITS := [
	{"id": "sproutBandana", "name": "Sprout Bandana", "kind": "Accessory", "price": 36, "currency": "coins", "level": 1},
	{"id": "mushroomHat", "name": "Mushroom Hat", "kind": "Hat", "price": 44, "currency": "coins", "level": 1},
	{"id": "sailorCaptain", "name": "Harbor Captain", "kind": "Costume", "price": 52, "currency": "coins", "level": 1},
	{"id": "bakerApron", "name": "Baker Apron", "kind": "Outfit", "price": 50, "currency": "coins", "level": 2},
	{"id": "leafMask", "name": "Leaf Mask", "kind": "Mask", "price": 60, "currency": "coins", "level": 2},
	{"id": "mintSwirlSkin", "name": "Mint Swirl", "kind": "Skin", "price": 68, "currency": "coins", "level": 2},
	{"id": "cloudCap", "name": "Cloud Cap", "kind": "Hat", "price": 66, "currency": "coins", "level": 3},
	{"id": "aviatorGoggles", "name": "Aviator Goggles", "kind": "Mask", "price": 72, "currency": "coins", "level": 3},
	{"id": "desertFox", "name": "Dune Fox", "kind": "Costume", "price": 76, "currency": "coins", "level": 3},
	{"id": "beeSuit", "name": "Bee Suit", "kind": "Costume", "price": 84, "currency": "coins", "level": 4},
	{"id": "frogHood", "name": "Frog Scout", "kind": "Costume", "price": 88, "currency": "coins", "level": 4},
	{"id": "lanternWitch", "name": "Lantern Witch", "kind": "Costume", "price": 6, "currency": "stars", "level": 4},
	{"id": "moonCape", "name": "Moon Cape", "kind": "Outfit", "price": 7, "currency": "stars", "level": 5},
	{"id": "roseQuartzSkin", "name": "Rose Quartz", "kind": "Skin", "price": 92, "currency": "coins", "level": 5},
	{"id": "partyCrown", "name": "Party Crown", "kind": "Hat", "price": 12, "currency": "stars", "level": 6},
	{"id": "snowHat", "name": "Snow Hat", "kind": "Hat", "price": 98, "currency": "coins", "level": 6},
	{"id": "clockworkKnight", "name": "Clockwork Knight", "kind": "Costume", "price": 120, "currency": "coins", "level": 6},
	{"id": "starlightMask", "name": "Starlight Mask", "kind": "Mask", "price": 9, "currency": "stars", "level": 7},
	{"id": "cometSuit", "name": "Comet Explorer", "kind": "Costume", "price": 124, "currency": "coins", "level": 8},
	{"id": "jellyfishDiver", "name": "Jellyfish Diver", "kind": "Costume", "price": 130, "currency": "coins", "level": 8},
	{"id": "midnightSkin", "name": "Midnight Glow", "kind": "Skin", "price": 11, "currency": "stars", "level": 9},
	{"id": "dragonSuit", "name": "Moss Dragon", "kind": "Costume", "price": 156, "currency": "coins", "level": 10},
	{"id": "auroraSkin", "name": "Aurora Glow", "kind": "Skin", "price": 15, "currency": "stars", "level": 10},
	{"id": "festivalLion", "name": "Festival Lion", "kind": "Costume", "price": 13, "currency": "stars", "level": 10},
	{"id": "santaPaws", "name": "Santa Paws", "kind": "Costume", "price": 48, "currency": "coins", "level": 1, "christmas": true},
	{"id": "hollyReindeer", "name": "Holly Reindeer", "kind": "Costume", "price": 64, "currency": "coins", "level": 1, "christmas": true},
	{"id": "snowflakeElf", "name": "Snowflake Elf", "kind": "Costume", "price": 84, "currency": "coins", "level": 1, "christmas": true},
]

const OUTFIT_PALETTES := preload("res://assets/mascot/outfit_palettes.json")


## The Christmas Market returns every December. UTC keeps the dates consistent across devices.
static func christmas_active(now: float) -> bool:
	return int(Time.get_date_dict_from_unix_time(floori(now)).month) == 12


static func in_season(item: Dictionary, now: float) -> bool:
	return not item.get("christmas", false) or christmas_active(now)


## Feature current event items first, then show regular stock and the next unlock tier.
## Owned outfits stay visible year-round.
static func shop_inventory(items: Array, level: int, owned: Dictionary = {}, now: float = 0.0) -> Dictionary:
	var featured: Array = []
	var unlocked: Array = []
	var preview: Array = []
	var next_level := 0
	for item: Dictionary in items:
		var owned_item := bool(owned.get(item.id, false))
		var available := in_season(item, now)
		if not available and not owned_item:
			continue
		var required := int(item.level)
		if required <= level or owned_item:
			if available and item.get("christmas", false):
				featured.append(item)
			else:
				unlocked.append(item)
		elif next_level == 0 or required <= next_level:
			if required != next_level:
				preview.clear()
				next_level = required
			preview.append(item)
	return {"items": featured + unlocked + preview, "unlocked": featured.size() + unlocked.size(), "next_level": next_level}


static func food(id: String) -> Dictionary:
	for item: Dictionary in FOODS:
		if item.id == id:
			return item
	return {}


## Foods the pet can crave at this level: the ones bought with coins.
static func everyday_foods(level: int, now: float) -> Array:
	return FOODS.filter(func(item: Dictionary) -> bool:
		return item.level <= level and item.currency == "coins" and in_season(item, now)
	)


static func food_icon(id: String) -> Texture2D:
	return load("res://assets/food/%s.png" % id)


static func outfit(id: String) -> Dictionary:
	for item: Dictionary in OUTFITS:
		if item.id == id:
			return item
	return {}


## The same palettes color the editable Blender mannequins. Body tones are shadow, light and blush.
static func outfit_palette(id: String) -> Dictionary:
	var palette: Dictionary = OUTFIT_PALETTES.data.get(id, {})
	if palette.is_empty():
		return palette
	return {
		"Body": [Color(palette.Body[0]), Color(palette.Body[1]), Color(palette.Body[2])],
		"Belly": Color(palette.Belly), "Inner Ear": Color(palette["Inner Ear"]), "Star": Color(palette.Star),
	}


static func outfit_icon(id: String) -> Texture2D:
	return load("res://assets/outfits/%s.png" % id)
