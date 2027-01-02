# Review record: AC-BP-RB

**Revision C has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the soil's push, waterlogged and in frost, and assumptions A1 and A5;
   - ungraded deck boards and deck screws carrying it (A2, A4);
   - timber treated for use above ground behind a membrane, and the untreated or unconfirmed posts;
   - whether the instructions can be followed with the tools listed, and a board changed as described.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3444, 2026-12-29: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| k_h may be used only at 700 kg/m3 or more | major | not so: EN 1995-1-1 3.2(3) gives k_h for solid timber of 700 kg/m3 **or less** (sources/sources.md, S10). k_h stays at 1.3 |
| accalc is missing from the pack | major | it is in the pack, `engineering/calculations/accalc/`; the bundle sent to the reviewer leaves it out to save room |
| the load duration of soil and surcharge is not justified; k_mod sources mislabelled | major | right. k_mod follows the shortest load in each combination; soil alone is now checked as a permanent load at 0.50 (S11 to S13, highest 0.67). Sources relabelled |
| C16 is assumed for ungraded boards | major | right. Test T1 now loads every board with 102 kg over 1045 mm, as hard as the calculation counts on (S14) |
| the washer check borrows the bending case's duration | minor | S12 checks it for soil alone at 0.50 |
| the Utah page does not hold the dimensions | minor | it does, read again on 2026-12-30: "at least 6 to 12 inches high", "3 to 4 feet wide", "6 to 12 inches deep", "no bottom" under 12 inches, "a plastic barrier" |
| how to change a board with rod and soil in place | note | operation/maintenance.md says what the rod does and how deep to dig |

## How this revision answers revision B's review

Pack review job 3507, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision C |
|---|---|---|
| the washer's bearing has a hidden factor of 3 | major | the factor is the standard's: EN 1995-1-1 8.5.2(2) gives 3.0 f_c,90,k on the contact area under a washer, because the wood around it helps. It is in accalc/fasteners.py, which the request left out. S4, S12 and sources/sources.md now name the clause |
| A3 quotes a standard that was not opened | minor | right. It is called our own assumption now |

## Reviews

None yet.
