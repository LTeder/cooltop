"""Printability and stability checks for Part shapes.

    from tools.checks import report
    ok = report({"Base": shape, ...}, refs=[laptop_shape, ...], laptop=(2.5, com_vector))
"""
import itertools
import math

import FreeCAD as App
import Part

BED = 270.0          # Snapmaker U1, mm cube
PETG = 1.27e-3       # g/mm3
TPU = 1.21e-3        # g/mm3
INFILL = 0.45        # rough effective density of a printed part


def grams(shape, wall=1.2, infill=0.15, density=PETG):
    """Grams: shell of `wall` mm + `infill` share of the rest."""
    shell = min(shape.Area * wall, shape.Volume)
    return (shell + infill * max(shape.Volume - shell, 0.0)) * density


def overhang_area(shape, max_deg=45, bed_z=0.0, tol=0.3):
    """mm2 of downward faces more than `max_deg` from vertical, off the bed."""
    lim = -math.sin(math.radians(max_deg))
    area = 0.0
    for f in shape.Faces:
        pts, tris = f.tessellate(tol)
        for i, j, k in tris:
            a, b, c = pts[i], pts[j], pts[k]
            n = (b - a).cross(c - a)
            ln = n.Length
            if ln < 1e-12 or min(a.z, b.z, c.z) < bed_z + 0.01:
                continue
            if n.z / ln < lim:
                area += ln / 2
    return area


def fits_bed(shape, bed=BED, margin=5.0):
    b = shape.optimalBoundingBox(False)  # BoundBox is loose on lofts; False = ignore any mesh
    dims = sorted([b.XLength, b.YLength, b.ZLength])
    return all(d <= bed - margin + 0.01 for d in dims), dims


def tip_margin(parts, laptop=None, floor_tol=0.5):
    """Feet = vertices touching z=0. Returns (min tip angle deg, CoM, hull)."""
    feet = []
    for s in parts.values():
        feet += [(v.X, v.Y) for v in s.Vertexes if v.Z < floor_tol]
        for e in s.Edges:  # circles on the floor have one vertex; sample them
            if e.BoundBox.ZMax < floor_tol:
                feet += [(p.x, p.y) for p in e.discretize(16)]
    if len(feet) < 3:
        return None, None, []
    hull = _hull(feet)
    m_tot, mom = 0.0, App.Vector()
    for s in parts.values():
        for so in s.Solids:
            m = grams(so)
            mom += so.CenterOfMass * m
            m_tot += m
    if laptop:
        m, c = laptop[0] * 1000, laptop[1]
        mom += c * m
        m_tot += m
    com = mom * (1.0 / m_tot)
    best = 1e9
    for (x1, y1), (x2, y2) in zip(hull, hull[1:] + hull[:1]):
        ex, ey = x2 - x1, y2 - y1
        d = ((com.x - x1) * ey - (com.y - y1) * ex) / math.hypot(ex, ey)
        best = min(best, math.degrees(math.atan2(abs(d), com.z)) * (1 if d <= 0 else -1))
    return best, com, hull


def _hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]  # counter-clockwise


def report(parts, refs=(), laptop=None, keepout=(), materials=None, rules=()):
    """parts: {name: shape}; refs: shapes printed parts must not hit;
    keepout: shapes (e.g. exhaust zone) nothing may enter; materials: {name: "TPU"} (default PETG);
    rules: failure messages from design rules. Prints a table, returns ok."""
    ok, totals = True, {}
    materials = materials or {}
    print(f"{'part':16s} {'solids':>6s} {'valid':>5s} {'bbox mm':>18s} {'fits':>4s} {'~g':>5s}")
    for n, s in parts.items():
        fit, dims = fits_bed(s)
        mat = materials.get(n, "PETG")
        g = grams(s, density=TPU if mat == "TPU" else PETG)
        totals[mat] = totals.get(mat, 0.0) + g
        good = len(s.Solids) == 1 and s.isValid() and fit
        ok &= good
        print(f"{n:16s} {len(s.Solids):6d} {str(s.isValid()):>5s} {'x'.join(f'{d:.0f}' for d in dims):>18s} "
              f"{'yes' if fit else 'NO':>4s} {g:5.0f}{'' if good else '  <-- FIX'}")
    print("total " + ", ".join(f"{m} ~{g:.0f} g" for m, g in totals.items()))
    for r in rules:
        print(f"rule: {r}  <-- FIX"); ok = False
    for (a, sa), (b, sb) in itertools.combinations(parts.items(), 2):
        v = sa.common(sb).Volume
        if v > 1.0:
            print(f"overlap: {a} x {b} {v:.0f} mm3"); ok = False
    for n, s in parts.items():
        for i, r in enumerate(refs):
            v = s.common(r).Volume
            if v > 1.0:
                print(f"hits reference {i}: {n} {v:.0f} mm3"); ok = False
        for i, k in enumerate(keepout):
            v = s.common(k).Volume
            if v > 1.0:
                print(f"in keep-out zone {i}: {n} {v:.0f} mm3"); ok = False
    ang, com, hull = tip_margin(parts, laptop)
    if ang is None:
        print("tip: no feet found on z=0"); ok = False
    else:
        print(f"tip: CoM at ({com.x:.0f}, {com.y:.0f}, {com.z:.0f}), tips after {ang:.1f} deg "
              f"(want >= 15){'' if ang >= 15 else '  <-- FIX'}")
        ok &= ang >= 15
    print("CHECKS", "OK" if ok else "FAILED")
    return ok
