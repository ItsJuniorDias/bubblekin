"""Rebuild source Blender scenes, runtime GLBs, and shop icons with Blender 5.3.

Run from any directory: blender -b --python tools/blender_rooms/build_rooms.py
Append '-- bath' (or another room key) to rebuild individual assets.

Rooms keep their December pieces under `ChristmasDecor` and the pieces those replace under
`EverydayDecor`. The editable source opens dressed for Christmas; the runtime file keeps both.
"""

import importlib
import json
import sys
from collections import defaultdict
from math import radians
from pathlib import Path

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Matrix, Vector

TOOLS = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(TOOLS))
from room_kit import Room, srgb

ROOT = TOOLS.parents[1]
OUTFIT_PALETTES = json.loads((ROOT / "assets" / "mascot" / "outfit_palettes.json").read_text())
FOOD_MODULES = {
    "food": ("berry", "pear", "cloverCookie", "carrotBun", "oatCake", "moonberryJam"),
    "food_bakery": ("honeyToast", "appleTart", "matchaMochi", "pumpkinSoup", "blueberryMuffin", "starPudding"),
    "food_treats": ("gardenSandwich", "plumDumplings", "mapleWaffle", "crescentCroissant", "peachSundae", "starfruitRoll"),
    "food_market": ("strawberry", "bananaMuffin", "tomatoFlatbread", "citrusJelly", "coconut",
                    "berryParfait", "veggieSushi", "cocoaRoll", "rainbowDonut"),
    "food_christmas": ("gingerbreadCookie", "peppermintCocoa", "yuleLog"),
}
FOOD_MODELS = {"food-" + item: module for module, items in FOOD_MODULES.items() for item in items}
OUTFIT_MODULES = {
    "outfits": ("sproutBandana", "bakerApron", "cloudCap", "beeSuit", "moonCape", "partyCrown"),
    "outfit_market": ("mushroomHat", "leafMask", "aviatorGoggles", "frogHood", "snowHat",
                      "starlightMask", "cometSuit", "dragonSuit"),
    "outfit_storybook": ("sailorCaptain", "desertFox", "lanternWitch"),
    "outfit_champions": ("clockworkKnight", "jellyfishDiver", "festivalLion"),
    "outfit_christmas": ("santaPaws", "hollyReindeer", "snowflakeElf"),
}
OUTFIT_MODELS = {"outfit-" + item: module for module, items in OUTFIT_MODULES.items() for item in items}
MODELS = ("den", "kitchen", "bath", "loft", "loft-night", "mess", "plate-left", "plate-right")
MODELS += tuple(FOOD_MODELS) + tuple(OUTFIT_MODELS) + ("shop", "rewards")
LABELS = {
    "den": "Den", "kitchen": "Kitchen", "bath": "Bathroom",
    "loft": "Loft", "loft-night": "Loft at night", "shop": "Bubblekin shop", "rewards": "Rewards hall",
    "mess": "Cleanup mess",
    "plate-left": "Lilac plate", "plate-right": "Seafoam plate",
}
SHOP_TOUR = (("Food", 1, 25), ("Outfits", 71, 95), ("Coins", 141, 169))
SEASONS = ("ChristmasDecor", "EverydayDecor")


def look_at(node, target):
    node.rotation_euler = (Vector(target) - node.location).to_track_quat("-Z", "Y").to_euler()


