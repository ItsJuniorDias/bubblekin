"""Editable three-bay market for Bubblekin's sliding full-screen shop. In December the bays wear the
Christmas pieces from christmas_decor."""

from math import cos, pi, sin, tau

import christmas_decor


DISPLAY_COLUMNS = (-1.23, 0, 1.23)
RUG_CENTER_Y = -1.96
RUG_SURFACE_Z = 0.043
BAYS = (
    ("Food", -5.4, "DFA481", "F5C8A5", "6AAE91", "9ED1AB"),
    ("Outfits", 0.0, "AD8AB8", "D7BCE0", "A766A0", "C995BE"),
    ("Coins", 5.4, "73B6AE", "B3DBCF", "D6A354", "EFC579"),
)


def build(r):
    festive = r.empty("ChristmasDecor", (0, 0, 0))
    december = christmas_decor.paints(r)
    _shop_shell(r)
    for name, x, exterior, interior, accent, display in BAYS:
        center = r.empty(f"{name} bay", (x, 0, 0))
        sign = _bay(r, name, center, exterior, interior, accent, display)
        r.empty(f"ShopCamera{name}", (x + 0.18, -8.8, 3.75))
        r.empty(f"ShopAim{name}", (x, 0.7, 2.04))
        r.empty(f"ShopHost{name}", (0.0, RUG_CENTER_Y + 0.16, RUG_SURFACE_Z + 0.002), parent=center)
        if name == "Coins":
            _coin_display(r, center)
        else:
            _product_display(r, name, center, accent, display)
        # The sign's snow hangs from the sign, so it sways along with it.
        christmas_decor.shop_sign(r, r.empty(f"ChristmasDecor · {name} sign", (0, 0, 0), parent=sign), december)
        christmas_decor.shop_bay(r, r.empty(f"{name} bay · Christmas", (x, 0, 0), parent=festive), december, name)


def _shop_shell(r):
    plaster = r.mat("Market warm cream plaster", "EFCCAF", 0.91)
    join = r.mat("Market deep honey floor joints", "C28A58", 0.88)
    golden = [r.mat(f"Market honey plank {i + 1}", tint, 0.79) for i, tint in enumerate((
        "E7B470", "ECB875", "E3AE69", "ECC181", "E8B677",
    ))]
    cream = r.mat("Market vanilla carpentry", "F8E4BC", 0.80)
    oak = r.mat("Market round maple moldings", "DEA978", 0.78)
    blush = r.mat("Market coral wall trim", "CF947C", 0.88)
    r.box("Shadowless plaster back wall", (0, 3.25, 4), (17.7, 0.25, 8), plaster, 0.045)
    for side in (-1, 1):
        r.box("Shadowless plaster end return", (side * 8.77, 2.04, 4),
              (0.18, 2.22, 8), plaster, 0.040)
    r.box("Market floor foundation", (0, -3.1, -0.098), (17.48, 12.7, 0.164), join, 0.035)
    for row in range(16):
        y = -9.11 + row * 0.78
        for col in range(9):
            start = max(-8.73, -10.42 + col * 2.48 + (row % 3) * 0.73)
            end = min(8.73, -10.42 + (col + 1) * 2.48 + (row % 3) * 0.73)
            if end - start < 0.025:
                continue
            r.box(f"Market plank {row + 1:02}-{col + 1}", ((start + end) / 2, y, -0.039),
                  (end - start - 0.01, 0.768, 0.078), golden[(row + col * 3) % len(golden)], 0.011)
    r.box("Continuous vanilla skirting", (0, 2.985, 0.168), (17.4, 0.22, 0.33), cream, 0.062)
    r.box("Continuous upper gallery stringer", (0, 3.00, 5.77), (17.4, 0.24, 0.19), blush, 0.076)
    r.box("Upper gallery highlights", (0, 2.876, 5.81), (17.4, 0.085, 0.050), oak, 0.021)
    for x in (-8.46, -2.72, 2.72, 8.46):
        post = r.empty("Rounded gallery pilaster", (x, 2.65, 0))
        r.box("Pilaster foot", (0, 0, 0.23), (0.45, 0.39, 0.46), oak, 0.097, parent=post)
        r.box("Pilaster face", (0, 0.01, 2.96), (0.27, 0.28, 5.57), cream, 0.115, parent=post)
        r.box("Pilaster simple cap", (0, 0, 5.66), (0.45, 0.42, 0.26), oak, 0.083, parent=post)
    for x in (-7.06, -4.09, -1.34, 1.41, 4.15, 7.18):
        r.ellipsoid("Gallery upper plaster leaf", (x, 3.085, 6.36), (0.12, 0.031, 0.234),
                    cream, rotation=(0, 0.23 if x > 0 else -0.23, 0), segments=16)


