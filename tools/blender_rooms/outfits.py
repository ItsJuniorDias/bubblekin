"""Original wearable Blender geometry fitted to Bubblekin's 1.20 m standing pose."""

from math import cos, pi, sin, sqrt, tau


BODY_WIDTH = 0.565


def build(r, item):
    outfits = {
        "sproutBandana": _sprout_bandana,
        "bakerApron": _baker_apron,
        "cloudCap": _cloud_cap,
        "beeSuit": _bee_suit,
        "moonCape": _moon_cape,
        "partyCrown": _party_crown,
    }
    outfits[item](r)


def _front_y(x, depth):
    return -depth * sqrt(1 - (x / BODY_WIDTH) ** 2)


def _cloth(r, name, rows, paint, edging=None):
    columns = 12
    vertices = []
    for z, width, depth in rows:
        for column in range(columns + 1):
            x = width * (2 * column / columns - 1)
            vertices.append((x, _front_y(x, depth), z))
    step = columns + 1
    faces = []
    for row in range(len(rows) - 1):
        for column in range(columns):
            a = row * step + column
            faces.append((a, a + 1, a + step + 1, a + step))
    panel = r.mesh(name, vertices, faces, paint, smooth=True)
    thickness = panel.modifiers.new("Bound cloth thickness", "SOLIDIFY")
    thickness.thickness = 0.014
    thickness.offset = 0
    if edging:
        perimeter = list(vertices[:step:3])
        perimeter.extend(vertices[(i + 1) * step - 1] for i in range(1, len(rows) - 1))
        perimeter.extend(vertices[-1:-step - 1:-3])
        perimeter.extend(vertices[i * step] for i in range(len(rows) - 2, 0, -1))
        r.curve(f"{name} sewn edge", perimeter, 0.008, edging, cyclic=True)


def _side_ribbon(r, name, paint, z=0.46, front_x=0.34, front_y=-0.436):
    for side in (-1, 1):
        r.curve(name, [
            (side * front_x, front_y, z), (side * 0.493, -0.251, z + 0.012),
            (side * 0.581, 0.008, z + 0.016), (side * 0.485, 0.274, z + 0.025),
            (side * 0.207, 0.526, z + 0.012), (0, 0.543, z - 0.012),
        ], 0.022, paint)


def _bow(r, name, at, primary, knot, scale=1.0):
    bow = r.empty(name, at)
    for side in (-1, 1):
        r.ellipsoid("Rounded ribbon loop", (side * 0.060 * scale, 0, 0.009 * scale),
                    (0.070 * scale, 0.029 * scale, 0.048 * scale), primary, parent=bow,
                    rotation=(0, side * 0.29, 0), segments=18)
        r.box("Ribbon swallowtail", (side * 0.039 * scale, 0.004 * scale, -0.045 * scale),
              (0.037 * scale, 0.019 * scale, 0.071 * scale), primary, 0.009 * scale, parent=bow,
              rotation=(0, -side * 0.35, 0))
    r.ellipsoid("Soft ribbon knot", (0, -0.019 * scale, 0),
                (0.028 * scale, 0.027 * scale, 0.027 * scale), knot, parent=bow, segments=14)


def _sprout_bandana(r):
    mint = r.mat("Mint bandana cotton", "83CEAB", 0.88)
    hem = r.mat("Sprout bandana piping", "BCE9BE", 0.90)
    dark = r.mat("Leaf green bandana fastener", "549B72", 0.83)
    green = r.mat("Sprout leaf enamel", "6FBA70", 0.70, 0.24)
    yellow = r.mat("Buttercream sprout pin", "FFE398", 0.58, 0.27)
    _side_ribbon(r, "Mint bandana tie", mint, z=0.456, front_x=0.372, front_y=-0.400)
    _cloth(r, "Pointed mint pet bandana", [
        (0.249, 0.018, 0.528), (0.270, 0.064, 0.535), (0.315, 0.145, 0.542),
        (0.367, 0.230, 0.543), (0.423, 0.307, 0.541), (0.473, 0.374, 0.537),
    ], mint, hem)
    _bow(r, "Bandana back knot", (0, 0.551, 0.448), mint, dark, 0.68)
    pin = r.empty("Sprout pin", (-0.115, -0.538, 0.414))
    r.ellipsoid("Pin pale enamel backing", (0, 0, 0), (0.064, 0.013, 0.058),
                yellow, parent=pin, segments=16)
    r.curve("Pin sprout stem", [(-0.005, -0.014, -0.024), (-0.002, -0.016, 0.003),
            (0.005, -0.015, 0.020)], 0.005, dark, parent=pin)
    for side in (-1, 1):
        r.ellipsoid("Pin rounded sprout leaf", (side * 0.020, -0.014, 0.015),
                    (0.029, 0.009, 0.012), green, parent=pin,
                    rotation=(0, -side * 0.51, 0), segments=12)


