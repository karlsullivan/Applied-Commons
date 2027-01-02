# Calculations: AC-BP-CF revision B

Written by `calc.py` from `design/parameters.json` (sha256 `a8e1ac9441eb`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the lid's middle rail does not break under full snow | 8.823 N/mm2 | 10.18 N/mm2 | 0.87 | yes |
| S2 | the middle rail sags little | 3.872 mm | 8.86 mm | 0.44 | yes |
| S3 | the sheet carries the snow between the rails | 1.4 kN/m2 | 1.873 kN/m2 | 0.75 | yes |
| S4 | the upper front board does not break when leaned on | 7.508 N/mm2 | 11.2 N/mm2 | 0.67 | yes |
| S5 | the screws of that board hold | 112.5 N | 523.4 N | 0.21 | yes |
| S6 | hinges and hooks hold the shut lid in a storm | 153.8 N | 200 N | 0.77 | yes |
| S7 | the screws between box and bars hold the box down | 114.4 N | 633.7 N | 0.18 | yes |
| S8 | the bars stay on the raised bed | 152.5 N | 747.7 N | 0.20 | yes |
| S9 | four stakes hold a box on open ground | 114.4 N | 157.4 N | 0.73 | yes |
| S10 | one hand opens the lid | 28.23 N | 60 N | 0.47 | yes |

Governing: S1 at 0.87.

## Basis of each check

- **S1:** 1.37 N/mm over 886 mm; a quarter more for the sheet running on over it. Size factor for a rail only 45 deep, k_h = (150/45)^0.2 = 1.27, EN 1995-1-1 3.2(3).
- **S2:** half as much again for creep; limit 1 in 100, own choice.
- **S3:** a maker's table gives 0.8 kN/m2 at 700 mm width; taken up with the square of the width to 458 mm.
- **S4:** 300 N outward at its middle, times 1.5, on one board.
- **S5:** two at each end, pulled out of the post.
- **S6:** two hinges and two hooks.
- **S7:** on the raised bed; two screws on each side.
- **S8:** six screws 4.5 x 75 into the edges of the bed's boards.
- **S9:** 600 mm in the soil; safety 1.4 on the grip.
- **S10:** at the front edge; limit is this pack's choice.

## Loads and method

- Snow on the ground 1.75 kN/m2; on the lid 1.40 kN/m2, not sliding.
- Wind peak pressure 392 N/m2, open country. Net upward pressure factor 1.1 over the whole lid.
- One box with its lid weighs about 24 kg, the lid 6 kg. A storm lifts at the lid with 615 N and at the box, its own weight taken off, with 457 N, factors included.

## Assumptions

- A1: snow lies on the lid in full: shape factor 0.8. Nothing slides off at this slope.
- A2: a shut lid is lifted by a net pressure factor of 1.1, inside pressure included, over its whole area. An open or propped lid is not calculated.
- A3: battens and boards are as strong as C16; they are not graded. A deck screw 4.5 mm has a 3.0 mm core, steel of 600 N/mm2 and holds 8 N/mm2 on its thread. These are low values, not the maker's.
- A4: a hinge and a hook each hold 200 N. Not taken from a maker: test T4 pulls them.
- A5: moist garden soil of 17 kN/m3 grips a stake with 0.4 of its own pressure. Loose or dry soil grips less: test T5 pulls the stakes.
