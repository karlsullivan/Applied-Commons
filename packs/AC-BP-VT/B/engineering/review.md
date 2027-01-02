# Review record: AC-BP-VT

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the movement: masses, acceleration in the middle and at the ends, the table on its rubber mounts;
   - natural frequencies of table, sides and mould base against the motor's 50 turns a second;
   - motor rods in plywood ribs: preload, loosening, fatigue at the notches;
   - the clamps: can a rod or beam come out while it runs;
   - pressure on the walls and wedges of AC-BP-PM;
   - electrical safety: bought lead with PRCD-S, wet place, chafing cable;
   - noise, shaking of the hands, lifting.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3501, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| S3 passes by 8 %, and the rubber's stiffness is known to a third | major | right. T3 now measures it before the first run: 100 kg must press the mounts in by 1.8 mm or more, or the table is not run. S3 is said to hold only then |
| the least load is an operating rule, not a design limit | minor | design-basis.md states it: half full, 67 kg moving. T3 is run at that load |
| 1000 x 620 or 1036 x 638 | minor | the top is 1000 x 620, panels of the stand make the rest. README and step 8 say which; all positions count from the top |
| nothing is said about the socket's own protection | minor | the guide asks for earth, breaker and 30 mA switch in the circuit |
| a turn of the nut is not a torque; 20 to 25 Nm | note | the turn stays. The rod is M10, not M12, and 1500 N needs only about 3 Nm; a lock nut's own friction is as large, so a torque wrench would show the nut, not the pull. 20 Nm would overload the clamp beam (S15) |
| the mounts' figure is for a load at rest | note | said in S5; T11 looks for rubber parting from steel |
| S7 with the motor's weight in the middle still passes | note | no change |
| the standards were not opened | note | still so |

## Reviews

None yet.
