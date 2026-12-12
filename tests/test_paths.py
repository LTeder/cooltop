import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_no_hard_coded_project_path():
    files = glob.glob(os.path.join(ROOT, "coolrig", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.py"))
    files += [os.path.join(ROOT, "make_integrated.py"), os.path.join(ROOT, "integrated_rig.FCMacro")]
    hits = [f for f in files if ROOT in open(f).read()]
    assert not hits, hits
