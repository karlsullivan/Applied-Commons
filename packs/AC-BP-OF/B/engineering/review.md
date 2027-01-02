# Review record

**Status: draft, not reviewed.** Revision B corrects released revision A's prices, assembly instructions and saw compatibility checks (CHANGELOG.md); revision A stays released. Revision A's reviews (jobs 3328 and 3439) are in revision A's review record. Written by Claude.

## Required before release (Rev 2, section 8)

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** carried out by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. The review should cover:
   - adequacy of the duty and the assumptions (design-basis.md), the height drop and the take-off reach;
   - correctness of the calculations and that they relate to the drawn geometry (calc.py, results), above all the point load beside a gap, the middle rail and the split-top racking (RACK-SPLIT, RACK-TOP-SCREWS);
   - the feet: rating, stud bending and the T-nut in the legs' end grain;
   - buildability: steps, tolerances, tools and the joint patterns (instructions, OF-003), setting the height and aligning the gaps at the saw;
   - the stability check against EN 527-2:2016 and the push limits in the operating guide;
   - completeness against Rev 2, sections 6 and 10, and any missing or unclear dimension;
   - the honesty of the cost and status claims.
3. **Human decision:** the maintainer accepts or rejects the review and grants package maturity. The generating run may not grant it.

## Record format

| Field | Value |
|---|---|
| Reviewer identity and type | |
| Scope | |
| Revision and manifest sha256 | |
| Date | |
| Findings and exceptions | |
| Blockers | |
| Recommendation (approve, revise, reject) | |

## Reviews

None yet.
