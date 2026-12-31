# Next steps

## 1. Print the test pieces

In `stl/test/`, about 75 g in total, already turned the right way up. They are cut from the real parts, so rebuild them after any change.

![The five PETG test pieces](img/test_pieces.png)

| Piece | Check |
|---|---|
| `TestSlotGauge`, with the three `TestLiner` strips (TPU) | Lay it flat and stand the laptop on it, lid open. Does it slide in? Is the lid at about 7°? Does the USB-A plug fit the opening? Do the exhaust slots sit over the openings? |
| `TestSocket` and `TestTowerFoot` | Do the nuts drop in and both M3x20 bolts reach? Does it wobble? |
| `TestDuctPost` and `TestDuctLug` | Does the nut drop in, and does the bolt clamp before it bottoms out? |

The gauge does not reach the rubber feet. Check those by hand: the slot walls are 20 mm high, so the lowest foot must start higher than that.

## 2. Still to measure

| Measure | Now | Param |
|---|---|---|
| Lowest rubber foot, up from the edge | 23 | `ffoot_z0`, `rim_h` |
| Rubber feet height | 3 | `foot_h` |
| USB-A plug length, if you use a cable there | 35 | `plug_len` |
| Fan hub size, port end and knob side | 69 x 41 x 18 | `hub_l`, `hub_w`, `hub_h` |
| M3 bolt lengths in the kit | up to 20 | `bolt_len` |
| M3 nut: across flats, thickness | 5.6, 2.6 (slot) | `nut_af`, `nut_t` |
| #6 screw lengths | 1" needed | `pilot_d` |
| Does a filter magnet hold on a fan screw? | assumed yes | |

Put the numbers in the `Params` sheet of `integrated_rig.FCStd`. The saved sheet wins, so changing only
the defaults in `coolrig/params.py` does nothing to that file. Change both so a fresh build matches.

## 3. Print the rig

Base first, then the towers and duct, then the TPU parts.

## Known issues

- The side exhaust now blows down between the legs, next to the gap fan's intake. That fan may pull in some warm air. Compare temperatures with it on and off.
- PETG softens at about 80 °C and the window bars sit in the exhaust. Check them after the first long run.

## Ideas for later

- Fillets on the towers and front tower.
- A spare filter in a 120 mm frame under the gap fan.
- Lighter base, once the test pieces show how stiff the joints are.
