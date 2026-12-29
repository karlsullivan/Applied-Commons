# AC-BP-TC revision B: wall-hung tool cabinet on a French cleat

**Status: DRAFT, not independently reviewed, not built.** Do not hang it over people or load it until it has been released. Limitations are in `manifest.json` under `status.limitations`.

A lockable birch plywood cabinet for 20 kg of hand tools, hung on a 45 degree cleat that is screwed to two timber studs, and held down by two screws so that it cannot be knocked off.

| | |
|---|---|
| Size | 700 wide, 410 high, 218 out from the wall (without the padlock and its eyes); inside 664 x 164 x 364 with one shelf |
| Contents | 20 kg |
| Mass | 13.2 kg, and 2.1 kg of cleat and batten on the wall |
| Wall | solid timber studs, 45 x 70 or more, at 600 or 400 centres, behind 13 mm of lining or less. No other wall |
| Fixing | ten structural screws 6 x 80 and two 6 x 100, with an ETA |
| Cost | 103.26 EUR for the priced lines, plus 4 lines without a price (S6x80E, S6x100E, HINGE, S4x16). Estonia, retail, read 2026-12-10 to 2026-12-29 |
| Calculations | all checks pass; the wall screws are at 0.76, the shelf's sag at 0.99 of its limit (engineering/calculations/results.md) |

## Contents

- `design-basis.md`: use, loads, form, fixings, load path, walls, assumptions.
- `design/`: `parameters.json` (controlled sizes), `model.json` (parts and geometry checks C1 to C16), and the drawings (TC-001 arrangement, TC-002 section through the cleats), CAD, parts list and report made from them.
- `materials/`: BOM, cut list, stock plan, prices with sources, tools, procurement.
- `construction/instructions.md` and its figures.
- `engineering/`: calculations, risk assessment, review record.
- `commissioning/`: acceptance tests, with a proof load for every installation.
- `operation/`, `economics/`, `evidence/`, `sources/`, `ATTRIBUTION.md`, `CHANGELOG.md`, `LICENSE.md`.
- `tools/`: `model.py` (the AC pack model tool) and `figures.py`.

## Changing a size

Edit `design/parameters.json`, then run from this folder:

```
python3 tools/model.py . --write
python3 tools/figures.py .
python3 engineering/calculations/calc.py .
```

Every check must pass. The materials files and the instructions are written by hand: update them to match.
