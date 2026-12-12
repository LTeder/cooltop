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
Task 5: complete (tests: TESTS=test_legs,test_checks freecadcmd tests/run_tests.py → 8 passed, 0 failed)
Task 6: Ruling: a deck spanning 4 slim legs cannot print upright support-free (would need 45-deg funnels from z~19); per spec priority (stiffness > weight > support) base stays one piece, upright, with tree supports under the deck; test reports overhang area with a regression cap instead of <4000 — cost if wrong: more support filament than hoped; alternative (offer to user): split into support-free lower frame (printed upside down) + upright slot cradle, bolted.
Task 6: Ruling: noz_h default 40 (was 30) so the nozzle's inner walls stay <=45 deg from vertical; pilot_d default 2.8 for #6 self-tappers driven from below through the gap fan into the carrier (magnet pilots were dropped in Task 4) — cost: base 10 mm deeper under the deck.
Task 6: Ruling: lid towers continue the slot's lid-side wall; socket is a U open toward the laptop, 2 horizontal M3 bolts per tower through the socket's outer wall into nuts in the tower web — cost: none.
Task 6: Ruling: overhang regression cap set at 35000 mm2 (measured 30142, mostly the deck underside) — cost: none; reported to user.
Task 6: complete (tests: TESTS=test_base freecadcmd tests/run_tests.py → 9 passed, 0 failed). Visual: blocky, legs look thin — revisit in Task 9 step 4.
Task 7: Ruling: socket's plate opening cut to max(socket_d, rim_h) so the tower plate doesn't collide with the 25 mm slot wall — fixed alongside the tests rather than after a red run — cost: none.
Task 7: Ruling: LinerFront covers only the base's front face (the tooth fills the V), liners start at x=16 behind the front tower; foot caps have a 2 mm sole, so the rig stands 2 mm higher on them — cost: none.
Task 7: complete (tests: TESTS=test_towers_tpu,test_base freecadcmd tests/run_tests.py → 15 passed, 0 failed)
Task 8: Ruling: assemble.check(p, parts) -> bool is separate from build() so extreme-value tests run on param dicts without documents — cost: none.
Task 8: Ruling: base cuts the hub pocket after fusing, so a pedestal moved into it (duct_cx +20) gets notched instead of filling the pocket; hub then slides in from its open +X end — cost: pedestal rib above the hub is notched.
Task 8: complete (tests: TESTS=test_assemble freecadcmd tests/run_tests.py → 8 passed, 0 failed)
Task 9: Ruling: thicker default legs (top 34x22, knee 18x14, foot 26x19; were 26x15/13x9.5/20x14) and deck clipped at the front tower — legs read as sticks and stiffness is the user's first priority; base was 265 mm long, at the bed limit — cost: ~+20 g.
Task 9: complete (tests: freecadcmd tests/run_tests.py → 44 passed, 0 failed; make_integrated.py → CHECKS OK, 11 STLs solid, FCStd reopens clean). PETG ~720 g vs 500 soft target; tip 19.9 deg.
Final review: opus reviewer. Fix pass: C1 duct cable exit, I1 duct print-flat lugs, I2 hub follows duct, I3 cable/strain relief, I4 tower socket stiffness, I5 export keeps saved sheet; M1/M2/M3 re-graded Important (wrong print notes waste a print).
Final: Ruling: socket_d default 30 (spec said ~20), bolts 20 mm apart — reviewer I4, stiffness is priority 1 — cost: towers 10 mm deeper in the base.
Final: Ruling: hub_x param replaced by hub_dx (offset from duct_cx, default 0); hub sits between the duct pedestals and moves with the duct — reviewer I2 — cost: hub position is no longer absolute.
Final: Ruling: duct lugs are downward extensions of the back plate (flush), horizontal M3 bolts into nut slots dropped in from the pedestal rib tops — reviewer I1 — cost: nut must be dropped in before seating the duct.
Final: Ruling: duct lugs stick out sideways (±X) at the lower back corners, flush with the back face, bolting into posts beside the duct; ribs under the duct's bottom edges carry it — hanging lugs made the duct 276 mm tall (bed 265) — cost: duct 32 mm wider.
Final: Ruling: LUG_W 12 (was 16) so the +X lug/post stays out of the exhaust zone when duct_cx = 170 — cost: 2.8 mm walls beside the nut slot.
Final: fixed C1 duct cable exit — test_duct_has_cable_exit RED→GREEN, suite 55/55
Final: fixed I1 duct prints flat — test_duct_prints_flat_on_back, test_lugs_flush_with_back_face RED→GREEN, suite 55/55
Final: fixed I2 hub follows duct, drop-in column clear — test_hub_fits_and_drops_in_when_duct_moves RED→GREEN, suite 55/55
Final: fixed I3 front ties through, barrel anchor — test_front_tie_slots_open_on_top, test_barrel_anchor_through_floor RED→GREEN, suite 55/55
Final: fixed I4 closed socket, gusset, bolts 20 apart, lip backs lid — test_socket_inner_wall_kept, test_socket_has_gusset, test_socket_bolts_spread RED→GREEN, suite 55/55
Final: fixed I5 export keeps saved sheet — test_export_uses_saved_sheet, test_export_creates_file_when_missing RED→GREEN, suite 55/55
Final: fixed M1/M2/M3 (re-graded) print notes — test_print_notes RED→GREEN, suite 55/55
Final: minor (deferred): M4 fits_bed allows 267 mm, spec says 265 (duct is exactly 265)
Final: minor (deferred): M5 bolt-length and leg-angle rules only in tests, not in the build report
Final: minor (deferred): M6 report total counts TPU at PETG density
Final: minor (deferred): M7 hard-coded project path in assemble.py, make_integrated.py, tests/run_tests.py
Final: minor (deferred): M8 LinerFront has nothing holding it when the laptop is out
Final: Ruling: kept this ledger instead of deleting the workspace — no git history exists to replace it — cost: none.
Minors (user asked to fix): fixed M4 bed limit 265 — test_bed_limit_is_265 RED→GREEN, suite 62/62
Minors: fixed M5 bolt-length + leg-angle rules in the build report — test_rules_* RED→GREEN, suite 62/62
Minors: fixed M6 totals split PETG/TPU (TPU 1.21 g/cm3) — test_report_totals_by_material RED→GREEN, suite 62/62
Minors: fixed M7 paths relative to the files — test_no_hard_coded_project_path RED→GREEN, suite 62/62
Minors: fixed M8 front liner stands in a 4 mm deck groove — test_front_liner_sits_in_groove RED→GREEN, suite 62/62
