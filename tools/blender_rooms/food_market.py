"""Editable market foods built at the scale of the kitchen dishes."""

from math import cos, pi, sin, tau

from food import _body
from food_bakery import _profile, _slab


def build(r, item):
    recipes = {
        "strawberry": _strawberry,
        "bananaMuffin": _banana_muffin,
        "tomatoFlatbread": _flatbread,
        "citrusJelly": _citrus_jelly,
        "berryParfait": _parfait,
        "veggieSushi": _sushi,
        "cocoaRoll": _cocoa_roll,
        "rainbowDonut": _donut,
        "coconut": _coconut,
    }
    recipes[item](r)


def _strawberry(r):
    berry = r.mat("Strawberry ripe red", "E95A60", 0.73, 0.20)
    seed = r.mat("Strawberry toasted seeds", "FFD08C", 0.84, 0.16)
    calyx = r.mat("Wild strawberry calyx", "72A44F", 0.80, 0.19)
    stem = r.mat("Strawberry leaf midrib", "8FBB57", 0.83, 0.16)
    _body(r, "Strawberry tapered fruit", [
        (0.002, 0.042, -0.016), (0.022, 0.065, -0.014),
        (0.058, 0.094, -0.010), (0.104, 0.126, -0.006),
        (0.153, 0.156, 0.000), (0.202, 0.180, 0.006),
        (0.246, 0.185, 0.008), (0.280, 0.169, 0.003),
        (0.306, 0.128, 0.000), (0.317, 0.067, -0.001),
    ], berry, depth=0.92, lobes=0.034)
    for row, (z, radius, offset, count) in enumerate((
        (0.058, 0.094, -0.010, 6), (0.104, 0.126, -0.006, 8),
        (0.153, 0.156, 0.0, 9), (0.202, 0.180, 0.006, 11),
        (0.246, 0.185, 0.008, 12), (0.280, 0.169, 0.003, 10),
    )):
        for i in range(count):
            angle = (i + (0.43 if row % 2 else 0.0)) * tau / count
            width = radius * (1 + 0.034 * cos(3 * (angle + pi / 2)))
            r.ellipsoid(
                "Inset strawberry seed",
                (offset + width * cos(angle), 0.92 * width * sin(angle), z),
                (0.0056, 0.0038, 0.0097), seed,
                rotation=(0.34 if row < 4 else -0.32, 0.0, angle - pi / 2), segments=10,
            )
    for i in range(5):
        angle = i * tau / 5 + 0.13
        r.ellipsoid("Calyx pointed leaf", (0.071 * cos(angle), 0.070 * sin(angle), 0.312),
                    (0.090, 0.033, 0.014), calyx, rotation=(0, 0.19, angle), segments=16)
    r.curve("Small fresh strawberry stem", [(0.007, 0.003, 0.312), (0.018, 0.005, 0.346),
            (0.030, 0.021, 0.372)], 0.012, stem)


def _banana_muffin(r):
    liner = r.mat("Muffin mint baking paper", "78BEA5", 0.93)
    baked = r.mat("Banana muffin caramel shoulder", "CA8852", 0.88)
    crumb = r.mat("Golden banana muffin crumb", "EFAD62", 0.87)
    rim = r.mat("Banana slice golden edge", "ECC377", 0.84)
    banana = r.mat("Banana creamy center", "FFDF9D", 0.90)
    seeds = r.mat("Banana seed speckles", "BA8759", 0.91)
    _profile(r, "Fluted mint paper liner", [
        (0.003, 0.105, 0.005), (0.016, 0.123, 0.010), (0.105, 0.156, 0.013),
        (0.146, 0.162, 0.011), (0.155, 0.152, 0.009),
    ], liner, ridges=16)
    _profile(r, "Golden baked muffin shoulder", [
        (0.134, 0.146, 0.002), (0.157, 0.172, 0.004), (0.181, 0.186, 0.005),
        (0.199, 0.174, 0.007), (0.206, 0.144, 0.006),
    ], baked, ridges=5)
    _profile(r, "Soft rounded muffin top", [
        (0.170, 0.148, 0.005), (0.194, 0.173, 0.007), (0.231, 0.156, 0.008),
        (0.258, 0.123, 0.007), (0.277, 0.090, 0.006), (0.286, 0.041, 0.003),
    ], crumb, ridges=5)
    for x, y, z, pitch, turn in ((-0.063, -0.043, 0.267, 0.47, -0.32),
                                  (0.050, 0.045, 0.276, 0.64, 0.40)):
        slice_root = r.empty("Fresh banana coin", (x, y, z))
        slice_root.rotation_euler = (pitch, -0.17, turn)
        r.disc("Banana slice outer flesh", (0, 0, 0), (0.070, 0.061, 0.017),
               rim, bevel=0.013, parent=slice_root)
        r.disc("Banana slice center", (0, 0, 0.016), (0.060, 0.052, 0.008),
               banana, bevel=0.005, parent=slice_root)
        for px, py in ((-0.012, -0.006), (0.012, -0.005), (0.0, 0.013)):
            r.ellipsoid("Tiny banana seed", (px, py, 0.025), (0.004, 0.005, 0.002),
                        seeds, parent=slice_root, segments=10)


