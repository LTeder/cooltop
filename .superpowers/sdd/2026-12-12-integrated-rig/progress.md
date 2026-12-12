# SDD ledger — plan: docs/superpowers/plans/2026-12-12-integrated-rig.md
Spec: docs/superpowers/specs/2026-12-12-integrated-rig-design.md
Ruling: no git repo here — skip commit steps, BASE n/a; this ledger + test runs are the record — cost if wrong: no rollback points (originals untouched anyway).
Pre-flight: T4 consumes T3 fasteners/geom (joint registry, bolt_hole, pilot); T5 legs top positions depend on T6 deck footprint (lid-side top y read from geom.footprint); T6 consumes T4 duct.pedestal_xy + T5 legs.legs; T7 consumes T6 socket_frames; T8 consumes all. No conflicts found.
Task 1: Ruling: runner takes modules via TESTS env var, not argv — freecadcmd treats extra argv as files to open — cost if wrong: none.
Task 1: Ruling: overhang test uses normal.z < -sin(max_deg) (angle from vertical), plan said cos — cos would flag 45 deg faces — cost if wrong: none.
Task 1: Ruling: kept checks.INFILL constant — spikes still use it for their tables — cost: none.
Task 1: complete (tests: TESTS=test_checks freecadcmd tests/run_tests.py → 4 passed, 0 failed)
Task 2: Ruling: runner now reports module import errors as failures (it died silently) — cost: none.
Task 2: complete (tests: TESTS=test_params freecadcmd tests/run_tests.py → 3 passed, 0 failed)
Task 3: Ruling: fasteners helpers take p first (fasteners.bolt_hole(p, x, y, z0, z1) etc.) — sizes live in p — cost: none.
Task 3: complete (tests: TESTS=test_geom freecadcmd tests/run_tests.py → 5 passed, 0 failed)
Task 4: Ruling: filter-magnet targets are the fans' own steel screw heads, counterbored ~flush in the duct back plate, not #8 pilots at the old washer spots — a pilot through the 3 mm plate there would drive into the fan frame — cost if wrong: if the fan screws aren't magnetic or don't line up with the filter's magnets, add outward pilot bosses later (dropped mag_a/mag_b params).
Task 4: Ruling: duct lugs are tabs off the back plate's bottom edge (-Y), bolts vertical into base pedestals; clamp = tab 6 + nut seat 7 — keeps X/Z envelope of the original duct, heads reachable from behind — cost: none.
Task 4: complete (tests: TESTS=test_duct freecadcmd tests/run_tests.py → 5 passed, 0 failed)
Task 5: Ruling: leg tops fixed at y -40 (duct side) and 52 (lid side), x 14/236, z = deck_z - 2; base's transverse beams must cover them — keeps every leg <= 30 deg with the default feet — cost: tops aren't sheet params (feet are).
Task 5: Ruling: bounding boxes via optimalBoundingBox() in tests and checks.fits_bed — BoundBox is loose on lofted BSplines — cost: none.
