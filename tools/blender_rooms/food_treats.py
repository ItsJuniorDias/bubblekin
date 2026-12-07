"""Editable, plate-sized models for Bubblekin's garden treats."""

from math import cos, pi, sin, tau

def build(r, item):
    recipes = {
        "gardenSandwich": _sandwich,
        "plumDumplings": _dumplings,
        "mapleWaffle": _waffle,
        "crescentCroissant": _croissant,
        "peachSundae": _sundae,
        "starfruitRoll": _roll,
    }
    recipes[item](r)


def _sandwich_layer(r, name, levels, paint, parent, width=1.0):
    outline = (
        (-0.119, 0.089), (-0.116, 0.114), (-0.085, 0.121),
        (0.096, 0.121), (0.126, 0.100), (0.121, 0.078),
        (0.029, -0.135), (0.005, -0.153), (-0.021, -0.138),
    )
    outline = tuple(reversed(outline))
    count = len(outline)
    vertices = [(x * scale * width, y * scale * width, z)
                for z, scale in levels for x, y in outline]
    faces = [tuple(reversed(range(count)))]
    for level in range(len(levels) - 1):
        for i in range(count):
            a = level * count + i
            b = level * count + (i + 1) % count
            faces.append((a, b, b + count, a + count))
    faces.append(tuple(range(len(vertices) - count, len(vertices))))
    r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)


def _sandwich(r):
    crust = r.mat("Sandwich toast crust", "CC8D51", 0.86, 0.15)
    crumb = r.mat("Soft wheat sandwich crumb", "FBE0A3", 0.92, 0.15)
    seed = r.mat("Pale sesame crumb", "F7EDBA", 0.87, 0.16)
    lettuce = r.mat("Mint garden lettuce", "77C99D", 0.79, 0.18)
    red = r.mat("Tomato filling", "EC7B68", 0.75, 0.19)
    cheese = r.mat("Cheddar slice", "F3B75E", 0.79, 0.17)

    for i, (x, y, z, turn) in enumerate((
        (0.112, 0.059, 0.012, -0.42), (-0.113, -0.034, 0.0, 0.19),
    ), 1):
        half = r.empty(f"Garden sandwich wedge {i}", (x, y, z))
        half.rotation_euler.z = turn
        _sandwich_layer(r, "Rounded lower toast crust", [(0, 0.88), (0.010, 1), (0.044, 1), (0.053, 0.89)],
                        crust, half)
        _sandwich_layer(r, "Lower soft wheat slice", [(0.030, 0.91), (0.043, 0.98), (0.066, 0.95)],
                        crumb, half)
        _sandwich_layer(r, "Cut cheddar filling", [(0.066, 0.89), (0.073, 1), (0.089, 0.97)],
                        cheese, half, width=1.04)
        _sandwich_layer(r, "Tomato sandwich filling", [(0.081, 0.89), (0.090, 1), (0.114, 0.93)],
                        red, half, width=0.97)
        _sandwich_layer(r, "Bunched mint lettuce", [(0.106, 0.93), (0.120, 1.02), (0.136, 0.94)],
                        lettuce, half, width=1.02)
        for px, py, angle in ((-0.048, -0.060, -0.53), (0.018, -0.135, 0.18),
                              (0.077, 0.000, 0.67), (-0.079, 0.015, -0.62)):
            r.ellipsoid("Curled lettuce tip", (px, py, 0.117), (0.043, 0.023, 0.015),
                        lettuce, parent=half, rotation=(0.22, -0.13, angle), segments=14)
        _sandwich_layer(r, "Rounded top toast crust", [(0.132, 0.89), (0.145, 1), (0.192, 1), (0.206, 0.91)],
                        crust, half)
        _sandwich_layer(r, "Pale top wheat crumb", [(0.184, 0.91), (0.203, 0.95), (0.213, 0.86)],
                        crumb, half)
        for px, py, turn in ((-0.049, 0.019, 0.36), (0.034, 0.058, -0.68), (0.009, -0.029, 0.28)):
            r.ellipsoid("Baked sesame dot", (px, py, 0.213), (0.012, 0.005, 0.004),
                        seed, parent=half, rotation=(0, 0, turn), segments=12)


