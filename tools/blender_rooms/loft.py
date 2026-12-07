"""The loft furniture and fixtures, shared by the waking and sleeping stages."""

import math

import christmas_decor


DAY = {
    "wall": "E990A9",
    "wall_relief": "F3ABC0",
    "trim": "F8C3B8",
    "floor": "EBA36F",
    "plank": "FFBD87",
    "light_plank": "FFC592",
    "dark_plank": "F5AF7E",
    "timber": "EDAE5D",
    "timber_edge": "FFCE80",
    "linen": "FFF0D6",
    "quilt": "60B6CE",
    "quilt_fold": "8CD4DE",
    "quilt_patch": "BDE8E2",
    "rug": "BA86BD",
    "rug_inset": "E5B8DB",
    "lavender": "A894CD",
    "pink": "F491A9",
    "shade": "FFD4AE",
    "bulb": "FFF5CD",
    "sky": "97DBEB",
    "sky_shape": "F4F7E0",
    "sky_accent": "FFDB76",
    "window_hill": "85CFB2",
    "window_field": "B8E2BE",
}

NIGHT = {
    "wall": "716EB7",
    "wall_relief": "8C83C6",
    "trim": "8B84B7",
    "floor": "7E689E",
    "plank": "9D82AD",
    "light_plank": "A389B3",
    "dark_plank": "967DA9",
    "timber": "8B7EBD",
    "timber_edge": "AE98D5",
    "linen": "DED6E6",
    "quilt": "7293C7",
    "quilt_fold": "97AFD9",
    "quilt_patch": "C0CCD7",
    "rug": "8C75AE",
    "rug_inset": "B497C5",
    "lavender": "9791C2",
    "pink": "C092B4",
    "shade": "F7BC92",
    "bulb": "FFD89A",
    "sky": "394A83",
    "sky_shape": "CBBFF9",
    "sky_accent": "FFF0BC",
    "window_hill": "6565A8",
    "window_field": "7579B3",
}

BED_X = 0.67
WALL_Y = 2.43
FACE_FORWARD = (math.pi / 2.0, 0.0, 0.0)


def _paints(r, night):
    colors = NIGHT if night else DAY
    glows = {"bulb": 0.75, "sky": 0.22, "sky_shape": 0.24, "sky_accent": 0.32} if night else {
        "bulb": 0.14, "sky": 0.18, "sky_shape": 0.15, "sky_accent": 0.19,
    }
    roughness = {"shade": 0.88, "linen": 0.93, "quilt": 0.95, "quilt_fold": 0.95, "quilt_patch": 0.94}
    return {
        key: r.mat("Loft " + key.replace("_", " "), color, roughness=roughness.get(key, 0.83),
                   glow=glows.get(key, 0.0))
        for key, color in colors.items()
    }


def _shell(r, p):
    r.box("Loft floor substrate", (0.0, -2.82, -0.075), (7.65, 10.6, 0.14), p["floor"], bevel=0)
    r.box("Back wall · Loft plaster", (0.0, WALL_Y, 4.0), (7.72, 0.16, 8.04), p["wall"], bevel=0.035)
    r.box("Loft baseboard", (0.0, WALL_Y - 0.12, 0.15), (7.70, 0.16, 0.30), p["trim"], bevel=0.037)
    for index in range(22):
        y = -7.93 + 0.48 * index
        edges = (-3.80, -1.88, 0.05, 2.00, 3.80) if index % 2 == 0 else (-3.80, -2.75, -0.80, 1.17, 3.11, 3.80)
        for j, (left, right) in enumerate(zip(edges, edges[1:])):
            tint = ("plank", "plank", "light_plank", "plank", "dark_plank")[(index + j * 2) % 5]
            r.box("Loft timber floorboard", ((left + right) * 0.5, y, -0.018),
                  (right - left - 0.012, 0.473, 0.045), p[tint], bevel=0.013)

    for row in range(6):
        for column in range(8):
            x = -3.45 + column * 0.94 + (row % 2) * 0.36
            z = 0.70 + row * 0.75
            if -0.26 <= x <= 2.02 and 1.88 <= z <= 4.42:
                continue
            r.ellipsoid("Wallpaper stitch", (x, WALL_Y - 0.091, z),
                        (0.043, 0.017, 0.096), p["wall_relief"], rotation=(0, 0.37, 0), segments=12)
            r.ellipsoid("Wallpaper small stitch", (x + 0.095, WALL_Y - 0.092, z + 0.049),
                        (0.027, 0.014, 0.052), p["wall_relief"], rotation=(0, -0.37, 0), segments=12)
    for x, angle in ((-2.73, -0.68), (2.74, 0.68)):
        r.box("Loft exposed gable timber", (x, WALL_Y - 0.19, 5.26), (0.23, 0.23, 3.25),
              p["trim"], bevel=0.058, rotation=(0.0, angle, 0.0))


