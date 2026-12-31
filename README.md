# Laptop cooling rig

3D-printed stand that holds a 15.6" Clevo laptop on its side edge with the lid open about 7°.
Two 120 mm fans blow into the bottom panel, and a 92 mm fan blows up into the gap between keyboard and lid.
Parametric FreeCAD model, PETG with TPU liners and feet.

**Not printed yet.** The laptop is measured, and the test pieces in `stl/test/` come first:
see [docs/next-steps.md](docs/next-steps.md).

The laptop stands on its left edge, so the USB-C ports are on top. The deck is open under the side exhaust
and has a cable drop for the USB-A port next to it. The other USB-A port and the audio jacks are covered.

| Lid side | Duct side | Base from above |
|---|---|---|
| ![Lid side with the laptop in place](docs/img/lid_side.png) | ![Duct side with the laptop in place](docs/img/duct_side.png) | ![Base from above: gap-fan nozzle, USB plug in blue, exhaust window](docs/img/no_laptop.png) |

## Printing

STLs are in `stl/integrated/`. They sit where they do in the assembly, so turn each part in the slicer.
The largest is 265 mm, for a 270 mm bed.

| Part | Material | ~g | Print it |
|---|---|---|---|
| `Base` | PETG | 446 | On its feet, tree supports under the deck and nozzle, brim on the feet |
| `LidTowerA`, `LidTowerB` | PETG | 43 each | Plate face down (the side that touches the lid) |
| `Duct` | PETG | 180 | Back face down, mouth up |
| `LinerDuct`, `LinerLid`, `LinerFront` | TPU | 20 total | Flat |
| `Foot0` to `Foot3` | TPU | 3 each | Sole down |

## Assembly

Drop each nut into its slot before fitting the part.

- Lid towers: 2 M3x20 button-head bolts and nuts each.
- Duct: 2 M3x20 bolts and nuts.
- 92 mm fan: 4 #6 x 1" self-tapping screws, from below through the fan.
- 120 mm fans: their own screws. The cables leave through the slot at the duct's lower front corner.

## Building

Needs FreeCAD 26.3 (`brew install --cask freecad`).

- **In FreeCAD:** run `integrated_rig.FCMacro`, edit the `Params` sheet, then run the macro again. Leg and slot settings are at the top.
- **From a terminal:**

```
FC=/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd
$FC make_integrated.py     # check, save integrated_rig.FCStd, export STLs
$FC tests/run_tests.py     # all tests
```

`make_integrated.py` uses the sheet saved in `integrated_rig.FCStd`, so edits made in FreeCAD are kept.

## What's here

| Path | |
|---|---|
| `integrated_rig.*`, `make_integrated.py`, `coolrig/` | The current design |
| `laptop_cooling_rig.FCMacro`, `make_rig.py`, `cooling_rig.FCStd`, `stl/*.stl` | The first version: plate, posts and clips |
| `spikes/` | Three layouts tried before settling on the current one |
| `tools/`, `tests/` | Print checks, renders, tests |
| [docs/design.md](docs/design.md) | Targets, and why it's built this way |
| [docs/hardware.md](docs/hardware.md) | Printer, laptop, fans and fasteners |
| [docs/next-steps.md](docs/next-steps.md) | What to measure, test prints, known issues |

## License

[CC BY-NC-SA 4.0](LICENSE): share and remix with credit, under the same license, but not commercially.
This covers the models, prints, scripts and docs.
