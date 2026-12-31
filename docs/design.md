# Design

How the integrated rig works, what it has to meet, and why it's built this way.
Written 2026-12-29 from the original brief, spec, plan and decision log, which are in the git history.

## Targets

When they conflict: **stiffness and stability, then weight, then little support.**

| Target | Limit | Now |
|---|---|---|
| Tip angle, any direction, with a 2.5 kg laptop | at least 15° | 20.1° |
| PETG, all parts | about 750 g at most | 711 g |
| Size of any part (270 mm bed) | 265 mm | 265 mm (duct) |
| Lid opening | 5 to 10° | 7° |
| Leg lean | 30° at most | passes |
| Behind the hinge, above the laptop's lower edge | nothing within 80 mm (exhaust) | clear |
| Side exhaust facing down, share covered by the base | 15% at most | 11% |

Also:
- Nothing new to buy, and no heat-set inserts.
- No add-on clips. The slot is part of the base.
- No deck sticking out past the laptop, duct and gap fan. The legs make the stance.
- Everything is driven by the `Params` sheet, above all the legs and the slot.

The weight target was 500 g until 2026-12-29. Stiffer legs and tower sockets took it to 731 g, and that was accepted.
Weights are estimates (1.2 mm walls, 15% infill) and leave out support material.

## Axes

X = laptop depth (front edge 0, hinge at `lap_d`). Y = thickness (lid +Y, duct -Y). Z = up (the laptop stands on its side edge at `z_lap`).

## Parts

- **Base.** One print: deck, slot, front tower, gap-fan mount and nozzle, hub tray, duct posts, tower sockets and four legs.
- **Exhaust window.** The laptop stands on one of its side exhausts, so the deck is open there, from the USB-A port to the hinge. Two cross bars and the edges beside it carry the laptop.
- **Slot.** Follows the outline of the open laptop, so it sets the lid angle. A tooth on the front tower sits between base and lid. It is open at the hinge for the exhaust. TPU liners take up the play: change `liner_t` and reprint the liners, not the base.
- **Legs.** Oval, slightly bowed, splayed mostly sideways because that is the direction the rig would tip.
- **Lid towers.** Stand behind the slot wall in 30 mm sockets with a gusset underneath, so the sockets take the bending and the bolts only clamp.
- **Duct.** Taken from the first version, with a narrower mouth. Side lugs bolt it to posts on the base.
- **Hub tray.** Between the duct posts, so it moves with the duct. The hub drops in from above, knob facing out.

## Decisions

| Decision | Why | Downside |
|---|---|---|
| Laptop on its left edge | The USB-C cables are always used, so they go on top. Two USB-C pockets underneath would run through the gap-fan nozzle; one USB-A pocket only touches its corner | Cables hang from the top. The front USB-A port and the audio jacks are covered |
| Gap fan 9 mm further forward | Lets the USB-A cable drop straight down past it | Nozzle ends 9 mm further from the hinge |
| Duct mouth 96 mm wide | The foam flange has to fit between the rubber feet | Covers about 80% of the intake slots; the rest is above, below and beside it |
| Slot walls 20 mm high | The front rubber feet start at about 23 mm | A bit less grip on the base; the towers and duct carry the rest |
| One-piece base, printed upright | Stiffest, and needs the least hardware | About 235 cm² of overhang needs support. The way out is a frame printed upside down with a separate slot cradle bolted on |
| M3 bolts into captive nuts | Already on hand, no inserts | Nuts go in before the part |
| Socket bolts 20 mm apart, 5 mm outer wall | Rev 1 had them 8 mm apart in a socket open on one side | Towers sit 10 mm deeper |
| Duct lugs at the sides, flush with the back | The duct prints flat. Lugs underneath made it 276 mm tall | Duct is 24 mm wider |
| Lugs 12 mm wide | Keeps them out of the exhaust when the duct moves | Thin walls beside the nuts |
| Filter magnets grip the fan screw heads | The washers are stainless, and other screws would hit the fan frame | Only works if the fan screws are magnetic |
| 40 mm nozzle | Keeps its inner walls at 45° or steeper | Fan hangs 10 mm lower |
| Rebuild by running the macro again | Live updates would need custom code to load with the file | One extra click |
| Leg tops fixed in `coolrig/legs.py` | They have to land on the beams | Only the feet and leg sections are in the sheet |

## Other layouts

All three are in [`spikes/`](../spikes/README.md) and worth keeping:
1. **One-piece base.** Chosen: fewest parts and bolts.
2. **Spine with leg yokes.** Legs can be swapped, but 9 parts and more bolts.
3. **Split clamshell.** Widest stance and washers tune the slot, but heaviest.

Before those: slotted fins, sled runners (too hard to print) and a faceted style.

## Not covered yet

Airflow tuning, stress analysis, fillets and final looks, and a frame for a spare filter under the gap fan.
