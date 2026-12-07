"""Open-face champion costumes fitted to Bubbles' 1.20 m standing pose."""

from math import cos, pi, sin, tau

from outfit_market import _hood, _round_profile
from outfits import _cloth, _side_ribbon


def build(r, item):
    designs = {
        "clockworkKnight": _knight,
        "jellyfishDiver": _diver,
        "festivalLion": _lion,
    }
    designs[item](r)


def _cog(r, at, pitch, base, tooth, center):
    badge = r.empty("Small eight-tooth clockwork badge", at)
    badge.rotation_euler.x = pitch
    front = (pi / 2, 0, 0)
    r.disc("Round enameled gear mounting plate", (0, 0, 0), (0.089, 0.089, 0.018),
           base, bevel=0.012, parent=badge, rotation=front)
    r.disc("Bronze cog bearing", (0, -0.018, 0), (0.054, 0.054, 0.014),
           tooth, bevel=0.008, parent=badge, rotation=front)
    for i in range(8):
        a = i * tau / 8
        r.box("Round gear tooth", (0.052 * cos(a), -0.020, 0.052 * sin(a)), (0.035, 0.022, 0.026),
              tooth, bevel=0.008, parent=badge, rotation=(0, -a, 0))
    r.disc("Patina center inset", (0, -0.035, 0), (0.033, 0.033, 0.010), base,
           bevel=0.007, parent=badge, rotation=front)
    r.ellipsoid("Bright enamel center", (0, -0.046, 0), (0.020, 0.010, 0.019),
                center, parent=badge, segments=16)


def _knight(r):
    bronze = r.mat("Knight warm brushed bronze", "B88561", 0.72, 0.23)
    patina = r.mat("Knight sea-green patina", "578F87", 0.81)
    lining = r.mat("Knight dark enamel lining", "426A6C", 0.86)
    light = r.mat("Knight pale brass rivets", "F2CA89", 0.65, 0.24)
    copper = r.mat("Knight copper plate edges", "D99D68", 0.71, 0.23)
    _round_profile(r, "Open bronze helm crown", [
        (0.860, 0.348), (0.896, 0.418), (0.951, 0.427),
        (1.010, 0.395), (1.068, 0.335), (1.116, 0.221), (1.130, 0.111),
        (1.131, 0.035),
    ], -0.022, 0.90, bronze)
    _round_profile(r, "Raised patina helm cap", [
        (0.988, 0.365), (1.014, 0.401), (1.049, 0.373), (1.089, 0.310),
        (1.121, 0.225), (1.139, 0.085), (1.141, 0.024),
    ], -0.016, 0.89, patina)
    brow = [(-0.414, -0.272, 0.782), (-0.376, -0.339, 0.838),
            (-0.274, -0.407, 0.896), (0, -0.438, 0.918),
            (0.274, -0.407, 0.896), (0.376, -0.339, 0.838),
            (0.414, -0.272, 0.782)]
    r.curve("Cushioned open helmet brow", brow, 0.047, lining)
    r.curve("Copper edging along the open brow", [(x, y - 0.024, z + 0.015) for x, y, z in brow],
            0.019, copper)
    r.curve("Contrasting patina center spine", [(0, 0.302, 1.022), (0, 0.193, 1.119),
            (0, -0.003, 1.149), (0, -0.195, 1.120), (0, -0.332, 1.037)], 0.022, copper)
    _cog(r, (0, -0.433, 0.985), 0.26, lining, light, patina)
    for side in (-1, 1):
        r.ellipsoid("Rounded bronze cheek guard", (side * 0.423, -0.280, 0.788),
                    (0.101, 0.110, 0.135), bronze, segments=24,
                    rotation=(-0.09, side * 0.29, side * 0.10))
        r.ellipsoid("Satin patina cheek plate", (side * 0.440, -0.361, 0.769),
                    (0.071, 0.037, 0.096), patina, segments=20,
                    rotation=(0.08, side * 0.21, side * 0.21))
        for x, z in ((0.431, 0.824), (0.453, 0.714)):
            r.ellipsoid("Small dotted brass rivet", (side * x, -0.395, z),
                        (0.016, 0.010, 0.016), light, segments=12)
        r.ellipsoid("Layered knight shoulder plate", (side * 0.451, -0.307, 0.463),
                    (0.134, 0.111, 0.120), lining, segments=22,
                    rotation=(0.12, side * 0.54, side * 0.35))
        r.ellipsoid("Rounded embossed bronze shoulder top", (side * 0.469, -0.369, 0.488),
                    (0.109, 0.087, 0.087), bronze, segments=22,
                    rotation=(0.12, side * 0.62, side * 0.32))
        r.curve("Brass shoulder plate welt", [
            (side * 0.381, -0.423, 0.460), (side * 0.461, -0.457, 0.474),
            (side * 0.535, -0.430, 0.496), (side * 0.563, -0.391, 0.516),
        ], 0.012, light)
    _cloth(r, "Rounded teal-plated chest bib", [
        (0.195, 0.055, 0.478), (0.222, 0.132, 0.507), (0.267, 0.222, 0.536),
        (0.335, 0.274, 0.548), (0.405, 0.261, 0.548), (0.439, 0.235, 0.543),
    ], patina, copper)
    r.curve("Bronze chevron on breastplate", [(-0.125, -0.541, 0.374), (0, -0.562, 0.309),
            (0.125, -0.541, 0.374)], 0.014, light)