def _bed(r, p, night):
    group = r.empty("Scalloped bed", (BED_X, 0.54, 0))
    r.box("Bed frame foundation", (0.0, 0.0, 0.33), (1.96, 2.22, 0.31), p["timber"],
          bevel=0.12, parent=group)
    r.box("Bed linen mattress", (0.0, 0.0, 0.545), (1.83, 2.01, 0.295), p["linen"],
          bevel=0.12, parent=group)
    for x in (-0.94, 0.94):
        for y in (-1.02, 1.02):
            back = y > 0
            h = 1.49 if back else 0.57
            r.box("Bed rounded corner post", (x, y, h * 0.5), (0.20, 0.21, h), p["timber"],
                  bevel=0.084, parent=group)
            r.ellipsoid("Bed post cap", (x, y, h - 0.016), (0.109, 0.113, 0.12),
                        p["timber_edge"], parent=group, segments=16)
    r.box("Bed padded headboard", (0.0, 0.96, 0.98), (1.84, 0.22, 0.81), p["timber_edge"],
          bevel=0.12, parent=group)
    r.ellipsoid("Bed scalloped top", (0.0, 0.944, 1.28), (0.88, 0.122, 0.34), p["timber_edge"],
                parent=group, segments=28)
    r.box("Bed upholstered headboard panel", (0.0, 0.817, 0.999), (1.58, 0.15, 0.63),
          p["pink"], bevel=0.072, parent=group)
    for x in (-0.37, 0.0, 0.37):
        r.ellipsoid("Bed headboard tuft", (x, 0.734, 1.04), (0.052, 0.027, 0.047),
                    p["trim"], parent=group, segments=12)
    r.box("Bed low rounded foot rail", (0.0, -1.07, 0.381), (1.84, 0.18, 0.39),
          p["timber_edge"], bevel=0.087, parent=group)
    r.box("Bed pillow", (0.0, 0.64, 0.752), (1.46, 0.62, 0.245), p["linen"], bevel=0.117,
          parent=group, rotation=(0.17, 0, -0.065))
    for x, angle in ((-0.53, -0.06), (0.52, -0.06)):
        r.box("Pillow soft stitched end", (x, 0.639, 0.84), (0.032, 0.48, 0.026), p["quilt_patch"],
              bevel=0.012, parent=group, rotation=(0.17, 0.0, angle))

    quilt = r.empty("Bed gently settling quilt", (0.0, -0.21, 0.687), parent=group)
    r.box("Quilt lofted cover", (0.0, 0.0, 0.0), (1.95, 1.55, 0.243), p["quilt"], bevel=0.117, parent=quilt)
    for x in (-0.907, 0.907):
        r.box("Quilt hanging side", (x, -0.025, -0.11), (0.18, 1.39, 0.29), p["quilt"],
              bevel=0.084, parent=quilt)
    r.box("Quilt turned-down top", (0.0, 0.64, 0.075), (1.93, 0.25, 0.15), p["quilt_fold"],
          bevel=0.071, parent=quilt)
    for row in range(2):
        for column in range(3):
            x = (column - 1) * 0.46
            y = -0.40 + row * 0.45
            rotation = (0.0, 0.0, 0.12 if (row + column) % 2 == 0 else -0.12)
            r.ellipsoid("Quilt embroidered patch", (x, y, 0.125), (0.121, 0.057, 0.012),
                        p["quilt_patch"], parent=quilt, rotation=rotation, segments=16)
    r.key(quilt, "location", [(1, 0.687), (25, 0.701 if night else 0.693), (49, 0.687),
                             (73, 0.696 if night else 0.690), (97, 0.687)], axis=2)


