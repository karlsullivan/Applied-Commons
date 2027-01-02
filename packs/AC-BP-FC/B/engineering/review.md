# Review record: AC-BP-FC

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - drum, teeth, gap and direction of turning: does it catch and break halved apples;
   - shaft, pins, sleeves and bearings;
   - hands: hopper, pusher, skirt, no motor;
   - whether a builder can follow the drum, the shaft and the order of the box.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3520, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| README gives 690 x 540 x 1000; the model is 690 x 561 x 1268 | major | right. README and manifest give both heights: rim 1000, pusher in place 1268 |
| dimensions-and-notes.json is not in the manifest | major | it is not a file of the pack: the review request made it from the drawings. It now travels in a folder named `review-only/` |
| S3 leaves out bending at the drum's pin | minor | right. S3 counts it: grip and jam together |
| T6 is 18 of 20 in one file, 9 of 10 in another | minor | 18 of 20 in all |

## Reviews

None yet.
