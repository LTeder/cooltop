"""Lid towers: T-section (plate facing the lid + tapered web), foot drops into a base socket."""
import math

import Part
from FreeCAD import Vector as V

from .base import socket_bolt_z, socket_frames
from .duct import NUT_SEAT
from .geom import box, cut, fuse, lidframe


def tower(p, i):
    f = socket_frames(p)[i]
    u, zl = f["u"], f["z"]
    v0 = f["v"] + p["clear"] / 2                  # centred in the socket
    tw, tt, web, sd = p["tower_w"], p["tower_t"], p["tower_web"], p["socket_d"]
    uc, top = u + tw / 2, p["post_top"]
    ve = v0 + tt + web                            # web's outer end
    plate = box(u, u + tw, v0, v0 + tt, zl, top)
    lip = box(u, u + tw, p["lid_t"] + p["slot_gap"], v0 + 0.01, zl + p["rim_h"] + 0.5, top)  # backs the lid above the rim
    prof = [(v0 + tt - 0.5, zl), (ve, zl), (ve, zl + sd), (v0 + tt - 0.5, top)]
    w = [V(uc - tt / 2, a, b) for a, b in prof]
    webs = Part.Face(Part.makePolygon(w + [w[0]])).extrude(V(tt, 0, 0))
    holes = []
    r = p["nut_af"] / math.sqrt(3)
    for zz in socket_bolt_z(p):
        holes.append(Part.makeCylinder(p["bolt_hole"] / 2, NUT_SEAT + p["nut_t"] + 7, V(uc, ve + 1, zz), V(0, -1, 0)))
        holes.append(box(uc - r, uc + tt, ve - NUT_SEAT - p["nut_t"], ve - NUT_SEAT,
                         zz - p["nut_af"] / 2, zz + p["nut_af"] / 2))  # side-entry nut slot
    return lidframe(cut(fuse([plate, lip, webs]), holes), p)
