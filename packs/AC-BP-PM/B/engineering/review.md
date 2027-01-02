# Review record: AC-BP-PM

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the slab: load of 1500 N, corner formula, strength asked of the concrete;
   - the mix: volumes turned into weights, water to cement 0.50, damp sand, frost;
   - whether the mould opens as described, without force on day-old concrete;
   - whether four moulds come out of one sheet;
   - the test bar: load, span, safety;
   - cement burns, dust, lifting.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3500, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| the slabs cannot slide: the inner cross walls stand between them | major | they slide outwards, away from those walls: the bar to one end, a slab to the other. The step said it too briefly; it now gives the order, and the inner walls are lifted away before the second slab. C9 says the same |
| 24 wedges do not come out of the blocks | minor | they do: 12 blocks of 160, each sawn through its 45 mm thickness into two (C7). The cut list shows the sum |
| the bucket test is not in S2 | minor | right. Taken out of S2; no source is claimed for it |
| concrete values and payback are right | note | no change |

## Reviews

None yet.
