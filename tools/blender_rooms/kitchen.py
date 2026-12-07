"""Build Bubblekin's sunrise kitchen and its in-game serving markers.

In December the orchard outside the porthole is under snow.
"""

from math import cos, pi, sin, sqrt

import christmas_decor


def build(r):
    paints = {
        "wall": r.mat("Walls · apricot plaster", "FFA688", 0.92),
        "return": r.mat("Walls · melon shadow", "F08D77", 0.93),
        "print": r.mat("Wallpaper · wheat print", "FFBB9B", 0.94),
        "trim": r.mat("Trim · vanilla", "FFE4B4", 0.84),
        "seams": r.mat("Floor · warm seams", "D19956", 0.89),
        "floor": [
            r.mat("Floor · honey ash", "E8B76D", 0.83),
            r.mat("Floor · golden ash", "F1BF74", 0.83),
            r.mat("Floor · golden oat", "EDB36C", 0.83),
        ],
        "tile": [
            r.mat("Tile · shell cream", "FFF0CB", 0.65),
            r.mat("Tile · cream coral", "FFDBB7", 0.67),
            r.mat("Tile · pale pistachio", "CEE0B6", 0.66),
        ],
        "enamel": r.mat("Range · butter enamel", "FFF0BA", 0.52),
        "mint": r.mat("Fridge · seafoam enamel", "76CCB8", 0.53),
        "mint_side": r.mat("Fridge · deep seafoam", "4AA99E", 0.57),
        "mint_glint": r.mat("Fridge · pale enamel trim", "BEE9CC", 0.46),
        "cream": r.mat("Porcelain · warm white", "FFF5D9", 0.51),
        "coral": r.mat("Cabinet · burnt apricot", "DD825F", 0.64),
        "pink": r.mat("Ceramic · guava pink", "F38283", 0.62),
        "yellow": r.mat("Ceramic · marigold", "FFC75C", 0.61),
        "blue": r.mat("Metal · cornflower blue", "719CBF", 0.68),
        "dark": r.mat("Range trim · cocoa blue", "4C5364", 0.64),
        "glass": r.mat("Range glass · dusk blue", "597086", 0.46),
        "metal": r.mat("Cookware · brushed warm grey", "AAA3A6", 0.54),
        "wood": r.mat("Table and shelves · honey", "B87D4A", 0.73),
        "wood_top": r.mat("Table top · pale maple", "E8B375", 0.76),
        "cloth": r.mat("Runner · woven lavender", "AD94D6", 0.97),
        "stitch": r.mat("Runner · apricot stitch", "F8D6AE", 0.95),
        "window": r.mat("Window frame · blueberry", "709DBF", 0.62),
        "sill": r.mat("Window trim · pale blueberry", "AACCDD", 0.61),
        "sky": r.mat("Window · morning sky", "9FE3FE", 0.85, glow=0.24),
        "ridge": r.mat("Window · far orchard hills", "ABD9D1", 0.85, glow=0.12),
        "grass": r.mat("Window · morning orchard", "B4D9A1", 0.85, glow=0.12),
        "cloud": r.mat("Window · warm white clouds", "FFF4D9", 0.89, glow=0.16),
        "sun": r.mat("Window · rising sun", "FFE397", 0.89, glow=0.23),
    }
    everyday = r.empty("EverydayDecor", (0, 0, 0))
    festive = r.empty("ChristmasDecor", (0, 0, 0))
    december = christmas_decor.paints(r)
    _shell(r, paints)
    _window(r, paints, everyday, festive, december)
    _counter_and_range(r, paints)
    _fridge(r, paints)
    _shelf(r, paints)
    _table(r, paints)
    christmas_decor.kitchen(r, festive, december)