def _flatbread(r):
    crust = r.mat("Tomato flatbread browned edge", "D29454", 0.88)
    crumb = r.mat("Flatbread golden crumb", "F3BB77", 0.90)
    sauce = r.mat("Tomato spread", "D66C56", 0.81)
    tomato = r.mat("Oven roasted tomato", "E86C58", 0.70, 0.20)
    flesh = r.mat("Tomato slice soft color", "F99573", 0.79)
    seeds = r.mat("Pale tomato seed", "F4C58B", 0.84)
    cheese = r.mat("Fresh melted cheese", "FFE0A1", 0.82)
    basil = r.mat("Mint basil leaves", "71A95C", 0.84)
    holder = r.empty("Garden flatbread plate pose", (0, 0, 0.026))
    holder.rotation_euler = (0.13, 0.0, -0.11)
    _body(r, "Oval tanned flatbread", [
        (0, 0.178, 0), (0.010, 0.218, 0.002), (0.037, 0.236, 0.006),
        (0.063, 0.230, 0.004), (0.067, 0.206, 0.005),
    ], crust, depth=0.80, parent=holder, lobes=0.035)
    _body(r, "Raised golden flatbread crust", [
        (0.057, 0.221, 0.004), (0.070, 0.220, 0.004), (0.078, 0.204, 0.006),
        (0.076, 0.175, 0.004),
    ], crumb, depth=0.81, parent=holder, lobes=0.028)
    r.disc("Tomato sauce base", (0, 0, 0.077), (0.186, 0.142, 0.007),
           sauce, bevel=0.006, parent=holder)
    for i, (x, y, turn) in enumerate(((-0.091, 0.042, 0.57), (0.076, 0.053, -0.38),
                                      (0.026, -0.078, 0.11)), 1):
        sliced = r.empty(f"Roasted tomato topping {i}", (x, y, 0.086), parent=holder)
        sliced.rotation_euler = (0.03, -0.07, turn)
        r.disc("Tomato red slice", (0, 0, 0.013), (0.060, 0.048, 0.016),
               tomato, bevel=0.011, parent=sliced)
        r.disc("Tomato soft interior", (0, 0, 0.027), (0.047, 0.039, 0.006),
               flesh, bevel=0.005, parent=sliced)
        for a in (0.18, 2.27, 4.36):
            r.ellipsoid("Tiny tomato seed", (0.023 * cos(a), 0.021 * sin(a), 0.033),
                        (0.008, 0.004, 0.0025), seeds, parent=sliced, rotation=(0, 0, a),
                        segments=10)
    for x, y, turn in ((-0.091, -0.057, -0.24), (-0.010, 0.077, 0.68), (0.116, -0.034, -0.58)):
        r.ellipsoid("Soft melted cheese", (x, y, 0.083), (0.046, 0.032, 0.014),
                    cheese, parent=holder, rotation=(0, 0, turn), segments=16)
    for x, y, turn in ((-0.053, -0.038, 0.70), (0.024, 0.093, -0.06), (0.113, -0.056, -0.90)):
        r.ellipsoid("Fragrant basil leaf", (x, y, 0.105), (0.048, 0.017, 0.007),
                    basil, parent=holder, rotation=(0.11, 0.18, turn), segments=16)