def _arc_section(t, angle, half_width, sweep, width, height, multiplier=1.0):
    turn = (t - 0.5) * 2.0 * sweep
    x = half_width * sin(turn)
    y = half_width * 0.58 * (cos(turn) - 0.57)
    normal_x, normal_y = 0.58 * sin(turn), cos(turn)
    length = (normal_x * normal_x + normal_y * normal_y) ** 0.5
    fullness = sin(pi * t) ** 0.75
    radius = 0.006 + width * fullness
    rise = 0.006 + height * fullness
    return (
        x + normal_x * radius * cos(angle) * multiplier / length,
        y + normal_y * radius * cos(angle) * multiplier / length,
        rise + rise * sin(angle) * multiplier,
    )


def _arc_dough(r, name, paint, parent, half_width, sweep, width, height):
    rows, sides = 28, 18
    dimensions = half_width, sweep, width, height
    vertices = [_arc_section(row / rows, i * tau / sides, *dimensions)
                for row in range(rows + 1) for i in range(sides)]
    faces = [tuple(reversed(range(sides)))]
    for row in range(rows):
        for i in range(sides):
            a = row * sides + i
            b = row * sides + (i + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)
    return dimensions


def _dumplings(r):
    purple = r.mat("Plum dumpling purple dough", "BA86D1", 0.86, 0.16)
    plum_pleat = r.mat("Plum dumpling pinch seams", "DCA5E1", 0.88, 0.16)
    sweet = r.mat("Sweet dumpling pale dough", "F8DCBA", 0.89, 0.17)
    sweet_pleat = r.mat("Sweet dumpling pale pinch seams", "F5CBA2", 0.90, 0.16)
    herb = r.mat("Dumpling herb garnish", "7CB56F", 0.83, 0.16)
    for i, (x, y, turn, paint, crease) in enumerate((
        (-0.036, 0.100, -0.11, sweet, sweet_pleat),
        (-0.115, -0.064, 0.34, purple, plum_pleat),
        (0.116, -0.075, -0.42, purple, plum_pleat),
    ), 1):
        dumpling = r.empty(f"Hand-pinched dumpling {i}", (x, y, 0.002))
        dumpling.rotation_euler.z = turn
        dims = _arc_dough(r, "Soft crescent dumpling wrapper", paint, dumpling, 0.101, 1.27, 0.039, 0.059)
        for t in (0.29, 0.39, 0.50, 0.61, 0.71):
            r.curve("Pressed dumpling pleat",
                    [_arc_section(t + j * 0.008, 1.05 - j * 0.25, *dims, multiplier=1.01)
                     for j in range(4)], 0.0029, crease, parent=dumpling)
    for x, y, turn in ((0.150, 0.082, 0.39), (0.174, 0.104, -0.54)):
        r.ellipsoid("Dumpling garnish leaf", (x, y, 0.021), (0.059, 0.022, 0.009),
                    herb, rotation=(0.06, 0.12, turn), segments=16)


def _waffle(r):
    crust = r.mat("Waffle brown heel", "BB743F", 0.87, 0.16)
    dimple = r.mat("Waffle toasted wells", "DD9A4D", 0.88, 0.17)
    gold = r.mat("Waffle golden ridges", "F4BC63", 0.87, 0.17)
    syrup = r.mat("Warm maple syrup", "B8733B", 0.48, 0.30)
    butter = r.mat("Pale vanilla butter", "FFDF77", 0.72, 0.21)
    waffle = r.empty("Rounded maple waffle", (0, 0, 0.027))
    waffle.rotation_euler.x = 0.14
    r.box("Round toasted waffle heel", (0, 0, 0.038), (0.464, 0.382, 0.076),
          crust, bevel=0.035, parent=waffle)
    r.box("Recessed toasted waffle grid", (0, 0, 0.083), (0.455, 0.377, 0.064),
          dimple, bevel=0.030, parent=waffle)
    for x in (-0.204, -0.102, 0.0, 0.102, 0.204):
        r.box("Waffle raised cross lattice", (x, 0, 0.111), (0.042, 0.366, 0.063),
              gold, bevel=0.020, parent=waffle)
    for y in (-0.167, -0.055, 0.055, 0.167):
        r.box("Waffle raised length lattice", (0, y, 0.111), (0.446, 0.044, 0.063),
              gold, bevel=0.020, parent=waffle)
    r.curve("Maple drizzled across the ridges", [
        (-0.158, 0.104, 0.145), (-0.112, 0.142, 0.148), (-0.075, 0.081, 0.145),
        (-0.099, -0.005, 0.146), (-0.053, -0.083, 0.148), (0.004, -0.076, 0.148),
        (0.069, -0.128, 0.146), (0.052, -0.177, 0.145), (0.059, -0.191, 0.121),
        (0.058, -0.189, 0.088),
    ], 0.013, syrup, parent=waffle)
    r.box("Single softened butter pat", (0.072, 0.050, 0.165), (0.108, 0.098, 0.049),
          butter, bevel=0.021, parent=waffle, rotation=(0, 0, -0.23))


