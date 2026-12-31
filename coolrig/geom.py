"""Part helpers, laptop/fan references, footprint."""
import math

import Part
from FreeCAD import Vector as V


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def vcyl(x, y, z0, z1, d):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def fuse(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)  # sequential: multiFuse misbehaves with lofts
    return s.removeSplitter()


def cut(base, tools):
    return base.cut(tools[0] if len(tools) == 1 else Part.makeCompound(tools)) if tools else base


def prism(pts, z0, z1):
    w = [V(x, y, z0) for x, y in pts]
    return Part.Face(Part.makePolygon(w + [w[0]])).extrude(V(0, 0, z1 - z0))


def lid_dirs(p):
    a = math.radians(p["lid_ang"])
    return (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))  # along lid, outward normal


def lidframe(shape, p):
    """Local (u along the lid from its front, v across it outward, z) -> global."""
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(0, 0, -1), p["lid_ang"])
    s.translate(V(p["lid_x"], p["lid_y"], 0))
    return s


def lid_point(p, u, v):
    (ux, uy), (nx, ny) = lid_dirs(p)
    return p["lid_x"] + u * ux + v * nx, p["lid_y"] + u * uy + v * ny


def outline(p):
    """Laptop base + lid outline in XY, counter-clockwise."""
    lt, ld = p["lid_t"], p["lap_d"]
    return [(0, 0), (ld, 0), (ld, p["hinge_h"]), lid_point(p, p["lid_len"], lt),
            lid_point(p, 0, lt), lid_point(p, 0, 0), (0, p["base_t"])]


def footprint(p, offset, z0, z1):
    """Laptop outline offset outward by `offset`, as a prism, clipped at x <= lap_d."""
    pts = outline(p)
    f = Part.Face(Part.makePolygon([V(x, y, 0) for x, y in pts] + [V(*pts[0], 0)]))
    if offset:
        f = f.makeOffset2D(offset, 2)  # 2 = sharp corners
        f = f if f.ShapeType == "Face" else f.Faces[0]
    f.translate(V(0, 0, z0))
    return f.extrude(V(0, 0, z1 - z0)).common(box(-500, p["lap_d"], -500, 500, z0 - 1, z1 + 1))


def _feet(p):
    out = []
    for f in ("foot", "ffoot"):
        x0, x1, z0, z1 = (p[f + k] for k in ("_x0", "_x1", "_z0", "_z1"))
        out += [box(x0, x1, -p["foot_h"], 0, p["z_lap"] + a, p["z_lap"] + b)
                for a, b in ((z0, z1), (p["lap_w"] - z1, p["lap_w"] - z0))]
    return Part.makeCompound(out)


def usb_plug(p):
    """Plug in the USB-A port on the bottom edge, then its cable hanging down."""
    x, zl, zp = p["usb_x"], p["z_lap"], p["z_lap"] - p["plug_len"]
    return box(x - 8, x + 8, 6, 15, zp, zl).fuse(vcyl(x + 2, 10.5, zp - 40, zp + 1, 5))


def references(p):
    zl, f2, f9 = p["z_lap"], p["fan120"], p["fan92"]
    lid = lidframe(box(0, p["lid_len"], 0, p["lid_t"], zl, zl + p["lap_w"]), p)
    fz = zl - p["noz_h"]
    return {
        "LaptopBase": box(0, p["lap_d"], 0, p["base_t"], zl, zl + p["lap_w"]),
        "LaptopLid": lid,
        "LaptopHinge": box(p["lap_d"] - 10, p["lap_d"], p["base_t"], p["hinge_h"], zl, zl + p["lap_w"]),
        "LaptopFeet": _feet(p),
        "UsbPlug": usb_plug(p),
        "Fan120A": box(p["duct_cx"] - f2 / 2, p["duct_cx"] + f2 / 2, p["y_plate"], p["y_plate"] + p["fan120_t"],
                       p["fz_a"] - f2 / 2, p["fz_a"] + f2 / 2),
        "Fan120B": box(p["duct_cx"] - f2 / 2, p["duct_cx"] + f2 / 2, p["y_plate"], p["y_plate"] + p["fan120_t"],
                       p["fz_b"] - f2 / 2, p["fz_b"] + f2 / 2),
        "Fan92": box(p["gfan_cx"] - f9 / 2, p["gfan_cx"] + f9 / 2, p["gfan_cy"] - f9 / 2, p["gfan_cy"] + f9 / 2,
                     fz - p["fan92_t"], fz),
    }


def laptop_com(p):
    r = references(p)
    a, b = r["LaptopBase"], r["LaptopLid"]
    return (a.CenterOfMass * a.Volume + b.CenterOfMass * b.Volume) * (1 / (a.Volume + b.Volume))


def exhaust(p):
    return box(p["lap_d"], p["lap_d"] + p["exhaust_len"], -300, 300, p["z_lap"], p["z_lap"] + p["lap_w"] + 100)
