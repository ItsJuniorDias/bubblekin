"""Strawberry-pink bathroom with separately modeled fixtures and wash props."""
from math import copysign, cos, pi, sin, tau

import christmas_decor


def turned_profile(room, name, position, profile, aspect, paint, exponent=2.0):
    sides = 40
    vertices = []
    for radius, height in profile:
        for side in range(sides):
            x, y = cos(side * tau / sides), sin(side * tau / sides)
            vertices.append((radius * copysign(abs(x) ** (2 / exponent), x),
                             radius * copysign(abs(y) ** (2 / exponent), y) * aspect, height))
    faces = [tuple(reversed(range(sides)))]
    for ring in range(len(profile) - 1):
        offset = ring * sides
        for side in range(sides):
            left, right = offset + side, offset + (side + 1) % sides
            faces.append((left, right, right + sides, left + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    obj = room.mesh(name, vertices, faces, paint, smooth=True)
    obj.location = position
    obj.data.polygons[0].use_smooth = False
    obj.data.polygons[-1].use_smooth = False
    return obj


def build(r):
    wall = r.mat("Strawberry pink", "F396CB")
    petal = r.mat("Pink wallpaper petals", "FFBCD9")
    skirting = r.mat("Lilac skirting", "D7A8E3")
    grout = r.mat("Tile grout", "A7ACD5")
    blue = r.mat("Cornflower floor tiles", "91AEE0")
    lilac = r.mat("Pale lavender floor tiles", "CDC5EF")
    cream = r.mat("Warm ceramic", "FFEFDD", 0.73)
    mint = r.mat("Seafoam ceramic trim", "52CFBF", 0.69)
    lavender = r.mat("Lavender trim", "AE8DDB")
    water = r.mat("Soaking water", "91DFF0", 0.29, 0.32)
    foam = r.mat("Soap foam", "ECFAFF")
    pink = r.mat("Sorbet float", "FF9AB7")
    raspberry = r.mat("Bath mat piping", "D574AC")
    gold = r.mat("Marigold plastic", "F9AF48")
    coral = r.mat("Apricot towel", "FA889D")
    mirror_rim = r.mat("Sea blue mirror frame", "4DC0D5")
    glass = r.mat("Mirror blue", "9CDAE8", 0.62)
    glint = r.mat("Mirror reflection", "D0F0F1", glow=0.12)
    vanilla = r.mat("Vanilla wood", "FFD6A2")
    festive = r.empty("ChristmasDecor", (0, 0, 0))
    december = christmas_decor.paints(r)

    r.box("Back wall", (0, 2.48, 4), (8.6, 0.16, 8), wall, bevel=0)
    r.box("Left wall", (-3.55, -2.7, 4), (0.14, 10.2, 8), wall, bevel=0)
    r.box("Right wall", (3.55, -2.7, 4), (0.14, 10.2, 8), wall, bevel=0)
    r.box("Back skirting", (0, 2.35, 0.12), (7, 0.14, 0.24), skirting)
    r.box("Floor foundation", (0, -2.95, -0.08), (8.5, 10.8, 0.14), grout, bevel=0)
    for row in range(16):
        for column in range(12):
            at = ((column - 5.5) * 0.67, 2.07 - row * 0.67, -0.027)
            r.box(f"Floor tile {row + 1}-{column + 1}", at, (0.662, 0.662, 0.054),
                  (blue, lilac)[(row + column) % 2], bevel=0)
    for row in range(10):
        for col in range(10):
            x = -3.82 + col * 0.86 + (row % 2) * 0.43
            z = 0.52 + row * 0.78
            r.ellipsoid(f"Wallpaper petal A {row}-{col}", (x - 0.06, 2.395, z + 0.046),
                        (0.044, 0.012, 0.096), petal, rotation=(0, -0.45, 0), segments=12)
            r.ellipsoid(f"Wallpaper petal B {row}-{col}", (x + 0.056, 2.395, z - 0.032),
                        (0.042, 0.012, 0.080), petal, rotation=(0, 0.85, 0), segments=12)

    mirror_x = 0.91
    r.disc("Mirror · blue frame", (mirror_x, 2.30, 3.02), (0.64, 0.73, 0.105),
           mirror_rim, bevel=0.06, rotation=(pi / 2, 0, 0))
    r.disc("Mirror · inset glass", (mirror_x, 2.188, 3.02), (0.525, 0.616, 0.035),
           glass, rotation=(pi / 2, 0, 0))
    for dx, dz, length in ((-0.13, 0.14, 0.218), (0.12, -0.13, 0.117)):
        r.ellipsoid("Mirror · soft highlight", (mirror_x + dx, 2.147, 3.02 + dz),
                    (0.029, 0.005, length), glint, rotation=(0, 0.67, 0))
    r.box("Vanilla shelf", (-1.35, 2.10, 2.34), (1.48, 0.45, 0.12), vanilla, bevel=0.055)
    r.box("Folded lilac washcloth", (-1.70, 2.08, 2.45), (0.59, 0.36, 0.13), lavender, bevel=0.055)
    r.box("Folded apricot washcloth", (-1.67, 2.075, 2.56), (0.55, 0.34, 0.11), coral, bevel=0.051)
    shampoo = r.empty("Bottle pivot", (-0.93, 2.07, 2.40))
    r.box("Shampoo bottle", (0, 0, 0.15), (0.26, 0.24, 0.30), gold, bevel=0.07, parent=shampoo)
    r.disc("Shampoo cap", (0, 0, 0.325), (0.076, 0.076, 0.044), cream, parent=shampoo)
    r.ellipsoid("Bottle label", (0, -0.12, 0.15), (0.076, 0.008, 0.082), cream, parent=shampoo)
    r.key(shampoo, "rotation_euler", [(1, 0), (32, 0), (40, -0.10), (47, 0.07), (56, 0), (97, 0)], axis=1)
    christmas_decor.santa_hat(r, "Shampoo santa hat", (0, 0, 0.345), december,
                              r.empty("ChristmasDecor · shampoo hat", (0, 0, 0), parent=shampoo), size=0.85)
    r.box("Towel rail", (1.76, 2.23, 2.13), (0.62, 0.16, 0.086), vanilla, bevel=0.035)
    towel = r.empty("Towel swing", (1.76, 2.15, 2.105))
    r.box("Hand towel", (0, -0.02, -0.19), (0.41, 0.083, 0.405), lavender, parent=towel)
    r.box("Hand towel mint stripe", (0, -0.062, -0.29), (0.385, 0.012, 0.063),
          mint, bevel=0.005, parent=towel)
    r.key(towel, "rotation_euler", [(1, 0), (25, 0.075), (49, 0), (73, -0.075), (97, 0)], axis=0)

    r.disc("Bath mat · piping", (0, -0.57, 0.027), (1.04, 0.77, 0.027), raspberry)
    r.disc("Bath mat · rose top", (0, -0.57, 0.050), (1.015, 0.745, 0.022), pink)
    for step in range(20):
        angle = step * tau / 20
        r.ellipsoid("Bath mat · stitch", (0.88 * sin(angle), -0.57 + 0.62 * cos(angle), 0.071),
                    (0.034, 0.015, 0.007), foam, rotation=(0, 0, -angle), segments=12)

    tub_x, tub_y = -1.16, 0.95
    mouth = (tub_x, tub_y, 0)
    turned_profile(r, "Tub · rounded ceramic bowl", mouth, (
        (0.10, 0.23), (0.59, 0.24), (0.76, 0.34), (0.91, 0.54),
        (1.02, 0.79), (1.075, 1.08), (1.047, 1.17), (0.985, 1.19),
        (0.943, 1.16), (0.90, 0.92), (0.81, 0.70), (0.66, 0.57), (0.10, 0.52),
    ), 0.65, cream, exponent=2.45)
    turned_profile(r, "Tub · soft seafoam lip", mouth, (
        (0.994, 1.098), (1.075, 1.095), (1.107, 1.122), (1.108, 1.175),
        (1.075, 1.213), (1.022, 1.226), (0.974, 1.204), (0.960, 1.170), (0.994, 1.098),
    ), 0.65, mint, exponent=2.45)
    turned_profile(r, "Tub · quiet water", mouth,
                   ((0.08, 1.088), (0.93, 1.088), (0.93, 1.109), (0.08, 1.110)),
                   0.65, water, exponent=2.45)
    for dx in (-0.63, 0.63):
        for dy in (-0.42, 0.35):
            r.ellipsoid("Tub · bun foot", (tub_x + dx, tub_y + dy, 0.15), (0.188, 0.16, 0.15), mint)
    tap_x, tap_y = tub_x - 0.22, tub_y + 0.58
    r.ellipsoid("Tub · spout collar", (tap_x, tap_y, 1.216), (0.108, 0.085, 0.025), lavender)
    r.curve("Tub · ceramic spout", ((tap_x, tap_y, 1.22), (tap_x, tap_y, 1.39),
            (tap_x, tap_y - 0.09, 1.45), (tap_x, tap_y - 0.22, 1.39)), 0.048, cream)
    for dx, paint in ((-0.21, coral), (0.21, mint)):
        r.ellipsoid("Tub · tap handle", (tap_x + dx, tap_y, 1.266), (0.084, 0.081, 0.056), paint)

    float_toy = r.empty("Daisy float bob", (tub_x + 0.39, tub_y - 0.18, 1.13))
    for step in range(6):
        angle = step * tau / 6
        r.ellipsoid("Float daisy petal", (0.106 * cos(angle), 0.106 * sin(angle), 0.005),
                    (0.093, 0.067, 0.037), pink, parent=float_toy, rotation=(0, 0, angle))
    r.ellipsoid("Float daisy center", (0, 0, 0.025), (0.077, 0.077, 0.043), gold, parent=float_toy)
    r.key(float_toy, "location", [(1, 1.13), (25, 1.17), (49, 1.13), (73, 1.156), (97, 1.13)], axis=2)
    r.key(float_toy, "rotation_euler", [(1, -0.05), (25, 0.14), (49, -0.05), (73, 0.11), (97, -0.05)], axis=0)
    r.curve("Water ripple", [(tub_x + 0.39 + 0.25 * cos(i * tau / 16),
                              tub_y - 0.18 + 0.19 * sin(i * tau / 16), 1.114)
                             for i in range(16)], 0.006, glint, cyclic=True)
    for step, (dx, dy, radius) in enumerate(((-0.44, -0.12, 0.081), (-0.51, -0.01, 0.051),
                                               (-0.35, -0.06, 0.061), (-0.41, 0.035, 0.058))):
        z = 1.121 + radius * 0.22
        bubble = r.ellipsoid(f"Foam bob {step + 1}", (tub_x + dx, tub_y + dy, z),
                            (radius, radius, radius * 0.68), foam)
        wiggle = 0.03 if step % 2 == 0 else -0.02
        r.key(bubble, "location", [(1, z), (25, z + wiggle), (49, z), (73, z - wiggle), (97, z)], axis=2)

    toilet_x, toilet_y = 1.40, 1.12
    turned_profile(r, "Potty · ceramic pedestal", (toilet_x, toilet_y - 0.21, 0), (
        (0.10, 0.006), (0.36, 0.006), (0.42, 0.022), (0.45, 0.06),
        (0.44, 0.117), (0.36, 0.169), (0.28, 0.208), (0.245, 0.27),
        (0.27, 0.356), (0.335, 0.422), (0.414, 0.49), (0.48, 0.59),
        (0.51, 0.69), (0.51, 0.74), (0.49, 0.796), (0.40, 0.797),
        (0.39, 0.76), (0.35, 0.69), (0.28, 0.628), (0.14, 0.599),
    ), 1.11, cream)
    r.box("Potty · rounded cistern", (toilet_x, toilet_y + 0.38, 0.992), (0.88, 0.41, 0.76),
          cream, bevel=0.125)
    r.box("Potty · lavender cistern cover", (toilet_x, toilet_y + 0.38, 1.375),
          (0.94, 0.455, 0.127), lavender, bevel=0.053)
    button = r.ellipsoid("Potty · mint flush button", (toilet_x + 0.24, toilet_y + 0.33, 1.445),
                         (0.100, 0.067, 0.028), mint)
    r.key(button, "location", [(1, 1.445), (51, 1.445), (57, 1.425), (65, 1.445), (97, 1.445)], axis=2)
    r.ellipsoid("Potty · hinge housing", (toilet_x, toilet_y + 0.206, 0.817),
                (0.19, 0.10, 0.044), lavender)
    lid = r.empty("PottyLid", (toilet_x, toilet_y + 0.23, 0.813))
    r.ellipsoid("Potty · seafoam seat cover", (0, -0.426, 0.022),
                (0.482, 0.522, 0.073), mint, parent=lid)

    christmas_decor.bath(r, festive, december)

    r.empty("PetSpot", (0, -0.57, 0.073))
    r.empty("TubHit", (tub_x, tub_y, 0.63))
    r.empty("TubSeat", (tub_x - 0.05, tub_y + 0.025, 0.74))
    r.empty("TubBubbles", (tub_x - 0.09, tub_y + 0.02, 1.12))
    r.empty("MirrorGlint", (mirror_x, 2.13, 3.02))
    r.empty("PottyHit", (toilet_x, toilet_y, 0.67))
    r.empty("PottySeat", (toilet_x, toilet_y - 0.20, 0.80))
    r.empty("MessA", (0.62, -1.66, 0))
    r.empty("MessB", (-0.97, -1.51, 0))
    r.empty("MessC", (-0.24, -1.98, 0))