def _shell(r, p):
    r.box("Back wall", (0, 2.4, 4.0), (9.0, 0.16, 8.0), p["wall"], 0.0)
    r.box("Left wall · short return", (-3.49, 0.90, 4.0), (0.18, 2.88, 8.0), p["return"], 0.0)
    r.box("Right wall · short return", (3.49, 0.90, 4.0), (0.18, 2.88, 8.0), p["return"], 0.0)
    r.box("Vanilla skirting", (0, 2.248, 0.13), (7.08, 0.16, 0.26), p["trim"], 0.034)
    r.box("Floor foundation", (0, -3.06, -0.076), (12.5, 11.1, 0.14), p["seams"], 0.0)

    # Stagger the broad floorboards so the grain runs across the portrait, underneath the table.
    for row in range(15):
        y = 1.985 - row * 0.72
        for column in range(5):
            x = (column - 2) * 2.10 + (row % 3 - 1) * 0.49
            paint = p["floor"][(column + 2 * row) % 3]
            r.box(f"Floorboard {row:02d}.{column}", (x, y, -0.036),
                  (2.091, 0.711, 0.072), paint, 0.006)

    # A lightly raised wheat-head repeat uses one static surface for the whole wall.
    vertices = []
    faces = []
    for row in range(10):
        for column in range(9):
            center_x = (column - 4) * 0.87 + (row % 2) * 0.43
            center_z = 0.4 + row * 0.76
            for dx, dz, angle in ((0.0, 0.042, 0.0), (-0.071, -0.027, -0.77), (0.071, -0.027, 0.77)):
                start = len(vertices)
                for index in range(10):
                    theta = index * 2.0 * pi / 10
                    x = 0.041 * cos(theta)
                    z = 0.070 * sin(theta)
                    vertices.append((center_x + dx + x * cos(angle) + z * sin(angle),
                                     2.317,
                                     center_z + dz - x * sin(angle) + z * cos(angle)))
                faces.append(tuple(range(start, start + 10)))
    r.mesh("Wallpaper · offset wheat motifs", vertices, faces, p["print"])


def _window(r, p, everyday, festive, december):
    x, z = -1.01, 3.18
    turn = (pi / 2, 0.0, 0.0)
    r.disc("Porthole · rounded outer frame", (x, 2.25, z), (0.92, 0.89, 0.19),
           p["window"], 0.093, rotation=turn)
    r.disc("Porthole · inner trim", (x, 2.051, z), (0.79, 0.76, 0.061),
           p["sill"], 0.027, rotation=turn)
    r.disc("Porthole · sky panel", (x, 1.985, z), (0.708, 0.681, 0.029),
           p["sky"], 0.016, rotation=turn)
    for season, ridge, ground, view in ((everyday, p["ridge"], p["grass"], "Porthole ·"),
                                        (festive, december["snow_shade"], december["snow"], "Porthole · snowy")):
        _hills(r, f"{view} distant hills", x, 1.945, z, ridge, height=-0.20, phase=0.6, parent=season)
        _hills(r, f"{view} orchard ground", x, 1.937, z, ground, height=-0.36, phase=2.0, parent=season)
    r.disc("Sun above the orchard", (x + 0.26, 1.931, z + 0.33), (0.12, 0.12, 0.015),
           p["sun"], 0.008, rotation=turn)
    for index, (dx, dz, sx, sz) in enumerate(((-0.28, 0.19, 0.20, 0.049),
                                               (-0.16, 0.223, 0.16, 0.066),
                                               (0.29, 0.016, 0.22, 0.051))):
        r.ellipsoid(f"Cloud {index + 1}", (x + dx, 1.923, z + dz), (sx, 0.014, sz), p["cloud"])
    r.box("Porthole · central upright", (x, 1.895, z), (0.074, 0.095, 1.364), p["sill"], 0.025)
    r.box("Porthole · lower rail", (x, 1.886, z - 0.25), (1.34, 0.10, 0.074), p["sill"], 0.029)
    r.box("Window sill · thick ledge", (x, 1.966, z - 0.845), (1.84, 0.30, 0.126), p["sill"], 0.059)


def _hills(r, name, x, y, z, paint, height, phase, parent=None):
    # A close-fitting silhouette follows the bottom edge of the porthole.
    radius_x, radius_z = 0.688, 0.661
    vertices = []
    for index in range(23):
        width = (index / 22 * 2.0 - 1.0) * radius_x * 0.999
        edge = radius_z * sqrt(max(0.0, 1.0 - (width / radius_x) ** 2))
        horizon = max(-edge + 0.003, min(edge, height + 0.11 * cos(width * 8.0 + phase)))
        vertices.extend(((x + width, y, z - edge), (x + width, y, z + horizon)))
    faces = [(i, i + 2, i + 3, i + 1) for i in range(0, len(vertices) - 2, 2)]
    r.mesh(name, vertices, faces, paint, parent=parent)


