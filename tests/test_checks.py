import Part
from FreeCAD import Vector as V

from tools import checks


def test_grams_box():
    # 20 mm cube: shell 2400*1.2 = 2880, core (8000-2880)*0.15 = 768 -> 3648 mm3 PETG
    g = checks.grams(Part.makeBox(20, 20, 20))
    assert abs(g - 3648 * 1.27e-3) < 0.05, g


def test_overhang_box_on_bed():
    assert checks.overhang_area(Part.makeBox(10, 10, 10)) < 0.01


def test_overhang_floating_box():
    a = checks.overhang_area(Part.makeBox(10, 10, 10, V(0, 0, 5)))
    assert abs(a - 100) < 1, a


def test_overhang_45_wedge():
    # 45 deg chamfered underside: triangle prism, apex down at z=5
    pts = [V(0, 0, 15), V(10, 0, 15), V(5, 0, 10), V(0, 0, 15)]
    w = Part.Face(Part.makePolygon(pts)).extrude(V(0, 10, 0))
    assert checks.overhang_area(w, max_deg=46) < 0.01
