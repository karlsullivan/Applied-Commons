# Review record: AC-BP-RC

**Revision C has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the temperature calculation and its assumptions T1 to T4, and whether the margin over frost is enough;
   - soil pressure, lids, beam (S1 to S6);
   - ground water and test T1;
   - a child in the store, a person on a lid, lifting;
   - the storage advice against its sources;
   - whether the steps can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3452, 2026-12-29: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| the calculation library, thermal.py and thermal.json are not among the files sent | major | they are in the pack and always were; the review request left them out. It now lists what is not attached and carries the result of running the calculations again |
| T4 loads a lid with 100 kg; the design load is 1200 N | major | 125 kg, 1226 N |
| T1 does not look at the trial hole after a rainstorm | minor | it does now |
| the 4 mm gap between the lids is in no construction step | minor | step 8, with a check of 2 to 6 mm |
| the stock plan's saw cuts are not explained | minor | said in materials/procurement.md |
| k_mod and gamma_M not checked against the standard; C16 is an assumption | note | still so: manifest.json, limitations, and assumption A3 |

## How this revision answers revision B's review

Pack review job 3495, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision C |
|---|---|---|
| the answer calls 125 kg the design load; the design load is 1200 N | major | right about the words. The design load stays 1200 N; test T4 puts 1226 N on, a little more, so that the test covers it. design-basis.md says so |
| T1 does not ask how high the water stood | minor | it does now, against a hole 0.85 m deep |
| the 5 mm limit in T4 is sound | note | no change |
| k_mod and gamma_M were checked by the reviewer | note | noted in sources/sources.md |

## Reviews

None yet.