def _side_furniture(r, p):
    x, y = -0.83, 1.02
    r.box("Bedside cabinet case", (x, y, 0.358), (0.69, 0.73, 0.64), p["pink"], bevel=0.090)
    r.box("Bedside cabinet plinth", (x, y, 0.09), (0.73, 0.73, 0.17), p["timber"], bevel=0.067)
    r.box("Bedside cabinet top", (x, y, 0.697), (0.76, 0.77, 0.14), p["timber_edge"], bevel=0.055)
    r.box("Bedside cabinet drawer", (x, y - 0.369, 0.485), (0.56, 0.074, 0.27),
          p["trim"], bevel=0.054)
    r.ellipsoid("Bedside cabinet knob", (x, y - 0.428, 0.473), (0.071, 0.052, 0.044),
                p["timber_edge"], segments=14)
    _lamp(r, p, x, y - 0.005)

    x, y = -1.77, 1.72
    r.box("Lane wardrobe body", (x, y, 0.735), (0.85, 0.66, 1.47), p["lavender"], bevel=0.13)
    r.box("Lane wardrobe face", (x, y - 0.323, 0.751), (0.71, 0.15, 1.24),
          p["lavender"], bevel=0.092)
    r.box("Lane wardrobe carved front", (x, y - 0.40, 0.78), (0.55, 0.053, 0.95),
          p["pink"], bevel=0.026)
    r.ellipsoid("Lane wardrobe rounded knob", (x + 0.235, y - 0.447, 0.735),
                (0.052, 0.047, 0.055), p["timber_edge"], segments=14)
    r.box("Lane wardrobe rounded top", (x, y, 1.475), (0.92, 0.69, 0.16), p["trim"], bevel=0.070)
    r.box("Folded cover on wardrobe", (x, y, 1.59), (0.58, 0.38, 0.15), p["quilt_fold"], bevel=0.056)


def _lamp(r, p, x, y):
    r.ellipsoid("Lamp fat ceramic base", (x, y, 0.884), (0.182, 0.167, 0.134),
                p["timber"], segments=24)
    r.ellipsoid("Lamp round stem", (x, y, 1.024), (0.061, 0.062, 0.099),
                p["timber_edge"], segments=16)
    rings = ((0.256, 1.018), (0.266, 1.057), (0.196, 1.346), (0.170, 1.367),
             (0.156, 1.356), (0.175, 1.310), (0.235, 1.074), (0.229, 1.040), (0.256, 1.018))
    count = 28
    vertices = [
        (x + radius * math.cos(i * math.tau / count), y + radius * math.sin(i * math.tau / count), z)
        for radius, z in rings for i in range(count)
    ]
    faces = [
        (a, b, b + count, a + count)
        for row in range(len(rings) - 1) for i in range(count)
        for a, b in ((row * count + i, row * count + ((i + 1) % count)),)
    ]
    r.mesh("Lamp flared shade", vertices, faces, p["shade"], smooth=True)
    r.disc("Lamp shade lower piping", (x, y, 1.040), (0.264, 0.264, 0.021),
           p["pink"], bevel=0.012)
    r.disc("Lamp shade upper piping", (x, y, 1.352), (0.165, 0.165, 0.013),
           p["pink"], bevel=0.008)
    bulb = r.empty("Lamp breathing light", (x, y, 1.045))
    r.ellipsoid("Lamp warm diffuser", (0, 0, 0), (0.204, 0.204, 0.044),
                p["bulb"], parent=bulb, segments=24)
    r.key(bulb, "scale", [(1, 1.0), (25, 1.04), (49, 1.0), (73, 1.025), (97, 1.0)], axis=2)
    pivot = r.empty("Lamp gently moving pull chain", (x + 0.122, y - 0.19, 1.046))
    r.curve("Lamp pull cord", [(0.0, 0.0, 0.0), (0.012, -0.005, -0.068), (0.020, 0.0, -0.143)],
            0.009, p["timber_edge"], parent=pivot)
    r.ellipsoid("Lamp pull bead", (0.020, 0.0, -0.149), (0.024, 0.027, 0.041),
                p["timber_edge"], parent=pivot, segments=12)
    r.key(pivot, "rotation_euler", [(1, 0.0), (25, -0.23), (49, 0.0), (73, 0.23), (97, 0.0)], axis=1)


