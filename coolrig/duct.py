"""Intake duct (port of the original macro's duct) + side lugs."""
import Part
from FreeCAD import Vector as V

from . import fasteners
from .geom import box, cut, fuse

LUG_T, LUG_H, LUG_W = 6.0, 16.0, 12.0  # lugs stick out sideways at the lower back corners, flush with the back face
NUT_SEAT = 7.0          # nut pocket depth behind the mating face
BOLT_DEPTH = 14.5       # bolt hole depth in the base post, past the lug
CABLE = (10.0, 8.0)     # fan cable exit in the bottom wall, open to the -X side: length (Y), width (X)
FAN_HEAD = (8.5, 1.2)   # fan screw head counterbore: diameter, depth


def _rect_y(x0, x1, z0, z1, y):
    pts = [V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1)]
    return Part.makePolygon(pts + [pts[0]])


def _taper(p, grow, y0, y1):
    """Loft from the duct section at y0 to the mouth section at y1, both grown by `grow`."""
    cx, cz = p["duct_cx"], p["duct_z"]
    a = _rect_y(cx - p["duct_iw"] / 2 - grow, cx + p["duct_iw"] / 2 + grow,
                cz - p["duct_ih"] / 2 - grow, cz + p["duct_ih"] / 2 + grow, y0)
    b = _rect_y(cx - p["mouth_w"] / 2 - grow, cx + p["mouth_w"] / 2 + grow,
                cz - p["mouth_h"] / 2 - grow, cz + p["mouth_h"] / 2 + grow, y1)
    return Part.makeLoft([a, b], True, True)


def lug_bolts(p):
    """(x, z) of the two horizontal lug bolts; they run along +Y from the back face."""
    half = p["duct_iw"] / 2 + p["wall"] + LUG_W / 2
    z = p["duct_bot"] + LUG_H / 2
    return [(p["duct_cx"] - half, z), (p["duct_cx"] + half, z)]


def cable_y(p):
    """Start of the fan cable exit along Y (toward the mouth, clear of the lug posts)."""
    return p["y_plate"] + 20


def duct(p):
    w, cx, cz = p["wall"], p["duct_cx"], p["duct_z"]
    ox0, ox1 = cx - p["duct_iw"] / 2 - w, cx + p["duct_iw"] / 2 + w
    oz0, oz1 = cz - p["duct_ih"] / 2 - w, cz + p["duct_ih"] / 2 + w
    lip = p["lip_w"]
    solid = [
        box(ox0, ox1, p["y_back"], p["y_trans"], oz0, oz1),                      # plate + straight
        _taper(p, w, p["y_trans"], p["y_mouth"]),
        box(cx - p["mouth_w"] / 2 - lip, cx + p["mouth_w"] / 2 + lip, p["y_mouth"] - w, p["y_mouth"],
            cz - p["mouth_h"] / 2 - lip, cz + p["mouth_h"] / 2 + lip),           # foam flange
    ]
    for x, z in lug_bolts(p):
        solid.append(box(x - LUG_W / 2 - 0.5, x + LUG_W / 2 + 0.5, p["y_back"], p["y_back"] + LUG_T, oz0, oz0 + LUG_H))
    holes = [
        box(cx - p["duct_iw"] / 2, cx + p["duct_iw"] / 2, p["y_plate"], p["y_trans"] + 0.01,
            cz - p["duct_ih"] / 2, cz + p["duct_ih"] / 2),
        _taper(p, 0, p["y_trans"], p["y_mouth"] + 1),
    ]
    h = p["fan120_hole"] / 2
    for fz in (p["fz_a"], p["fz_b"]):
        holes.append(Part.makeCylinder(p["fan120_bore"] / 2, w + 2, V(cx, p["y_back"] - 1, fz), V(0, 1, 0)))
        for sx in (-1, 1):
            for sz in (-1, 1):
                at = V(cx + sx * h, p["y_back"] - 1, fz + sz * h)
                holes.append(Part.makeCylinder(p["screw_d"] / 2, w + 2, at, V(0, 1, 0)))
                holes.append(Part.makeCylinder(FAN_HEAD[0] / 2, FAN_HEAD[1] + 1, at, V(0, 1, 0)))
    for x, z in lug_bolts(p):
        holes.append(Part.makeCylinder(p["bolt_hole"] / 2, LUG_T + 2, V(x, p["y_back"] - 1, z), V(0, 1, 0)))
        fasteners.joint("duct lug", LUG_T + NUT_SEAT, LUG_T + BOLT_DEPTH)
    yc = cable_y(p)
    holes.append(box(ox0 - 1, ox0 + w + CABLE[1], yc, yc + CABLE[0], oz0 - 1, oz0 + w + 0.01))  # fan cables out
    return cut(fuse(solid), holes)
