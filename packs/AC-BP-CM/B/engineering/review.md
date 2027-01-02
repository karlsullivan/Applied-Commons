# Review record: AC-BP-CM

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

This pack is safety-critical. Its release is the maintainer's decision alone.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it, and one by a person who mills with a chainsaw. They should cover:
   - which way the saw lies and moves, in words and in the drawings;
   - how the bar is held, and whether nuts can loosen;
   - the open chain between saw and log and behind the cut;
   - starting the saw and lifting the mill;
   - the first cut under end blocks and screws;
   - turning the log, and the last cuts near the bearers;
   - whether common saws of 60 cc fit the sizes drawn.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3457, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| accalc and tools/model.py are missing | major | it is in the pack and always was; the review request left it out to save room. The request now says so |
| C15 uses a fixed radius of 100 | minor | it reads `log_small` now |
| S8 stands at 0.964 | note | no change, as advised |
| the ladder's width is a constant in C18; no advice for thin logs | note | `ladder_w` is a parameter and C18 reads it. The guide now says how to lay a log under 350 |
| turning direction, quantities and prices agree | note | no change |

## Reviews

None yet.
