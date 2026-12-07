"""Editable tabletop models for Bubblekin's six catalog foods."""

from math import cos, pi, sin, tau


def build(r, item):
    recipes = {
        "berry": _berries,
        "pear": _pear,
        "cloverCookie": _clover_cookie,
        "carrotBun": _carrot_bun,
        "oatCake": _oat_cake,
        "moonberryJam": _moonberry_jam,
    }
    recipes[item](r)


def _body(r, name, levels, paint, depth=1.0, parent=None, lobes=0.0):
    """Turn a closed stack of profiles, with an optional three-lobed outline."""
    segments = 36
    vertices = []
    for height, radius, offset in levels:
        for i in range(segments):
            angle = i * tau / segments
            width = radius * (1 + lobes * cos(3 * (angle + pi / 2)))
            vertices.append((offset + width * cos(angle), depth * width * sin(angle), height))
    faces = [tuple(reversed(range(segments)))]
    for level in range(len(levels) - 1):
        for i in range(segments):
            a = i + level * segments
            b = (i + 1) % segments + level * segments
            faces.append((a, b, b + segments, a + segments))
    faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    return r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)


def _berries(r):
    plum = r.mat("Blueberry skin", "7348A0", 0.62, 0.23)
    violet = r.mat("Ripe violet skin", "AC62B5", 0.63, 0.21)
    crown = r.mat("Blueberry bloom and crown", "5B3F86", 0.75, 0.14)
    leaf = r.mat("Berry leaf green", "78A955", 0.79, 0.17)
    stem = r.mat("Berry stem green", "547B45", 0.80, 0.15)
    for i, (x, y, z, radius, paint) in enumerate((
        (-0.131, 0.039, 0.131, 0.120, violet),
        (0.077, 0.071, 0.156, 0.128, violet),
        (-0.064, -0.113, 0.113, 0.115, plum),
        (0.140, -0.070, 0.104, 0.103, plum),
    )):
        r.ellipsoid(f"Round berry {i + 1}", (x, y, z), (radius, radius * 0.94, radius), paint, segments=20)
        r.ellipsoid(f"Dimpled berry crown {i + 1}", (x, y - 0.025, z + radius - 0.005),
                    (radius * 0.23, radius * 0.18, 0.009), crown, segments=12)
    r.curve("Berry sprig", [(0.056, 0.058, 0.215), (0.085, 0.089, 0.296), (0.129, 0.093, 0.331)], 0.012, stem)
    r.ellipsoid("Pointed berry leaf left", (0.007, 0.113, 0.322), (0.087, 0.036, 0.019),
                leaf, rotation=(0.45, 0.37, 0.19), segments=16)
    r.ellipsoid("Pointed berry leaf right", (0.131, 0.122, 0.351), (0.094, 0.036, 0.019),
                leaf, rotation=(0.38, -0.42, 0.24), segments=16)


def _pear(r):
    skin = r.mat("Pistachio pear skin", "BCD274", 0.63, 0.23)
    lenticel = r.mat("Pear skin flecks", "91AB54", 0.80, 0.14)
    stem = r.mat("Pear twig", "9A6B3A", 0.81, 0.13)
    leaf = r.mat("Pear leaf", "78A44E", 0.71, 0.17)
    _body(r, "Asymmetric pear silhouette", [
        (0.005, 0.056, -0.013), (0.018, 0.111, -0.01), (0.038, 0.158, -0.01),
        (0.068, 0.192, -0.008), (0.103, 0.205, -0.005), (0.153, 0.198, 0.002),
        (0.204, 0.176, 0.011), (0.259, 0.143, 0.021), (0.304, 0.102, 0.028),
        (0.334, 0.060, 0.032), (0.345, 0.023, 0.035), (0.343, 0.010, 0.035),
    ], skin, depth=0.89)
    r.curve("Short pear stem", [(0.035, 0.0, 0.337), (0.043, 0.007, 0.369), (0.051, 0.018, 0.403)], 0.014, stem)
    r.ellipsoid("Pear leaf", (0.116, 0.029, 0.385), (0.083, 0.039, 0.017), leaf,
                rotation=(0.32, -0.39, 0.15), segments=16)
    for i, (x, y, z) in enumerate(((-0.061, -0.164, 0.123), (-0.018, -0.175, 0.093),
                                   (0.079, -0.162, 0.118), (0.042, -0.171, 0.081))):
        r.ellipsoid(f"Pear fleck {i + 1}", (x, y, z), (0.006, 0.005, 0.007), lenticel, segments=12)


