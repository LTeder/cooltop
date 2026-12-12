# Redesign brief: integrated rig (spike stage)

Read `CLAUDE.md` and `docs/hardware.md` first. Spikes are throwaway previews to help the user pick a layout:
rough geometry, right proportions, honest about weak spots. No fine detail.

## What the user wants
One integrated structure, as seamless as possible, made of:
- **Splayed legs** for stability. The user liked splayed, tapered legs but finds plain cones too simple:
  give them some shape (e.g. oval/teardrop section, a flare or fillet where they meet the body, slight curve).
- **A robust, compact base.** No big rectangular plate sticking out past the laptop's footprint.
  The legs give the footprint; the body stays close to the laptop + duct + gap fan.
- **A slot** the laptop's bottom edge drops into, holding the lid open at `lid_deg` (default 7, range 5-10).
  No add-on clips: anything that holds the laptop is baked into the structure.
  Idea worth trying: a front-edge tower with a vertical slot/comb capturing base, gap and lid at the front edge.
- **Towers** for rigidity: backstop the lid side (and/or the front edge). The duct manifold backs the bottom panel.
- **The duct manifold** (2x 120 intake fans + filters) integrated or bolted on cleanly. Its position will change
  once the user measures vents; keep it parametric, styling is low priority.
- **Control elements:** holder for the PWM hub (69 x 41 x 18, knob reachable from outside), a path + strain relief
  for the 12 V barrel cable, and cable routes for 3 fans to the hub.
- **Fastening:** metric bolts + washers, captive hex-nut pockets preferred over heat-set inserts. Bolt size is a
  parameter (default M4). Optional TPU feet.

## Hard constraints
- Every printed part fits the 270 mm cube: each bbox dim <= 265 (`tools.checks.fits_bed`).
- Each printed part is one valid solid; parts don't overlap each other or the laptop/fan references.
- Tip angle >= 15 deg with a 2.5 kg laptop (`tools.checks.report`). The current rig only manages 13.
- Exhaust keep-out: nothing in x 250..330 at z >= z_lap (the hinge edge).
- PETG. Think about print orientation: layer lines should not run across a leg or tower under bending.

## Geometry to start from
Exec the macro (`{"__name__": "rig"}`, `build()`) and read values from `doc.Params` (e.g. `float(doc.Params.get("lap_d"))`;
`clear` must be read with `doc.Params.get("clear")`). Reuse `doc.Duct` (and its fan refs) as the duct for now, moving it if needed.
Recompute the lid for `lid_deg`: front gap = lap_d * sin(lid_deg); lid rotated about the hinge line (x = lap_d, y = base_t).
The gap-fan nozzle has to follow the new gap. Laptop CoM ~ middle of the laptop box.
