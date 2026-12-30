# Design basis: AC-BP-TC revision C

## Need and use

A lockable cabinet that keeps 20 kg of hand tools on a wall, off the bench and out of the damp. It hangs on a French cleat, so it can be made on a bench, lifted into place and taken down again.

The graph places it as the design `ac-bp-tc` (design record 707) under the capability `mat-collection-storage`, technology `ws-modular-storage`. If it falls it can hurt someone, so its wall fixing is treated as safety-critical.

## What it establishes

| | |
|---|---|
| Capability | `mat-collection-storage`: 20 kg of tools stored together, dry and locked. |
| Designs it enables | Any wall-hung unit within the same loads: the cleat, its screws and its hold-down are worked out here. |
| Resources it replaces | A bought steel tool cabinet. |
| External dependencies it reduces | Special hanging hardware: it needs plywood, screws and bolts. The structural screws are the one part that must be a declared product. |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Hand-tool storage on a solid timber stud wall, indoors. |
| Required performance | Every check in engineering/calculations/results.md at 1.0 or less; holds 40 kg for 10 minutes in test T4. |
| Capacity and working envelope | 20 kg of contents. Installed 700 wide, 410 high and 218 out from the wall's face with the doors shut, without the padlock and its eyes. Open doors reach 549 from the wall. Inside 664 x 164 x 364, one shelf. |
| Operating environment | Service class 1 or 2 (EN 1995-1-1): dry and sheltered. |
| Duty cycle | Standing load for years; doors opened daily. |
| Accuracy and tolerances | Cleat bevels meet within 0.5 over 700; carcass diagonals within 2; screws within 4 of the stud's centre line. |
| Available materials and components | Birch plywood 18 mm, structural screws 6 x 80 and 6 x 100 with an ETA, M6 carriage bolts, concealed hinges (materials/procurement.md). |
| Manufacturing constraints | Hand-held power tools; one person in the workshop, two at the wall. |
| Maintenance requirements | Yearly look at the bevels, screws, glue joints and the weight stored (operation/maintenance.md). |
| Safety requirements | Fixed only to studs found and measured; held down as well as hung; proof-loaded before use; nothing hung on the doors. |
| Cost constraints | 103.26 EUR for the priced lines, plus 4 lines without a price (S6x80E, S6x100E, HINGE, S4x16). Estonia, retail, read 2026-12-10 to 2026-12-29. |
| Acceptance criteria | Tests T1 to T5 in commissioning/acceptance-tests.md. |

## Duty

| Case | Loads |
|---|---|
| LC1 | the cabinet, 13.19 kg, and 20 kg of tools, 145 out from the wall and 100 to one side; long-term |
| LC2 | LC1 and 150 N down on the outer edge of an open door, 549 from the wall; short-term |
| LC3 | the cabinet and the tools' weight doubled for things dropped in; short-term |
| LC4 | 200 N up from below on the empty cabinet |
| LC5 | 150 N outward on a stuck door, empty cabinet |

Load factors 1.35 and 1.5 are applied on top. LC2 is someone leaning on a door: the hinges may give first, and the check is that the cabinet stays on the wall.

## Form

The controlled sizes are in `design/parameters.json`; `design/model.json` places the parts. Frame: x along the cabinet from its left side, y out from the wall's face, z up from the floor.

- **Carcass.** Back 700 x 400 over the rear edges of two sides, a top, a bottom and a shelf, all 18 mm birch plywood, glued. The face grain runs along the 664 of the shelf and bottom: across it they would sag past the limit (K5). Two overlay doors.
- **Cleats.** Both are 700 long, the cabinet's own width, so nothing stands past its sides. The wall cleat is 170 high on its outer face, the cabinet cleat 90 on its wall face. They meet on **one flat 45 degree plane through the full 18 mm**, rising outward from the wall: 18 high, 18 out, 25.5 along the slope, less the 2 mm flats on the tips. Cabinet and wall cleat stand in the same 18 mm layer, one above the other; no wood shares space. The model tool draws only boxes, so TC-001 and the step figures show each bevel as a square step of the same area; TC-002 is the true section.
- **Lower batten.** 700 x 80 x 18, level with the cabinet's underside. It keeps the cabinet upright and takes the push of its lower part straight into the studs (L1, L2).
- **Hold-down.** Two retaining screws through the back and the batten into the studs. Without them a knock from below would lift the cabinet off its cleat.

