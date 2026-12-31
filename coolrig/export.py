"""Headless export: rebuild from a saved model's sheet (or defaults), check, save, STLs, review page."""
import os

import FreeCAD as App
import MeshPart

from . import assemble, geom, params, testpieces
from .assemble import checks

ORIENT = {
    "Base": "upright on its feet; tree supports under the deck and nozzle; brim or mouse ears on the feet",
    "LidTowerA": "plate face down (laptop side on the bed): layers run along the tower",
    "LidTowerB": "plate face down (laptop side on the bed): layers run along the tower",
    "Duct": "back face down (lugs are flush), mouth up",
    "LinerDuct": "flat (TPU)", "LinerLid": "flat (TPU)", "LinerFront": "flat (TPU)",
}
NOTES = ("Gap fan: four #6 x 1\" (25 mm) self-tappers from below through the fan into the carrier pilots. "
         "Towers and duct: M3 x 20 button heads. Drop the nuts into their slots before fitting the part. "
         "Fan cables leave the duct through the slot at its lower -X corner.")

LICENSE = ("CC BY-NC-SA 4.0", "https://creativecommons.org/licenses/by-nc-sa/4.0/")
PETG_MAX_G = 750  # soft limit, see docs/design.md


def _write(shapes, folder):
    os.makedirs(folder, exist_ok=True)
    for name, (shape, _) in shapes.items():
        m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
        m.write(os.path.join(folder, f"{name}.stl"))


def export(fcstd, stl_dir, page_dir=None, test_dir=None):
    """Returns (checks ok, document). Uses the saved file's Params sheet if the file exists."""
    if os.path.exists(fcstd):
        doc = App.openDocument(fcstd)
    else:
        doc = App.newDocument("IntegratedRig")
    p = params.derive(params.ensure_sheet(doc))
    ps = assemble.parts(p)
    ok = assemble.check(p, ps)
    if not ok:
        return False, doc
    assemble.build(doc)
    doc.License, doc.LicenseURL = LICENSE
    if doc.FileName:
        doc.save()
    else:
        doc.saveAs(fcstd)
    _write(ps, stl_dir)
    if test_dir:
        _write(testpieces.pieces(p, ps), test_dir)
    if page_dir:
        _page(p, ps, page_dir)
    return True, doc


def _page(p, ps, page_dir):
    from tools import render
    tip, _, _ = checks.tip_margin({k: v[0] for k, v in ps.items()}, (p["lap_kg"], geom.laptop_com(p)))
    grams = {n: checks.grams(s, density=checks.TPU if m == "TPU" else checks.PETG) for n, (s, m) in ps.items()}
    petg = sum(grams[n] for n, (_, m) in ps.items() if m == "PETG")
    rows = "".join(
        f"<tr><td>{n}</td><td>{m}</td><td>{'x'.join(f'{d:.0f}' for d in checks.fits_bed(s)[1])}</td>"
        f"<td>{grams[n]:.0f}</td><td>{ORIENT.get(n, 'sole down (TPU)')}</td></tr>" for n, (s, m) in ps.items())
    extra = (f"<table style='margin:12px 0;font-size:14px'><tr><th align=left>Part</th><th align=left>Mat</th>"
             f"<th align=left>Bbox mm</th><th align=left>~g</th><th align=left>Print</th></tr>{rows}</table>"
             f"<p>PETG ~{petg:.0f} g (limit about {PETG_MAX_G}). Tips after {tip:.1f} deg (target 15). "
             f"Base overhang ~{checks.overhang_area(ps['Base'][0]) / 100:.0f} cm2 (supported).</p><p>{NOTES}</p>")
    r = geom.references(p)
    items = [(s, render.BLUE if n.startswith("LidTower") else render.GREEN if n == "Duct"
              else render.ORANGE if m == "PETG" else (0.2, 0.2, 0.22)) for n, (s, m) in ps.items()]
    items += [(r[k], render.GREEN) for k in ("Fan120A", "Fan120B", "Fan92")]
    html = render.page("Integrated rig (layout 1)",
                       "One-piece base with splayed legs, slot with TPU liners, front tower, bolt-on lid towers and duct.",
                       items + [(r["LaptopBase"], render.GREY), (r["LaptopLid"], render.GREY)], extra_html=extra)
    html += render.page("", "", items, views={"Without the laptop": (1, -1.25, -0.6)})
    os.makedirs(page_dir, exist_ok=True)
    open(os.path.join(page_dir, "integrated-rig.html"), "w").write(html)
    render.save_png(os.path.join(page_dir, "integrated-rig-no-laptop.png"), items, (1, -1.25, -0.6))
