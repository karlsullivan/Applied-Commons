# Review record

**Status: no independent review of revision C yet.** It was written by Claude in a maintainer's Claude Code session on 2026-12-30, to answer the review of revision B. The pack's own checks are not a review.

## Required before release

1. `tools/model.py`, `engineering/calculations/calc.py` and `packs/check_packs.py` pass on the exact revision.
2. An independent review by something other than the run that wrote it, covering above all:
   - the load path through the bevel and the wall cleat's screws (design-basis.md, Load path; W1 to W4, R1 to R3);
   - the values taken from the screw's assessment, and its later issue (sources/sources.md);
   - the glued carcass joints and assumption A6;
   - whether the instructions make a wrong wall or a missed stud hard to overlook.
3. The maintainer's decision. The fixing is safety-critical, and the generating run may not grant maturity.

## Record format

| Field | Value |
|---|---|
| Reviewer identity and type | |
| Revision and manifest sha256 | |
| Date | |
| Findings and exceptions | |
| Blockers | |
| Recommendation (approve, revise, reject) | |

## How this revision answers revision B's review

Pack review job 3345, 2026-12-29: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision C |
|---|---|---|
| K5 and K4 leave out the shelf's own weight; with it the sag is 1.06 of its limit | major | the weight is in K4, K5 and K6; the face grain of the shelf and bottom runs along their length, stated in the cut list, stock plan, procurement and step 1; shear and the service class 2 creep factor are counted too: K5 is at 0.90 |
| no check covers the lower batten | note | L1 (bending, 0.56) and L2 (bearing on a stud, 0.13); its screw carries only its own weight |

## Reviews

None yet.
