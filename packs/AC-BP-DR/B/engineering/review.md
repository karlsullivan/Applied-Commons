# Review record

**Status: this draft was independently reviewed: pack-review job 1730 recommends approve.** Release as build-ready is the maintainer's decision; the physical acceptance tests are not yet recorded.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. It should cover:
   - the duty: green density, the assumed snow and wind values against the Estonian national annexes;
   - the roof hold-down: uplift, strap and anchor forces, the anchor proof test, and the strap loop round the bearer ends;
   - stability of a dried stack in wind (tipping and sliding), and the stops under the beams;
   - the foundation beams: treated spruce or pine, use class, bending over the piers;
   - the roof sheet span and overhang against a seller's table;
   - buildability and working at height when fitting the roof;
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

### Pack review: AC pack-review job 1730 (2026-12-15)

| Field | Value |
|---|---|
| Reviewer identity and type | apollo-hermes worker (pack-review job 1730), AI; not the generating run |
| Scope | 17 checks run. Not checked: Estonian national annexes to EN 1991-1-3 and EN 1991-1-4 (snow s_k, wind v_b,0): sold by EVS, not available to this run - the pack's own disclosed blocker, confirmed as standing; The roof sheet's seller span table: no specific seller's table for the specified 0.5 mm T20-type sheet was retrievable; the pack correctly defers to it as an open purchase condition; Physical behaviour of any built rack: no tests were run (this is a digital review); acceptance tests T1-T5 remain to be executed on a built rack; tools/build.py end-to-end regeneration: not shipped in the pack, so geometry/set-out re-derivation relies on the shipped parameters and the maintainer's check_report; Estonian retail prices for the roof sheet and anchors beyond the single dated price rows in bom.csv (not independently re-quoted); Strength class and treatment of any timber actually delivered: no supplier certificates seen; TT95 certificate is an open purchase condition |
| Revision and manifest sha256 | B, as drafted at commit 6ccbc95; 35bbbfea36c4689b744820b5c2bf737ed7282870ad8c3c879eb266037d86fb95 |
| Date | 2026-12-15 |
| Findings and exceptions | 8 findings, below |
| Blockers | the Estonian national snow and wind values (the pack's own; closed 2026-12-28) |
| Recommendation (approve, revise, reject) | approve |

Summary: The calculations are correct and reproducible from the shipped parameters: all 24 strength/stiffness/stability checks and the set-out table re-derived independently (q_p 470.6 Pa, green stack 38.03 kN, snow 13.38 kN, uplift 5.51 kN, screw withdrawal 1436.38 N, shear 652.74 N mode f, tip 0.70, slide 0.78, beam resistances with k_mod and the 3.3 size factor, BOM totals 1149.83 EUR); BOM, cut list, stock plan, drawings and instructions agree; the build steps are in a buildable order with no guessed dimensions. Three minor issues, none affecting safety within the stated limits: the screw set-out is cited to EN 1995-1-1 Table 8.2, which the standard text itself shows is the NAIL spacing table (screws are clause 8.7), though the required distances are conservative under every applicable rule; the treated 95x95 beams and bearers are ordered without a treatment-class or strength-grade certificate and the design basis requires use class 3 with C18, a purchase condition that must be closed before building; and the roof sheet's span table is an open seller condition (correctly stated, correctly deferred, but still open). The standing disclosed blocker stands: snow s_k and v_b,0 must be confirmed from the Estonian national annexes before release (design-basis.md acceptance criterion 4); this review grants no maturity.

Quoted from the job's output; "checked" stands for the reviewer's stronger word, which this pack does not use.

| Area | Severity | Finding | Since |
|---|---|---|---|
| calculations | minor | The set-out requirements are cited to EN 1995-1-1 Table 8.2, but the standard's Table 8.2 is titled 'Minimum spacings and edge and end distances for nails'; axially loaded screws get their minimum spacings from Table 8.6 (clause 8.7.2) and laterally loaded screws from clause 8.7.1 via 8.2/8.3. The required values are nevertheless conservative under every applicable rule (checked against the full standard text: predrilled Table 8.2 worst-case angle values 4d/5d spacing, 12d end, 7d edge are all at or below the pack's requirements, and Table 8.6's 10d end / 4d edge are exceeded by the 12d / 7d actually used), so this is a citation error, not a safety issue. | Open: the next revision states the clause chain (8.7.1 for laterally loaded screws, Table 8.6 for axial); the distances stay. |
| materials | minor | The 15.80 m of treated 95x95 beams and bearers are ordered from Puumarket at a price whose page 'gives no treatment class and no strength grade', while the design basis requires strength graded C18 or better (EN 338) and treated for use class 3 or better (NTR AB) for members that bend over the piers and under roof uplift. The BOM note correctly says to ask for the certificate, so nothing is built on an unverified claim, but the design basis's load path depends on it. | Open: the next revision makes the treatment certificate and the C18 grade a gate before TT95 is cut. |
| design-basis | minor | The roof sheet's span and overhang are not checked against any seller's span table: the sheet is specified as 'about 0.5 mm, about 20 mm profile' and the requirement 'its span over 1100-wide sheets on purlins about 650 mm apart, with about 300 mm overhang, must be inside the seller's span table for 1.60 kN/m2 snow' is a builder action. This is disclosed and the BOM asks the seller for the span table, but the 1910 mm cut length, 1090 mm cover and rib-position note (DR-003 note H) depend on the chosen sheet. | Open purchase condition, as the pack states. |
| calculations | note | The screw model assumes f_u = 500 N/mm2 and an effective diameter of 4.0 mm for the 6 mm screws, stated as consistent with sibling packs AC-BP-WB and AC-BP-SH. Clause 8.7.1(3) of EN 1995-1-1 permits d_ef = 1.1 x thread root diameter where the smooth-shank conditions are not met, so 4.0 mm for a 6 mm screw is plausible but is an assumed fastener property, not a declared screw class; f_u = 500 is likewise a material assumption. |  |
| calculations | note | Five set-out checks sit at exactly 1.00 utilisation (required 30 mm = actual 30 mm, a1 spacing along grain for the 2 x 6x100 stop screws in the 95 mm faces). This is compliant (acceptance criterion 1 is <= 1.0) but leaves zero tolerance for a mis-set hole. |  |
| completeness | note | tools/build.py is referenced as the generator but is not shipped in the pack (only calc.py is), so the geometry, the set-out table and the derived files cannot be re-run end-to-end from the attachments alone. The maintainer's check_report (rebuild.runs, rebuild.derived_current, calc.screw_setout_table_8_2) was run against the full repository and passes; this is a reproducibility note for the pack as distributed, not a defect in the numbers. |  |
| design-basis | note | Snow s_k = 2.00 kN/m2 and v_b,0 = 23 m/s are assumptions, not read from the Estonian national annexes to EN 1991-1-3 / EN 1991-1-4 (sold by EVS, unavailable to this run). A secondary source gives older Estonian ground snow loads of 125-175 kg/m2 by region; s_k = 2.00 is taken above that range, which is conservative, but the pack itself marks both as release blockers. | Closed 2026-12-28: both values are above the national annex values (Changes after review). |
| safety | note | The operating limits are honest and the storm-season warning (do not leave a half-height, strapped stack in storms; take the roof off until higher) is the right control for a part-built, less stable stack. Work at height when fitting the roof is covered in risk-assessment.md hazard 6 (ladder access, two-person, no walking on sheets). No defect; recorded because the task asked for the attention area. |  |

## Changes after review

**2026-12-28, after the independent audit of that date:** `tools/check.py` accepts a build-ready claim only when the latest review recorded above recommends approve, and `tools/test_pack.py` tests that; the open-design screen G-01 is now inside the revision (`research/G-01-adopt-screen.md`, unchanged), so the download's check and tests run on their own. No design, calculation, drawing, material, instruction or acceptance test changed. The review above covered manifest sha256 35bbbfea36c4689b744820b5c2bf737ed7282870ad8c3c879eb266037d86fb95; the files that differ from it are the ones named here, this section and the manifest.

**2026-12-28, the review recorded:** pack-review job 1730's record above was not written into this file when the review was made (2026-12-15); it is now, from the job's output. `manifest.json` no longer lists a missing review among its blockers, and the README says what the review recommends. The snow and wind values are confirmed as above the national values for any site in Estonia (design-basis.md, Snow and wind), so they are no longer a blocker; the loads did not change. No design, calculation, drawing, material, instruction or acceptance test changed. Release as build-ready is the maintainer's decision.

**2026-12-28, release corrections:** review 1730's three minors are answered (CHANGELOG.md). Checking its citation finding showed one thing the review did not: the purlin, seat and bearer screws are also in withdrawal, and Table 8.6 covers neither the 45 mm blocks' thickness (below 12d) nor their 5d spacing (7d asked). This is stated in design-basis.md and results.md as open for release. `tools/check.py` passes; no check value changed. These corrections are not independently reviewed, and the manifest hash differs from the one reviewed above.
