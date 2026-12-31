"""Small prints that check the fit before the big ones. Cut from the real parts, so they always match."""
from FreeCAD import Vector as V

from . import duct
from .base import socket_frames
from .geom import box, footprint, lidframe

FLOOR = 1.2   # gauge floor thickness
RIM = 5.0     # gauge wall height


def _bed(s, flat=False):
    """Drop onto z = 0; flat = back (-Y) face down."""
    s = s.copy()
    if flat:
        s.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    s.translate(V(0, 0, -s.optimalBoundingBox().ZMin))
    return s


def _one(s):
    return max(s.Solids, key=lambda o: o.Volume)


def pieces(p, ps):
    zl, zb = p["z_lap"], p["duct_bot"]
    b, d, tower = ps["Base"][0], ps["Duct"][0], ps["LidTowerA"][0]
    slot = footprint(p, p["slot_gap"] + p["rim_t"], zl - FLOOR, zl + RIM)
    f = socket_frames(p)[0]
    u, v = f["u"], f["v"]
    sock = lidframe(box(u - 4, u + p["tower_w"] + 4, v - p["rim_t"], v + 60, p["deck_z"], zl + p["socket_d"]), p)
    foot = tower.common(box(-500, 500, -500, 500, zl, zl + p["socket_d"] + 8))
    foot.translate(V(-p["lid_x"], -p["lid_y"], 0))
    foot.rotate(V(0, 0, 0), V(0, 0, 1), p["lid_ang"])    # square to the axes again
    x = duct.lug_bolts(p)[1][0]
    lug = box(x - 20, x + 20, p["y_back"] - 1, p["y_back"] + 24, zb - 1, zb + duct.LUG_H + 6)
    post = box(x - 20, x + 20, p["y_back"] - 1, p["y_back"] + 40, zb - 10, zb + duct.LUG_H + 1)
    out = {"TestSlotGauge": (_bed(_one(b.common(slot))), "PETG"),
           "TestSocket": (_bed(_one(b.common(sock))), "PETG"),
           "TestTowerFoot": (_bed(_one(foot), True), "PETG"),
           "TestDuctLug": (_bed(_one(d.common(lug)), True), "PETG"),
           "TestDuctPost": (_bed(_one(b.common(post))), "PETG")}
    for n in ("LinerDuct", "LinerLid", "LinerFront"):
        out["Test" + n] = (_bed(_one(ps[n][0].common(slot))), "TPU")
    return out
