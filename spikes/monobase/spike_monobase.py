# Layout 1 spike: ONE-PIECE BASE (body + 4 splayed legs in a single print).
# Run: freecadcmd spike_monobase.py   (throwaway, rough geometry, honest proportions)
# Axes: X = laptop depth (front 0, hinge 250), Y = thickness (lid +Y, duct -Y), Z up.
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import FreeCAD as App
import Part
from FreeCAD import Vector as V
from tools import checks, render

HERE = os.path.join(ROOT, "spikes", "monobase")
SCREEN = os.path.join(ROOT, "renders", "spike-monobase.html")

# ---------------- parameters ----------------
LID_DEG = 7.0
GFAN_CX = 80.0            # gap fan center x (shifted back so the front arch clears it)
GFAN_CY = 30.0            # gap fan center y (under the V between base and lid)
BOLT_D, BOLT_HOLE = 4, 4.4
NUT_AF, NUT_T = 7.2, 3.4  # M4 nut across flats / thickness
RIM_T, RIM_H = 5.4, 25    # slot wall thickness / height above the slot floor
CLR = 0.6                 # laptop clearance in slot
DECK_T = 10               # deck thickness (under laptop bottom edge)
NOZ_H = 30                # nozzle height (fan top to slot floor)
BEAM_H = 34               # arch beam depth below deck
LID_OUT = 30              # deck edge beyond lid outer face (measured across the lid)
FRONT_TOWER_H = 90
TOWER_U = (142, 185)      # lid tower positions along the lid
TOWER_H = 216             # = 0.6 * 360
HUB = (69, 41, 18)
# leg (xf, yf) foot and (xt, yt) top attach; splay mostly in Y
LEG_FOOT_Y = (-80, 112)   # duct side / lid side feet
LEG_TOP = {"FD": (14, -34), "FL": (14, 70), "RD": (236, -34), "RL": (236, 58)}
LEG_FOOT_X = {"F": 20, "R": 230}

# ---------------- reuse macro geometry (laptop, fans, duct) ----------------
ns = {"__name__": "rig"}
exec(open(os.path.join(ROOT, "laptop_cooling_rig.FCMacro")).read(), ns)
gap = 250 * math.sin(math.radians(LID_DEG))
ns["PARAMS"] = [(p[0], round(gap, 3), p[2]) if p[0] == "gap" else
                (p[0], GFAN_CX, p[2]) if p[0] == "gfan_cx" else p for p in ns["PARAMS"]]
doc = ns["build"](); doc.recompute()
P = lambda n: float(doc.Params.get(n))
L, LAP_D, LAP_W, BASE_T, LID_T = P("z_lap"), P("lap_d"), P("lap_w"), P("base_t"), P("lid_t")
lid_x, lid_y, ang = P("lid_x"), P("lid_y"), math.degrees(math.asin(gap / LAP_D))
duct_bot, duct_cx = P("duct_bot"), P("duct_cx")
ref_base, ref_lid = doc.Ref_LaptopBase.Shape, doc.Ref_LaptopLid.Shape
ref_f120 = [doc.Ref_Fan120A.Shape, doc.Ref_Fan120B.Shape]
duct0 = doc.Duct.Shape

# ---------------- helpers ----------------
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def fuse(lst):
    s = lst[0]
    for o in lst[1:]:
        s = s.fuse(o)   # sequential: the multi-fuse produced an inverted solid with the lofted legs
    return s

def cut(base, lst):
    return base.cut(fuse(lst) if len(lst) > 1 else lst[0])

def lidframe(s):
    """local (u along lid from front, v across lid, z) -> global, same as the lid ref."""
    s = s.copy(); s.rotate(V(0, 0, 0), V(0, 0, -1), ang); s.translate(V(lid_x, lid_y, 0)); return s

def lbox(u0, u1, v0, v1, z0, z1):
    return lidframe(box(u0, u1, v0, v1, z0, z1))

def vcyl(x, y, z0, z1, d):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))

def hexprism(x, y, z0, h):
    r = NUT_AF / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(60 * i)), y + r * math.sin(math.radians(60 * i)), z0) for i in range(6)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, h))

def lhex(u, v, z0, h):
    return lidframe(hexprism(u, v, z0, h))

def poly_prism(pts, z0, z1):
    p = [V(x, y, z0) for x, y in pts]
    return Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, 0, z1 - z0))

