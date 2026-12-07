"""Additional editable treats for Bubblekin's pantry and kitchen plates."""

from math import cos, pi, sin, tau


def build(r, item):
    recipes = {
        "honeyToast": _honey_toast,
        "appleTart": _apple_tart,
        "matchaMochi": _matcha_mochi,
        "pumpkinSoup": _pumpkin_soup,
        "blueberryMuffin": _blueberry_muffin,
        "starPudding": _star_pudding,
    }
    recipes[item](r)


def _profile(r, name, rings, paint, ridges=0, depth=1.0):
    """Turn a stack of circular rings into a molded solid or hollow vessel."""
    segments = 48
    vertices = []
    for height, radius, amount in rings:
        for i in range(segments):
            angle = i * tau / segments
            width = radius + amount * cos(ridges * angle)
            vertices.append((width * cos(angle), width * sin(angle) * depth, height))
    faces = [tuple(reversed(range(segments)))]
    for level in range(len(rings) - 1):
        for i in range(segments):
            a = level * segments + i
            b = level * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    return r.mesh(name, vertices, faces, paint, smooth=True)


def _slab(r, name, outline, bottom, top, paint, bevel, parent=None):
    count = len(outline)
    vertices = [(x, y, z) for z in (bottom, top) for x, y in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, j + count, i + count))
    mesh = r.mesh(name, vertices, faces, paint, parent=parent)
    rounded = mesh.modifiers.new("Soft pressed edge", "BEVEL")
    rounded.width = bevel
    rounded.segments = 3
    mesh.modifiers.new("Weighted face normals", "WEIGHTED_NORMAL")


def _honey_toast(r):
    crust = r.mat("Honey toast brown crust", "AD653D", 0.85)
    crumb = r.mat("Honey toast golden crumb", "EAB26C", 0.90)
    syrup = r.mat("Amber honey drizzle", "CF802D", 0.58, 0.27)
    butter = r.mat("Salted butter", "FFE395", 0.65, 0.19)
    toast = r.empty("Tilted toast slice", (0, 0, 0.041))
    toast.rotation_euler.x = 0.21
    outline = (
        (-0.179, -0.182), (0.169, -0.182), (0.224, -0.141), (0.226, 0.032),
        (0.251, 0.086), (0.241, 0.144), (0.176, 0.182), (0.075, 0.205),
        (-0.059, 0.205), (-0.166, 0.186), (-0.233, 0.148), (-0.253, 0.091),
        (-0.226, 0.036), (-0.224, -0.137),
    )
    _slab(r, "Thick browned toast crust", outline, 0, 0.13, crust, 0.022, toast)
    crumb_outline = [(x * 0.87, y * 0.86) for x, y in outline]
    _slab(r, "Inset golden toast face", crumb_outline, 0.108, 0.144, crumb, 0.016, toast)
    r.curve("Honey poured over toast", [
        (-0.13, 0.105, 0.148), (-0.052, 0.036, 0.151), (0.100, 0.076, 0.150),
        (0.124, 0.000, 0.150), (-0.019, -0.041, 0.150), (-0.095, -0.092, 0.149),
        (0.043, -0.117, 0.150), (0.118, -0.155, 0.135), (0.135, -0.175, 0.111),
    ], 0.012, syrup, parent=toast)
    r.ellipsoid("Honey drop at crust", (0.136, -0.180, 0.101), (0.016, 0.009, 0.022),
                syrup, parent=toast, segments=12)
    r.box("Rounded pat of butter", (-0.021, 0.028, 0.167), (0.123, 0.095, 0.052), butter, 0.024,
          parent=toast, rotation=(0, 0, -0.24))


