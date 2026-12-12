# Layout 2 spike: spine/cradle + two leg yokes bolted underneath. Throwaway, rough.
# Run: freecadcmd spike_yokes.py
import math, os, sys
ROOT = "/Users/logan/Desktop/wip/cooltop"
sys.path.insert(0, ROOT)
import FreeCAD as App
import Part
from FreeCAD import Vector as V
from tools import checks, render

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ROOT + "/spikes/yokes"
HERE = ROOT + "/spikes/yokes"
SCREEN = ROOT + "/.superpowers/brainstorm/11040-1797112422/content/spike-yokes.html"

# ---------------- parameters (mm) ----------------
lid_deg = 7.0
lap_d, lap_w, base_t, lid_t = 250.0, 360.0, 19.0, 6.0
clear = 1.0                      # slot clearance around laptop
wall = 6.0                       # cradle wall
zl = 130.0                       # laptop bottom edge height (floor -> slot floor)
fl_t = 12.0                      # slot floor thickness
zb = zl - fl_t                   # spine underside (yoke interface plane)
zt = zl + 14.0                   # cradle top (slot depth 14)
x_back = 249.0                   # spine ends before the exhaust keep-out (x>=250)
bolt_r, nut_af, nut_t, head_r, head_h = 2.25, 7.4, 3.4, 4.3, 4.0   # M4: hole, nut AF, nut thick, head recess
# gap fan (92) under the slot
gfan_cx, fan92, fan92_t, fan92_hole = 62.0, 92.0, 14.0, 82.5
blk_x0, blk_x1, blk_y0, blk_y1 = 6.0, 114.0, -16.0, 84.0
# yokes
yoke_T, yoke_flat, bar_w, bar_t = 22.0, 19.0, 44.0, 22.0
yokes = {  # xc = crossbar center, phi = lean from vertical (deg), sign +1 leans toward -x
    "YokeFront": dict(xc=156.0, phi=45.0, sign=+1, bx=(-12, 12), by=(9, 38)),
    "YokeRear":  dict(xc=224.0, phi=24.0, sign=-1, bx=(-12, 12), by=(9, 29)),
}
leg_a = dict(ua=(-40.0, 85.0), ub=(-88.0, 133.0), a_top=26.0, a_foot=13.0)
# towers (lid side), duct ledge on -Y side
tower_u0, tower_w, tower_frac = (100.0, 170.0), 30.0, 0.6
ledge_x = (95.0, 205.0); ledge_y0 = -76.0; ledge_t = 8.0
post_x = (102.0, 178.0); post_y = (-27.0, -5.0); post_bolt_y = (-9.0, -19.0)
hub_x = (126.0, 174.0); hub_in = (69.0, 41.0, 18.0)

# ---------------- reuse macro refs + duct ----------------
a = math.asin(lap_d and (lap_d * math.sin(math.radians(lid_deg))) / lap_d)
gap = lap_d * math.sin(a)
src = open(ROOT + "/laptop_cooling_rig.FCMacro").read()
ns = {"__name__": "rig"}
exec(src, ns)
OVR = {"leg_h": 100, "plate_t": 5, "support_h": zl - 105, "gap": gap}
ns["PARAMS"][:] = [(p[0], OVR.get(p[0], p[1]), p[2]) if len(p) > 1 else p for p in ns["PARAMS"]]
doc = ns["build"](); doc.recompute()
S = lambda n: doc.getObject(n).Shape
assert abs(float(doc.Params.get("z_lap")) - zl) < 1e-6
ref_base, ref_lid, ref_f1, ref_f2 = S("Ref_LaptopBase"), S("Ref_LaptopLid"), S("Ref_Fan120A"), S("Ref_Fan120B")
duct0 = S("Duct")
duct_bot = float(doc.Params.get("duct_bot"))
lid_x, lid_y = lap_d - lap_d * math.cos(a), base_t + gap
gfan_y = base_t + gap / 2
ref_fan92 = Part.makeBox(fan92, fan92, fan92_t, V(gfan_cx - fan92 / 2, gfan_y - fan92 / 2, zl - 32 - fan92_t))