def _baker_apron(r):
    cream = r.mat("Baker apron cream linen", "FFE3B7", 0.94)
    peach = r.mat("Baker apron apricot tape", "E99A79", 0.92)
    pocket = r.mat("Baker apron soft peach pocket", "F7AA89", 0.92)
    stitch = r.mat("Baker apron pale thread", "FFF1CF", 0.95)
    _side_ribbon(r, "Baker apron upper ties", peach, z=0.454, front_x=0.218, front_y=-0.493)
    _side_ribbon(r, "Baker apron waist ties", cream, z=0.338, front_x=0.316, front_y=-0.469)
    _cloth(r, "Baker apron bib and skirt", [
        (0.130, 0.309, 0.435), (0.145, 0.337, 0.469), (0.212, 0.340, 0.503),
        (0.290, 0.326, 0.541), (0.341, 0.312, 0.544), (0.372, 0.232, 0.543),
        (0.454, 0.207, 0.540), (0.470, 0.192, 0.532),
    ], cream, peach)
    _cloth(r, "Baker apron patch pocket", [
        (0.201, 0.111, 0.533), (0.216, 0.145, 0.549),
        (0.258, 0.151, 0.562), (0.303, 0.151, 0.565),
    ], pocket, stitch)
    r.curve("Apron pocket flour stitch", [(-0.023, -0.568, 0.258), (0.006, -0.572, 0.237),
            (0.035, -0.565, 0.256)], 0.005, stitch)
    for side in (-1, 1):
        r.ellipsoid("Apron bib button", (side * 0.166, -0.518, 0.439), (0.023, 0.012, 0.022),
                    peach, segments=14)
    _bow(r, "Baker apron back tie", (0, 0.550, 0.328), peach, cream, 0.68)


def _cloud_cap(r):
    sky = r.mat("Sky blue beret wool", "83BDE7", 0.93)
    pastel = r.mat("Cloud cap pale blue trim", "ABDFF4", 0.92)
    foam = r.mat("Cloud cap cotton peaks", "DBF2FB", 0.93)
    bow = r.mat("Blue cloud bow satin", "A1D2F1", 0.72)
    hat = r.empty("Soft cloud beret", (-0.033, -0.100, 1.040))
    hat.rotation_euler = (0.05, -0.12, -0.08)
    r.disc("Cloud beret band", (0, -0.012, -0.013), (0.229, 0.153, 0.029), sky,
           0.022, parent=hat)
    r.ellipsoid("Cloud beret crown", (0, 0.003, 0.039), (0.231, 0.171, 0.075), pastel,
                parent=hat, segments=24)
    for i, (x, y, z, rx, rz) in enumerate((
        (-0.112, -0.043, 0.072, 0.091, 0.058),
        (-0.016, -0.018, 0.109, 0.112, 0.079),
        (0.098, -0.035, 0.079, 0.094, 0.061),
    )):
        r.ellipsoid(f"Cloud beret puff {i + 1}", (x, y, z), (rx, 0.104, rz), foam, parent=hat,
                    segments=20)
    r.ellipsoid("Beret cloth nub", (-0.034, 0.033, 0.180), (0.032, 0.028, 0.021), sky,
                parent=hat, segments=16)
    _bow(r, "Blue cloud neck bow", (0.008, -0.535, 0.443), bow, pastel, 0.83)


