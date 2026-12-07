"""Original storybook costumes on Bubbles' 1.20 m standing fit, facing negative Y."""

from math import cos, sin, tau

from outfit_market import _emblem, _hood, _round_profile
from outfits import _cloth, _side_ribbon


def build(r, item):
    designs = {
        "sailorCaptain": _sailor_captain,
        "desertFox": _desert_fox,
        "lanternWitch": _lantern_witch,
    }
    designs[item](r)


def _sailor_captain(r):
    navy = r.mat("Captain ink-blue twill", "334D71", 0.87)
    ivory = r.mat("Captain sun-bleached ivory", "FBEDCC", 0.83)
    blue = r.mat("Captain harbour blue", "5D7993", 0.91)
    gold = r.mat("Captain brass piping", "E4AA54", 0.63, 0.30)
    red = r.mat("Captain signal red cotton", "C75350", 0.90)

    _round_profile(r, "Captain woven hat crown", [
        (1.025, 0.156), (1.046, 0.198), (1.077, 0.223), (1.114, 0.227),
        (1.158, 0.216), (1.184, 0.186), (1.191, 0.107), (1.192, 0.012),
    ], -0.099, 0.73, ivory)
    _round_profile(r, "Captain deep navy hat band", [
        (1.023, 0.155), (1.031, 0.207), (1.052, 0.221), (1.076, 0.218),
    ], -0.100, 0.74, navy)
    r.ellipsoid("Captain projecting curved visor", (0, -0.226, 1.042),
                (0.216, 0.116, 0.021), navy, rotation=(-0.12, 0, 0), segments=28)
    r.curve("Captain's visor braid", [
        (-0.196, -0.271, 1.054), (-0.132, -0.307, 1.059),
        (0, -0.321, 1.066), (0.132, -0.307, 1.059), (0.196, -0.271, 1.054),
    ], 0.010, gold)
    r.ellipsoid("Captain's front cloth badge", (0, -0.257, 1.122),
                (0.058, 0.020, 0.049), navy, segments=22)
    r.curve("Brass anchor shank and crossbar", [(0, -0.280, 1.149), (0, -0.280, 1.099)], 0.007, gold)
    r.curve("Brass anchor crossbar", [(-0.016, -0.280, 1.130), (0.016, -0.280, 1.130)], 0.007, gold)
    r.curve("Brass anchor flukes", [(-0.031, -0.276, 1.117), (-0.021, -0.282, 1.101),
            (0, -0.283, 1.094), (0.021, -0.282, 1.101), (0.031, -0.276, 1.117)], 0.006, gold)
    r.ellipsoid("Brass anchor eyelet", (0, -0.279, 1.151), (0.013, 0.008, 0.013),
                gold, segments=14)

    _cloth(r, "Captain's fitted navy jacket", [
        (0.138, 0.248, 0.423), (0.202, 0.314, 0.495), (0.308, 0.362, 0.540),
        (0.399, 0.360, 0.548), (0.467, 0.310, 0.537),
    ], navy, blue)
    _side_ribbon(r, "Captain's woven neckerchief tie", red,
                 z=0.461, front_x=0.296, front_y=-0.453)
    for side in (-1, 1):
        r.curve("Ivory sailor lapel", [(side * 0.281, -0.479, 0.452),
                (side * 0.177, -0.516, 0.404), (side * 0.062, -0.555, 0.354)], 0.020, ivory)
        r.ellipsoid("Captain gold jacket clasp", (side * 0.156, -0.529, 0.253),
                    (0.025, 0.010, 0.025), gold, segments=16)
        r.box("Captain scarf pennant", (side * 0.037, -0.549, 0.302),
              (0.049, 0.023, 0.106), red, 0.013, rotation=(0, side * 0.29, 0))
    r.ellipsoid("Captain neckerchief knot", (0, -0.569, 0.365),
                (0.062, 0.020, 0.031), red, segments=18)


