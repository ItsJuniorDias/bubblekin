"""Editable Bubbles animation for the Blender shop walkthrough."""

from math import cos, sin, tau

import bpy
from mathutils import Vector


SOURCE_HEIGHT = 1.2
HOST_HEIGHT = 0.90
STRIDE_DISTANCE = 0.95


def animate_shop_host(pivot, meshes, stops):
    """Place the fitted mascot at the shop rug markers and keyframe its tour."""
    bpy.context.view_layer.update()
    marks = [
        bpy.data.objects[f"ShopHost{name}"].matrix_world.translation.copy()
        for name, _, _ in stops
    ]
    feet = _foot_shapes(meshes)
    actor = bpy.data.objects.new("Bubbles · animated shop host", None)
    actor.empty_display_size = 0.16
    pivot.users_collection[0].objects.link(actor)
    pivot.name = "Bubbles · original mascot"
    pivot.parent = actor
    pivot.scale *= HOST_HEIGHT / SOURCE_HEIGHT
    pivot.location *= HOST_HEIGHT / SOURCE_HEIGHT

    for i, (_, first, last) in enumerate(stops):
        for frame in range(first, last + 1):
            time = (frame - first) / 24.0
            settled = _ease(min(1.0, (frame - first) / 6.0))
            leaving = _ease(min(1.0, (last - frame) / 6.0)) if i + 1 < len(stops) else 1.0
            amplitude = settled * leaving
            breath = 0.013 * sin(time * tau / 1.7) * amplitude
            _pose(actor, feet, frame, marks[i], (0.0, 0.022 * sin(time * tau / 2.2) * amplitude,
                   0.065 * sin(time * tau / 2.5) * amplitude), breath, (0.0, 0.0, 0.0))
        if i + 1 == len(stops):
            break

        destination = marks[i + 1]
        next_frame = stops[i + 1][1]
        distance = abs(destination.x - marks[i].x)
        direction = 1.0 if destination.x > marks[i].x else -1.0
        for frame in range(last + 1, next_frame):
            fraction = (frame - last) / (next_frame - last)
            travel = _ease(fraction)
            stride = distance * travel * tau / STRIDE_DISTANCE
            pace = _ease(min(fraction / 0.18, (1.0 - fraction) / 0.18, 1.0))
            position = marks[i].lerp(destination, travel)
            position.z += 0.029 * abs(sin(stride)) * pace
            _pose(actor, feet, frame, position, (0.10 * pace, 0.070 * cos(stride) * pace,
                   direction * 0.94 * pace), 0.009 * cos(2.0 * stride) * pace,
                  (cos(stride) * pace, max(0.0, sin(stride)) * pace, max(0.0, -sin(stride)) * pace))

    actor.animation_data.action.name = "Bubbles · shop walk and idle"
    if feet:
        feet[0].id_data.animation_data.action.name = "Bubbles · alternating steps"
    return actor


def _ease(t):
    return t * t * (3.0 - 2.0 * t)


def _foot_shapes(meshes):
    body = next((part for part in meshes if part.name.split(".")[0] == "Body"), None)
    if body is None:
        return ()
    body.data = body.data.copy()
    body.shape_key_add(name="Basis")
    stride = body.shape_key_add(name="Feet · alternating stride")
    left = body.shape_key_add(name="Foot · left lift")
    right = body.shape_key_add(name="Foot · right lift")
    stride.slider_min = -1.0

    world = body.matrix_world.copy()
    inverse = world.to_3x3().inverted()
    bases = [world @ vertex.co for vertex in body.data.vertices]
    bottom = min(point.z for point in bases)
    middle = (min(point.x for point in bases) + max(point.x for point in bases)) * 0.5
    forward = inverse @ Vector((0, -0.126, 0))
    up = inverse @ Vector((0, 0, 0.090))
    for i, (vertex, point) in enumerate(zip(body.data.vertices, bases)):
        height = point.z - bottom
        ankle = 1.0 - _ease(max(0.0, min(1.0, (height - 0.040) / 0.16)))
        side = 1.0 if point.x < middle else -1.0
        stride.data[i].co = vertex.co + forward * side * ankle
        lift = left if side > 0 else right
        lift.data[i].co = vertex.co + up * ankle
    return stride, left, right


def _pose(actor, feet, frame, position, rotation, breath, steps):
    actor.location = position
    actor.rotation_euler = rotation
    actor.scale = (1.0 - 0.42 * breath, 1.0 - 0.42 * breath, 1.0 + breath)
    actor.keyframe_insert("location", frame=frame)
    actor.keyframe_insert("rotation_euler", frame=frame)
    actor.keyframe_insert("scale", frame=frame)
    for foot, amount in zip(feet, steps):
        foot.value = amount
        foot.keyframe_insert("value", frame=frame)
