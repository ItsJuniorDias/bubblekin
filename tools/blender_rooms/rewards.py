"""Editable rewards hall behind the daily rewards sheet: a tiered gift stand under a painted arch,
in the market's palette. Each day of the week's check-in has its own wrapped gift; day 7 is the big
chest at the top. The game opens the lids (`RewardGiftLid0N`) of the gifts already claimed."""

from math import cos, pi, sin, tau

GIFT_COLUMNS = (-0.98, 0.0, 0.98)
# Front row (days 1-3), middle row (days 4-6), then the top step for day 7: (depth, top height).
TIERS = ((0.05, 1.05), (0.95, 1.85), (1.80, 2.65))
# Box, ribbon and lid trim for each day, from the market's bay colors.
WRAPS = (
    ("Coral", "E9A383", "FFF0C8"),
    ("Lilac", "B897C4", "FFF0C8"),
    ("Jade", "7DBDB0", "FFF0C8"),
    ("Gold", "EBB65B", "FFF7E7"),
    ("Coral", "E9A383", "FFF0C8"),
    ("Lilac", "B897C4", "FFF0C8"),
    ("Grand gold", "E3A94F", "FFF7E7"),
)
HOST_SPOT = (0.0, -0.92, 0.002)


def build(r):
    _hall_shell(r)
    _arch(r)
    _stand(r)
    for day in range(7):
        tier = 2 if day == 6 else day // 3
        x = 0.0 if day == 6 else GIFT_COLUMNS[day % 3]
        y, top = TIERS[tier]
        holder = r.empty(f"RewardGift{day + 1:02}", (x, y, top))
        _gift(r, holder, day)
    r.empty("RewardsCamera", (0.0, -11.8, 4.1))
    r.empty("RewardsAim", (0.0, 0.5, -0.55))
    r.empty("RewardsHost", HOST_SPOT)
    _rug(r)


def _hall_shell(r):
    plaster = r.mat("Rewards warm cream plaster", "EFCCAF", 0.91)
    join = r.mat("Rewards deep honey floor joints", "C28A58", 0.88)
    planks = [r.mat(f"Rewards honey plank {i + 1}", tint, 0.79) for i, tint in enumerate((
        "E7B470", "ECB875", "E3AE69", "ECC181", "E8B677",
    ))]
    cream = r.mat("Rewards vanilla carpentry", "F8E4BC", 0.80)
    blush = r.mat("Rewards coral wall trim", "CF947C", 0.88)
    oak = r.mat("Rewards round maple moldings", "DEA978", 0.78)
    r.box("Shadowless plaster back wall", (0, 3.25, 4), (11.0, 0.25, 8), plaster, 0.045)
    r.box("Rewards floor foundation", (0, -2.6, -0.098), (11.0, 11.8, 0.164), join, 0.035)
    for row in range(15):
        y = -8.4 + row * 0.78
        for col in range(6):
            start = max(-5.48, -6.9 + col * 2.48 + (row % 3) * 0.73)
            end = min(5.48, -6.9 + (col + 1) * 2.48 + (row % 3) * 0.73)
            if end - start < 0.025:
                continue
            r.box(f"Rewards plank {row + 1:02}-{col + 1}", ((start + end) / 2, y, -0.039),
                  (end - start - 0.01, 0.768, 0.078), planks[(row + col * 3) % len(planks)], 0.011)
    r.box("Rewards vanilla skirting", (0, 2.985, 0.168), (11.0, 0.22, 0.33), cream, 0.062)
    r.box("Rewards upper gallery stringer", (0, 3.00, 5.77), (11.0, 0.24, 0.19), blush, 0.076)
    r.box("Rewards upper gallery highlights", (0, 2.876, 5.81), (11.0, 0.085, 0.050), oak, 0.021)
    for x in (-3.05, 3.05):
        post = r.empty("Rewards gallery pilaster", (x, 2.65, 0))
        r.box("Pilaster foot", (0, 0, 0.23), (0.45, 0.39, 0.46), oak, 0.097, parent=post)
        r.box("Pilaster face", (0, 0.01, 2.96), (0.27, 0.28, 5.57), cream, 0.115, parent=post)
        r.box("Pilaster simple cap", (0, 0, 5.66), (0.45, 0.42, 0.26), oak, 0.083, parent=post)
    # Bunting across the gallery, in the three bay colors.
    flags = [r.mat(f"Rewards bunting {name}", tint, 0.86) for name, tint in (
        ("coral", "E9A383"), ("lilac", "B897C4"), ("jade", "7DBDB0"), ("gold", "EBB65B"))]
    string = r.mat("Rewards bunting cord", "B98A62", 0.85)
    points = [(x, 2.70, 5.30 - 0.32 * (1 - (x / 2.9) ** 2)) for x in (-2.9, -1.45, 0.0, 1.45, 2.9)]
    r.curve("Rewards bunting string", points, 0.012, string)
    for i in range(13):
        x = -2.7 + i * 0.45
        z = 5.30 - 0.32 * (1 - (x / 2.9) ** 2) - 0.02
        flag = r.mesh(f"Rewards bunting flag {i + 1}",
                      [(x - 0.15, 2.68, z), (x + 0.15, 2.68, z), (x, 2.68, z - 0.34)],
                      [(0, 2, 1)], flags[i % len(flags)])
        flag.data.polygons[0].use_smooth = False