# ---------------- laptop footprint (XY hull of base + lid + V) ----------------
c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
P0 = (lid_x, lid_y); P1 = (lid_x + 250 * c, lid_y - 250 * s_)
P3 = (P0[0] + LID_T * s_, P0[1] + LID_T * c); P2 = (P1[0] + LID_T * s_, P1[1] + LID_T * c)
hull = checks._hull([(0, 0), (250, 0), (0, BASE_T), (250, BASE_T), P0, P1, P2, P3])
def offset_prism(d, z0, z1):
    f = Part.Face(Part.makePolygon([V(x, y, 0) for x, y in hull] + [V(*hull[0], 0)]))
    f = f.makeOffset2D(d, 2)
    f = f.Faces[0] if f.Faces else f
    f.translate(V(0, 0, z0))
    return f.extrude(V(0, 0, z1 - z0))

def y_lid_out(x):  # global y of the lid outer face at x
    return P3[1] + (P2[1] - P3[1]) * (x - P3[0]) / (P2[0] - P3[0])
OUTSHIFT = LID_OUT / math.cos(math.radians(ang))

# ---------------- BASE: rim + front tower + deck + gap fan nozzle + arches + legs ----------------
zd = L - DECK_T
# slot rim (walls around the laptop's bottom edge), clipped so nothing rises past x=250 (exhaust keep-out)
rim = offset_prism(RIM_T + CLR, L, L + RIM_H).cut(offset_prism(CLR, L - 1, L + RIM_H + 1))
rim = rim.common(box(-RIM_T - CLR - 1, 250, -100, 200, L, L + RIM_H))

# front tower: slab + cheeks + a tooth in the V, laptop's front edge drops in from above
ft = box(-RIM_T - CLR, 16, -RIM_T - CLR, P3[1] + 7, L - 1, L + FRONT_TOWER_H)
laptop_cut = [box(-CLR, 251, -CLR, BASE_T + CLR, L, L + 400),
              lbox(-CLR, 251, -CLR, LID_T + CLR, L, L + 400)]
ft = cut(ft, laptop_cut)

# deck strip hugging the laptop (lid side edge follows the lid slope)
xa, xb = -RIM_T - CLR, 252
strip = poly_prism([(xa, -RIM_T - CLR), (xb, -RIM_T - CLR),
                    (xb, y_lid_out(xb) + OUTSHIFT), (xa, y_lid_out(xa) + OUTSHIFT)], zd, L)
# gap fan carrier + nozzle (92 fan hangs underneath, blows up into the V under the lid)
gx0, gx1, gy0, gy1 = GFAN_CX - 50, GFAN_CX + 50, GFAN_CY - 50, GFAN_CY + 50
carrier = box(gx0, gx1, gy0, gy1, L - NOZ_H, L)
fan_z1 = L - NOZ_H
sl_x0, sl_x1 = GFAN_CX - 40, GFAN_CX + 40
sl_y0 = BASE_T + 1.5
sl_y1 = BASE_T + gap * (1 - sl_x1 / LAP_D) - 1.5
def rect(x0, x1, y0, y1, z):
    p = [V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)]
    return Part.makePolygon(p + [p[0]])
noz = Part.makeLoft([rect(GFAN_CX - 43, GFAN_CX + 43, GFAN_CY - 43, GFAN_CY + 43, fan_z1 - 0.5),
                     rect(sl_x0, sl_x1, sl_y0, sl_y1, L + 0.5)], True, True)
# fan screw holes (M4 self-tap into plastic, from below)
fan_holes = [vcyl(GFAN_CX + sx * 41.25, GFAN_CY + sy * 41.25, fan_z1 - 1, fan_z1 + 12, 3.6)
             for sx in (-1, 1) for sy in (-1, 1)]
# duct-side wing under the pedestals + hub holder
wing = box(66, 232, -58, -RIM_T - CLR + 0.5, zd, L)
# arch beams joining each leg pair (inverted U, underside arched instead of a flat bridge)
def arch_beam(x0, x1, y0, y1, rise=22, R=95):
    b = box(x0, x1, y0, y1, zd - BEAM_H, L)
    cyl = Part.makeCylinder(R, x1 - x0 + 2, V(x0 - 1, (y0 + y1) / 2, zd - BEAM_H - R + rise), V(1, 0, 0))
    return b.cut(cyl)
beams = [arch_beam(-RIM_T - CLR, 30, -60, 92), arch_beam(218, 252, -60, 76)]
# long ribs under the deck (arched underside), duct side in global frame, lid side in lid frame
def arch_rib_y(x0, x1, y0, y1, rise=20, R=150):
    b = box(x0, x1, y0, y1, zd - 30, zd + 1)
    cyl = Part.makeCylinder(R, y1 - y0 + 2, V((x0 + x1) / 2, y0 - 1, zd - 30 - R + rise), V(0, 1, 0))
    return b.cut(cyl)
