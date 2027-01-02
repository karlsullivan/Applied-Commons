# Calculations: AC-BP-PT revision B

Written by `calc.py` from `design/parameters.json` (sha256 `9be48e2c99af`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | posts and rafters do not break, buckling included | 0.6444 - | 1 - | 0.64 | yes |
| S2 | posts and rafters do not shear | 0.2221 - | 1 - | 0.22 | yes |
| S3 | the screws of an eave hold | 454.8 N | 712 N | 0.64 | yes |
| S4 | the eave plates do not break | 0.1806 - | 1 - | 0.18 | yes |
| S5 | the screws of the ridge hold | 0.2438 - | 1 - | 0.24 | yes |
| S6 | the screws between post and stub hold | 229.5 N | 492.9 N | 0.47 | yes |
| S7 | the soil carries a stub | 72.12 kN/m2 | 100 kN/m2 | 0.72 | yes |
| S8 | the soil above the cleats holds a stub down | 1128 N | 1257 N | 0.90 | yes |
| S9 | the cleats stay on the stub | 324.5 N | 492.9 N | 0.66 | yes |
| S10 | the soil holds a stub sideways | 1122 N | 1329 N | 0.84 | yes |
| S11 | the hip boards hold the roof film | 428.1 N | 568.5 N | 0.75 | yes |
| S12 | the battens hold the roof film | 321.1 N | 568.5 N | 0.56 | yes |
| S13 | the diagonal boards hold the tunnel lengthwise | 139.3 N | 568.5 N | 0.25 | yes |
| S14 | a door stud does not break | 6.783 N/mm2 | 18.2 N/mm2 | 0.37 | yes |
| S15 | the ridge sinks little under full snow | 3.577 mm | 29 mm | 0.12 | yes |
| S16 | the frame leans little in the wind | 15.55 mm | 40.83 mm | 0.38 | yes |
| S17 | the screws of an eave hold snow that does not slide | 453.4 N | 514.2 N | 0.88 | yes |
| S18 | posts and rafters hold snow that does not slide | 0.9668 - | 1 - | 0.97 | yes |
| S19 | the soil carries a stub under snow that does not slide | 104.9 kN/m2 | 140 kN/m2 | 0.75 | yes |

Governing: S18 at 0.97.

## Basis of each check

- **S1:** wind across, pressure inside + snow both; moment 0.794 kNm, force 1.30 kN.
- **S2:** wind across, suction inside + snow left.
- **S3:** wind across, pressure inside + snow both; 0.794 kNm at the joint; 30 screws in each member, both faces.
- **S4:** wind across, pressure inside + snow both.
- **S5:** wind along; 1.39 kN.
- **S6:** snow both.
- **S7:** snow both + wind across, suction inside; 2.26 kN on stub and two cleats.
- **S8:** wind along; soil spreading 1 in 4 above the cleats.
- **S9:** 6 screws.
- **S10:** wind across, pressure inside + snow both; Broms' formula for a short stiff post, with the heel board; safety 1.4.
- **S11:** wind along the tunnel; 1284 N at each post.
- **S12:** a screw every 250 mm.
- **S13:** 1741 N on both ends' faces, shared by four side braces.
- **S14:** 1.01 kN/m over 1908 mm.
- **S15:** elastic 2.4 mm, half as much again for creep and slip; limit span / 100, own choice.
- **S16:** ridge, elastic 10.4 mm, half as much again for slip in the joints; limit height / 60, own choice.
- **S17:** shape factor 0.8 x 1.75 kN/m2 = 1.40 kN/m2 on plan, both slopes, times 1.5; no wind; 0.672 kNm.
- **S18:** the same load, buckling included.
- **S19:** 3.28 kN; a rare load: 1.4 times the value of S7, still under what breaks firm soil.

## Loads and method

- Snow on the ground 1.75 kN/m2; on the roof 0.70 kN/m2 on plan.
- Wind peak pressure 422 N/m2 at the ridge, open country.
- One frame is solved in 18 load cases. Hinges at the ground and at the ridge; stiff eaves. The solver gives the thrust of a rectangular portal within 0.00 % of the hand formula.
- On one leg at most: 2.26 kN down, 1.13 kN up, 1.12 kN sideways, factors included.
- Snow that sticks and does not slide is S17 to S19. Drifts are not calculated.
- Under suction the film lifts off the rafters and pulls at the hip boards. The frame is solved with the suction on the rafters, which bends them more.

## Assumptions

- A1: timber, boards and film weigh 0.06 kN on each metre of frame.
- A2: snow slides off the 45 degree film: shape factor 0.4, on both slopes or half of it on one. Wind with doors and sides shut: inside pressure +0.2 or -0.3.
- A3: garden soil of 17 kN/m3 and 30 degrees friction, well tamped round the stubs; it carries 100 kN/m2 at 700 mm depth.
- A4: a deck screw 4.5 mm has a 3.0 mm core and steel of 600 N/mm2; birch plywood has 630 kg/m3 and 35 N/mm2 on edge. These are low values, not the makers'.
- A5: frost is not calculated. The stubs end above the depth of frost and can lift.
