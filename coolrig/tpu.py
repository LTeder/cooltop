"""TPU parts: slot liners (swap thickness to tune the fit) and foot caps."""
import Part
from FreeCAD import Vector as V

from .geom import box, lidframe
from .legs import CORNERS, leg

FRONT_END = 16.0  # liners start behind the front tower
GROOVE = 4.0      # front liner stands in a groove this deep in the deck


def liners(p):
    g, lt, zl, h = p["slot_gap"], p["liner_t"], p["z_lap"], p["rim_h"]
    end = p["lap_d"] - 2
    return {
        "LinerDuct": box(FRONT_END, end, -g, -g + lt, zl, zl + h),
        "LinerLid": lidframe(box(FRONT_END, end, p["lid_t"] + g - lt, p["lid_t"] + g, zl, zl + h), p),
        "LinerFront": box(-g, -g + lt, -g, p["base_t"] + g, zl - GROOVE, zl + p["front_h"]),
    }


def front_groove(p, c=0.2):
    """Cut from the base: holds the front liner upright when the laptop is out."""
    g, lt, zl = p["slot_gap"], p["liner_t"], p["z_lap"]
    return box(-g - c, -g + lt + c, -g - c, p["base_t"] + g + c, zl - GROOVE, zl + 0.01)


def feet(p, sole=2.0, wall=2.0, height=8.0):
    out = {}
    for i, c in enumerate(CORNERS):
        lg = leg(p, c)
        bottom = [f for f in lg.Faces if f.Surface.TypeId == "Part::GeomPlane" and f.BoundBox.ZMax < 0.01][0]
        ring = bottom.makeOffset2D(wall)
        ring = ring if ring.ShapeType == "Face" else ring.Faces[0]
        ring.translate(V(0, 0, -sole))
        cap = ring.extrude(V(0, 0, sole + height)).cut(lg)
        out[f"Foot{i}"] = cap.Solids[0] if len(cap.Solids) == 1 else cap
    return out