rib_d = arch_rib_y(20, 235, -40, -34)
rib_l = lidframe(arch_rib_y(130, 250, 28, 34))

# legs: lofted teardrop sections, flared at the arch, slightly bowed
def ellipse_wire(cx, cy, z, a, b):
    e = Part.Ellipse(V(cx, cy, z), a, b)       # major axis along X ...
    w = Part.Wire(e.toShape())
    w.rotate(V(cx, cy, z), V(0, 0, 1), 90)     # ... turned to Y (splay direction)
    return w
def leg(xt, yt, xf, yf):
    zt = L - 14
    bow = 6 * (1 if yf > yt else -1)
    secs = [(0.0, 20, 14), (0.42, 13, 9.5), (0.80, 17, 12.5), (1.0, 26, 15)]
    ws = []
    for t, a, b in secs:
        x = xf + (xt - xf) * t
        y = yf + (yt - yf) * t + bow * math.sin(math.pi * t)
        ws.append(ellipse_wire(x, y, zt * t, a, b))
    return Part.makeLoft(ws, True, False)
legs = [leg(LEG_TOP["FD"][0], LEG_TOP["FD"][1], LEG_FOOT_X["F"], LEG_FOOT_Y[0]),
        leg(LEG_TOP["FL"][0], LEG_TOP["FL"][1], LEG_FOOT_X["F"], LEG_FOOT_Y[1]),
        leg(LEG_TOP["RD"][0], LEG_TOP["RD"][1], LEG_FOOT_X["R"], LEG_FOOT_Y[0]),
        leg(LEG_TOP["RL"][0], LEG_TOP["RL"][1], LEG_FOOT_X["R"], LEG_FOOT_Y[1])]

# duct pedestals (bolt onto duct lugs) and hub holder walls
PED = [(71, 85), (215, 229)]
PED_Y = (-50, -26); BOLT_Y = -38
peds = [box(x0, x1, PED_Y[0], PED_Y[1], zd, duct_bot) for x0, x1 in PED]
hx0, hy0 = 102, -47
hub_walls = [box(hx0 - 3, hx0 + HUB[0] + 3, hy0 - 3, hy0, L, L + 16),
             box(hx0 - 3, hx0, hy0 - 3, -RIM_T - CLR + 0.5, L, L + 16),
             box(hx0 + HUB[0], hx0 + HUB[0] + 3, hy0 - 3, -RIM_T - CLR + 0.5, L, L + 16)]

base = fuse([rim, ft, strip, carrier, wing, rib_d, rib_l] + beams + legs + peds + hub_walls)

# ---- cuts ----
cuts = [noz] + fan_holes
# lid-side rim removed where the lid towers stand
for u in TOWER_U:
    cuts.append(lbox(u - 8, u + 30, LID_T + 0.2, LID_T + RIM_T + 3, L, L + RIM_H + 2))
# tower bolt holes + nut pockets from below
for u in TOWER_U:
    for du in (-1, 23):
        cuts += [lidframe(vcyl(u + du, 22.5, zd - 1, L + 1, BOLT_HOLE)), lhex(u + du, 22.5, zd - 1, NUT_T + 1)]
# duct pedestal bolts + nut slots (nut slides in from the -Y face)
for x0, x1 in PED:
    xc = (x0 + x1) / 2
    cuts += [vcyl(xc, BOLT_Y, duct_bot - 24, duct_bot + 1, BOLT_HOLE),
             box(xc - NUT_AF / 2, xc + NUT_AF / 2, PED_Y[0] - 1, BOLT_Y + 3.7, duct_bot - 14, duct_bot - 14 + NUT_T)]
# hub holder: knob window (-Y wall) and port windows in the end walls
cuts += [box(hx0 + 25, hx0 + 47, hy0 - 4, hy0 + 0.5, L + 5, L + 17),
         box(hx0 - 4, hx0 + 1, -40, -14, L + 3, L + 17),
         box(hx0 + HUB[0] - 1, hx0 + HUB[0] + 4, -40, -14, L + 3, L + 17)]
# cable path: floor groove from hub to the rear pedestal, vertical groove up the pedestal, zip-tie slots
cuts += [box(hx0 + HUB[0] + 3, 218.5, BOLT_Y - 5, BOLT_Y + 5, L - 4, L + 1),
         box(215, 218.5, BOLT_Y - 5, BOLT_Y + 5, L - 4, duct_bot + 1)]
for xs in (190, 205):
    cuts += [box(xs, xs + 3.5, -52, -46, zd - 1, L + 1), box(xs, xs + 3.5, -30, -24, zd - 1, L + 1)]
base = cut(base, cuts)

