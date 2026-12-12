# Integrated Cooling Rig Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A new parametric FreeCAD model of the layout-1 rig (one-piece base with legs, bolt-on lid towers and duct, TPU liners and feet), rebuilt from a Params sheet, checked, saved and exported to STL.

**Architecture:** A small Python package `coolrig/` builds every part as a Part shape from a plain `dict` of parameters. `integrated_rig.FCMacro` (GUI) and `make_integrated.py` (headless) both call `coolrig.assemble.build(doc)`, which reads or creates the Params sheet, rebuilds all parts and replaces their shapes in the document. Tests are plain `test_*` functions run by `tests/run_tests.py` under freecadcmd.

**Tech Stack:** FreeCAD 26.3 Part API (Python 3.13, numpy, PIL bundled), `tools/checks.py`, `tools/render.py`. No pytest; no git (skip commit steps; the folder is not a repository).

**Spec:** `docs/superpowers/specs/2026-12-12-integrated-rig-design.md` (also `docs/hardware.md`).

## Global Constraints

- Run everything with `FC=/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd`; never name a script after a pip/stdlib module (`build.py`, `test.py`).
- Axes: X = laptop depth (front 0, hinge `lap_d`), Y = thickness (lid +Y, duct -Y), Z = up (laptop bottom edge at `z_lap`).
- Every printed part: one valid solid, each bbox dim <= 265 mm.
- Tip angle >= 15 deg with `lap_kg` = 2.5 at the laptop box centre, all printed parts' mass included.
- Exhaust keep-out: nothing in x 250..330 (`lap_d`..`lap_d + exhaust_len`) at z >= `z_lap`.
- `lid_deg` default 7, valid 5..10. Slot rim stops at x = `lap_d`.
- Legs <= 30 deg from vertical. Base prints upright; no downward face shallower than 45 deg except bridges <= 20 mm.
- Joints: M3 button-head bolts into captive hex nuts (pocket 5.6 AF x 2.6), clamp stack fits `bolt_len` = 20. No heat-set inserts.
- Lid towers: socket ~20 mm deep + 2 M3 bolts each. Duct: 2 lugs + 2 M3 bolts. Filter targets: pilots (`pilot_d` 3.3) for carbon-steel self-tappers.
- Weight: whole rig ~500 g soft target; stiffness/stability > weight > support. Report grams; don't fail on them.
- `laptop_cooling_rig.FCMacro`, `make_rig.py`, `spikes/` are not modified.
- Code comments short.

## Review Focus

1. User sets `lid_deg` to 5 or 10: every part still builds valid and passes checks (test in Task 8).
2. User measures the laptop (`base_t` 17..22, `lid_t` 5..8): slot and liners follow, laptop refs never hit the base (Task 8).
3. Re-running the macro on an edited/reopened document: sheet edits kept, no duplicate objects (Task 8).
4. Duct moved (`duct_cx` +-20, `duct_cz` +-20) after vents are measured: pedestals follow, no overlaps (Task 8).
5. Every bolted joint's clamp length + nut fits a 20 mm bolt (Task 6/7 via `joints()`).

---

## File structure