def _bee_suit(r):
    honey = r.mat("Bee vest butter yellow", "F9C962", 0.88)
    chocolate = r.mat("Bee vest cocoa stripes", "83583F", 0.91)
    seam = r.mat("Bee vest cream edge", "FFE3A2", 0.89)
    wing = r.mat("Bee wings pale mint silk", "BBE7DE", 0.76, 0.22)
    vein = r.mat("Bee wings mint stitch", "89C4B9", 0.86)
    _side_ribbon(r, "Bee vest collar", seam, z=0.454, front_x=0.317, front_y=-0.454)
    _cloth(r, "Butter yellow bee vest", [
        (0.163, 0.291, 0.467), (0.189, 0.349, 0.499), (0.251, 0.371, 0.538),
        (0.342, 0.385, 0.545), (0.404, 0.357, 0.543), (0.470, 0.312, 0.536),
    ], honey, seam)
    _cloth(r, "Bee vest lower cocoa stripe", [
        (0.214, 0.359, 0.525), (0.247, 0.368, 0.547), (0.267, 0.373, 0.552),
    ], chocolate)
    _cloth(r, "Bee vest upper cocoa stripe", [
        (0.322, 0.382, 0.553), (0.356, 0.379, 0.557), (0.374, 0.372, 0.555),
    ], chocolate)
    for side in (-1, 1):
        wings = r.empty("Bee wing pair", (side * 0.434, 0.454, 0.665))
        r.ellipsoid("Large bee wing", (side * 0.108, 0, 0.112), (0.111, 0.041, 0.202), wing,
                    parent=wings, rotation=(0.23, side * 0.56, 0.13), segments=22)
        r.ellipsoid("Small bee wing", (side * 0.116, 0.024, -0.045), (0.091, 0.036, 0.144), wing,
                    parent=wings, rotation=(0.06, side * 0.95, 0.09), segments=18)
        r.curve("Short bee-wing stitch", [(side * 0.045, -0.046, 0.013),
                (side * 0.102, -0.044, 0.103), (side * 0.171, -0.033, 0.166)], 0.007, vein, parent=wings)
        r.ellipsoid("Bee vest snap", (side * 0.091, -0.549, 0.425), (0.023, 0.011, 0.023),
                    seam, segments=14)


def _moon_cape(r):
    violet = r.mat("Moon cape dark violet velvet", "65549D", 0.92)
    lilac = r.mat("Moon cape lavender hem", "A585D3", 0.92)
    gold = r.mat("Moon cape gold enamel", "F8D985", 0.60, 0.25)
    cream = r.mat("Moon cape star embroidery", "F5D6A7", 0.90)
    rows = (
        (0.082, 0.618, 0.549, 0.184), (0.129, 0.598, 0.549, 0.150),
        (0.245, 0.543, 0.565, 0.147), (0.359, 0.493, 0.556, 0.168),
        (0.449, 0.434, 0.542, 0.202), (0.512, 0.361, 0.521, 0.230),
    )
    columns = 20
    vertices = []
    for row, (z, width, center_y, edge_y) in enumerate(rows):
        for column in range(columns + 1):
            u = 2 * column / columns - 1
            y = edge_y + (center_y - edge_y) * (1 - u ** 2)
            y += sin(u * 3 * pi) * 0.018 * (1 - row / len(rows))
            vertices.append((u * width, y, z + 0.029 * u ** 2))
    faces = []
    stride = columns + 1
    for row in range(len(rows) - 1):
        for column in range(columns):
            a = row * stride + column
            faces.append((a, a + stride, a + stride + 1, a + 1))
    cloak = r.mesh("Flared velvet cape", vertices, faces, violet, smooth=True)
    thickness = cloak.modifiers.new("Cape lining thickness", "SOLIDIFY")
    thickness.thickness = 0.024
    thickness.offset = 0
    r.curve("Cape gold-lined lower seam", vertices[:stride:2], 0.012, lilac)
    for side, col in ((-1, 0), (1, columns)):
        edge = vertices[col::stride]
        r.curve("Cape velvet front edging", edge, 0.015, lilac)
        r.curve("Cape shoulder strap", [
            (side * 0.349, 0.229, 0.538), (side * 0.510, 0.018, 0.512),
            (side * 0.434, -0.354, 0.480), (side * 0.180, -0.488, 0.441),
            (0, -0.536, 0.415),
        ], 0.023, violet)
        for i, (x, y, z) in enumerate(((0.562, 0.177, 0.136), (0.517, 0.179, 0.253), (0.483, 0.199, 0.333))):
            r.ellipsoid(f"Cape embroidered star core {i + 1}", (side * x, y, z),
                        (0.026, 0.011, 0.019), cream, segments=12)
            r.ellipsoid(f"Cape embroidered star upright {i + 1}", (side * x, y - 0.007, z),
                        (0.014, 0.009, 0.029), gold, segments=12)
    _crescent(r, "Crescent cape brooch", (0, -0.551, 0.423), gold)