def _counter_and_range(r, p):
    r.box("Tile grout", (-1.82, 2.242, 1.43), (3.05, 0.12, 0.74), p["trim"], 0.029)
    for row in range(2):
        for column in range(9):
            tile_x = -3.14 + 0.33 * column
            r.box(f"Backsplash tile {row}.{column}", (tile_x, 2.171, 1.26 + 0.34 * row),
                  (0.314, 0.065, 0.324), p["tile"][(column + row * 2) % 3], 0.026)

    r.box("Cabinet legs", (-1.04, 1.43, 0.073), (1.27, 1.18, 0.146), p["wood"], 0.045)
    r.box("Apricot lower cabinet", (-1.04, 1.43, 0.53), (1.39, 1.26, 0.94), p["coral"], 0.115)
    for index, (z, height) in enumerate(((0.38, 0.49), (0.76, 0.24))):
        r.box(f"Cabinet drawer {index + 1}", (-1.04, 0.779, z), (1.22, 0.14, height), p["pink"], 0.063)
        r.box(f"Cabinet pull {index + 1}", (-1.04, 0.692, z), (0.34, 0.105, 0.071), p["cream"], 0.035)
    r.box("Counter · vanilla worktop", (-1.04, 1.40, 1.035), (1.53, 1.33, 0.171), p["trim"], 0.071)
    r.ellipsoid("Fruit bowl · foot", (-0.69, 1.287, 1.139), (0.164, 0.134, 0.038), p["blue"])
    r.ellipsoid("Fruit bowl · rim", (-0.69, 1.289, 1.229), (0.29, 0.226, 0.103), p["blue"])
    for index, (x, y, z, size) in enumerate(((-0.81, 1.249, 1.308, 0.11),
                                              (-0.58, 1.259, 1.309, 0.105),
                                              (-0.69, 1.379, 1.307, 0.115))):
        paint = p["pink"] if index == 1 else p["yellow"]
        r.ellipsoid(f"Fruit bowl · small clementine {index + 1}", (x, y, z),
                    (size, size * 0.95, size * 0.87), paint)

    stove_x = -2.38
    r.box("Range · feet", (stove_x, 1.405, 0.062), (1.17, 1.16, 0.124), p["dark"], 0.043)
    r.box("Range · butter enamel", (stove_x, 1.407, 0.55), (1.30, 1.31, 0.99), p["enamel"], 0.105)
    r.box("Range · cooktop", (stove_x, 1.419, 1.052), (1.36, 1.33, 0.112), p["cream"], 0.052)
    for index, (x, y) in enumerate(((stove_x - 0.295, 1.14), (stove_x + 0.28, 1.52))):
        r.disc(f"Cooktop · burner {index + 1}", (x, y, 1.119), (0.218, 0.218, 0.028), p["dark"], 0.017)
        r.disc(f"Burner inset {index + 1}", (x, y, 1.150), (0.137, 0.137, 0.012), p["glass"], 0.009)
    r.box("Range · oven door", (stove_x, 0.733, 0.45), (1.11, 0.156, 0.60), p["blue"], 0.082)
    r.box("Range · rounded oven glass", (stove_x, 0.643, 0.435), (0.82, 0.061, 0.325), p["glass"], 0.027)
    r.box("Range · porcelain pull", (stove_x, 0.622, 0.682), (0.67, 0.129, 0.073), p["cream"], 0.031)
    for index in range(3):
        r.disc(f"Range · dial {index + 1}", (stove_x + (index - 1) * 0.255, 0.722, 0.892),
               (0.063, 0.063, 0.041), p["pink"] if index == 1 else p["dark"],
               0.021, rotation=(pi / 2, 0.0, 0.0))
    _kettle(r, p, stove_x + 0.28, 1.52)


