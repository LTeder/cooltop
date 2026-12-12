# Headless build of the integrated rig: freecadcmd make_integrated.py
# Builds from the sheet defaults, checks, saves integrated_rig.FCStd, exports STLs, writes a review page.
import glob
import os
import sys

HERE = "/Users/logan/Desktop/wip/cooltop"
sys.path.insert(0, HERE)

import FreeCAD as App  # noqa: E402
import MeshPart  # noqa: E402

from coolrig import assemble, geom, params  # noqa: E402
from tools import checks, render  # noqa: E402

ORIENT = {"Base": "upright on its feet; tree supports under the deck and nozzle",
          "LidTowerA": "on its side, web flat, so layers run along the tower",
          "LidTowerB": "on its side, web flat, so layers run along the tower",
          "Duct": "on the fan plate (back face down), mouth up",
          "LinerDuct": "flat (TPU)", "LinerLid": "flat (TPU)", "LinerFront": "flat (TPU)"}

p = params.derive(params.defaults())
ps = assemble.parts(p)
ok = assemble.check(p, ps)
if not ok:
    print("CHECKS FAILED: not saving")
    sys.exit(1)

doc = App.newDocument("IntegratedRig")
doc = assemble.build(doc)
doc.saveAs(os.path.join(HERE, "integrated_rig.FCStd"))

out = os.path.join(HERE, "stl", "integrated")
os.makedirs(out, exist_ok=True)
for name, (shape, mat) in ps.items():
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
    m.write(os.path.join(out, f"{name}.stl"))
    print(f"wrote stl/integrated/{name}.stl ({mat}, {m.CountFacets} facets)")

tip, _, _ = checks.tip_margin({k: v[0] for k, v in ps.items()}, (p["lap_kg"], geom.laptop_com(p)))
total = sum(checks.grams(s) for s, m in ps.values() if m == "PETG")
rows = "".join(
    f"<tr><td>{n}</td><td>{m}</td><td>{'x'.join(f'{d:.0f}' for d in checks.fits_bed(s)[1])}</td>"
    f"<td>{checks.grams(s):.0f}</td><td>{ORIENT.get(n, 'sole down (TPU)')}</td></tr>" for n, (s, m) in ps.items())
extra = (f"<table style='margin:12px 0;font-size:14px;border-collapse:collapse'><tr><th align=left>Part</th>"
         f"<th align=left>Mat</th><th align=left>Bbox mm</th><th align=left>~g</th><th align=left>Print</th></tr>{rows}</table>"
         f"<p>PETG total ~{total:.0f} g (soft target 500). Tips after {tip:.1f} deg (target 15). "
         f"Base overhang ~{checks.overhang_area(ps['Base'][0]) / 100:.0f} cm2 (supported).</p>")
r = geom.references(p)
col = {"PETG": render.ORANGE, "TPU": (0.2, 0.2, 0.22)}
items = [(s, render.BLUE if n.startswith("LidTower") else render.GREEN if n == "Duct" else col[m])
         for n, (s, m) in ps.items()]
items += [(r[k], render.GREEN) for k in ("Fan120A", "Fan120B", "Fan92")]
views = dict(render.VIEWS)
views["Without the laptop"] = (1, -1.25, -0.6)
html = render.page("Integrated rig (layout 1)",
                   "One-piece base with splayed legs, slot with TPU liners, front tower, bolt-on lid towers and duct.",
                   items + [(r["LaptopBase"], render.GREY), (r["LaptopLid"], render.GREY)], views=render.VIEWS,
                   extra_html=extra)
html += render.page("", "", items, views={"Without the laptop": views["Without the laptop"]})
dirs = glob.glob(os.path.join(HERE, ".superpowers/brainstorm/*/content"))
dest = dirs[0] if dirs else os.path.join(HERE, "renders")
os.makedirs(dest, exist_ok=True)
open(os.path.join(dest, "integrated-rig.html"), "w").write(html)
render.save_png(os.path.join(HERE, "renders_no_laptop.png") if not dirs else os.path.join(dest, "..", "no_laptop.png"),
                items, views["Without the laptop"])
print(f"review page: {os.path.join(dest, 'integrated-rig.html')}")
print("OK")
