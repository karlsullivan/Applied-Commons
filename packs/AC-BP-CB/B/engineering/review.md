# Review record: AC-BP-CB

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the heap's push and assumption A1; ungraded boards taken as C16 (A2);
   - the wall screws nearer to ends and edges than EN 1995-1-1 asks (S9 to S11);
   - the hygiene advice: manure, salads, spores, what must not go in;
   - whether a full bay can be turned with the top rail in place;
   - whether the instructions can be followed with the tools listed.
3. The maintainer's decision. The capability and technology are safety-critical. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3445, 2026-12-29: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| check C4 compares the length with a constant equal to it | major | C4 now compares the walls as placed with the heap's height; the board length is part of C3 |
| the 349 EUR composter could not be found | note | both named and linked: CompoThermo 900 l and Biolan 900 l, read again on 2026-12-30 |
| screws near the boards' ends: keep T4 and keep it disclosed | note | both kept |

## Reviews

None yet.
