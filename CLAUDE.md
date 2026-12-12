# Cooling rig (FreeCAD)

- `laptop_cooling_rig.FCMacro`: original parametric rig (Params spreadsheet -> Part primitives). Keep its param names and axis header.
- Build + check + export: `/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd make_rig.py`
- Axes: X = laptop depth (front 0, hinge at lap_d), Y = thickness (lid +Y, duct -Y), Z = up (laptop on its side edge at z_lap).
- Hardware facts: `docs/hardware.md`.
- **Integrated rig (current design):** `integrated_rig.FCMacro` (GUI: edit Params sheet, rerun macro to rebuild),
  `freecadcmd make_integrated.py` (headless: checks, `integrated_rig.FCStd`, `stl/integrated/`, review page).
  Geometry in `coolrig/` (params, geom, fasteners, duct, legs, base, towers, tpu, assemble). Design: `docs/superpowers/specs/`.
- Tests: `freecadcmd tests/run_tests.py` (all) or `TESTS=test_base,test_legs freecadcmd tests/run_tests.py`.
- `spikes/`: three earlier layouts, kept on purpose.

## Tools
- `tools/render.py`: `page(title, subtitle, [(shape, rgb)])` -> HTML fragment of shaded views; `save_png(...)`.
- `tools/checks.py`: `report(parts, refs, laptop=(kg, com), keepout, materials, rules)` -> bed fit (265 max on a 270 bed), one valid solid, overlaps, tip angle, grams per material.
- Import them with `sys.path.insert(0, "/Users/logan/Desktop/wip/cooltop")`.

## Gotchas
- freecadcmd runs a script file as a module named after it: never name one `build.py` (loads the pip package). Test runs: `freecadcmd path/to/x.py`.
- Spreadsheet alias `clear` is shadowed by `Sheet.clear()`; formulas must use its cell address (the macro handles this via `SHADOWED`).
- To exec the macro without auto-building: `exec(src, {"__name__": "rig"})`, then call `build()`.
