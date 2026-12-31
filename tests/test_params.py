import math

import FreeCAD as App

from coolrig import params


def test_defaults_have_spec_values():
    d = params.defaults()
    want = dict(lap_d=239.7, lap_w=358, base_t=18.9, lid_t=7, hinge_h=25.5, lid_deg=7, liner_t=1.5, bolt_len=20, nut_af=5.6, socket_d=30, post_frac=0.6)
    for k, v in want.items():
        assert d[k] == v, (k, d[k])


def test_ensure_sheet_creates_and_keeps_edits():
    doc = App.newDocument("tp")
    p = params.ensure_sheet(doc)
    assert p["lid_deg"] == 7
    sh = doc.getObject("Params")
    sh.set(sh.getCellFromAlias("lid_deg"), "9")
    doc.recompute()
    p = params.ensure_sheet(doc)
    assert p["lid_deg"] == 9, p["lid_deg"]
    n = sum(1 for r in params.PARAMS if len(r) > 1)
    assert len(p) == n, (len(p), n)
    App.closeDocument(doc.Name)


def test_derive_gap():
    p = params.derive(params.defaults())
    r = p["lap_d"] - p["hinge_in"]  # the lid turns about a point in from the hinge edge
    assert abs(p["lid_len"] - r) < 0.01
    assert abs(p["gap"] - r * math.sin(math.radians(7))) < 0.01, p["gap"]
    assert abs(p["lid_y"] - p["base_t"] - p["gap"]) < 0.01, p["lid_y"]
