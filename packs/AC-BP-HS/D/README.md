# AC-BP-HS revision D: Shaving horse with a foot-operated swinging clamp

**Status: DRAFT, not released for construction.** Revision D changes the documentation of released revision C only: the instructions in the current assembly format with a drawing for every step, and the narrow calculation margins set out with the values at which they reach their limits (`engineering/calculations/results.md`). No part, dimension, price or calculated value changed. It has no independent review and no physical test yet; revision C is the released revision. Limitations: `manifest.json`, `status.limitations`.

A bench you sit astride to shave wood with a drawknife or spokeshave. Pushing a bar with your feet swings a frame that clamps the work under a crossbar, leaving both hands on the tool. It is the English form of the shaving horse, made from one size of construction timber.

| | |
|---|---|
| Work | 5 to 95 mm thick; up to about 170 mm wide; any length that balances |
| Hold | at least 260 N at a foot push of 350 N, with friction 0.3 |
| Size | 1270 x 500 mm, 840 mm high; seat 450 mm; about 21 kg |
| User | one, at most 120 kg |
| Materials | 3 lengths of 45 x 95 C24 at 4200 mm; 62 screws 6 x 80; one M12 and one M10 rod, 1 m each |
| Cost | Total 102.47 EUR (Estonia and Finland, retail, prices checked 2026-12-29). |
| Calculations | all checks pass; largest utilisation 0.99 (SETOUT-ARM-EDGE); engineering/calculations/results.md |

## Contents

- `pack.html`: the whole pack in one file, to read offline or print. `pack.pdf` is printed from it at release.
- `design-basis.md`; `design/parameters.json`: the controlled dimensions, from which every derived file comes.
- `design/drawings/`: HS-001 general arrangement, HS-002 parts, HS-003 joints and clamp, HS-004 cutting plan, nameplate. `design/cad/`: OpenSCAD and STL.
- `materials/`: BOM, cut list, stock plan, dated prices, tools, procurement.
- `construction/instructions.md`: twelve steps, each with its drawing in `construction/figures/`.
- `engineering/`: calculations, risk assessment, review record.
- `commissioning/`: acceptance tests and blank test record. `operation/`: operating guide, maintenance.
- `tools/`: `build.py` regenerates the derived files, `check.py` checks them, `test_pack.py` tests the checks.

To change a dimension, edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`.
