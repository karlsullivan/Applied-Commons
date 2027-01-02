# AC-BP-DR revision D: Timber drying rack, outdoor air-drying stack with an anchored roof

**Status: DRAFT, NOT BUILD-READY.** The design is engineered and its files agree with each other. No independent review has seen this revision; release is the maintainer's decision. It has no physical test results and no AC maturity granted. Do not build it as a finished design. The blockers are listed in `manifest.json` under `status.blockers`.

An outdoor rack for air-drying boards sawn from local spruce, pine and birch. The boards are stacked on stickers on a raised foundation of treated beams on concrete piers. A sloped steel roof is strapped down to anchors made of concrete paving flags buried beside the stack. It is roadmap item 4 of the proving ground's workshop stage: processing locally harvested timber.

| | |
|---|---|
| Stack | boards up to 3600 mm long, stack 1400 mm wide and up to 1100 mm high, on stickers at 592.5 mm; about 3.0 m3 of 25 mm boards (23 courses) |
| Size | 4400 x 1900 mm under the roof, 1818 mm high; boards 475 mm above the ground |
| Load | green boards up to 3880 kg (50 mm boards at 1000 kg/m3); roof snow 1.60 kN/m2; design wind 23 m/s |
| Mass | about 710 kg without load, of which 476 kg is concrete blocks |
| Materials | 4 lengths of treated 95 x 95 at 4800 mm; 27 lengths of 45 x 95 C18 at 3600 mm; 4 roof sheets; 28 concrete blocks; 8 straps and anchors (paving flag, M12 rod, eye nut); 40 screws 6 x 100, 12 wide-head screws 6 x 120 to 6 x 220, 48 roofing screws |
| Cost | Total 1146.78 EUR (Estonia and Finland, retail, prices checked 2026-12-29). |
| Drying | to 20% moisture: about 60 days for 25 mm boards stacked in early summer, 120 days or more if stacked in autumn (FPL-GTR-117; Estonian times to be measured) |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 1.00, SETOUT-J1-P04); see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: use, duty, assumptions, limits, acceptance criteria.
- `design/parameters.json`: the controlled dimensions. All derived files come from it.
- `design/drawings/`: DR-001 general arrangement, DR-002 parts, DR-003 foundation, roof and hold-down, DR-004 cutting plans, and the nameplate (SVG, A3).
- `design/cad/`: `drying-rack.scad` (OpenSCAD) and `drying-rack.stl` (3D model of the rack without its load).
- `okh.yml`: Open Know-How manifest.
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide with the drying schedule and moisture checks, and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic checks; `test_pack.py` proves the checks catch what they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests change together. A hand edit to any derived file fails the check.
