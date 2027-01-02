# Calculations: AC-BP-CB revision A

Written by `calc.py` from `design/parameters.json` (sha256 `3880b3779a1a`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the lowest front board does not break | 5.806 N/mm2 | 8.8 N/mm2 | 0.66 | yes |
| S2 | the same board holds when 3 mm of it has gone soft | 7.784 N/mm2 | 8.8 N/mm2 | 0.88 | yes |
| S3 | the lowest wall board does not break between front stop and back batten | 6.432 N/mm2 | 8.8 N/mm2 | 0.73 | yes |
| S4 | the end walls' boards stay on their battens | 164.7 N | 270.8 N | 0.61 | yes |
| S5 | the back boards stay on their battens | 165.7 N | 270.8 N | 0.61 | yes |
| S6 | the end wall's front stop does not break | 6.767 N/mm2 | 8.612 N/mm2 | 0.79 | yes |
| S7 | the bottom rail ties the walls together | 288.1 N | 339.9 N | 0.85 | yes |
| S8 | the top rail ties the walls together | 179.5 N | 339.9 N | 0.53 | yes |
| S9 | the front stops and back battens stay on the walls | 165.7 N | 339.9 N | 0.49 | yes |
| S10 | the batten does not split along those screws | 331.4 N | 1173 N | 0.28 | yes |
| S11 | the end of the wall board does not shear out | 165.7 N | 997.8 N | 0.17 | yes |

Governing: S2 at 0.88.

## Basis of each check

- **S1:** 0.70 N/mm over 898 mm.
- **S2:** 19 mm of sound timber left; at this depth the board is changed (maintenance.md).
- **S3:** 945 mm; the rear stop is not counted; the back boards span less (906 mm).
- **S4:** two screws at each batten; the heap pushes the board off, the screw's head holds it.
- **S5:** two screws at each batten.
- **S6:** half the wall's push on one 45 x 45, held at 94 and 930 mm; the rear stop is not counted.
- **S7:** 864 N at the foot of the stop on three screws; 803 N each (characteristic), mode d.
- **S8:** 359 N at the top of the stop on two screws.
- **S9:** front boards push forward, back boards backward; two screws in each wall board.
- **S10:** EN 1995-1-1 8.1.4: loaded edge 20 mm from the screws, 33 mm of screw in the batten.
- **S11:** two planes 25 mm long and 22 mm thick; screws 25 mm from the end.

## Results used elsewhere

- One bay holds 0.79 m3, about 560 kg at 700 kg/m3. At a third of its volume that is 0.26 m3 of finished compost.
- Timber about 108 kg.
- An empty set without stakes tips backward at a gust of roughly 21 m/s (force factor 1.3 on the whole side, no safety factor).

## Assumptions

- A1: a moist heap weighs 7 kN/m3 over its whole height and presses sideways with half its weight. Fresh material is lighter; finished compost is heavier but fills a third of the bay.
- A2: boards and battens are as strong as C16. They are not strength graded: test T1 sorts them.
- A3: a deck screw 4.5 mm has a 3.0 mm core, steel of 600 N/mm2, a head 8 mm across and f_head,k 10 N/mm2. These are low values, not the maker's.
- A4: the stakes are not calculated. The gust that tips an unstaked empty set is a rough figure.