def _clover_cookie(r):
    biscuit = r.mat("Honey shortbread base", "C68952", 0.86, 0.17)
    top = r.mat("Golden shortbread", "E4B874", 0.82, 0.16)
    icing = r.mat("Clover green icing", "A3C971", 0.55, 0.24)
    lighter = r.mat("Soft sugar icing marks", "C4E493", 0.61, 0.19)
    cookie = r.empty("Clover-cookie presentation", (0, 0, 0.078))
    cookie.rotation_euler.x = 0.34
    _body(r, "Three-leaf biscuit edge", [
        (0.0, 0.157, 0), (0.016, 0.184, 0), (0.046, 0.184, 0), (0.055, 0.176, 0),
    ], biscuit, parent=cookie, lobes=0.196)
    _body(r, "Rounded shortbread face", [
        (0.044, 0.178, 0), (0.059, 0.176, 0), (0.070, 0.164, 0),
    ], top, parent=cookie, lobes=0.198)
    for i, (x, y) in enumerate(((0, -0.109), (0.099, 0.053), (-0.099, 0.053))):
        r.ellipsoid(f"Rounded icing leaf {i + 1}", (x, y, 0.074), (0.079, 0.072, 0.019),
                    icing, parent=cookie, segments=20)
        r.ellipsoid(f"Icing dot {i + 1}", (x - 0.017, y + 0.017, 0.092),
                    (0.015, 0.011, 0.004), lighter, parent=cookie, segments=12)
    r.ellipsoid("Shortbread stem", (-0.006, -0.176, 0.039), (0.026, 0.073, 0.026),
                biscuit, parent=cookie, rotation=(0, 0, -0.20), segments=16)
    r.curve("Clover stem icing", [(0.007, -0.137, 0.086), (-0.010, -0.184, 0.071),
            (-0.025, -0.224, 0.056)], 0.010, icing, parent=cookie)


def _carrot_bun(r):
    crust = r.mat("Toasted bun heel", "C77E4C", 0.84, 0.17)
    bread = r.mat("Honey carrot dough", "F1B477", 0.79, 0.17)
    scoring = r.mat("Golden bread scoring", "D88955", 0.85, 0.15)
    leaf = r.mat("Carrot green garnish", "78A853", 0.78, 0.16)
    _body(r, "Golden bottom bun", [
        (0.003, 0.112, 0), (0.016, 0.177, 0), (0.036, 0.221, 0),
        (0.066, 0.241, 0), (0.089, 0.233, 0), (0.113, 0.219, -0.007),
    ], crust, depth=0.73)
    _body(r, "Rounded carrot bun top", [
        (0.093, 0.204, -0.002), (0.101, 0.232, -0.004), (0.126, 0.247, -0.004),
        (0.170, 0.236, -0.001), (0.212, 0.209, -0.007), (0.242, 0.166, -0.018),
        (0.257, 0.111, -0.028), (0.261, 0.057, -0.028),
    ], bread, depth=0.75)
    for i, (x, y, z, turn) in enumerate(((0.071, -0.026, 0.258, -0.55),
                                          (0.136, -0.022, 0.239, -0.51),
                                          (0.186, -0.015, 0.215, -0.66))):
        r.ellipsoid(f"Bun score {i + 1}", (x, y, z), (0.009, 0.038, 0.007),
                    scoring, rotation=(0.04, 0.43, turn), segments=12)
    r.ellipsoid("Front carrot leaf", (-0.221, 0.022, 0.218), (0.077, 0.036, 0.014),
                leaf, rotation=(0.2, 0.21, -0.30), segments=16)
    r.ellipsoid("Back carrot leaf", (-0.206, 0.076, 0.226), (0.077, 0.035, 0.016),
                leaf, rotation=(0.17, 0.33, -0.85), segments=16)