def _citrus_jelly(r):
    jelly = r.mat("Orange jelly body", "F5A24B", 0.54, 0.24)
    crown = r.mat("Golden citrus jelly crown", "FFC875", 0.52, 0.23)
    rind = r.mat("Vivid orange slice rind", "ED9540", 0.76)
    pith = r.mat("Pale orange pith", "FFE3A3", 0.84)
    pulp = r.mat("Orange jelly citrus pulp", "FFA43E", 0.77)
    mint = r.mat("Citrus mint garnish", "85B26A", 0.85)
    _profile(r, "Fluted tangerine jelly", [
        (0.003, 0.140, 0.008), (0.013, 0.176, 0.017), (0.046, 0.193, 0.019),
        (0.125, 0.176, 0.018), (0.164, 0.155, 0.015), (0.186, 0.142, 0.012),
        (0.192, 0.111, 0.006),
    ], jelly, ridges=10)
    _profile(r, "Lighter jelly crown", [
        (0.169, 0.151, 0.013), (0.185, 0.143, 0.012), (0.194, 0.127, 0.009),
        (0.201, 0.090, 0.004), (0.202, 0.032, 0.0),
    ], crown, ridges=10)
    garnish = r.empty("Tilted orange slice garnish", (0.030, 0.030, 0.248))
    garnish.rotation_euler = (0.85, -0.10, 0.18)
    r.disc("Orange peel wheel", (0, 0, 0), (0.089, 0.089, 0.015), rind, 0.009, parent=garnish)
    r.disc("Cream orange pith wheel", (0, 0, 0.016), (0.079, 0.079, 0.007), pith, 0.005,
           parent=garnish)
    for i in range(7):
        start = i * tau / 7 + 0.055
        end = (i + 1) * tau / 7 - 0.055
        vertices = [(0.008 * cos((start + end) / 2), 0.008 * sin((start + end) / 2), 0.024)]
        vertices.extend((0.069 * cos(a), 0.069 * sin(a), 0.024)
                        for a in (start, (start + end) / 2, end))
        r.mesh("Orange pulp segment", vertices, [(0, 1, 2, 3)], pulp, parent=garnish)
    r.ellipsoid("Mint leaf on orange jelly", (-0.056, -0.012, 0.224), (0.056, 0.018, 0.009),
                mint, rotation=(0.30, -0.17, -0.79), segments=18)


