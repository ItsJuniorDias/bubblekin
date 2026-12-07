"""Editable Bubblekin den: warm carpentry, soft furniture and a garden bay.

In December a Christmas tree takes the pilea's corner and the garden view turns snowy.
"""

from math import cos, pi, sin, sqrt, tau

import christmas_decor


def build(r):
    everyday = r.empty("EverydayDecor", (0, 0, 0))
    festive = r.empty("ChristmasDecor", (0, 0, 0))
    december = christmas_decor.paints(r)
    _shell(r)
    _window(r, everyday, festive, december)
    _sofa(r)
    _shelves_and_clock(r)
    _plant_and_lamp(r, everyday)
    _rug_and_ball(r)
    christmas_decor.den(r, festive, december)
    r.empty("PetSpot", (0.0, -0.7, 0.082))
    r.empty("Toy", (-1.10, -0.94, 0.295))
    r.empty("WindowLight", (-1.57, 2.08, 3.32))
    r.empty("MessA", (-1.22, -1.82, 0.0))
    r.empty("MessB", (0.74, -1.57, 0.0))
    r.empty("MessC", (0.36, -2.03, 0.0))


def _shell(r):
    wall = r.mat("Apricot painted plaster", "F29372")
    cream = r.mat("Apricot cream trim", "FFD498")
    panels = r.mat("Warm painted wainscot", "F6B881")
    joins = r.mat("Honey plank joints", "BB7138")
    boards = [r.mat(f"Honey floor {i + 1}", color, 0.68) for i, color in enumerate((
        "ECAA54", "F2B25B", "E8A050", "F7B95F", "EFAD57",
    ))]
    r.box("Floor underlayment", (0, -2.80, -0.12), (6.86, 10.4, 0.20), joins, 0.025)
    for col in range(13):
        x = (col - 6) * 0.526
        for row in range(6):
            start = max(-8.0, -8.0 - (col % 3) * 0.69 + row * 2.18)
            end = min(2.41, -8.0 - (col % 3) * 0.69 + (row + 1) * 2.18)
            if end - start <= 0.02:
                continue
            r.box(f"Plank {col + 1:02}-{row + 1}", (x, (start + end) / 2, -0.037),
                  (0.516, end - start - 0.01, 0.074), boards[(row * 3 + col) % len(boards)], 0.012)
    r.box("Back wall", (0, 2.52, 4), (6.86, 0.24, 8), wall, 0.035)
    for side in (-1, 1):
        r.box("Side wall return", (side * 3.47, 1.40, 4), (0.21, 2.4, 8), wall, 0.035)
    r.box("Wainscot backing", (0, 2.38, 0.50), (6.79, 0.11, 1.0), panels, 0.035)
    for index in range(18):
        r.box(f"Wainscot panel {index + 1}", ((index - 8.5) * 0.375, 2.315, 0.53),
              (0.35, 0.042, 0.88), cream, 0.02)
    r.box("Wainscot cap", (0, 2.295, 1.04), (6.8, 0.23, 0.14), cream, 0.052)
    r.box("Wainscot base", (0, 2.28, 0.095), (6.8, 0.22, 0.18), cream, 0.055)
    _wallpaper(r)


def _wallpaper(r):
    # One editable relief mesh keeps the repeated wall pattern inexpensive in the game.
    vertices, faces = [], []
    for row in range(9):
        for column in range(9):
            x = -3.08 + column * 0.75 + (row % 2) * 0.38
            z = 1.35 + row * 0.64
            if x > 3.3:
                continue
            for dx, dz, angle, width, height in (
                (-0.058, 0.015, -0.68, 0.035, 0.071),
                (0.057, 0.005, 0.74, 0.035, 0.067),
                (0, 0.080, 0.045, 0.033, 0.063),
            ):
                start = len(vertices)
                vertices.append((x + dx, 2.374, z + dz))
                for radius, y in ((0.67, 2.380), (1.0, 2.396)):
                    for i in range(12):
                        angle_on_leaf = i * tau / 12
                        u = cos(angle_on_leaf) * width * radius
                        v = sin(angle_on_leaf) * height * radius
                        vertices.append((x + dx + u * cos(angle) + v * sin(angle),
                                         y,
                                         z + dz - u * sin(angle) + v * cos(angle)))
                for i in range(12):
                    first, second = start + 1 + i, start + 1 + (i + 1) % 12
                    faces.extend(((start, first, second), (first, first + 12, second + 12, second)))
    r.mesh("Wallpaper pressed sprigs", vertices, faces, r.mat("Embossed apricot", "F8A384"), smooth=True)


