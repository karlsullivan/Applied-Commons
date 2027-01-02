# Review record: AC-BP-PT

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - snow: the factor 0.4 for film at 45 degrees, boards under the film, freezing, snow at the sides (A2);
   - the eave joint: screws, plywood, stiffness (S3, S4, A4), with 5 % in hand;
   - wind: pressure factors, open doors, uplift of film and stubs (S8, S11, S12);
   - the stub in the soil, sideways and upwards (S8, S10, A3), and frost (A5);
   - the frame solver in `calc.py`;
   - whether the instructions can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3447, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| the eave screws stand at 0.95, and at 1.31 if the snow does not slide; only a sweeping rule holds that | major | right. A third row of screws: 0.64 and 0.88. Snow that sticks is now a check, not a remark (S17 to S19) |
| the stick-snow factor differs between calc.py (1.2) and design-basis.md (1.40) | major | the same load in two steps: 0.8 x 1.75 = 1.40 kN/m2, then the load factor 1.5. S17 shows both |
| part numbers differ between design/parts.csv and the cut list | major | the model's list now counts M01 on; README says which is which |
| accalc and results.json are missing | major | it is in the pack and always was; the review request left it out to save room. The request now says so |
| the joint's moment is rounded too far | minor | three decimals |
| the standards were not opened | minor | still so: manifest.json, limitations |
| stubs of class H3 in soil | minor | unchanged and disclosed (R9): the order asks for use class 4, T8 looks twice a year, a stub is changed without touching the frame |
| no physical tests; three items without a price | note | still so |

## Reviews

None yet.
