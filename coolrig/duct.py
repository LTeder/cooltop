"""Intake duct (port of the original macro's duct) + bolt tabs."""
import Part
from FreeCAD import Vector as V

from . import fasteners
from .geom import box, cut, fuse

TAB_T, TAB_L, TAB_W = 6.0, 14.0, 16.0
NUT_SEAT = 7.0          # nut pocket depth below the mating face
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


def pedestal_xy(p):
    y = p["y_back"] - TAB_L / 2
    dx = p["duct_iw"] / 2 - TAB_W / 2 + p["wall"]
    return [(p["duct_cx"] - dx, y), (p["duct_cx"] + dx, y)]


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
    for x, y in pedestal_xy(p):
        solid.append(box(x - TAB_W / 2, x + TAB_W / 2, p["y_back"] - TAB_L, p["y_back"] + 0.5,
                         oz0, oz0 + TAB_T))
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
    for x, y in pedestal_xy(p):
        holes.append(fasteners.bolt_hole(p, x, y, oz0 - 1, oz0 + TAB_T + 1))
        fasteners.joint("duct tab", TAB_T + NUT_SEAT)
    return cut(fuse(solid), holes)
