import FreeCAD as App
import Part
from FreeCAD import Vector as V

from coolrig import duct, fasteners, geom, params

P = params.derive(params.defaults())


def _orig_duct_bbox():
    ns = {"__name__": "rig"}
    exec(open("/Users/logan/Desktop/wip/cooltop/laptop_cooling_rig.FCMacro").read(), ns)
    doc = ns["build"]()
    bb = doc.Duct.Shape.BoundBox
    App.closeDocument(doc.Name)
    return bb


def test_duct_valid_single_solid():
    s = duct.duct(P)
    assert s.isValid() and len(s.Solids) == 1, len(s.Solids)


def test_duct_matches_original_envelope():
    a, b = duct.duct(P).BoundBox, _orig_duct_bbox()
    for k in ("XMin", "XMax", "ZMin", "ZMax", "YMax"):
        assert abs(getattr(a, k) - getattr(b, k)) < 1, (k, getattr(a, k), getattr(b, k))


def test_fan_screw_heads_counterbored():
    s = duct.duct(P)
    h = P["fan120_hole"] / 2
    x, z = P["duct_cx"] + h, P["fz_a"] + h
    probe = Part.makeCylinder(4, 0.8, V(x, P["y_back"], z), V(0, 1, 0))
    assert s.common(probe).Volume < 0.5  # head pocket is empty


def test_duct_joints_fit_bolt():
    fasteners.reset()
    duct.duct(P)
    js = fasteners.joints()
    assert len(js) == 2, js
    for j in js:
        assert j["clamp"] + P["nut_t"] <= P["bolt_len"], j


def test_pedestals_under_tabs():
    s = duct.duct(P)
    for x, y in duct.pedestal_xy(P):
        assert s.isInside(V(x + 4, y, P["duct_bot"] + 1), 0.01, True)  # tab material next to the hole
