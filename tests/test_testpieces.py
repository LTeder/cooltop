from coolrig import assemble, geom, params, testpieces
from tools import checks

P = params.derive(params.defaults())
_C = {}


def _tp():
    if not _C:
        _C.update(testpieces.pieces(P, assemble.parts(P)))
    return _C


def test_pieces_valid_and_on_the_bed():
    for n, (s, mat) in _tp().items():
        assert s.isValid() and len(s.Solids) == 1, (n, len(s.Solids))
        assert abs(s.optimalBoundingBox().ZMin) < 0.01, n
        assert checks.fits_bed(s)[0], n


def test_pieces_are_cheap():
    g = {n: checks.grams(s, density=checks.TPU if m == "TPU" else checks.PETG) for n, (s, m) in _tp().items()}
    print("    " + ", ".join(f"{n} {v:.0f} g" for n, v in g.items()), f"= {sum(g.values()):.0f} g")
    assert sum(g.values()) < 80, g


def test_gauge_takes_the_whole_laptop_edge():
    g = _tp()["TestSlotGauge"][0].copy()
    g.translate(geom.V(0, 0, P["z_lap"] - testpieces.FLOOR))
    r = geom.references(P)
    for k in ("LaptopBase", "LaptopLid", "LaptopHinge", "UsbPlug"):
        assert g.common(r[k]).Volume < 1, k
    assert g.BoundBox.XMax > P["lap_d"] - 1
    vent = geom.box(P["vent_x0"], P["x_rear"] - 13, 4, 14, P["z_lap"] - 1, P["z_lap"] - 0.5)
    assert g.common(vent).Volume < 0.1 * vent.Volume


def test_tower_foot_has_both_bolts():
    s = _tp()["TestTowerFoot"][0]
    assert s.optimalBoundingBox().YLength > P["socket_d"] + 5
