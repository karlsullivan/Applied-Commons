# Review record: AC-BP-CS

**Revision C has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the stroke: whether the cut is finished, where the blade comes out, what happens if the travel stop slips;
   - the exchange of the saw's guard for the sled's cover, exit block and stop (design-basis.md, Saw guard);
   - hand positions, the length stop and loose pieces;
   - the load paths: hold-down to bracket, fence, foot and base; assumptions A3 to A7;
   - whether the instructions can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision B's review

Pack review job 3440, 2026-12-29: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision C |
|---|---|---|
| part numbers differ between design/parts.csv, the cut list and the BOM | minor | one set, the model's, in all of them and in the stock plan |
| the calculation library was not among the files sent | note | it is in the pack; the request now lists what is not attached and carries the result of running the calculations again |
| S19: the sled's centre stands about 22 mm behind the table's edge when drawn back | note | no change, as advised: R8 and the guide's rules stay |

## Reviews

### Revision A

Superseded. Its review (job 3330) had not returned a result when revision B was written. The faults that led to revision B were found by Claude while preparing A's parts list; they are listed in `CHANGELOG.md`.

### Revision C

None yet.