def _fox_ear(r, side, rust):
    rings = [
        (0.251, -0.031, 0.974, 0.072, 0.084), (0.291, -0.025, 1.008, 0.123, 0.111),
        (0.332, -0.020, 1.060, 0.141, 0.133), (0.369, -0.022, 1.119, 0.130, 0.124),
        (0.389, -0.028, 1.179, 0.097, 0.101), (0.418, -0.047, 1.242, 0.036, 0.050),
        (0.429, -0.056, 1.269, 0.009, 0.012), (0.434, -0.059, 1.274, 0.005, 0.006),
    ]
    count = 20
    vertices = [(side * x + width * cos(tau * i / count), y + depth * sin(tau * i / count), z)
                for x, y, z, width, depth in rings for i in range(count)]
    faces = [tuple(reversed(range(count)))]
    for row in range(len(rings) - 1):
        for i in range(count):
            a, b = row * count + i, row * count + (i + 1) % count
            faces.append((a, b, b + count, a + count))
    faces.append(tuple(range(len(vertices) - count, len(vertices))))
    r.mesh("Swept fox ear sleeve", vertices, faces, rust, smooth=True)


def _desert_fox(r):
    rust = r.mat("Fox baked-clay fleece", "BD6B47", 0.95)
    suede = r.mat("Fox saddle suede", "A3533E", 0.91)
    cream = r.mat("Fox oat cream lining", "F4D8AF", 0.95)
    coral = r.mat("Fox pale terracotta ear velvet", "DE956C", 0.92)
    teal = r.mat("Fox dusty oasis scarf", "649A92", 0.91)
    metal = r.mat("Fox traveller's copper finding", "D3A25F", 0.65, 0.26)

    _hood(r, "Dune fox open-face hood", rust, cream, crest=0.027)
    for side in (-1, 1):
        _fox_ear(r, side, rust)
        r.ellipsoid("Cream fox ear lining", (side * 0.369, -0.143, 1.119),
                    (0.068, 0.035, 0.123), cream, rotation=(0.17, side * 0.43, 0), segments=20)
        r.ellipsoid("Warm fox ear inset", (side * 0.368, -0.171, 1.115),
                    (0.038, 0.009, 0.077), coral, rotation=(0.17, side * 0.43, 0), segments=16)
        r.ellipsoid("Fox cheek ruff", (side * 0.397, -0.310, 0.622),
                    (0.083, 0.034, 0.037), cream, rotation=(0, side * 0.29, 0), segments=18)
        r.ellipsoid("Lower fox cheek ruff", (side * 0.378, -0.332, 0.578),
                    (0.067, 0.034, 0.029), cream, rotation=(0, -side * 0.28, 0), segments=16)

    _cloth(r, "Dune fox travel vest", [
        (0.141, 0.234, 0.441), (0.188, 0.279, 0.477), (0.272, 0.340, 0.531),
        (0.362, 0.336, 0.549), (0.432, 0.299, 0.547),
    ], suede, rust)
    _side_ribbon(r, "Dune fox traveller scarf tie", teal, z=0.440, front_x=0.302, front_y=-0.451)
    _cloth(r, "Short oasis scarf", [
        (0.288, 0.019, 0.550), (0.350, 0.133, 0.558),
        (0.405, 0.242, 0.552), (0.447, 0.293, 0.538),
    ], teal, cream)
    r.ellipsoid("Explorer compass casing", (-0.081, -0.556, 0.380),
                (0.048, 0.023, 0.047), metal, segments=20)
    r.ellipsoid("Explorer compass dial", (-0.081, -0.574, 0.380),
                (0.033, 0.009, 0.032), cream, segments=16)
    _emblem(r, "Explorer compass rose", (-0.081, -0.586, 0.380), 0.029, teal,
            points=4, inset=0.29, tilt=-0.31)


def _witch_brim(r, felt, edge):
    segments = 36
    vertices = []
    for inner in (True, False):
        for i in range(segments):
            angle = tau * i / segments
            lift = 0 if inner else 0.025 * cos(2 * angle + 0.3) - 0.017 * sin(angle)
            width, depth = (0.102, 0.075) if inner else (0.300, 0.218)
            vertices.append((width * cos(angle), -0.094 + depth * sin(angle), 1.050 + lift))
    faces = [(i, i + segments, (i + 1) % segments + segments, (i + 1) % segments)
             for i in range(segments)]
    brim = r.mesh("Curved violet witch hat brim", vertices, faces, felt, smooth=True)
    lining = brim.modifiers.new("Bound felt thickness", "SOLIDIFY")
    lining.thickness = 0.018
    r.curve("Witch hat stitched brim", vertices[segments::2], 0.012, edge, cyclic=True)