def _arch_outline(width, height):
    radius = width / 2
    spring = height - radius
    top = [(radius * cos(i * pi / 32), spring + radius * sin(i * pi / 32)) for i in range(33)]
    return [(-radius, 0), (radius, 0), *top]


def _arch(r, name, at, width, height, depth, paint, border=0):
    x, y, z = at
    outer = _arch_outline(width, height)
    count = len(outer)
    vertices = [(x + u, y + d, z + v) for d in (0, depth) for u, v in outer]
    faces = []
    if border:
        inner = _arch_outline(width - border * 2, height - border * 2)
        vertices += [(x + u, y + d, z + v + border) for d in (0, depth) for u, v in inner]
        for i in range(count):
            following = (i + 1) % count
            faces.extend((
                (i, following, following + 2 * count, i + 2 * count),
                (i + count, i + 3 * count, following + 3 * count, following + count),
                (i + 2 * count, following + 2 * count, following + 3 * count, i + 3 * count),
            ))
    else:
        faces.extend((tuple(range(count)), tuple(reversed(range(count, count * 2)))))
    for i in range(count):
        following = (i + 1) % count
        faces.append((i, i + count, following + count, following))
    body = r.mesh(name, vertices, faces, paint)
    molded = body.modifiers.new("Rounded molded edges", "BEVEL")
    molded.width = 0.035 if border else 0.014
    molded.segments = 3


def _window(r, everyday, festive, december):
    turquoise = r.mat("Sea-glass painted wood", "35ADB3", 0.50, 0.25)
    cream = r.mat("Vanilla sash", "FFE2A5", 0.56)
    sky = r.mat("Garden sky", "78C9ED", 0.80, 0.12, 0.30)
    cloud = r.mat("Cloud white", "FFFBDF", 0.82, 0.12, 0.21)
    sun = r.mat("Lemon sun", "FFDB68", 0.82, 0.08, 0.38)
    hill = r.mat("Fern hill", "6AAE69", 0.92, 0.12, 0.15)
    meadow = r.mat("Meadow green", "B7D878", 0.92, 0.12, 0.18)
    x = -1.57
    _arch(r, "Window sky backboard", (x, 2.343, 1.81), 1.97, 2.26, 0.065, sky)
    _arch(r, "Painted arch frame", (x, 2.116, 1.72), 2.24, 2.42, 0.25, turquoise, 0.145)
    _arch(r, "Cream inner sash", (x, 2.095, 1.82), 1.99, 2.21, 0.17, cream, 0.082)
    r.box("Deep window sill", (x, 2.11, 1.79), (2.32, 0.46, 0.15), cream, 0.060)
    r.box("Horizontal sash bar", (x, 2.142, 2.63), (1.86, 0.13, 0.066), cream, 0.022)
    r.box("Vertical sash bar", (x, 2.141, 2.91), (0.068, 0.13, 2.095), cream, 0.021)
    r.ellipsoid("Round garden sun", (-1.99, 2.286, 3.55), (0.151, 0.027, 0.151), sun)
    for index, (cx, z, scale) in enumerate(((-1.99, 3.11, 1.0), (-1.14, 3.41, 0.85))):
        anchor = r.empty(f"Cloud drift {index + 1}", (cx, 2.276, z))
        for number, (dx, dz, rx, rz) in enumerate((
            (-0.124, 0.0, 0.112, 0.060),
            (0.025, 0.022, 0.140, 0.094),
            (0.161, -0.019, 0.102, 0.047),
        )):
            r.ellipsoid(f"Cloud {index + 1} puff {number + 1}", (dx * scale, 0, dz * scale),
                        (rx * scale, 0.042, rz * scale), cloud, parent=anchor)
        travel = 0.063 if index == 0 else -0.053
        r.key(anchor, "location", ((1, cx), (49, cx + travel), (97, cx)), axis=0)
    hills = ((-0.59, 2.04, 0.37, 0.286), (0.32, 2.10, 0.47, 0.35),
             (-0.26, 1.98, 0.52, 0.21), (0.48, 2.00, 0.42, 0.22))
    for season, name, far, near in ((everyday, "Garden hill", hill, meadow),
                                    (festive, "Snowy hill", december["snow_shade"], december["snow"])):
        for index, (dx, z, width, h) in enumerate(hills):
            r.ellipsoid(f"{name} {index + 1}", (x + dx, 2.265 - index * 0.024, z),
                        (width, 0.028, h), far if index < 2 else near, parent=season)
    christmas_decor.window_pine(r, "Snowy fir", (x - 0.62, 2.235, 2.20), 0.30, december, festive)
    christmas_decor.window_pine(r, "Snowy fir", (x + 0.36, 2.215, 2.30), 0.24, december, festive)


