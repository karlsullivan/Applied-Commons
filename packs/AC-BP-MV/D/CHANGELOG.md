# Change log

## Revision D (draft, 2027-01-02)

Prices, material evidence and construction documents, under the corrective instruction of 2 January 2027 (the released packs, MV C: verify the outstanding material assumptions and complete the documentation). The form, sizes, parts and load paths do not change. Revision C stays the released revision until D is reviewed and released.

| Item | Change |
|---|---|
| Prices | Every line priced. The structural screws: fischer PowerFast II CTP 5 x 70, 14.07 EUR per 100 (K-Rauta, Finland), a substitute for Rotho Blaas HBS with its own assessment (ETA-19/0175). The D3 glue: 8.20 EUR per litre (Espak). 153.08 EUR with a new plywood sheet, 79.97 EUR with the companion bench's offcut. |
| A11, S15 | One basis for both screws: head 9.8 mm (PowerFast II; HBS 10) and f_head,k 8 N/mm2 in panels 12 to 20 mm, with no credit for the plywood's density, which ETA-19/0175 gives for solid timber only. Both in 3 mm pilot holes. S15 0.83 to 0.92. |
| A8, S4 | The DIN 436 washer's steel and hardness, 100 HV, now have a source (S12). The washer is sold by hardness class, not yield strength: f_y is taken as half the tensile strength that 100 HV converts to, 160 N/mm2 in place of 200. S4 0.68 to 0.84. T3 now checks that the washers stay flat. |
| Instructions | AC assembly format 2: each step has its tools, values, drawing, check and correction; the quality-control table is folded into the steps' checks. Three tools added to tools.csv (back saw, plane, 5.5 mm bit). |
| Figures | One drawing per step, twelve in place of five. The cutting, laminating, marking, housing, counterbore, rod-hole, base and handwheel steps are dimensioned details drawn from design/parameters.json and the stock plan; the assembly steps are drawn from the model, as before. |
| Status | Draft. pack.html, pack.pdf, okh.yml and the nameplate are made again at release (packs/release.py). |

## Revision C released (2026-12-30)

- Released by the maintainer after independent pack review job 3438, which recommended approve. Not yet physically tested: the acceptance tests are run on the first build and recorded.
- After the review the status lines, this log, the review record, one line in sources/sources.md and the stamp on the drawings changed; the nameplate, okh.yml, pack.html and pack.pdf were added. No design, calculation, material or test changed.

## Revision C (draft, 2026-12-29)

Settles the independent review of revision B (review 3315, engineering/review.md) and two faults found while doing so. The form and size do not change.

| Finding | Change |
|---|---|
| Review 3315: the factor 1.5 was applied unevenly | One load convention, stated in design-basis.md and results.md. The factor now reaches the rods (S11), and the bench (B2, B3). |
| | Rods of class 8.8 in place of 4.8. |
| | The companion bench is fixed (two fixings of 500 N) or carries 100 kg, not 60; its shelf rails and joints are checked too (B5, B6). |
| Review 3315: recess depth in the cut list | The nut's measured height less 1 mm, 12 for a DIN 934 nut. |
| Review 3315: plywood values without a source | Handbook of Finnish Plywood (S11). S13 uses the least strength over all angles to the grain. |
| Found here: the edge load was checked at mid-length only | It is checked at the chop's end, where one rod takes 861 N (S11, S12, S19); test T6 loads both ends. |
| Found here: the base screws' heads used a value for thick panels, 10.5 N/mm2 | 8 N/mm2 for 18 mm plywood (S15). Twelve screws in place of ten, moved clear of the rods' holes (C23). |

The tables and parameters follow AC engineering data version 1.

## Revision B (draft, 2026-12-28)

Written whole by Claude in a maintainer's Claude Code session after revision A's basis was rejected four times. Revision A stays as the draft record. Revision B is a new design from the design record (a twin-screw vise clamped to a bench top), not an edit of A.

How B answers the findings of review 3300 on revision A:

| Finding on revision A | In revision B |
|---|---|
| The bench tips: the vise and the work sit in front of the bench's legs (critical) | Checked: the companion bench tips at an 81 N pull with the vise on it, so it must be fixed at its back legs or carry 60 kg on its shelf (design-basis.md, The bench; B1 to B4; tests T6, T7). Any other bench is checked by the same rule. |
| The screws were held in a round recess and could turn | Each rod is locked by two nuts against a square washer that sits in a housing and cannot turn (S5, S7; test T3). |
| Coach screws into the bench's front edge, which conflicted with the vise sitting on the top | The vise stands on the top; two carriage bolts pass through its base and the bench top, behind the companion bench's front rail (C12, S16, S17). |
| Washer size | Large washers 17 x 50 x 3 at the front (S2) and 50 x 50 square washers at the rear (S3, S4). |
| Skew arithmetic | Front holes 20 mm for a 16 mm rod through 90 mm: about 2.5 degrees each way (C13). |
| "Raised height" undefined | The jaw top is 113 mm above the bench top (C18). |
| The handle was undefined | An octagonal plywood handwheel, 150 across flats, with an epoxied nut (S13; construction step 9). |
| A source's title misspelled ("Fine Woodwriting") | That source is not used. |
| Stale derived files | Every derived file is generated: the model files by `tools/model.py`, the step figures by `tools/figures.py`, the results by `calc.py`. |

Also new in B: the base joint is checked (S15), retail M16 nuts are DIN 934 (13 mm high, so the handwheel recess is 12 mm deep), and every part is a stock item from an ordinary hardware shop.

## Revision A (draft, 2026-12-22 to 2026-12-28)

Drafted stage by stage by AC build-pack jobs; the basis was rejected four times and the later stages were never accepted. Kept as the record of that attempt.
