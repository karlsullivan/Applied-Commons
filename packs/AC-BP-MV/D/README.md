# AC-BP-MV revision D: Moxon vise, twin-screw, clamped to a bench top

**Status: DRAFT, not build-ready.** Revision D has no independent review yet (engineering/review.md). It changes the released revision C's prices, two assumptions (A8, A11) and the construction documents, under the corrective instruction of 2 January 2027 (CHANGELOG.md). Revision C stays the released revision until D is reviewed and released.

A twin-screw vise bolted to the front of a bench. It holds a board up to 500 mm wide upright with its end 113 mm above the bench top, for sawing dovetails and tenons and planing end grain. It is made from four 700 mm lengths of 45 x 95 C24 timber, a 700 x 250 piece of 18 mm plywood, a metre of M16 class 8.8 threaded rod and standard nuts, washers and bolts. Building it needs a saw, a drill with a drill guide, Forstner bits, a chisel and a hacksaw.

| | |
|---|---|
| Work | boards up to 500 mm wide and 75 mm thick; jaws open 0 to 100 mm and skew 2.5 degrees for tapered work |
| Size | 700 mm long; base 250 mm deep; reaches 248 mm in front of the bench at full opening; jaw top 113 mm above the bench top |
| Mass | 9.2 kg |
| Fixing | two carriage bolts M10 through the bench top; the bench fixed at its back legs or 100 kg on its shelf |
| Cost | 153.08 EUR with a new plywood sheet, 79.97 EUR with the companion bench's plywood offcut; every line priced, the structural screws as a substitute with their own assessment. Estonia and Finland, retail, prices read 2026-12-10, 2026-12-28, 2026-12-29 and 2027-01-02 |
| Calculations | all checks pass (largest utilisation in the vise 0.94, the screws in the rear chop's holes; the ballasted bench 0.99); see engineering/calculations/results.md |

## Contents

- `design-basis.md`: need, what it establishes, requirements, duty, form, load path, the bench rule, assumptions, acceptance criteria.
- `pack.html` and `pack.pdf`: everything in one file, to read offline or print. They are made at release; until then revision C's are in `packs/AC-BP-MV/C`.
- `design/parameters.json`: the controlled dimensions; `design/model.json`: the parts, placed, and the geometry checks C1 to C23.
- `design/drawings/MV-001-general-arrangement.svg`, `design/cad/` (`model.scad`, `model.stl`), `design/parts.csv`, `design/model-report.md`: derived from the model.
- `materials/`: `bom.csv`, `cut-list.csv`, `stock-plan.csv`, `prices.csv` (dated sources), `tools.csv`, `procurement.md`.
- `construction/instructions.md` with step figures in `construction/figures/`.
- `engineering/`: `calculations/` (`calc.py`, `results.md`, `results.json`), `risk-assessment.md`, `review.md`.
- `commissioning/`: `acceptance-tests.md` and `test-record.csv`.
- `operation/`: operating guide and maintenance.
- `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `model.py` (the AC pack model tool) and `figures.py`.

## Changing a dimension

Edit `design/parameters.json` within its limits, then run, from this folder:

```
python3 tools/model.py . --write
python3 tools/figures.py .
python3 engineering/calculations/calc.py .
```

Every model check and every calculation must still pass. The materials files and the instructions are written by hand: update them to match.
