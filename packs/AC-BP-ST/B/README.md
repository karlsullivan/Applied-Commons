# AC-BP-ST revision B: Workshop storage rack for timber, sheets and parts

**Status: RELEASED 2026-12-29 after independent review; not yet physically tested.** The design is engineered, its files agree with each other, and an independent review (pack review 11, job 1731) recommended approve; the maintainer released it. No physical test results are recorded yet: run the acceptance tests on the first build and record them in `commissioning/test-record.csv`. Limitations are listed in `manifest.json` under `status.limitations`.

One freestanding rack that holds the workshop's three kinds of stock: timber lengths on two low levels, plywood sheets on edge in a slot at the back, and tools on three slatted shelves; small parts go in Gridfinity bins on shelves that hang on a French cleat wall beside it. The rack stands on the floor, braced across the depth in every frame, and is anchored to the wall at its top rail against tipping. It is the third item in the proving ground's workshop stage (organised production), after the workbench (AC-BP-WB) and the sawhorses (AC-BP-SH), and is built from the same timber, plywood and screws.

| | |
|---|---|
| Size | 3575 mm long, 1063 mm deep, 1945 mm high; 4 frames, 3 bays |
| Timber | two levels, 95 and 500 mm above the floor, 515 mm deep; lengths up to 3600 mm; 200 kg each |
| Sheets | slot 200 mm wide for 1525 x 1525 mm sheets on edge, open at both ends; 300 kg |
| Shelves | at 950 and 1400 mm and on top (1945 mm); 5 slats each; 150 kg per shelf in each bay |
| Cleat wall | 5 cleats 1300 mm long, 200 mm apart; 4 shelves for 6 x 3 Gridfinity units, 9 kg each |
| Mass | about 241 kg empty |
| Materials | 33 lengths of 45 x 95 C24 at 3600 mm; 3 plywood sheets 1525 x 1525 x 18; 44 structural screws 5 x 45, 196 5 x 70 and 31 5 x 90 (Rotho Blaas HBS, ETA-11/0030; the 5 x 90 for the top rail and into the wall studs), 80 screws 4 x 40, 16 screws 4 x 30; PLA for the baseplates; no glue |
| Cost | Total unknown: 578.61 EUR for the priced lines, plus 3 line(s) without a price (S5x45, S5x70, S5x90). Estonia, retail, prices checked 2026-12-12. |
| Condition of use | Anchor the top rail to the wall studs before loading (timber-frame wall, studs at 600 mm). Unanchored and empty, it tips forward at about 614 N at the top shelf. |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 0.94, SETOUT-CLEAT); see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: use, duty, assumptions, limits, acceptance criteria.
- `design/parameters.json`: the controlled dimensions. All derived files come from it.
- `design/drawings/`: ST-001 general arrangement, ST-002 parts, ST-003 joints and fixings, ST-004 cutting plans, ST-005 cleat wall and Gridfinity shelf (SVG, A3), and the nameplate.
- `design/cad/`: `storage-rack.scad` (OpenSCAD), `storage-rack.stl` (3D model), `plywood-parts.dxf` (back panel outline and holes), `cleat-wall.scad` and `cleat-wall.stl` (cleat wall with shelves).
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `okh.yml`: Open Know-How manifest.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic checks; `test_pack.py` proves the checks catch what they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests change together. A hand edit to any derived file fails the check.
