# Calculations: AC-BP-PM revision B

Written by `calc.py` from `design/parameters.json` (sha256 `2ad4542563cb`), with accalc version 4. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | a slab with nothing under its middle carries a barrow's wheel | 1.18 N/mm2 | 1.65 N/mm2 | 0.71 | yes |
| S2 | a corner carries the wheel on a full bed | 1.54 N/mm2 | 1.65 N/mm2 | 0.93 | yes |
| S3 | a slab one day old can be lifted at two edges | 0.111 N/mm2 | 0.333 N/mm2 | 0.33 | yes |
| S4 | the long wall stays straight between the wedges | 0.281 mm | 1 mm | 0.28 | yes |
| S5 | a cross wall stays straight with one side full and the other empty | 0.607 mm | 1 mm | 0.61 | yes |
| S6 | the wedges press harder than the concrete | 442 N | 900 N | 0.49 | yes |
| S7 | a wedge does not slide back by itself | 0.0375 - | 0.417 - | 0.09 | yes |
| S8 | the screws keep the cleat from tipping over | 270 N | 767 N | 0.35 | yes |
| S9 | the same screws hold against the push and the pull together | 0.453 - | 1 - | 0.45 | yes |
| S10 | the filled mould hardly sags when two people carry it by its ends | 0.964 mm | 2 mm | 0.48 | yes |
| S11 | one person lifts a slab | 18.8 kg | 25 kg | 0.75 | yes |
| S12 | two people lift the filled mould | 26.2 kg | 30 kg | 0.87 | yes |
| S13 | one batch fills one mould | 17 l | 18.4 l | 0.92 | yes |

Governing: S2 at 0.93.

## Basis of each check

- **S1:** 2250 N in the middle, spanning 350 mm; plain concrete C30/37 in bending, 1.55 x 2.0 x 0.8 / 1.5.
- **S2:** Westergaard's corner formula, radius of relative stiffness 291 mm. With no bed under the corner it would be 2.7 N/mm2 and break: bed the corners.
- **S3:** own weight doubled for a jerk.
- **S4:** 6.2 kPa over the full height, wedges 330 mm apart, each part taken as simply supported.
- **S5:** 400 mm between its housings.
- **S6:** three pairs of 300 N; the wall is 950 mm long.
- **S7:** slope 1 in 27 against friction on both its faces.
- **S8:** three screws 5 x 90, 27 mm in the bearers, and two 5 x 60 from below, all taken as the weaker 5 x 90; the push acts at half the cleat's height, so each screw pulls as much as it is pushed; EN 1995-1-1 8.7.2 with d = 5 instead of 6 or more.
- **S9:** sideways 270 N against 471 N a screw, thread as smooth shank, friction left out.
- **S10:** 52 kg; only the two cleats counted.
- **S11:** 400 x 400 x 50 mm.
- **S12:** mould 12.5 kg, concrete 40.0 kg; fill it where it stays if you can.
- **S13:** 8.5 + 17.0 + 12.3 + 4.25 kg make 18.4 l.

## Concrete, weights, test bar

- One batch: 18.4 l for 17.0 l of mould; 462 kg of cement in a cubic metre; water to cement 0.50.
- Slab 18.8 kg; mould 12.5 kg empty, 52.5 kg full.
- Test bar 50 x 50 mm on supports 350 mm apart: 76 kg hung from its middle, hanger included, bend it with 3.1 N/mm2. Each kilogram adds 0.0412 N/mm2.

## Assumptions

- A1: the heaviest load is one wheel of a barrow or a person's heel, 1500 N. A barrow with 100 l of wet concrete weighs about 260 kg, 60 % of it on the wheel. No cars, no tractors.
- A2: the slab lies on a compacted bed of 0.05 N/mm3 and may have lost it under its middle, supported only near two opposite edges, 350 mm apart. The load's print has a radius of 50 mm.
- A3: after a day at 15 degrees or more the concrete carries 0.5 N/mm2 in bending. Not measured; colder concrete needs longer.
- A4: cement 3.1 kg/l, sand and stone 2.65 kg/l, 2 % trapped air, fresh concrete 2350 kg/m3 or 24 kN/m3.
- A5: tamping by hand presses 5 kPa sideways on a wall, over its whole height, on top of the wet concrete's own pressure. Not measured. A vibrating table is not covered.
- A6: a wedge tapped in with a mallet of 300 g presses with 300 N; friction between wet wood and film is 0.2.
- A7: the plywood bends with 7000 N/mm2 across its thickness, in either direction.
- A8: the concrete reaches class C30/37. The test bar checks it; nothing else does.