def _croissant(r):
    bake = r.mat("Croissant honey bake", "EAA258", 0.84, 0.17)
    glaze = r.mat("Croissant laminated golden ridges", "F9BC72", 0.84, 0.18)
    shadow = r.mat("Croissant fold caramel", "CA8048", 0.90, 0.15)
    pastry = r.empty("Crescent croissant", (0, 0, 0.004))
    pastry.rotation_euler.z = 0.10
    dims = _arc_dough(r, "Rounded buttery crescent", bake, pastry, 0.208, 2.06, 0.083, 0.116)
    for t in (0.19, 0.28, 0.38, 0.62, 0.72, 0.81):
        direction = -1.0 if t < 0.5 else 1.0
        points = [_arc_section(t + direction * (i - 3) * 0.004, 0.42 + i * 0.33, *dims, multiplier=0.998)
                  for i in range(8)]
        r.curve("Baked laminated fold line", points, 0.0049, shadow, parent=pastry)
        points = [_arc_section(t + direction * (i - 3) * 0.004 + direction * 0.018, 0.50 + i * 0.32,
                              *dims, multiplier=1.001) for i in range(7)]
        r.curve("Plump highlight on layered dough", points, 0.0064, glaze, parent=pastry)


def _sundae(r):
    from food import _body

    cup = r.mat("Seafoam sundae cup", "80C6BA", 0.84, 0.17)
    cup_rim = r.mat("Sundae cup pale rolled edge", "C1E6CD", 0.80, 0.17)
    peach = r.mat("Peach ice cream scoop", "F8AB89", 0.84, 0.17)
    sherbet = r.mat("Ripe peach sherbet", "F69179", 0.81, 0.18)
    cream = r.mat("Vanilla ice cream scoop", "FFF1C7", 0.83, 0.17)
    wafer = r.mat("Golden sundae wafer", "D29F69", 0.87, 0.17)
    leaf = r.mat("Mint sundae garnish", "7DB468", 0.84, 0.17)
    _body(r, "Tapered seafoam dessert cup", [
        (0.002, 0.109, 0), (0.012, 0.127, 0), (0.028, 0.132, 0),
        (0.105, 0.151, 0), (0.181, 0.179, 0), (0.194, 0.180, 0), (0.202, 0.173, 0),
    ], cup)
    r.disc("Cup rolled lip", (0, 0, 0.192), (0.184, 0.184, 0.019), cup_rim, bevel=0.016)
    for x, y, turn in ((-0.084, -0.122, -0.69), (-0.040, -0.145, -0.31), (0, -0.151, 0.0),
                       (0.040, -0.145, 0.31), (0.084, -0.122, 0.69)):
        r.ellipsoid("Embossed cup scallop", (x, y, 0.108), (0.009, 0.008, 0.041),
                    cup_rim, rotation=(-0.17, 0.0, turn), segments=12)
    r.ellipsoid("Peach gelato scoop", (-0.066, -0.034, 0.259), (0.127, 0.117, 0.107), peach, segments=24)
    r.ellipsoid("Vanilla ice cream scoop", (0.051, 0.044, 0.270), (0.120, 0.112, 0.114), cream, segments=24)
    for i, (x, y, paint) in enumerate(((-0.120, -0.099, peach), (-0.012, -0.107, peach), (0.096, -0.047, cream))):
        r.ellipsoid(f"Soft scoop edge {i + 1}", (x, y, 0.217), (0.052, 0.041, 0.042),
                    paint, segments=16)
    r.ellipsoid("Peach wedge garnish", (0.067, -0.089, 0.339), (0.058, 0.031, 0.062),
                sherbet, rotation=(0.33, 0.35, -0.12), segments=20)
    r.ellipsoid("Mint leaf on peach sundae", (0.063, -0.081, 0.392), (0.055, 0.025, 0.009),
                leaf, rotation=(0.05, -0.32, -0.49), segments=16)
    r.box("Short wafer garnish", (-0.101, 0.068, 0.341), (0.088, 0.038, 0.170),
          wafer, bevel=0.016, rotation=(-0.15, -0.36, 0.27))


