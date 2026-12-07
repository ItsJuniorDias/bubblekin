"""Editable Christmas treats for Bubblekin's shop and kitchen plates."""

from math import cos, pi, sin, tau

from food_bakery import _profile, _slab


def build(r, item):
    recipes = {
        "gingerbreadCookie": _gingerbread,
        "peppermintCocoa": _cocoa,
        "yuleLog": _yule_log,
    }
    recipes[item](r)


def _gingerbread(r):
    edge = r.mat("Gingerbread toasted edge", "9D5535", 0.87)
    dough = r.mat("Gingerbread spiced crumb", "BF7748", 0.86)
    icing = r.mat("Vanilla royal icing", "FFF0D6", 0.75)
    red = r.mat("Cranberry candy buttons", "D94F58", 0.65, 0.22)
    pink = r.mat("Strawberry sugar cheeks", "ED9A89", 0.79)
    green = r.mat("Pistachio sugar bow", "7FA76B", 0.73)
    chocolate = r.mat("Dark chocolate piping", "60372D", 0.80)
    crumb = r.mat("Cinnamon speckles", "A86642", 0.93)
    cookie = r.empty("Gingerbread cookie plate pose", (0, 0, 0.076))
    cookie.rotation_euler = (0.32, 0, -0.12)

    left = (
        (0, 0.230), (-0.039, 0.222), (-0.072, 0.201), (-0.092, 0.168),
        (-0.095, 0.135), (-0.081, 0.103), (-0.061, 0.081), (-0.105, 0.072),
        (-0.151, 0.058), (-0.189, 0.037), (-0.203, 0.013), (-0.199, -0.013),
        (-0.180, -0.034), (-0.151, -0.038), (-0.105, -0.022), (-0.081, -0.016),
        (-0.081, -0.060), (-0.095, -0.097), (-0.118, -0.151), (-0.128, -0.188),
        (-0.119, -0.216), (-0.095, -0.230), (-0.066, -0.226), (-0.046, -0.211),
        (-0.025, -0.156), (-0.013, -0.131), (0, -0.126),
    )
    outline = left + tuple((-x, y) for x, y in reversed(left[1:-1]))
    _slab(r, "Cookie cutter silhouette", outline, 0, 0.055, edge, 0.013, cookie)
    inside = [(x * 0.963, y * 0.969) for x, y in outline]
    _slab(r, "Inset browned cookie face", inside, 0.041, 0.064, dough, 0.010, cookie)

    for side in (-1, 1):
        r.ellipsoid("Chocolate dot eye", (side * 0.030, 0.159, 0.067),
                    (0.010, 0.012, 0.007), chocolate, parent=cookie, segments=14)
        r.ellipsoid("Tiny icing catchlight", (side * 0.030 - 0.002, 0.162, 0.073),
                    (0.003, 0.003, 0.002), icing, parent=cookie, segments=10)
        r.ellipsoid("Rosy sugar cheek", (side * 0.053, 0.134, 0.066),
                    (0.013, 0.007, 0.0035), pink, parent=cookie, segments=14)
        r.ellipsoid("Green icing bow loop", (side * 0.022, 0.064, 0.067),
                    (0.023, 0.011, 0.0065), green, parent=cookie,
                    rotation=(0, 0, side * 0.29), segments=16)
        r.curve("Piped icing cuff", [(side * x, y, 0.066) for x, y in (
            (0.157, 0.044), (0.149, 0.027), (0.160, 0.014), (0.156, -0.005),
            (0.164, -0.023),
        )], 0.0055, icing, parent=cookie)
        r.curve("Piped icing ankle", [(side * x, y, 0.066) for x, y in (
            (0.048, -0.162), (0.066, -0.177), (0.082, -0.171), (0.101, -0.183),
            (0.113, -0.175),
        )], 0.0055, icing, parent=cookie)
    r.curve("Piped icing smile", [(-0.026, 0.135, 0.066), (-0.016, 0.121, 0.066),
            (0, 0.116, 0.066), (0.016, 0.121, 0.066), (0.026, 0.135, 0.066)],
            0.0055, icing, parent=cookie)
    for y, paint, size in ((0.064, green, 0.011), (0.012, red, 0.012),
                            (-0.039, red, 0.012), (-0.090, red, 0.012)):
        r.ellipsoid("Glossy icing drop", (0, y, 0.068), (size, size, 0.008),
                    paint, parent=cookie, segments=14)
    for x, y in ((-0.044, 0.189), (0.052, 0.181), (-0.063, 0.153), (0.029, 0.207),
                 (-0.053, -0.032), (0.041, -0.067), (-0.091, -0.139), (0.081, -0.121)):
        r.ellipsoid("Toasted spice fleck", (x, y, 0.064), (0.0045, 0.003, 0.0015),
                    crumb, parent=cookie, segments=8)


