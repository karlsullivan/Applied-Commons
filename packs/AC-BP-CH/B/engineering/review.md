# Review record

**Status: this revision has not been reviewed.** Revision A had one independent AI review (job 1489, revise); what this revision does for each finding is below. It must not be released as build-ready until the record below is complete.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. This item houses animals and is anchored against wind: the review must be by a competent reviewer; an AI review alone is not enough to release it. It should cover:
   - the duty and assumptions (design-basis.md);
   - the calculations and whether they match the drawn geometry, in particular the wind load paths, the end-wall racking model and the anchoring;
   - the snow and wind values against the Estonian national annexes, and the cpe values used (results.md);
   - buildability: the order of assembly, access for every screw and bolt, and the roll-away nest geometry;
   - stability, the anchor force and the proof load (1.25 times the design tension); towing forces;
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

### Review 1: AC pack-review job 1489 (2026-12-13)

| Field | Value |
|---|---|
| Reviewer identity and type | Applied Commons research worker (AI), independent of the generating run |
| Scope | the review request's text files and check report |
| Revision and manifest sha256 | A; 54b52b25… |
| Date | 2026-12-13 |
| Findings and exceptions | 2 major, 5 notes |
| Blockers | none |
| Recommendation | revise |

Response (revision B, CHANGELOG):

| Finding | Severity | This revision |
|---|---|---|
| Reg. (EU) 2020/464 is cited for hen welfare values; the reviewer says it covers organic conversion documents only and the values come from Directive 1999/74/EC | major | Not accepted as stated. Annex I Part IV point 3 of 2020/464 gives the values used (6 hens per m2 of usable area, 18 cm of perch, 7 hens per nest, 4 m2 outdoors) and Art. 15(1) the pop-hole length and the ramp; the directive gives 9 per m2 and 15 cm. Texts read on legislation.gov.uk, 2026-12-17. Accepted in part: the citations are now exact, and the design basis says both texts are used as guidance, the flock is not certified and the directive does not apply below 350 hens (Art. 1(2)). |
| No physical test evidence | major | A draft has none; the README, manifest blockers and acceptance tests say so. The instructions now hold the hens out until T1 to T8 pass and are recorded. |
| The 25 checks are design checks, not commissioning | note | results.md says the checks predict and do not prove, and the README that no physical test has been run; unchanged. |
| cpe values per zone not listed | note | results.md lists every c_pe and c_pi used, by surface and zone, with the table it comes from. |
| Load combination factors not stated | note | The design basis has a combination table; anchor, strap, tow-plate and nest forces are design values, the wind cases in results.md characteristic. |
| Anchor depth by soil type not given | note | Not adopted: no table of depths would be reliable for an unknown soil. Each anchor is proof-loaded when set, now to 1.25 times the design tension; an anchor that does not hold is set deeper, replaced by a longer one or paired (procurement.md, T5). |
| No redundancy if one anchor fails | note | Not designed for: with one windward anchor lost, the other takes twice the tension (10.7 kN against 8 kN). Stated in the design basis, the risk assessment and the operating guide, with checks at every move and after storms. The reviewer's figures (8.5 and 8.3 kN) do not follow from the pack's calculation. |