def _star(r, name, center, radius, thickness, paint, parent):
    x, y, z = center
    count = 20
    outline = []
    for i in range(count):
        a = pi / 2 + i * tau / count
        fraction = (1.0, 0.75, 0.58, 0.75)[i % 4]
        outline.append((cos(a) * radius * fraction, sin(a) * radius * fraction))
    vertices = [(x + u, y + depth, z + v) for depth in (-thickness / 2, thickness / 2) for u, v in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, i + count, j + count, j))
    return r.mesh(name, vertices, faces, paint, parent=parent)


def _roll(r):
    toast = r.mat("Starfruit roll golden crust", "D9965B", 0.85, 0.16)
    sponge = r.mat("Starfruit roll soft sponge", "F8CE8A", 0.91, 0.15)
    cream = r.mat("Starfruit roll piped cream", "FFF0C7", 0.79, 0.17)
    gel = r.mat("Starfruit roll apricot filling", "F3A478", 0.69, 0.20)
    fruit_edge = r.mat("Starfruit golden peel", "E2A747", 0.82, 0.18)
    fruit = r.mat("Starfruit yellow pulp", "FFE083", 0.79, 0.19)
    leaf = r.mat("Starfruit roll leaf garnish", "76AF6C", 0.84, 0.16)
    axis_forward = (pi / 2, 0, 0)
    cake = r.empty("Starfruit cake roll", (0, 0, 0.179))
    cake.rotation_euler.z = 0.14
    r.disc("Golden toasted outer sponge", (0, 0.023, 0), (0.202, 0.178, 0.170),
           toast, bevel=0.025, parent=cake, rotation=axis_forward)
    r.disc("Pale sliced sponge face", (0, -0.146, 0), (0.185, 0.163, 0.025),
           sponge, bevel=0.020, parent=cake, rotation=axis_forward)
    r.disc("Apricot ring inside sponge", (0.006, -0.169, -0.003), (0.126, 0.114, 0.010),
           gel, bevel=0.008, parent=cake, rotation=axis_forward)
    r.disc("Vanilla roll filling", (0.006, -0.177, -0.003), (0.106, 0.095, 0.010),
           cream, bevel=0.008, parent=cake, rotation=axis_forward)
    _star(r, "Darker starfruit slice rind", (0.006, -0.188, -0.003), 0.078, 0.017, fruit_edge, cake)
    _star(r, "Golden starfruit cross-section", (0.006, -0.198, -0.003), 0.065, 0.012, fruit, cake)
    for x, z in ((-0.023, -0.008), (0.030, -0.007), (0.006, 0.025)):
        r.ellipsoid("Pale fruit seed", (x, -0.204, z), (0.006, 0.004, 0.008),
                    cream, parent=cake, segments=12)
    garnish = r.empty("Starfruit garnish on roll", (0.038, -0.006, 0.155), parent=cake)
    garnish.rotation_euler.x = -0.26
    _star(r, "Raised starfruit garnish rind", (0, 0, 0.032), 0.070, 0.022, fruit_edge, garnish)
    _star(r, "Raised starfruit garnish golden pulp", (0, -0.013, 0.032), 0.058, 0.011, fruit, garnish)
    r.ellipsoid("Leaf below the starfruit garnish", (0.081, 0.016, -0.007), (0.059, 0.024, 0.010),
                leaf, parent=garnish, rotation=(0.13, -0.22, 0.56), segments=16)