def _sofa(r):
    teal = r.mat("Deep jade upholstery", "469F95", 0.90, 0.13)
    mint = r.mat("Mint upholstery", "69C9B2", 0.94, 0.12)
    pipe = r.mat("Mint piping", "8BDCC3", 0.92, 0.10)
    wood = r.mat("Sofa foot maple", "A8653C", 0.78, 0.16)
    butter = r.mat("Marigold cushion cotton", "FFBF58", 0.91, 0.12)
    coral = r.mat("Coral cushion cotton", "F7837A", 0.91, 0.12)
    couch = r.empty("Mint den sofa", (1.61, 0.68, 0))
    couch.rotation_euler.z = -0.07
    r.box("Sofa foundation", (0, 0.02, 0.37), (2.42, 1.22, 0.53), teal, 0.21, parent=couch)
    r.box("Sofa deep back", (0, 0.54, 0.99), (2.38, 0.54, 1.13), teal, 0.23, parent=couch,
          rotation=(-0.12, 0, 0))
    for side in (-1, 1):
        r.box("Soft back cushion", (side * 0.518, 0.33, 1.04), (1.04, 0.32, 0.91),
              mint, 0.148, parent=couch, rotation=(-0.12, 0, 0))
        r.box("Soft seat cushion", (side * 0.513, -0.052, 0.63), (1.066, 1.03, 0.30),
              mint, 0.132, parent=couch)
        r.ellipsoid("Rolled sofa arm", (side * 1.065, -0.029, 0.77), (0.286, 0.68, 0.33),
                    mint, parent=couch, rotation=(0.10, 0, 0))
        for y in (-0.408, 0.42):
            r.disc("Sofa turned foot", (side * 0.87, y, 0.104), (0.105, 0.101, 0.107),
                   wood, 0.024, parent=couch)
    r.curve("Piping across the sofa apron", [(-1.02, -0.594, 0.42), (-0.72, -0.61, 0.42),
            (0, -0.62, 0.42), (0.72, -0.61, 0.42), (1.02, -0.594, 0.42)],
            0.012, pipe, parent=couch)
    for index, (x, z, size, paint, tilt) in enumerate((
        (-0.55, 1.025, 0.65, butter, -0.13), (0.40, 0.97, 0.56, coral, 0.16),
    )):
        cushion = r.empty(f"Scatter cushion {index + 1}", (x, 0.076, z), parent=couch)
        cushion.rotation_euler = (-0.20, tilt, 0)
        r.box("Rounded cushion", (0, 0, 0), (size, 0.18, size * 0.86), paint, 0.088, parent=cushion)
        r.ellipsoid("Cushion button", (0, -0.099, 0), (0.065, 0.031, 0.065),
                    coral if index == 0 else butter, parent=cushion)


