"""One-piece base: deck, slot rim, front tower, beams, legs; then fan, duct, hub, socket features."""
import math

import Part
from FreeCAD import Vector as V

from . import duct, fasteners, legs
from .geom import box, cut, footprint, fuse, lid_dirs, lid_point, lidframe, prism, vcyl

BEAM_H = 30.0   # beam depth below the deck top
BEAM_W = 24.0   # transverse beam width (X)
EDGE_W = 12.0   # long-edge beam width
DUCT_Y = -74.0  # duct-side beam outer edge


def _s(p):
    """Offsets from the laptop outline: slot gap, rim outer, deck edge."""
    g = p["slot_gap"]
    r = g + p["rim_t"]
    return g, r, r + p["deck_out"]


def _chevrons(x0, x1, z_top, n, along="x", y0=-500, y1=500):
    """n triangular (45 deg) cut-outs under a beam spanning x0..x1 (or y0..y1 if along='y')."""
    out, span = [], (x1 - x0) / n
    half = min(span / 2 - 4, BEAM_H - 8)
    zb = z_top - BEAM_H - 1
    for i in range(n):
        c = x0 + span * (i + 0.5)
        tri = [(c - half, zb), (c + half, zb), (c, zb + half)]
        if along == "x":
            pts = [V(a, y0, b) for a, b in tri]
            out.append(Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, y1 - y0, 0)))
        else:
            pts = [V(500, a, b) for a, b in tri]
            f = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(-1000, 0, 0))
            out.append(f.common(box(y0, y1, -500, 500, -10, 500)))
    return out


def _laptop_clear(p, z0, z1, g):
    """Laptop base and lid, grown by the slot gap g."""
    return [box(-g, p["lap_d"] + 5, -g, p["base_t"] + g, z0, z1),
            lidframe(box(-g, p["lap_d"] + 5, -g, p["lid_t"] + g, z0, z1), p)]


def body(p):
    g, r, d = _s(p)
    zl, zd = p["z_lap"], p["deck_z"]
    zb = zl - BEAM_H
    deck = footprint(p, d, zd, zl).common(box(-r, 500, -500, 500, zd - 1, zl + 1))  # no lip past the front tower
    rim = footprint(p, r, zl, zl + p["rim_h"]).cut(footprint(p, g, zl - 1, zl + p["rim_h"] + 1))
    front = box(-r, 16, -r, lid_point(p, 0, p["lid_t"])[1] + r, zl, zl + p["front_h"])
    front = cut(front, _laptop_clear(p, zl - 1, zl + p["front_h"] + 1, g))
    yl_f = lid_point(p, 14, p["lid_t"])[1] + d   # deck lid edge near the front
    beams = [
        box(14 - BEAM_W / 2, 14 + BEAM_W / 2, DUCT_Y, max(yl_f, 70), zb, zl),       # front
        box(236 - BEAM_W / 2, 236 + BEAM_W / 2, DUCT_Y, 70, zb, zl),                 # rear
        box(14, 236, DUCT_Y, DUCT_Y + EDGE_W, zb, zl),                               # duct-side edge
        lidframe(box(20, 232, p["lid_t"] + d - EDGE_W, p["lid_t"] + d, zb, zl), p),  # lid-side edge
        box(130, 236, 2, 14, zl - 20, zl),                                           # spine under the laptop
    ]
    beams[0] = cut(beams[0], _chevrons(DUCT_Y, 66, zl, 2, along="y", y0=2, y1=26))
    beams[1] = cut(beams[1], _chevrons(DUCT_Y, 66, zl, 2, along="y", y0=224, y1=248))
    beams[2] = cut(beams[2], _chevrons(26, 224, zl, 4, y0=DUCT_Y - 1, y1=DUCT_Y + EDGE_W + 1))
    s = fuse([deck, rim, front] + beams + legs.legs(p))
    return s