def _crescent(r, name, at, paint):
    x, y, z = at
    radius = 0.062
    first_angle = 0.83
    outline = [(radius * cos(first_angle + i * (tau - 2 * first_angle) / 18),
                radius * sin(first_angle + i * (tau - 2 * first_angle) / 18)) for i in range(19)]
    tip_x, tip_z = outline[0]
    outline.extend((tip_x - 0.039 * sin(i * pi / 10), tip_z * (i / 5 - 1)) for i in range(1, 10))
    count = len(outline)
    vertices = [(x + u, y + depth, z + h) for depth in (0, 0.020) for u, h in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count, 2 * count)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, i + count, j + count, j))
    mesh = r.mesh(name, vertices, faces, paint)
    rounded = mesh.modifiers.new("Rounded enamel rim", "BEVEL")
    rounded.width = 0.006
    rounded.segments = 3


def _party_crown(r):
    plum = r.mat("Party crown plum ribbon", "97558C", 0.83)
    rose = r.mat("Party crown soft rose felt", "E89CAD", 0.90)
    gold = r.mat("Party crown amber jewels", "F9CF80", 0.72, 0.23)
    satin = r.mat("Party collar cherry-pink satin", "D7809D", 0.78)
    cream = r.mat("Party collar pale satin ribbons", "FAD6BC", 0.79)
    crown = r.empty("Party crown between the ears", (0.012, -0.124, 1.033))
    crown.rotation_euler = (0.09, 0.09, -0.10)
    n = 40
    vertices = []
    top_points = []
    for ring in range(4):
        for i in range(n):
            theta = i * tau / n
            peak = (0.5 + 0.5 * cos((theta + pi / 2) * 5)) ** 1.45
            lever = 0.064 + 0.095 * peak
            shoulder = 0.005 if ring in (1, 2) else 0
            inset = 0.019 if ring >= 2 else 0
            z = lever if ring in (1, 2) else 0
            point = ((0.177 + shoulder - inset) * cos(theta),
                     (0.121 + shoulder - inset) * sin(theta), z)
            vertices.append(point)
            if ring == 1 and i % 8 == 6:
                top_points.append(point)
    faces = []
    for ring in range(4):
        for i in range(n):
            a = ring * n + i
            b = ring * n + (i + 1) % n
            faces.append((a, b, (b + n) % (4 * n), (a + n) % (4 * n)))
    wall = r.mesh("Rounded five-point party crown", vertices, faces, rose, parent=crown, smooth=True)
    rounded = wall.modifiers.new("Soft crown tip bevel", "BEVEL")
    rounded.width = 0.008
    rounded.segments = 3
    band = [(0.182 * cos(i * tau / 20), 0.126 * sin(i * tau / 20), 0.022) for i in range(20)]
    r.curve("Plum crown band", band, 0.020, plum, parent=crown, cyclic=True)
    for point in top_points:
        r.ellipsoid("Crown tip amber bead", point, (0.023, 0.023, 0.024), gold,
                    parent=crown, segments=14)
    r.ellipsoid("Front crown jewel", (0, -0.129, 0.072), (0.035, 0.016, 0.036), gold, parent=crown,
                rotation=(0.04, 0.04, 0), segments=18)
    _side_ribbon(r, "Pink party collar ribbon", satin, z=0.462, front_x=0.340, front_y=-0.447)
    _cloth(r, "Party collar front ruffle", [
        (0.305, 0.189, 0.544), (0.329, 0.263, 0.549), (0.375, 0.320, 0.549),
        (0.438, 0.343, 0.541), (0.473, 0.340, 0.537),
    ], satin, cream)
    for i, (x, z) in enumerate(((-0.222, 0.383), (-0.115, 0.373), (0, 0.373), (0.115, 0.374), (0.222, 0.385))):
        r.ellipsoid(f"Party collar garland stitch {i + 1}", (x, _front_y(x, 0.559), z),
                    (0.031, 0.010, 0.044), rose if i % 2 else cream,
                    rotation=(0, -x * 1.4, 0), segments=16)
    _bow(r, "Party collar bow", (0, -0.552, 0.439), plum, gold, 0.66)
