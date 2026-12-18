# AC-BP-PB revision B: Seed propagation bench, slatted, for a greenhouse or polytunnel

**Status: RELEASED 2026-12-18 after independent review; not yet physically tested.** The design is engineered, its files agree with each other, and an independent review recommended release; the maintainer released it. No physical test results are recorded yet: run the acceptance tests on the first build and record them in `commissioning/test-record.csv`. Limitations are listed in `manifest.json` under `status.limitations`.

A bench for raising seedlings in seed trays and module trays in a greenhouse or polytunnel. The top is 15 slats with 26.8 mm gaps, so water drains through and air moves under the trays. It stands 850 mm high, a working height for pricking out and watering, and is built for daily wetting: pressure-treated timber, stainless screws, feet on slabs. The tray sizes set the top (table below). It serves the seedling-nursery enterprise (AC library ENT09).

| | |
|---|---|
| Size | top 1800 x 780 mm, 850 mm above the floor; feet 650 mm apart across the bench |
| Tray fit | 14 x standard seed tray; 30 x half seed tray; 6 x module tray 31 x 53; 4 x crate or tray 60 x 40 |
| Duty | 100 kg/m2 of wet trays over the whole top (140 kg); 100 kg at any one point; 200 N along and 100 N across at the top |
| Service | service class 3 (EN 1995-1-1): wetted daily, humid air |
| Mass | about 58 kg (dry timber; more when the treated timber is new and wet): a two-person lift |
| Materials | 9 lengths of pressure-treated 45 x 95, graded C18 or better, at 4200 mm; 132 stainless A2 screws 5 x 80; end-grain preservative; 4 slabs |
| Cost | Total unknown: 190.14 EUR for the priced lines, plus 2 line(s) without a price (PRES-END, SLAB400). Estonia, retail, prices checked 2026-12-12 to 2026-12-17. The total is for ungraded timber, whose price may exclude VAT; graded timber is the buyer's to source (materials/procurement.md). |
| Stability | empty, it tips at about 218 N pushed across the top; 291 kg pressed on the front edge tips it |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 0.94, RAIL-POINT); see engineering/calculations/results.md |

## Tray fit

| Tray | Size (mm) | Fit on the top | Layout |
|---|---|---|---|
| Standard seed tray | 375 x 230 | 14 | 7 along x 2 across, the 230 mm side along the bench |
| Half seed tray | 230 x 170 | 30 | 10 along x 3 across, the 170 mm side along the bench |
| Module tray 31 x 53 | 530 x 310 | 6 | 3 along x 2 across, the 530 mm side along the bench |
| Crate or tray 60 x 40 | 600 x 400 | 4 | 4 along x 1 across, the 400 mm side along the bench |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: use, duty, assumptions, limits, acceptance criteria.
- `design/parameters.json`: the controlled dimensions and tray sizes. All derived files come from it.
- `design/drawings/`: PB-001 general arrangement, PB-002 parts, PB-003 joints and fixings, PB-004 cutting plans (SVG, A3), and `nameplate.svg`.
- `design/cad/`: `bench.scad` (OpenSCAD) and `bench.stl` (3D model). No sheet material, so no DXF.
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results, and `accalc/`, the Applied Commons calculation library at version 1), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `okh.yml`: Open Know-How manifest. Standards: `ac-build-pack-docs`, `ac-transport-dimensions`.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic checks; `test_pack.py` proves the checks catch what they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests change together. A hand edit to any derived file fails the check.