## Fixings and what they pass through

| Fixing | Stack, from the head | Into the stud |
|---|---|---|
| Wall cleat: 4 at each of 2 studs, 6 x 80 | cleat 18, lining 0 to 13 | 49 to 62, with all 40 of thread in the stud |
| Batten: 1 at each stud, 6 x 80 | batten 18, lining 0 to 13 | 49 to 62 |
| Retaining: 1 at each stud, 6 x 100 | back 18, batten 18, lining 0 to 13 | 51 to 64 |
| Cabinet cleat to back: 4 carriage bolts M6 x 50 | head 5 deep in the cleat's wall face, cleat 13, back 18, washer, lock nut | none |

The wall cleat is fixed to the wall before the cabinet is hung, so its screws pass through it and the lining only. Pilot holes are 4 mm throughout. On a 45 mm stud the screws stand on the centre line, 22.5 from each edge; 3d is 18. Rows are 30 or more apart (5d); the top row is 43 below the bevel's mean edge (7d is 42).

The lining is counted as an empty gap that the screws must bridge.

The assessment allows panels only on the head side and gives nothing for screws driven into plywood's edge or face. So no such screw is counted anywhere: the carcass is held by its glue, the cabinet cleat by its bolts.

## Load path

`engineering/calculations/results.md` has the numbers.

1. Tools to shelf and bottom (K4 to K6), to the sides, to the back through the glue lines (K2, K3).
2. The back to the cabinet cleat through four bolts (B1 to B3), with the back bending across the cabinet (K1).
3. The cabinet cleat to the wall cleat on the bevel. Friction is ignored, so the bevel pushes the wall cleat outward as hard as it is pushed down.
4. The wall cleat to the studs through eight screws. The outward push acts above the top screw and pries the cleat about its lower edge; the top screw's head in the plywood governs (W1 to W3, 0.76). The cleat bends between and beyond the studs (W4).
5. The cabinet's top is pulled out because the load stands in front of the wall; its bottom presses on the batten (L1, L2). In LC2 the pull is 752 N against 694 N on the bevel, so the retaining screws hold the last 58 N (R1). They also hold LC4 and LC5 (R2, R3).

## Walls

**Solid timber studs only:** 45 x 70 or more, C18 or better, sound and dry, at 600 or 400 centres, lining 13 or less.

Masonry, concrete, aerated or hollow block, whether grouted or not, and steel studs are **not covered**. Revision A gave some of them values that did not check breakout, edge distance or the condition of an old wall. A fixing for them must be designed for the particular wall from the anchor's own assessment by someone competent to do it; the loads it must carry are at the end of `results.md`.

## Assumptions and limits

| ID | Assumption | How it is checked |
|---|---|---|
| A1 | Contents 20 kg, centre no more than 145 from the wall and 100 to one side. | Weighed by the user; operating guide. |
| A2 | Dynamic factor 2 on the contents; 150 N on a door; 200 N from below. Judgement, not from a standard. | T4 and T5 test part of it. |
| A3 | Studs are C18 or better: 320 kg/m3. | T1; no spinning screw. |
| A4 | The screws have the assessed values in procurement.md and 12 mm heads. | Builder checks the assessment and measures a head. |
| A5 | Plywood under a bolt head bears 2.5 N/mm2 across its thickness, as C24 does, with the factor 3.0 that EN 1995-1-1 8.5.2(2) gives washers. Birch plywood is denser. | T4. |
| A6 | The glued edge joints hold as much tension across the glue as softwood across the grain, 0.4 N/mm2 characteristic. EN 1995-1-1 gives no value for glued plywood edges. | K2 is at 0.19; T4 on every cabinet. |
| A7 | Embedment in the plywood uses 380 kg/m3, the most the assessment allows for head pull-through. | Low for birch. |

## Acceptance criteria

The cabinet is accepted for use when T1 to T5 pass on the wall it hangs on.