def _flat_arch(r, name, width, height, y, z, depth, paint):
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
    arch = r.mesh(name, vertices, faces, paint)
    bevel = arch.modifiers.new("Rounded arch rims", "BEVEL")
    bevel.width = 0.066
    bevel.segments = 3


def _arch(r):
    outline = r.mat("Rewards painted arch outer", "AD8AB8", 0.85)
    inset = r.mat("Rewards blush-painted inset", "F3CFC4", 0.93)
    cream = r.mat("Rewards vanilla carpentry", "F8E4BC", 0.80)
    _flat_arch(r, "Rewards gallery arch frame", 5.14, 5.47, 2.782, 0.083, 0.31, outline)
    _flat_arch(r, "Rewards gallery panel", 4.88, 5.22, 2.677, 0.178, 0.22, cream)
    _flat_arch(r, "Rewards gallery color inside arch", 4.67, 5.02, 2.572, 0.262, 0.22, inset)
    # Painted stars scattered across the inset, like a night sky of prizes.
    gold = r.mat("Rewards painted star gold", "EDBB66", 0.72, 0.22)
    for i, (x, z, size) in enumerate(((-1.62, 3.55, 0.13), (1.55, 3.85, 0.15), (-1.05, 4.32, 0.10),
                                      (0.98, 4.55, 0.11), (-1.80, 2.55, 0.09), (1.82, 2.75, 0.10))):
        _star(r, f"Rewards painted star {i + 1}", (x, 2.55, z), size, gold, None)
    _sign(r)


def _sign(r):
    maple = r.mat("Rewards sign maple edging", "DCAC7B", 0.77)
    enamel = r.mat("Rewards sign plum enamel", "A766A0", 0.80)
    flower = r.mat("Rewards emblem warm cream", "FFF0C8", 0.78)
    blush = r.mat("Rewards sign dusty peach highlight", "D9967E", 0.81)
    sign = r.empty("Rewards moving badge", (0, 2.32, 4.53))
    r.key(sign, "rotation_euler", ((1, -0.042), (49, 0.049), (97, -0.042)), axis=1)
    for side in (-1, 1):
        r.curve("Rewards sign cord", [(side * 0.51, 0.19, 0.46), (side * 0.39, 0.083, 0.36),
                (side * 0.56, 0.039, 0.09)], 0.018, maple, parent=sign)
    r.box("Rewards sign plank", (0, 0.046, 0.003), (1.75, 0.22, 0.61), maple, 0.156, parent=sign)
    r.box("Rewards sign enamel insert", (0, -0.072, 0.007), (1.62, 0.079, 0.52), enamel, 0.119, parent=sign)
    for side in (-1, 1):
        r.ellipsoid("Rewards sign stud", (side * 0.623, -0.117, 0.012), (0.046, 0.022, 0.046),
                    flower, parent=sign, segments=14)
    # A small cream gift as the emblem.
    r.box("Rewards emblem gift box", (0, -0.150, -0.060), (0.30, 0.050, 0.22), flower, 0.020, parent=sign)
    r.box("Rewards emblem gift lid", (0, -0.158, 0.068), (0.34, 0.054, 0.07), flower, 0.018, parent=sign)
    r.box("Rewards emblem ribbon", (0, -0.186, -0.010), (0.06, 0.02, 0.33), blush, 0.008, parent=sign)
    for side in (-1, 1):
        r.ellipsoid("Rewards emblem bow loop", (side * 0.075, -0.180, 0.142), (0.075, 0.025, 0.048),
                    blush, parent=sign, rotation=(0, side * 0.35, 0), segments=14)