def _witch_crown(r, felt):
    # The upper rings lean as the taper climbs, giving the crown a soft bent tip.
    rings = [
        (0.000, -0.092, 1.043, 0.208, 0.148),
        (0.003, -0.091, 1.100, 0.172, 0.128),
        (0.002, -0.071, 1.190, 0.124, 0.103),
        (-0.020, -0.042, 1.295, 0.090, 0.082),
        (-0.085, -0.029, 1.373, 0.064, 0.058),
        (-0.174, -0.030, 1.405, 0.046, 0.040),
        (-0.251, -0.058, 1.383, 0.025, 0.026),
        (-0.271, -0.069, 1.348, 0.008, 0.012),
    ]
    segments = 30
    vertices = [
        (x + width * cos(tau * i / segments), y + depth * sin(tau * i / segments), z)
        for x, y, z, width, depth in rings
        for i in range(segments)
    ]
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(rings) - 1):
        for i in range(segments):
            a, b = row * segments + i, row * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    r.mesh("Bent lantern witch hat crown", vertices, faces, felt, smooth=True)


def _lantern_witch(r):
    felt = r.mat("Lantern witch damson felt", "695586", 0.95)
    plum = r.mat("Lantern witch plum velvet", "4F406A", 0.94)
    thread = r.mat("Lantern witch lilac welt", "9B81AF", 0.92)
    copper = r.mat("Lantern witch cinnamon collar", "AD6658", 0.91)
    gold = r.mat("Lantern witch antique brass", "C78F51", 0.69, 0.28)
    glass = r.mat("Lantern witch amber shade", "F6BD62", 0.62, 0.29, 0.13)
    flame = r.mat("Lantern witch warm ember", "FFE0A2", 0.68, 0.23, 0.28)

    _witch_brim(r, felt, thread)
    _witch_crown(r, felt)
    _round_profile(r, "Cinnamon witch hat band", [
        (1.052, 0.208), (1.060, 0.201), (1.092, 0.185), (1.101, 0.180),
    ], -0.092, 0.74, copper)
    r.box("Brass witch hat buckle", (0.021, -0.242, 1.084),
          (0.075, 0.026, 0.055), gold, 0.013)
    r.box("Recessed plum buckle center", (0.021, -0.258, 1.084),
          (0.041, 0.010, 0.026), plum, 0.007)
    _emblem(r, "Little hat ember", (0.067, -0.243, 1.161), 0.035, flame,
            points=4, inset=0.35, tilt=-0.20)

    _cloth(r, "Lantern witch velvet cape front", [
        (0.130, 0.306, 0.462), (0.198, 0.361, 0.510), (0.269, 0.362, 0.543),
        (0.354, 0.335, 0.551), (0.444, 0.304, 0.544),
    ], plum, thread)
    _side_ribbon(r, "Lantern witch copper cape tie", copper, z=0.444, front_x=0.302, front_y=-0.453)
    _cloth(r, "Warm cinnamon cape collar", [
        (0.335, 0.067, 0.558), (0.377, 0.166, 0.554), (0.435, 0.310, 0.545),
        (0.454, 0.312, 0.536),
    ], copper, gold)
    lantern = r.empty("Amber lantern charm", (0.202, -0.550, 0.329))
    lantern.rotation_euler.y = -0.14
    r.curve("Lantern charm arched hook", [(-0.023, 0, 0.047), (-0.021, 0, 0.073),
            (0, 0, 0.081), (0.021, 0, 0.073), (0.023, 0, 0.047)], 0.008, gold, parent=lantern)
    r.box("Amber glass lantern body", (0, 0, 0), (0.086, 0.036, 0.093), glass, 0.020, parent=lantern)
    r.box("Lantern brass top", (0, -0.005, 0.050), (0.100, 0.046, 0.022), gold, 0.007, parent=lantern)
    r.box("Lantern brass foot", (0, -0.005, -0.050), (0.100, 0.046, 0.022), gold, 0.007, parent=lantern)
    r.ellipsoid("Soft lantern ember", (0, -0.025, -0.005),
                (0.017, 0.010, 0.026), flame, parent=lantern, segments=12)
    for side in (-1, 1):
        r.box("Lantern brass corner", (side * 0.040, -0.016, 0),
              (0.010, 0.013, 0.083), gold, 0.004, parent=lantern)