def _shelves_and_clock(r):
    wood = r.mat("Honey maple shelves", "EEAA59", 0.70)
    gold = r.mat("Golden glazed pottery", "F2AB43", 0.51, 0.29)
    cream = r.mat("Porcelain cream", "FFF2D3", 0.54, 0.23)
    coral = r.mat("Papaya pink frame", "E78373", 0.57, 0.22)
    sage = r.mat("Teal hardcover", "5BAFA0")
    lilac = r.mat("Lilac hardcover", "AA83C7")
    rose = r.mat("Coral hardcover", "EF8D83")
    blue = r.mat("Clock blue hands", "507D83", 0.63)
    for shelf, (x, z, width) in enumerate(((0.53, 3.40, 1.10), (1.30, 2.61, 1.40))):
        r.box(f"Floating maple shelf {shelf + 1}", (x, 2.193, z), (width, 0.43, 0.13), wood, 0.058)
        for i, (dx, height, paint, tilt) in enumerate((
            (0.04, 0.39, lilac, 0.05), (0.19, 0.35, sage, -0.16), (0.34, 0.31, rose, -0.19),
        )):
            book = r.empty(f"Shelf {shelf + 1} book {i + 1}", (x + dx, 2.19, z + 0.056))
            book.rotation_euler.y = tilt
            r.box("Book cover", (0, 0, height / 2), (0.132, 0.22, height), paint, 0.035, parent=book)
            r.box("Book spine band", (0, -0.112, 0.095), (0.09, 0.008, 0.025),
                  cream, 0.004, parent=book)
        if shelf == 0:
            r.ellipsoid("Acorn keepsake bowl", (x - 0.28, 2.176, z + 0.201), (0.188, 0.14, 0.142), cream)
            r.ellipsoid("Acorn keepsake lid", (x - 0.28, 2.176, z + 0.299), (0.202, 0.15, 0.104), gold)
            r.ellipsoid("Acorn knob", (x - 0.28, 2.176, z + 0.409), (0.054, 0.052, 0.053), gold)
        else:
            r.box("Stacked book spine", (x - 0.29, 2.16, z + 0.113), (0.39, 0.22, 0.093), rose, 0.029)
            r.box("Stacked book cover", (x - 0.31, 2.16, z + 0.195), (0.35, 0.211, 0.071), gold, 0.021)
    clock = r.empty("Apricot wall clock", (1.40, 2.28, 3.73))
    upright = (pi / 2, 0, 0)
    r.disc("Clock casing", (0, 0, 0), (0.339, 0.339, 0.074), coral, 0.042, parent=clock, rotation=upright)
    r.disc("Clock dial", (0, -0.072, 0), (0.283, 0.283, 0.019), cream, 0.011, parent=clock, rotation=upright)
    for i in range(12):
        a = i * tau / 12
        radius = 0.021 if i % 3 == 0 else 0.012
        r.ellipsoid(f"Clock mark {i + 1}", (sin(a) * 0.233, -0.096, cos(a) * 0.233),
                    (radius, 0.010, radius), gold, parent=clock, segments=12)
    r.box("Hour hand", (-0.033, -0.103, 0.044), (0.028, 0.018, 0.12),
          blue, 0.010, parent=clock, rotation=(0, -0.58, 0))
    r.box("Minute hand", (0.048, -0.107, 0.065), (0.022, 0.017, 0.18),
          blue, 0.008, parent=clock, rotation=(0, 0.65, 0))
    second_hand = r.empty("Clock hand pivot", (0, -0.109, 0), parent=clock)
    r.box("Playful second hand", (0, 0, 0.083), (0.013, 0.015, 0.193),
          coral, 0.005, parent=second_hand)
    r.ellipsoid("Clock hand button", (0, -0.127, 0), (0.035, 0.018, 0.035), gold, parent=clock)
    r.key(second_hand, "rotation_euler", ((1, -0.20), (25, -0.05), (49, 0.17), (73, -0.08), (97, -0.20)), axis=1)


def _plant_and_lamp(r, everyday):
    terracotta = r.mat("Apricot terracotta planter", "D77961", 0.87)
    glaze = r.mat("Planter glazed lip", "E9987D", 0.56, 0.22)
    soil = r.mat("Warm potting soil", "895335", 0.97, 0.08)
    leaves = [r.mat("Cool pilea leaves", "52A870", 0.75, 0.18),
              r.mat("New pilea growth", "7EBC73", 0.70, 0.22)]
    plant = r.empty("Pilea in a terracotta pot", (-1.45, 0.38, 0), parent=everyday)
    _round_body(r, "Tapered planter", [(0.235, 0.03), (0.267, 0.057), (0.323, 0.42),
                (0.312, 0.451), (0.272, 0.451)], terracotta, plant)
    r.disc("Molded planter lip", (0, 0, 0.428), (0.341, 0.331, 0.062), glaze, 0.032, parent=plant)
    r.disc("Soil inset", (0, 0, 0.486), (0.288, 0.277, 0.014), soil, 0.011, parent=plant)
    for i, (end, tilt, radius) in enumerate((
        ((-0.46, -0.03, 0.91), -0.98, 0.31), ((0.40, -0.085, 0.94), 1.04, 0.33),
        ((-0.36, 0.03, 1.15), -0.67, 0.32), ((0.31, 0.06, 1.30), 0.63, 0.31),
        ((-0.045, 0.035, 1.49), -0.095, 0.35),
    )):
        blade = r.empty(f"Pilea stem pivot {i + 1}", (0, 0, 0.47), parent=plant)
        x, y, z = end[0], end[1], end[2] - 0.47
        r.curve("Soft green stem", [(0, 0, 0), (x * 0.4, y, z * 0.55), (x, y, z)],
                0.017, leaves[0], parent=blade)
        r.ellipsoid("Rounded pilea leaf", (x, y - 0.008, z), (radius * 0.51, 0.066, radius),
                    leaves[i % 2], parent=blade, rotation=(0.10, tilt, 0))
        wave = (0.036 + i * 0.007) * (-1 if i % 2 == 0 else 1)
        r.key(blade, "rotation_euler", ((1, 0.0), (27, wave), (63, -wave * 0.55), (97, 0.0)), axis=1)
    lamp = r.empty("Honey floor lantern", (2.58, 1.43, 0))
    brass = r.mat("Warm lamp stem", "BE7642", 0.64, 0.20)
    peach = r.mat("Apricot parchment lampshade", "FBD898", 0.85, 0.10, 0.12)
    blush = r.mat("Rose lamp piping", "DD9279", 0.76)
    inner = r.mat("Warm lamp diffuser", "FFEBB7", 0.85, 0.09, 0.28)
    r.disc("Weighted lamp base", (0, 0, 0.070), (0.30, 0.29, 0.072), brass, 0.045, parent=lamp)
    r.disc("Turned lamp stem", (0, 0, 0.965), (0.045, 0.045, 0.90), brass, 0.024, parent=lamp)
    _round_body(r, "Parchment shade", [(0.34, 1.88), (0.35, 1.905), (0.242, 2.22),
                (0.222, 2.241), (0.199, 2.222)], peach, lamp)
    r.disc("Lamp lower piping", (0, 0, 1.894), (0.346, 0.346, 0.026), blush, 0.018, parent=lamp)
    r.disc("Lamp diffuser", (0, 0, 1.872), (0.302, 0.302, 0.012), inner, 0.009, parent=lamp)


