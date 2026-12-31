"""Params sheet: defaults, create/read, derived values."""
import math

# (alias, value, note). One-element tuples are section headers.
PARAMS = [
    ("Legs (play here)",),
    ("leg_fx", 20, "front feet, x"),
    ("leg_rx", 230, "rear feet, x"),
    ("leg_fy_duct", -80, "duct-side feet, y"),
    ("leg_fy_lid", 112, "lid-side feet, y"),
    ("leg_top_a", 34, "section at the top, across (Y)"),
    ("leg_top_b", 22, "section at the top, along (X)"),
    ("leg_knee_a", 18, "section at the knee, across"),
    ("leg_knee_b", 14, "section at the knee, along"),
    ("leg_knee_t", 0.42, "knee height, share of leg length from the foot"),
    ("leg_foot_a", 26, "section at the foot, across"),
    ("leg_foot_b", 19, "section at the foot, along"),
    ("leg_bow", 6, "sideways bow at mid-leg"),
    ("Slot",),
    ("lid_deg", 7, "lid opening, 5-10"),
    ("clear", 1, "fit clearance; in formulas use the cell address (clear is a Sheet method)"),
    ("liner_t", 1.5, "TPU slot liner thickness"),
    ("rim_t", 4, "slot wall thickness"),
    ("rim_h", 20, "slot wall height above the laptop bottom edge; the rubber feet start at about 23"),
    ("front_h", 90, "front-edge tower height"),
    ("Laptop (measured 2026-12-30)",),
    ("lap_d", 239.7, "depth, front edge to hinge edge"),
    ("lap_w", 358, "width (vertical in the rig)"),
    ("base_t", 18.9, "base thickness at the front"),
    ("lid_t", 7, "lid thickness"),
    ("hinge_h", 25.5, "thickness at the hinge"),
    ("lap_kg", 2.5, "laptop mass for the tip check"),
    ("Laptop details (from photos, good to about 3 mm)",),
    ("hinge_in", 12, "lid pivot, in from the hinge edge"),
    ("vent_x0", 131, "side exhaust, start from the front edge"),
    ("vent_x1", 238, "side exhaust, end"),
    ("usb_x", 121, "USB-A port next to the side exhaust, from the front edge"),
    ("plug_len", 35, "plug length to leave room for"),
    ("foot_h", 3, "rubber feet height"),
    ("foot_x0", 208, "rear feet, x start"),
    ("foot_x1", 218.5, "rear feet, x end"),
    ("foot_z0", 28, "rear feet, start above the bottom edge (same at the top)"),
    ("foot_z1", 104, "rear feet, end"),
    ("ffoot_x0", 17, "front feet, x start"),
    ("ffoot_x1", 24.5, "front feet, x end"),
    ("ffoot_z0", 23, "front feet, start above the bottom edge (same at the top)"),
    ("ffoot_z1", 71, "front feet, end"),
    ("Base",),
    ("z_lap", 145, "laptop bottom edge above the floor"),
    ("deck_t", 6, "deck thickness"),
    ("deck_out", 8, "deck margin past the slot wall"),
    ("wall", 3, "general wall thickness"),
    ("exhaust_len", 80, "keep-out past the hinge edge"),
    ("Hardware (M3)",),
    ("bolt_hole", 3.4, "M3 clearance hole"),
    ("nut_af", 5.6, "nut pocket across flats"),
    ("nut_t", 2.6, "nut pocket depth"),
    ("bolt_len", 20, "longest bolt on hand"),
    ("head_d", 6.5, "button head counterbore"),
    ("pilot_d", 2.8, "#6 self-tapper pilot (gap fan, from below)"),
    ("screw_d", 4.5, "fan screw clearance hole"),
    ("Lid towers",),
    ("post_frac", 0.6, "tower height, share of laptop width"),
    ("tower_ua", 142, "first tower, along the lid from the front"),
    ("tower_ub", 185, "second tower"),
    ("tower_w", 22, "tower width"),
    ("tower_t", 8, "tower plate thickness"),
    ("tower_web", 23, "web depth at the root"),
    ("socket_d", 30, "socket depth in the base"),
    ("Gap fan, 92mm",),
    ("fan92", 92, "fan size"),
    ("fan92_t", 14, "fan thickness"),
    ("fan92_hole", 82.5, "screw spacing"),
    ("fan92_bore", 88, "air opening"),
    ("gfan_cx", 71, "fan centre, x (clears the USB plug)"),
    ("gfan_cy", 30, "fan centre, y"),
    ("noz_h", 40, "nozzle height, fan to slot floor"),
    ("Intake duct, 2x 120mm",),
    ("fan120", 120, "fan size"),
    ("fan120_t", 25, "fan thickness"),
    ("fan120_hole", 105, "screw spacing"),
    ("fan120_bore", 116, "air opening"),
    ("fan_pitch", 125, "fan centre spacing"),
    ("duct_cx", 150, "fan stack centre, from laptop front"),
    ("duct_cz", 180, "fan stack centre, up from laptop bottom edge"),
    ("plenum", 6, "air space in front of the fans"),
    ("trans_len", 20, "taper length to the mouth"),
    ("mouth_w", 96, "mouth size along depth (the flange fits between the rubber feet)"),
    ("mouth_h", 249, "mouth size along width"),
    ("lip_w", 8, "flange width; foam is 6.35"),
    ("foam_t", 1.6, "foam thickness"),
    ("Fan hub",),
    ("hub_l", 69, "hub length"),
    ("hub_w", 41, "hub width"),
    ("hub_h", 18, "hub height"),
    ("hub_dx", 0, "hub offset from the duct centre, x (it sits between the duct pedestals)"),
]