def _apple_tart(r):
    crust = r.mat("Fluted cinnamon pastry", "C17843", 0.87)
    rim = r.mat("Golden tart edge", "E6A759", 0.82)
    filling = r.mat("Baked apple filling", "EAA66D", 0.84)
    peel = r.mat("Rose apple peel", "DA6C65", 0.74)
    flesh = r.mat("Golden apple flesh", "F9D48A", 0.82)
    _profile(r, "Fluted tart shell", [
        (0.001, 0.151, 0.006), (0.019, 0.188, 0.009), (0.074, 0.218, 0.010),
        (0.099, 0.229, 0.010), (0.113, 0.217, 0.009), (0.112, 0.185, 0.006),
        (0.083, 0.161, 0.003), (0.082, 0.044, 0),
    ], crust, ridges=16)
    _profile(r, "Tart baked rim", [
        (0.099, 0.212, 0.009), (0.106, 0.224, 0.009), (0.118, 0.223, 0.010),
        (0.128, 0.213, 0.009), (0.125, 0.187, 0.006), (0.112, 0.165, 0.003),
    ], rim, ridges=16)
    r.disc("Smooth tart filling", (0, 0, 0.124), (0.183, 0.183, 0.014), filling, 0.009)
    for i, (x, y, z, turn) in enumerate((
        (-0.113, 0.022, 0.158, 0.88), (-0.060, 0.027, 0.171, 0.47),
        (-0.008, 0.022, 0.179, 0.12), (0.049, 0.014, 0.183, -0.26),
        (0.103, 0.004, 0.180, -0.64),
    )):
        slice_root = r.empty(f"Fanned apple wedge {i + 1}", (x, y, z))
        slice_root.rotation_euler = (0.29, -0.13, turn)
        r.ellipsoid("Apple peel edge", (0, 0, 0), (0.049, 0.110, 0.022), peel, parent=slice_root,
                    segments=16)
        r.ellipsoid("Soft baked apple wedge", (0.004, -0.006, 0.010), (0.043, 0.100, 0.018),
                    flesh, parent=slice_root, segments=16)


def _matcha_mochi(r):
    tea = r.mat("Fresh matcha mochi", "94B36B", 0.88)
    pale = r.mat("Pale rice-dusted matcha", "B2C984", 0.91)
    stamp = r.mat("Pressed tea leaf mark", "6C9552", 0.91)
    powder = r.mat("Rice powder detail", "DAE6B0", 0.96)
    for i, (x, y, size, paint) in enumerate((
        (-0.090, 0.048, 1.04, tea), (0.101, 0.047, 0.98, pale), (0.014, -0.097, 1.04, tea),
    )):
        mochi = r.empty(f"Round tea mochi {i + 1}", (x, y, 0))
        r.ellipsoid("Base of rice cake", (0, 0, 0.074 * size), (0.132 * size, 0.115 * size, 0.074 * size),
                    paint, parent=mochi, segments=20)
        r.ellipsoid("Soft rounded dome", (0, 0, 0.119 * size), (0.127 * size, 0.109 * size, 0.078 * size),
                    paint, parent=mochi, segments=20)
        if i == 2:
            r.ellipsoid("Tea leaf stamp", (0, 0, 0.201), (0.057, 0.024, 0.007), stamp,
                        parent=mochi, rotation=(0.02, -0.04, -0.58), segments=16)
            r.curve("Stem of tea stamp", [(-0.037, 0.024, 0.202), (-0.003, 0.002, 0.209),
                    (0.034, -0.021, 0.203)], 0.004, pale, parent=mochi)
        else:
            for j, (u, v, angle) in enumerate(((-0.035, 0.018, 0.2), (0.011, -0.013, -0.5),
                                              (0.044, 0.020, 0.3))):
                r.ellipsoid(f"Rice fleck {j + 1}", (u, v, size * 0.192),
                            (0.010, 0.006, 0.004), powder, parent=mochi,
                            rotation=(0, 0, angle), segments=12)


def _pumpkin_soup(r):
    seafoam = r.mat("Seafoam soup bowl", "67B5A1", 0.61, 0.26)
    dark = r.mat("Deep jade foot ring", "549787", 0.63, 0.23)
    rim = r.mat("Bowl bright inner glaze", "A7D9B9", 0.62, 0.23)
    tomato = r.mat("Silky pumpkin soup", "E98840", 0.62, 0.23)
    cream = r.mat("Soup cream swirl", "FBE6A8", 0.81)
    green = r.mat("Pumpkin seed garnish", "70984B", 0.79)
    r.disc("Bowl foot ring", (0, 0, 0.020), (0.153, 0.153, 0.020), dark, 0.012)
    _profile(r, "Rounded ceramic bowl with open rim", [
        (0.021, 0.125, 0), (0.044, 0.164, 0), (0.074, 0.206, 0),
        (0.127, 0.241, 0), (0.167, 0.252, 0), (0.196, 0.254, 0),
        (0.211, 0.244, 0), (0.215, 0.228, 0), (0.205, 0.214, 0),
        (0.170, 0.207, 0), (0.112, 0.177, 0), (0.066, 0.105, 0),
    ], seafoam)
    _profile(r, "Bright band at the bowl rim", [
        (0.199, 0.253, 0), (0.210, 0.248, 0), (0.219, 0.236, 0),
        (0.219, 0.226, 0), (0.210, 0.215, 0), (0.195, 0.214, 0),
    ], rim)
    r.disc("Pumpkin soup surface", (0, 0, 0.198), (0.223, 0.223, 0.008), tomato, 0.005)
    r.curve("Cream swirl", [(-0.131, -0.035, 0.210), (-0.091, -0.084, 0.210),
            (0.013, -0.076, 0.210), (0.103, -0.017, 0.210), (0.055, 0.052, 0.210),
            (-0.029, 0.054, 0.210), (-0.017, 0.013, 0.210), (0.039, 0.016, 0.210)], 0.011, cream)
    for i, (x, y, tilt) in enumerate(((-0.046, 0.010, 0.40), (0.032, 0.053, -0.53), (0.065, 0.027, -0.96))):
        r.ellipsoid(f"Pumpkin seed {i + 1}", (x, y, 0.221), (0.030, 0.012, 0.005), green,
                    rotation=(0, 0, tilt), segments=16)


