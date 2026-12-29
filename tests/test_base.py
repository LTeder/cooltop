from FreeCAD import Vector as V

from coolrig import base, fasteners, geom, params
from tools import checks

P = params.derive(params.defaults())
_CACHE = {}


def _base():
    if "b" not in _CACHE:
        fasteners.reset()
        _CACHE["b"] = base.base(P)
        _CACHE["j"] = fasteners.joints()
    return _CACHE["b"]


def test_body_valid_fits_bed():
    s = base.body(P)
    assert s.isValid() and len(s.Solids) == 1, len(s.Solids)
    assert checks.fits_bed(s)[0], checks.fits_bed(s)[1]


def test_base_valid_fits_bed():
    s = _base()
    assert s.isValid() and len(s.Solids) == 1, len(s.Solids)
    assert checks.fits_bed(s)[0], checks.fits_bed(s)[1]


def test_base_clears_laptop():
    r = geom.references(P)
    for k in ("LaptopBase", "LaptopLid", "Fan92"):
        assert _base().common(r[k]).Volume < 1, k


def test_slot_gap():
    r = geom.references(P)
    band = geom.box(-50, 400, -200, 200, P["z_lap"] + 2, P["z_lap"] + P["rim_h"] - 2)
    for k in ("LaptopBase", "LaptopLid"):
        d = _base().common(band).distToShape(r[k].common(band))[0]
        assert abs(d - P["slot_gap"]) < 0.3, (k, d)


def test_exhaust_clear():
    assert _base().common(geom.exhaust(P)).Volume < 1


def test_nozzle_reaches_gap():
    x, xc = 80, P["gfan_cx"]
    y = P["base_t"] + P["gap"] * (1 - x / P["lap_d"]) / 2 + 4  # middle of the V
    probe = geom.box(xc - 2, xc + 2, y - 1, y + 1, P["z_lap"] - P["noz_h"] + 2, P["z_lap"] + 2)
    assert _base().common(probe).Volume < 0.5  # open air from fan to the gap


def test_overhang_reported():
    a = checks.overhang_area(_base())
    print(f"    base overhang area {a:.0f} mm2")
    assert a < 35000, a  # regression cap; deck underside is supported (see docs/design.md)


def test_base_joints_fit_bolt():
    _base()
    js = [j for j in _CACHE["j"] if j["name"] == "tower socket"]
    assert len(js) == 4, _CACHE["j"]
    for j in js:
        assert j["clamp"] + P["nut_t"] <= P["bolt_len"], j


def test_legs_merge_into_body():
    s = base.body(P)
    for x, y in ((20, -80), (230, 112)):
        assert s.isInside(V(x, y, 1), 0.01, True)  # feet are part of the one solid


def test_front_tie_slots_open_on_top():
    for y in (-30, -14):
        probe = geom.box(4.5, 6.5, y + 0.5, y + 3, P["z_lap"] - 20, P["z_lap"] + 0.5)
        assert _base().common(probe).Volume < 0.01, y


def test_barrel_anchor_through_floor():
    for x, y in base.barrel_anchor_xy(P):
        probe = geom.vcyl(x, y, P["deck_z"] - 1, P["z_lap"] + 1, 1.5)
        assert _base().common(probe).Volume < 0.01, (x, y)
