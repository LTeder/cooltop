import math

import FreeCAD as App

from coolrig import params


def test_defaults_have_spec_values():
    d = params.defaults()
    want = dict(lid_deg=7, liner_t=1.5, bolt_len=20, nut_af=5.6, socket_d=20, post_frac=0.6)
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
    assert abs(p["gap"] - 250 * math.sin(math.radians(7))) < 0.01
    assert abs(p["gap"] - 30.47) < 0.01, p["gap"]
    assert abs(p["lid_y"] - 49.47) < 0.01, p["lid_y"]
