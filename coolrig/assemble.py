"""All parts from the Params sheet; (re)build them in a FreeCAD document."""
import os
import sys

import FreeCAD as App

from . import base, duct, fasteners, geom, legs, params, towers, tpu

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from tools import checks  # noqa: E402

PETG_COLORS = [(0.20, 0.45, 0.75), (0.85, 0.45, 0.15), (0.30, 0.65, 0.35), (0.60, 0.40, 0.70)]


def parts(p):
    fasteners.reset()
    out = {"Base": (base.base(p), "PETG"),
           "LidTowerA": (towers.tower(p, 0), "PETG"),
           "LidTowerB": (towers.tower(p, 1), "PETG"),
           "Duct": (duct.duct(p), "PETG")}
    out.update({k: (v, "TPU") for k, v in tpu.liners(p).items()})
    out.update({k: (v, "TPU") for k, v in tpu.feet(p).items()})
    return out


MAX_LEG_DEG = 30.0
MAX_VENT_BLOCKED = 0.15


def rule_failures(p):
    """Design rules the shape checks can't see. Call after parts(p) (it fills the bolt registry)."""
    out = [f"bolt: {j['name']} needs {j['clamp'] + p['nut_t']:.1f} mm, bolt_len is {p['bolt_len']:g}"
           for j in fasteners.joints() if j["clamp"] + p["nut_t"] > p["bolt_len"]]
    out += [f"bolt: {j['name']} bottoms out, hole is {j['depth']:.1f} mm deep and bolt_len is {p['bolt_len']:g}"
            for j in fasteners.joints() if j["depth"] is not None and j["depth"] < p["bolt_len"]]
    out += [f"leg {c} leans {legs.leg_axis_deg(p, c):.1f} deg (max {MAX_LEG_DEG:g})"
            for c in legs.CORNERS if legs.leg_axis_deg(p, c) > MAX_LEG_DEG]
    return out


def check(p, ps):
    rules = rule_failures(p)
    blocked = base.vent_blocked(p, ps["Base"][0])
    if blocked > MAX_VENT_BLOCKED:
        rules.append(f"side exhaust {blocked:.0%} covered by the base (max {MAX_VENT_BLOCKED:.0%})")
    refs = list(geom.references(p).values())
    return checks.report({k: v[0] for k, v in ps.items()}, refs=refs,
                         laptop=(p["lap_kg"], geom.laptop_com(p)), keepout=[geom.exhaust(p)],
                         materials={k: v[1] for k, v in ps.items()}, rules=rules)


def _feature(doc, name, shape, group):
    o = doc.getObject(name) or doc.addObject("Part::Feature", name)
    o.Shape = shape
    if o not in group.Group:
        group.addObject(o)
    return o


def _group(doc, name, label):
    g = doc.getObject(name) or doc.addObject("App::DocumentObjectGroup", name)
    g.Label = label
    return g


def build(doc=None):
    """Rebuild every part from the Params sheet (created if missing). Returns the document."""
    doc = doc or App.newDocument("IntegratedRig")
    p = params.derive(params.ensure_sheet(doc))
    ps = parts(p)
    groups = {"PETG": _group(doc, "PrintedPETG", "Printed PETG"),
              "TPU": _group(doc, "PrintedTPU", "Printed TPU")}
    refs = _group(doc, "References", "References")
    for name, (shape, mat) in ps.items():
        _feature(doc, name, shape, groups[mat])
    for name, shape in geom.references(p).items():
        _feature(doc, "Ref_" + name, shape, refs)
    doc.recompute()
    check(p, ps)
    if App.GuiUp:
        for i, (name, (_, mat)) in enumerate(ps.items()):
            vo = doc.getObject(name).ViewObject
            vo.ShapeColor = PETG_COLORS[i % 4] if mat == "PETG" else (0.15, 0.15, 0.15)
        for o in refs.Group:
            o.ViewObject.ShapeColor = (0.6, 0.6, 0.6)
            o.ViewObject.Transparency = 70
    return doc
