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
    inner = [v for v in lid.Vertexes if v.X > P["lid_len"] - 1]
    assert any(abs(v.Y - P["base_t"]) < 0.2 for v in inner), [v.Point for v in inner]


def test_footprint_contains_laptop():
    r = geom.references(P)
    lap = r["LaptopBase"].fuse(r["LaptopLid"])
    band = geom.box(-50, 400, -100, 200, P["z_lap"], P["z_lap"] + 10)
    lap = lap.common(band)
    fp = geom.footprint(P, 1, P["z_lap"], P["z_lap"] + 10)
    assert abs(fp.common(lap).Volume - lap.Volume) < 0.01 * lap.Volume


def test_references_have_the_real_laptop():
    r, zl = geom.references(P), P["z_lap"]
    feet = r["LaptopFeet"]
    assert len(feet.Solids) == 4
    assert abs(feet.BoundBox.YMin + P["foot_h"]) < 0.01 and abs(feet.BoundBox.YMax) < 0.01
    assert abs((feet.BoundBox.ZMin + feet.BoundBox.ZMax) / 2 - zl - P["lap_w"] / 2) < 0.01  # same top and bottom
    assert abs(r["LaptopHinge"].BoundBox.YMax - 25.5) < 0.01
    assert r["LaptopHinge"].common(r["LaptopLid"]).Volume < 1
    assert r["UsbPlug"].BoundBox.ZMin <= zl - P["plug_len"] - 20  # plug, then cable


def test_joint_registry():
    fasteners.reset()
    fasteners.joint("x", 12)
    fasteners.joint("y", 12, 21)
    assert [(j["name"], j["clamp"], j["depth"]) for j in fasteners.joints()] == [("x", 12, None), ("y", 12, 21)]
    fasteners.reset()
