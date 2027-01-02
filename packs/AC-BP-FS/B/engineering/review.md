# Review record: AC-BP-FS

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the direction of cut, in words and in the drawing;
   - the moment when the sled is moved with the motor running and the cutter raised;
   - whether the cutter can reach steel in any setting;
   - reach and base of common routers against the sizes drawn;
   - whether the flatness claimed follows from the sags and the way the rails are trued;
   - whether the steps can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3454, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| part numbers differ between design/parts.csv and the cut list | major | the model's list now counts M01 on; README says which is which. The cut list gives the wedge blank, 30 wide, and the finished wedge, 19 to 11 |
| the motor runs on while one hand leaves the grips | major | right. Motor off and standing before the pin is touched, every time. A pass then takes about 41 minutes instead of 23 |
| C11, C13 and C14 compare constants | minor | C13 and C14 now read the pin, rail and screws from the parameters. C11 always did: it holds for a pitch of 40 and an offset of 30 only, and fails if either changes |
| accalc and results.json are missing | note | it is in the pack and always was; the review request left it out to save room. The request now says so |
| plywood values are assumptions | note | still so: A1, with S3 and S8 resting on it |

## Reviews

None yet.