def set_preview(scene, key):
    collection = bpy.data.collections.new("Blender preview only")
    scene.collection.children.link(collection)
    data = bpy.data.cameras.new("Phone preview camera")
    data.lens = 32
    data.sensor_fit = "VERTICAL"
    camera = bpy.data.objects.new(data.name, data)
    collection.objects.link(camera)
    prop = key == "mess" or key.startswith(("plate-", "food-", "outfit-"))
    camera.location = (0.42, -2.1, 1.25) if prop else (0.46, -9.6, 4.7)
    look_at(camera, (0, 0, 0.25) if prop else (0, 0, 1.85))
    scene.camera = camera
    for name, position, power, size, rgb in (
        ("Window light", (-3.6, -3.8, 6.5), 765, 5.4, (1.0, 0.90, 0.84)),
        ("Sky fill", (3.6, -2.5, 4.5), 260, 4.8, (0.84, 0.92, 1.0)),
    ):
        lamp = bpy.data.lights.new(name, "AREA")
        lamp.energy = power * (0.38 if key == "loft-night" else 1.0)
        lamp.size = size
        lamp.color = (0.67, 0.72, 1.0) if key == "loft-night" else rgb
        obj = bpy.data.objects.new(name, lamp)
        collection.objects.link(obj)
        obj.location = position
        look_at(obj, (0, 0, 1.2))
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.28
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.13
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1560
    scene.render.resolution_percentage = 100
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.region_3d.view_camera_zoom = 12


def import_reference(scene, filepath, collection, name):
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(filepath))
    imported = [obj for obj in scene.objects if obj not in before]
    pivot = bpy.data.objects.new(name, None)
    collection.objects.link(pivot)
    for obj in imported:
        if obj.parent not in imported:
            original = obj.matrix_world.copy()
            obj.parent = pivot
            obj.matrix_parent_inverse = Matrix.Identity(4)
            obj.matrix_basis = original
        collection.objects.link(obj)
        for previous in list(obj.users_collection):
            if previous != collection:
                previous.objects.unlink(obj)
    return pivot, [obj for obj in imported if obj.type == "MESH"]


def add_fitting_reference(scene):
    collection = bpy.data.collections.new("Bubbles · fitting reference")
    scene.collection.children.link(collection)
    fitting, meshes = import_reference(scene, ROOT / "assets" / "mascot" / "mascot.glb",
                                        collection, "Mascot fit to 1.2 m")
    heights = [(obj.matrix_world @ Vector(corner)).z for obj in meshes for corner in obj.bound_box]
    fit = 1.2 / (max(heights) - min(heights))
    fitting.scale = (fit,) * 3
    fitting.location.z = -min(heights) * fit
    bpy.context.view_layer.update()
    return collection


