# Cooling rig: handoff

## Project
Parametric laptop cooling rig in FreeCAD, folder `/Users/logan/Desktop/wip/cooltop`.
- `laptop_cooling_rig.FCMacro`: a `Params` spreadsheet drives Part primitives (boxes, cylinders, wedges) and boolean cuts.
  The header gives the axis convention: X = laptop depth (front edge at 0), Y = thickness (lid side +Y, duct −Y), Z = up (laptop stands on its side edge at `z_lap`).
- The laptop stands on edge with the lid cracked open (18 mm gap at the front). Two 120 mm fans in an intake duct press against the bottom panel. A 92 mm fan under the plate blows up through a nozzle into the lid gap.
- Printed parts (Printed group): Base (plate + 4 round legs), GapNozzle, Duct, DuctStand, FrontSupport, RearSupport, LidPostA, LidPostB, ClipBottom, ClipTop.
- Overall size: about 505 mm tall. The plate is 260 × 152 mm, the legs are 100 mm tall, and the lid posts are 256 mm tall.

## Done (original tasks 1–3, all verified)
- Installed FreeCAD 26.3 with `brew install --cask freecad`. freecadcmd lives at `/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd`.
- **Bug fixed:** the alias `clear` is shadowed by the spreadsheet's built-in `Sheet.clear()` method, so every formula using it failed with "Unsupported operator".
  - The fix is in the macro: `SHADOWED` maps any alias that collides with a Sheet attribute to its cell address (for example `B23`), in both the in-sheet formulas and the Part expressions (`fx`/`_sub`).
  - Parameter names and the header are unchanged. Gotcha: a hand-written formula that uses `clear` will still fail; use its cell address instead.
- `make_rig.py`, the headless runner, does the whole build:
  - It runs the macro and fails if any object is invalid or any Printed part isn't exactly one valid solid.
  - If everything passes, it saves `cooling_rig.FCStd` and exports `stl/<name>.stl`.
  - Run it with: `/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd make_rig.py`
  - Gotcha: freecadcmd imports a script file as a module named after the file. The runner was first called `build.py`, which silently loaded the pip `build` package instead, hence the rename.
- Checks run:
  - Reopening the FCStd recomputes cleanly.
  - Setting `clear` to 2 updates `clip_wid` from 51 to 53, so the parameter still drives the model.
  - All 10 STLs are watertight and non-manifold-free, with volumes within 0.04% of the solids.
  - No printed part overlaps another printed part or any reference shape (laptop, fans).
- Leftovers you can delete: `cooling_rig.*.FCBak`, `__pycache__/`.

## Redesign brainstorm (in progress, nothing built)
**What the user wants**
- A separate, more stylistically unique version to play with; keep the current one as it is.
- Fewer parts merged together, and few or no heat-set inserts. Metric bolts and washers are available; heat-set inserts are possible but to be minimised.
- The knobs they want to play with: **leg design and the slots/holders that keep the laptop in place** ("whatever's most visible").
- Later, maybe: fillet the outer edges of the posts and supports.

**Material and load:** PETG, and the laptop is heavy (about 2.5 kg assumed, not confirmed). Rigidity is a real concern.

**Style options shown** (sketches in `.superpowers/brainstorm/*/content/legs-holders-style.html`):
- A · Slotted fins: three flat fins, each a leg + laptop slot + lid post, tied with bolts or rod.
- B · Sled runners: **rejected** by the user (worried it's too hard to print and too flexible).
- C · Mid-century splay: **the user's choice ("what I had in mind")**. Keeps the plate. Tapered legs splay outward, each held by one bolt and washer. Lid posts become tapering curved "tusks". One long grooved rail replaces the two support blocks.
- D · Faceted / low-poly: the same layout with chamfers and flat facets.

**Rigidity proposals for C** (Claude's proposals, not yet confirmed by the user):
- Each leg plugs into a tapered/keyed socket boss on the plate; the bolt only clamps, so the socket takes the load, not the bolt.
- Print the legs on their side so layer lines run along the leg.
- Splayed legs widen the footprint, which matters with a tall rig on a narrow base.
- Ribs under the plate.
- The lid posts carry little load (the laptop's weight goes through the support rail), so they can stay slim.

**Open:**
- The user found the 2D sketches hard to read. Last offer: a throwaway 3D preview of C (rough FreeCAD model plus shaded renders from a few angles in the browser), awaiting their yes or no.
- Print bed size is unknown, and it matters for any merging (the plate is 260 mm long, a bit over a 256 mm bed).
- Laptop weight is to be confirmed.
- Next, per the brainstorming process: confirm the approach → short written design doc → user approval → plan → build in a new macro, keeping the same Params, axis convention and the `make_rig.py`-style validation.

**User preferences:** keep code comments short.