def _stand(r):
    cream = r.mat("Rewards vanilla carpentry", "F8E4BC", 0.80)
    oak = r.mat("Rewards round maple moldings", "DEA978", 0.78)
    jade = r.mat("Rewards painted stand jade", "83BCAD", 0.81)
    blush = r.mat("Rewards stand blush panels", "F3CFC4", 0.88)
    # Each step is a painted riser with a cream tread; the top step is narrower for the chest.
    steps = ((0.05, 1.05, 3.30), (0.95, 1.85, 3.30), (1.80, 2.65, 1.55))
    for i, (y, top, width) in enumerate(steps):
        depth = 0.86
        r.box(f"Rewards stand riser {i + 1}", (0, y + 0.04, top / 2 - 0.05), (width, depth, top - 0.10),
              jade, 0.10)
        r.box(f"Rewards stand tread {i + 1}", (0, y, top - 0.05), (width + 0.10, depth + 0.08, 0.10),
              cream, 0.045)
        r.box(f"Rewards stand front trim {i + 1}", (0, y - depth / 2 - 0.035, top - 0.14),
              (width + 0.08, 0.05, 0.08), oak, 0.025)
        columns = (0.0,) if width < 2 else GIFT_COLUMNS
        for x in columns:
            r.box(f"Rewards stand panel {i + 1}", (x, y - depth / 2 + 0.005, top * 0.46),
                  (0.70 if width > 2 else 1.1, 0.04, max(0.30, top * 0.42 - 0.35) if i else 0.55),
                  blush, 0.03)
    for side in (-1, 1):
        r.ellipsoid("Rewards stand finial", (side * 1.70, 0.05, 1.14), (0.09, 0.09, 0.09), oak, segments=16)


