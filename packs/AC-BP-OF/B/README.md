# AC-BP-OF revision B: Table-saw outfeed and assembly bench

**Status: DRAFT, NOT BUILD-READY.** The design is engineered and its files agree with each other. Its one independent review asked for corrections, made but not reviewed; it has no physical test results and no AC maturity granted yet. Do not build it as a finished design. The blockers are listed in `manifest.json` under `status.blockers`.

A bench that stands behind a table saw and takes the work as it leaves the blade, then serves as the assembly table. Its top sits 2 mm below the saw table, set with six levelling feet, and is split into 3 plywood panels so that the mitre gauge's bar and sled runners pass through 2 gaps in line with the saw's mitre slots. It reaches 1310 mm from the blade spindle, past the 1200 mm HSE asks of a take-off table. Frame, joints and stock are those of the workbench AC-BP-WB revision C: planed C24 spruce 45 x 95 mm, 18 mm birch plywood, structural screws and wood glue; a middle leg in each end frame carries a centre rail under the top. Building it needs a circular saw, a jigsaw, a drill/driver and clamps.

Before cutting, measure your saw and set four values in `design/parameters.json` (the `value` of each): the table's height (`saw_table_height`), where the blade sits along the bench (`blade_x`), the mitre slots' offsets from the blade (`slot_offsets`, comma-separated, left of the blade negative, or none) and the distance from the blade's spindle to the table's rear edge (`spindle_to_saw_rear`). Then rebuild (below). The values shipped are placeholders for a saw with its table at 900 mm and slots -150 and +150 mm from the blade. engineering/calculations/results.md, "Saw compatibility", lists the table heights, blade positions and slot patterns this revision accepts, the least spindle distance and the deepest runner.

| | |
|---|---|
| Size | 1550 x 1000 x 898 mm: the saw table's 900 mm less 2 mm; top 18 mm plywood in 3 panels with 32 mm gaps at 550 and 850 mm from its left end |
| Duty | 200 kg spread over the top; 100 kg on a 200 mm patch, also beside a gap; 300 N pushing along, 150 N across |
| Take-off reach | 1310 mm from the blade spindle: 300 mm spindle to the saw's rear edge, 10 mm gap, 1000 mm bench (HSE: at least 1200 mm) |
| Mass | about 78 kg: a two-person lift |
| Materials | 8 lengths of 45 x 95 C24 at 3600 mm; 2 plywood sheets 1525 x 1525 x 18; 56 structural screws 5 x 90 (HBS or FPF II), 36 screws 5 x 70, 84 screws 5 x 45; D3 wood glue; 6 M10 levelling feet and T-nuts |
| Cost | Total 323.34 EUR (Estonia, Finland, Ireland, retail, prices checked 2027-01-02; FOOT-M10 an evidenced estimate). |
| Stability | 750 N down on the edge does not tip it (EN 527-2:2016, by calculation). Pushed across the top, the empty bench tips at about 318 N. |
| Calculations | all strength, stiffness and stability checks pass (largest utilisation 0.92); AC calculation library version 1; see engineering/calculations/results.md |

## Contents

- `pack.html`: everything below in one file that opens offline.
- `design-basis.md`: duty, assumptions, limits, acceptance criteria, and what the bench makes possible.
- `design/parameters.json`: the controlled dimensions, your saw's measurements among them. All derived files come from it.
- `design/drawings/`: OF-001 general arrangement, OF-002 parts, OF-003 joints and fixings, OF-004 cutting plans (SVG, A3), and the nameplate.
- `design/cad/`: `outfeed.scad` (editable OpenSCAD), `outfeed.stl` (3D model), `panels.dxf` (plywood outlines and holes).
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures.
- `engineering/`: `calculations/` (`calc.py`, results, and `accalc/`, the AC calculation library it uses), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `okh.yml`: Open Know-How manifest.
- `tools/`: `build.py` regenerates every derived file; `check.py` runs the deterministic gate checks; `test_pack.py` proves the checks catch the failures they are meant to catch.

## Changing a dimension

Edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`. The drawings, cut list, stock plan, BOM, CAD, calculations, instructions and tests all change together. The build refuses a saw position that would put a gap over an end frame or leave a panel narrower than 200 mm. A hand edit to any derived file fails the check.