def remove_collection(collection):
    for obj in list(collection.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(collection)


def dress_mascot_reference(meshes, outfit):
    palette = OUTFIT_PALETTES.get(outfit)
    if palette is None:
        return
    recolored = {}
    for mesh in meshes:
        for slot in mesh.material_slots:
            original = slot.material
            if original is None:
                continue
            name = original.name.split(".", 1)[0]
            if name not in palette:
                continue
            if name not in recolored:
                paint = original.copy()
                paint.name = f"{outfit} · {name}"
                node = paint.node_tree.nodes.get("Principled BSDF")
                color = node.inputs["Base Color"]
                if name == "Body" and color.is_linked:
                    _recolor_body(paint.node_tree, color, palette[name])
                else:
                    color.default_value = (*srgb(palette[name]), 1.0)
                recolored[name] = paint
            slot.link = "OBJECT"
            slot.material = recolored[name]


def _recolor_body(tree, base_color, colors):
    # Mirror the Godot skin material so the painted shading and cheek marks survive recoloring.
    sample = base_color.links[0].from_socket
    channels = tree.nodes.new("ShaderNodeSeparateColor")
    redness = tree.nodes.new("ShaderNodeMath")
    redness.operation = "SUBTRACT"
    tree.links.new(sample, channels.inputs[0])
    tree.links.new(channels.outputs["Red"], redness.inputs[0])
    tree.links.new(channels.outputs["Blue"], redness.inputs[1])
    mixed = tree.nodes.new("ShaderNodeMixRGB")
    mixed.inputs[1].default_value = (*srgb(colors[0]), 1.0)
    mixed.inputs[2].default_value = (*srgb(colors[1]), 1.0)
    blush = tree.nodes.new("ShaderNodeMixRGB")
    blush.inputs[2].default_value = (*srgb(colors[2]), 1.0)
    for source, low, high, target in (
        (channels.outputs["Green"], 0.05, 0.30, mixed.inputs[0]),
        (redness.outputs[0], -0.05, 0.43, blush.inputs[0]),
    ):
        weight = tree.nodes.new("ShaderNodeMapRange")
        weight.interpolation_type = "SMOOTHSTEP"
        weight.inputs["From Min"].default_value = low
        weight.inputs["From Max"].default_value = high
        tree.links.new(source, weight.inputs["Value"])
        tree.links.new(weight.outputs["Result"], target)
    tree.links.new(mixed.outputs[0], blush.inputs[1])
    tree.links.new(blush.outputs[0], base_color)


def add_shop_stock(scene):
    """Dress the editable source with a sample of the in-game merchandise."""
    stock = bpy.data.collections.new("Shop merchandise · sample display")
    scene.collection.children.link(stock)
    reference = add_fitting_reference(scene)
    template = [(obj, obj.matrix_world.copy()) for obj in reference.objects if obj.type == "MESH"]
    foods = ("strawberry", "bananaMuffin", "coconut", "citrusJelly", "veggieSushi", "rainbowDonut")
    outfits = OUTFIT_MODULES["outfit_storybook"] + OUTFIT_MODULES["outfit_champions"]
    for slot, (food, outfit) in enumerate(zip(foods, outfits), 1):
        food_model = ROOT / "assets" / "rooms" / "blender" / f"food-{food}.glb"
        product, meshes = import_reference(scene, food_model, stock, f"Sample food {slot} · {food}")
        points = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
        span = max(max(point[axis] for point in points) - min(point[axis] for point in points)
                   for axis in range(3))
        product.scale = (0.66 / span,) * 3
        product.location = bpy.data.objects[f"Food{slot:02d}"].matrix_world.translation

        mannequin = bpy.data.objects.new(f"Fitting display {slot} · {outfit}", None)
        stock.objects.link(mannequin)
        costume, _ = import_reference(scene, ROOT / "assets" / "outfits" / f"{outfit}.glb",
                                       stock, "Wearable mesh")
        costume.parent = mannequin
        avatar_meshes = []
        for original, transform in template:
            model = original.copy()
            stock.objects.link(model)
            model.parent = mannequin
            model.matrix_parent_inverse = Matrix.Identity(4)
            model.matrix_basis = transform
            avatar_meshes.append(model)
        dress_mascot_reference(avatar_meshes, outfit)
        mannequin.scale = (0.52,) * 3
        mannequin.location = bpy.data.objects[f"Outfits{slot:02d}"].matrix_world.translation
    remove_collection(reference)
    return stock


def set_shop_tour(scene, room):
    for obj in room.collection.objects:
        animation = obj.animation_data
        if animation and animation.action:
            channels = action_get_channelbag_for_slot(animation.action, animation.action_slot)
            for curve in channels.fcurves:
                curve.modifiers.new("CYCLES")

    camera = scene.camera
    camera.name = "Shop walkthrough camera"
    camera.data.angle_y = radians(50)
    scene.view_settings.exposure = -0.36
    bpy.context.view_layer.update()
    for stop, first, last in SHOP_TOUR:
        camera.location = bpy.data.objects[f"ShopCamera{stop}"].matrix_world.translation
        look_at(camera, bpy.data.objects[f"ShopAim{stop}"].matrix_world.translation)
        for frame in (first, last):
            camera.keyframe_insert("location", frame=frame)
            camera.keyframe_insert("rotation_euler", frame=frame)
        scene.timeline_markers.new(stop, frame=first)
    scene.frame_end = SHOP_TOUR[-1][2]
    scene.frame_set(1)

    # Wide lights per bay keep the source preview consistent through the entire walkthrough.
    key = bpy.data.objects["Window light"]
    fill = bpy.data.objects["Sky fill"]
    collection = key.users_collection[0]
    for index, (stop, _, _) in enumerate(SHOP_TOUR):
        center = bpy.data.objects[f"ShopAim{stop}"].matrix_world.translation.x
        for light, power in ((key, 370), (fill, 125)):
            obj = light if index == 0 else light.copy()
            if index:
                obj.data = light.data.copy()
                collection.objects.link(obj)
            is_key = light == key
            obj.location = (center + (-2.4 if is_key else 2.4), -4.0, 6.1 if is_key else 4.7)
            obj.data.energy = power
            obj.data.size = 4.5 if is_key else 3.4
            look_at(obj, (center, 0.7, 1.9))


def add_shop_host(scene):
    from shop_host import animate_shop_host

    collection = add_fitting_reference(scene)
    collection.name = "Bubbles · animated shop host"
    fitting = collection.objects["Mascot fit to 1.2 m"]
    meshes = [obj for obj in collection.objects if obj.type == "MESH"]
    animate_shop_host(fitting, meshes, SHOP_TOUR)
    scene.frame_set(1)
    return collection


def frame_shop_thumb(scene, products, is_outfit):
    camera = scene.camera
    points = [obj.matrix_world @ Vector(corner) for obj in products
              if obj.type in ("MESH", "CURVE") for corner in obj.bound_box]
    center = Vector([(min(p[axis] for p in points) + max(p[axis] for p in points)) * 0.5
                     for axis in range(3)])
    camera.location = center + Vector((0.4, -3.4, 1.0) if is_outfit else (0.85, -3.2, 2.0))
    look_at(camera, center)
    camera.data.type = "ORTHO"
    bpy.context.view_layer.update()
    inverse = camera.matrix_world.inverted()
    projected = [inverse @ point for point in points]
    left, right = min(p.x for p in projected), max(p.x for p in projected)
    bottom, top = min(p.y for p in projected), max(p.y for p in projected)
    camera.data.ortho_scale = max(right - left, top - bottom) * 1.17
    camera.location += camera.matrix_world.to_3x3() @ Vector(((right + left) * 0.5, (top + bottom) * 0.5, 0))
    key = bpy.data.objects["Window light"]
    key.location = (-2.0, -3.0, 3.8)
    key.data.energy = 480
    key.data.size = 3.4
    look_at(key, center)
    fill = bpy.data.objects["Sky fill"]
    fill.location = (2.4, -1.8, 2.4)
    fill.data.energy = 140
    fill.data.size = 3.0
    look_at(fill, center)
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.45, 0.51, 0.60, 1.0)
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_x = 384
    scene.render.resolution_y = 384
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.cycles.adaptive_threshold = 0.06