def _diver(r):
    teal = r.mat("Jellyfish sea glass aqua", "82D5CF", 0.69, 0.21)
    lagoon = r.mat("Jellyfish bell seafoam base", "61B8B2", 0.75)
    bright = r.mat("Jellyfish frosted mint highlights", "C9F1D9", 0.72, 0.20)
    coral = r.mat("Jellyfish coral satin ribbons", "F3A199", 0.83)
    rose = r.mat("Jellyfish bell blush edging", "E18BA1", 0.83)
    blue = r.mat("Jellyfish air bubble sheen", "9BDEE8", 0.57, 0.25)
    _round_profile(r, "Wide sea glass jellyfish bell", [
        (0.959, 0.293), (0.969, 0.416), (1.004, 0.445), (1.043, 0.439),
        (1.085, 0.414), (1.145, 0.361), (1.205, 0.278),
        (1.243, 0.166), (1.256, 0.061), (1.257, 0.016),
    ], -0.037, 0.83, teal)
    _round_profile(r, "Rolled darker jellyfish mouth", [
        (0.956, 0.390), (0.969, 0.430), (0.986, 0.453),
        (1.007, 0.453), (1.015, 0.432), (1.017, 0.408),
    ], -0.037, 0.83, lagoon)
    for i in range(12):
        a = (i + 0.5) * tau / 12
        rx, ry = 0.412 * cos(a), 0.347 * sin(a)
        z = 0.968 + 0.010 * cos(2 * a)
        r.ellipsoid("Scalloped pink bell lining", (rx, -0.037 + ry, z),
                    (0.098, 0.042, 0.039), coral, segments=18,
                    rotation=(0, 0, a + pi / 2))
        r.ellipsoid("Light seafoam scallop edge", (rx * 1.059, -0.037 + ry * 1.049, z + 0.022),
                    (0.086, 0.035, 0.018), bright, segments=18, rotation=(0, 0, a + pi / 2))
    for side in (-1, 1):
        r.curve("Short coral jellyfish ribbon", [
            (side * 0.365, -0.184, 0.973), (side * 0.409, -0.213, 0.876),
            (side * 0.479, -0.237, 0.818), (side * 0.498, -0.234, 0.750),
        ], 0.022, rose)
        r.curve("Curling mint jellyfish ribbon", [
            (side * 0.389, 0.039, 0.984), (side * 0.443, 0.031, 0.904),
            (side * 0.462, 0.000, 0.815), (side * 0.419, -0.011, 0.759),
        ], 0.021, lagoon)
        r.curve("Coral bell top satin line", [
            (side * 0.394, -0.162, 1.031), (side * 0.280, -0.233, 1.158),
            (side * 0.126, -0.139, 1.226), (side * 0.053, -0.052, 1.251),
        ], 0.011, bright)
        for x, y, z, size in ((0.473, -0.069, 1.047, 0.041), (0.507, -0.088, 1.123, 0.023)):
            r.ellipsoid("Tiny bright bubble near the bell", (side * x, y, z),
                        (size, size, size), blue, segments=16)
    _side_ribbon(r, "Jelly diver soft neck ribbon", lagoon, z=0.442, front_x=0.241, front_y=-0.495)
    r.ellipsoid("Jelly diver small coral shell charm", (0.008, -0.546, 0.439),
                (0.074, 0.024, 0.048), coral, segments=20)
    for x in (-0.028, 0.0, 0.028):
        r.curve("Sewn shell charm ray", [(x * 0.28, -0.573, 0.414),
                (x * 0.74, -0.577, 0.445), (x, -0.572, 0.467)], 0.004, bright)


