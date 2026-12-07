"""Fitted market wearables for Bubbles' 1.20 m body, facing negative Y."""

from math import cos, pi, sin, tau

from outfits import _cloth, _side_ribbon


def build(r, item):
    designs = {
        "mushroomHat": _mushroom_hat,
        "leafMask": _leaf_mask,
        "aviatorGoggles": _aviator_goggles,
        "frogHood": _frog_hood,
        "snowHat": _snow_hat,
        "starlightMask": _starlight_mask,
        "cometSuit": _comet_suit,
        "dragonSuit": _dragon_suit,
    }
    designs[item](r)


def _round_profile(r, name, profile, center_y, squash, paint, center_x=0):
    segments = 32
    vertices = [
        (center_x + radius * cos(tau * i / segments),
         center_y + squash * radius * sin(tau * i / segments), height)
        for height, radius in profile
        for i in range(segments)
    ]
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(profile) - 1):
        for i in range(segments):
            a, b = row * segments + i, row * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    return r.mesh(name, vertices, faces, paint, smooth=True)


def _mushroom_hat(r):
    red = r.mat("Toadstool tomato felt", "D75358", 0.9)
    soft_red = r.mat("Toadstool bound edge", "EA7677", 0.9)
    cream = r.mat("Toadstool cream appliqué", "FFF1D4", 0.92)
    under = r.mat("Toadstool underside", "E7BC9D", 0.92)
    moss = r.mat("Toadstool adventurer scarf", "849A68", 0.93)
    _round_profile(r, "Toadstool crown", [
        (1.021, 0.161), (1.028, 0.213), (1.050, 0.238), (1.080, 0.239),
        (1.125, 0.218), (1.174, 0.176), (1.216, 0.122), (1.238, 0.054), (1.244, 0.008),
    ], -0.092, 0.77, red)
    r.ellipsoid("Mushroom underside", (0, -0.092, 1.030), (0.222, 0.169, 0.021), under)
    rim = [(0.235 * cos(tau * i / 16), -0.092 + 0.181 * sin(tau * i / 16), 1.058)
           for i in range(16)]
    r.curve("Rolled coral brim", rim, 0.009, soft_red, cyclic=True)
    for x, y, z, size, tilt in (
        (-0.129, -0.230, 1.102, 0.038, -0.47),
        (0.021, -0.248, 1.139, 0.050, 0.10),
        (0.144, -0.188, 1.136, 0.033, 0.56),
        (-0.066, -0.179, 1.204, 0.033, -0.10),
        (0.077, -0.070, 1.224, 0.031, 0.30),
        (-0.146, -0.013, 1.160, 0.038, -0.55),
        (0.045, 0.047, 1.156, 0.042, 0.15),
    ):
        r.ellipsoid("Ivory cap spot", (x, y, z), (size, 0.015, size * 0.79), cream,
                    rotation=(0.54 if y < -0.09 else -0.66, 0, tilt), segments=16)
    _side_ribbon(r, "Mushroom adventurer scarf tie", moss, z=0.453,
                 front_x=0.302, front_y=-0.457)
    _cloth(r, "Moss-green adventurer kerchief", [
        (0.308, 0.023, 0.539), (0.366, 0.147, 0.548), (0.418, 0.244, 0.546),
        (0.462, 0.309, 0.537),
    ], moss)
    r.ellipsoid("Cream trail marker pin", (0.115, -0.551, 0.421),
                (0.034, 0.014, 0.032), cream, segments=16)


def _face_depth(x, z):
    return -0.526 + 0.49 * x * x + 0.70 * (z - 0.573) ** 2


