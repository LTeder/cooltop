# Headless build of the integrated rig: freecadcmd make_integrated.py
# Uses integrated_rig.FCStd's Params sheet if the file exists (your GUI edits), else the defaults.
# Checks, saves, exports stl/integrated/<part>.stl and a review page.
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from coolrig import export  # noqa: E402

pages = glob.glob(os.path.join(HERE, ".superpowers/brainstorm/*/content"))
ok, _ = export.export(os.path.join(HERE, "integrated_rig.FCStd"), os.path.join(HERE, "stl", "integrated"),
                      pages[0] if pages else os.path.join(HERE, "renders"))
print("OK" if ok else "CHECKS FAILED: nothing saved")
if not ok:
    sys.exit(1)
