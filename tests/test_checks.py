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


def test_bed_limit_is_265():
    assert checks.fits_bed(Part.makeBox(265, 10, 10))[0]
    assert not checks.fits_bed(Part.makeBox(266, 10, 10))[0]


def test_report_totals_by_material():
    import contextlib
    import io
    a = Part.makeBox(20, 20, 20)
    b = Part.makeBox(20, 20, 20, V(0, 0, 0.01))
    b.translate(V(40, 0, 0))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        checks.report({"A": a, "B": b}, materials={"B": "TPU"})
    out = buf.getvalue()
    assert f"PETG ~{checks.grams(a):.0f} g" in out, out
    assert f"TPU ~{checks.grams(b, density=checks.TPU):.0f} g" in out, out