def _face_ring(r, name, side, lens, silhouette, sweep, paint, rim=None):
    # Each aperture is centered on the corresponding eye. The mesh curves along the cheeks.
    vertices = []
    segments = 32
    for radius, flare in ((silhouette, sweep), (lens, 0)):
        for i in range(segments):
            angle = tau * i / segments
            across, up = cos(angle), sin(angle)
            tip = max(0, side * across) ** 3
            x = side * 0.179 + radius[0] * across + side * flare * tip
            z = 0.646 + radius[1] * up + flare * tip * 0.75
            vertices.append((x, _face_depth(x, z), z))
    faces = [(i, (i + 1) % segments, (i + 1) % segments + segments, i + segments)
             for i in range(segments)]
    ring = r.mesh(name, vertices, faces, paint, smooth=True)
    lining = ring.modifiers.new("Soft lining thickness", "SOLIDIFY")
    lining.thickness = 0.023
    lining.offset = 0
    if rim:
        r.curve(f"{name} lining", [(x, y - 0.012, z) for x, y, z in vertices[segments::3]],
                0.011, rim, cyclic=True)


def _mask_strap(r, paint):
    for side in (-1, 1):
        r.curve("Mask side tie", [
            (side * 0.320, -0.475, 0.665), (side * 0.457, -0.272, 0.674),
            (side * 0.507, 0.015, 0.674), (side * 0.392, 0.285, 0.670),
            (side * 0.194, 0.427, 0.668), (0, 0.472, 0.665),
        ], 0.016, paint)


def _leaf_mask(r):
    leaf = r.mat("Pear leaf felt", "78B861", 0.88)
    stem = r.mat("Leaf dark green binding", "438768", 0.91)
    stitch = r.mat("Leaf vein embroidery", "B8D785", 0.91)
    _mask_strap(r, stem)
    for side in (-1, 1):
        _face_ring(r, "Leaf-shaped eye panel", side, (0.106, 0.115), (0.174, 0.149),
                   0.053, leaf, stem)
        r.curve("Embroidered leaf vein", [
            (side * x, _face_depth(x, z) - 0.015, z)
            for x, z in ((0.271, 0.773), (0.313, 0.767), (0.347, 0.751), (0.382, 0.715))
        ], 0.008, stitch)
        r.curve("Leaf vein branch", [
            (side * x, _face_depth(x, z) - 0.016, z)
            for x, z in ((0.312, 0.765), (0.331, 0.781), (0.345, 0.779))
        ], 0.006, stitch)
    r.ellipsoid("Sprig nose bridge", (0, -0.538, 0.678), (0.035, 0.016, 0.023), stem)


def _aviator_goggles(r):
    amber = r.mat("Aviator amber acetate", "E9A94B", 0.61, 0.31)
    butter = r.mat("Aviator polished cream lining", "FFE0A3", 0.6, 0.26)
    leather = r.mat("Aviator chestnut straps", "945A45", 0.86)
    copper = r.mat("Aviator copper snaps", "D28B57", 0.67, 0.26)
    _mask_strap(r, leather)
    for side in (-1, 1):
        _face_ring(r, "Open aviator eyepiece", side, (0.104, 0.115), (0.154, 0.151),
                   0.0, amber, butter)
        r.box("Clipped goggle strap buckle", (side * 0.332, -0.475, 0.648),
              (0.048, 0.031, 0.060), leather, 0.012, rotation=(0, 0, side * 0.48))
        r.ellipsoid("Copper temple snap", (side * 0.335, -0.498, 0.650),
                    (0.015, 0.008, 0.015), copper, segments=12)
    r.curve("Padded aviator bridge", [(-0.047, -0.53, 0.651), (0, -0.541, 0.676),
            (0.047, -0.53, 0.651)], 0.019, leather)