def _window(r, p, night, everyday, festive, december):
    x, z = 0.83, 3.00
    r.disc("Loft oval window shell", (x, 2.310, z), (1.05, 1.02, 0.117), p["timber"],
           bevel=0.084, rotation=FACE_FORWARD)
    r.disc("Loft oval window wooden trim", (x, 2.215, z), (0.980, 0.944, 0.073), p["timber_edge"],
           bevel=0.057, rotation=FACE_FORWARD)
    r.disc("Loft window deep reveal", (x, 2.153, z), (0.860, 0.828, 0.041), p["pink"],
           bevel=0.031, rotation=FACE_FORWARD)
    r.disc("Window sky · Loft oval", (x, 2.118, z), (0.802, 0.779, 0.027), p["sky"],
           bevel=0.022, rotation=FACE_FORWARD)
    r.disc("Window sun and full moon", (x + 0.22, 2.066, z + 0.19), (0.244, 0.244, 0.027),
           p["sky_accent"], bevel=0.023, rotation=FACE_FORWARD)
    if night:
        for i, (dx, dz, size) in enumerate(((-0.47, 0.16, 0.030), (-0.36, 0.38, 0.035),
                                              (-0.08, 0.48, 0.042), (0.44, -0.06, 0.024),
                                              (0.46, 0.42, 0.028), (-0.28, -0.06, 0.026))):
            star = r.empty("Window twinkle " + str(i + 1), (x + dx, 2.063, z + dz))
            r.ellipsoid("Window star point", (0, 0, 0), (size, 0.016, size * 1.24),
                        p["sky_shape"], parent=star, segments=12)
            low, high = (0.70, 1.20) if i % 2 == 0 else (1.20, 0.70)
            r.key(star, "scale", [(1, (low, 1.0, low)), (49, (high, 1.0, high)),
                                  (97, (low, 1.0, low))])
    else:
        for i, (dx, dz) in enumerate(((-0.35, 0.05), (0.23, -0.18))):
            cloud = r.empty("Window drifting cloud " + str(i + 1), (x + dx, 2.061, z + dz))
            r.ellipsoid("Rounded cloud band", (0, 0, 0), (0.20, 0.028, 0.064),
                        p["sky_shape"], parent=cloud, segments=16)
            r.ellipsoid("Rounded cloud lobe", (-0.04, -0.012, 0.046), (0.091, 0.031, 0.069),
                        p["sky_shape"], parent=cloud, segments=16)
            r.key(cloud, "location", [(1, x + dx - 0.07), (49, x + dx + 0.07), (97, x + dx - 0.07)], axis=0)
    for dx, dz, sx, sz, tint, y in (
        (-0.36, -0.385, 0.330, 0.164, "window_hill", 2.062),
        (0.29, -0.441, 0.420, 0.194, "window_hill", 2.057),
        (-0.13, -0.523, 0.426, 0.154, "window_field", 2.040),
    ):
        r.ellipsoid("Window rolling landscape", (x + dx, y, z + dz), (sx, 0.040, sz),
                    p[tint], segments=24, parent=everyday)
        snow = december["snow_shade" if tint == "window_hill" else "snow"]
        r.ellipsoid("Window snowy landscape", (x + dx, y, z + dz), (sx, 0.040, sz),
                    snow, segments=24, parent=festive)
    christmas_decor.window_pine(r, "Snowy fir", (x - 0.33, 2.05, 2.74), 0.20, december, festive)
    christmas_decor.window_pine(r, "Snowy fir", (x + 0.40, 2.045, 2.70), 0.16, december, festive)
    r.box("Loft rounded oval window sill", (x, 2.096, z - 0.869), (1.71, 0.34, 0.13),
          p["timber_edge"], bevel=0.057)