def _parfait(r):
    ceramic = r.mat("Parfait cup lilac foot", "C4B2DE", 0.67, 0.23)
    violet = r.mat("Parfait smooth blueberry compote", "8255A3", 0.79)
    rose = r.mat("Parfait berry yogurt", "E48EAE", 0.84)
    cream = r.mat("Parfait vanilla layers", "FCE5BB", 0.84)
    oat = r.mat("Parfait golden oat crumbs", "DEA76C", 0.89)
    rim = r.mat("Parfait pale rim", "E5CBE9", 0.75, 0.19)
    blue = r.mat("Parfait plump blueberry", "9666BF", 0.71, 0.21)
    deep = r.mat("Parfait blueberry crown", "603E87", 0.79)
    r.disc("Parfait molded foot", (0, 0, 0.022), (0.120, 0.120, 0.022), ceramic, bevel=0.017)
    _profile(r, "Tapered lilac parfait cup stem", [
        (0.032, 0.077, 0), (0.050, 0.060, 0), (0.071, 0.062, 0), (0.091, 0.098, 0),
    ], ceramic)
    for name, (low, high, inner, outer), paint in (
        ("Deep berry base", (0.082, 0.131, 0.095, 0.122), violet),
        ("Creamy vanilla layer", (0.129, 0.181, 0.121, 0.137), cream),
        ("Thin toasted oat layer", (0.179, 0.195, 0.137, 0.142), oat),
        ("Rose berry yogurt layer", (0.194, 0.253, 0.141, 0.154), rose),
        ("Vanilla yogurt crown", (0.250, 0.311, 0.154, 0.166), cream),
    ):
        _profile(r, name, [
            (low, inner, 0.0), (low + 0.005, inner + 0.002, 0.001),
            (high - 0.006, outer - 0.001, 0.002), (high, outer, 0.0),
        ], paint, ridges=5)
    r.disc("Parfait round lip", (0, 0, 0.310), (0.169, 0.169, 0.012), rim, bevel=0.009)
    r.ellipsoid("Soft dollop of yogurt", (0.006, -0.009, 0.317), (0.136, 0.128, 0.027),
                cream, segments=26)
    for i, (x, y, z, size) in enumerate(((0.055, 0.029, 0.357, 0.057),
                                           (-0.048, 0.007, 0.350, 0.047)), 1):
        r.ellipsoid(f"Blueberry crown garnish {i}", (x, y, z), (size, size, size * 0.92),
                    blue, segments=20)
        r.ellipsoid("Dark blueberry stem scar", (x, y - 0.009, z + size * 0.90),
                    (0.014, 0.012, 0.003), deep, segments=12)
    for x, y, a in ((-0.077, -0.065, -0.30), (-0.021, -0.072, 0.56),
                     (0.030, -0.069, -0.90), (0.086, -0.043, 0.33)):
        r.ellipsoid("Toasted oat garnish", (x, y, 0.334), (0.018, 0.008, 0.005),
                    oat, rotation=(0, 0, a), segments=12)


def _sushi(r):
    nori = r.mat("Toasted seaweed dark green", "3D655D", 0.85)
    seam = r.mat("Sushi seaweed green edge", "53766B", 0.84)
    rice = r.mat("Warm sushi rice", "F5E7CB", 0.89)
    grain = r.mat("Pale sushi rice grains", "FFF5DB", 0.94)
    carrot = r.mat("Sushi carrot ribbon", "F29963", 0.82)
    avocado = r.mat("Sushi avocado center", "A9C477", 0.85)
    cucumber = r.mat("Sushi cucumber corner", "72B797", 0.84)
    for i, (x, y, lift, x_angle, turn) in enumerate((
        (0.101, 0.075, 0.017, 0.12, 0.33), (-0.110, -0.087, 0.011, 0.095, -0.30),
    ), 1):
        cut = r.empty(f"Cut vegetable sushi {i}", (x, y, lift))
        cut.rotation_euler = (x_angle, -0.04, turn)
        r.box("Chunky square nori wrap", (0, 0, 0.078), (0.220, 0.212, 0.155),
              nori, bevel=0.040, parent=cut)
        r.box("Rolled seaweed cut edge", (0, 0, 0.150), (0.216, 0.207, 0.021),
              seam, bevel=0.010, parent=cut)
        r.box("Rounded inset sushi rice", (0, 0, 0.157), (0.184, 0.176, 0.022),
              rice, bevel=0.010, parent=cut)
        for px, py, a in ((-0.062, -0.043, -0.62), (-0.037, -0.067, 0.36), (0.057, -0.050, 0.71),
                           (0.067, -0.026, -0.20), (0.057, 0.047, -0.56),
                           (0.002, 0.065, 0.55), (-0.060, 0.052, -0.45)):
            r.ellipsoid("Individual rice grain", (px, py, 0.168), (0.014, 0.007, 0.004),
                        grain, parent=cut, rotation=(0, 0, a), segments=12)
        r.box("Avocado sushi filling", (-0.024, 0.000, 0.173), (0.058, 0.079, 0.020),
              avocado, bevel=0.008, parent=cut, rotation=(0, 0, -0.28))
        r.box("Carrot sushi filling", (0.021, -0.018, 0.174), (0.061, 0.040, 0.020),
              carrot, bevel=0.008, parent=cut, rotation=(0, 0, 0.16))
        r.box("Cucumber sushi filling", (0.020, 0.026, 0.175), (0.040, 0.048, 0.020),
              cucumber, bevel=0.009, parent=cut, rotation=(0, 0, -0.13))


