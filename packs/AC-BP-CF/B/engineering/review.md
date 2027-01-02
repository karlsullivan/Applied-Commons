# Review record: AC-BP-CF

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the lid under snow: rails, sheet, the step beyond the maker's table (S1 to S3);
   - wind on the lid and the box, hinges, hooks, bars and stakes (S6 to S9, A2, A4, A5);
   - the open lid: prop, cord, gusts;
   - the fit on the raised bed AC-BP-RB;
   - whether the steps can be followed with the tools listed, the wedges above all;
   - the growing advice against its sources.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3448, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| k_h = 1.27 is the system factor of 6.3.2 under a wrong name; without it S1 fails | major | not so. It is the size factor of EN 1995-1-1 3.2(3), (150/h)^0.2 with at most 1.3, for solid timber of 700 kg/m3 or less and depths under 150 mm; the rail is 45 deep. No system factor is used. S1 now names the clause |
| part numbers differ between design/parts.csv and the cut list | minor | the model's list now counts M01 on; README says which is which |
| 38 screws 4.5 x 75 are too few; about 50 | minor | 38 is right: 16 in each lid frame and 6 in all three bars together, 2 in each. Step 8 and the BOM say so now |
| where snow and wind come from | note | sources/sources.md, S5: 1.25 to 1.75 kN/m2 and 21 m/s, the highest taken. The national annexes were not read |

## Reviews

None yet.
