"""December dressing for the Bubblekin rooms and the shop, modeled with the same soft kit as the rooms.

Each room module builds its Christmas pieces under a `ChristmasDecor` empty and keeps the pieces
they replace under `EverydayDecor`. Both ship in the room's runtime file. The game shows the
Christmas pieces while the Christmas Market is open, every December, and the everyday pieces the
rest of the year (SeasonalDecor.dress). The shop only adds pieces, so it has no `EverydayDecor`.
"""

import random
from math import atan2, cos, pi, radians, sin, sqrt, tau

from bpy_extras.anim_utils import action_get_channelbag_for_slot

BULBS = ("bulb_warm", "bulb_pink", "bulb_mint", "bulb_lilac")
# Snowflakes shrink to this between falls: never zero, which a transform cannot turn into a rotation.
VANISH = 0.02
BAUBLES = ("holly", "gold", "cream", "lilac", "mint")

DAY = {
    "pine": "3E9B6E", "pine_light": "58B381", "wire": "2E6A50",
    "holly": "E4535C", "gold": "F2B544", "star": "FFC955", "cream": "FFF3DC", "berry": "D63A45",
    "mint": "79D0B5", "lilac": "B49AE0", "trunk": "8F5A37",
    "snow": "F2F8FB", "snow_shade": "D6E7F1", "flake": "FFFFFF", "window_pine": "5FA58E",
    "ginger": "C97C45", "ginger_dark": "8A4F2B", "icing": "FFF8EE", "candle": "FFD27A",
    "bulb_warm": "FFCF5C", "bulb_pink": "FF86A8", "bulb_mint": "6FE3BE", "bulb_lilac": "B399FF",
    "coal": "3B3445", "carrot": "F2913D", "blush": "F5A3B7",
}
# The loft at night: the same pieces in the moonlit palette, with the lights turned up.
NIGHT = DAY | {
    "pine": "3C6E8A", "pine_light": "4C82A0", "wire": "3A3F6E",
    "holly": "B4588C", "gold": "E3BE84", "star": "FFD98F", "cream": "D9D1EA", "berry": "A34A7C",
    "mint": "7099C2", "lilac": "9D8DCF",
    "snow": "BAC0EC", "snow_shade": "9CA2DA", "flake": "E8E6FF", "window_pine": "56609E",
}

# Tree tiers: (base height, radius, height, lobes, lobe phase). Each tier is a soft cone whose rim
# ripples into rounded branch tips.
TIERS = (
    (0.52, 0.70, 0.80, 9, 0.30),
    (0.93, 0.57, 0.70, 8, 1.10),
    (1.28, 0.44, 0.60, 7, 0.50),
    (1.60, 0.30, 0.52, 6, 1.70),
)
# A star's rings from the rim in: (scale of the outline, rise toward the face as a fraction of depth).
STAR_PROFILE = ((0.98, 0.34), (0.93, 0.60), (0.84, 0.78), (0.70, 0.90), (0.50, 0.97), (0.28, 0.995))
# (radius, height, lobe depth) as fractions of a tier, from the underside up to the tip.
TIER_PROFILE = (
    (0.00, 0.10, 0.00), (0.55, 0.02, 0.06), (0.90, 0.00, 0.10), (1.00, 0.05, 0.11),
    (0.96, 0.12, 0.10), (0.80, 0.30, 0.08), (0.55, 0.55, 0.06), (0.30, 0.80, 0.04),
    (0.12, 0.95, 0.02), (0.00, 1.00, 0.00),
)


def paints(r, night=False):
    colors = NIGHT if night else DAY
    glow = {key: 1.6 if night else 0.75 for key in BULBS} | {
        "star": 0.9 if night else 0.35, "flake": 0.7 if night else 0.45,
        "snow": 0.2 if night else 0.16, "snow_shade": 0.18 if night else 0.14,
        "window_pine": 0.12, "candle": 1.2,
    }
    finish = {"gold": (0.30, 0.50), "star": (0.62, 0.40), "holly": (0.48, 0.30),
              "berry": (0.35, 0.40), "lilac": (0.55, 0.25), "mint": (0.55, 0.25), "icing": (0.70, 0.20)}
    return {
        key: r.mat("Christmas · " + key.replace("_", " "), color, *finish.get(key, (0.80, 0.18)),
                   glow=glow.get(key, 0.0))
        for key, color in colors.items()
    }


# region Shapes

def _turned(rings, at, segments, lobes=0, phase=0.0):
    """Vertices and faces of a surface of revolution. Rings run (radius, height, lobe depth) from the
    bottom up; a zero radius closes that end to a point, otherwise the end gets a flat cap."""
    vertices, rows = [], []
    for radius, z, lobe in rings:
        if radius <= 0.0:
            rows.append([len(vertices)])
            vertices.append((at[0], at[1], at[2] + z))
            continue
        row = []
        for i in range(segments):
            a = i * tau / segments
            reach = radius * (1.0 + lobe * cos(lobes * a + phase)) if lobes else radius
            row.append(len(vertices))
            vertices.append((at[0] + reach * cos(a), at[1] + reach * sin(a), at[2] + z))
        rows.append(row)
    faces = []
    if len(rows[0]) > 1:
        faces.append(tuple(reversed(rows[0])))
    for lower, upper in zip(rows, rows[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            if len(lower) == 1:
                faces.append((lower[0], upper[j], upper[i]))
            elif len(upper) == 1:
                faces.append((lower[i], lower[j], upper[0]))
            else:
                faces.append((lower[i], lower[j], upper[j], upper[i]))
    if len(rows[-1]) > 1:
        faces.append(tuple(rows[-1]))
    return vertices, faces


def lathe(r, name, rings, paint, at=(0.0, 0.0, 0.0), parent=None, segments=40, lobes=0, phase=0.0):
    vertices, faces = _turned(rings, at, segments, lobes, phase)
    return r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)


def dots(r, name, centers, radius, paint, parent=None, segments=10):
    """Several small balls as one mesh: snowflakes, berries."""
    rings = [(radius * sin(pi * k / 6) if 0 < k < 6 else 0.0, -radius * cos(pi * k / 6), 0.0) for k in range(7)]
    vertices, faces = [], []
    for center in centers:
        ball, ball_faces = _turned(rings, center, segments)
        offset = len(vertices)
        vertices += ball
        faces += [tuple(index + offset for index in face) for face in ball_faces]
    return r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)


