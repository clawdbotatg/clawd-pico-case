# BAT2: Atomic Wedgie for the bigger battery (TEST)

**Test. Not in the print table yet.** For the RP2040-Plus with the 500 mAh
battery (52 × 13 × 7.4) along one long side.

| File | Copies |
|---|---|
| `bat2-base.stl` | 1 |
| `bat2-lid.stl` | 1 |

Both are new. Old lids and bases do not fit these. Joystick, buttons and the
RESET plunger are the usual ones (`../current/`, `../atomic-wedgie/`).

PETG, 0.16 mm layers, 4 walls, no supports, no brim, no raft. Lid:
elephant-foot compensation 0.15. Don't rotate (base floor down, lid face down).

Assembly: RESET plunger in first. Lay the battery in under the leaning wall,
wire end at the button end. Plug it in, run the wire along the end-wall
channel, then lower the boards in.

4.6 mm wider than the normal case on the battery side, lower part only.
Picture: `../../renders/bat2/new-vs-old.png`. Source: `cad/bat2_case.py`.
