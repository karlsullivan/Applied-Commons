# AC-BP-WB revision A: Timber workbench, screwed construction-timber frame

**Status: DRAFT, NOT BUILD-READY.** The design is engineered and its files agree with each other. It has no independent review, no physical test results and no AC maturity granted yet. Do not build it as a finished design. The blockers are listed in `manifest.json` under `status.blockers`.

A general-purpose workshop bench, 1200 x 600 mm and 900 mm high. It is built from one timber section (planed C24 spruce 45 x 95 mm) and one sheet of 18 mm birch plywood, with screws and wood glue. Building it needs a saw, a drill/driver and clamps. It is the first item in the proving ground's workshop stage, and the first Applied Commons pack made to the Rev 2 package structure.

| | |
|---|---|
| Size | 1200 x 600 x 900 mm (top 18 mm plywood; shelf top 250 mm above the floor plus 18 mm) |
| Duty | 200 kg spread over the top; 100 kg on a 200 mm patch; 300 N pushing along, 150 N across |
| Mass | about 39 kg |
| Materials | 4 lengths of 45 x 95 C24 at 3600 mm; 1 plywood sheet(s) 1525 x 1525 x 18; 56 screws 6 x 100, 24 screws 5 x 70, 46 screws 5 x 45; D3 wood glue |
| Cost | Total unknown: 147.70 EUR for the priced lines, plus 2 line(s) without a price (GLUE-D3, WALLFIX). Estonia, retail, prices checked 2026-12-10. |
| Condition of use | Fix it to a wall or floor, or keep at least 51 kg on the shelf. The empty, unfixed bench tips over when pushed across the top with about 98 N. |
| Calculations | all strength and stiffness checks pass (largest utilisation 0.74); see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: duty, assumptions, limits, acceptance criteria.
- `design/parameters.json`: the controlled dimensions. All derived files come from it.
- `design/drawings/`: WB-001 general arrangement, WB-002 parts, WB-003 joints and fixings, WB-004 cutting plans (SVG, A3).
- `design/cad/`: `workbench.scad` (editable OpenSCAD), `workbench.stl` (3D model), `panels.dxf` (plywood outlines and holes).
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic gate checks; `test_pack.py` proves the checks catch the failures they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests all change together. A hand edit to any derived file fails the check.
