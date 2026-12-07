"""The original sculpted cleanup prop and its looping scent curves."""
import math


def _puff(r, paint, parent):
    # An offset continuous profile gives the prop a curled silhouette with a planted base.
    rings = [
        (0.004, 0.150, 0.131, 0.000, 0.000),
        (0.018, 0.209, 0.167, 0.000, 0.000),
        (0.054, 0.240, 0.185, 0.003, 0.000),
        (0.093, 0.235, 0.181, 0.003, 0.004),
        (0.139, 0.201, 0.155, 0.000, 0.007),
        (0.160, 0.166, 0.130, -0.011, 0.009),
        (0.183, 0.170, 0.134, -0.025, 0.011),
        (0.218, 0.145, 0.113, -0.034, 0.014),
        (0.251, 0.108, 0.090, -0.028, 0.016),
        (0.271, 0.077, 0.067, -0.015, 0.020),
        (0.291, 0.082, 0.068, 0.001, 0.020),
        (0.320, 0.064, 0.054, 0.025, 0.020),
        (0.346, 0.043, 0.041, 0.051, 0.016),
        (0.367, 0.024, 0.027, 0.074, 0.013),
        (0.375, 0.012, 0.014, 0.086, 0.011),
    ]
    sides = 18
    vertices = []
    for height, radius_x, radius_y, center_x, center_y in rings:
        for side in range(sides):
            angle = math.tau * side / sides
            ripple = 1.0 + 0.036 * math.sin(3.0 * angle + height * 8.0)
            vertices.append((
                center_x + radius_x * math.cos(angle) * ripple,
                center_y + radius_y * math.sin(angle) * ripple,
                height + min(0.009, height * 0.14) * math.cos(angle + height * 14.0),
            ))

    faces = [tuple(reversed(range(sides)))]
    for row in range(len(rings) - 1):
        for side in range(sides):
            here = row * sides + side
            neighbor = row * sides + (side + 1) % sides
            faces.append((here, neighbor, neighbor + sides, here + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))

    obj = r.mesh("Caramel curl", vertices, faces, paint, parent=parent, smooth=True)
    obj.data.polygons[0].use_smooth = False
    obj.data.polygons[-1].use_smooth = False
    return obj


def _scent(r, name, height, lean, paint, parent):
    length_steps = 14
    sides = 7
    vertices = []
    for step in range(length_steps + 1):
        u = step / length_steps
        angle = math.tau * u
        x = math.sin(angle) * 0.026 + lean * u
        z = height * u
        tangent_x = math.tau * 0.026 * math.cos(angle) + lean
        norm = math.hypot(tangent_x, height)
        radius = 0.003 + 0.012 * math.sin(math.pi * u) ** 0.72
        for side in range(sides):
            theta = math.tau * side / sides
            normal = radius * math.cos(theta)
            vertices.append((
                x + height * normal / norm,
                radius * math.sin(theta),
                z - tangent_x * normal / norm,
            ))

    faces = [tuple(reversed(range(sides)))]
    for row in range(length_steps):
        for side in range(sides):
            here = row * sides + side
            neighbor = row * sides + (side + 1) % sides
            faces.append((here, neighbor, neighbor + sides, here + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))

    obj = r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)
    obj.data.polygons[0].use_smooth = False
    obj.data.polygons[-1].use_smooth = False
    return obj


def build(r):
    root = r.empty("Cleanup mess", (0, 0, 0))
    puff = _puff(r, r.mat("Matte caramel", "B47A43", 0.88, 0.16), root)
    r.key(puff, "scale", [(1, 1.0), (25, 0.982), (49, 1.0), (73, 1.014), (97, 1.0)], axis=2)
    cedar = r.mat("Muted cedar scent", "AD8592", 0.96, 0.16)
    for name, x, z, height, lean, phase in (
        ("Long scent curl", -0.103, 0.407, 0.250, -0.025, 0.0),
        ("Short scent curl", 0.080, 0.421, 0.208, 0.022, math.pi * 0.72),
    ):
        scent = _scent(r, name, height, lean, cedar, root)
        for frame in range(1, 98, 12):
            angle = math.tau * ((frame - 1) / 96) + phase
            scent.location = (x + 0.016 * math.sin(angle), 0.015, z + 0.024 * math.sin(angle))
            scent.scale.z = 1.0 + 0.095 * math.sin(angle + math.pi * 0.5)
            scent.rotation_euler.y = 0.085 * math.sin(angle + math.pi * 0.3)
            scent.keyframe_insert(data_path="location", frame=frame)
            scent.keyframe_insert(data_path="scale", frame=frame, index=2)
            scent.keyframe_insert(data_path="rotation_euler", frame=frame, index=1)
