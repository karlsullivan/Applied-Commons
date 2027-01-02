# Calculations: AC-BP-RW revision C

Written by `calc.py` from `design/parameters.json` (sha256 `f8bf68587c49`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | a pallet foot does not crush the block | 0.4679 N/mm2 | 1.667 N/mm2 | 0.28 | yes |
| S2 | the ground carries the middle wall | 18.22 kN/m2 | 50 kN/m2 | 0.36 | yes |
| S3 | the dry walls do not rock over sideways, tank full, wind and a person leaning | 1999 N | 3945 N | 0.51 | yes |
| S4 | the full tank and stand do not tip | 2268 N m | 6269 N m | 0.36 | yes |
| S5 | wind does not slide the nearly empty tank with the two walls strapped to it | 1249 N | 1766 N | 0.71 | yes |
| S6 | wind does not tip the nearly empty tank | 1417 N m | 1766 N m | 0.80 | yes |
| S7 | the overflow passes a cloudburst before the tank is full to 30 mm below its top | 1.2 l/s | 1.397 l/s | 0.86 | yes |
| S8 | the first-flush pipe holds the first rain | 16 l | 16.25 l | 0.98 | yes |
| S9 | holes in one bed give nearly the same, tank low | 0.1195 - | 0.2 - | 0.60 | yes |
| S10 | one bed gets a day's water in a quarter of an hour, tank low | 3.368 min | 15 min | 0.22 | yes |
| S11 | the tank lasts two dry weeks | 14 days | 22.14 days | 0.63 | yes |
| S12 | the straps press the nearly empty tank's pallet on its walls hard enough that wind does not slide it off them | 301.3 N | 500 N | 0.60 | yes |
| S13 | a strap holds its tension and its wall's weight when the wind lifts one side | 1383 N | 3924 N | 0.35 | yes |

Governing: S8 at 0.98.

## Basis of each check

- **S1:** 2340 N on one foot of the middle row.
- **S2:** 8.6 kN, spread 1 in 2 through 150 mm of gravel.
- **S3:** wind 832 N; each wall can lean until the load stands on its edge.
- **S4:** about the outer edge of an outer wall.
- **S5:** 100 l left in the tank; without straps and water it slides.
- **S6:** straps hold the two outer walls to the pallet.
- **S7:** 40 m2 of roof, 50 mm pipe.
- **S8:** 0.4 l on each square metre of roof.
- **S9:** 0.42 m at the header, 8 mm lost in the set, 30 mm uneven ground, holes 0.04 mm apart; limit: sources.md S1.
- **S10:** 9.6 l at 171 l/h.
- **S11:** 4 beds, 38 l a day.
- **S12:** pull in each strap leg; the tank and 100 l alone hold 706 N of the wind's 1249 N.
- **S13:** one leg; the wall's weight x 1.5 on two legs, against half of 800 kg, the strap's working load limit for the loop: never tighten beyond it.

## Flow of one bed

28 holes, 10 m of supply pipe, clean filter. Calculated, not measured.

| Water in the tank | Head above the lines | Flow | Time for 9.6 l |
|---|---|---|---|
| full | 1.32 m | 269 l/h | 2.1 min |
| three quarters | 1.13 m | 248 l/h | 2.3 min |
| half | 0.94 m | 225 l/h | 2.6 min |
| a quarter | 0.74 m | 200 l/h | 2.9 min |
| last 100 l | 0.55 m | 171 l/h | 3.4 min |

- 30 mm of rain on a 40 m2 roof fills the tank.
- Tank, water and stand weigh about 1420 kg.

## Assumptions

- A1: a block weighs 16 kg and the smallest pallet foot bears on 100 x 50 mm. Firm garden soil under the gravel carries 50 kN/m2; the middle wall takes half of the tank.
- A2: wind pressure 460 N/m2 on the tank's long side; friction 0.5 between pallet, blocks and gravel.
- A3: a common 1000 l IBC, 1200 x 1000 x 1160 mm, 60 kg empty, valve axis 150 mm above the pallet's underside. Tanks differ: measure the one bought.
- A4: a bed loses 4 mm of water on a dry day in June.
- A5: a cloudburst brings 0.03 l/s on each square metre of roof; over a month 80 % of the rain reaches the tank.
- A6: hole discharge coefficient 0.75; fittings and filter as in parameters.json; holes in one set differ by 0.04 mm at most. Test T6 measures the real flow.