def render_shop_thumb(scene, key, is_outfit):
    folder = "outfits" if is_outfit else "food"
    path = ROOT / "assets" / folder / (key.split("-", 1)[1] + ".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def select_objects(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def animated_branch(obj):
    while obj is not None:
        if obj.animation_data and obj.animation_data.action:
            return True
        obj = obj.parent
    return False


def season_of(obj):
    """The ChristmasDecor or EverydayDecor empty an object belongs to, if any."""
    while obj is not None:
        if obj.name.startswith(SEASONS):
            return obj
        obj = obj.parent
    return None


def show_season(scene, christmas=None):
    """Hide the other season's pieces in the editable source; None shows both."""
    for obj in scene.objects:
        season = season_of(obj)
        hidden = (christmas is not None and season is not None
                  and season.name.startswith("EverydayDecor") == christmas)
        obj.hide_set(hidden)
        obj.hide_render = hidden


def reward_holder(obj):
    """The nearest gift or gift lid the game moves on its own, if any."""
    while obj is not None:
        if obj.name.startswith("RewardGift"):
            return obj
        obj = obj.parent
    return None


def make_runtime_meshes():
    # Editable source files retain individual tiles, trims, and props. In the runtime file,
    # static geometry that shares paint also shares a draw call. Animated hierarchies stay separate,
    # and so do the seasonal groups, which the game shows and hides as a whole.
    curves = [obj for obj in bpy.context.scene.objects if obj.type == "CURVE"]
    if curves:
        select_objects(curves)
        bpy.ops.object.convert(target="MESH")
    batches = defaultdict(list)
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or len(obj.material_slots) != 1 or animated_branch(obj):
            continue
        shadowless = obj.name.lower().startswith(
            ("shadowless", "back wall", "side wall", "left wall", "right wall", "wallpaper", "window sky"))
        batches[(obj.material_slots[0].material, shadowless, season_of(obj), reward_holder(obj))].append(obj)
    for (paint, shadowless, _, _), batch in batches.items():
        if len(batch) > 1:
            select_objects(batch)
            bpy.ops.object.convert(target="MESH")
            bpy.ops.object.join()
        obj = batch[0]
        prefix = "Shadowless" if shadowless else "Static"
        obj.name = f"{prefix} {paint.name}" if paint else prefix


def build(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    label = LABELS.get(key, key.removeprefix("food-").removeprefix("outfit-"))
    scene.name = "Bubblekin · " + label
    scene.frame_start = 1
    scene.frame_end = 97
    scene.render.fps = 24
    room = Room(label)
    is_outfit = key in OUTFIT_MODELS
    module_name = FOOD_MODELS.get(key, key.removesuffix("-night"))
    if is_outfit:
        module_name = OUTFIT_MODELS[key]
    elif key.startswith("plate-"):
        module_name = "plate"
    module = importlib.import_module(module_name)
    if key.startswith("loft"):
        module.build(room, night=key == "loft-night")
    elif key.startswith("plate-"):
        module.build(room, right=key == "plate-right")
    elif key.startswith("food-"):
        module.build(room, key.removeprefix("food-"))
    elif is_outfit:
        module.build(room, key.removeprefix("outfit-"))
    else:
        module.build(room)
    scene.frame_set(1)

    set_preview(scene, key)
    shop_previews = []
    if key == "shop":
        shop_previews.append(add_shop_stock(scene))
        set_shop_tour(scene, room)
        shop_previews.append(add_shop_host(scene))
    reference = add_fitting_reference(scene) if is_outfit else None
    is_shop_item = key in FOOD_MODELS or is_outfit
    if is_shop_item:
        preview_objects = list(room.collection.objects)
        if reference is not None:
            dress_mascot_reference([obj for obj in reference.objects if obj.type == "MESH"],
                                  key.removeprefix("outfit-"))
            preview_objects.extend(reference.objects)
        frame_shop_thumb(scene, preview_objects, is_outfit)
    source = ROOT / "art" / "blender" / f"{key}.blend"
    source.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    show_season(scene, christmas=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(source), compress=True)
    show_season(scene)
    if is_shop_item:
        render_shop_thumb(scene, key, is_outfit)
    if reference is not None:
        remove_collection(reference)
    if shop_previews:
        for collection in shop_previews:
            remove_collection(collection)
        remove_collection(bpy.data.collections["Blender preview only"])
        scene.frame_end = 97

    make_runtime_meshes()
    if is_outfit:
        target = ROOT / "assets" / "outfits" / (key.removeprefix("outfit-") + ".glb")
    else:
        target = ROOT / "assets" / "rooms" / "blender" / f"{key}.glb"
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target), export_format="GLB", export_apply=True,
        export_lights=False, export_cameras=False, export_materials="EXPORT",
        export_animations=True, export_animation_mode="SCENE",
        export_frame_range=True, export_force_sampling=True,
        export_anim_scene_split_object=False, export_anim_slide_to_zero=True,
    )


if __name__ == "__main__":
    keys = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else MODELS
    for room_key in keys:
        if room_key not in MODELS:
            raise SystemExit(f"Unknown model {room_key!r}. Choose from {', '.join(MODELS)}.")
        build(room_key)