def _lion(r):
    red = r.mat("Lion festival red soft cloth", "C75353", 0.92)
    coral = r.mat("Lion festival parrot red border", "E16C5E", 0.88)
    gold = r.mat("Lion gold plush rosette", "E7A84E", 0.91)
    honey = r.mat("Lion honey rosette highlights", "F7C063", 0.91)
    pale = r.mat("Lion embroidered sun-yellow edge", "FFE499", 0.88)
    jewel = r.mat("Lion forehead jade bead", "71B6A0", 0.67, 0.25)
    _hood(r, "Red lion festival padded hood", red, coral, crest=0.025)
    for i in range(16):
        a = (i + 0.12) * tau / 16
        x = 0.454 * cos(a)
        z = 0.681 + 0.334 * sin(a)
        y = -0.517 + 0.59 * x * x + 1.29 * max(z - 0.58, 0.0) ** 2
        r.ellipsoid("Large rounded lion mane scallop", (x, y + 0.029, z),
                    (0.113, 0.070, 0.093), gold if i % 3 else honey,
                    segments=20, rotation=(0, -a, 0))
        r.ellipsoid("Raised warm rosette inset", (x, y - 0.031, z),
                    (0.072, 0.021, 0.056), honey, segments=16, rotation=(0, -a, 0))
    for side in (-1, 1):
        r.ellipsoid("Lion rounded red ear sleeve", (side * 0.295, -0.111, 1.141),
                    (0.115, 0.080, 0.118), red, rotation=(0, side * 0.26, 0), segments=22)
        r.ellipsoid("Lion soft ochre ear inset", (side * 0.311, -0.173, 1.164),
                    (0.082, 0.035, 0.083), gold, rotation=(0, side * 0.29, 0), segments=20)
        r.ellipsoid("Lion forehead satin brow drop", (side * 0.122, -0.308, 1.052),
                    (0.077, 0.029, 0.022), pale, rotation=(0, -side * 0.52, 0), segments=16)
        r.ellipsoid("Lion red satin pompom", (side * 0.185, -0.517, 0.340),
                    (0.052, 0.035, 0.050), coral, segments=18)
    r.ellipsoid("Lion forehead red rosette center", (0, -0.337, 1.058),
                (0.104, 0.063, 0.081), red, segments=22)
    r.ellipsoid("Gold round inset on lion forehead", (0, -0.390, 1.060),
                (0.073, 0.024, 0.059), pale, segments=20)
    r.ellipsoid("Oval jade bead on lion forehead", (0, -0.407, 1.061),
                (0.045, 0.019, 0.040), jewel, segments=20)
    _cloth(r, "Short red lion festival collar", [
        (0.266, 0.067, 0.539), (0.291, 0.134, 0.547),
        (0.338, 0.223, 0.550), (0.384, 0.262, 0.542),
    ], red, honey)
    r.ellipsoid("Festive golden bell clasp", (0, -0.558, 0.318),
                (0.056, 0.033, 0.053), honey, segments=20)
    r.curve("Dark embossed lion bell smile", [(-0.026, -0.581, 0.311),
            (0, -0.592, 0.300), (0.026, -0.581, 0.311)], 0.005, red)