def _hood(r, name, paint, binding, crest=0):
    # The first ring is the face opening. Across the rear the hood narrows clear of the tail.
    sections = [
        (0.405, 0.391, 0.958 + crest, -0.518),
        (0.457, 0.365, 1.029 + crest, -0.371),
        (0.508, 0.348, 1.074 + crest, -0.184),
        (0.534, 0.372, 1.085 + crest, 0.033),
        (0.484, 0.348, 1.020 + crest, 0.220),
        (0.371, 0.363, 0.937 + crest, 0.373),
        (0.246, 0.424, 0.843 + crest, 0.484),
        (0.112, 0.512, 0.740 + crest, 0.518),
    ]
    vertices = []
    columns = 32
    for index, (wide, bottom, top, back) in enumerate(sections):
        for i in range(columns):
            angle = tau * i / columns
            x = wide * cos(angle)
            z = (top + bottom + (top - bottom) * sin(angle)) * 0.5
            # Bring the lip forward at the cheeks and open the crown around the ears.
            aft = (0.57 * x * x + 1.30 * max(z - 0.58, 0) ** 2) * max(0, 1 - index / 4)
            vertices.append((x, back + aft, z))
    faces = []
    for j in range(len(sections) - 1):
        for i in range(columns):
            a, b = j * columns + i, j * columns + (i + 1) % columns
            faces.append((a, a + columns, b + columns, b))
    faces.append(tuple(reversed(range(len(vertices) - columns, len(vertices)))))
    shell = r.mesh(name, vertices, faces, paint, smooth=True)
    seam = shell.modifiers.new("Padded hood lining", "SOLIDIFY")
    seam.thickness = 0.015
    seam.offset = 0
    r.curve("Soft face opening welt", vertices[:columns:2], 0.020, binding, cyclic=True)


def _frog_hood(r):
    green = r.mat("Frog spearmint fleece", "71C392", 0.94)
    seam = r.mat("Frog spring green binding", "95D59D", 0.87)
    pistachio = r.mat("Frog eye pistachio cloth", "AFDE86", 0.86)
    cream = r.mat("Frog oval cream appliqué", "FFF2BA", 0.85)
    dark = r.mat("Frog dark green stitch", "336D62", 0.88)
    _hood(r, "Open-face frog hoodie", green, seam, crest=-0.009)
    for side in (-1, 1):
        x = side * 0.255
        r.ellipsoid("Raised frog eye sleeve", (x, -0.186, 1.056),
                    (0.124, 0.114, 0.117), green, segments=24)
        r.ellipsoid("Frog eye patch", (x, -0.280, 1.081),
                    (0.081, 0.030, 0.080), pistachio, segments=20)
        r.ellipsoid("Frog eye stitch", (x, -0.308, 1.086),
                    (0.036, 0.011, 0.042), dark, segments=16)
        r.ellipsoid("Frog eye stitch glint", (x + 0.012, -0.318, 1.105),
                    (0.014, 0.006, 0.014), cream, segments=12)
    r.ellipsoid("Rounded frog hood clasp", (0, -0.54, 0.413),
                (0.060, 0.021, 0.030), pistachio, segments=16)
    _emblem(r, "Frog scout lily compass", (0, -0.56, 0.414), 0.024, cream,
            points=4, inset=0.43)


def _snow_hat(r):
    blue = r.mat("Frost blue beanie wool", "79BAE1", 0.98)
    cuff = r.mat("Icy beanie ribbing", "ACDEF4", 0.96)
    pale = r.mat("Snow puff pale wool", "EBF7FA", 0.98)
    stitch = r.mat("Blue rib piping", "8DC6E8", 0.95)
    _round_profile(r, "Tapered snow beanie", [
        (1.010, 0.158), (1.037, 0.203), (1.103, 0.202), (1.176, 0.166),
        (1.228, 0.122), (1.269, 0.073), (1.277, 0.013),
    ], -0.098, 0.76, blue, center_x=-0.018)
    r.ellipsoid("Folded snow hat cuff", (-0.018, -0.098, 1.045),
                (0.220, 0.166, 0.050), cuff, segments=26)
    for index in range(16):
        angle = tau * index / 16
        x, y = 0.211 * cos(angle), 0.159 * sin(angle)
        r.curve("Raised cuff rib", [
            (-0.018 + 0.946 * x, -0.098 + 0.946 * y, 1.016),
            (-0.018 + 1.034 * x, -0.098 + 1.034 * y, 1.044),
            (-0.018 + 0.952 * x, -0.098 + 0.952 * y, 1.076),
        ], 0.007, stitch)
    r.ellipsoid("Snowball pompom", (-0.040, -0.093, 1.306), (0.091, 0.086, 0.086),
                pale, segments=22)
    for angle in (0.1, 1.3, 2.6, 3.7, 4.8, 5.7):
        r.ellipsoid("Tiny wool tuft", (-0.04 + 0.063 * cos(angle), -0.093 + 0.063 * sin(angle), 1.317),
                    (0.038, 0.036, 0.042), pale, segments=14)


