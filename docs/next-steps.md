# Next steps

## 1. Measure

| Measure | Now | Param |
|---|---|---|
| Laptop base thickness, at the front edge | 19 | `base_t` |
| Laptop lid thickness, at the front edge | 6 | `lid_t` |
| Laptop depth and width | 250, 360 | `lap_d`, `lap_w` |
| Intake vents: start and end from the front edge, and from the edge the laptop stands on | centred at 150, 180 | `duct_cx`, `duct_cz` |
| Where the exhaust comes out | hinge edge | `exhaust_len` |
| Which side edge the laptop stands on, and any ports or vents there | unknown | |
| Fan hub size, port end and knob side | 69 x 41 x 18 | `hub_l`, `hub_w`, `hub_h` |
| M3 bolt lengths in the kit | up to 20 | `bolt_len` |
| M3 nut: across flats, thickness | 5.6, 2.6 (slot) | `nut_af`, `nut_t` |
| #6 screw lengths | 1" needed | `pilot_d` |
| Does a filter magnet hold on a fan screw? | assumed yes | |

A photo of the laptop's underside with a ruler in it covers the vents and exhaust.

Put the numbers in the `Params` sheet of `integrated_rig.FCStd`. The saved sheet wins, so changing only
the defaults in `coolrig/params.py` does nothing to that file. Change both so a fresh build matches.

## 2. Print test pieces

About 40 to 60 g in total. These still have to be made:
1. A short piece of the slot with its liner: laptop fit and lid angle.
2. One tower socket with the foot of a tower: fit and stiffness.
3. One duct lug with its post: does the nut drop in, does the bolt clamp?

## 3. Print the rig

Base first, then the towers and duct, then the TPU parts.

## Known issues

- An M3x20 bolt bottoms out in the duct posts: the hole is 13.1 mm deep past the lug and the bolt needs 14.0. Use M3x16, or deepen the hole in `_duct_mounts` (`coolrig/base.py`). The checks only catch bolts that are too short.
- `vault_rib` in the sheet does nothing.
- `counterbore`, `pilot`, `nut_pocket` and `bolt_hole` in `coolrig/fasteners.py` aren't used by any part.

## Ideas for later

- Fillets on the towers and front tower.
- A spare filter in a 120 mm frame under the gap fan.
- Lighter base, once the test pieces show how stiff the joints are.
