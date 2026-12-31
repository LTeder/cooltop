import os
import shutil
import tempfile

import FreeCAD as App

from coolrig import assemble, export, params

S = os.path.join(tempfile.gettempdir(), "coolrig_export_test")


def _fresh():
    shutil.rmtree(S, ignore_errors=True)
    os.makedirs(S)
    return os.path.join(S, "rig.FCStd")


def test_export_uses_saved_sheet():
    path = _fresh()
    doc = assemble.build(None)
    sh = doc.getObject("Params")
    sh.set(sh.getCellFromAlias("leg_bow"), "12")
    doc.recompute()
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    ok, doc = export.export(path, os.path.join(S, "stl"))
    assert ok
    sh = doc.getObject("Params")
    assert float(sh.get(sh.getCellFromAlias("leg_bow"))) == 12
    want = assemble.parts(params.derive(dict(params.defaults(), leg_bow=12)))["Base"][0].Volume
    assert abs(doc.getObject("Base").Shape.Volume - want) < 1
    assert os.path.exists(os.path.join(S, "stl", "Base.stl"))
    App.closeDocument(doc.Name)


def test_export_creates_file_when_missing():
    path = _fresh()
    ok, doc = export.export(path, os.path.join(S, "stl"), test_dir=os.path.join(S, "test"))
    assert ok and os.path.exists(path)
    assert os.path.exists(os.path.join(S, "test", "TestSlotGauge.stl"))
    assert doc.License.startswith("CC BY-NC-SA 4.0"), doc.License
    App.closeDocument(doc.Name)


def test_print_notes():
    assert "plate face down" in export.ORIENT["LidTowerA"]
    assert "brim" in export.ORIENT["Base"]
    assert "#6" in export.NOTES and "25" in export.NOTES
    assert "M3 x 20" in export.NOTES and "bottoms out" not in export.NOTES
