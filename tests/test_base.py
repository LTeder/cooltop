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
    for k in ("LaptopBase", "LaptopLid", "LaptopHinge", "LaptopFeet", "UsbPlug", "Fan92"):
        assert _base().common(r[k]).Volume < 1, k


def test_slot_gap():
    r = geom.references(P)
    band = geom.box(-50, 400, -200, 200, P["z_lap"] + 2, P["z_lap"] + P["rim_h"] - 2)
    for k in ("LaptopBase", "LaptopLid"):
        d = _base().common(band).distToShape(r[k].common(band))[0]
        assert abs(d - P["slot_gap"]) < 0.3, (k, d)


def test_exhaust_clear():
    assert _base().common(geom.exhaust(P)).Volume < 1


def test_side_exhaust_open():
    """The laptop stands on a vent: the deck under it must be open, and stay open further down."""
    assert base.vent_blocked(P, _base()) < 0.15, base.vent_blocked(P, _base())
    zl = P["z_lap"]
    under = geom.box(P["vent_x0"], P["x_rear"] - 13, 4, 14, zl - 60, zl - 13)
    assert _base().common(under).Volume < 1, _base().common(under).Volume


def test_window_bars_carry_the_laptop():
    zl = P["z_lap"]
    for x in base.WINDOW_BARS:
        assert _base().isInside(V(x, 9, zl - 1), 0.01, True), x
    front = geom.box(0, P["usb_x"] - 10, 1, P["base_t"] - 1, zl - 2, zl - 1)
    assert _base().common(front).Volume > 0.99 * front.Volume  # solid under the front half


def test_nothing_behind_the_hinge_edge():
    top = geom.box(P["lap_d"], 400, -200, 200, P["z_lap"] - base.BEAM_H, 600)
    assert _base().common(top).Volume < 1, _base().common(top).Volume


def test_plug_pocket_closed_to_the_nozzle():
    """A skin separates the USB pocket from the fan air."""
    zl = P["z_lap"]
    x = P["usb_x"] - base.PLUG_W / 2 - base.SKIN / 2
    assert _base().isInside(V(x, 9, zl - 25), 0.01, True)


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