def _octagon(cx, cy, z, hx, hy, e):
    pts = [(-hx + e, -hy), (hx - e, -hy), (hx, -hy + e), (hx, hy - e), (hx - e, hy), (-hx + e, hy), (-hx, hy - e),
           (-hx, -hy + e)]
    w = [V(cx + a, cy + b, z) for a, b in pts]
    return Part.makePolygon(w + [w[0]])


def _chamfered(quad, e, z):
    """8 points: each corner of a quad (CCW, starting bottom-left) cut back by e along its edges."""
    out = []
    for i in range(4):
        a, b = quad[i], quad[(i + 1) % 4]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        out += [(a[0] + e * ux, a[1] + e * uy), (b[0] - e * ux, b[1] - e * uy)]
    w = [V(x, y, z) for x, y in out]
    return Part.makePolygon(w + [w[0]])


def _slot_quad(p, grow):
    x0, x1 = p["gfan_cx"] - 40, p["gfan_cx"] + 40
    t = math.tan(math.radians(p["lid_ang"]))
    lid_in = lambda x: p["lid_y"] - (x - p["lid_x"]) * t
    yb = p["base_t"] + 1.5 - grow
    return [(x0 - grow, yb), (x1 + grow, yb), (x1 + grow, lid_in(x1) - 1.5 + grow), (x0 - grow, lid_in(x0) - 1.5 + grow)]


def _gap_fan(p):
    """Carrier flange + tapered nozzle (solid, cavity)."""
    w, cx, cy, zl = p["wall"], p["gfan_cx"], p["gfan_cy"], p["z_lap"]
    zf = zl - p["noz_h"]
    h9 = p["fan92"] / 2 + w
    outer = Part.makeLoft([_octagon(cx, cy, zf, h9, h9, 1), _chamfered(_slot_quad(p, w), 1, zl - 0.01)], True, True)
    flange = box(cx - h9, cx + h9, cy - h9, cy + h9, zf, zf + 6)
    hb = p["fan92_hole"] / 2
    bosses = [vcyl(cx + sx * hb, cy + sy * hb, zf, zf + 14, 10) for sx in (-1, 1) for sy in (-1, 1)]
    r = p["fan92_bore"] / 2
    cav = Part.makeLoft([_octagon(cx, cy, zf - 1, r, r, r - 18), _chamfered(_slot_quad(p, 0), 3, zl + 1)], True, True)
    pilots = [vcyl(cx + sx * hb, cy + sy * hb, zf - 1, zf + 12, p["pilot_d"]) for sx in (-1, 1) for sy in (-1, 1)]
    return fuse([outer, flange] + bosses), [cav] + pilots


def _duct_mounts(p):
    """Pedestals the duct tabs bolt onto, with side-entry nut pockets."""
    _, _, d = _s(p)
    zl, zt = p["z_lap"], p["duct_bot"]
    add, holes = [], []
    for x, y in duct.pedestal_xy(p):
        add += [box(x - 5, x + 5, DUCT_Y, -d + 1, p["deck_z"], zl),              # floor strip to the deck
                box(x - 5, x + 5, DUCT_Y, -d - 4, zl - 1, zt),                    # upright rib
                box(x - 10, x + 10, DUCT_Y, y + 12, zt - 16, zt)]                 # pad under the tab
        zn = zt - duct.NUT_SEAT - p["nut_t"]
        holes += [fasteners.bolt_hole(p, x, y, zn - 8, zt + 1),
                  fasteners.nut_pocket(p, x, y, zn, slide=y - DUCT_Y + 1)]
    return add, holes


