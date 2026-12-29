# Cooling rig (FreeCAD)

Read `docs/design.md` for targets and decisions, `docs/hardware.md` for parts on hand, `docs/next-steps.md` for what's open. Update them when a target, measurement or decision changes.

- **Current design:** `integrated_rig.FCMacro` (GUI: edit the Params sheet, rerun) and `make_integrated.py` (headless: checks, `integrated_rig.FCStd`, `stl/integrated/`, review page).
  Geometry in `coolrig/` (params, geom, fasteners, duct, legs, base, towers, tpu, assemble, export).
- **First version:** `laptop_cooling_rig.FCMacro` + `make_rig.py`. Leave as is; keep its param names and axis header.
- `spikes/`: three earlier layouts, kept on purpose.
- `FC=/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd`. Tests: `$FC tests/run_tests.py`, or `TESTS=test_base,test_legs $FC tests/run_tests.py`.
- Axes: X = laptop depth (front 0, hinge at lap_d), Y = thickness (lid +Y, duct -Y), Z = up (laptop on its side edge at z_lap).
- Keep code comments short.

## Tools
- `tools/render.py`: `page(title, subtitle, [(shape, rgb)])` -> HTML fragment of shaded views; `save_png(...)`.
- `tools/checks.py`: `report(parts, refs, laptop=(kg, com), keepout, materials, rules)` -> bed fit (265 max on a 270 bed), one valid solid, overlaps, tip angle, grams per material.

## Gotchas
- The sheet saved in `integrated_rig.FCStd` overrides the defaults in `coolrig/params.py`. When a default changes, change the saved sheet too.
- freecadcmd runs a script file as a module named after it: never name one `build.py` (loads the pip package) or `test.py`. Extra arguments are opened as files, so pass options as env vars.
- Spreadsheet alias `clear` is shadowed by `Sheet.clear()`; formulas must use its cell address (the first macro handles this via `SHADOWED`).
- To exec the first macro without auto-building: `exec(src, {"__name__": "rig"})`, then call `build()`.
- `Shape.BoundBox` is loose on lofts; use `optimalBoundingBox()`.
- If macOS says it can't verify FreeCAD, freecadcmd is killed with no output. Approve the app in System Settings > Privacy & Security.
