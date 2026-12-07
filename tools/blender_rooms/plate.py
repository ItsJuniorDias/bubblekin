"""The kitchen's two live dishes, made with the same profile and different glazes."""
from bath import turned_profile


def build(r, right=False):
    trim = r.mat("Seafoam glaze" if right else "Lilac glaze", "57B8A2" if right else "A788CF", 0.60)
    porcelain = r.mat("Warm porcelain", "FFF0D9", 0.69)
    turned_profile(r, "Plate · glazed foot and lip", (0, 0, 0), (
        (0.08, 0.0), (0.25, 0.0), (0.30, 0.012), (0.361, 0.035),
        (0.373, 0.060), (0.366, 0.083), (0.348, 0.091),
        (0.322, 0.082), (0.278, 0.047), (0.08, 0.043),
    ), 0.83, trim)
    turned_profile(r, "Plate · porcelain well", (0, 0, 0), (
        (0.08, 0.048), (0.254, 0.049), (0.31, 0.071), (0.302, 0.081),
        (0.27, 0.071), (0.08, 0.059),
    ), 0.83, porcelain)