def defaults():
    return {r[0]: float(r[1]) for r in PARAMS if len(r) > 1}


def _val(v):
    return float(getattr(v, "Value", v))


def ensure_sheet(doc):
    """Create the Params sheet if missing, add missing aliases, never overwrite. Returns values."""
    sh = doc.getObject("Params")
    if sh is None:
        sh = doc.addObject("Spreadsheet::Sheet", "Params")
        sh.setColumnWidth("A", 120)
        sh.setColumnWidth("C", 380)
    used = {sh.getAlias(c) for c in sh.getUsedCells()} - {None}
    row = max([int("".join(ch for ch in c if ch.isdigit())) for c in sh.getUsedCells()] or [0]) + 1
    for r in PARAMS:
        if len(r) == 1:
            if not used:  # headers only on a fresh sheet
                sh.set(f"A{row}", r[0])
                sh.setStyle(f"A{row}", "bold")
                row += 1
            continue
        alias, val, note = r
        if alias in used:
            continue
        sh.set(f"A{row}", alias)
        sh.set(f"B{row}", str(val))
        sh.setAlias(f"B{row}", alias)
        sh.set(f"C{row}", note)
        row += 1
    doc.recompute()
    return {r[0]: _val(sh.get(sh.getCellFromAlias(r[0]))) for r in PARAMS if len(r) > 1}


def derive(p):
    """Copy of p plus derived values."""
    q = dict(p)
    a = math.radians(q["lid_deg"])
    q["lid_ang"] = q["lid_deg"]
    q["lid_len"] = q["lap_d"] - q["hinge_in"]
    q["gap"] = q["lid_len"] * math.sin(a)
    q["lid_x"] = q["lid_len"] * (1 - math.cos(a))
    q["x_rear"] = q["lap_d"] - 14   # rear beam and leg tops
    q["lid_y"] = q["base_t"] + q["gap"]
    q["post_top"] = q["z_lap"] + q["lap_w"] * q["post_frac"]
    q["slot_gap"] = q["clear"] + q["liner_t"]
    q["deck_z"] = q["z_lap"] - q["deck_t"]
    q["duct_iw"] = q["fan120"] + 4
    q["duct_ih"] = q["fan_pitch"] + q["fan120"] + 4
    q["y_mouth"] = -q["foam_t"]
    q["y_trans"] = q["y_mouth"] - q["trans_len"]
    q["y_plate"] = q["y_trans"] - q["fan120_t"] - q["plenum"]
    q["y_back"] = q["y_plate"] - q["wall"]
    q["duct_z"] = q["z_lap"] + q["duct_cz"]
    q["fz_a"] = q["duct_z"] - q["fan_pitch"] / 2
    q["fz_b"] = q["duct_z"] + q["fan_pitch"] / 2
    q["duct_bot"] = q["duct_z"] - q["duct_ih"] / 2 - q["wall"]
    return q
