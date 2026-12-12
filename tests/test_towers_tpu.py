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
        v = f["v"] + P["clear"] / 2 + P["tower_t"] + P["tower_web"] - duct.NUT_SEAT - P["nut_t"] / 2
        for zz in base.socket_bolt_z(P):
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


def test_socket_bolts_spread():
    z = base.socket_bolt_z(P)
    assert z[1] - z[0] >= 15, z


def test_socket_inner_wall_kept():
    f = base.socket_frames(P)[0]
    uc = f["u"] + P["tower_w"] / 2
    v = P["lid_t"] + P["slot_gap"] + P["rim_t"] / 2  # the rim, behind the tower
    pt = geom.lidframe(geom.box(uc - 0.5, uc + 0.5, v - 0.5, v + 0.5, P["z_lap"] + 9.5, P["z_lap"] + 10.5), P)
    assert _b().common(pt).Volume > 0.9


def test_socket_has_gusset():
    f = base.socket_frames(P)[0]
    uc = f["u"] + P["tower_w"] / 2
    v = f["v"] + P["tower_t"] + P["tower_web"] - 2
    z = P["deck_z"] - 4
    pt = geom.lidframe(geom.box(uc - 0.5, uc + 0.5, v - 0.5, v + 0.5, z - 0.5, z + 0.5), P)
    assert _b().common(pt).Volume > 0.9


def test_tower_backs_lid_above_rim():
    r = geom.references(P)
    band = geom.box(-50, 400, -200, 200, P["z_lap"] + P["rim_h"] + 5, P["post_top"] - 5)
    d = towers.tower(P, 0).distToShape(r["LaptopLid"].common(band))[0]
    assert abs(d - P["slot_gap"]) < 0.6, d


def test_front_liner_sits_in_groove():
    ln = tpu.liners(P)["LinerFront"]
    b = _b()
    assert ln.optimalBoundingBox().ZMin < P["z_lap"] - 3
    assert b.common(ln).Volume < 0.01
    z, yc = P["z_lap"] - 1.5, P["base_t"] / 2
    x0 = -P["slot_gap"]
    for x in (x0 - 1, x0 + P["liner_t"] + 1):   # groove walls on both sides
        assert b.common(geom.box(x - 0.3, x + 0.3, yc - 0.3, yc + 0.3, z - 0.3, z + 0.3)).Volume > 0.1, x