def _round_body(r, name, levels, paint, parent):
    segments = 40
    vertices = [(radius * cos(i * tau / segments), radius * sin(i * tau / segments), z)
                for radius, z in levels for i in range(segments)]
    faces = [tuple(reversed(range(segments)))]
    for level in range(len(levels) - 1):
        for i in range(segments):
            first, second = level * segments + i, level * segments + (i + 1) % segments
            faces.append((first, second, second + segments, first + segments))
    faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)


def _rug_and_ball(r):
    lilac = r.mat("Lilac rug binding", "AB8CCC", 0.99, 0.08)
    cream = r.mat("Warm cream rug thread", "FFE7AE", 0.99, 0.08)
    blue = r.mat("Cornflower woven rug", "659ECE", 0.99, 0.06)
    rose = r.mat("Play ball soft blush", "EF816C", 0.63, 0.22)
    yellow = r.mat("Play ball cream stripe", "FFD786", 0.60, 0.22)
    rug = r.empty("Oval play rug", (-0.04, -0.68, 0))
    r.disc("Rug rolled binding", (0, 0, 0.030), (1.58, 1.045, 0.031), lilac, 0.025, parent=rug)
    r.disc("Rug cream inset", (0, 0, 0.055), (1.455, 0.931, 0.011), cream, 0.007, parent=rug)
    r.disc("Rug woven center", (0, 0, 0.064), (1.418, 0.898, 0.012), blue, 0.009, parent=rug)
    for i in range(18):
        a = i * tau / 18
        r.ellipsoid(f"Rug stitch {i + 1}", (1.303 * cos(a), 0.788 * sin(a), 0.078),
                    (0.050, 0.022, 0.010), cream, parent=rug, rotation=(0, 0, a + pi / 2), segments=12)
    ball = r.empty("PlayBall", (-1.10, -0.94, 0.295))
    ball.rotation_euler = (0.20, -0.36, 0.08)
    radius = 0.225
    r.ellipsoid("Ball molded body", (0, 0, 0), (radius, radius, radius), rose, parent=ball, segments=32)
    levels = [(sqrt((radius + 0.0018) ** 2 - z ** 2), z) for z in (-0.032, -0.019, 0.0, 0.019, 0.032)]
    # The stripe is a narrow curved belt on the surface. It has no caps that could cut into the ball.
    segments = 48
    vertices = [(width * cos(i * tau / segments), width * sin(i * tau / segments), z)
                for width, z in levels for i in range(segments)]
    faces = []
    for level in range(len(levels) - 1):
        for i in range(segments):
            first, second = level * segments + i, level * segments + (i + 1) % segments
            faces.append((first, second, second + segments, first + segments))
    r.mesh("Ball curved stripe", vertices, faces, yellow, parent=ball, smooth=True)
