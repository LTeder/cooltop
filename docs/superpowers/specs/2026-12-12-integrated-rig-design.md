# Integrated cooling rig: design

Status: approved by the user 2026-12-12 (joints use the M3 bolt kit, see Fastening). Builds on layout 1 ("one-piece base", `spikes/monobase/`).
Background: `docs/hardware.md` (hardware on hand), `docs/redesign-brief.md` (requirements given to the spikes),
`spikes/README.md` (all three layouts, kept).

## Intent

The user is building a stand that holds a 15.6" Clevo laptop (2.4-2.5 kg) upright on its side edge with the lid
cracked open, so fans can push air into its bottom intake and through the lid gap. The first version was a set of
boxes, posts and clips bolted to a big plate. The user wants one integrated structure instead: splayed legs for
stability, a compact robust base, a slot the laptop drops into, towers for rigidity, and the fan manifold, built
so that it looks designed rather than assembled, and uses the hardware already on hand.

They also want to keep experimenting on their own, mainly with **the legs and the laptop slot** (the most
visible parts), so the model must stay parametric and easy to change.

## Goals

- One main printed body (base): deck, slot, front-edge tower, gap-fan mount and nozzle, hub holder, cable
  routing and all four legs in a single print, like layout 1.
- Few, well-designed joints: lid towers and duct fasten with M3 button-head bolts into captive hex nuts; no heat-set inserts.
- Low material use: whole rig (all PETG parts, duct and towers included) about **500 g**, as a soft target.
  Priorities when they conflict (user's decision): **stiffness and stability first** (tip >= 15 deg, no wobbly
  joints), **then weight, then little or no support.** Report the weight honestly if it lands above 500 g.
- Parametric: a Params spreadsheet like the original macro, with leg and slot settings grouped at the top.
- Laptop held at `lid_deg` (default 7, range 5-10) by the slot geometry; no clips.
- Passes `tools/checks.py`: every part fits the 270 mm cube, one valid solid each, no overlaps, tip angle >= 15 deg,
  exhaust keep-out clear.

## Non-goals (for this round)

- Airflow tuning of the nozzle and duct beyond "follows the gap, no obvious choke".
- Restyling the duct (it may move once vents are measured; keep it parametric).
- Structural analysis (FEA). Stiffness is judged by section sizes, rib depth and print orientation.
- Final fillets and cosmetic polish beyond what is cheap.
- The spare-filter frame under the gap fan.

## Anti-goals (would make it a failure even if it works)