# ---------------- helpers ----------------
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cylz(x, y, z0, z1, r=bolt_r):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))
def hexpocket(x, y, z0, slot=None, slot_len=14):
    R = nut_af / math.sqrt(3)
    pts = [V(x + R * math.cos(math.radians(60 * k + 30)), y + R * math.sin(math.radians(60 * k + 30)), z0) for k in range(6)]
    s = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, nut_t))
    if slot:  # side-entry slot toward (dx, dy)
        dx, dy = slot
        w = nut_af
        x0, x1 = (x - w / 2, x + w / 2) if dx == 0 else sorted((x, x + dx * slot_len))
        y0, y1 = (y - w / 2, y + w / 2) if dy == 0 else sorted((y, y + dy * slot_len))
        s = s.fuse(box(x0, x1, y0, y1, z0, z0 + nut_t))
    return s
def fuse(lst):
    s = lst[0].multiFuse(lst[1:]) if len(lst) > 1 else lst[0]
    return s.removeSplitter()
def lid_T(s):  # local lid frame (u along lid from front corner, v thickness) -> world
    s = s.copy(); s.rotate(V(0, 0, 0), V(0, 0, 1), -math.degrees(a)); s.translate(V(lid_x, lid_y, 0)); return s
def slab(m, xb, z0, z1):  # laptop profile (hull of base+lid) grown by clearance+m, extruded z0..z1
    xf, yb = -clear - m, -clear - m
    n = (math.sin(a), math.cos(a))
    L0 = (lid_x + lid_t * n[0], lid_y + lid_t * n[1])
    P = (L0[0] + n[0] * (clear + m), L0[1] + n[1] * (clear + m))
    yt = lambda x: P[1] - (x - P[0]) * math.tan(a)
    pts = [V(xf, yb, z0), V(xb, yb, z0), V(xb, yt(xb), z0), V(xf, yt(xf), z0)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, z1 - z0))
def prism(poly, z0, z1):
    pts = [V(x, y, z0) for x, y in poly]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, z1 - z0))

# ---------------- SPINE (cradle + gap-fan block + duct ledge + tower wings) ----------------
spine = slab(wall, x_back, zb, zt)
blk_z0 = zl - 32
spine = spine.fuse(box(blk_x0, blk_x1, blk_y0, blk_y1, blk_z0, zb + 1))
ledge = box(ledge_x[0], ledge_x[1], ledge_y0, -3, zt - ledge_t, zt)
ribs = []
for rx in (95.0, 147.0, 199.0):   # gussets under the ledge, tied into the cradle flank
    tri = [(-6.0, zb + 1), (-6.0, zt - ledge_t), (-62.0, zt - ledge_t)]
    p = Part.Face(Part.makePolygon([V(rx, y, z) for y, z in tri] + [V(rx, *tri[0])])).extrude(V(6, 0, 0))
    ribs.append(p)
wings = []
v_in = lid_t + clear
for u0 in tower_u0:
    wings.append(lid_T(box(u0 - 4, u0 + tower_w + 4, v_in + 3, v_in + 33, zb, zt)))
