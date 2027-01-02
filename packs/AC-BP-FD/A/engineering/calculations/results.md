# Calculations: AC-BP-FD revision A

Written by `calc.py` from `design/parameters.json` (sha256 `02e8280bbc05`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | a tray's cross piece bears a hand | 2.89 N/mm2 | 8.31 N/mm2 | 0.35 | yes |
| S2 | a runner's screws carry a tray pressed down at one end | 88.7 N | 346 N | 0.26 | yes |
| S3 | one ceiling hook holds the whole rack | 388 N | 2.93e+03 N | 0.13 | yes |
| S4 | two of the four bolts hold the whole rack | 290 N | 2.09e+03 N | 0.14 | yes |
| S5 | current through a thermal fuse | 4.44 A | 5 A | 0.89 | yes |
| S6 | current from the adapter | 9.28 A | 9.34 A | 0.99 | yes |
| S7 | current through the relay | 8.89 A | 20 A | 0.44 | yes |
| S8 | the plate stays below what its fuse holds | 120 C | 129 C | 0.93 | yes |
| S9 | a resistor on the hot plate | 21.3 W | 22.8 W | 0.93 | yes |
| S10 | the heat keeps 55 C with the vents open | 143 W | 220 W | 0.65 | yes |
| S11 | wood stays cool enough until the air fuse opens | 98 C | 120 C | 0.82 | yes |

Governing: S6 at 0.99.

## Basis of each check

- **S1:** 50 N in the middle of 414 mm.
- **S2:** one screw 4 x 40 alone; wood crushed over the runner's thickness, 0.4 for the screw leaning.
- **S3:** 13.2 kg, doubled for a tug; hook 8 mm, 60 in the joist, the other hook gone.
- **S4:** M6 pressing on a post 28 thick; the chains lean, 0.67 of their pull is upwards.
- **S5:** 5 resistors of 27 ohm side by side: 107 W a bank.
- **S6:** two banks, two fans, relay; 80 % of 11.67 A.
- **S7:** both banks over one contact.
- **S8:** air of 65 C at the switch's upper tolerance and 107 W on 0.176 m2.
- **S9:** rated 50 W at 25 C, nothing left at 200 C.
- **S10:** 87 W through the walls, 56 W out of the vents, room 20 C.
- **S11:** relay stuck, vents shut: the air would reach 109 C.

## Weights and measures

- Cabinet with rack and trays 50 kg; rack with empty trays 8 kg, with 5 kg of food 13 kg; one tray 0.9 kg. Six trays hold 1.03 m2.
- The walls lose 2.5 W for each degree. Heater 213 W, with fans 220 W.
- Plates: about 120 C with the fans on, about 152 C if they stop.
- 3 kg of fresh fruit give up 2.4 kg of water: about 22 hours and 5.4 kWh. 5 kg: about 36 hours. The last water leaves more slowly than the heat allows; not counted. The air leaves with about 27 g of water in each kg.

## Assumptions

- A1: aspen without knots: 350 kg/m3 (5 % value), bending strength 18 N/mm2. Lower than graded spruce; aspen is not sold by strength.
- A2: wool 0.037 W/mK, wood 0.13 W/mK. Air in the duct takes 11 W/m2K from the plates with the fans on, 7 W/m2K without, heat rays included. Wood stays sound for hours at 120 C.
- A3: fruit holds 85 % water. 1.6 g of air pass the vents each second, from the vent size and a pressure of 1 to 3 Pa. Not measured.
- A4: a thermal fuse may open 15 K below its rated temperature when it stays there for long.