def _flat_arch(r, name, width, height, y, z, depth, paint, center):
    radius = width / 2
    spring = height - radius
    outline = [(-radius, 0), (radius, 0)]
    outline.extend((radius * cos(i * pi / 28), spring + radius * sin(i * pi / 28)) for i in range(29))
    count = len(outline)
    vertices = [(x, y + d, z + h) for d in (0, depth) for x, h in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, i + count, j + count, j))
    arch = r.mesh(name, vertices, faces, paint, parent=center)
    bevel = arch.modifiers.new("Rounded arch rims", "BEVEL")
    bevel.width = 0.066
    bevel.segments = 3


def _bay(r, name, center, exterior, interior, accent, display):
    outline = r.mat(f"{name} painted arch outer", exterior, 0.85)
    inset = r.mat(f"{name} cream-painted inset", interior, 0.93)
    highlight = r.mat(f"{name} accent wood", accent, 0.80)
    seat = r.mat(f"{name} hue woven through rug", display, 0.96)
    spice = r.mat("Market sign maple edging", "DCAC7B", 0.77)
    cream = r.mat("Market vanilla carpentry", "F8E4BC", 0.80)
    glass = r.mat("Market milky ceiling bulbs", "FFE8AD", 0.78, 0.20, 0.16)
    _flat_arch(r, f"{name} gallery arch frame", 5.14, 5.47, 2.782, 0.083, 0.31, outline, center)
    _flat_arch(r, f"{name} gallery panel", 4.88, 5.22, 2.677, 0.178, 0.22, cream, center)
    _flat_arch(r, f"{name} gallery color inside arch", 4.67, 5.02, 2.572, 0.262, 0.22, inset, center)
    r.box("Recessed rear measure rail", (0, 2.455, 0.53), (4.59, 0.236, 0.18), outline, 0.048, parent=center)
    for side in (-1, 1):
        lamp = r.empty("Small niche globe lamp", (side * 1.65, 2.19, 4.15), parent=center)
        r.box("Sconce rounded mount", (0, 0.118, 0.043), (0.20, 0.13, 0.35), highlight, 0.052, parent=lamp)
        r.curve("Sconce brass arm", [(0, 0.065, -0.088), (0, -0.090, -0.095), (0, -0.111, 0.002)],
                0.025, spice, parent=lamp)
        r.ellipsoid("Milk glass sconce globe", (0, -0.113, 0.082), (0.107, 0.096, 0.106),
                    glass, parent=lamp, segments=18)
    r.disc("Shop rug bound edge", (0, RUG_CENTER_Y, 0.018), (2.03, 0.68, 0.017), highlight,
           0.013, parent=center)
    r.disc("Shop rug field", (0, RUG_CENTER_Y, RUG_SURFACE_Z - 0.011), (1.94, 0.606, 0.011), seat,
           0.008, parent=center)
    for i in range(16):
        angle = i * tau / 16
        r.ellipsoid("Shop rug woven dash", (1.75 * cos(angle), RUG_CENTER_Y + 0.51 * sin(angle), 0.044),
                    (0.048, 0.018, 0.006), cream, parent=center,
                    rotation=(0, 0, angle + pi / 2), segments=10)
    return _sign(r, name, center, highlight, cream)