spine = fuse([spine, ledge] + ribs + wings)
# slot (V wedge at lid angle), open at the hinge end
spine = spine.cut(slab(0, 285.0, zl, zt + 5))
# gap-fan nozzle: octagon (fan bore) -> slot under the lid gap
cy = gfan_y
bot = [(gfan_cx + dx, cy + dy) for dx, dy in ((-30, -44), (30, -44), (44, -30), (44, 30), (30, 44), (-30, 44), (-44, 30), (-44, -30))]
sx0, sx1 = gfan_cx - 40, gfan_cx + 40
sy0 = base_t + 1.0
sy1 = lid_y - (sx1 - lid_x) * math.tan(a) - 1.5
c3 = 3.0
top = [(sx0 + c3, sy0), (sx1 - c3, sy0), (sx1, sy0 + c3), (sx1, sy1 - c3), (sx1 - c3, sy1), (sx0 + c3, sy1), (sx0, sy1 - c3), (sx0, sy0 + c3)]
w1 = Part.makePolygon([V(x, y, blk_z0 - 0.5) for x, y in bot] + [V(*bot[0], blk_z0 - 0.5)])
w2 = Part.makePolygon([V(x, y, zl + 0.5) for x, y in top] + [V(*top[0], zl + 0.5)])
spine = spine.cut(Part.makeLoft([w1, w2], True, True))
for sx in (-1, 1):  # fan screw holes (blind, from below)
    for sy in (-1, 1):
        spine = spine.cut(cylz(gfan_cx + sx * fan92_hole / 2, cy + sy * fan92_hole / 2, blk_z0 - 1, blk_z0 + 11, 1.7))
# cable channel along the underside (tunnel under the yoke crossbars) + side exit through the -Y flank
spine = spine.cut(box(-8, x_back + 1, -5, 3, zb - 1, zb + 6))
spine = spine.cut(box(blk_x0 + 2, blk_x1 - 2, -5, 3, blk_z0 - 1, zb + 6))      # keeps the fan-wire tunnel above the fan
spine = spine.cut(box(138, 152, -12, 3, zb - 1, zb + 6))
# yoke bolts: hole up from the underside + captive nut pocket (nut dropped in the underside, crossbar traps it)
for y in yokes.values():
    for dx in y["bx"]:
        for yy in y["by"]:
            x = y["xc"] + dx
            spine = spine.cut(cylz(x, yy, zb - 1, zb + 8)).cut(hexpocket(x, yy, zb - 0.01))
# duct posts: nuts in ledge underside, bolt holes through the ledge
for px in post_x:
    for yy in post_bolt_y:
        x = px + 10
        spine = spine.cut(cylz(x, yy, zt - ledge_t - 1, zt + 1)).cut(hexpocket(x, yy, zt - ledge_t - 0.01))
# hub tray bolts
hub_bolts = [(136.0, -40.0), (164.0, -40.0)]
for x, yy in hub_bolts:
    spine = spine.cut(cylz(x, yy, zt - ledge_t - 1, zt + 1)).cut(hexpocket(x, yy, zt - ledge_t - 0.01))
# tower bolts (local lid frame): nut pocket with side slot toward +v
tz_top = zl + tower_frac * lap_w
tower_bolt_v = 26.0
for u0 in tower_u0:
    for du in (7.0, 23.0):
        loc = cylz(u0 + du, tower_bolt_v, zt - 15, zt + 1)
        pk = hexpocket(u0 + du, tower_bolt_v, zt - 12, slot=(0, 1), slot_len=14)
        spine = spine.cut(lid_T(loc)).cut(lid_T(pk))

# ---------------- TOWERS ----------------
towers = {}
for i, u0 in enumerate(tower_u0):
    post = box(u0, u0 + tower_w, v_in, v_in + 8, zt, tz_top)
    foot = box(u0, u0 + tower_w, v_in, v_in + 31, zt, zt + 8)
    tri = [(v_in + 8 - 0.5, zt + 7), (v_in + 31, zt + 7), (v_in + 8 - 0.5, zt + 70)]
    rib = Part.Face(Part.makePolygon([V(u0 + 11, v, z) for v, z in tri] + [V(u0 + 11, *tri[0])])).extrude(V(8, 0, 0))
    t = fuse([post, foot, rib])
    for du in (7.0, 23.0):
        t = t.cut(cylz(u0 + du, tower_bolt_v, zt - 1, zt + 9)).cut(cylz(u0 + du, tower_bolt_v, zt + 4, zt + 9, head_r))
    towers[f"Tower{i + 1}"] = lid_T(t)

