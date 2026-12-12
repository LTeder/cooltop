# Layout 3 spike: split clamshell. Two halves (duct side / lid side) split along the slot,
# bolted across the slot below the laptop's bottom edge; shims between them tune the slot width.
# Axes as the macro: X = laptop depth (front 0, hinge at lap_d), Y = thickness (lid +Y, duct -Y), Z up.
import math
import os
import sys

sys.path.insert(0, "/Users/logan/Desktop/wip/cooltop")
import FreeCAD as App
import Part
from FreeCAD import Vector as V
from tools import checks, render

HERE = "/Users/logan/Desktop/wip/cooltop/spikes/halves"
SCREEN = "/Users/logan/Desktop/wip/cooltop/.superpowers/brainstorm/11040-1797112422/content/spike-halves.html"

# ---------------- parameters (all mm) ----------------
lap_d, lap_w, base_t, lid_t = 250.0, 360.0, 19.0, 6.0   # laptop (base_t/lid_t are guesses)
lid_deg = 7.0
clr = 1.0               # laptop-to-wall clearance
shim = 2.0              # washer stack between the halves at each bolt (tunes slot width)
bolt_d, head_d, head_h = 4.5, 8.5, 4.5   # M4 clearance, counterbore
nut_af, nut_h = 7.5, 3.6                 # M4 nut pocket
bolt_x = [12, 172, 207, 242]             # bolt positions along X
bolt_z_off = 18                          # bolt axis below the laptop bottom edge
tan_a = math.tan(math.radians(lid_deg))
cos_a = math.cos(math.radians(lid_deg))

# take z_lap and the duct from the original macro
ns = {"__name__": "rig"}
exec(open("/Users/logan/Desktop/wip/cooltop/laptop_cooling_rig.FCMacro").read(), ns)
mdoc = ns["build"]()
z_lap = float(mdoc.Params.get("z_lap"))
duct_cx = float(mdoc.Params.get("duct_cx"))
duct_bot = float(mdoc.Params.get("duct_bot"))
y_back = float(mdoc.Params.get("y_back"))
y_trans = float(mdoc.Params.get("y_trans"))
duct_shape = mdoc.Duct.Shape.copy()
fan120 = [mdoc.getObject(n).Shape.copy() for n in ("Ref_Fan120A", "Ref_Fan120B")]

# duct half
spine_t = 10.0           # back wall thickness (y -11..-1)
spine_z0 = z_lap - 68    # bottom of the spine / fan plate level
wall_up = 45.0           # back wall above the laptop bottom edge (must stay under the duct flange)
foot_y_duct = -105.0
# gap fan
gf_cx, gf_cy, gf_z = 102.0, 47.0, spine_z0 + 3
fan92_t = 14.0
# lid half
rail_z0 = z_lap - 30
Yo = 66.0                # flat outer face of the lid-half rail
lwall_t, lwall_h = 6.0, 70.0
foot_y_lid = 152.0
tower_h = 216.0          # tower top above laptop bottom edge (0.6 * lap_w)
tower_p = [-190.0, -100.0]   # tower positions along the lid (p = distance from hinge, <0 toward front)


# ---------------- helpers ----------------
def P1(x):  # lid inner face y at x
    return base_t + (lap_d - x) * tan_a


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def prism(pts, z0, z1):
    w = Part.makePolygon([V(x, y, z0) for x, y in pts] + [V(pts[0][0], pts[0][1], z0)])
    return Part.Face(w).extrude(V(0, 0, z1 - z0))


def lbox(p0, p1, t0, t1, z0, z1):
    """box in the lid frame: p along lid (0 at hinge, <0 front), t outward from the inner lid face."""
    b = box(p0, p1, t0, t1, z0, z1)
    b.rotate(V(0, 0, 0), V(0, 0, 1), -lid_deg)
    b.translate(V(lap_d, base_t, 0))
    return b


def cyl_y(x, z, y0, y1, d):
    return Part.makeCylinder(d / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))


def cyl_z(x, y, z0, z1, d):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0), V(0, 0, 1))


def hex_y(x, z, y0, y1, af):
    r = af / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(60 * k)), y0, z + r * math.sin(math.radians(60 * k))) for k in range(6)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, y1 - y0, 0))


def fuse(shapes):
    s = shapes[0].multiFuse(shapes[1:]).removeSplitter()
    return s


def cut(s, tools):
    return s.cut(tools[0].multiFuse(tools[1:]) if len(tools) > 1 else tools[0]).removeSplitter()


def _interp(sizes, t):
    for (t0, a0, b0), (t1, a1, b1) in zip(sizes, sizes[1:]):
        if t <= t1 + 1e-9:
            f = (t - t0) / (t1 - t0)
            return a0 + (a1 - a0) * f, b0 + (b1 - b0) * f
    return sizes[-1][1:]


