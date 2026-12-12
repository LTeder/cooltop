from FreeCAD import Vector as V

from coolrig import base, duct, geom, params, towers, tpu
from tools import checks

P = params.derive(params.defaults())
_C = {}


def _b():
    if "b" not in _C:
        _C["b"] = base.base(P)
    return _C["b"]


def test_towers_valid_fit_socket():
    for i, f in enumerate(base.socket_frames(P)):
        t = towers.tower(P, i)
        assert t.isValid() and len(t.Solids) == 1
        assert checks.fits_bed(t)[0]
        assert t.common(_b()).Volume < 1, t.common(_b()).Volume
        assert abs(t.optimalBoundingBox().ZMin - P["z_lap"]) < 0.1


def test_tower_height():
    t = towers.tower(P, 0)
    assert abs(t.optimalBoundingBox().ZMax - P["post_top"]) < 1


def test_tower_nut_slots_line_up_with_base_holes():
    for i, f in enumerate(base.socket_frames(P)):
        t = towers.tower(P, i)
        uc = f["u"] + P["tower_w"] / 2
        v = f["v"] + P["tower_t"] + P["tower_web"] - duct.NUT_SEAT - P["nut_t"] / 2
        for zz in (P["z_lap"] + 6, P["z_lap"] + P["socket_d"] - 6):
            pt = geom.lidframe(geom.box(uc - 0.5, uc + 0.5, v - 0.5, v + 0.5, zz - 0.5, zz + 0.5), P)
            assert t.common(pt).Volume < 0.01, (i, zz)  # nut slot is empty there


def test_liners_thickness():
    L = tpu.liners(P)
    bb = L["LinerDuct"].optimalBoundingBox()
    assert abs(bb.YLength - P["liner_t"]) < 0.1, bb


def test_liners_clear_laptop_and_base():
    r = geom.references(P)
    for n, s in tpu.liners(P).items():
        assert s.isValid() and len(s.Solids) == 1, n
        assert s.common(_b()).Volume < 1, (n, s.common(_b()).Volume)
        for k in ("LaptopBase", "LaptopLid"):
            assert s.common(r[k]).Volume < 1, (n, k)


def test_feet_valid():
    F = tpu.feet(P)
    assert len(F) == 4
    for n, s in F.items():
        assert s.isValid() and len(s.Solids) == 1, n
        assert s.common(_b()).Volume < 1, n
        assert abs(s.optimalBoundingBox().ZMin + 2) < 0.1, n