| File | Responsibility |
|---|---|
| `coolrig/__init__.py` | empty |
| `coolrig/params.py` | PARAMS table, sheet create/read, derived values |
| `coolrig/geom.py` | small Part helpers + laptop/lid/fan reference shapes + footprint |
| `coolrig/fasteners.py` | bolt hole, nut pocket, counterbore, pilot; joint registry |
| `coolrig/duct.py` | duct manifold (ported from the original macro) + lugs + magnet pilots |
| `coolrig/legs.py` | the four legs (the user's playground) |
| `coolrig/base.py` | base body: deck, rim, front tower, vault, legs; then features |
| `coolrig/towers.py` | lid towers |
| `coolrig/tpu.py` | slot liners, feet pads |
| `coolrig/assemble.py` | `parts(p)`, `build(doc)` |
| `integrated_rig.FCMacro` | GUI entry: add folder to `sys.path`, `build(ActiveDocument or new)` |
| `make_integrated.py` | headless build, checks, save, STL, render page |
| `tools/checks.py` | + `grams()`, `overhang_area()` |
| `tests/run_tests.py`, `tests/test_*.py` | runner + tests |

`p` everywhere is a `dict[str, float]` holding sheet values plus derived values.

---

### Task 1: Test runner and check upgrades

**Files:** Create `tests/run_tests.py`, `tests/test_checks.py`. Modify `tools/checks.py`.

**Interfaces:**
- Produces: `tests/run_tests.py [module ...]` runs every `test_*` function in `tests/test_*.py` (or the named modules), prints `PASS name` / `FAIL name: <assertion/traceback>`, and finishes with `N passed, M failed`. It must also work when freecadcmd imports it as a module (top-level code, no `__main__` guard).
- Produces: `checks.grams(shape, wall=1.2, infill=0.15) -> float` = PETG g for `shape.Area * wall` shell + `infill` x remaining volume (clamped >= 0).
- Produces: `checks.overhang_area(shape, max_deg=45, bed_z=0.0) -> float` mm^2 of downward faces steeper than `max_deg` from vertical, excluding faces at `bed_z`.
- `checks.report(...)` prints grams from `grams()` and a total line `total ~N g`.

- [ ] **Step 1: Write failing tests** in `tests/test_checks.py`:
  `test_grams_box` (20 mm cube: shell 6*400*1.2=2880 mm^3, core 5120*0.15=768 → 3648*1.27e-3 ≈ 4.63 g, tolerance 0.05),
  `test_overhang_box_on_bed` (box on z=0 → 0),
  `test_overhang_floating_box` (10x10 box at z=5 → 100 +- 1),
  `test_overhang_45_wedge` (a 45 deg chamfered underside → ~0 at max_deg 45).
- [ ] **Step 2:** `$FC tests/run_tests.py test_checks` → FAIL (`grams` missing).
- [ ] **Step 3:** Implement `grams`, `overhang_area` (tessellate faces, sum triangle areas whose normal z < -cos(max_deg) and whose z > bed_z + 0.01) and the runner.
- [ ] **Step 4:** `$FC tests/run_tests.py test_checks` → `4 passed, 0 failed`.

### Task 2: Params

**Files:** Create `coolrig/__init__.py`, `coolrig/params.py`, `tests/test_params.py`.

**Interfaces:**
- Produces: `PARAMS: list[tuple]` (one-element tuples are section headers; else `(alias, value, note)`), defaults below.
- Produces: `defaults() -> dict[str, float]`; `ensure_sheet(doc) -> dict[str, float]` (creates sheet `Params` if missing, adds missing aliases with defaults, never overwrites existing cells, returns current values; read with `sheet.get(alias)`, handle Quantity via `.Value`); `derive(p: dict) -> dict` (returns a new dict with derived keys added).
- Derived keys used later: `gap` (= lap_d*sin(lid_deg)), `lid_x`, `lid_y` (= base_t + gap), `lid_ang` (deg), `post_top`, `duct_iw`, `duct_ih`, `y_mouth`, `y_trans`, `y_plate`, `y_back`, `duct_z`, `fz_a`, `fz_b`, `duct_bot`, `deck_z` (= z_lap - deck_t), `slot_gap` (= clear + liner_t).

Defaults (sections in this order; leg and slot first so they top the sheet):

| Section | alias = default |
|---|---|
| Legs | leg_fx 20, leg_rx 230, leg_fy_duct -80, leg_fy_lid 112, leg_top_a 26, leg_top_b 15, leg_knee_a 13, leg_knee_b 9.5, leg_knee_t 0.42, leg_foot_a 20, leg_foot_b 14, leg_bow 6 |
| Slot | lid_deg 7, clear 1, liner_t 1.5, rim_t 4, rim_h 25, front_h 90 |
| Laptop (measure yours) | lap_d 250, lap_w 360, base_t 19, lid_t 6, lap_kg 2.5 |
| Base | z_lap 145, deck_t 6, deck_out 8, wall 3, vault_rib 4, exhaust_len 80 |
| Hardware | bolt_hole 3.4, nut_af 5.6, nut_t 2.6, bolt_len 20, head_d 6.5, pilot_d 3.3, screw_d 4.5 |
| Lid towers | post_frac 0.6, tower_ua 142, tower_ub 185, tower_w 22, tower_t 8, tower_web 23, socket_d 20 |
| Gap fan | fan92 92, fan92_t 14, fan92_hole 82.5, fan92_bore 88, gfan_cx 80, gfan_cy 30, noz_h 30 |
| Duct | fan120 120, fan120_t 25, fan120_hole 105, fan120_bore 116, fan_pitch 125, duct_cx 150, duct_cz 180, plenum 6, trans_len 20, mouth_w 124, mouth_h 249, lip_w 8, foam_t 1.6, mag_a 38, mag_b 57 |
| Hub | hub_l 69, hub_w 41, hub_h 18, hub_x 102 |

Note in the `clear` row: "use the cell address in formulas; `clear` is a Sheet method".

- [ ] **Step 1: Write failing tests:** `test_defaults_have_spec_values` (lid_deg 7, liner_t 1.5, bolt_len 20, nut_af 5.6, socket_d 20, post_frac 0.6), `test_ensure_sheet_creates_and_keeps_edits` (create, set `lid_deg` cell to 9, call again → 9, alias count == len of non-header PARAMS), `test_derive_gap` (lid_deg 7 → gap ≈ 30.47, lid_y ≈ 49.47).
- [ ] **Step 2:** run `$FC tests/run_tests.py test_params` → FAIL.
- [ ] **Step 3:** implement.
- [ ] **Step 4:** run → all pass.

### Task 3: Geometry helpers, laptop references, fasteners

**Files:** Create `coolrig/geom.py`, `coolrig/fasteners.py`, `tests/test_geom.py`.

**Interfaces:**
- `geom.box(x0, x1, y0, y1, z0, z1)`, `geom.vcyl(x, y, z0, z1, d)`, `geom.fuse(list)` (sequential fuse, then `removeSplitter`), `geom.lidframe(shape, p)` (local u along lid from front, v across lid → global; same transform as the lid ref), `geom.footprint(p, offset, z0, z1)` (prism of the laptop base+lid outline in XY, offset outward by `offset`, clipped to x <= `lap_d`).
- `geom.references(p) -> dict[str, Shape]`: `LaptopBase`, `LaptopLid`, `Fan120A`, `Fan120B`, `Fan92`; and `geom.laptop_com(p) -> Vector`; `geom.exhaust(p) -> Shape`.
- `fasteners.bolt_hole(x, y, z0, z1)`, `fasteners.nut_pocket(x, y, z0, axis='z')`, `fasteners.counterbore(x, y, z_top)`, `fasteners.pilot(x, y, z0, z1)`; `fasteners.joint(name, clamp_mm)` records into a module list; `fasteners.joints() -> list[dict]`, `fasteners.reset()`.
- (Port the spike's helpers from `spikes/monobase/spike_monobase.py`: `lidframe`, `offset_prism`, `hexprism`.)

- [ ] **Step 1: Write failing tests:** `test_lid_front_gap` (lid ref's lowest-Y point at x≈0 sits at y ≈ base_t + gap, ±0.2), `test_lid_hinge` (lid touches y = base_t at x = lap_d, ±0.2), `test_footprint_contains_laptop` (footprint(p, 1, ...) contains both laptop refs' XY outline), `test_nut_pocket_size` (pocket across flats 5.6 ±0.05).
- [ ] **Step 2–4:** fail, implement, pass.

### Task 4: Duct

**Files:** Create `coolrig/duct.py`, `tests/test_duct.py`.

**Interfaces:** `duct.duct(p) -> Shape` (one solid), `duct.pedestal_xy(p) -> list[tuple[float, float]]` (bolt centres under the two lugs, used by base).

Port the original macro's duct (DuctPlate, DuctStraight, DuctTaperOuter, DuctFlange minus inner straight/taper, two fan bores, 8 fan screw holes) to plain Part calls; replace the 8 washer pockets with `pilot_d` pilots 8 mm deep at the same spots; add two lugs at the duct bottom edge over `pedestal_xy`, each with a bolt hole and a head counterbore; record both joints with `fasteners.joint`.

- [ ] **Step 1: Write failing tests:** `test_duct_valid_single_solid`, `test_duct_matches_original_envelope` (bbox within 1 mm of the original macro's `Duct` in X and Z, lugs allowed to add in Y), `test_duct_has_pilots_not_pockets` (8 holes of diameter 3.3 at the washer spots), `test_duct_joints_fit_bolt` (each recorded clamp + nut_t <= bolt_len).
- [ ] **Step 2–4:** fail, implement, pass.

### Task 5: Legs

**Files:** Create `coolrig/legs.py`, `tests/test_legs.py`.

**Interfaces:** `legs.leg(p, corner) -> Shape` for corner in `"FD","FL","RD","RL"`; `legs.legs(p) -> list[Shape]`; `legs.leg_axis_deg(p, corner) -> float` (angle of top-centre→foot-centre from vertical).

Lofted elliptical sections (foot, knee at `leg_knee_t`, top flare) with a sideways bow `leg_bow` (sin profile), as in the spike's `leg()`; foot cut flat at z = 0; top ends 14 mm into the deck/vault. Tops sit under the deck corners (front x ≈ 14, rear x ≈ 236; duct-side y ≈ -34, lid-side y under the deck's lid edge).

- [ ] **Step 1: Write failing tests:** `test_legs_valid` (4 valid single solids), `test_legs_on_floor` (each `BoundBox.ZMin` ≈ 0 and a flat face at z = 0), `test_leg_angles` (all `leg_axis_deg` <= 30), `test_leg_params_change_shape` (leg_bow 0 vs 12 → different volumes).
- [ ] **Step 2–4:** fail, implement, pass.

### Task 6: Base body and features

**Files:** Create `coolrig/base.py`, `tests/test_base.py`.

**Interfaces:**
- `base.body(p) -> Shape`: deck strip on `geom.footprint(p, deck_out, deck_z, z_lap)`, slot rim (`footprint(p, slot_gap + rim_t)` minus `footprint(p, slot_gap)`, height `rim_h`, clipped at x = lap_d), front-edge tower (height `front_h`, tooth in the base/lid V), ribbed vault underneath (pointed arches between leg pairs and along both long edges, rib thickness `vault_rib`, every downward face >= 45 deg), fused with `legs.legs(p)`.
- `base.base(p) -> Shape`: body + gap-fan carrier and tapered nozzle (fan at `gfan_cx/gfan_cy`, nozzle into the gap, walls >= 45 deg), duct pedestals at `duct.pedestal_xy(p)` with nut pockets, hub pocket (knob window facing -Y, port side open toward the cable channel), cable channel + zip-tie slots + barrel strain-relief S-bend, two tower sockets (`socket_d` deep) with 2 bolt holes + nut pockets each; joints recorded.
- `base.socket_frames(p) -> list` (where each tower stands; consumed by Task 7).

- [ ] **Step 1: Write failing tests:** `test_body_valid_fits_bed`, `test_base_valid_fits_bed`, `test_base_clears_laptop` (common with LaptopBase/LaptopLid ≈ 0), `test_slot_gap` (min distance base↔laptop refs in the rim zone ≈ `slot_gap` ±0.3), `test_exhaust_clear`, `test_nozzle_reaches_gap` (a 2 mm probe box in the gap above the nozzle mouth intersects no base material, and the nozzle opening area at the deck top >= 0.5 x 80 x gap), `test_overhang_budget` (`overhang_area(base) < 4000`; print the value), `test_base_joints_fit_bolt`.
- [ ] **Step 2–4:** fail, implement (body first, then features), pass. Render `no_laptop` with `tools.render.save_png` and look at it before moving on.

### Task 7: Towers, liners, feet

**Files:** Create `coolrig/towers.py`, `coolrig/tpu.py`, `tests/test_towers_tpu.py`.

**Interfaces:** `towers.tower(p, i) -> Shape` (i = 0, 1; at `tower_ua/tower_ub`; foot fits its socket with `clear`, T-section plate `tower_t` + tapered web `tower_web`, top at `post_top`, 2 counterbored bolt holes matching the socket nut pockets); `tpu.liners(p) -> dict[str, Shape]` (`LinerDuct`, `LinerLid`, `LinerFront`, thickness `liner_t`, filling the slot gap minus `clear`); `tpu.feet(p) -> dict[str, Shape]` (4 caps, 2 mm sole, hugging each foot).

- [ ] **Step 1: Write failing tests:** `test_towers_valid_fit_socket` (valid, fits bed, overlap with base ≈ 0, foot within its socket), `test_tower_height` (top ≈ post_top ±1), `test_liners_thickness` (liner Y thickness ≈ liner_t ±0.1), `test_liners_clear_laptop_and_base`, `test_feet_valid`, `test_tower_joints_fit_bolt`.
- [ ] **Step 2–4:** fail, implement, pass.

### Task 8: Assembly, macro, rebuild

**Files:** Create `coolrig/assemble.py`, `integrated_rig.FCMacro`, `tests/test_assemble.py`.

**Interfaces:** `assemble.parts(p) -> dict[str, tuple[Shape, str]]` (material `"PETG"` or `"TPU"`; names `Base`, `LidTowerA`, `LidTowerB`, `Duct`, `LinerDuct`, `LinerLid`, `LinerFront`, `Foot0..3`); `assemble.build(doc=None) -> doc` (ensure sheet, derive, rebuild parts; create or update `Part::Feature` objects of those names in groups `Printed PETG`, `Printed TPU`, `References`; colours as in the original macro when the GUI is up; prints the checks report). The macro: header (axes, "edit Params then run this macro again"), adds its own folder (`os.path.dirname(__file__)`) to `sys.path`, `importlib.reload`s the `coolrig` modules, calls `build(App.ActiveDocument)` if it has a `Params` sheet, else a new document.

- [ ] **Step 1: Write failing tests:** `test_all_parts_pass_checks` (`checks.report` returns True; prints total grams), `test_rebuild_keeps_edits_no_duplicates` (build, set `leg_bow` 10, build again → value 10, object count unchanged, Base shape changed), `test_lid_deg_extremes` (5 and 10 → report True), `test_measured_laptop_range` (base_t 17 and 22, lid_t 5 and 8 → report True), `test_duct_moves` (duct_cx ±20, duct_cz ±20 → report True).
- [ ] **Step 2–4:** fail, implement, pass. Fix geometry in earlier modules if an extreme fails; re-run the whole suite (`$FC tests/run_tests.py`).

### Task 9: Headless build, export, review page

**Files:** Create `make_integrated.py`. Modify `CLAUDE.md` (add the new entry points and `coolrig/` layout, one line each).

**Interfaces:** `$FC make_integrated.py` → builds, runs checks (exit non-zero on failure), saves `integrated_rig.FCStd`, writes `stl/integrated/<Name>.stl` for every PETG and TPU part (`MeshPart.meshFromShape`, LinearDeflection 0.05), writes `.superpowers/brainstorm/<session>/content/integrated-rig.html` if that folder exists (else `renders/integrated-rig.html`) via `tools.render.page` with a parts table (name, material, bbox, grams, print orientation) and the tip angle.

- [ ] **Step 1:** `$FC tests/run_tests.py` → all pass.
- [ ] **Step 2:** `$FC make_integrated.py` → `CHECKS OK`, total grams printed, files present.
- [ ] **Step 3:** Reopen `integrated_rig.FCStd` headless, recompute, confirm no invalid objects and every STL `isSolid()` with no non-manifolds (same check as the first round).
- [ ] **Step 4:** Look at the render page; fix anything ugly (floating parts, legs like sticks, slot not hugging the laptop).