- Needing to buy new hardware (everything should use what's on hand).
- A base that only prints with large amounts of support, or that wastes most of a spool.
- A plate or deck that sticks out past the laptop + duct + gap-fan footprint (the legs make the stance).
- Add-on clips, or anything blocking the hinge-edge exhaust.
- Losing the original macro or the three spikes.

## Constraints

- Printer: Snapmaker U1, 270 mm cube (parts <= 265 mm in every bbox dimension). PETG structure; TPU in the same job.
- Laptop: 360 x 250 x ~25 mm, ~2.5 kg; `base_t`/`lid_t` (19/6) and vent positions are guesses until measured.
- Exhaust keep-out: nothing in x 250..330 at z >= z_lap.
- Hardware: see `docs/hardware.md`. On hand: M3 button-head bolts + nuts (lengths assumed 6-20 mm), #6/#8
  carbon-steel self-tappers, stainless washers, heat-set inserts. Fan screws come with the fans.
- Axis convention from the original macro header (X depth, Y thickness lid +Y, Z up).

## Approaches considered

1. **One-piece base** (chosen): body, front tower and all four legs in one print; towers and duct bolt on.
   Stiffest and most seamless, and it needs the least hardware (about 8 M3 bolts). Costs a big single print,
   which this design answers by slimming the body and shaping it to print without support.
2. **Spine + leg yokes**: narrow spine with bolted leg pairs. Swappable legs, but 9 parts, ~8 more bolts and a
   weak racking joint.
3. **Split clamshell**: two halves with integrated legs, bolted across the slot; washers tune the slot. Nice legs
   and widest stance, but the halves can rock on 4 long bolts, and it uses the most material (~990 g).

The user picked 1 because it uses the least hardware, and wants all three kept (`spikes/`). One idea is borrowed
from 3: tunable slot fit, done here with thin TPU liners instead of washers.

## The design

### Parts
| Part | Material | Joins by |
|---|---|---|
| Base (deck, slot rim, front tower, gap-fan carrier + nozzle, hub holder, cable path, 4 legs) | PETG | - |
| Lid tower A, Lid tower B | PETG | socket in the base + 2 M3 bolts each, captive nuts |
| Duct (2x 120 fans, filters) | PETG | 2 lugs + 2 M3 bolts into captive nuts in base pedestals |
| Slot liners (duct side, lid side, front) | TPU | press/drop-in, no hardware |
| Feet pads (4) | TPU | press-on caps or printed onto the feet |

### Base
- **Deck and underside.** A deck strip that hugs the laptop footprint (as in the spike). Instead of a solid deck and
  solid arch beams, the underside is an **open ribbed vault**: pointed (gothic) arches between the legs and under
  the deck, so every downward-facing surface is >= 45 deg from horizontal and prints without support. This is also
  where most of the material saving comes from.
- **Legs.** Four splayed legs merged into the body, splaying mostly in Y (the tippy direction), lofted teardrop or
  oval sections that taper to the knee and flare into the arches and at the foot, with a slight bow (like the spike).
  No more than ~30 deg from vertical so they print upright. Leg settings in the Params sheet: foot positions
  (splay in X and Y), top section, knee section, foot section, bow amount.
- **Slot.** The slot rim follows the laptop's footprint at `lid_deg`, with room for TPU liners
  (`liner_t`, default 1.5 mm, plus `clear`). The rim is open at the hinge end (exhaust). Swapping liners of
  different thickness tunes the fit to the real laptop without reprinting the base.
  *My calls:* the slot grips base and lid together (the rim hugs the outline of both, as in the spike), and the
  laptop drops straight down into it with the lid already open at `lid_deg`. The front tooth keeps the opening at
  the front edge. The towers stand beside the lid, so they never block insertion and stay bolted in place.
  The rim stops at x = 250 (nothing past the hinge edge above `z_lap`).
- **Front-edge tower.** Part of the base: rises at the laptop's front edge, with a tooth that sits in the V between
  base and lid, so the lid angle and front edge are held by structure (replaces both clips). Height is a parameter.
- **Gap fan.** The 92 mm fan hangs under the deck on its own screws (into the carrier), blowing up through a nozzle
  that tapers into the lid gap. The nozzle walls stay steeper than 45 deg.
- **Hub holder.** A pocket on the duct-side wing for the 69 x 41 x 18 hub, knob facing outward and reachable, port
  side open toward the cable path.
- **Cables.** A channel from the hub to the duct pedestal and to the gap fan, zip-tie slots, and a strain-relief
  feature for the 12 V barrel cable (an S-bend channel or a zip-tie anchor at the deck edge).

### Lid towers
- Two towers backstop the lid. Each foot drops into a socket in the base (about 20 mm deep) and is held by 2 M3
  bolts into captive nuts, so the socket walls take the bending and the bolts only clamp.
- T or L section (the spike's 8 mm plate plus tapered web), printed lying on their side so layers run along the
  tower. Height ~0.6 x laptop width, as before.

### Duct
- The original macro's duct, unchanged in shape and parameters, plus 2 lugs that bolt down onto base pedestals (M3, captive nuts).
- **Filter magnets:** the stainless washers on hand aren't magnetic enough. Replace the washer pockets with pilot holes
  at the same spots for carbon-steel pan-head self-tappers, heads sitting flush, as magnet targets.

### Fastening
- M3 button-head bolts into captive M3 hex nuts (pocket 5.6 AF x 2.6 deep, entered from below or the side), M3
  washers under the heads. Clamp length plus nut must fit a 20 mm bolt (`bolt_len`, default 20), so bosses are
  sized for it. Bolt diameter, nut size and `bolt_len` are parameters.
- Nut pockets and bolt holes run vertical or horizontal so they print round; a 1-layer sacrificial bridge over
  pockets printed from below is fine.
- #8 carbon-steel self-tappers serve only as filter-magnet targets (see Duct) or as a fallback where a nut pocket
  won't fit (`pilot_d` ~3.3 mm).
- The duct position stays parametric (`duct_cx`, `duct_cz`) for when vents are measured.

### Model and files
- New macro `integrated_rig.FCMacro`, separate from `laptop_cooling_rig.FCMacro` (which stays as is), with its own
  Params spreadsheet. Reuse the original parameter names where the meaning is the same.
- Editing the Params sheet and recomputing should update the model. If that can't be done robustly in the GUI,
  re-running the macro must rebuild everything from the current sheet values without losing edits.
- `make_integrated.py`: builds headless, runs `tools/checks.py`, saves `integrated_rig.FCStd`, exports
  `stl/integrated/<part>.stl`, and writes a render page for review.
- A better gram estimate in `tools/checks.py` (walls + infill, not a flat 45 %) to check the 500 g target.

## Checks and priorities (my calls)

- **Print orientation:** the base prints upright on its feet (the spike's base is 262 x 242 x 235 mm, so it fits).
  "Little support" means: bridges up to ~20 mm (nut pockets, cable channels, the fan carrier opening) are fine;
  any support island must be small and local; no support under the deck or arches.
- **Tip test:** `tools/checks.py` as is: worst direction over the whole foot outline, with every printed part's
  mass included plus a 2.5 kg laptop at the middle of the laptop box.
- **Live parameters:** a one-step rebuild is enough: running the macro on an open document rebuilds every part from
  the current Params sheet and keeps the sheet's edits. (Fully live recompute would need FreeCAD to load custom
  code every time the file opens, which breaks easily.)
- **Hardware:** M3 bolts + captive nuts by default; sizes and `bolt_len` are parameters.

## Left to the builder

- How to build the vaulted underside and leg lofts in the Part API, as long as the result is valid single solids.
- Exact rib layout, wall thicknesses, socket and nut-pocket details, nozzle shape.
- Where the hub sits along the wing, and the cable-channel route.
- Print orientation notes for each part, written into the render page.