# ---------------- LID TOWERS (blue, bolt on top of the deck) ----------------
def tower(u):
    body = lbox(u, u + 22, LID_T + CLR, LID_T + CLR + 8, L, L + TOWER_H)
    flange = lbox(u - 5, u + 27, LID_T + CLR, 30, L, L + 9)
    # full-height tapered web (T section): the 8 mm plate alone has I ~ 1e3 mm4 on a 216 mm lever,
    # the web (23 mm deep at the root, tapering to 0 at the tip) raises it ~10x
    pts = [V(u + 7, LID_T + CLR + 8, L + 9), V(u + 7, 30, L + 9), V(u + 7, LID_T + CLR + 8, L + TOWER_H)]
    gus = lidframe(Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(8, 0, 0)))
    t = fuse([body, flange, gus])
    holes = []
    for du in (-1, 23):
        holes += [lidframe(vcyl(u + du, 22.5, L - 1, L + 10, BOLT_HOLE)),
                  lidframe(vcyl(u + du, 22.5, L + 7, L + 10, 8.6))]
    return cut(t, holes)
towers = [tower(u) for u in TOWER_U]

# ---------------- DUCT (macro duct + two lugs that bolt to the pedestals) ----------------
lugs = []
holes = []
for x0, x1 in PED:
    xc = (x0 + x1) / 2
    lx0, lx1 = (x0, x1 + 1.5) if xc < duct_cx else (x0 - 1.5, x1)
    lugs.append(box(lx0, lx1, BOLT_Y - 8, BOLT_Y + 8, duct_bot, duct_bot + 6))
    holes += [vcyl(xc, BOLT_Y, duct_bot - 1, duct_bot + 7, BOLT_HOLE), vcyl(xc, BOLT_Y, duct_bot + 4, duct_bot + 7, 8.6)]
duct = cut(fuse([duct0] + lugs), holes)

# ---------------- references ----------------
gfan = box(GFAN_CX - 46, GFAN_CX + 46, GFAN_CY - 46, GFAN_CY + 46, fan_z1 - 14, fan_z1)
laptop = Part.makeCompound([ref_base, ref_lid])
lb = laptop.BoundBox
laptop_com = V((lb.XMin + lb.XMax) / 2, (lb.YMin + lb.YMax) / 2, L + LAP_W / 2)
exhaust = box(250, 330, -200, 300, L, L + 500)

print('BASEBB', base.BoundBox)
parts = {"Base (body+legs)": base, "LidTowerA": towers[0], "LidTowerB": towers[1], "Duct": duct}
ok = checks.report(parts, refs=[ref_base, ref_lid, ref_f120[0], ref_f120[1], gfan],
                   laptop=(2.5, laptop_com), keepout=[exhaust])
tip, com, _ = checks.tip_margin(parts, (2.5, laptop_com))

# ---------------- render ----------------
items = [(base, render.ORANGE), (towers[0], render.BLUE), (towers[1], render.BLUE), (duct, render.GREEN),
         (gfan, render.GREEN), (ref_f120[0], render.GREEN), (ref_f120[1], render.GREEN), (laptop, render.GREY)]
items_nl = items[:-1]
rows = "".join(
    f"<tr><td>{n}</td><td>{s.BoundBox.XLength:.0f} x {s.BoundBox.YLength:.0f} x {s.BoundBox.ZLength:.0f}</td>"
    f"<td>{s.Volume * checks.PETG * checks.INFILL:.0f}</td></tr>" for n, s in parts.items())
extra = (f"<table style='margin:12px 0;border-collapse:collapse;font-size:14px'>"
         f"<tr><th align=left style='padding:2px 14px 2px 0'>Part</th><th align=left style='padding:2px 14px 2px 0'>Bbox X x Y x Z mm</th><th align=left>~grams</th></tr>{rows}</table>"
         f"<p>Tip angle with a 2.5 kg laptop: <b>{tip:.1f} deg</b> (target 15). Lid at {LID_DEG:.0f} deg. "
         f"Orange = structure, blue = laptop-holding, green = duct and fans, grey = laptop.</p>")
html = render.page("Layout 1: One-piece base",
                   "Body and all four splayed legs are one print: a compact cradle with the slot, gap-fan nozzle, hub holder and cable "
                   "grooves, legs splaying mostly sideways in Y. Lid towers and the duct bolt on.",
                   items, extra_html=extra)
os.makedirs(os.path.dirname(SCREEN), exist_ok=True)
open(SCREEN, "w").write(html)
render.save_png(os.path.join(HERE, "lid_front.png"), items, render.VIEWS["Lid side, from the front"])
render.save_png(os.path.join(HERE, "no_laptop.png"), items_nl, (0.6, -0.8, 0.5))
print("done; checks ok =", ok)
