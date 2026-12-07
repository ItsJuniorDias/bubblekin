"""Small shared modeling helpers for the editable Bubblekin rooms."""

import bpy
import bmesh
from mathutils import Vector


def srgb(hex_rgb):
    value = hex_rgb.lstrip("#")
    channels = (int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels)


class Room:
    def __init__(self, name):
        self.collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.collection)
        self.materials = {}

    def mat(self, name, hex_rgb, roughness=0.8, specular=0.18, glow=0.0):
        if name not in self.materials:
            paint = bpy.data.materials.new(name)
            paint.use_nodes = True
            rgba = (*srgb(hex_rgb), 1.0)
            paint.diffuse_color = rgba
            shader = paint.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = rgba
            shader.inputs["Roughness"].default_value = roughness
            shader.inputs["Specular IOR Level"].default_value = specular
            if glow:
                shader.inputs["Emission Color"].default_value = rgba
                shader.inputs["Emission Strength"].default_value = glow
            self.materials[name] = paint
        return self.materials[name]

    def _object(self, name, data, position, parent, rotation):
        obj = bpy.data.objects.new(name, data)
        self.collection.objects.link(obj)
        obj.parent = parent
        obj.location = position
        obj.rotation_euler = rotation
        return obj

    def _primitive(self, name, maker, dimensions, position, paint, parent, rotation, smooth):
        mesh = bpy.data.meshes.new(name)
        builder = bmesh.new()
        maker(builder)
        bmesh.ops.scale(builder, vec=Vector(dimensions), verts=list(builder.verts))
        builder.to_mesh(mesh)
        builder.free()
        if paint:
            mesh.materials.append(paint)
        for polygon in mesh.polygons:
            polygon.use_smooth = smooth
        return self._object(name, mesh, position, parent, rotation)

    @staticmethod
    def _bevel(obj, width):
        if width > 0:
            bevel = obj.modifiers.new("Rounded edges", "BEVEL")
            bevel.width = width
            bevel.segments = 3
            obj.modifiers.new("Weighted highlights", "WEIGHTED_NORMAL")

    def box(self, name, position, dimensions, paint, bevel=0.04, parent=None, rotation=(0, 0, 0)):
        obj = self._primitive(name, lambda bm: bmesh.ops.create_cube(bm, size=1),
                              dimensions, position, paint, parent, rotation, False)
        self._bevel(obj, bevel)
        return obj

    def ellipsoid(self, name, position, radii, paint, parent=None, rotation=(0, 0, 0), segments=20):
        def sphere(bm):
            bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=max(8, segments // 2), radius=1)

        return self._primitive(name, sphere, radii, position, paint, parent, rotation, True)

    def disc(self, name, position, radii, paint, bevel=0.02, parent=None, rotation=(0, 0, 0)):
        def cylinder(bm):
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=40, radius1=1, radius2=1, depth=2)

        obj = self._primitive(name, cylinder, radii, position, paint, parent, rotation, False)
        for polygon in obj.data.polygons:
            polygon.use_smooth = len(polygon.vertices) == 4
        self._bevel(obj, bevel)
        return obj

    def curve(self, name, points, radius, paint, parent=None, cyclic=False):
        curve = bpy.data.curves.new(name, "CURVE")
        curve.dimensions = "3D"
        curve.resolution_u = 8
        curve.bevel_depth = radius
        curve.bevel_resolution = 2
        curve.use_fill_caps = True
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for handle, point in zip(spline.bezier_points, points):
            handle.co = point
            handle.handle_left_type = "AUTO"
            handle.handle_right_type = "AUTO"
        spline.use_cyclic_u = cyclic
        curve.materials.append(paint)
        return self._object(name, curve, (0, 0, 0), parent, (0, 0, 0))

    def empty(self, name, position, parent=None):
        obj = self._object(name, None, position, parent, (0, 0, 0))
        obj.empty_display_size = 0.10
        return obj

    def mesh(self, name, vertices, faces, paint, parent=None, smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        if paint:
            mesh.materials.append(paint)
        for poly in mesh.polygons:
            poly.use_smooth = smooth
        return self._object(name, mesh, (0, 0, 0), parent, (0, 0, 0))

    @staticmethod
    def key(obj, path, keys, axis=-1):
        for frame, value in keys:
            if axis < 0:
                setattr(obj, path, value)
            else:
                getattr(obj, path)[axis] = value
            obj.keyframe_insert(data_path=path, index=axis, frame=frame)
        obj.animation_data.action.name = obj.name + " motion"
