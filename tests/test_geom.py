import Part
from FreeCAD import Vector as V

from coolrig import fasteners, geom, params

P = params.derive(params.defaults())


def test_lid_front_gap():
    lid = geom.references(P)["LaptopLid"]
    front = min(lid.Vertexes, key=lambda v: (v.X, v.Y))
    assert abs(front.Y - (P["base_t"] + P["gap"])) < 0.2, front.Point


def test_lid_hinge():
    lid = geom.references(P)["LaptopLid"]
    inner = [v for v in lid.Vertexes if v.X > P["lap_d"] - 1]
    assert any(abs(v.Y - P["base_t"]) < 0.2 for v in inner), [v.Point for v in inner]


def test_footprint_contains_laptop():
    r = geom.references(P)
    lap = r["LaptopBase"].fuse(r["LaptopLid"])
    band = geom.box(-50, 400, -100, 200, P["z_lap"], P["z_lap"] + 10)
    lap = lap.common(band)
    fp = geom.footprint(P, 1, P["z_lap"], P["z_lap"] + 10)
    assert abs(fp.common(lap).Volume - lap.Volume) < 0.01 * lap.Volume


def test_nut_pocket_size():
    n = fasteners.nut_pocket(P, 0, 0, 0)
    assert abs(n.BoundBox.YLength - P["nut_af"]) < 0.05, n.BoundBox
    assert abs(n.BoundBox.ZLength - P["nut_t"]) < 0.05


def test_joint_registry():
    fasteners.reset()
    fasteners.joint("x", 12)
    assert fasteners.joints() == [{"name": "x", "clamp": 12}]
    fasteners.reset()
