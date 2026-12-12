"""M3 bolt holes, captive nut pockets, counterbores, pilots; joint registry."""
import math

import Part
from FreeCAD import Vector as V

from .geom import vcyl

_JOINTS = []


def bolt_hole(p, x, y, z0, z1):
    return vcyl(x, y, z0, z1, p["bolt_hole"])


def counterbore(p, x, y, z0, z1):
    return vcyl(x, y, z0, z1, p["head_d"])


def pilot(p, x, y, z0, z1):
    return vcyl(x, y, z0, z1, p["pilot_d"])


def nut_pocket(p, x, y, z0, h=None, slide=0.0):
    """Hex pocket (flats across Y) from z0 up; `slide` extends it along -Y for side entry."""
    r = p["nut_af"] / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(60 * i)), y + r * math.sin(math.radians(60 * i)), z0) for i in range(6)]
    hx = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, h or p["nut_t"]))
    if slide:
        hx = hx.fuse(Part.makeBox(p["nut_af"], slide, h or p["nut_t"], V(x - p["nut_af"] / 2, y - slide, z0)))
    return hx


def joint(name, clamp):
    _JOINTS.append({"name": name, "clamp": clamp})


def joints():
    return list(_JOINTS)


def reset():
    _JOINTS.clear()