def _emblem(r, name, center, radius, paint, points=5, inset=0.48, tilt=0):
    x, y, z = center
    vertices = [
        (x + cos(tilt + pi / 2 + pi * i / points) * radius * size, y,
         z + sin(tilt + pi / 2 + pi * i / points) * radius * size)
        for i, size in enumerate((1, inset) * points)
    ]
    star = r.mesh(name, vertices, [tuple(range(len(vertices)))], paint)
    thickness = star.modifiers.new("Enamel pin thickness", "SOLIDIFY")
    thickness.thickness = 0.012
    r._bevel(star, 0.004)


def _starlight_mask(r):
    navy = r.mat("Starlight ink-blue velvet", "41456F", 0.88)
    indigo = r.mat("Starlight dusk edging", "66629A", 0.88)
    gold = r.mat("Starlight warm gold piping", "EBC878", 0.62, 0.30)
    cream = r.mat("Starlight small pale stars", "FFF0B8", 0.66)
    _mask_strap(r, indigo)
    for side in (-1, 1):
        _face_ring(r, "Starlight winged eye panel", side, (0.108, 0.112), (0.179, 0.149),
                   0.069, navy, gold)
        _emblem(r, "Gold constellation star", (side * 0.289, -0.467, 0.767), 0.034, gold,
                points=4, inset=0.36, tilt=side * 0.12)
        _emblem(r, "Quiet constellation spark", (side * 0.362, -0.435, 0.736), 0.024, cream,
                points=4, inset=0.36)
        r.curve("Gold swept outer edge", [
            (side * x, _face_depth(x, z) - 0.013, z)
            for x, z in ((0.290, 0.605), (0.341, 0.638), (0.381, 0.673), (0.404, 0.700))
        ], 0.008, gold)
    r.ellipsoid("Rounded gilded bridge", (0, -0.534, 0.674), (0.044, 0.016, 0.025), gold,
                segments=16)


