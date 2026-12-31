import os

import FreeCAD as App

from coolrig import assemble, base, geom, params

D = params.defaults()


def _ok(**kw):
    p = params.derive(dict(D, **kw))
    return assemble.check(p, assemble.parts(p))


def test_all_parts_pass_checks():
    assert _ok()


def test_part_names_and_materials():
    ps = assemble.parts(params.derive(D))
    want = {"Base", "LidTowerA", "LidTowerB", "Duct", "LinerDuct", "LinerLid", "LinerFront",
            "Foot0", "Foot1", "Foot2", "Foot3"}
    assert set(ps) == want, set(ps) ^ want
    assert ps["Base"][1] == "PETG" and ps["Foot0"][1] == "TPU"


def test_rebuild_keeps_edits_no_duplicates():
    doc = assemble.build(None)
    n = len(doc.Objects)
    v0 = doc.getObject("Base").Shape.Volume
    sh = doc.getObject("Params")
    sh.set(sh.getCellFromAlias("leg_bow"), "12")
    doc.recompute()
    assemble.build(doc)
    assert len(doc.Objects) == n, (len(doc.Objects), n)
    assert float(sh.get(sh.getCellFromAlias("leg_bow"))) == 12
    assert abs(doc.getObject("Base").Shape.Volume - v0) > 1
    App.closeDocument(doc.Name)


def test_lid_deg_extremes():
    assert _ok(lid_deg=5)
    assert _ok(lid_deg=10)


def test_measured_laptop_range():
    for kw in (dict(base_t=17), dict(base_t=22), dict(lid_t=5), dict(lid_t=8)):
        assert _ok(**kw), kw


def test_duct_moves():
    for kw in (dict(duct_cx=145), dict(duct_cx=151), dict(duct_cz=160), dict(duct_cz=200)):
        assert _ok(**kw), kw


def test_hub_fits_and_drops_in_when_duct_moves():
    for cx in (130, 150, 170):
        p = params.derive(dict(D, duct_cx=cx))
        b = assemble.parts(p)["Base"][0]
        x0, x1 = base.hub_x0(p), base.hub_x0(p) + p["hub_l"]
        pocket = geom.box(x0 + 1, x1 - 1, -57, -20, p["z_lap"] + 0.5, p["duct_bot"] - 1)
        assert b.common(pocket).Volume < 1, (cx, b.common(pocket).Volume)  # pocket + drop-in column
        ports = geom.box(x1, x1 + 12, -57, -20, p["z_lap"] + 0.5, p["z_lap"] + p["hub_h"])
        assert b.common(ports).Volume < 1, (cx, "port end")


def test_macro_runs_like_the_gui():
    path = os.path.join(assemble.ROOT, "integrated_rig.FCMacro")
    before = set(App.listDocuments())
    exec(open(path).read(), {"__name__": "__main__", "__file__": path})
    new = set(App.listDocuments()) - before
    assert len(new) == 1, new
    doc = App.getDocument(new.pop())
    assert doc.getObject("Base") and doc.getObject("Params")
    App.closeDocument(doc.Name)


def test_rules_pass_on_defaults():
    p = params.derive(D)
    assemble.parts(p)
    assert assemble.rule_failures(p) == []


def test_rules_flag_short_bolt():
    p = params.derive(dict(D, bolt_len=12))
    assemble.parts(p)
    assert any("bolt" in r for r in assemble.rule_failures(p))


def test_rules_flag_long_bolt():
    p = params.derive(dict(D, bolt_len=25))
    assemble.parts(p)
    assert any("bottoms out" in r for r in assemble.rule_failures(p))


def test_checks_flag_foot_under_duct():
    assert not _ok(duct_cx=165)  # flange lands on the rear feet


def test_rules_flag_steep_leg():
    p = params.derive(dict(D, leg_fx=-60))
    assert any("leg" in r for r in assemble.rule_failures(p))