def _cocoa_roll(r):
    crust = r.mat("Chocolate roll dark baked shell", "985748", 0.86)
    cocoa = r.mat("Chocolate roll cocoa sponge", "B47559", 0.88)
    cream = r.mat("Chocolate roll vanilla swirl", "FFE5B1", 0.81)
    dark = r.mat("Chocolate roll glaze", "793E44", 0.63, 0.22)
    chip = r.mat("Rich cocoa nib", "794341", 0.82)
    axis = (pi / 2, 0, 0)
    roll = r.empty("Cocoa roll sliced presentation", (0, 0, 0.156))
    roll.rotation_euler.z = 0.24
    r.disc("Soft dark sponge roll", (0, 0.020, 0), (0.186, 0.154, 0.161), crust, bevel=0.025,
           parent=roll, rotation=axis)
    r.disc("Cocoa cut face", (0, -0.141, 0), (0.172, 0.140, 0.023), cocoa, bevel=0.019,
           parent=roll, rotation=axis)
    points = []
    for i in range(27):
        a = i * 1.77 * tau / 26 + 0.35
        width = 0.008 + 0.121 * i / 26
        points.append((width * cos(a), -0.161, width * sin(a) * 0.80))
    r.curve("Piped vanilla spiral cut face", points, 0.0105, cream, parent=roll)
    r.ellipsoid("Dark chocolate glaze on top", (0.0, 0.031, 0.140), (0.135, 0.108, 0.026),
                dark, parent=roll, segments=22)
    for x, y, a in ((-0.063, 0.020, 0.21), (-0.011, 0.057, -0.43), (0.053, 0.025, 0.33)):
        r.box("Small dark cocoa flake", (x, y, 0.166), (0.030, 0.022, 0.010), chip,
              bevel=0.004, parent=roll, rotation=(0.16, -0.21, a))


def _donut(r):
    crust = r.mat("Donut honey-baked dough", "DB995D", 0.87)
    icing = r.mat("Donut pink fondant glaze", "ED9CC5", 0.61, 0.23)
    sprinkles = [
        r.mat("Donut mint confetti sugar", "9BCDAD", 0.88),
        r.mat("Donut lemon confetti sugar", "FFE196", 0.86),
        r.mat("Donut lilac confetti sugar", "AD99DA", 0.87),
        r.mat("Donut peach confetti sugar", "F39474", 0.88),
        r.mat("Donut blue confetti sugar", "83BCD6", 0.88),
        r.mat("Donut vanilla confetti sugar", "FFF0DF", 0.90),
    ]
    plate_pose = r.empty("Tilted rainbow donut", (0, 0, 0.029))
    plate_pose.rotation_euler = (0.19, 0, 0)
    _donut_surface(r, "Rounded baked donut loop", crust, plate_pose, iced=False)
    _donut_surface(r, "Dripping pink glaze", icing, plate_pose, iced=True)
    for i in range(20):
        a = (i * 0.97 + 0.26) * tau / 19.4
        b = (0.92, 1.27, 1.75, 1.25, 1.98, 0.77)[i % 6]
        x, y, z = _donut_point(a, b, True)
        r.box("Rainbow sugar sprinkle", (x, y, z + 0.001), (0.029, 0.009, 0.009), sprinkles[i % 6],
              bevel=0.004, parent=plate_pose, rotation=(0, (b - pi / 2) * 0.72, a - 0.45 + (i % 3) * 0.66))


def _donut_point(angle, section, iced):
    width = 0.151 + 0.0035 * sin(3 * angle + 0.2)
    r = width + (0.078 if iced else 0.073) * cos(section)
    z = 0.069 + (0.069 if iced else 0.065) * sin(section)
    return r * cos(angle), 0.94 * r * sin(angle), z