def star(r, name, at, outer, inner, depth, paint, parent=None, rotation=(0.0, 0.0, 0.0)):
    """A chubby five-point star facing the camera: star-shaped rings rounding up into a pillow.
    The rings let the normals turn gradually, so the edges shade cleanly in the game."""
    rim = []
    for i in range(10):
        a = pi / 2 + i * pi / 5
        radius = outer if i % 2 == 0 else inner
        rim.append((radius * cos(a), radius * sin(a)))
    vertices = [(x, 0.0, z) for x, z in rim]
    faces = []
    for side in (-1, 1):
        previous = list(range(10))
        for scale, rise in STAR_PROFILE:
            start = len(vertices)
            vertices += [(x * scale, side * depth * rise, z * scale) for x, z in rim]
            current = list(range(start, start + 10))
            for i in range(10):
                j = (i + 1) % 10
                quad = (previous[i], previous[j], current[j], current[i])
                faces.append(quad if side < 0 else quad[::-1])
            previous = current
        center = len(vertices)
        vertices.append((0.0, side * depth, 0.0))
        for i in range(10):
            fan = (previous[i], previous[(i + 1) % 10], center)
            faces.append(fan if side < 0 else fan[::-1])
    body = r.mesh(name, vertices, faces, paint, parent=parent, smooth=True)
    body.location = at
    body.rotation_euler = rotation
    return body


def bauble(r, name, at, radius, paint, cap, parent=None):
    r.ellipsoid(name, at, (radius, radius, radius), paint, parent=parent, segments=16)
    r.disc(name + " cap", (at[0], at[1], at[2] + radius * 0.96), (radius * 0.30, radius * 0.30, radius * 0.16),
           cap, radius * 0.08, parent=parent)


def bow(r, name, at, size, paint, parent=None, rotation=(0.0, 0.0, 0.0)):
    """A ribbon bow facing the camera: two loops, a knot and two tails."""
    knot = r.empty(name, at, parent)
    knot.rotation_euler = rotation
    for side in (-1, 1):
        r.ellipsoid("Bow loop", (side * size * 0.52, 0.0, size * 0.10), (size * 0.50, size * 0.20, size * 0.30),
                    paint, parent=knot, rotation=(0.0, -side * 0.38, 0.0), segments=16)
        r.box("Bow ribbon tail", (side * size * 0.30, 0.012, -size * 0.50), (size * 0.20, size * 0.08, size * 0.72),
              paint, size * 0.035, parent=knot, rotation=(0.0, -side * 0.30, 0.0))
    r.ellipsoid("Bow knot", (0.0, -size * 0.10, 0.0), (size * 0.20, size * 0.16, size * 0.20), paint,
                parent=knot, segments=14)
    return knot


def present(r, name, at, size, box, ribbon, turn=0.0, parent=None):
    width, depth, height = size
    gift = r.empty(name, at, parent)
    gift.rotation_euler.z = turn
    rounding = min(size) * 0.10
    r.box("Gift box", (0.0, 0.0, height / 2), size, box, rounding, parent=gift)
    for band in ((width * 0.18, depth + 0.014, height + 0.012), (width + 0.014, depth * 0.18, height + 0.012)):
        r.box("Gift ribbon band", (0.0, 0.0, height / 2), band, ribbon, rounding + 0.006, parent=gift)
    bow(r, "Gift bow", (0.0, 0.0, height + min(width, depth) * 0.10), min(width, depth) * 0.34, ribbon, gift)
    return gift


def stocking(r, name, hook, body, trim, p, parent=None, toe=1):
    """A knitted stocking hanging from `hook`, its foot pointing along x by `toe`."""
    sock = r.empty(name, hook, parent)
    r.curve("Stocking hanging loop", [(-0.035, 0.0, -0.075), (0.0, 0.0, -0.005), (0.035, 0.0, -0.075)],
            0.011, p["gold"], parent=sock)
    r.box("Stocking cuff", (0.0, 0.0, -0.135), (0.25, 0.13, 0.13), p["cream"], 0.055, parent=sock)
    r.box("Stocking leg", (0.0, 0.0, -0.30), (0.20, 0.105, 0.26), body, 0.07, parent=sock)
    r.box("Stocking foot", (toe * 0.055, 0.0, -0.43), (0.31, 0.105, 0.16), body, 0.075, parent=sock)
    r.ellipsoid("Stocking toe patch", (toe * 0.165, -0.004, -0.43), (0.068, 0.056, 0.078), trim,
                parent=sock, segments=16)
    r.ellipsoid("Stocking heel patch", (-toe * 0.06, -0.004, -0.46), (0.062, 0.056, 0.058), trim,
                parent=sock, segments=16)
    r.ellipsoid("Stocking cuff pompom", (toe * 0.125, -0.06, -0.12), (0.04, 0.04, 0.04), trim,
                parent=sock, segments=14)
    return sock


