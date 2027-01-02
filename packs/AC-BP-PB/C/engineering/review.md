# Review record

**Status: revision C is a draft, not yet reviewed.** It is revision B with one correction to its own checks (below); B was independently reviewed (pack review 12 (job 1942), approve) and released by the maintainer on 2026-12-18. A review of C covers the changed files.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. It should cover:
   - the duty and service class (design-basis.md), in particular the distributed load and whether service class 3 is right;
   - the calculations and whether they match the drawn geometry: the corner joints (side leg, end leg, upper rail), the braced side and end frames, and the screw set-out against EN 1995-1-1 Table 8.2;
   - the screw set-out (results.md) against the predrilled column of EN 1995-1-1 Table 8.2;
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

## Changes from revision B

Only `tools/check.py` and `tools/test_pack.py` differ (independent audit 2026-12-28): a build-ready claim or a granted maturity now needs the latest review recorded below to recommend approve, and the tests check that a review recommending revise or reject earns neither. Revision B's own test of a claim without a review failed on the released pack, because the test left B's approving review in place; it now removes it first. The design, drawings, calculations, parts and prices are B's; the derived files are rebuilt for the letter C.

## Reviews of revision B (the same design)

### Review 1: AC pack-review job 1482 (2026-12-14)

| Field | Value |
|---|---|
| Reviewer identity and type | Applied Commons research worker (AI), independent of the generating run |
| Scope | the review request's 25 text files and check report (tools/build.py and tools/check.py were not in the request) |
| Revision and manifest sha256 | A, before review round 2; b23d95ca… |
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


### Review 2: AC pack-review job 1729 (2026-12-15)

| Field | Value |
|---|---|
| Reviewer identity and type | Applied Commons research worker (AI), independent of the generating run |
| Scope | the review request's 25 text files, the drawings' dimension metadata and check report (tools/build.py and tools/check.py were not in the request) |
| Revision and manifest sha256 | A, after review round 2; d1c13ab2… |
| Date | 2026-12-15 |
| Findings and exceptions | 1 major, 3 minor, 1 note. Every calculation, the Table 8.2 set-out, the stock plan, the screw count and the cost arithmetic reproduced; the f_v,k values (EN 338:2016) were confirmed. |
| Blockers | none |
| Recommendation | revise (documentation only; no engineering change) |

Response (revision B, CHANGELOG):

| Finding | Severity | This revision |
|---|---|---|
| Three tray layout strings impossible as written: the counts need the tray turned | major | Each layout now says which side runs along the bench, from the same arithmetic as the count (design-basis, README, PB-001). |
| Risk assessment says about 55 kg; everywhere else 58.1 kg | minor | Row 9 says about 58 kg. |
| Priced timber is ungraded; ehituskaup24.ee lists treated C24 | minor | procurement.md states that the buyer must source graded timber and that the cost total covers ungraded timber only; the ehituskaup24.ee listing is recorded as unconfirmed. No graded source was confirmed. |
| Timber VAT not stated, screws incl. 24% | minor | The timber page and sales terms were re-read on 2026-12-17: neither states VAT. prices.csv and procurement.md say so and give the difference (about 31 EUR). |
| tools/build.py and tools/check.py not in the review request | note | tools/review_request.py now sends tools/check.py and the copied calculation library. tools/build.py (91,000 characters) would take the request past its 160,000-character limit; it is in the pack. |

### Review 3: AC pack-review job 1942 (2026-12-17)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 1942), AI; not the generating run |
| Scope | 13 checks run. Not checked: The 28 manifest files absent from the review input (tools/build.py, accalc/method.py, accalc/report.py, accalc/wind.py, the SVG drawings, pack.html, the STL and other binary/derived files). I verified their effects indirectly through the bundled accalc library, the geometry reconstruction, and the 25/25 deterministic check report, but could not read them directly.; The Estonian national annex to EN 1995-1-1 (gamma_M and k_cr), which the pack states it has not read; covered by the stricter national-annex sensitivity run rather than verified against the annex itself.; Physical buildability, actual tray dimensions, actual timber grade stamp and the treated-timber supplier listing: these are field/commercial facts outside the review input, which sources.md and procurement.md flag as buyer-verified. |
| Revision and manifest sha256 | B, this revision; 0393594b6af7d7cea7f5299ed02b3436b187f8f5682b0b3b67f6e048fab4114c |
| Date | 2026-12-17 |
| Findings and exceptions | 5 findings, below |
| Blockers | none |
| Recommendation (approve, revise, reject) | approve |

Summary: The engineering is sound and independently verified. All 30 calculations reproduce with reconstructed geometry; the screw set-out, material values and Eurocode clauses match the cited standards; the twin-leg corner joint (JOINT-VERT, 4 screws into the side leg + 1 into the end leg, 397.6 N/screw on a 488.7 N capacity) is modelled as drawn; the braced side and end frames are buildable with the brace marked from the assembled frame; the duty (100 kg/m2 wet trays, 100 kg point) and the empty-bench push limits (145 N across, 363 N along, = tipping force / 1.5) are consistent; the BOM/cut-list/stock-plan/instructions agree; the cost and status claims are honest; and no dimension requires guessing. All prior review findings are resolved. The only limitations are review-input scope (28 derived/binary files excluded by design) and the unstated Estonian national annex, which the pack already covers with a stricter sensitivity run. No blocker or major issue.

| Area | Severity | Finding |
|---|---|---|
| completeness | note | The review input (ac-input-1942.json) contains 31 of the 57 manifest files. Absent are tools/build.py (91k chars, exceeds the 160k review-input limit per review.md line 74), the accalc library modules method.py/report.py/wind.py, the SVG drawings, pack.html and the STL. calc.py therefore cannot run standalone from the review input without stubs. |
| sources | note | Tray outer sizes (375x230, 230x170, 530x310, 600x400 mm) are taken from retail listings, which sources.md classifies as 'search extracts' (guidance/retail pages that refused automated fetching), not verified datasheets. The tray-fit counts (14/30/6/4) and the 26.8 mm slat gap depend on these. |
| safety | note | The likelihood/severity ratings are explicitly a drafting judgement that the pack asks the independent reviewer to check, not a measured or standardised rating. |
| calculations | note | gamma_M and k_cr are nationally determined (EN 1995-1-1 2.4.1 and 6.1.7(2)); the Estonian national annex has not been read, so the main run uses the recommended values (gamma_M 1.3, k_cr 0.67). |
| economics | note | The priced timber line is ungraded spruce that does not meet the pack's C18-or-better specification, and two lines (end-grain preservative, paving slabs) have unknown prices. The 190.14 EUR total covers the priced lines only. |

Recorded 2026-12-18 from AC pack review 12; the full findings, with suggestions and sources, are in the AC database (pack_reviews). The maintainer accepts or rejects the review and grants package maturity.

## Reviews

None yet.