# ---------------- DUCT posts, hub tray, duct ----------------
posts = {}
for i, px in enumerate(post_x):
    p = box(px, px + 20, post_y[0], post_y[1], zt, duct_bot)
    for yy in post_bolt_y:
        p = p.cut(cylz(px + 10, yy, zt - 1, duct_bot + 1))
    posts[f"DuctPost{'LR'[i]}"] = p
duct = duct0
for px in post_x:
    for yy in post_bolt_y:
        duct = duct.cut(cylz(px + 10, yy, duct_bot - 1, duct_bot + 4))
hub_y1 = -2.0
tray = box(hub_x[0], hub_x[1], ledge_y0, hub_y1, zt, zt + 7)
tray = tray.fuse(box(hub_x[0], hub_x[0] + 3, ledge_y0, hub_y1, zt, zt + 21)).fuse(box(hub_x[1] - 3, hub_x[1], ledge_y0, hub_y1, zt, zt + 21))
tray = tray.fuse(box(hub_x[0], hub_x[1], hub_y1 - 3, hub_y1, zt, zt + 21)).removeSplitter()
for x, yy in hub_bolts:
    tray = tray.cut(cylz(x, yy, zt - 1, zt + 8)).cut(cylz(x, yy, zt + 3, zt + 8, head_r))
for yy in (-30.0, -60.0):   # zip-tie slots through the side walls (strain relief)
    tray = tray.cut(box(hub_x[0] - 1, hub_x[1] + 1, yy - 2, yy + 2, zt + 9, zt + 17))
tray = tray.cut(box(hub_x[0] + 15, hub_x[1] - 15, hub_y1 - 4, hub_y1 + 1, zt + 9, zt + 18))  # cable window at the hinge end

# ---------------- YOKES ----------------
def bez(A, B, C, s):
    return tuple((1 - s) ** 2 * A[i] + 2 * (1 - s) * s * C[i] + s * s * B[i] for i in range(2))
def dbez(A, B, C, s):
    return tuple(2 * (1 - s) * (C[i] - A[i]) + 2 * s * (B[i] - C[i]) for i in range(2))
def make_leg(ua, ub, wend, th_deg):
    A, B = (ua, -6.0), (ub, -wend)
    C = (ua + (ub - ua) * 0.40, -wend * 0.5)
    wires = []
    n = 8
    for k in range(n):
        s = k / (n - 1)
        pu, pw = bez(A, B, C, s)
        tu, tw = dbez(A, B, C, s); L = math.hypot(tu, tw); tu, tw = tu / L, tw / L
        p3, b3, t3 = (0, -tw, tu), (1, 0, 0), (0, tu, tw)
        ah = leg_a["a_top"] + (leg_a["a_foot"] - leg_a["a_top"]) * s ** 0.85   # teardrop taper
        bh = yoke_T / 2
        m = App.Matrix(p3[0], b3[0], t3[0], 0, p3[1], b3[1], t3[1], pu, p3[2], b3[2], t3[2], pw, 0, 0, 0, 1)
        w = Part.Wire(Part.Ellipse(V(0, 0, 0), ah, bh).toShape())
        w.Placement = App.Placement(m)
        wires.append(w)
    leg = Part.makeLoft(wires, True, False)
    leg = leg.common(box(-yoke_flat / 2, yoke_flat / 2, -400, 400, -400, 400))  # flats: lies flat on the bed
    return leg
