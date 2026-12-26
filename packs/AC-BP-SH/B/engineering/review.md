# Review record

**Status: this revision was independently reviewed: pack review 15 (job 1941) recommends revise.** It is not released; its findings are answered in a new revision.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. It should cover:
   - the duty and assumptions (design-basis.md);
   - the calculations and whether they match the drawn geometry, in particular the load paths along and across the beam;
   - the steel-free depth: screw lengths, counterbore depths and positions (SH-003);
   - buildability: the order of assembly, access for every screw, and the angle cuts;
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

### Pack reviews 4 and 6, of revision A (2026-12-13)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research workers, AI (pack-review jobs 1479 and 1483) |
| Scope | revision A: text files, calc.py, and the drawings' dimensions and notes |
| Revision and manifest sha256 | A; 9a3f9c4ddbcf77d5508d1d480e9b23b2761df9f283f63e2b4ba5e5bc75619f8d (job 1479) and f94afa07319d8bd819d55a2ec990394c0ae2d9dfae887efea62b420457416603 (job 1483) |
| Date | 2026-12-13 |
| Recommendation | approve (both), with minor documentation fixes |

| Finding | Severity | This revision |
|---|---|---|
| SH-003 metadata `steel_free` is 50, the pack states 45 mm | minor (both reviews) | The dimension is `steel_free_asbuilt`, and the note gives the required depth (45 mm) and the depth as built (50 mm). |
| Push limits worded as "tipping force divided by 1.5" for two directions | minor | results.md: each direction's tipping force divided by 1.5. |
| BOM quantities are for the pair, but the file does not say so | minor | README and procurement.md state it. |
| Web screw row spacing implied, not dimensioned | minor | SH-003 note G, instructions step 9 and the WEB-SCREWS check give the spacing. |
| Shear cracking factor cited to EN 1995-1-1 6.1.7 | minor | Cited to 6.1.7(2), eq. (6.13a). |

