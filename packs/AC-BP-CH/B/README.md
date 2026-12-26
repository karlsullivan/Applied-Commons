# AC-BP-CH revision B: Mobile chicken house: floorless, on skids, roll-away nests

**Status: DRAFT, NOT BUILD-READY.** The design is engineered and its files agree with each other. It has no independent review, no physical test results and no AC maturity granted yet. Do not build it as a finished design. The blockers are listed in `manifest.json` under `status.blockers`.

A floorless mobile house for 50 laying hens. It stands on two treated timber skids and is towed to fresh grass every week or two by a compact tractor or ATV, so droppings spread over the pasture and the parasite cycle on the ground under the house is broken. Roll-away nests on the low side let eggs roll into a covered channel that is emptied from outside without entering the house. Perches over the open ground, a pop hole with a sliding door in guides that also take a bought automatic opener, a rear door for cleaning, eave vents and a hinged 12.7 mm mesh apron against digging predators. Grazing-season house: winter use is a maintainer decision (design-basis.md).

| | |
|---|---|
| Size | house 4300 x 2400 mm, skids 4800 mm long; eaves 1500 and 2000 mm; 2292 mm high overall; roof 12.7 deg |
| Flock | 50 hens at 5.99 hens/m2 (8.34 m2 inside, limit 6); 5 perches, 10.2 m; 8 roll-away nests; pop hole 450 x 450; vents 1.22 m2 |
| Loads | snow s_k 2 kN/m2 (roof 1.60); wind v_b,0 23 m/s, peak pressure 0.49 kN/m2; both to confirm against the Estonian national annexes |
| Anchoring | 4 ground screw anchors with ratchet straps, each proof-loaded when set to 6.7 kN (1.25 x the design tension 5.3 kN); unanchored, the empty house can move in gusts of about 14 m/s |
| Mass | about 571 kg empty; pull to start on wet grass about 5.7 kN |
| Materials | treated 45x195 skids and sills, treated 95x95 posts, treated 45x95 bottom rails; C24 45x145 rafters and 45x95 framing; 9 birch plywood sheets 1525 x 1525 x 18; trapezoidal steel sheet; mesh, steel straps, bolts, screws; no CCA |
| Cost | Total unknown: 1418.52 EUR for the priced lines, plus 21 line(s) without a price (SHEET, MESH13, STRAP40, FLAT60x8, H5x45, S6x160, CS5x40, RS48x35, B10x200, B12x130, SHACKLE, ANCHOR, RATCHET, HINGE, HASP, NESTPAD, FILLER, STAPLE, PEG, CORD, PAINT). Estonia, retail, prices checked 2026-12-12. |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 0.84, GUSSET-POST); see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: use, flock rules, loads, assumptions, limits, acceptance criteria, maintainer decisions.
- `design/parameters.json`: the controlled dimensions and rules. All derived files come from it.
- `design/drawings/`: CH-001 general arrangement, CH-002 parts, CH-003 frames, walls and roof, CH-004 roll-away nest unit, perches and doors, CH-005 joints, fixings and anchoring, CH-006 cutting plans (SVG, A3); `nameplate.svg`.
- `design/cad/`: `chicken-house.step` (one solid per part), `chicken-house.scad`, `chicken-house.stl`, `plywood-parts.dxf`.
- `okh.yml`: Open Know-How manifest; `design/drawings/nameplate.svg`: the nameplate.
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results, and `accalc/`, the Applied Commons calculation library at version 1), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic checks; `test_pack.py` proves the checks catch what they are meant to catch.

## Changing the flock size or a dimension

Edit `design/parameters.json` (flock 20 to 60 hens), then run `python3 tools/build.py` and `python3 tools/check.py`. The house length, frames, nests, perches, drawings, cut list, BOM, CAD, calculations and instructions change together. A hand edit to any derived file fails the check.