def leg(top, foot, ctrl_off, sizes, n=28):
    """Tapered teardrop leg: loft of egg-shaped sections along a quadratic curve top->foot.
    sizes: [(t, a, b)] a = half width along X, b = half depth in the splay plane."""
    p0, p1 = V(*top), V(*foot)
    c = p0 + V(*ctrl_off)
    wires = []
    ex = V(1, 0, 0)
    ts = [i * 1.04 / 10 for i in range(11)]
    for t in ts:
        a, b = _interp(sizes, t)
        pt = p0 * (1 - t) ** 2 + c * (2 * (1 - t) * t) + p1 * (t * t)
        tan = (p0 * (-2 * (1 - t)) + c * (2 * (1 - 2 * t)) + p1 * (2 * t))
        tan.normalize()
        em = tan.cross(ex)
        em.normalize()
        exx = em.cross(tan)
        exx.normalize()
        pts = []
        for k in range(n):
            th = 2 * math.pi * k / n
            u = a * math.sin(th) * (1 - 0.28 * math.cos(th))
            v = b * math.cos(th)
            pts.append(pt + exx * u + em * v)
        wires.append(Part.makePolygon(pts + [pts[0]]))
    s = Part.makeLoft(wires, True, True)
    # flat foot: slice off everything below the floor
    s = s.common(box(-500, 800, -500, 800, 0, 1000))
    return s


LEG_SIZES = [(0.0, 22, 22), (0.18, 20, 19), (0.5, 15.5, 15), (0.8, 13, 13.5), (1.04, 12, 13.5)]

# ---------------- reference parts ----------------
def ref_lid():
    a = math.radians(lid_deg)
    A = (lap_d, base_t)
    u = (-math.cos(a), math.sin(a))
    n = (math.sin(a), math.cos(a))
    B = (A[0] + lap_d * u[0], A[1] + lap_d * u[1])
    C = (B[0] + lid_t * n[0], B[1] + lid_t * n[1])
    D = (A[0] + lid_t * n[0], A[1] + lid_t * n[1])
    return prism([A, B, C, D], z_lap, z_lap + lap_w)


ref_base = box(0, lap_d, 0, base_t, z_lap, z_lap + lap_w)
ref_lid_s = ref_lid()
ref_fan92 = box(gf_cx - 46, gf_cx + 46, gf_cy - 46, gf_cy + 46, gf_z, gf_z + fan92_t)
refs = [ref_base, ref_lid_s, ref_fan92] + fan120
laptop_all = ref_base.fuse(ref_lid_s)
laptop_com = V(lap_d / 2, 18.0, z_lap + lap_w / 2)
keepout = [box(lap_d, 330, -300, 400, z_lap, z_lap + 400)]

# bolt contact planes (flat faces, perpendicular to the bolt axis)
bolts = []
for xb in bolt_x:
    yc = P1(xb + 9) - 1.0      # face of the lid-half boss
    bolts.append((xb, yc, z_lap - bolt_z_off))

# ---------------- duct-side half ----------------
d = []
d.append(box(-5, 255, -spine_t - 1, -1, spine_z0, z_lap))              # spine, under the laptop edge
d.append(box(0, 245, -spine_t - 1, -1, z_lap, z_lap + wall_up))         # back wall, holds the base
d.append(box(0, 245, -spine_t - 1, 11, z_lap - 10, z_lap))              # seat lip under the base
d.append(box(-5, 0, -spine_t - 1, 11, z_lap - 10, z_lap + 30))          # front end stop: laptop cannot slide forward (rear stays open: exhaust)
# legs (splay -Y)
d.append(leg((22, -10, spine_z0 + 30), (10, foot_y_duct, -4), (0, -62, -45), LEG_SIZES))
d.append(leg((232, -10, spine_z0 + 30), (238, foot_y_duct, -4), (0, -62, -45), LEG_SIZES))
# bolt pads: reach across the slot to the lid half, shim gap at the end
for xb, yc, zb in bolts:
    d.append(box(xb - 8, xb + 8, -5, yc - shim, zb - 7, zb + 7))
# gap fan plate + nozzle tab
d.append(box(gf_cx - 51, gf_cx + 51, -5, gf_cy + 48, spine_z0, spine_z0 + 3))
d.append(box(gf_cx - 30, gf_cx + 30, -6, 1.5, gf_z + fan92_t, z_lap - 25))
# nozzle: loft 92 square -> slot under the lid gap
xs0, xs1, ylo = 66.0, 138.0, 20.5
top_in = [(xs0, ylo), (xs1, ylo), (xs1, P1(xs1) - 3), (xs0, P1(xs0) - 3)]
top_out = [(xs0 - 2, ylo - 2), (xs1 + 2, ylo - 2), (xs1 + 2, P1(xs1 + 2) - 1), (xs0 - 2, P1(xs0 - 2) - 1)]
zn0, zn1 = gf_z + fan92_t, z_lap - 1


