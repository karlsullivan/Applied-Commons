# Review record

**Status: this revision was independently reviewed: pack review 13 (job 1943) recommends revise.** It must not be released as build-ready until its findings are answered in a new revision.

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

### Review 2: AC pack-review job 1943 (2026-12-17)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 1943), AI; not the generating run |
| Scope | 17 checks run. Not checked: Site-specific snow and wind values from the Estonian national annexes (not available to this review; pack declares them placeholders); The exact derivation of the 8.34 m2 'usable area' (not stated in the pack; this is finding 1); Whether the SDPWS end-wall model is acceptable to a European reviewer (open modelling decision the pack flags); Drawing SVGs, CAD files (step/scad/stl/dxf), tools/ and pack.html as rendered artifacts (not in the attached text subset; judged via metadata summaries and check_report); Any physical behaviour: diagonal retention after towing, anchor pull-out in real clay, egg-roll reliability (tests T1-T8 unrun; pack declares this); Treated-timber actual strength grade (assumed C18; supplier does not state a grade); ETA-11/0030 HBS 5x45 screw values beyond the pack's stated minima (not independently retrieved here); Retail prices beyond internal consistency of prices... |
| Revision and manifest sha256 | B, this revision; e332998170c6edd09d0010b0e709daa1962365a142135ad6aa099840e834e0ce |
| Date | 2026-12-17 |
| Findings and exceptions | 8 findings, below |
| Blockers | 3 major findings, below |
| Recommendation (approve, revise, reject) | revise |

Summary: Technically strong, internally consistent draft; no arithmetic errors found. Revise before release on three counts: (1) attach and defend the 'usable area' definition behind the 8.34 m2 / 5.99 hens per m2 density figure, whose margin to the organic limit of 6 is ~0.01; (2) confirm snow and wind loads against the Estonian national annexes (currently placeholders, so every wind/snow result inherits the uncertainty); (3) accept or replace the end-wall racking model (AWC SDPWS 4.3 perforated shear wall, not Eurocode 5). Physical acceptance tests T1-T8 are unrun, which the pack declares.

| Area | Severity | Finding |
|---|---|---|
| calculations | major | Stocking density is reported as 5.99 hens/m2 against the organic limit of 6 hens/m2 (Reg. (EU) 2020/464 Annex I Part IV), citing '8.34 m2 inside', but the pack never states how that area is measured (gross interior, inner-to-inner, or net of the 8 nest units, posts and egg channels). Independent reconstructions give 10.32 m2 gross -> 4.85, 9.08 m2 inner-to-inner -> 5.50, and the pack's 8.34 m2 -> 5.99. The chosen basis sits at the top of that range with a margin of only 0.01 hens/m2, so a defens... |
| design-basis | major | The snow and wind loads are placeholders. design-basis.md and results.md both state the Estonian national annexes (EVS-EN 1991-1-3/NA and EVS-EN 1991-1-4/NA) were not available and the values must be confirmed. Every snow and wind result - and therefore every anchor, rafter, sheet fixing and stability check - inherits that uncertainty. The risk assessment already rates wind 'medium until T5 is done and the wind values are confirmed'. |
| calculations | major | The end-wall shear is checked with the AWC SDPWS 4.3 perforated-shear-wall method, which calc.py itself states is 'not part of Eurocode 5' and that 'a reviewer must accept or replace this model'. The end wall is the element that resists along-house wind and feeds the X-strap anchoring path, so it is the least-proven part of the structure under a European code basis. This is an open modelling decision, not a settled calculation. |
| calculations | note | Verified and correct: design anchor tension 5.34 kN, proof load 1.25x=6.67 kN (T5 states 6.7), and the loss of one windward anchor doubles the demand to 10.7 kN against the 8.0 kN design capacity, which fails. The pack declares this case as 'not designed for' and instructs checking anchors after storms. This resolves the dispute in engineering/review.md: the revision-A reviewer's 8.5/8.3 kN figures do not derive from the pack's calculation; the pack's 10.7-vs-8 rebuttal is the internally consist... |
| materials | note | Cross-file consistency verified: BOM metre counts and board counts match the cut-list for every timber species (T45x95 79.60 m, T45x145 18.65 m, TT95x95 21.06 m, TT45x195 23.26 m, TT45x95 8.92 m); all 37 stock-plan rows satisfy used+offcut=stock_length-2*end_trim(10) and used=sum(cuts)+kerf(3)*n exactly; plywood 9 sheets for 17.93 m2 of parts (7.71 minimum by area) leaves a sound nesting margin. No discrepancy found. |
| calculations | note | The revision-A fastener finding is genuinely addressed: calc.py now enforces set_out=max(10*dd,32 mm) and edge_parallel=max(12*dd,32 mm) with the SDPWS perforated-wall factor C0=r/(3-2r) (C0=0.44, which back-solves to a realistic opening ratio). The hold-down form T=F*h/L is the standard overturning form. The check_report calc.fastener_setout passes. |
| sources | note | The welfare figures the pack cites are the right ones, checked against the live legislation: organic 6 hens/m2 usable, 18 cm perch, 7 hens/nest, 4 m2 outdoors; pop holes 4 m per 100 m2; 1999/74 pop holes 35 cm high x 40 cm wide, perches 15 cm/hen 30 cm apart. The pack correctly notes the flock is not certified organic and uses these as guidance. |
| completeness | note | The attached files are a 28-file text subset; the CAD (step/scad/stl/dxf), drawing SVGs, tools/ and pack.html are referenced by okh.yml/manifest.json but not present in this review's input. This is expected: the task states drawings are summarised in their metadata, and the deterministic check_report (25/25 ok, incl. rebuild.runs, cad.matches_parameters, files.readable, offline.complete) covers them. Not a pack defect. |

Recorded 2026-12-18 from AC pack review 13; the full findings, with suggestions and sources, are in the AC database (pack_reviews). The maintainer accepts or rejects the review and grants package maturity.