def _cocoa(r):
    glaze = r.mat("Cranberry mug glaze", "BB4557", 0.49, 0.28)
    ceramic = r.mat("Ivory ceramic trim and snowflake", "F7DEC6", 0.52, 0.22)
    cocoa = r.mat("Rich melted cocoa", "7E4B40", 0.61, 0.25)
    cream = r.mat("Soft vanilla whipped cream", "FFF0D9", 0.75, 0.21)
    sugar = r.mat("Peppermint candy white", "FFF6E8", 0.52, 0.24)
    stripe = r.mat("Peppermint candy red", "D84B58", 0.53, 0.24)
    _profile(r, "Hollow rolled-rim cranberry mug", [
        (0.004, 0.111, 0), (0.011, 0.125, 0), (0.030, 0.136, 0),
        (0.069, 0.145, 0), (0.154, 0.152, 0), (0.229, 0.152, 0),
        (0.247, 0.147, 0), (0.250, 0.137, 0), (0.240, 0.129, 0),
        (0.187, 0.132, 0), (0.070, 0.125, 0), (0.039, 0.111, 0),
    ], glaze)
    r.curve("Rounded cocoa mug handle", [(0.141, 0, 0.205), (0.190, 0, 0.220),
            (0.234, 0, 0.198), (0.244, 0, 0.155), (0.220, 0, 0.108),
            (0.181, 0, 0.085), (0.140, 0, 0.077)], 0.024, glaze)
    r.curve("Pale rolled mug lip", [(0.141 * cos(a), 0.141 * sin(a), 0.247)
            for a in (i * tau / 28 for i in range(28))], 0.010, ceramic, cyclic=True)
    r.curve("Pale mug foot stripe", [(0.132 * cos(a), 0.132 * sin(a), 0.021)
            for a in (i * tau / 28 for i in range(28))], 0.006, ceramic, cyclic=True)
    r.disc("Cocoa pooled inside the mug", (0, 0, 0.226), (0.138, 0.138, 0.007),
           cocoa, bevel=0.005)
    _snowflake(r, ceramic)
    r.ellipsoid("Whipped cream base", (-0.013, -0.014, 0.247), (0.101, 0.093, 0.031),
                cream, segments=28)
    points = []
    for i in range(30):
        progress = i / 29
        angle = progress * 2.13 * tau + 0.65
        radius = 0.071 * (1 - progress) ** 1.06
        points.append((-0.013 + radius * cos(angle), -0.014 + radius * sin(angle),
                       0.253 + 0.115 * progress))
    peak = r.curve("Hand-piped whipped cream whorl", points, 0.044, cream)
    for i, point in enumerate(peak.data.splines[0].bezier_points):
        point.radius = 1.0 - 0.99 * (i / 29) ** 2.1
    for x, y, z, angle in ((-0.056, -0.068, 0.319, 0.2), (0.040, -0.074, 0.313, -0.5),
                           (-0.084, -0.023, 0.324, 0.6), (0.026, 0.022, 0.351, -0.2)):
        r.box("Crushed peppermint sugar", (x, y, z), (0.019, 0.012, 0.008),
              stripe, bevel=0.003, rotation=(0.26, 0.24, angle))
    _candy_cane(r, sugar, stripe)


def _snowflake(r, paint):
    def on_mug(x, z):
        return x, -(0.153 ** 2 - x ** 2) ** 0.5, z + 0.134

    for i in range(6):
        angle = (i + 0.5) * tau / 6
        dx, dz = cos(angle), sin(angle)
        r.curve("Snowflake spoke", [on_mug(dx * radius, dz * radius) for radius in (0, 0.029, 0.056)],
                0.0048, paint)
        for side in (-1, 1):
            r.curve("Snowflake fork", [on_mug(dx * 0.032, dz * 0.032),
                    on_mug(dx * 0.046 - side * dz * 0.012, dz * 0.046 + side * dx * 0.012)],
                    0.0038, paint)


