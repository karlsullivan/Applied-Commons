# AC-BP-WB revision B: Timber workbench, screwed construction-timber frame

**Status: RELEASED 2026-12-18 after independent review; not yet physically tested.** The design is engineered, its files agree with each other, and an independent review recommended release; the maintainer released it. No physical test results are recorded yet: run the acceptance tests on the first build and record them in `commissioning/test-record.csv`. Limitations are listed in `manifest.json` under `status.limitations`.

A general-purpose workshop bench, 1200 x 600 mm and 900 mm high. It is built from one timber section (planed C24 spruce 45 x 95 mm) and one sheet of 18 mm birch plywood, with screws and wood glue. Braces at the back and both ends hold it square; the front is open. Building it needs a saw, a drill/driver and clamps. It was the first Applied Commons pack made to the Rev 2 package structure.

| | |
|---|---|
| Size | 1200 x 600 x 900 mm (top 18 mm plywood; shelf top 250 mm above the floor plus 18 mm) |
| Duty | 200 kg spread over the top; 100 kg on a 200 mm patch; 300 N pushing along, 150 N across |
| Mass | about 44 kg |
| Materials | 5 lengths of 45 x 95 C24 at 3600 mm; 1 plywood sheet(s) 1525 x 1525 x 18; 44 structural screws HBS 5 x 90, 24 screws 5 x 70, 46 screws 5 x 45; D3 wood glue |
| Cost | Total unknown: 143.35 EUR for the priced lines, plus 2 line(s) without a price (S5x90, GLUE-D3). Estonia, retail, prices checked 2026-12-10. |
| Stability | 750 N down on the edge does not tip it (EN 527-2:2016, by calculation). Pushed across the top, the empty bench tips at about 104 N. |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 0.80); AC calculation library version 1; see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: duty, assumptions, limits, acceptance criteria.
- `design/parameters.json`: the controlled dimensions. All derived files come from it.
- `design/drawings/`: WB-001 general arrangement, WB-002 parts, WB-003 joints and fixings, WB-004 cutting plans (SVG, A3), and the nameplate for the built bench.
- `design/cad/`: `workbench.scad` (editable OpenSCAD), `workbench.stl` (3D model), `panels.dxf` (plywood outlines and holes).
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results, and `accalc/`, the AC calculation library it uses), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `okh.yml`: Open Know-How manifest.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic gate checks; `test_pack.py` proves the checks catch the failures they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests all change together. A hand edit to any derived file fails the check.
