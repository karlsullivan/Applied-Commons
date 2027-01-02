# Calculations: AC-BP-SD revision A

Written by `calc.py` from `design/parameters.json` (sha256 `3e9fa0c8c09a`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the drill's weight keeps the opener down at its deepest | 2.31e+04 Nmm | 2.43e+04 Nmm | 0.95 | yes |
| S2 | the press discs turn the roller | 450 Nmm | 713 Nmm | 0.63 | yes |
| S3 | radish falls as thin as wanted | 25 mm | 28.8 mm | 0.87 | yes |
| S4 | peas and beets fall as thin as wanted | 51 mm | 57.6 mm | 0.89 | yes |
| S5 | beans fall no farther apart than wanted | 105 mm | 152 mm | 0.69 | yes |
| S6 | a person can push hoe and drill at the deepest setting | 163 N | 245 N | 0.67 | yes |
| S7 | the opener does not bend against a stone | 202 N/mm2 | 235 N/mm2 | 0.86 | yes |
| S8 | the axle does not bend when the drill is dropped | 2.27e+04 Nmm | 6e+04 Nmm | 0.38 | yes |
| S9 | the bearings carry that | 450 N | 3e+03 N | 0.15 | yes |
| S10 | the stop rod carries the lifted drill | 2.82 N/mm2 | 31.8 N/mm2 | 0.09 | yes |

Governing: S1 at 0.95.

## Basis of each check

- **S1:** the soil pushes the opener back with 85 N, 182 mm below the pivot; empty hopper.
- **S2:** 18 N left on the discs at the deepest setting, 29 N at the middle one.
- **S3:** one pocket every 26 mm of row; a tenth nearer is allowed.
- **S4:** one pocket every 52 mm.
- **S5:** one pocket every 105 mm; wanted 76 to 152.
- **S6:** 109 N; 81 N at the middle setting.
- **S7:** 250 N, 58 mm below the stem that backs it.
- **S8:** 600 N on two discs, 50.5 mm from disc to bearing.
- **S9:** half on each.
- **S10:** 203 N in each side plate, doubled for the swing.

## Weights and measures

- Drill 7.3 kg, with the hoe 16.6 kg. 29 N on the press discs at the middle setting, hopper empty.
- Hopper 0.67 litres. Ten turns of the discs are 6.28 m of row.

## Assumptions

- A1: a blunt upright bar meets twice the soil resistance of the hoe's flat blade: 0.057 N/mm2 on its face. The chain drags with 5 N. Raked, crumbly soil.
- A2: a press disc grips raked soil with 0.4 of its load.
- A3: brush, seed and bearings together hold the roller back with 10 N at its rim.
- A4: the discs roll without slipping. Real drills slip a little: test T3 counts it.
- A5: the loads of 250 and 600 N are chosen, not measured.
