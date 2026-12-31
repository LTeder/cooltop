import os

import FreeCAD as App
import Part
from FreeCAD import Vector as V

from coolrig import duct, fasteners, geom, params
from coolrig.assemble import ROOT

P = params.derive(params.defaults())


def _orig_duct_bbox():
    ns = {"__name__": "rig"}
    exec(open(os.path.join(ROOT, "laptop_cooling_rig.FCMacro")).read(), ns)
    doc = ns["build"]()
    bb = doc.Duct.Shape.BoundBox
    App.closeDocument(doc.Name)
    return bb


def test_duct_valid_single_solid():
    s = duct.duct(P)
    assert s.isValid() and len(s.Solids) == 1, len(s.Solids)


def test_duct_matches_original_envelope():
    a, b = duct.duct(P).BoundBox, _orig_duct_bbox()
    for k in ("ZMin", "ZMax", "YMax", "YMin"):
        assert abs(getattr(a, k) - getattr(b, k)) < 1, (k, getattr(a, k), getattr(b, k))
    assert abs(a.XMin - (P["duct_cx"] - P["duct_iw"] / 2 - P["wall"] - duct.LUG_W - 0.5)) < 1  # lugs stick out sideways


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
    assert len(js) == 2 and all(j["name"] == "duct lug" for j in js), js
    for j in js:
        assert j["clamp"] + P["nut_t"] <= P["bolt_len"], j


def test_duct_bolts_do_not_bottom_out():
    fasteners.reset()
    duct.duct(P)
    for j in fasteners.joints():
        assert j["depth"] >= P["bolt_len"], j


def test_flange_clears_rubber_feet():
    foam = geom.box(P["duct_cx"] - P["mouth_w"] / 2 - P["lip_w"], P["duct_cx"] + P["mouth_w"] / 2 + P["lip_w"],
                    P["y_mouth"], 0, P["z_lap"], P["z_lap"] + P["lap_w"])
    feet = geom.references(P)["LaptopFeet"]
    assert duct.duct(P).common(feet).Volume < 0.1 and foam.common(feet).Volume < 0.1


def test_mouth_covers_the_intake():
    """Intake slots: x 106 to 200 from the front edge, z 26 to 332 from the bottom edge (photo)."""
    x0, x1 = P["duct_cx"] - P["mouth_w"] / 2, P["duct_cx"] + P["mouth_w"] / 2
    z0, z1 = P["duct_cz"] - P["mouth_h"] / 2, P["duct_cz"] + P["mouth_h"] / 2
    share = (min(x1, 200) - max(x0, 106)) * (min(z1, 332) - max(z0, 26)) / ((200 - 106) * (332 - 26))
    assert share > 0.75, share


def test_lugs_flush_with_back_face():
    s = duct.duct(P)
    for x, z in duct.lug_bolts(P):
        assert s.isInside(V(x + 5, P["y_back"] + 1, z), 0.01, True)  # lug material beside the bolt
        assert P["duct_bot"] < z < P["duct_bot"] + duct.LUG_H


def test_duct_prints_flat_on_back():
    s = duct.duct(P)
    assert abs(s.optimalBoundingBox().YMin - P["y_back"]) < 0.01
    flat = sum(f.Area for f in s.Faces if f.Surface.TypeId == "Part::GeomPlane"
               and abs(f.BoundBox.YMax - P["y_back"]) < 0.01 and abs(f.BoundBox.YMin - P["y_back"]) < 0.01)
    assert flat > 10000, flat


def test_duct_has_cable_exit():
    s = duct.duct(P)
    ox0, oz0, w = P["duct_cx"] - P["duct_iw"] / 2 - P["wall"], P["duct_bot"], P["wall"]
    y = duct.cable_y(P) + 5
    probe = geom.box(ox0 - 2, ox0 + w + 2, y - 1, y + 1, oz0 + 0.5, oz0 + w - 0.5)
    assert s.common(probe).Volume < 0.01, s.common(probe).Volume
