# Headless build: freecadcmd make_rig.py
# Runs the macro, checks Printed parts, saves FCStd, exports STLs.
import os
import sys

import FreeCAD as App
import Mesh
import MeshPart

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {"__name__": "rig"}
exec(open(os.path.join(HERE, "laptop_cooling_rig.FCMacro")).read(), ns)

doc = ns["build"]()
doc.recompute()

errors = []
for o in doc.Objects:
    if "Invalid" in o.State or "Error" in o.State:
        errors.append(f"{o.Name}: recompute failed {o.State}")

for name in ns["PRINTED"]:
    s = doc.getObject(name).Shape
    if s.isNull():
        errors.append(f"{name}: null shape")
        continue
    n = len(s.Solids)
    ok = n == 1 and s.isValid() and s.Volume > 0
    print(f"{name:14s} solids={n} valid={s.isValid()} vol={s.Volume:10.0f}")
    if not ok:
        errors.append(f"{name}: solids={n} valid={s.isValid()}")

if errors:
    print("FAILED:\n  " + "\n  ".join(errors))
    sys.exit(1)

doc.saveAs(os.path.join(HERE, "cooling_rig.FCStd"))

out = os.path.join(HERE, "stl")
os.makedirs(out, exist_ok=True)
for name in ns["PRINTED"]:
    shape = doc.getObject(name).Shape
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05,
                                  AngularDeflection=0.2, Relative=False)
    mesh.write(os.path.join(out, f"{name}.stl"))
    print(f"wrote stl/{name}.stl ({mesh.CountFacets} facets)")
print("OK")