### Review 2: AC pack-review job 1941 (2026-12-18)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 1941), AI; not the generating run |
| Scope | 13 checks run. Not checked: The pack's own deterministic checks (tools/check.py, rebuild, bom/stock/figures consistency engines) - the tools are not in the delivered attachment, so the 23/23 check_report could not be re-run; only its arithmetic claims were re-derived by hand; Drawings as delivered artifacts: all 5 SVGs and all CAD exports (dxf/step/stl) are absent; only the drawing metadata JSON and the SCAD source were reviewable; Keila stock-plan alternative (58 x 95 at 3.53 EUR/jm) - the supplier's page did not expose stock length variants; only the 45x95 price was confirmed; Other supplier prices in prices.csv (plywood 24.80 EUR/sheet, screws, nails) - not independently verified beyond the C24 timber; The 2016-vs-current ETA edition question beyond the two values: full table-by-table comparison of all 73 pages of the 2022 issue against the 2016 edition was not done (the cited values were confirmed identical in... |
| Revision and manifest sha256 | B, this revision; f0896aecd5aa7ae150115f1cb132619faa6ae5d45ab26ee1898c7cbd313de9f3 |
| Date | 2026-12-18 |
| Findings and exceptions | 13 findings, below |
| Blockers | 3 major findings, below |
| Recommendation (approve, revise, reject) | revise |

Summary: No blocker or safety finding: the design is conservative within its stated duty (worst utilisation 0.83 on unloaded tip resistance, 0.57 on the kerfed-section strength case) and every number I re-derived matched. Three things must change before release: (1) completeness - the attachment delivers 28 of 60 manifest-listed files, omitting the check toolchain, most of the calc modules, all drawings and the licence, so the self-check report is unverifiable and the pack is not rebuildable from the delivered set; (2) the CHANGELOG's rev-B claim that the 5x90 stretcher screw's thread 'lies wholly in the stretcher' is arithmetically wrong (45 mm of thread sits in the spreader) and contradicts SH-003 note F; (3) the stretcher's longitudinal position is never given (no offset from leg inner faces or centreline), which a builder must guess, and the 35 mm-long gusset/panel screws have no stated position or edge distances. Minor fixes: '55 mm' in results.md should be '50 mm', BOM unit prices disagree with prices.csv by a rounding cent each, acceptance-test pass mark 110% vs 1.05, and the 2016-vs-2022 ETA note in sources.md is outdated (the 2025 issue reconfirms the values).

| Area | Severity | Finding |
|---|---|---|
| completeness | major | The attachment carries 28 of the 60 manifest-listed files. Missing entirely: tools/build.py, tools/check.py, tools/test_pack.py (the whole check toolchain behind the 23/23 check_report), accalc method.py, statics.py, report.py, wind.py, all 5 SVG drawings (SH-001..SH-005), all CAD exports (sawhorse_pair dxf/step/stl, exploded assembly, beam section, beam plan), results.json, LICENSE.md, ATTRIBUTION.md, pack.html, pack.pdf, step figures and build photos. The all 23 PASS check_report (manifest.fil... |
| sources | major | The claim is arithmetically wrong. With the 50 mm counterbore from the spreader underside (parameters.json screw_counterbores [12, 12, 50]; instructions step 8) plus the 45 mm spreader, a 90 mm screw ends 5 mm below the stretcher underside, so only ~45 mm of thread lies in the stretcher and ~45 mm in the spreader. SH-003 note F in dimensions-and-notes.json itself describes the correct split ('45 mm in the spreader and 45 mm in the stretcher, thread clear of the steel'). The calc (calc.py lef=45,... |
| instructions | major | The stretcher's longitudinal position is never specified: parameters.json gives only its section (45 x 95) and length (450), and no document states its offset from the leg inner faces or the trestle centreline. The 450 mm length minus 90 mm (two leg thicknesses) leaves 360 mm of stretcher, but its position along the beam is guesswork - a builder could place it asymmetrically under the 150 kg UDL. (The 400 mm cut-list length is the stock cut before the 5 mm end trims, which is consistent, but is... |
| drawings | minor | No longitudinal positions, spacing, or edge distances are given for the 6 panel screws, and no transverse positions for the two spreader screws. A builder must guess; with a 450 mm stretcher and 45 mm screw edge distance the layout is easy to get wrong (screw too close to the stretcher end splits it). |
| calculations | minor | Inconsistent with the design geometry: the counterbore centre is 50 mm from the support line (parameters.json cb_1_x_mm = 50) and design-basis.md fixes the 55 mm edge distance as the minimum for the cleat screws. The kerf extends 50 mm from the bearing line, so '55 mm' is not the governing figure (conservative direction, but it misstates the geometry). |
| materials | minor | BOM unit prices disagree with prices.csv by up to one cent on several rows (leg 13.13 vs 13.14; spreader 10.94 vs 10.93; stretcher 12.06 vs 12.07; cleat 4.56 vs 4.57; gusset 0.83 vs 0.84; nail 0.19 vs 0.20; panel screw 0.41 vs 0.42; web screw 0.60 vs 0.61). The 20.14 EUR total is the same in both files, so it is a rounding inconsistency, not an arithmetic error. |
| commissioning | minor | The narrative acceptance test allows 5% permanent set; the recorded test sheet (and the check_report 'bom.total_honest' family) uses a 10% pass mark. A builder could record a pass that the narrative text calls a fail. |
| sources | minor | The pack in fact cites the 2022 issue (parameters.json eta: ETA-11/0030 (2022) and calc.py's ETA_REF), and the 2025 issue exists and reconfirms the same characteristic values for d=5.0 (M_y,k 5.4 Nm, f_ax,k 11.7 N/mm2, f_head,k 10.5 N/mm2, f_tens 7.9 kN at rho_a 350). The caveat is obsolete and understates the evidence. |
| calculations | note | The 1.05 system factor is not an EN 1995-1-1 tabular value (Table 10.2/10.3 give 1.0-1.1 for systems); it is the pack's own conservative choice. The comment '1.05 system factor' reads as if the standard mandated it. |
| calculations | note | The paragraph quotes 2.1 but computes with 2.16 (= 6.5/3). Conservative and immaterial, but the quoted and used values should agree. |
| materials | note | The same fasteners carry three different codes across bom.csv, cut-list.csv and the drawing metadata. Consistent by spec (all Rotho Blaas HBS 5 mm) but a procurement clerk matching codes literally could double-order or miss lines. |
| design-basis | note | Assumption (4) says 'no concentrated load on the web or between supports', yet the 100 kg point load at midspan bears directly on the web's screw line (SH-003 note D: 'a screw must not land under the point load'). The contradiction is resolved by the screw positions (65/305 mm vs the 650 mm midspan) but the text reads as an untested assumption. |
| completeness | note | Two delivered files are not manifest-listed: design/drawings/dimensions-and-notes.json (the drawing metadata, 6465 chars) and manifest.json itself. Both carry sha256 in the manifest entries, but neither is in the delivered 'files' set under its own path; dimensions-and-notes.json is arguably a core review artifact (it holds SH-001..SH-005 metadata) and should be listed/delivered explicitly. |

Recorded 2026-12-18 from AC pack review 15; the full findings, with suggestions and sources, are in the AC database (pack_reviews). The maintainer accepts or rejects the review and grants package maturity.