def _kettle(r, p, x, y):
    r.ellipsoid("Kettle · enamel belly", (x, y, 1.335), (0.242, 0.205, 0.195), p["pink"])
    r.disc("Kettle · vanilla lid", (x, y, 1.493), (0.139, 0.118, 0.021), p["cream"], 0.016)
    r.ellipsoid("Kettle · lid knob", (x, y, 1.542), (0.046, 0.043, 0.030), p["dark"])
    r.curve("Kettle · curled spout", [(x - 0.17, y - 0.04, 1.315), (x - 0.34, y - 0.05, 1.357),
                                     (x - 0.395, y - 0.066, 1.447)], 0.056, p["pink"])
    r.curve("Kettle · arched handle", [(x - 0.177, y + 0.075, 1.427), (x - 0.138, y + 0.080, 1.635),
                                      (x + 0.15, y + 0.080, 1.634), (x + 0.18, y + 0.078, 1.429)],
            0.035, p["dark"])


def _fridge(r, p):
    x = 1.81
    r.box("Fridge · base", (x, 1.035, 0.09), (1.37, 1.43, 0.18), p["mint_side"], 0.069)
    r.box("Fridge · rounded body", (x, 1.061, 1.28), (1.49, 1.45, 2.39), p["mint_side"], 0.173)
    for index, (z, height) in enumerate(((0.889, 1.42), (2.015, 0.77))):
        r.box(f"Fridge · door {index + 1}", (x, 0.318, z), (1.45, 0.29, height), p["mint"], 0.131)
        r.box(f"Fridge · pull {index + 1}", (x - 0.462, 0.118, z + 0.137), (0.124, 0.153, 0.333),
              p["cream"], 0.057)
    # Two small magnets pinned to a blank recipe slip replace any character decals.
    r.box("Fridge · blank recipe slip", (x - 0.19, 0.157, 1.239), (0.31, 0.020, 0.25),
          p["cream"], 0.009, rotation=(0.0, 0.15, 0.0))
    r.disc("Fridge · blossom magnet", (x - 0.182, 0.134, 1.352), (0.065, 0.065, 0.018),
           p["pink"], 0.012, rotation=(pi / 2, 0.0, 0.0))
    r.box("Fridge · enamel badge", (x - 0.14, 0.164, 2.097), (0.235, 0.036, 0.06), p["mint_glint"], 0.015)


def _shelf(r, p):
    r.box("Spice shelf · maple", (0.55, 1.951, 2.649), (1.18, 0.43, 0.13), p["wood"], 0.051)
    for index, (x, body_height, paint) in enumerate(((0.25, 0.28, p["blue"]),
                                                    (0.57, 0.39, p["pink"]),
                                                    (0.88, 0.247, p["yellow"]))):
        body_z = 2.714 + body_height * 0.5
        r.disc(f"Spice jar {index + 1}", (x, 1.923, body_z), (0.118, 0.107, body_height * 0.5),
               paint, 0.029)
        r.disc(f"Spice jar lid {index + 1}", (x, 1.923, 2.714 + body_height), (0.123, 0.114, 0.045),
               p["cream"], 0.019)
    r.box("Utensil rail", (0.53, 2.08, 2.402), (0.91, 0.114, 0.066), p["wood"], 0.023)
    spoon = r.empty("Wooden spoon pivot", (0.29, 2.006, 2.38))
    r.disc("Wooden spoon · loop", (0.0, -0.001, -0.041), (0.053, 0.052, 0.014),
           p["pink"], 0.009, parent=spoon, rotation=(pi / 2, 0.0, 0.0))
    r.box("Wooden spoon · handle", (0, -0.008, -0.236), (0.060, 0.036, 0.31),
          p["wood_top"], 0.017, parent=spoon)
    r.ellipsoid("Wooden spoon · bowl", (0, -0.008, -0.429), (0.10, 0.039, 0.142),
                p["wood_top"], parent=spoon)
    r.key(spoon, "rotation_euler", [(1, 0.0), (25, 0.109), (49, 0.0), (73, -0.109), (97, 0.0)], axis=1)
    potholder = r.empty("Potholder pivot", (0.753, 2.012, 2.366))
    r.curve("Potholder · hanging loop", [(-0.037, 0, -0.067), (0, 0, 0), (0.037, 0, -0.067)],
            0.016, p["cream"], parent=potholder)
    r.box("Potholder · quilted square", (0, -0.010, -0.225), (0.292, 0.065, 0.303),
          p["blue"], 0.031, parent=potholder)
    r.ellipsoid("Potholder · custard embroidery", (0, -0.048, -0.225), (0.082, 0.012, 0.083),
                p["trim"], parent=potholder)
    r.key(potholder, "rotation_euler", [(1, 0.0), (24, -0.058), (54, 0.067), (79, -0.029), (97, 0.0)], axis=1)