def _comet_suit(r):
    cream = r.mat("Comet warm ceramic white", "F4F0DA", 0.77)
    indigo = r.mat("Comet pocket blue", "517AAB", 0.82)
    orange = r.mat("Comet coral safety orange", "E98A56", 0.78)
    cyan = r.mat("Comet muted sea blue", "86C7CA", 0.74)
    _cloth(r, "Comet explorer flight jacket", [
        (0.127, 0.262, 0.420), (0.170, 0.331, 0.461), (0.241, 0.373, 0.518),
        (0.334, 0.389, 0.548), (0.419, 0.369, 0.548), (0.472, 0.322, 0.539),
    ], cream, indigo)
    _side_ribbon(r, "Comet padded waist belt", indigo, z=0.301, front_x=0.349, front_y=-0.436)
    _cloth(r, "Comet wide flight belt", [(0.271, 0.358, 0.538), (0.319, 0.375, 0.557)],
           indigo, cyan)
    r.box("Comet belt buckle", (0, -0.563, 0.299), (0.089, 0.026, 0.063), orange, 0.015)
    r.ellipsoid("Comet enamel mission patch", (-0.180, -0.526, 0.407),
                (0.057, 0.014, 0.051), indigo, rotation=(0, 0, -0.18), segments=18)
    _emblem(r, "Four-point comet badge", (-0.180, -0.544, 0.408), 0.033, orange,
            points=4, inset=0.35, tilt=0.30)
    r.curve("Comet helmet radio band", [(-0.424, -0.087, 0.812), (-0.313, -0.067, 0.933),
            (-0.152, -0.036, 1.014), (0, -0.026, 1.036), (0.152, -0.036, 1.014),
            (0.313, -0.067, 0.933), (0.424, -0.087, 0.812)], 0.018, cream)
    r.curve("Comet short radio aerial", [(0, -0.030, 1.033), (-0.013, -0.031, 1.115),
            (-0.046, -0.028, 1.191)], 0.018, indigo)
    r.ellipsoid("Comet orange antenna tip", (-0.046, -0.028, 1.196),
                (0.041, 0.039, 0.040), orange, segments=16)
    r.box("Comet pack body", (0, 0.466, 0.483), (0.418, 0.223, 0.328), cyan, 0.052)
    for side in (-1, 1):
        r.ellipsoid("Comet rounded radio earcup", (side * 0.423, -0.092, 0.805),
                    (0.057, 0.066, 0.079), cyan, rotation=(0, side * 0.29, 0), segments=18)
        r.ellipsoid("Comet earcup seal", (side * 0.455, -0.111, 0.803),
                    (0.031, 0.053, 0.058), indigo, rotation=(0, side * 0.29, 0), segments=16)
        r.ellipsoid("Comet shoulder pad", (side * 0.379, -0.372, 0.449),
                    (0.077, 0.067, 0.062), orange, rotation=(0, side * 0.42, 0), segments=18)
        tank_x = side * 0.219
        r.ellipsoid("Rounded exploration tank", (tank_x, 0.498, 0.479),
                    (0.098, 0.125, 0.178), cream, segments=20)
        r.disc("Orange tank collar", (tank_x, 0.504, 0.380), (0.088, 0.113, 0.031),
               orange, bevel=0.008)


def _dragon_suit(r):
    teal = r.mat("Dragon peacock fleece", "58A8A2", 0.94)
    dark = r.mat("Dragon deep teal binding", "418484", 0.92)
    soft = r.mat("Dragon buttercream belly", "F3CD80", 0.90)
    orange = r.mat("Dragon toasted orange spikes", "DB955B", 0.89)
    wing = r.mat("Dragon lagoon wing lining", "82C7BD", 0.90)
    _hood(r, "Dragon hoodie with wide face opening", teal, dark, crest=0.033)
    for height, depth, size in ((1.078, -0.206, 0.063), (1.140, -0.047, 0.078),
                                (1.139, 0.112, 0.072), (1.077, 0.268, 0.060),
                                (0.973, 0.391, 0.048)):
        r.ellipsoid("Padded dragon crest scale", (0, depth, height),
                    (size * 0.53, size * 0.88, size), orange,
                    rotation=(-0.34, 0, 0), segments=15)
    for side in (-1, 1):
        r.ellipsoid("Soft dragon horn", (side * 0.296, -0.070, 1.115),
                    (0.062, 0.074, 0.126), soft, rotation=(0.12, side * 0.29, 0), segments=18)
        r.ellipsoid("Rounded dragon wing", (side * 0.400, 0.458, 0.420),
                    (0.143, 0.054, 0.181), dark, rotation=(0.10, side * 0.52, 0), segments=20)
        r.ellipsoid("Inset lagoon wing panel", (side * 0.431, 0.412, 0.445),
                    (0.112, 0.022, 0.143), wing, rotation=(0.10, side * 0.52, 0), segments=18)
    _cloth(r, "Dragon soft belly vest", [
        (0.172, 0.205, 0.465), (0.225, 0.285, 0.517), (0.305, 0.310, 0.547),
        (0.381, 0.288, 0.550), (0.455, 0.247, 0.544),
    ], soft, teal)
    for width, height in ((0.17, 0.244), (0.22, 0.310), (0.19, 0.371)):
        r.curve("Dragon belly quilt seam", [(-width, -0.520, height + 0.008),
                (0, -0.562, height), (width, -0.520, height + 0.008)], 0.006, orange)