def _blueberry_muffin(r):
    paper = r.mat("Lilac muffin paper", "AD8BC7", 0.92)
    cake = r.mat("Blueberry muffin crumb", "DFA863", 0.88)
    top = r.mat("Honey-baked muffin dome", "E6B171", 0.85)
    berry = r.mat("Soft blueberry studs", "78578E", 0.64, 0.21)
    _profile(r, "Fluted lavender muffin cup", [
        (0, 0.135, 0.005), (0.018, 0.142, 0.008), (0.080, 0.163, 0.011),
        (0.140, 0.174, 0.012), (0.158, 0.188, 0.012), (0.173, 0.181, 0.010),
    ], paper, ridges=16)
    _profile(r, "Round muffin shoulders", [
        (0.134, 0.166, 0), (0.153, 0.195, 0), (0.182, 0.227, 0),
        (0.216, 0.224, 0), (0.251, 0.200, 0), (0.277, 0.165, 0),
    ], cake)
    _profile(r, "Muffin dome", [
        (0.203, 0.218, 0), (0.233, 0.218, 0), (0.260, 0.200, 0),
        (0.289, 0.163, 0), (0.316, 0.110, 0), (0.329, 0.058, 0), (0.332, 0.015, 0),
    ], top)
    for i, (x, y, z, size) in enumerate((
        (-0.122, -0.103, 0.272, 0.046), (0.063, -0.142, 0.281, 0.042),
        (-0.027, -0.035, 0.324, 0.040), (0.116, 0.022, 0.311, 0.040),
        (-0.087, 0.100, 0.302, 0.036), (0.037, 0.126, 0.293, 0.038),
        (0.139, -0.131, 0.212, 0.032),
    )):
        r.ellipsoid(f"Round blueberry stud {i + 1}", (x, y, z), (size, size * 0.89, size * 0.59),
                    berry, segments=16)


def _star_pudding(r):
    custard = r.mat("Vanilla star custard", "F1C981", 0.71, 0.21)
    caramel = r.mat("Soft caramel flan glaze", "C27A47", 0.57, 0.26)
    sugar = r.mat("Golden star garnish", "F9CE65", 0.76)
    cream = r.mat("Pudding cream peak", "FCEAC6", 0.81)
    _profile(r, "Molded custard flan", [
        (0.0, 0.174, 0.005), (0.012, 0.205, 0.008), (0.043, 0.214, 0.009),
        (0.105, 0.202, 0.010), (0.185, 0.174, 0.008), (0.233, 0.153, 0.007),
        (0.245, 0.135, 0.005), (0.247, 0.039, 0.001),
    ], custard, ridges=12)
    _profile(r, "Caramel glaze atop flan", [
        (0.224, 0.154, 0.007), (0.238, 0.153, 0.006), (0.250, 0.141, 0.004),
        (0.258, 0.124, 0.003), (0.258, 0.039, 0.001),
    ], caramel, ridges=12)
    r.ellipsoid("Caramel drip", (0.082, -0.143, 0.205), (0.027, 0.013, 0.046), caramel,
                rotation=(-0.26, 0.21, 0.25), segments=16)
    r.ellipsoid("Pudding cream peak", (-0.058, 0.031, 0.264), (0.055, 0.050, 0.032), cream, segments=16)
    display = r.empty("Stand-up sugar star", (0.002, 0.003, 0.323))
    display.rotation_euler = (0.90, 0.04, -0.21)
    points = []
    for i in range(10):
        theta = pi / 2 + i * tau / 10
        radius = 0.094 if i % 2 == 0 else 0.052
        points.append((radius * cos(theta), radius * sin(theta)))
    _slab(r, "Pressed five-point sugar star", points, -0.016, 0.018, sugar, 0.011, display)