def candy_cane(r, name, at, p, parent=None, length=0.36, hook=0.065, thick=0.021, rotation=(0.0, 0.0, 0.0)):
    """A striped cane: alternating short pieces up the shaft and round the hook."""
    cane = r.empty(name, at, parent)
    cane.rotation_euler = rotation
    line = [(0.0, 0.0, -length), (0.0, 0.0, 0.0)]
    line += [(-hook + hook * cos(pi * i / 12), 0.0, hook * sin(pi * i / 12)) for i in range(1, 13)]
    line.append((-2 * hook, 0.0, -0.035))
    marks = _resample(line, 0.034)
    for index in range(len(marks) - 1):
        start, end = marks[index][0], marks[index + 1][0]
        middle = tuple((a + b) / 2 for a, b in zip(start, end))
        r.curve("Candy cane stripe", [start, middle, end], thick, p["holly" if index % 2 else "cream"], parent=cane)
    return cane


def santa_hat(r, name, at, p, parent=None, size=1.0):
    hat = r.empty(name, at, parent)
    hat.rotation_euler = (0.0, 0.32, 0.0)
    lathe(r, "Santa hat crown", [(0.0, 0.0, 0.0), (0.095 * size, 0.0, 0.0), (0.086 * size, 0.05 * size, 0.0),
                                 (0.058 * size, 0.11 * size, 0.0), (0.026 * size, 0.165 * size, 0.0),
                                 (0.0, 0.19 * size, 0.0)], p["holly"], parent=hat, segments=28)
    r.disc("Santa hat fur brim", (0.0, 0.0, 0.0), (0.104 * size, 0.104 * size, 0.024 * size), p["cream"],
           0.02 * size, parent=hat)
    r.ellipsoid("Santa hat pompom", (0.0, 0.0, 0.195 * size), (0.032 * size,) * 3, p["cream"], parent=hat,
                segments=14)
    return hat


def poinsettia(r, name, at, p, parent=None):
    """A poinsettia in a gold foil pot, small enough for a shelf."""
    plant = r.empty(name, at, parent)
    lathe(r, "Poinsettia foil pot", [(0.0, 0.0, 0.0), (0.072, 0.0, 0.0), (0.082, 0.012, 0.0), (0.104, 0.13, 0.0),
                                     (0.112, 0.15, 0.0), (0.0, 0.15, 0.0)], p["gold"], parent=plant,
          segments=36, lobes=9, phase=0.4)
    for i in range(5):
        a = i * tau / 5 + 0.2
        r.ellipsoid("Poinsettia leaf", (0.085 * cos(a), 0.085 * sin(a), 0.165), (0.078, 0.034, 0.011),
                    p["pine"], parent=plant, rotation=(0.0, -0.18, a), segments=14)
    for layer, (count, reach, size, tilt, z) in enumerate(((6, 0.072, 0.088, 0.28, 0.19),
                                                          (5, 0.045, 0.062, 0.58, 0.205))):
        for i in range(count):
            a = i * tau / count + layer * 0.5
            r.ellipsoid("Poinsettia bract", (reach * cos(a), reach * sin(a), z), (size, size * 0.40, 0.012),
                        p["holly"], parent=plant, rotation=(0.0, -tilt, a), segments=14)
    dots(r, "Poinsettia flowers", [(0.014 * cos(i * tau / 5), 0.014 * sin(i * tau / 5), 0.222) for i in range(5)],
         0.011, p["gold"], parent=plant)
    return plant


def gingerbread_house(r, name, at, p, parent=None, turn=0.0):
    """A gingerbread cottage with a snowy icing roof, gumdrops and a lit window."""
    house = r.empty(name, at, parent)
    house.rotation_euler.z = turn
    width, depth, height, rise = 0.40, 0.30, 0.22, 0.16
    r.disc("Gingerbread snowy board", (0.0, 0.0, 0.012), (0.30, 0.24, 0.012), p["snow"], 0.008, parent=house)
    r.box("Gingerbread walls", (0.0, 0.0, 0.024 + height / 2), (width, depth, height), p["ginger"], 0.022,
          parent=house)
    eave = 0.024 + height
    x = width / 2 - 0.004
    attic = [(-x, -depth / 2, eave), (-x, depth / 2, eave), (-x, 0.0, eave + rise),
             (x, -depth / 2, eave), (x, depth / 2, eave), (x, 0.0, eave + rise)]
    r.mesh("Gingerbread gables", attic, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (0, 3, 5, 2), (1, 2, 5, 4)],
           p["ginger"], parent=house)
    slope = atan2(rise, depth / 2)
    span = sqrt((depth / 2) ** 2 + rise ** 2) + 0.07
    for side in (-1, 1):
        normal = (0.0, side * rise, depth / 2)
        scale = 0.018 / sqrt(normal[1] ** 2 + normal[2] ** 2)
        r.box("Gingerbread icing roof", (0.0, side * depth / 4 + normal[1] * scale, eave + rise / 2 + normal[2] * scale),
              (width + 0.08, span, 0.036), p["icing"], 0.016, parent=house, rotation=(-side * slope, 0.0, 0.0))
    drips = [(-0.20 + 0.05 * i, -depth / 2 - 0.045, eave - 0.022 - 0.012 * (i % 2)) for i in range(9)]
    dots(r, "Gingerbread icing drips", drips, 0.019, p["icing"], parent=house)
    for i, tint in enumerate(("holly", "mint", "gold", "holly")):
        r.ellipsoid("Gingerbread gumdrop", (-0.135 + 0.09 * i, 0.0, eave + rise + 0.03), (0.026, 0.026, 0.022),
                    p[tint], parent=house, segments=12)
    r.box("Gingerbread chimney", (0.12, 0.06, eave + rise * 0.75), (0.065, 0.065, 0.11), p["ginger"], 0.012,
          parent=house)
    r.box("Gingerbread chimney icing", (0.12, 0.06, eave + rise * 0.75 + 0.06), (0.08, 0.08, 0.025), p["icing"],
          0.01, parent=house)
    front = -depth / 2 - 0.006
    r.box("Gingerbread door", (0.07, front, 0.024 + 0.07), (0.085, 0.02, 0.135), p["ginger_dark"], 0.012,
          parent=house)
    r.ellipsoid("Gingerbread door knob", (0.095, front - 0.012, 0.10), (0.011, 0.008, 0.011), p["gold"],
                parent=house, segments=8)
    r.box("Gingerbread lit window", (-0.095, front, 0.024 + 0.125), (0.075, 0.016, 0.075), p["candle"], 0.012,
          parent=house)
    r.box("Gingerbread window icing", (-0.095, front - 0.006, 0.024 + 0.125), (0.09, 0.012, 0.014), p["icing"],
          0.005, parent=house)
    r.box("Gingerbread window icing", (-0.095, front - 0.006, 0.024 + 0.125), (0.014, 0.012, 0.09), p["icing"],
          0.005, parent=house)
    return house

