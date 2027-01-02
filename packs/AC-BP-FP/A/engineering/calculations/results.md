# Calculations: AC-BP-FP revision A

Written by `calc.py` from `design/parameters.json` (sha256 `47c109b0c973`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the fruit gets the pressure wanted | 2.8 bar | 3.14 bar | 0.89 | yes |
| S2 | the head beam does not break in bending | 4.51 N/mm2 | 13 N/mm2 | 0.35 | yes |
| S3 | nor in shear | 1.68 N/mm2 | 2.15 N/mm2 | 0.78 | yes |
| S4 | the head beam is not crushed above its pad | 0.908 N/mm2 | 1.35 N/mm2 | 0.67 | yes |
| S5 | the beams are not crushed under the end plates | 0.838 N/mm2 | 1.35 N/mm2 | 0.62 | yes |
| S6 | the rods hold | 7.36e+03 N | 4.86e+04 N | 0.15 | yes |
| S7 | the end plates do not bend | 1.55e+05 Nmm | 3.94e+05 Nmm | 0.39 | yes |
| S8 | the ram pad brings the load to the outer beams | 6.18e+05 Nmm | 9.4e+05 Nmm | 0.66 | yes |
| S9 | the bed holds where it stands out over the beams | 0.775 N/mm2 | 1.36 N/mm2 | 0.57 | yes |
| S10 | the pressing plate holds round the jack | 0.863 N/mm2 | 1.36 N/mm2 | 0.63 | yes |
| S11 | the slats are not crushed where they cross | 0.736 N/mm2 | 1.08 N/mm2 | 0.68 | yes |
| S12 | the press does not tip when the lever is pulled | 1.02e+05 Nmm | 1.29e+05 Nmm | 0.79 | yes |

Governing: S1 at 0.89.

## Basis of each check

- **S1:** 19620 N on 250 x 250 mm.
- **S2:** three beams 45 x 145 on 380 mm between the rods, load spread over 180 mm.
- **S3:** 14715 N at each end, loads multiplied.
- **S4:** EN 1995-1-1 6.1.5: length of the pad and 30 mm on each side, no other increase.
- **S5:** the same rule; the middle beam ends at the plate.
- **S6:** four rods M12, EN 1993-1-8 Table 3.4.
- **S7:** a third of the end load on each beam, 31.5 mm from rod to the middle of the outer beam; plastic.
- **S8:** two plates 80 x 10 on each other; the plywood above them not counted; plastic.
- **S9:** shear between the layers, 39.5 mm out.
- **S10:** shear between the layers, 44 mm out from the block; bending is 2.1 N/mm2 of 19.9.
- **S11:** 64 % of the area carries.
- **S12:** 60 N at 1131 mm, empty press, over the back ends of the feet.

## Weights and measures

- Press 44.0 kg. One filling is 11.2 kg of fruit, about 6 to 7 kg of juice.
- 3.1 bar on the fruit at 2 t. Each rod then carries 4905 N.

## Assumptions

- A1: the jack gives 2 t at most. The shop's page states no overload valve. The factor of 1.5 is the margin.
- A2: the jack's foot covers 90 x 90 mm or more. It stands on one block or more, which spreads its load at 45 degrees.
- A3: fruit lies in the form at 0.9 kg a litre and is pressed to about a third of its thickness. Between 50 and 65 % of its weight becomes juice.
- A4: a hand on the lever pushes sideways with 60 N.
- A5: aspen across the grain carries 2 N/mm2 and weighs 450 kg/m3.
