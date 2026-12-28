# Review record

**Status: revision C is a draft, not yet reviewed.** It is revision B with one correction to its own checks (below); B was independently reviewed (pack review 14 (job 1940), approve) and released by the maintainer on 2026-12-18. A review of C covers the changed files.

## Required before release (Rev 2, section 8)

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** carried out by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. The review should cover:
   - adequacy of the duty and the assumptions (design-basis.md);
   - correctness of the calculations and that they relate to the drawn geometry (calc.py, results);
   - buildability: steps, tolerances, tools and the joint patterns (instructions, WB-003);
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

## Changes from revision B

Only `tools/check.py` and `tools/test_pack.py` differ (independent audit 2026-12-28): a build-ready claim or a granted maturity now needs the latest review recorded below to recommend approve, and the tests check that a review recommending revise or reject earns neither. Revision B's own test of a claim without a review failed on the released pack, because the test left B's approving review in place; it now removes it first. The design, drawings, calculations, parts and prices are B's; the derived files are rebuilt for the letter C.

## Reviews of revision B (the same design)

### Pack review 2, of an earlier draft (2026-12-12)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker, AI (pack-review job 1472) |
| Scope | 21 of 49 manifest files: the text files, calc.py, and the drawings' dimensions and notes; not the drawings, build or check scripts |
| Revision and manifest sha256 | B, earlier draft; 314384eee032c5eb62c5c32876fc699403d3d967fb0d1de65116157966cb2c26 |
| Date | 2026-12-12 |
| Recommendation | revise |

| Finding | Severity | This draft |
|---|---|---|
| The racking check applied the horizontal force between the rail rings, not at the top | major | The moment joints are gone. Braces take the force applied at the top; each leg is checked in bending below the brace's lower node (RACK-LEG). |
| Joint A screws 45 mm from the end, below EN 1995-1-1 Table 8.2 | minor | All structural screws are 5 mm, set out to Table 8.2 with the force angle at each joint; rail end distance 60 mm. The build refuses a shorter set-out. |
| No deflection check for the short rail | minor | RAIL-SHORT-SLS added. |
| Plywood values come from a formwork datasheet | minor | Procurement asks for an all-birch lay-up and for the sheet's datasheet to be kept with the as-built record. |
| Paid standards not opened; drawings and scripts not in the request | note | Unchanged: the standards are paid. The request for this draft adds okh.yml, the change log and the library files that calc.py uses. |
| The tipping arm was not traceable | note | results.md states the self-weight, the arms from the centre of mass of the modelled parts, and the edge-load arm. |

### Pack review 3: AC pack-review job 1940 (2026-12-17)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 1940), AI; not the generating run |
| Scope | 15 checks run. Not checked: EN 338:2016, EN 1995-1-1:2004+A2:2014, EN 1990, EN 527-2:2016, EN 1730:2012 full clause text (paywalled; values taken as stated by the pack and flagged); Physical build and the acceptance tests T1-T7 (digital review only; the pack itself states calculations predict, they do not prove); SVG drawing graphics and STL/DXF geometry beyond their metadata summaries (input carries drawings as metadata, not as renderable files); Long-term durability of the specific retail plywood bonding class actually purchased (depends on the sheet bought; procurement.md instructs checking it) |
| Revision and manifest sha256 | B, this revision; 5a0a951f8f6195e6f671ce324fd2472ea9f9d4c8d7165f41b9fd89d4b84f9e7e |
| Date | 2026-12-17 |
| Findings and exceptions | 7 findings, below |
| Blockers | none |
| Recommendation (approve, revise, reject) | approve |

Summary: The revision is technically sound and internally consistent. Every calculation reproduces under independent re-derivation, the geometry, BOM, cut list, stock plan and instructions agree, the stability and push limits are correct, and the pack's honest treatment of unknowns (unpriced screws and glue, paywalled standards, DRAFT status) is appropriate. The governing check is the rail-leg joint screw at utilisation 0.80, which is conservative and clearly stated. A suitably skilled builder could build, commission and use this from the files without further design work. No blocker or major issue; approve for release, subject to the physical acceptance tests being recorded.

| Area | Severity | Finding |
|---|---|---|
| calculations | note | The governing checks are the rail-leg joint screws, not the timber: RACK-JOINT utilisation 0.80 and JOINT-VERT 0.76. This is correctly reported but means joint screw capacity, not member strength, sets the bench's rating. |
| materials | note | Plywood values come from a Metsa Wood concrete-formwork datasheet (film-faced Form), used as a proxy for generic 18 mm all-birch plywood. The pack uses the weaker (crosswise) direction fm b = 34.1 N/mm2, which is the conservative choice, and states the all-birch lay-up assumption. |
| materials | note | Prices are dated 2026-12-10 and unpriced lines (S5x90 structural screws, GLUE-D3) are left as unknown rather than zero, which is the correct honest treatment. A live re-check found Bregvald plywood risen from 73.11 to 80.41 EUR (it was out of stock at the pack's check); Keila and Nordfix prices were unchanged. |
| sources | note | The governing standards are paywalled; the pack cites them and reproduces only the values it uses. I could not independently re-open EN 338:2016 / EN 1995-1-1 in this environment, so the C24 values (fmk 24, ft0k 14.5, fc0k 21, fc90k 2.5, fvk 4.0, E0mean 11000, E005 7400, rho_k 350) and the EN 527-2:2016 4.3 / EN 1730 7.2 edge-force basis are taken as stated by the pack rather than re-verified against the standard text. |
| instructions | note | Steps are in a buildable order: the shelf is installed on the back frame before the front frame is brought up (step 5), braces are fitted in the rail plane with an 18 mm spacer and checked against marks 285/301/770/754 mm that match build.py, brace screw positions 99/111 mm match the model, and lamination is 6 screws per leg at 293/527.5/762 mm. The DRAFT-not-build-ready banner is stated on the instructions themselves. |
| calculations | note | Several set-out lines are tight but compliant: long rail end 60/60 mm, leg inner edge 35/35 mm, rail top/bottom 35/35 mm, end-brace spacing along the leg 24.2 vs 22.9 mm minimum. tools/build.py refuses any geometry below EN 1995-1-1 Table 8.2, so this is enforced at build time. |
| completeness | note | The review input carries 29 text files, a subset of the 59-file manifest; the 32 non-text files (SVG drawings, STL, DXF, accalc modules, tools/build.py, templates, results.json, pack.html) are present in the pack at the pinned commit and were fetched so the build could be run. This is consistent with the task statement that drawings are summarised in their metadata. |

Recorded 2026-12-18 from AC pack review 14; the full findings, with suggestions and sources, are in the AC database (pack_reviews). The maintainer accepts or rejects the review and grants package maturity.

## Reviews

None yet.