def make_yoke(xc, phi, sign, bx, by):
    th = sign * phi
    wend = zb / math.cos(math.radians(phi)) * 1.15
    legs = []
    for ua, ub in zip(leg_a["ua"], leg_a["ub"]):
        lg = make_leg(ua, ub, wend, th)
        lg.rotate(V(0, 0, 0), V(0, 1, 0), th); lg.translate(V(xc, 0, zb))
        lg = lg.common(box(xc - 400, xc + 400, -400, 400, 0, zb))   # flat foot on floor, flat top on spine
        legs.append(lg)
    bar = box(xc - bar_w / 2, xc + bar_w / 2, leg_a["ua"][0] - 26, leg_a["ua"][1] + 26, zb - bar_t, zb)
    y = fuse([bar] + legs)
    big = box(xc - 400, xc + 400, -400, 400, -500, 500)
    y = y.cut(box(xc - 400, xc + 400, -400, 400, -500, 0)).cut(box(xc - 400, xc + 400, -400, 400, zb, 500))   # flat top on the spine, flat feet on the floor
    for dx in bx:
        for yy in by:
            y = y.cut(cylz(xc + dx, yy, zb - bar_t - 1, zb + 1)).cut(cylz(xc + dx, yy, zb - bar_t - 1, zb - bar_t + head_h, head_r))
    return y.removeSplitter()
yoke_shapes = {n: make_yoke(**v) for n, v in yokes.items()}

# ---------------- assemble + check ----------------
parts = {"Spine": spine, **yoke_shapes, **towers, **posts, "HubTray": tray, "Duct": duct}
exhaust = box(250, 330, -300, 300, zl, zl + 500)
bb = ref_base.fuse(ref_lid).BoundBox
com = V(bb.Center.x, bb.Center.y, bb.Center.z)
refs = [ref_base, ref_lid, ref_f1, ref_f2, ref_fan92]
ok = checks.report(parts, refs=refs, laptop=(2.5, com), keepout=[exhaust])
ang, tcom, hull = checks.tip_margin(parts, (2.5, com))

col = {"Spine": render.BLUE, "Tower1": render.BLUE, "Tower2": render.BLUE, "YokeFront": render.ORANGE, "YokeRear": render.ORANGE,
       "DuctPostL": render.ORANGE, "DuctPostR": render.ORANGE, "HubTray": render.ORANGE, "Duct": render.GREEN}
items = [(s, col[n]) for n, s in parts.items()] + [(ref_f1, render.GREEN), (ref_f2, render.GREEN), (ref_fan92, render.GREEN)]
lap = [(ref_base, render.GREY), (ref_lid, render.GREY)]
rows = ""
for n, s in parts.items():
    d = sorted([s.BoundBox.XLength, s.BoundBox.YLength, s.BoundBox.ZLength], reverse=True)
    rows += f"<tr><td>{n}</td><td>{d[0]:.0f} x {d[1]:.0f} x {d[2]:.0f}</td><td>{s.Volume * checks.PETG * checks.INFILL:.0f} g</td></tr>"
extra = ("<table style='margin:12px 0;border-collapse:collapse;font-size:14px'><tr><th align=left>part</th><th align=left>bbox mm</th>"
         f"<th align=left>~grams</th></tr>{rows}</table>"
         f"<p>Tip angle with a 2.5 kg laptop: <b>{ang:.1f} deg</b> (want 15+). Checks: <b>{'OK' if ok else 'FAILED'}</b>. "
         "Blue = laptop-holding, orange = structure, green = duct and fans, grey = laptop.</p>")
subtitle = ("A compact cradle spine holds the laptop in a 7 degree slot and carries the gap fan, duct ledge, hub tray and towers. "
            "Two flat-printed yokes (a pair of splayed legs plus crossbar each) bolt under it with four M4 bolts apiece, so legs can be swapped without reprinting the spine.")
html = render.page("Layout 2: Spine + leg yokes", subtitle, items + lap, extra_html=extra)
open(SCREEN, "w").write(html)
render.save_png(HERE + "/lid_front.png", items + lap, render.VIEWS["Lid side, from the front"])
render.save_png(HERE + "/no_laptop.png", items, (1, -1.25, -0.75))
print("wrote", SCREEN)