def _decor(r, p, december):
    r.disc("Loft woven floor rug", (-0.58, -1.09, 0.023), (1.15, 0.71, 0.032),
           p["rug"], bevel=0.022)
    r.disc("Loft rug center", (-0.58, -1.09, 0.043), (1.00, 0.58, 0.019),
           p["rug_inset"], bevel=0.014)
    for i in range(14):
        angle = math.tau * i / 14
        x, y = -0.58 + 1.057 * math.cos(angle), -1.09 + 0.635 * math.sin(angle)
        r.ellipsoid("Rug edge stitch", (x, y, 0.058), (0.035, 0.024, 0.008),
                    p["linen"], segments=12)

    r.box("Loft pressed-leaf frame", (-1.77, 2.276, 2.64), (0.66, 0.15, 0.86), p["timber_edge"], bevel=0.070)
    r.box("Loft pressed-leaf art card", (-1.77, 2.185, 2.64), (0.53, 0.045, 0.72), p["linen"], bevel=0.019)
    r.curve("Framed stem", [(-1.85, 2.156, 2.38), (-1.79, 2.151, 2.58), (-1.69, 2.154, 2.81)],
            0.020, p["lavender"])
    for x, z, angle in ((-1.84, 2.60, -0.67), (-1.70, 2.65, 0.68), (-1.67, 2.80, 0.37)):
        r.ellipsoid("Framed leaf", (x, 2.148, z), (0.071, 0.023, 0.103),
                    p["quilt"], rotation=(0, angle, 0), segments=16)

    pivot = r.empty("Hanging bedtime mobile", (-0.57, 1.45, 3.76))
    r.curve("Mobile suspension thread", [(0, 0, 0), (0, 0, -0.25), (0, 0, -0.49)],
            0.012, p["timber_edge"], parent=pivot)
    r.curve("Mobile curved timber arm", [(-0.37, 0, -0.61), (0, 0, -0.49), (0.37, 0, -0.59)],
            0.031, p["timber_edge"], parent=pivot)
    # In December the soft drops make way for a star and two baubles.
    drops = r.empty("EverydayDecor · mobile drops", (0, 0, 0), parent=pivot)
    ornaments = r.empty("ChristmasDecor · mobile ornaments", (0, 0, 0), parent=pivot)
    for i, (x, z, tint) in enumerate(((-0.34, -0.60, "quilt_fold"), (0.0, -0.49, "pink"),
                                     (0.34, -0.58, "linen"))):
        length = 0.32 + (i % 2) * 0.107
        r.curve("Mobile ornament thread", [(x, 0, z), (x, 0, z - length * 0.5), (x, 0, z - length)],
                0.009, p["linen"], parent=pivot)
        r.ellipsoid("Mobile soft drop", (x, 0, z - length - 0.05), (0.095, 0.048, 0.128),
                    p[tint], parent=drops, rotation=(0, (i - 1) * 0.24, 0), segments=18)
        end = z - length
        if i == 0:
            christmas_decor.star(r, "Mobile star", (x, 0, end - 0.105), 0.115, 0.052, 0.04,
                                 december["star"], parent=ornaments)
        else:
            christmas_decor.bauble(r, "Mobile bauble", (x, 0, end - 0.098), 0.085,
                                   december["holly" if i == 1 else "mint"], december["gold"], parent=ornaments)
    r.key(pivot, "rotation_euler", [(1, 0.0), (25, -0.085), (49, 0.0),
                                   (73, 0.085), (97, 0.0)], axis=1)
    r.key(pivot, "rotation_euler", [(1, 0.0), (25, 0.11), (49, 0.0),
                                   (73, -0.11), (97, 0.0)], axis=2)


def build(r, night=False):
    """Build one loft palette with shared furniture and gameplay markers."""
    p = _paints(r, night)
    december = christmas_decor.paints(r, night)
    everyday = r.empty("EverydayDecor", (0, 0, 0))
    festive = r.empty("ChristmasDecor", (0, 0, 0))
    _shell(r, p)
    _bed(r, p, night)
    _side_furniture(r, p)
    _window(r, p, night, everyday, festive, december)
    _decor(r, p, december)
    christmas_decor.loft(r, festive, december)

    # These transforms are exported as glTF nodes and read by the game.
    r.empty("PetSpot", (-0.52, -1.01, 0.075))
    r.empty("BedSleep", (BED_X, 0.73, 0.34))
    r.empty("BedHit", (BED_X, 0.56, 0.63))
    r.empty("MessA", (-0.97, -1.56, 0.04))
    r.empty("MessB", (0.41, -1.58, 0.04))
    r.empty("MessC", (0.82, -1.10, 0.0))
