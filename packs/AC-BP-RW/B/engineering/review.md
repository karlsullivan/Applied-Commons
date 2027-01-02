# Review record: AC-BP-RW

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the dry block stand under more than a tonne, in wind and on soft ground, and the straps (S1 to S6);
   - drilled holes and sleeves: flow, evenness, blocking (S9, A6);
   - the first flush, the overflow and the roofs ruled out;
   - the advice on food, drinking and spray;
   - whether the instructions can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3446, 2026-12-29: approve, with notes. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| S5 and S6 count on the straps but no check says what tension they need | note | S12 and S13: 301 N in each leg is needed, 500 N is set, and the strap's rating covers it |
| 'tighten by hand' gives no target | note | a pull test with a luggage scale: 5 kg at the middle of a leg moves it 15 mm or less. T8 and the maintenance table repeat it |
| the Eurocodes were not opened | note | still so: manifest.json, limitations |
| S8 passes at 0.98 | note | no change; the flush pipe's length is fixed in the cut list |
| A1 to A6 are assumptions | note | still so; T6 measures the flow |

## Reviews

None yet.
