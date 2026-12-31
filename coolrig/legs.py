"""The four legs: lofted oval sections, bowed outward, flat feet. Shape them from the Params sheet."""
import math

import Part
from FreeCAD import Vector as V

from .geom import box

CORNERS = ("FD", "FL", "RD", "RL")  # front/rear, duct/lid side
TOP_XF = 14.0  # front leg tops; the rear ones sit at x_rear
TOP_Y = {"D": -40.0, "L": 52.0}


def _ends(p, c):
    top = (TOP_XF if c[0] == "F" else p["x_rear"], TOP_Y[c[1]], p["deck_z"] - 2)
    foot = (p["leg_fx"] if c[0] == "F" else p["leg_rx"],
            p["leg_fy_duct"] if c[1] == "D" else p["leg_fy_lid"], 0.0)
    return top, foot


def leg_axis_deg(p, c):
    (xt, yt, zt), (xf, yf, _) = _ends(p, c)
    return math.degrees(math.atan2(math.hypot(xt - xf, yt - yf), zt))


def _ellipse(cx, cy, z, a, b):
    a, b, rot = (a, b, 90) if a >= b else (b, a, 0)  # Part.Ellipse major axis runs along X
    w = Part.Wire(Part.Ellipse(V(cx, cy, z), a / 2, b / 2).toShape())
    if rot:
        w.rotate(V(cx, cy, z), V(0, 0, 1), rot)
    return w


def leg(p, c):
    (xt, yt, zt), (xf, yf, _) = _ends(p, c)
    out = 1 if yf > yt else -1
    zf = -3.0  # start below the floor, cut flat at z = 0
    mid = ((p["leg_knee_a"] + p["leg_top_a"]) / 2, (p["leg_knee_b"] + p["leg_top_b"]) / 2)
    secs = [(0.0, p["leg_foot_a"], p["leg_foot_b"]), (p["leg_knee_t"], p["leg_knee_a"], p["leg_knee_b"]),
            (0.8, *mid), (1.0, p["leg_top_a"], p["leg_top_b"])]
    wires = []
    for t, a, b in secs:
        x = xf + (xt - xf) * t
        y = yf + (yt - yf) * t + out * p["leg_bow"] * math.sin(math.pi * t)
        wires.append(_ellipse(x, y, zf + (zt - zf) * t, a, b))
    s = Part.makeLoft(wires, True, False)
    return s.common(box(-500, 800, -500, 500, 0, zt + 1)).Solids[0]


def legs(p):
    return [leg(p, c) for c in CORNERS]
