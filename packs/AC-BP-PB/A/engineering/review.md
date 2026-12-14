# Review record

**Status: one independent review (job 1482, revise); the round 2 changes have not been reviewed.** It must not be released as build-ready until the record below is complete.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. It should cover:
   - the duty and service class (design-basis.md), in particular the distributed load and whether service class 3 is right;
   - the calculations and whether they match the drawn geometry: the corner joints (side leg, end leg, upper rail), the braced side and end frames, and the screw set-out against EN 1995-1-1 Table 8.2;
   - the screw set-out (results.md): the loaded-end and loaded-edge distances that fall short of EN 1995-1-1 Table 8.2;
   - materials for wet service: treatment, the C18 grading of treated timber, stainless screws;
   - buildability: the order of assembly, access for every screw (the tie screws behind the brace), the brace marked from the frame;
   - tipping and the push limits in the operating guide;
   - any missing or unclear dimension, and the honesty of the cost and status claims.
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

### Review 1: AC pack-review job 1482 (2026-12-14)

| Field | Value |
|---|---|
| Reviewer identity and type | Applied Commons research worker (AI), independent of the generating run |
| Scope | the review request's 25 text files and check report (tools/build.py and tools/check.py were not in the request) |
| Revision | A, before review round 2 |
| Date | 2026-12-14 |
| Findings and exceptions | 1 blocker, 2 major, 3 minor, 5 notes |
| Blockers | shear strength values (not accepted, see below) |
| Recommendation | revise |

Response (round 2, CHANGELOG):
- Blocker, f_v,k: not accepted. The reviewer's 2.0 (C18) and 2.6 (C24) N/mm2 come from a 2006 handbook. EN 338:2016 Table 1, as reproduced in Swedish Wood, Design of timber structures vol. 2 (2022), Table 3.3, gives 3.4 and 4.0, used with k_cr = 0.67. The national-annex run in results.md covers a stricter national choice. The reviewer's other values (k_mod 0.55, long-term) do not apply: the distributed load is medium-term (weeks) and the point load short-term.
- Major, C24 in the BOM notes: fixed.
- Major, calc.py needs tools/build.py: tools/build.py and tools/check.py are in the pack; the review request leaves them out for length. `python3 engineering/calculations/calc.py` runs from the pack.
- Minor, 20 mm per board in the stock plan: the 2 x 10 mm end trim, now a column.
- Minor, 12.5 mm: the closest approach of two screw axes driven from different faces, now labelled; it is not a set-out spacing.
- Minor, priced timber not graded: stated in procurement.md and the README.
- Note, predrilled column: stated in results.md.