def _hub(p):
    """Tray for the fan hub on the duct side, knob window facing -Y, cable pegs past its port end."""
    _, _, d = _s(p)
    zl, zd, w = p["z_lap"], p["deck_z"], p["wall"]
    x0, x1 = p["hub_x"], p["hub_x"] + p["hub_l"]
    y0 = DUCT_Y + EDGE_W                 # -62
    y1 = y0 + w + p["hub_w"] + 2 * p["clear"]
    top = zl + p["hub_h"] - 4
    add = [box(x0 - w, 200, y0, -d + 1, zd, zl),                      # floor
           box(x0 - w, x1 + w, y0, y0 + w, zl - 1, top),              # outer wall (knob side)
           box(x0 - w, x1 + w, y1, y1 + w, zl - 1, top),              # inner wall
           box(x0 - w, x0, y0, y1 + w, zl - 1, top)]                  # end wall
    add += [vcyl(x, y, zl - 1, zl + 12, 6) for x, y in ((182, y0 + 12), (190, y1 - 8), (198, y0 + 12))]
    pocket = box(x0, x1, y0 + w, y1, zl, zl + p["hub_h"] + 2)   # keep clear even if a pedestal lands here
    holes = [pocket, box(x0 + p["hub_l"] / 2 - 11, x0 + p["hub_l"] / 2 + 11, y0 - 1, y0 + w + 1, zl + 4, top + 1),  # knob
             box(x0 - w - 1, x0 + 1, (y0 + y1) / 2 - 5, (y0 + y1) / 2 + 5, zl + 3, top + 1)]          # cable
    return add, holes


def socket_frames(p):
    v0 = p["lid_t"] + p["slot_gap"]
    return [{"u": u, "v": v0, "z": p["z_lap"]} for u in (p["tower_ua"], p["tower_ub"])]


def _sockets(p):
    c, w, tw, tt, web = p["clear"], p["wall"], p["tower_w"], p["tower_t"], p["tower_web"]
    zl, sd = p["z_lap"], p["socket_d"]
    add, holes = [], []
    for f in socket_frames(p):
        u, v0 = f["u"], f["v"]
        uc = u + tw / 2
        vo = v0 + tt + web + c + w      # outer face of the socket
        add.append(lidframe(box(u - w - c, u + tw + w + c, v0, vo, p["deck_z"], zl + sd), p))
        holes += [lidframe(box(u - c, u + tw + c, v0 - 1, v0 + tt + c, zl, zl + max(sd, p["rim_h"]) + 1), p),
                  lidframe(box(uc - tt / 2 - c, uc + tt / 2 + c, v0 + tt - 1, v0 + tt + web + c, zl, zl + sd + 1), p)]
        for zz in (zl + 6, zl + sd - 6):
            hole = Part.makeCylinder(p["bolt_hole"] / 2, w + c + 14, V(uc, vo + 1, zz), V(0, -1, 0))
            holes.append(lidframe(hole, p))
            fasteners.joint("tower socket", w + c + duct.NUT_SEAT)
    return add, holes


def _ties(p):
    """Zip-tie slot pairs through the duct-side beam and the front beam."""
    zl = p["z_lap"]
    out = []
    for x in (60, 130):
        out += [box(x, x + 3.5, DUCT_Y + 1.5, DUCT_Y + 4.5, zl - BEAM_H - 1, zl + 1),
                box(x, x + 3.5, DUCT_Y + EDGE_W - 4.5, DUCT_Y + EDGE_W - 1.5, zl - BEAM_H - 1, zl + 1)]
    for y in (-30, -14):
        out.append(box(4, 7, y, y + 3.5, zl - BEAM_H - 1, zl - 7))
    return out


def base(p):
    g, _, _ = _s(p)
    fan, fan_holes = _gap_fan(p)
    dm, dm_holes = _duct_mounts(p)
    hub, hub_holes = _hub(p)
    so, so_holes = _sockets(p)
    s = fuse([body(p), fan] + dm + hub + so)
    zl = p["z_lap"]
    keep_clear = _laptop_clear(p, zl, zl + 400, g)   # nothing added may enter the slot
    return cut(s, fan_holes + dm_holes + hub_holes + so_holes + _ties(p) + keep_clear)