def _sign(r, name, center, main, cream):
    maple = r.mat("Market sign maple edging", "DCAC7B", 0.77)
    blush = r.mat("Market sign dusty peach highlight", "D9967E", 0.81)
    gold = r.mat("Market emblem gold", "EDBB66", 0.70, 0.22)
    flower = r.mat("Market emblem warm cream", "FFF0C8", 0.78)
    sign = r.empty(f"{name} moving category badge", (0, 2.32, 4.53), parent=center)
    r.key(sign, "rotation_euler", ((1, -0.042), (49, 0.049), (97, -0.042)), axis=1)
    for side in (-1, 1):
        r.curve("Woven category sign cord", [(side * 0.51, 0.19, 0.46),
                (side * 0.39, 0.083, 0.36), (side * 0.56, 0.039, 0.09)],
                0.018, maple, parent=sign)
    r.box("Category sign plank", (0, 0.046, 0.003), (1.75, 0.22, 0.61), maple, 0.156, parent=sign)
    r.box("Category sign enamel insert", (0, -0.072, 0.007), (1.62, 0.079, 0.52), main, 0.119, parent=sign)
    for side in (-1, 1):
        r.ellipsoid("Enamel sign stud", (side * 0.623, -0.117, 0.012), (0.046, 0.022, 0.046),
                    cream, parent=sign, segments=14)
    if name == "Food":
        r.ellipsoid("Store emblem pear base", (-0.055, -0.143, -0.053), (0.183, 0.057, 0.141),
                    flower, parent=sign, segments=20)
        r.ellipsoid("Store emblem pear shoulder", (-0.049, -0.141, 0.037), (0.127, 0.061, 0.137),
                    flower, parent=sign, segments=20)
        r.ellipsoid("Store emblem pear leaf", (0.113, -0.153, 0.130), (0.118, 0.022, 0.040),
                    gold, parent=sign, rotation=(0, -0.46, 0), segments=18)
    elif name == "Outfits":
        r.ellipsoid("Store emblem bow loop left", (-0.15, -0.146, 0.031), (0.161, 0.043, 0.113),
                    flower, parent=sign, rotation=(0, 0.30, 0), segments=20)
        r.ellipsoid("Store emblem bow loop right", (0.15, -0.146, 0.031), (0.161, 0.043, 0.113),
                    flower, parent=sign, rotation=(0, -0.30, 0), segments=20)
        r.ellipsoid("Store emblem bow center", (0, -0.200, 0.022), (0.079, 0.038, 0.078),
                    blush, parent=sign, segments=16)
        for side in (-1, 1):
            r.box("Store emblem bow tail", (side * 0.077, -0.145, -0.107), (0.08, 0.043, 0.18),
                  flower, 0.032, parent=sign, rotation=(0, -side * 0.40, 0))
    else:
        r.disc("Store emblem coin", (0, -0.157, 0), (0.213, 0.213, 0.049), gold, 0.022,
               parent=sign, rotation=(pi / 2, 0, 0))
        r.disc("Store emblem coin face", (0, -0.205, 0), (0.165, 0.165, 0.015), flower, 0.012,
               parent=sign, rotation=(pi / 2, 0, 0))
        _coin_star(r, "Store emblem coin star", (0, -0.225, 0), 0.106, maple, sign)
    return sign


def _plinth(r, name, x, top, center, top_color, border, body):
    r.disc(f"{name} rounded display base", (x, 0.65, top - 0.094), (0.465, 0.411, 0.064),
           body, 0.031, parent=center)
    r.disc(f"{name} thin trim", (x, 0.65, top - 0.042), (0.472, 0.418, 0.019),
           border, 0.014, parent=center)
    r.disc(f"{name} flat display top", (x, 0.65, top - 0.021), (0.442, 0.39, 0.021),
           top_color, 0.013, parent=center)


def _ledge(r, name, level, center, wood, trim):
    r.box(f"{name} shelf", (0, 1.14, level - 0.226), (4.36, 1.87, 0.139),
          wood, 0.068, parent=center)
    r.box(f"{name} front shelf fascia", (0, 0.195, level - 0.271), (4.39, 0.136, 0.169),
          trim, 0.066, parent=center)
    for side in (-1, 1):
        r.box(f"{name} shelf brace", (side * 1.72, 1.82, level - 0.389), (0.15, 0.57, 0.30),
              trim, 0.071, parent=center, rotation=(-0.37, 0, 0))


def _product_display(r, name, center, accent, display):
    base = r.mat(f"{name} display enamel", accent, 0.77)
    top = r.mat(f"{name} softly painted podium", display, 0.84)
    cream = r.mat("Market vanilla carpentry", "F8E4BC", 0.80)
    oak = r.mat("Market round maple moldings", "DEA978", 0.78)
    for row, top_height in enumerate((2.66, 1.20)):
        _ledge(r, f"{name} display {row + 1}", top_height, center, cream, oak)
        for col, x in enumerate(DISPLAY_COLUMNS):
            index = row * 3 + col + 1
            marker = f"{name}{index:02}"
            r.box(f"{name} recessed stock backrest {index}", (x, 2.293, top_height + 0.411),
                  (1.104, 0.15, 1.022), top, 0.059, parent=center)
            _plinth(r, f"{name} stand {index}", x, top_height, center, cream, top, base)
            r.empty(marker, (x, 0.65, top_height), parent=center)
            r.ellipsoid(f"{name} front stand badge {index}", (x, 0.206, top_height - 0.087),
                        (0.073, 0.020, 0.049), top, parent=center, segments=14)


def _coin_star(r, name, at, size, color, parent):
    x, y, z = at
    direction = [(cos(pi / 2 + i * tau / 8), sin(pi / 2 + i * tau / 8)) for i in range(8)]
    vertices = []
    for depth in (0, 0.016):
        for i, (u, v) in enumerate(direction):
            radius = size if i % 2 == 0 else size * 0.425
            vertices.append((x + u * radius, y + depth, z + v * radius))
    count = len(direction)
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, i + count, j + count, j))
    obj = r.mesh(name, vertices, faces, color, parent=parent)
    bevel = obj.modifiers.new("Worn star relief", "BEVEL")
    bevel.width = 0.006
    bevel.segments = 3


