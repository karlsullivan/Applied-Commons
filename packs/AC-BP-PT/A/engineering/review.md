# Review record: AC-BP-PT

**Revision A has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - snow: the factor 0.4 for film at 45 degrees, boards under the film, freezing, snow at the sides (A2);
   - the eave joint: screws, plywood, stiffness (S3, S4, A4), with 5 % in hand;
   - wind: pressure factors, open doors, uplift of film and stubs (S8, S11, S12);
   - the stub in the soil, sideways and upwards (S8, S10, A3), and frost (A5);
   - the frame solver in `calc.py`;
   - whether the instructions can be followed with the tools listed.
3. The maintainer's decision. The writer may not grant it.

## Reviews

None yet.