def _gift(r, holder, day):
    name, color, trim = WRAPS[day]
    grand = day == 6
    paper = r.mat(f"Rewards {name.lower()} wrapping", color, 0.74, 0.20)
    ribbon = r.mat(f"Rewards {name.lower()} ribbon cream", trim, 0.70, 0.22)
    size = 0.78 if grand else 0.50
    height = 0.62 if grand else 0.40
    lid_height = 0.13 if grand else 0.09
    r.box(f"Gift {day + 1} box", (0, 0, height / 2), (size, size, height), paper, 0.04, parent=holder)
    for rotation in (0, pi / 2):
        r.box(f"Gift {day + 1} ribbon band", (0, 0, height / 2), (0.075 * size / 0.5, size + 0.012, height + 0.004),
              ribbon, 0.012, parent=holder, rotation=(0, 0, rotation))
    if grand:
        gold = r.mat("Rewards chest star gold", "FFD98A", 0.62, 0.30)
        _star(r, "Grand gift front star", (0, -size / 2 - 0.035, height * 0.48), 0.17, gold, holder)
    # The open box shows a shaded inside and tissue paper; the closed lid covers both.
    inside = r.mat(f"Rewards {name.lower()} inside", _shade(color), 0.88)
    tissue = r.mat("Rewards tissue paper", "FFF7E7", 0.92)
    r.box(f"Gift {day + 1} inside", (0, 0, height + 0.002), (size - 0.07, size - 0.07, 0.006), inside, 0.0,
          parent=holder)
    for i, (x, y, tilt) in enumerate(((-0.08, 0.04, 0.5), (0.07, -0.03, -0.6), (0.0, 0.09, 0.1))):
        r.ellipsoid(f"Gift {day + 1} tissue puff {i + 1}", (x * size / 0.5, y * size / 0.5, height + 0.01),
                    (0.11 * size / 0.5, 0.07 * size / 0.5, 0.045), tissue, parent=holder,
                    rotation=(0, 0, tilt), segments=12)
    lid = r.empty(f"RewardGiftLid{day + 1:02}", (0, 0, height), parent=holder)
    r.box(f"Gift {day + 1} lid", (0, 0, lid_height / 2), (size + 0.06, size + 0.06, lid_height), paper, 0.035,
          parent=lid)
    for rotation in (0, pi / 2):
        r.box(f"Gift {day + 1} lid ribbon", (0, 0, lid_height / 2),
              (0.075 * size / 0.5, size + 0.075, lid_height + 0.006), ribbon, 0.012, parent=lid,
              rotation=(0, 0, rotation))
    loop = 0.16 if grand else 0.11
    for side in (-1, 1):
        r.ellipsoid(f"Gift {day + 1} bow loop", (side * loop * 0.85, 0, lid_height + loop * 0.55),
                    (loop, loop * 0.42, loop * 0.62), ribbon, parent=lid,
                    rotation=(0, -side * 0.55, 0), segments=16)
        r.box(f"Gift {day + 1} bow tail", (side * loop * 0.45, -loop * 0.2, lid_height + 0.01),
              (loop * 0.30, loop * 0.9, 0.02), ribbon, 0.008, parent=lid, rotation=(0, 0, side * 0.5))
    r.ellipsoid(f"Gift {day + 1} bow knot", (0, 0, lid_height + loop * 0.45), (loop * 0.42, loop * 0.42, loop * 0.42),
                ribbon, parent=lid, segments=14)
    # A star rewards day 4 and day 7 carry a little star on the bow, so stars read at a glance.
    if day in (3, 6):
        shine = r.mat("Rewards bow star", "FFE7A3", 0.60, 0.30, 0.25)
        _star(r, f"Gift {day + 1} bow star", (0, -loop * 0.43, lid_height + loop * 0.48), loop * 0.62,
              shine, lid)


def _shade(hex_rgb):
    """The wrapping color, darkened for the inside of an open box."""
    return "".join(f"{int(int(hex_rgb[i:i + 2], 16) * 0.62):02X}" for i in (0, 2, 4))


def _rug(r):
    edge = r.mat("Rewards rug plum edge", "A766A0", 0.80)
    field = r.mat("Rewards rug lilac field", "D7BCE0", 0.96)
    cream = r.mat("Rewards vanilla carpentry", "F8E4BC", 0.80)
    x, y, _ = HOST_SPOT
    r.disc("Rewards rug bound edge", (x, y, 0.018), (1.60, 0.56, 0.017), edge, 0.013)
    r.disc("Rewards rug field", (x, y, 0.032), (1.52, 0.50, 0.011), field, 0.008)
    for i in range(14):
        angle = i * tau / 14
        r.ellipsoid("Rewards rug woven dash", (x + 1.36 * cos(angle), y + 0.42 * sin(angle), 0.044),
                    (0.046, 0.017, 0.006), cream, rotation=(0, 0, angle + pi / 2), segments=10)


def _star(r, name, at, size, color, parent):
    """A five-point star facing the camera (-Y)."""
    x, y, z = at
    direction = [(cos(pi / 2 + i * tau / 10), sin(pi / 2 + i * tau / 10)) for i in range(10)]
    vertices = []
    for depth in (0, 0.022):
        for i, (u, v) in enumerate(direction):
            radius = size if i % 2 == 0 else size * 0.45
            vertices.append((x + u * radius, y + depth, z + v * radius))
    count = len(direction)
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, i + count, j + count, j))
    obj = r.mesh(name, vertices, faces, color, parent=parent)
    bevel = obj.modifiers.new("Soft star edge", "BEVEL")
    bevel.width = 0.008
    bevel.segments = 2
    return obj
