# Calculations: AC-BP-RC revision C

Written by `calc.py` from `design/parameters.json` (sha256 `03afb08693be`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | a lid carries a person's foot | 7.532 N/mm2 | 11.2 N/mm2 | 0.67 | yes |
| S2 | a lid carries full snow on a soaked cover | 1.723 N/mm2 | 10.4 N/mm2 | 0.17 | yes |
| S3 | the beam carries a person and the snow | 3.189 N/mm2 | 8.674 N/mm2 | 0.37 | yes |
| S4 | the lowest end board holds the soil back for good | 5.531 N/mm2 | 8 N/mm2 | 0.69 | yes |
| S5 | the same board with people at the edge | 8.895 N/mm2 | 11.2 N/mm2 | 0.79 | yes |
| S6 | a middle post holds the long wall | 3.466 N/mm2 | 8.674 N/mm2 | 0.40 | yes |
| S7 | the slats carry the crates | 1.199 N/mm2 | 8 N/mm2 | 0.15 | yes |
| S8 | cord and stakes hold a lid down in a storm | 137.4 N | 171.4 N | 0.80 | yes |
| S9 | one person can lift a lid off | 13.01 kg | 16 kg | 0.81 | yes |
| S10 | the produce does not freeze in a normal winter, covered | 0.5 K | 1.1 K | 0.45 | yes |
| S11 | the produce does not freeze in a hard winter, covered, with warm bottles | 0.5 K | 1.6 K | 0.31 | yes |

Governing: S9 at 0.81.

## Basis of each check

- **S1:** 1200 N in the middle of 699 mm, shared by three boards.
- **S2:** 2.71 kN/m2, factors included.
- **S3:** two boards on edge over 830 mm; the middle posts' help is left out.
- **S4:** 4.6 kN/m2 at 507 mm depth, over 830 mm.
- **S5:** 5 kN/m2 on the ground beside the box.
- **S6:** the pressure at the foot taken over its whole height.
- **S7:** four crates of 16.1 kg in a bay.
- **S8:** one cord over each lid, a stake at each end; safety 1.4 on the grip.
- **S9:** limit is this pack's choice.
- **S10:** lowest temperature 0.2, freezing at -0.9; the margin is set against the error found by comparing the method with an exact answer.
- **S11:** 10 l at 40 degrees C each day the store is under 1 degree C.

## Temperature in the store

Mean of each month in degrees C, from `thermal.py`. Loaded on 1 November with 120 kg, covered on 1 December.

| Case | Oct, empty | Nov | Dec | Jan | Feb | Mar | Apr | Lowest | Days below 0 |
|---|---|---|---|---|---|---|---|---|---|
| normal winter, covered | 9.5 | 2.6 | 1.9 | 1.1 | 0.4 | 0.3 | 1.6 | 0.2 | 0 |
| normal winter, no cover | 9.5 | 2.6 | 1.3 | -0.3 | -1.1 | -0.7 | 0.7 | -1.2 | 82 |
| normal winter, covered, lids never propped in autumn | 9.5 | 4.9 | 2.3 | 1.2 | 0.4 | 0.3 | 1.6 | 0.2 | 0 |
| normal winter, covered, half full | 9.5 | 2.5 | 1.8 | 0.9 | 0.2 | 0.1 | 1.4 | -0.0 | 4 |
| normal winter, covered, dry soil | 9.6 | 2.6 | 1.8 | 1.0 | 0.2 | -0.0 | 1.4 | -0.1 | 29 |
| hard winter, covered | 9.5 | 2.6 | 1.9 | 0.3 | -1.2 | -1.1 | 0.4 | -1.8 | 67 |
| hard winter, covered, warm bottles | 9.5 | 2.6 | 1.9 | 1.1 | 1.0 | 1.0 | 1.3 | 0.7 | 0 |
| hard winter, covered, warm bottles, dry soil | 9.6 | 2.6 | 1.8 | 1.1 | 0.9 | 0.9 | 1.3 | 0.6 | 0 |
| normal winter, covered; finer grid and half the time step | 9.4 | 2.5 | 1.9 | 1.1 | 0.3 | 0.2 | 1.5 | 0.1 | 0 |

- **Normal winter:** monthly means of 1991 to 2020 at the coldest station in the national table, so that it holds for all of Estonia; most places are up to 2 degrees milder. **Hard winter:** January and February 6.5 degrees colder, one week at -25, no snow.
- **How good the method is:** for bare soil 0.98 m down it gives -1.8 to 14.4 degrees C over the year, where the exact answer is -1.3 to 13.9. Soil, produce and air change are assumed, so a real store can differ by more: keep a thermometer in it.

## Loads

- Snow on the lid 1.40 kN/m2. Wind peak pressure 392 N/m2, open country.
- The box weighs about 52 kg without lids and insulation, a lid 13 kg.

## Assumptions

- A1: a person's foot is shared by three lid boards, since three battens tie them together. Nobody jumps on a lid.
- A2: snow lies on the lid in full, with 300 mm of soaked leaves or straw under it.
- A3: boards and battens are as strong as C16; they are not graded. A board counts as 24 mm thick for its grooves.
- A4: garden soil weighs 18 kN/m3 and presses with half its weight sideways, drained. Water standing round the box is not calculated: the site is chosen for it, test T1. Soil grips a stake with 0.4 of its own pressure.
- A5: a lid is lifted with a pressure factor of 0.9 over its whole area. A lid propped open is not calculated.
- T1: moist loam: conductivity 1.6 W/mK, 2.2 MJ/m3K, 20 per cent water by volume, which freezes between 0 and -1 degrees C. The ground's surface is at air temperature all year: no snow, no sun.
- T2: extruded polystyrene 0.036, wood 0.14, dry leaves or straw 0.07 W/mK. Wet leaves insulate far worse: a tarpaulin keeps them dry.
- T3: the produce gives off 15 W a tonne at 0 degrees C and about twice that at 5, as beet. Taken from a search excerpt of USDA Handbook 66; the page itself was not read. Carrots give more, which helps against frost and hinders cooling in autumn.
- T4: 0.2 W/K leaks through the lids' joints. On cold nights in November and December the lids are propped, which changes air at 5 W/K on the day's average. Neither is measured.
