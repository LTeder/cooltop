# Layout spikes (kept on purpose)

Three throwaway-but-working layouts from 2026-12-12. All three are worth keeping.
Run any of them with `freecadcmd spikes/<name>/spike_<name>.py` (prints checks, writes renders; needs FreeCAD 26.3).

| Folder | Layout | Parts | ~g | Tip | Idea |
|---|---|---|---|---|---|
| `monobase/` | 1 · One-piece base | 4 | 715 | 20° | Body + arches + front tower + 4 bowed legs in one print; towers and duct bolt on. **Chosen to develop.** |
| `yokes/` | 2 · Spine + leg yokes | 9 | 761 | 21° | Narrow spine, front/rear leg pairs bolted underneath; legs swappable, print flat. |
| `halves/` | 3 · Split clamshell | 5 | 905 | 24° | Duct half + lid half, each with 2 legs, bolted across the slot; washers tune slot width. |

Each folder has `lid_front.png` and `no_laptop.png`. Weights use the current estimate in `tools/checks.py`; the notes from the time were 45 to 85 g higher.