def _candy_cane(r, sugar, stripe):
    cane = r.empty("Leaning peppermint candy cane", (0.039, 0.057, 0.191))
    cane.rotation_euler = (0, 0.21, -0.14)
    stem, hook, tube = 0.217, 0.054, 0.017
    sides = 24
    path = [(0, stem * i / 24, 0, stem * i / 24) for i in range(25)]
    for i in range(1, 25):
        turn = 3.32 * i / 24
        path.append((hook * (1 - cos(turn)), stem + hook * sin(turn), turn, stem + hook * turn))
    vertices = []
    for x, z, turn, length in path:
        for j in range(sides):
            angle = tau * (j / sides + length / 0.082)
            offset = tube * cos(angle)
            vertices.append((x + offset * cos(turn), tube * sin(angle), z - offset * sin(turn)))
    faces = [tuple(reversed(range(sides)))]
    for ring in range(len(path) - 1):
        for j in range(sides):
            a, b = ring * sides + j, ring * sides + (j + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    mesh = r.mesh("Spiral striped hard candy", vertices, faces, sugar, parent=cane, smooth=True).data
    mesh.materials.append(stripe)
    for face in mesh.polygons[1:-1]:
        section = (face.index - 1) % sides
        face.material_index = int(section < 8 or section == 10)
    x, z, _, _ = path[-1]
    r.ellipsoid("Rounded dipped candy tip", (x, 0, z), (tube, tube, tube * 0.7),
                sugar, parent=cane, segments=18)


def _yule_log(r):
    bark = r.mat("Dark chocolate buttercream bark", "71433E", 0.78, 0.20)
    dark = r.mat("Chocolate bark grooves", "603936", 0.84)
    ridge = r.mat("Brushed chocolate bark ridges", "8C574A", 0.77)
    sponge = r.mat("Baked cocoa sponge crumb", "BD8665", 0.88)
    filling = r.mat("Pale chestnut cream spiral", "F3CF9E", 0.78)
    sugar = r.mat("Powdered sugar snow", "FFF0D9", 0.87)
    leaf = r.mat("Candied pine green holly", "53845A", 0.70, 0.24)
    vein = r.mat("Holly green veins", "A5BC70", 0.78)
    berry = r.mat("Glazed holly berries", "D24B56", 0.65, 0.24)
    roll = r.empty("Yule log cut toward the player", (0, 0, 0.150))
    roll.rotation_euler.z = -0.12
    axis = (pi / 2, 0, 0)
    r.disc("Chocolate-coated cake roll", (0, 0.044, 0), (0.198, 0.149, 0.163),
           bark, bevel=0.029, parent=roll, rotation=axis)
    r.disc("Freshly sliced cocoa sponge", (0, -0.115, 0), (0.177, 0.128, 0.018),
           sponge, bevel=0.014, parent=roll, rotation=axis)
    points = []
    for i in range(32):
        progress = i / 31
        a = 0.86 + progress * 1.72 * tau
        width = 0.011 + progress * 0.142
        points.append((width * cos(a), -0.132, 0.72 * width * sin(a)))
    r.curve("Hand-swirled chestnut cream", points, 0.011, filling, parent=roll)
    for i in range(13):
        angle = 0.10 + i * 0.245
        path = []
        for j, y in enumerate((-0.101, -0.053, 0.002, 0.060, 0.112, 0.166)):
            a = angle + 0.035 * sin(j * 1.29 + i * 0.8)
            inset = 0.94 if j == 0 else 1.0
            path.append((0.195 * inset * cos(a), y, 0.148 * inset * sin(a)))
        r.curve("Brushed bark piping", path, 0.008 if i % 3 == 1 else 0.005,
                ridge if i % 3 == 1 else dark, parent=roll)
    for x, y, z, size in ((-0.106, -0.026, 0.129, 0.015), (-0.051, -0.046, 0.146, 0.008),
                          (-0.082, 0.024, 0.139, 0.010), (0.010, 0.102, 0.152, 0.013),
                          (0.070, 0.083, 0.143, 0.008), (0.118, 0.072, 0.123, 0.012),
                          (-0.059, 0.092, 0.145, 0.007), (0.075, -0.089, 0.136, 0.009)):
        r.ellipsoid("Powdered sugar dusting", (x, y, z), (size, size * 0.63, 0.003),
                    sugar, parent=roll, segments=10)

    garnish = r.empty("Holly sprig in the buttercream", (0.009, -0.023, 0.140), parent=roll)
    garnish.rotation_euler = (0.20, -0.10, 0.13)
    for turn in (-0.78, 1.50):
        stem = r.empty("Pointed holly leaf", (0, 0, 0), parent=garnish)
        stem.rotation_euler = (0, -0.25, turn)
        outline = ((0, 0), (0.021, -0.011), (0.034, -0.025), (0.048, -0.018),
                   (0.074, -0.026), (0.074, -0.013), (0.111, 0.001), (0.082, 0.013),
                   (0.073, 0.026), (0.050, 0.018), (0.033, 0.024), (0.023, 0.013))
        _slab(r, "Jagged candied holly leaf", outline, 0.002, 0.015, leaf, 0.004, stem)
        r.curve("Holly leaf midrib", [(0.009, 0, 0.016), (0.048, 0, 0.016),
                (0.093, 0.001, 0.016)], 0.0025, vein, parent=stem)
    for x, y, z in ((-0.017, 0.005, 0.022), (0.018, -0.013, 0.025), (0.008, 0.020, 0.027)):
        r.ellipsoid("Bright glazed holly berry", (x, y, z), (0.020, 0.019, 0.019),
                    berry, parent=garnish, segments=16)
