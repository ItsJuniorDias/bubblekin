"""Christmas wearables fitted to Bubbles' 1.20 m standing pose."""

from math import cos, hypot, pi, sin, tau

from outfit_market import _round_profile
from outfits import _cloth, _side_ribbon


def build(r, item):
    designs = {
        "santaPaws": _santa,
        "hollyReindeer": _reindeer,
        "snowflakeElf": _elf,
    }
    designs[item](r)


def _tapered_shape(r, name, profile, paint):
    """Sweep oval sections along a bent felt tip or a rounded antler tine."""
    segments = 24
    vertices = []
    for index, (x, y, z, width, depth) in enumerate(profile):
        before = profile[max(0, index - 1)]
        after = profile[min(len(profile) - 1, index + 1)]
        dx, dz = after[0] - before[0], after[2] - before[2]
        length = hypot(dx, dz)
        for segment in range(segments):
            angle = tau * segment / segments
            across = width * cos(angle) / length
            vertices.append((x + dz * across, y + depth * sin(angle), z - dx * across))
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(profile) - 1):
        for segment in range(segments):
            a = row * segments + segment
            b = row * segments + (segment + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    r.mesh(name, vertices, faces, paint, smooth=True)


def _santa(r):
    red = r.mat("Santa cherry-red felt", "C73347", 0.93)
    shadow = r.mat("Santa cranberry backing", "922F42", 0.92)
    fur = r.mat("Santa vanilla-white fleece", "FFF0DC", 0.96)
    leather = r.mat("Santa cocoa belt leather", "543A47", 0.87)
    gold = r.mat("Santa brushed brass hardware", "F3BD60", 0.60, 0.25)

    _tapered_shape(r, "Plush Santa cap with folded tip", [
        (0.000, -0.105, 1.041, 0.203, 0.158),
        (0.000, -0.103, 1.102, 0.201, 0.152),
        (-0.016, -0.096, 1.179, 0.174, 0.132),
        (-0.051, -0.099, 1.246, 0.124, 0.109),
        (-0.105, -0.112, 1.290, 0.079, 0.078),
        (-0.176, -0.144, 1.296, 0.054, 0.060),
        (-0.231, -0.188, 1.270, 0.035, 0.042),
        (-0.272, -0.226, 1.215, 0.019, 0.023),
    ], red)
    _round_profile(r, "Rolled fleece Santa brim", [
        (1.002, 0.167), (1.009, 0.190), (1.025, 0.210), (1.047, 0.215),
        (1.067, 0.210), (1.079, 0.195), (1.080, 0.176),
    ], -0.104, 0.78, fur)
    pom = r.empty("Soft Santa cap pompom", (-0.285, -0.237, 1.201))
    r.ellipsoid("Fleece pompom core", (0, 0, 0), (0.055, 0.050, 0.052), fur, parent=pom)
    for i in range(6):
        angle = i * tau / 6
        r.ellipsoid("Subtle pompom tuft", (0.033 * cos(angle), -0.022, 0.031 * sin(angle)),
                    (0.024, 0.030, 0.023), fur, parent=pom, segments=12)

    _cloth(r, "Santa fitted coat", [
        (0.140, 0.209, 0.444), (0.190, 0.301, 0.497), (0.272, 0.342, 0.536),
        (0.361, 0.349, 0.551), (0.428, 0.308, 0.545), (0.466, 0.247, 0.537),
    ], red, shadow)
    collar = [(-0.244, -0.494, 0.461), (-0.166, -0.530, 0.424),
              (-0.082, -0.551, 0.407), (0, -0.558, 0.404),
              (0.082, -0.551, 0.407), (0.166, -0.530, 0.424), (0.244, -0.494, 0.461)]
    r.curve("Rolled fleece coat collar", collar, 0.028, fur)
    r.curve("Santa coat fleece placket", [(0, -0.456, 0.151), (0, -0.509, 0.194),
            (0, -0.553, 0.293), (0, -0.560, 0.396)], 0.019, fur)
    _cloth(r, "Santa cocoa leather belt", [
        (0.239, 0.325, 0.538), (0.261, 0.340, 0.547),
        (0.292, 0.344, 0.557), (0.311, 0.347, 0.560),
    ], leather)
    for side in (-1, 1):
        r.curve("Leather belt fitted around the waist", [
            (side * 0.319, -0.452, 0.273), (side * 0.455, -0.267, 0.274),
            (side * 0.541, 0.004, 0.275), (side * 0.462, 0.276, 0.279),
            (side * 0.263, 0.450, 0.287), (0, 0.507, 0.286),
        ], 0.023, leather)
    r.box("Rounded brass belt buckle", (0, -0.563, 0.275), (0.143, 0.030, 0.096), gold, 0.019)
    r.box("Belt leather inset", (0, -0.579, 0.276), (0.091, 0.006, 0.052), leather, 0.009)
    r.box("Rounded brass buckle pin", (0.022, -0.585, 0.276), (0.060, 0.009, 0.012), gold, 0.004)
    r.ellipsoid("Santa's upper brass button", (0, -0.580, 0.350),
                (0.020, 0.009, 0.019), gold, segments=16)


def _reindeer(r):
    antler = r.mat("Reindeer pecan velvet antlers", "A7704F", 0.91)
    leather = r.mat("Reindeer dark suede headband", "78533D", 0.91)
    red = r.mat("Reindeer candy-red nose and berries", "DC3F50", 0.38, 0.32)
    pine = r.mat("Reindeer fir-green scarf", "397457", 0.92)
    moss = r.mat("Reindeer holly leaf green", "4A925B", 0.88)
    rib = r.mat("Reindeer knitted mint welting", "81BA80", 0.91)
    gold = r.mat("Reindeer golden bell", "F7BE64", 0.60, 0.26)

    r.curve("Hidden reindeer cap band", [(-0.259, -0.125, 1.039), (-0.128, -0.146, 1.056),
            (0, -0.158, 1.039), (0.125, -0.142, 1.055), (0.255, -0.122, 1.040)], 0.028, leather)
    for side in (-1, 1):
        _tapered_shape(r, "Rounded reindeer antler beam", [
            (side * 0.177, -0.084, 1.027, 0.053, 0.048),
            (side * 0.188, -0.082, 1.106, 0.049, 0.044),
            (side * 0.212, -0.070, 1.197, 0.044, 0.038),
            (side * 0.255, -0.054, 1.280, 0.035, 0.029),
            (side * 0.294, -0.043, 1.342, 0.027, 0.024),
            (side * 0.299, -0.044, 1.373, 0.019, 0.018),
            (side * 0.292, -0.044, 1.393, 0.004, 0.004),
        ], antler)
        _tapered_shape(r, "Inward fork of the reindeer antler", [
            (side * 0.216, -0.099, 1.200, 0.035, 0.030),
            (side * 0.169, -0.111, 1.237, 0.032, 0.027),
            (side * 0.135, -0.111, 1.282, 0.021, 0.021),
            (side * 0.131, -0.110, 1.312, 0.015, 0.014),
            (side * 0.138, -0.108, 1.333, 0.004, 0.004),
        ], antler)
        _tapered_shape(r, "Outward fork of the reindeer antler", [
            (side * 0.252, -0.065, 1.260, 0.029, 0.026),
            (side * 0.309, -0.068, 1.270, 0.026, 0.023),
            (side * 0.349, -0.067, 1.297, 0.021, 0.019),
            (side * 0.366, -0.065, 1.326, 0.015, 0.014),
            (side * 0.364, -0.063, 1.348, 0.004, 0.004),
        ], antler)
    r.ellipsoid("Polished red reindeer button nose", (0, -0.501, 0.613),
                (0.052, 0.035, 0.037), red, segments=24)
    for x, z, angle in ((-0.238, 1.085, -0.53), (-0.163, 1.086, 0.51)):
        r.ellipsoid("Holly leaf at the antler base", (x, -0.158, z), (0.028, 0.014, 0.059),
                    moss, rotation=(0, angle, 0), segments=18)
    for x, z in ((-0.211, 1.067), (-0.184, 1.070), (-0.196, 1.048)):
        r.ellipsoid("Tiny scarlet holly berry", (x, -0.181, z),
                    (0.017, 0.012, 0.017), red, segments=14)

    _side_ribbon(r, "Reindeer knitted scarf wrap", pine, z=0.436, front_x=0.311, front_y=-0.460)
    _cloth(r, "Reindeer folded green scarf", [
        (0.342, 0.244, 0.548), (0.361, 0.299, 0.551),
        (0.413, 0.328, 0.549), (0.454, 0.315, 0.535),
    ], pine, rib)
    r.box("Short hanging scarf tail", (0.180, -0.501, 0.310),
          (0.135, 0.042, 0.197), pine, 0.019, rotation=(0, -0.29, 0.18))
    r.curve("Bright ribbed scarf stripe", [(0.143, -0.533, 0.251),
            (0.192, -0.529, 0.263), (0.257, -0.513, 0.282)], 0.011, rib)
    r.ellipsoid("Jingle bell at the scarf clasp", (0, -0.562, 0.367),
                (0.046, 0.033, 0.047), gold, segments=22)
    r.curve("Jingle bell opening", [(-0.028, -0.586, 0.356),
            (0, -0.594, 0.348), (0.028, -0.586, 0.356)], 0.006, leather)


def _snowflake(r, center, radius, paint):
    x, y, z = center
    for ray in range(6):
        angle = ray * tau / 6 + pi / 2
        tip = (x + radius * cos(angle), y, z + radius * sin(angle))
        r.curve("Embroidered snowflake spoke", [center, tip], 0.0045, paint)
        root = (x + radius * 0.55 * cos(angle), y, z + radius * 0.55 * sin(angle))
        for side in (-1, 1):
            branch = angle + side * 0.73
            end = (root[0] + radius * 0.29 * cos(branch), y, root[2] + radius * 0.29 * sin(branch))
            r.curve("Embroidered snowflake branch", [root, end], 0.0035, paint)


def _elf(r):
    felt = r.mat("Elf evergreen felt", "39846C", 0.92)
    hem = r.mat("Elf deep green velvet welt", "286254", 0.89)
    mint = r.mat("Elf pale mint collar", "C7E5BC", 0.93)
    ivory = r.mat("Elf ice-white embroidery", "E5F8EE", 0.94)
    gold = r.mat("Elf apricot brass bell", "F0C467", 0.61, 0.25)

    _tapered_shape(r, "Curled evergreen elf cap", [
        (0.000, -0.096, 1.047, 0.201, 0.141),
        (0.001, -0.097, 1.094, 0.198, 0.139),
        (0.010, -0.087, 1.161, 0.161, 0.116),
        (0.055, -0.067, 1.223, 0.128, 0.093),
        (0.127, -0.054, 1.278, 0.078, 0.066),
        (0.207, -0.052, 1.321, 0.048, 0.049),
        (0.281, -0.067, 1.340, 0.030, 0.035),
        (0.332, -0.077, 1.325, 0.018, 0.022),
    ], felt)
    _round_profile(r, "Velvet band of the elf cap", [
        (1.008, 0.154), (1.016, 0.197), (1.031, 0.217),
        (1.058, 0.216), (1.078, 0.202), (1.081, 0.183),
    ], -0.100, 0.74, hem)
    brim = [(0.211 * cos(i * tau / 24), -0.100 + 0.154 * sin(i * tau / 24),
             1.029 + 0.004 * cos(i * tau / 8)) for i in range(24)]
    r.curve("Gold braid around elf cap brim", brim, 0.007, gold, cyclic=True)
    r.ellipsoid("Dark green embroidered badge backing", (-0.023, -0.222, 1.139),
                (0.058, 0.020, 0.057), hem, segments=22)
    _snowflake(r, (-0.023, -0.245, 1.139), 0.043, ivory)
    r.ellipsoid("Little golden bell on elf cap tip", (0.347, -0.086, 1.301),
                (0.038, 0.032, 0.041), gold, segments=20)
    r.curve("Dark slit across cap bell", [(0.325, -0.109, 1.288),
            (0.346, -0.119, 1.281), (0.369, -0.109, 1.288)], 0.0045, hem)

    _cloth(r, "Elf's spruce-green velvet tunic", [
        (0.169, 0.230, 0.467), (0.206, 0.305, 0.505), (0.298, 0.330, 0.546),
        (0.377, 0.338, 0.553), (0.455, 0.316, 0.540),
    ], felt, hem)
    _side_ribbon(r, "Mint collar around the elf tunic", mint, z=0.448, front_x=0.305, front_y=-0.451)
    points = [(-0.301, -0.457, 0.453), (-0.214, -0.516, 0.448), (-0.104, -0.550, 0.444),
              (0, -0.561, 0.443), (0.104, -0.550, 0.444), (0.214, -0.516, 0.448),
              (0.301, -0.457, 0.453)]
    for index in (0, 2, 4):
        left, middle, right = points[index:index + 3]
        tip = (middle[0], middle[1] - 0.016, 0.349 if index == 2 else 0.369)
        flap = r.mesh("Pointed elf collar flap", [left, tip, right, middle], [(0, 1, 3), (1, 2, 3)], mint)
        lining = flap.modifiers.new("Soft woven collar thickness", "SOLIDIFY")
        lining.thickness = 0.013
        r.curve("Mint piping around collar point", [left, tip, right], 0.009, mint)
        r.ellipsoid("Brass bead at the collar tip", (tip[0], tip[1] - 0.010, tip[2]),
                    (0.018, 0.012, 0.018), gold, segments=15)
    r.ellipsoid("Gold tunic closure", (0, -0.553, 0.288), (0.022, 0.013, 0.022), gold, segments=16)
    r.ellipsoid("Gold tunic closure", (0, -0.529, 0.222), (0.022, 0.013, 0.022), gold, segments=16)