def _donut_surface(r, name, paint, parent, iced):
    rows, sides = 48, 16
    vertices = []
    for row in range(rows):
        a = row * tau / rows
        if iced:
            start = -0.12 - 0.21 * cos(5 * a + 0.2) - 0.09 * sin(7 * a)
            end = pi + 0.16 + 0.08 * sin(3 * a)
            sections = [start + (end - start) * i / (sides - 1) for i in range(sides)]
        else:
            sections = [i * tau / sides for i in range(sides)]
        vertices.extend(_donut_point(a, b, iced) for b in sections)
    faces = []
    for row in range(rows):
        for i in range(sides - int(iced)):
            a = row * sides + i
            b = ((row + 1) % rows) * sides + i
            next_i = (i + 1) % sides
            faces.append((a, b, ((row + 1) % rows) * sides + next_i, row * sides + next_i))
    r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)


def _coconut(r):
    shell = r.mat("Coconut toasted fibrous shell", "9D6647", 0.93)
    seam = r.mat("Coconut pale cut shell edge", "D6A06C", 0.87)
    meat = r.mat("Fresh white coconut flesh", "FFF1D1", 0.87)
    water = r.mat("Pale fresh coconut water", "F3E7CA", 0.69, 0.22)
    fiber = r.mat("Coconut softer shell fiber", "B8835A", 0.94)
    mint = r.mat("Coconut garnish mint", "77B597", 0.86)
    dome = r.empty("Opened coconut half", (-0.049, 0.031, 0.025))
    dome.rotation_euler = (0.32, -0.08, 0.17)
    _body(r, "Hollow coconut shell", [
        (0.002, 0.064, 0), (0.014, 0.098, 0), (0.048, 0.140, 0),
        (0.095, 0.165, 0), (0.140, 0.183, 0), (0.167, 0.181, 0),
        (0.178, 0.170, 0), (0.172, 0.156, 0), (0.138, 0.144, 0),
        (0.097, 0.120, 0), (0.079, 0.091, 0), (0.073, 0.047, 0),
    ], shell, depth=0.94, parent=dome, lobes=0.023)
    _body(r, "Cut outer coconut rim", [
        (0.080, 0.035, 0), (0.139, 0.144, 0), (0.154, 0.179, 0),
        (0.170, 0.180, 0), (0.181, 0.169, 0), (0.176, 0.157, 0),
        (0.155, 0.144, 0), (0.105, 0.115, 0), (0.091, 0.042, 0),
    ], seam, depth=0.94, parent=dome, lobes=0.023)
    _body(r, "Thick white hollow coconut flesh", [
        (0.081, 0.048, 0), (0.085, 0.096, 0), (0.126, 0.145, 0),
        (0.162, 0.164, 0), (0.176, 0.163, 0), (0.182, 0.153, 0),
        (0.177, 0.132, 0), (0.162, 0.126, 0), (0.127, 0.104, 0),
        (0.104, 0.073, 0), (0.096, 0.034, 0),
    ], meat, depth=0.94, parent=dome, lobes=0.021)
    r.disc("Puddle of coconut water", (0, 0, 0.119), (0.100, 0.091, 0.010), water,
           bevel=0.007, parent=dome)
    for x in (-0.051, 0.012, 0.074):
        r.curve("Fine fiber on the shell", [(x * 0.6, -0.105, 0.040), (x * 0.92, -0.140, 0.083),
                (x, -0.159 + abs(x) * 0.2, 0.129)], 0.0028, fiber, parent=dome)
    r.ellipsoid("Two-toned fresh garnish on coconut", (0.081, 0.086, 0.193), (0.059, 0.022, 0.009),
                mint, parent=dome, rotation=(0.21, -0.38, -0.33), segments=18)

    wedge = r.empty("Cut coconut snack wedge", (0.113, -0.112, 0.0))
    wedge.rotation_euler.z = 0.34
    outline = ((-0.074, -0.045), (0.031, -0.045), (0.086, -0.012), (0.062, 0.032),
               (0.014, 0.060), (-0.023, 0.063), (-0.011, 0.030), (-0.026, 0.006))
    _slab(r, "Coconut wedge crust", outline, 0.001, 0.044, shell, 0.012, parent=wedge)
    white_edge = [(x * 0.91, y * 0.92) for x, y in outline]
    _slab(r, "Coconut wedge creamy face", white_edge, 0.032, 0.063, meat, 0.011, parent=wedge)
