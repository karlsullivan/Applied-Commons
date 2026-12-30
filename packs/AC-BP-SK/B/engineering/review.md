# Review record: AC-BP-SK

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the drying calculation and its assumptions D1 to D5, and whether the stated times are fair to the reader;
   - overheating when empty or with the fans stopped;
   - a person shut in; whether the cords on the hooks are enough;
   - wind and anchors (S8, S9), snow (S1 to S4);
   - fans run straight from the panel: voltage, start in weak sun;
   - whether the steps can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3453, 2026-12-29: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| cut list row S2b gives the back side lining's top edge as 1236 to 1651 mm, 35 too high | major | 1201 to 1616, as the model has it; the stock plan follows |
| C11 compares constants with the pitch they came from | note | C11 now measures how far each roof sheet bears on the rafter under its joint, from the parts as placed |
| overheating is held off by rules alone; T5 does not try stopped fans | note | T5 also measures it with the fans stopped; R2 says why rules are accepted now and what result would end that |
| the cord inside is not said to be easy to find | note | a white or bright cord beside the doors' meeting edge; T3 finds it with eyes shut |

## Reviews

None yet.