# endregion

# region Greenery and lights

def _resample(points, spacing):
    """Evenly spaced points along a polyline, each with the unit direction of travel."""
    lengths = [0.0]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1] + sqrt(sum((q - p) ** 2 for p, q in zip(a, b))))
    total = lengths[-1]
    count = max(2, round(total / spacing) + 1)
    samples, segment = [], 0
    for i in range(count):
        along = total * i / (count - 1)
        while segment < len(points) - 2 and lengths[segment + 1] < along:
            segment += 1
        a, b = points[segment], points[segment + 1]
        span = lengths[segment + 1] - lengths[segment] or 1.0
        t = min(1.0, (along - lengths[segment]) / span)
        samples.append((tuple(p + (q - p) * t for p, q in zip(a, b)),
                        tuple((q - p) / span for p, q in zip(a, b))))
    return samples


def arc(center, radii, start, end, steps):
    """Points on an upright ellipse in front of a wall: angles in degrees, counterclockwise from +x."""
    x, y, z = center
    angles = (radians(start + (end - start) * i / steps) for i in range(steps + 1))
    return [(x + radii[0] * cos(a), y, z + radii[1] * sin(a)) for a in angles]


def garland(r, name, path, p, parent=None, seed=1, size=0.085, spacing=0.06, lights=3, baubles=(), berries=(),
            tufts=3, ornament=1.0):
    """A bushy pine garland along `path`: crossed needle tufts, with bulbs every `lights` tufts,
    baubles hanging at the sample indices in `baubles` and holly berries at those in `berries`.
    `ornament` scales the bulbs, baubles and berries for garlands seen from further away."""
    rng = random.Random(seed)
    group = r.empty(name, (0.0, 0.0, 0.0), parent)
    samples = _resample(path, spacing)
    for index, ((x, y, z), (dx, _, dz)) in enumerate(samples):
        r.ellipsoid("Garland core", (x, y, z), (size * 0.55, size * 0.45, size * 0.55), p["pine"], parent=group,
                    segments=8)
        for k in range(tufts):
            shift = rng.uniform(-0.3, 0.3) * size
            at = (x - dz * shift, y + rng.uniform(-0.35, 0.25) * size, z + dx * shift)
            r.ellipsoid("Garland needles", at, (size, size * 0.42, size * 0.32),
                        p["pine_light" if (index + k) % 3 == 0 else "pine"], parent=group,
                        rotation=(rng.uniform(-0.5, 0.5), rng.uniform(0.0, tau), rng.uniform(-0.4, 0.4)),
                        segments=6)
        if lights and index % lights == 1:
            r.ellipsoid("Garland bulb", (x, y - size * 0.75, z - size * 0.25),
                        (0.030 * ornament, 0.030 * ornament, 0.040 * ornament),
                        p[BULBS[(index // lights) % len(BULBS)]], parent=group, segments=12)
    for number, index in enumerate(baubles):
        (x, y, z), _ = samples[index]
        bauble(r, "Garland bauble", (x, y - size * 0.55, z - size - 0.05 * ornament), 0.055 * ornament,
               p[BAUBLES[number % len(BAUBLES)]], p["gold"], parent=group)
    for index in berries:
        (x, y, z), _ = samples[index]
        dots(r, "Holly berries", [(x - 0.025 * ornament, y - size * 0.8, z),
                                  (x + 0.022 * ornament, y - size * 0.8, z + 0.012 * ornament),
                                  (x, y - size * 0.85, z - 0.025 * ornament)], 0.022 * ornament, p["berry"],
             parent=group)
    return group, samples


def swags(hooks, sags, bulge=0.0, steps=16):
    """A line hung between 3D hooks: each span dips by its `sags` value and comes `bulge` forward."""
    line = []
    for (a, b), sag in zip(zip(hooks, hooks[1:]), sags):
        for i in range(0 if not line else 1, steps + 1):
            t = i / steps
            dip = 4 * t * (1 - t)
            line.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - bulge * dip,
                         a[2] + (b[2] - a[2]) * t - sag * dip))
    return line


def light_string(r, name, hooks, sags, y, p, parent=None, spacing=0.17):
    """Fairy lights strung between wall hooks at (x, z), each span sagging by its `sags` value."""
    group = r.empty(name, (0.0, 0.0, 0.0), parent)
    line = swags([(x, y, z) for x, z in hooks], sags)
    r.curve("Light string wire", line, 0.008, p["wire"], parent=group)
    for x, z in hooks:
        r.ellipsoid("Light string hook", (x, y - 0.004, z + 0.012), (0.022, 0.02, 0.022), p["gold"], parent=group,
                    segments=10)
    for index, ((x, _, z), _) in enumerate(_resample(line, spacing)[1:-1]):
        r.disc("Light bulb socket", (x, y - 0.006, z - 0.018), (0.014, 0.014, 0.014), p["wire"], 0.004,
               parent=group)
        r.ellipsoid("Light bulb", (x, y - 0.006, z - 0.052), (0.026, 0.026, 0.036), p[BULBS[index % len(BULBS)]],
                    parent=group, segments=12)
    return group


def wreath(r, name, center, radius, p, parent=None, seed=1, size=0.07, bow_size=0.13, berries=4, tufts=3,
           ornament=1.0):
    """A round pine wreath with holly berries and a ribbon bow at the bottom."""
    x, y, z = center
    path = [(x + radius * cos(tau * i / 40), y, z + radius * sin(tau * i / 40)) for i in range(41)]
    count = len(_resample(path, size * 0.75))
    picks = [round((count - 1) * (0.12 + 0.76 * i / max(1, berries - 1))) for i in range(berries)]
    group, _ = garland(r, name, path, p, parent, seed, size, size * 0.75, lights=0, berries=picks, tufts=tufts,
                       ornament=ornament)
    bow(r, "Wreath bow", (x, y - size * 0.9, z - radius - 0.01), bow_size, p["holly"], group)
    return group


def snowfall(r, name, center_x, half_width, top, bottom, y, p, parent=None, seed=1, groups=5, flakes=2,
             radius=0.024):
    """Snow falling past a window: groups of flakes drop through the loop, shrinking away at the bottom
    and growing back in at the top, each group at its own point in the cycle."""
    rng = random.Random(seed)
    drop = top - bottom
    for g in range(groups):
        offset = round(g * 96 / groups)
        spots = [(rng.uniform(-half_width, half_width), 0.0, rng.uniform(-0.12, 0.12)) for _ in range(flakes)]
        pivot = r.empty(f"{name} {g + 1}", (center_x, y, top), parent)
        dots(r, "Snowflakes", spots, radius * rng.uniform(0.85, 1.2), p["flake"], parent=pivot)
        wrap = 97 - offset
        heights = [(1, top - drop * offset / 96)]
        sizes = [(1, 1.0)]
        if offset:
            heights += [(wrap, bottom), (wrap + 1, top - drop / 96), (97, heights[0][1])]
            sizes += [(wrap - 8, 1.0), (wrap, VANISH), (wrap + 1, VANISH), (wrap + 9, 1.0), (97, 1.0)]
        else:
            heights += [(97, bottom)]
            sizes = [(1, VANISH), (9, 1.0), (89, 1.0), (97, VANISH)]
        r.key(pivot, "location", heights, axis=2)
        r.key(pivot, "scale", [(frame, (s, s, s)) for frame, s in sizes])
        _linear(pivot)


def _linear(obj):
    """Steady motion: snow keeps falling at one speed through the loop."""
    animation = obj.animation_data
    for curve in action_get_channelbag_for_slot(animation.action, animation.action_slot).fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"


def window_pine(r, name, at, height, p, parent=None):
    """A little snowy fir for the view out of a window."""
    x, y, z = at
    lathe(r, name, [(0.0, 0.0, 0.0), (height * 0.36, 0.02 * height, 0.12), (height * 0.30, 0.30 * height, 0.10),
                    (height * 0.16, 0.65 * height, 0.06), (0.0, height, 0.0)], p["window_pine"],
          at=(x, y, z), parent=parent, segments=24, lobes=5, phase=0.5)
    r.ellipsoid(name + " snow cap", (x, y - 0.004, z + height * 0.86), (height * 0.10, 0.012, height * 0.10),
                p["snow"], parent=parent, segments=12)


def _stadium(center, angle, length, width):
    """The outline of a flat bar with round ends in the wall plane, counterclockwise from the room."""
    cx, cz = center
    ux, uz = cos(angle), sin(angle)
    half = max(0.0, length - width) / 2
    outline = []
    for end, first in ((1.0, -pi / 2), (-1.0, pi / 2)):
        ex, ez = cx + ux * half * end, cz + uz * half * end
        for k in range(5):
            a = first + pi * k / 4
            outline.append((ex + (ux * cos(a) - uz * sin(a)) * width / 2,
                            ez + (uz * cos(a) + ux * sin(a)) * width / 2))
    return outline


def snowflake(r, name, at, radius, paint, parent=None, depth=0.012):
    """A flat paper snowflake on a wall: three crossed bars and a pair of twigs on every arm."""
    x, y, z = at
    bars = [((0.0, 0.0), pi / 2 + k * pi / 3, radius * 2, radius * 0.17) for k in range(3)]
    for k in range(6):
        arm = pi / 2 + k * pi / 3
        root = (0.52 * radius * cos(arm), 0.52 * radius * sin(arm))
        for side in (-1, 1):
            twig = arm + side * 0.85
            reach = radius * 0.13
            bars.append(((root[0] + reach * cos(twig), root[1] + reach * sin(twig)), twig, radius * 0.36,
                         radius * 0.13))
    vertices, faces = [], []
    for center, angle, length, width in bars:
        outline = _stadium(center, angle, length, width)
        count, start = len(outline), len(vertices)
        vertices += [(x + u, y - depth / 2, z + v) for u, v in outline]
        vertices += [(x + u, y + depth / 2, z + v) for u, v in outline]
        faces.append(tuple(range(start, start + count)))
        faces.append(tuple(range(start + 2 * count - 1, start + count - 1, -1)))
        faces += [(start + i, start + count + i, start + count + (i + 1) % count, start + (i + 1) % count)
                  for i in range(count)]
    return r.mesh(name, vertices, faces, paint, parent=parent)


def holly_sprig(r, name, at, p, parent=None, size=1.0):
    """Two holly leaves and a cluster of berries, facing the room."""
    sprig = r.empty(name, at, parent)
    for side, tilt in ((-1, 0.45), (1, -0.25)):
        r.ellipsoid("Holly leaf", (side * 0.07 * size, 0.008 * size, 0.012 * size),
                    (0.085 * size, 0.016 * size, 0.034 * size), p["pine"], parent=sprig,
                    rotation=(0.0, tilt, 0.0), segments=12)
    dots(r, "Holly berries", [(-0.02 * size, -0.018 * size, 0.0), (0.022 * size, -0.02 * size, 0.012 * size),
                              (0.004 * size, -0.024 * size, -0.022 * size)], 0.025 * size, p["berry"],
         parent=sprig)
    return sprig


def gift_pile(r, name, at, p, colors, parent=None, turn=0.0):
    """Three wrapped gifts heaped on the floor, a big one behind two small ones. `colors` gives each
    gift's (wrapping, ribbon) paints."""
    pile = r.empty(name, at, parent)
    pile.rotation_euler.z = turn
    spots = (((0.0, 0.17, 0.0), (0.40, 0.34, 0.32), 0.18), ((-0.30, -0.15, 0.0), (0.30, 0.27, 0.24), -0.30),
             ((0.27, -0.19, 0.0), (0.23, 0.21, 0.17), 0.42))
    for (spot, size, spin), (box, ribbon) in zip(spots, colors):
        present(r, f"Gift · {box} and {ribbon}", spot, size, p[box], p[ribbon], spin, pile)
    return pile


def snowman(r, name, at, p, parent=None, scarf="holly", turn=0.0):
    """A plump two-ball snowman: coal eyes and buttons, a carrot nose, rosy cheeks, a knitted scarf,
    twig arms and a Santa hat."""
    man = r.empty(name, at, parent)
    man.rotation_euler.z = turn
    r.ellipsoid("Snowman body", (0.0, 0.0, 0.22), (0.25, 0.23, 0.22), p["snow"], parent=man, segments=24)
    r.ellipsoid("Snowman head", (0.0, -0.01, 0.53), (0.175, 0.165, 0.165), p["snow"], parent=man, segments=24)
    dots(r, "Snowman coal", [(-0.058, -0.155, 0.565), (0.058, -0.155, 0.565), (0.0, -0.203, 0.31),
                             (0.0, -0.222, 0.20)], 0.02, p["coal"], parent=man)
    nose = lathe(r, "Snowman carrot nose", [(0.0, 0.0, 0.0), (0.026, 0.0, 0.0), (0.0, 0.12, 0.0)], p["carrot"],
                 parent=man, segments=12)
    nose.location = (0.0, -0.16, 0.515)
    nose.rotation_euler = (radians(100.0), 0.0, 0.0)
    for side in (-1, 1):
        r.ellipsoid("Snowman cheek", (side * 0.10, -0.138, 0.505), (0.032, 0.010, 0.02), p["blush"], parent=man,
                    rotation=(0.0, 0.0, side * 0.58), segments=12)
        r.curve("Snowman twig arm", [(side * 0.21, -0.01, 0.30), (side * 0.33, -0.02, 0.37),
                                     (side * 0.44, -0.03, 0.45)], 0.013, p["trunk"], parent=man)
        r.curve("Snowman twig finger", [(side * 0.37, -0.025, 0.40), (side * 0.40, -0.03, 0.48)], 0.010,
                p["trunk"], parent=man)
    r.disc("Snowman scarf", (0.0, -0.005, 0.405), (0.19, 0.18, 0.042), p[scarf], 0.03, parent=man)
    r.box("Snowman scarf end", (0.085, -0.19, 0.30), (0.075, 0.035, 0.19), p[scarf], 0.025, parent=man,
          rotation=(-0.5, 0.0, 0.0))
    santa_hat(r, "Snowman santa hat", (0.012, -0.012, 0.665), p, man, size=1.45)
    return man


def hanging_ornament(r, name, top, drop, p, parent=None, shape="bauble", paint="holly", sway=0.03):
    """A bauble or a star on a ribbon `drop` below `top`, swinging gently through the loop."""
    pivot = r.empty(name, top, parent)
    reach = 0.10 if shape == "bauble" else 0.135
    r.curve("Ornament ribbon", [(0.0, 0.0, 0.0), (0.0, 0.0, reach - drop)], 0.011, p["gold"], parent=pivot)
    if shape == "bauble":
        bauble(r, "Hanging bauble", (0.0, 0.0, -drop), reach, p[paint], p["gold"], parent=pivot)
    else:
        star(r, "Hanging star", (0.0, 0.0, -drop), reach, 0.06, 0.045, p[paint], parent=pivot)
    r.key(pivot, "rotation_euler", ((1, sway), (49, -sway), (97, sway)), axis=1)
    return pivot

# endregion

# region The tree


def tree(r, parent, p, at):
    """The den's Christmas tree: a red bucket, four rippled tiers, lights at the branch tips,
    baubles and a gently swaying star."""
    root = r.empty("Christmas tree", at, parent)
    lathe(r, "Tree bucket", [(0.0, 0.02, 0.0), (0.24, 0.02, 0.0), (0.265, 0.05, 0.0), (0.31, 0.40, 0.0),
                             (0.30, 0.42, 0.0), (0.0, 0.42, 0.0)], p["holly"], parent=root, segments=48)
    r.disc("Tree bucket gold band", (0.0, 0.0, 0.385), (0.322, 0.322, 0.035), p["gold"], 0.015, parent=root)
    r.disc("Tree bucket gold foot", (0.0, 0.0, 0.03), (0.262, 0.262, 0.03), p["gold"], 0.012, parent=root)
    r.disc("Tree trunk", (0.0, 0.0, 0.52), (0.075, 0.075, 0.12), p["trunk"], 0.02, parent=root)
    colors = 0
    for index, (base, radius, height, lobes, phase) in enumerate(TIERS):
        rings = [(radius * f, base + height * h, depth) for f, h, depth in TIER_PROFILE]
        lathe(r, f"Tree tier {index + 1}", rings, p["pine" if index % 2 == 0 else "pine_light"], parent=root,
              segments=72, lobes=lobes, phase=phase)
        tip = radius * 1.11 + 0.012
        for k in range(lobes):
            a = (tau * k - phase) / lobes
            if sin(a) > 0.45:
                continue
            r.ellipsoid("Tree light", (tip * cos(a), tip * sin(a), base + height * 0.05 - 0.035),
                        (0.034, 0.034, 0.046), p[BULBS[(k + index) % len(BULBS)]], parent=root, segments=12)
        size = 0.085 - index * 0.01
        for k in range(lobes):
            a = (tau * k + pi - phase) / lobes
            if sin(a) > -0.15:
                continue
            reach = radius * 0.89 + 0.02
            bauble(r, "Tree bauble", (reach * cos(a), reach * sin(a), base - size + 0.012), size,
                   p[BAUBLES[colors % len(BAUBLES)]], p["gold"], parent=root)
            colors += 1
        for a in (-pi / 2 - 0.55, -pi / 2 + 0.5)[: 2 if index < 3 else 0]:
            wave = 1.0 + 0.07 * cos(lobes * a + phase)
            reach = radius * 0.68 * wave + size * 0.55
            bauble(r, "Tree bauble", (reach * cos(a), reach * sin(a), base + height * 0.42), size * 0.9,
                   p[BAUBLES[colors % len(BAUBLES)]], p["gold"], parent=root)
            colors += 1
    r.disc("Tree star stem", (0.0, 0.0, 2.15), (0.03, 0.03, 0.06), p["gold"], 0.01, parent=root)
    sway = r.empty("Tree star sway", (0.0, 0.0, 2.21), root)
    star(r, "Tree topper star", (0.0, 0.0, 0.07), 0.19, 0.085, 0.065, p["star"], parent=sway)
    r.key(sway, "rotation_euler", ((1, -0.07), (49, 0.07), (97, -0.07)), axis=1)
    r.key(sway, "scale", [(frame, (s, s, s)) for frame, s in ((1, 1.0), (25, 1.07), (49, 1.0), (73, 1.07),
                                                                (97, 1.0))])
    return root

# endregion

# region Rooms


def den(r, parent, p):
    """The tree in the plant's corner, gifts, a garland round the window and stockings on the shelf."""
    tree(r, parent, p, (-1.45, 0.38, 0.0))
    present(r, "Gift · mint and holly", (-0.97, 0.44, 0.0), (0.36, 0.30, 0.26), p["mint"], p["holly"], 0.32, parent)
    present(r, "Gift · holly and cream", (-1.90, 0.24, 0.0), (0.30, 0.30, 0.30), p["holly"], p["cream"], -0.28,
            parent)
    present(r, "Gift · lilac and gold", (-1.62, -0.08, 0.0), (0.26, 0.22, 0.18), p["lilac"], p["gold"], 0.12,
            parent)
    # The garland follows the painted arch frame and runs a little way down each side.
    x, y, z, radius = -1.57, 2.03, 3.02, 1.06
    path = [(x - radius, y, 2.58)] + arc((x, y, z), (radius, radius), 180.0, 0.0, 36) + [(x + radius, y, 2.58)]
    garland(r, "Window garland", path, p, parent, seed=11, lights=2, baubles=(8, 22, 38, 54, 68))
    bow(r, "Window garland bow", (x, y - 0.08, z + radius + 0.02), 0.17, p["holly"], parent)
    for hook_x, body, trim, toe in ((0.97, "holly", "cream", 1), (1.47, "mint", "holly", 1)):
        r.disc("Stocking hook", (hook_x, 1.966, 2.545), (0.02, 0.02, 0.02), p["gold"], 0.006, parent=parent)
        stocking(r, f"Stocking · {body}", (hook_x, 1.955, 2.545), p[body], p[trim], p, parent, toe)
    snowfall(r, "Window snowfall", x, 0.70, 3.45, 2.40, 2.215, p, parent, seed=5, groups=6)


def kitchen(r, parent, p):
    """Garlands round the porthole and along the fridge, a gingerbread house and a candy cane."""
    x, z = -1.01, 3.18
    path = arc((x, 1.975, z), (0.93, 0.90), 215.0, -35.0, 40)
    garland(r, "Porthole garland", path, p, parent, seed=7, size=0.08, lights=2, baubles=(12, 30, 52))
    bow(r, "Porthole garland bow", (x, 1.90, z + 0.93), 0.15, p["holly"], parent)
    # Along the top of the fridge, dipping in front of the freezer door.
    fridge = swags([(1.10, 0.32, 2.50), (1.55, 0.30, 2.48), (2.00, 0.30, 2.48), (2.55, 0.32, 2.50)],
                   (0.13, 0.13, 0.13), bulge=0.17, steps=10)
    garland(r, "Fridge garland", fridge, p, parent, seed=19, size=0.07, lights=2, baubles=(9, 23))
    gingerbread_house(r, "Gingerbread house", (-1.33, 1.46, 1.121), p, parent, turn=-0.22)
    cane = candy_cane(r, "Candy cane swing", (0.52, 1.995, 2.40), p, parent, rotation=(0.0, 0.0, -0.75))
    r.key(cane, "rotation_euler", [(1, 0.0), (25, -0.08), (49, 0.0), (73, 0.08), (97, 0.0)], axis=1)
    snowfall(r, "Porthole snowfall", x, 0.42, 3.62, 2.98, 1.93, p, parent, seed=9, groups=5)


def bath(r, parent, p):
    """A garland over the mirror, a wreath above the shelf and a poinsettia beside the washcloths."""
    x, y, z = 0.91, 2.15, 3.02
    path = arc((x, y, z), (0.67, 0.76), 168.0, 12.0, 30)
    garland(r, "Mirror garland", path, p, parent, seed=3, size=0.075, lights=2, baubles=(9, 27))
    bow(r, "Mirror garland bow", (x, y - 0.07, z + 0.78), 0.14, p["holly"], parent)
    wreath(r, "Wall wreath", (-1.35, 2.31, 3.32), 0.25, p, parent, seed=13)
    poinsettia(r, "Shelf poinsettia", (-1.24, 2.08, 2.40), p, parent)


def loft(r, parent, p):
    """Fairy lights under the gables, stockings below the window and a gift on the wardrobe."""
    light_string(r, "Gable fairy lights", [(-1.70, 4.03), (-0.42, 4.33), (0.83, 4.43), (1.72, 4.03)],
                 (0.22, 0.18, 0.20), 2.27, p, parent)
    for hook_x, body, trim in ((0.50, "holly", "cream"), (1.16, "mint", "holly")):
        r.disc("Stocking hook", (hook_x, 1.94, 2.06), (0.02, 0.02, 0.02), p["gold"], 0.006, parent=parent)
        stocking(r, f"Stocking · {body}", (hook_x, 1.93, 2.06), p[body], p[trim], p, parent, toe=1)
    present(r, "Gift · holly and gold", (-1.77, 1.72, 1.665), (0.30, 0.26, 0.20), p["holly"], p["gold"], 0.18,
            parent)
    snowfall(r, "Window snowfall", 0.83, 0.48, 3.55, 2.85, 2.01, p, parent, seed=17, groups=5)

# endregion

# region The shop

# The market's bays as the camera tours them: which side of the rug the snowman stands on, its scarf,
# and the (wrapping, ribbon) paints of the three gifts on the other side.
SHOP_BAYS = {
    "Food": (-1, "holly", (("holly", "gold"), ("mint", "holly"), ("cream", "holly"))),
    "Outfits": (1, "mint", (("lilac", "gold"), ("holly", "cream"), ("gold", "holly"))),
    "Coins": (-1, "lilac", (("mint", "holly"), ("holly", "gold"), ("cream", "lilac"))),
}


def shop_sign(r, parent, p):
    """Snow settled on a hanging category sign, with a holly sprig on its corner, in the sign's own
    coordinates: `parent` hangs from the sign, so the dressing sways with it."""
    r.ellipsoid("Sign snow cap", (0.0, 0.03, 0.315), (0.80, 0.135, 0.055), p["snow"], parent=parent, segments=32)
    for x, z, radii in ((-0.46, 0.345, (0.22, 0.11, 0.06)), (0.10, 0.355, (0.26, 0.12, 0.065)),
                        (0.56, 0.34, (0.18, 0.10, 0.05))):
        r.ellipsoid("Sign snow lump", (x, 0.03, z), radii, p["snow"], parent=parent, segments=20)
    for x, z, radii in ((-0.22, 0.275, (0.06, 0.03, 0.07)), (0.37, 0.28, (0.05, 0.03, 0.055))):
        r.ellipsoid("Sign snow drip", (x, -0.085, z), radii, p["snow"], parent=parent, segments=14)
    holly_sprig(r, "Sign holly", (-0.68, -0.115, 0.30), p, parent, size=1.3)


def shop_bay(r, parent, p, kind):
    """One market bay, in the bay's own coordinates: a garland round the arch with ornaments hanging
    either side of the sign, paper snowflakes on the back wall (and a wreath where the coin counter
    leaves it bare), and a snowman and a pile of gifts on the floor either side of the rug."""
    side, scarf, gifts = SHOP_BAYS[kind]
    seed = 31 + 7 * list(SHOP_BAYS).index(kind)
    y, z, radius = 2.47, 2.95, 2.45
    path = [(-radius, y, 2.35)] + arc((0.0, y, z), (radius, radius), 180.0, 0.0, 72) + [(radius, y, 2.35)]
    garland(r, "Arch garland", path, p, parent, seed=seed, size=0.14, spacing=0.12, lights=2,
            baubles=(11, 17, 57, 63), tufts=2, ornament=1.6)
    for end in (-1, 1):
        bow(r, "Arch garland bow", (end * radius, y - 0.13, 2.33), 0.22, p["holly"], parent)
    for x, shape, paint, drop, sway in ((-1.22, "bauble", "holly", 0.62, 0.035),
                                        (1.22, "star", "star", 0.55, -0.03)):
        top = (x, 2.40, z + sqrt(radius ** 2 - x ** 2) - 0.05)
        hanging_ornament(r, f"Hanging {shape}", top, drop, p, parent, shape, paint, sway)
    if kind == "Coins":
        wreath(r, "Wall wreath", (0.0, 2.47, 2.98), 0.55, p, parent, seed=seed + 3, size=0.12, bow_size=0.26,
               berries=6, tufts=2, ornament=1.6)
        flakes = ((-1.35, 3.30, 0.15), (1.35, 3.30, 0.15), (-0.82, 3.93, 0.10), (0.82, 3.93, 0.10))
    else:
        flakes = ((-0.615, 3.84, 0.13), (0.0, 3.95, 0.15), (0.615, 3.84, 0.13))
    for x, height, size in flakes:
        snowflake(r, "Paper snowflake", (x, 2.554, height), size, p["snow"], parent)
    snowman(r, "Snowman", (side * 1.30, -0.75, 0.0), p, parent, scarf, turn=-side * 0.25)
    gift_pile(r, "Gift pile", (-side * 1.30, -0.75, 0.0), p, gifts, parent, turn=side * 0.15)

# endregion
