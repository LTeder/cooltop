# Test runner for freecadcmd (no pytest in FreeCAD's Python).
# Run: freecadcmd tests/run_tests.py          (all)
#      TESTS=test_checks,test_params freecadcmd tests/run_tests.py
import glob
import importlib
import os
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in (ROOT, os.path.join(ROOT, "tests")):
    if d not in sys.path:
        sys.path.insert(0, d)

names = [n for n in os.environ.get("TESTS", "").split(",") if n] or sorted(
    os.path.basename(f)[:-3] for f in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
passed = failed = 0
for mod_name in names:
    try:
        mod = importlib.import_module(mod_name)
    except Exception as e:
        failed += 1
        print(f"FAIL {mod_name} (import): {type(e).__name__}: {e}")
        continue
    for fn_name in sorted(n for n in dir(mod) if n.startswith("test_")):
        t = time.time()
        try:
            getattr(mod, fn_name)()
            passed += 1
            print(f"PASS {mod_name}.{fn_name} ({time.time() - t:.1f}s)")
        except Exception as e:
            failed += 1
            print(f"FAIL {mod_name}.{fn_name}: {type(e).__name__}: {e}")
            print("".join(traceback.format_exc().splitlines(True)[-4:]))
print(f"{passed} passed, {failed} failed")