def quad_wire(pts, z):
    return Part.makePolygon([V(x, y, z) for x, y in pts] + [V(pts[0][0], pts[0][1], z)])


def sq(cx, cy, h):
    return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]


def lerp_pts(p, q, t):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(p, q)]


bot_out, bot_in = sq(gf_cx, gf_cy, 47), sq(gf_cx, gf_cy, 44)
zA, zB = zn0 + 14, z_lap - 17      # straight up to zA, taper to the slot by zB, straight slot to the top
noz_out = Part.makeLoft([quad_wire(bot_out, zn0), quad_wire(bot_out, zA), quad_wire(top_out, zB), quad_wire(top_out, zn1)], True, True)
noz_in = Part.makeLoft([quad_wire(bot_in, zn0 - 2), quad_wire(bot_in, zA), quad_wire(top_in, zB), quad_wire(top_in, zn1 + 2)], True, True)
nozzle = noz_out.cut(noz_in)
d.append(nozzle)
# duct stand: two pillars + foot beam + hub cradle
py0, py1 = y_back, y_trans
d.append(box(85, 215, py0, -1, spine_z0, spine_z0 + 14))                 # foot beam
d.append(box(85, 111, py0, py1, spine_z0, duct_bot))                     # pillar
d.append(box(189, 215, py0, py1, spine_z0, duct_bot))                    # pillar
d.append(box(111, 189, py0, py0 + 3, spine_z0 + 14, spine_z0 + 20))      # cradle front stop (low, hub drops in)
d.append(box(111, 119, -45, -30, spine_z0 + 14 + 22, spine_z0 + 14 + 26))  # hold-down tabs
d.append(box(181, 189, -45, -30, spine_z0 + 14 + 22, spine_z0 + 14 + 26))
duct_half = fuse(d)

dc = []
for xb, yc, zb in bolts:
    dc.append(cyl_y(xb, zb, -spine_t - 2, yc, bolt_d))
    dc.append(cyl_y(xb, zb, -spine_t - 2, -spine_t - 2 + head_h + 1, head_d))   # counterbore
# fan plate: bore + 4 screw holes
dc.append(cyl_z(gf_cx, gf_cy, spine_z0 - 1, spine_z0 + 4, 88))
for sx in (-1, 1):
    for sy in (-1, 1):
        dc.append(cyl_z(gf_cx + sx * 41.25, gf_cy + sy * 41.25, spine_z0 - 1, spine_z0 + 4, 4.5))
dc.append(box(116, 128, -spine_t - 2, 0, spine_z0 + 20, spine_z0 + 30))          # cable port through the spine
dc.append(box(197, 207, py0 - 1, py0 + 6, spine_z0 + 14, duct_bot - 5))          # cable groove up the pillar
for ys in (-50, -17):                                                             # zip-tie slots for the hub
    dc.append(box(120, 128, ys, ys + 3, spine_z0 - 1, spine_z0 + 15))
for ys in (-52.5, -45):                                                           # DC barrel strain relief
    dc.append(box(165, 173, ys, ys + 3, spine_z0 - 1, spine_z0 + 15))
for px in (98, 202):                                                              # duct mounting holes (blind, vertical)
    dc.append(cyl_z(px, (py0 + py1) / 2, duct_bot - 25, duct_bot + 1, 3.4))
duct_half = cut(duct_half, dc)

# ---------------- lid-side half ----------------
l = []
l.append(prism([(-5, P1(-5)), (255, P1(255)), (255, Yo), (-5, Yo)], rail_z0, z_lap))         # rail under the lid
l.append(lbox(-243, -5, lid_t + clr, lid_t + clr + lwall_t, z_lap - 1, z_lap + lwall_h))      # wall behind the lid
l.append(lbox(-256, -243, lid_t + clr, lid_t + clr + lwall_t, z_lap - 1, z_lap + 30))           # wall runs past the lid's front edge
l.append(lbox(-256, -251, 0, lid_t + clr + lwall_t, z_lap - 1, z_lap + 30))                      # front end stop
for pc in tower_p:                                                                              # tower socket bosses
    l.append(lbox(pc - 14, pc + 14, lid_t + clr + lwall_t, lid_t + clr + lwall_t + 13, z_lap - 1, z_lap + lwall_h))
for xb, yc, zb in bolts:
    l.append(box(xb - 9, xb + 9, yc, Yo + 2, zb - 7, zb + 7))