def _standing_coin(r, name, center, at, radius, tilt, gold, face, bronze):
    coin = r.empty(name, at, parent=center)
    coin.rotation_euler = (tilt, 0, -0.21)
    upright = (pi / 2, 0, 0)
    r.disc("Embossed coin broad edge", (0, 0, 0), (radius, radius, 0.036), bronze,
           0.017, parent=coin, rotation=upright)
    r.disc("Embossed coin rim", (0, -0.033, 0), (radius * 0.96, radius * 0.96, 0.016), gold,
           0.014, parent=coin, rotation=upright)
    r.disc("Embossed coin face", (0, -0.048, 0), (radius * 0.73, radius * 0.73, 0.013), face,
           0.008, parent=coin, rotation=upright)
    _coin_star(r, "Pressed coin spark", (0, -0.064, 0), radius * 0.58, bronze, coin)


def _stack(r, center, name, x, y, z, count, radius, gold, face, bronze):
    pile = r.empty(name, (x, y, z), parent=center)
    for i in range(count):
        wiggle = 0.017 * sin(i * 1.63)
        r.disc(f"Round coin {i + 1}", (wiggle, -wiggle * 0.6, 0.029 + i * 0.058),
               (radius, radius, 0.029), gold if i % 3 == 0 else bronze,
               0.016, parent=pile)
    r.disc("Coin stack top inset", (wiggle, -wiggle * 0.6, count * 0.058),
           (radius * 0.73, radius * 0.73, 0.012), face, 0.007, parent=pile)


def _coin_display(r, center):
    base = r.mat("Coins display enamel", "D6A354", 0.77)
    border = r.mat("Coins softly painted podium", "EFC579", 0.84)
    cream = r.mat("Market vanilla carpentry", "F8E4BC", 0.80)
    oak = r.mat("Market round maple moldings", "DEA978", 0.78)
    gold = r.mat("Coins cast honey gold", "EBB65B", 0.65, 0.26)
    face = r.mat("Coins light gold centers", "FBD583", 0.68, 0.22)
    bronze = r.mat("Coins stamped amber edge", "D89B46", 0.71, 0.21)
    aqua = r.mat("Coins painted cabinet jade", "83BCAD", 0.81)
    height = 1.44
    _ledge(r, "Coin display counter", height, center, cream, oak)
    r.box("Tall curved coin display counter", (0, 1.084, 0.621), (4.35, 1.70, 1.25),
          aqua, 0.166, parent=center)
    for col, x in enumerate(DISPLAY_COLUMNS):
        r.box(f"Coin cabinet inset {col + 1}", (x, 0.226, 0.650), (1.083, 0.113, 0.823),
              cream, 0.056, parent=center)
        r.ellipsoid(f"Coin cabinet handle {col + 1}", (x, 0.142, 0.874), (0.152, 0.045, 0.047),
                    oak, parent=center, segments=16)
        _plinth(r, f"Coin stand {col + 1}", x, height, center, cream, border, base)
        r.empty(f"Coins{col + 1:02}", (x, 0.65, height), parent=center)
    x = DISPLAY_COLUMNS[0]
    _stack(r, center, "Small change stack", x - 0.096, 0.737, height, 4, 0.186, gold, face, bronze)
    _standing_coin(r, "Small change front token", center, (x + 0.126, 0.461, height + 0.157),
                   0.167, 0.13, gold, face, bronze)
    _stack(r, center, "Middle wallet fan left", -0.18, 0.715, height, 5, 0.156, gold, face, bronze)
    _stack(r, center, "Middle wallet tall stack", 0.12, 0.756, height, 8, 0.181, gold, face, bronze)
    _standing_coin(r, "Middle wallet stamped token", center, (0.011, 0.396, height + 0.185),
                   0.190, 0.28, gold, face, bronze)
    x = DISPLAY_COLUMNS[2]
    _stack(r, center, "Big treasury outer stack", x + 0.191, 0.772, height, 7, 0.147, gold, face, bronze)
    _stack(r, center, "Big treasury highest stack", x - 0.125, 0.795, height, 11, 0.182, gold, face, bronze)
    _stack(r, center, "Big treasury foot stack", x + 0.142, 0.504, height, 3, 0.153, gold, face, bronze)
    _standing_coin(r, "Big treasury stamped token", center, (x - 0.081, 0.384, height + 0.209),
                   0.223, 0.18, gold, face, bronze)
