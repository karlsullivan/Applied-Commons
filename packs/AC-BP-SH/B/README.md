# AC-BP-SH revision B: Sawhorse pair, screwed trestle with a replaceable beam

**Status: DRAFT, NOT BUILD-READY.** The design is engineered and its files agree with each other. It has no independent review, no physical test results and no AC maturity granted yet. Do not build it as a finished design. The blockers are listed in `manifest.json` under `status.blockers`.

A pair of sawhorses for timber preparation: holding stock for marking out, crosscutting and ripping, breaking down plywood sheets, and holding assemblies too big for the bench. Each is a 900 mm beam, 700 mm high, on two splayed end frames. The beam is the wearing part: saw into it, and replace it when it is worn. It uses the same timber and plywood as the workbench, AC-BP-WB revision B, and the same make of structural screw.

| | |
|---|---|
| Size (each) | beam 900 mm long, top 700 mm above the floor; feet 497 mm apart across the beam |
| Duty (each) | 150 kg spread along the beam; 100 kg at mid-beam (a person kneeling on stock); 200 N along and 150 N across at the top |
| Mass | about 13 kg each |
| Materials (pair) | 3 lengths of 45 x 95 C24 at 3600 mm; part of 1 plywood sheet 1525 x 1525 x 18; 48 screws 5 x 45; structural screws: 24 HBS 5 x 70 and 4 HBS 5 x 90; no glue. The BOM counts the pair. |
| Cost (pair) | Total unknown: 112.05 EUR for the priced lines, plus 2 line(s) without a price (S5x70, S5x90). Estonia, retail, prices checked 2026-12-10. |
| Saw safety | no steel in the top 45 mm of the beam: a blade that cuts into it does not reach a screw |
| Stability | 45 kg on the end of the beam tips the empty sawhorse; pushed across the top, it tips at about 45 N empty |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 0.82); see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: use, duty, assumptions, limits, acceptance criteria.
- `design/parameters.json`: the controlled dimensions. All derived files come from it.
- `design/drawings/`: SH-001 general arrangement, SH-002 parts, SH-003 joints and fixings, SH-004 cutting plans (SVG, A3).
- `design/cad/`: `sawhorse.scad` (OpenSCAD), `sawhorse.stl` (3D model of one sawhorse), `plywood-parts.dxf` (gusset and web outlines and holes).
- `okh.yml`: the Open Know-How manifest. `design/drawings/nameplate.svg`: the label to fix on each sawhorse.
- `materials/`: `bom.csv` (quantities for the pair), `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results, and `accalc/`, the Applied Commons calculation library at version 1), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic checks; `test_pack.py` proves the checks catch what they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests change together. A hand edit to any derived file fails the check.