def _table(r, p):
    # Keep the seat and tabletop markers above the modeled surfaces for live Godot placement.
    r.disc("Chair · plump stool cushion", (0, -0.39, 0.586), (0.46, 0.33, 0.101), p["mint"], 0.062)
    for dx in (-0.29, 0.29):
        for dy in (-0.19, 0.19):
            r.box("Chair · rounded maple leg", (dx, -0.39 + dy, 0.27), (0.14, 0.14, 0.54), p["wood_top"], 0.047)
    r.box("Chair · rolled backrest", (0, -0.094, 0.98), (0.80, 0.143, 0.45), p["mint"], 0.068)
    for x in (-0.31, 0.31):
        r.box("Chair · back support", (x, -0.115, 0.794), (0.106, 0.130, 0.339), p["mint_side"], 0.041)

    table_y = -1.46
    r.box("Table · maple apron", (0, table_y, 0.853), (2.78, 1.125, 0.188), p["wood"], 0.077)
    r.box("Table · pale maple top", (0, table_y, 0.991), (2.98, 1.25, 0.147), p["wood_top"], 0.066)
    for x in (-1.154, 1.154):
        for dy in (-0.419, 0.419):
            dx = -0.047 if x < 0.0 else 0.047
            r.box("Table · rounded leg", (x, table_y + dy, 0.411), (0.234, 0.244, 0.822),
                  p["wood_top"], 0.058, rotation=(0.0, dx, 0.0))
            r.box("Table · tea-green foot", (x - dx * 0.42, table_y + dy, 0.078), (0.229, 0.24, 0.156),
                  p["mint_side"], 0.045, rotation=(0.0, dx, 0.0))
    _runner(r, p, table_y)

    r.empty("PetSeat", (0.0, -0.42, 0.698))
    r.empty("PlateLeft", (-0.80, -1.42, 1.067))
    r.empty("PlateRight", (0.80, -1.42, 1.067))
    r.empty("MessA", (-0.88, -2.20, 0.0))
    r.empty("MessB", (0.55, -2.16, 0.0))
    r.empty("MessC", (0.02, -2.15, 0.0))


def _runner(r, p, table_y):
    # The final rows roll softly off the tabletop so the fabric reads edge-on at phone size.
    profile = [(0.605, 1.040), (0.595, 1.078), (0.47, 1.079), (0.0, 1.079),
               (-0.48, 1.079), (-0.57, 1.074), (-0.622, 1.041), (-0.655, 0.989),
               (-0.666, 0.900), (-0.677, 0.790), (-0.690, 0.688), (-0.698, 0.594)]
    vertices = []
    faces = []
    for row, (y, z) in enumerate(profile):
        for column in range(7):
            x = (column - 3) * 0.128
            fold = max(0.0, (0.95 - z)) * 0.076 * cos(column * 2.5)
            vertices.append((x, table_y + y + fold, z + fold))
            if row > 0 and column > 0:
                index = row * 7 + column
                faces.append((index, index - 7, index - 8, index - 1))
    r.mesh("Tablecloth · lavender runner", vertices, faces, p["cloth"], smooth=True)
    # Contrasting piping follows the edge and makes the drape readable.
    for x in (-0.328, 0.328):
        points = [(x, table_y + y - 0.004, z + 0.004) for y, z in profile[2:]]
        r.curve("Tablecloth · cream edge seam", points, 0.012, p["stitch"])