def _oat_cake(r):
    base = r.mat("Toasted oat crust", "BE8149", 0.88, 0.16)
    golden = r.mat("Golden oat cake", "EDBA64", 0.88, 0.16)
    oat = r.mat("Pale rolled oats", "FCE3A4", 0.91, 0.13)
    r.box("Bottom cake crust", (0, 0, 0.060), (0.500, 0.343, 0.117), base, 0.057)
    r.box("Bottom cake golden edge", (0, 0, 0.114), (0.488, 0.328, 0.075), golden, 0.036)
    top = r.empty("Offset top oat cake", (0.021, 0.006, 0.123))
    top.rotation_euler.z = -0.10
    r.box("Top cake crust", (0, 0, 0.058), (0.472, 0.323, 0.115), base, 0.055, parent=top)
    r.box("Top cake golden face", (0, 0, 0.115), (0.464, 0.309, 0.074), golden, 0.036, parent=top)
    for i, (x, y, a) in enumerate((
        (-0.135, -0.052, 0.20), (-0.106, 0.050, -0.20), (-0.019, -0.074, -0.28),
        (0.015, 0.055, 0.59), (0.082, -0.027, -0.31), (0.137, 0.063, 0.09), (0.165, -0.070, -0.58),
    )):
        r.ellipsoid(f"Rolled oat {i + 1}", (x, y, 0.153), (0.024, 0.011, 0.006),
                    oat, parent=top, rotation=(0, 0, a), segments=12)


def _moonberry_jam(r):
    glass = r.mat("Plum jam jar", "87435E", 0.49, 0.30)
    lid = r.mat("Lavender jar lid", "9678BF", 0.58, 0.22)
    emboss = r.mat("Moon label ink", "8D67B0", 0.86, 0.15)
    paper = r.mat("Vanilla paper label", "FAE2AA", 0.92, 0.14)
    stars = r.mat("Gold label speckles", "D29C55", 0.83, 0.15)
    r.box("Rounded glass jar", (0, 0, 0.162), (0.348, 0.266, 0.322), glass, 0.068)
    r.box("Square rounded lid", (0, 0, 0.328), (0.360, 0.274, 0.073), lid, 0.035)
    r.box("Vanilla label", (0, -0.133, 0.166), (0.275, 0.022, 0.148), paper, 0.010)
    _moon(r, (0, -0.148, 0.171), emboss)
    for i, (x, z, radius) in enumerate(((-0.093, 0.185, 0.008), (-0.067, 0.123, 0.006),
                                        (0.100, 0.134, 0.007), (0.077, 0.204, 0.006))):
        r.ellipsoid(f"Label speckle {i + 1}", (x, -0.148, z), (radius, 0.004, radius),
                    stars, segments=12)


def _moon(r, at, paint):
    x, y, z = at
    radius = 0.055
    start = 0.82
    arc = [(radius * cos(start + i * (tau - 2 * start) / 20),
            radius * sin(start + i * (tau - 2 * start) / 20)) for i in range(21)]
    tip_x, tip_z = arc[0]
    arc += [(tip_x - 0.031 * sin(pi * f / 10), tip_z * (2 * f / 10 - 1)) for f in range(1, 10)]
    n = len(arc)
    vertices = [(x + u, y + d, z + v) for d in (0, 0.008) for u, v in arc]
    faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    r.mesh("Embossed crescent moon", vertices, faces, paint)