l.append(leg((22, 56, rail_z0 + 3), (10, foot_y_lid, -4), (0, 62, -45), LEG_SIZES))
l.append(leg((232, 50, rail_z0 + 3), (238, foot_y_lid, -4), (0, 62, -45), LEG_SIZES))
lid_half = fuse(l)
lc = [box(xs0 - 14, xs1 + 14, 0, Yo + 5, rail_z0 - 1, z_lap - 15)]   # notch: nozzle taper passes through the rail
for xb, yc, zb in bolts:
    lc.append(cyl_y(xb, zb, yc - 1, Yo + 3, bolt_d))
    lc.append(hex_y(xb, zb, Yo - nut_h, Yo + 3, nut_af))       # captive nut pocket, open at the outer face
t0 = lid_t + clr + lwall_t
for pc in tower_p:
    lc.append(lbox(pc - 9.2, pc + 9.2, t0, t0 + 8.4, z_lap + 20, z_lap + lwall_h + 1))   # tower socket
lid_half = cut(lid_half, lc)

# ---------------- towers (separate, print flat) ----------------
towers = {}
for i, pc in enumerate(tower_p):
    body = lbox(pc - 9, pc + 9, lid_t + clr, t0 + 8.4, z_lap + lwall_h, z_lap + tower_h)
    tang = lbox(pc - 9, pc + 9, t0 + 0.2, t0 + 8.2, z_lap + 22, z_lap + lwall_h)
    towers[f"Tower{'AB'[i]}"] = body.fuse(tang).removeSplitter()

parts = {"DuctHalf": duct_half, "LidHalf": lid_half, **towers, "Duct": duct_shape}

ok = checks.report(parts, refs=refs, laptop=(2.5, laptop_com), keepout=keepout)
ang, com, hull = checks.tip_margin(parts, (2.5, laptop_com))

# ---------------- render ----------------
LID_ORANGE = (0.96, 0.66, 0.34)
washers = []
for xb, yc, zb in bolts:
    washers.append(Part.makeCylinder(4.5, shim, V(xb, yc - shim, zb), V(0, 1, 0)))
shim_shape = washers[0].fuse(washers[1:])
items = [(duct_half, render.ORANGE), (lid_half, LID_ORANGE), (towers["TowerA"], render.BLUE),
         (towers["TowerB"], render.BLUE), (duct_shape, render.GREEN), (ref_fan92, render.GREEN),
         (fan120[0], render.GREEN), (fan120[1], render.GREEN), (shim_shape, render.GREY)]
laptop_item = (laptop_all, render.GREY)

rows = ""
for n, s in parts.items():
    b = s.BoundBox
    g = s.Volume * checks.PETG * checks.INFILL
    rows += f"<tr><td>{n}</td><td>{b.XLength:.0f} x {b.YLength:.0f} x {b.ZLength:.0f}</td><td>{g:.0f}</td></tr>"
extra = (
    '<div style="margin:12px 0;font-size:14px">'
    '<table style="border-collapse:collapse" cellpadding="4"><tr><th align="left">part</th>'
    '<th align="left">bbox mm</th><th align="left">~g</th></tr>' + rows + "</table>"
    f'<p>Tip angle with a 2.5 kg laptop: <b>{ang:.1f} deg</b> (want 15+). Checks: <b>{"OK" if ok else "FAILED"}</b>.</p>'
    '<p>Dark orange = duct-side half, light orange = lid-side half, blue = towers, green = duct and fans, '
    'grey = laptop and shim washers. Halves clamp with 4 x M4 bolts under the laptop edge; '
    f'{shim:.0f} mm of washers per bolt sets the slot width.</p></div>')
html = render.page(
    "Layout 3: Split clamshell",
    "The base is two halves split along the slot, each with its own pair of splayed legs; four M4 bolts "
    "clamp them across the slot under the laptop, and washers tune the slot width. The lid half takes the "
    "towers; the duct half carries the manifold stand, hub cradle and gap fan.",
    items + [laptop_item], extra_html=extra)
os.makedirs(os.path.dirname(SCREEN), exist_ok=True)
open(SCREEN, "w").write(html)
render.save_png(os.path.join(HERE, "lid_front.png"), items + [laptop_item], render.VIEWS["Lid side, from the front"])
render.save_png(os.path.join(HERE, "no_laptop.png"), items, (1, 1.1, -0.9))
if os.environ.get("EXTRA_VIEWS"):
    for k, v in {"below": (0.6, -0.8, 1.1), "end": (1, 0, 0), "back": (-1.2, 1, -0.7), "side": (0, 1, 0)}.items():
        render.save_png(os.environ["EXTRA_VIEWS"] + "/" + k + ".png", items, v)
print("wrote", SCREEN)
