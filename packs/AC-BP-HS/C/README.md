# AC-BP-HS revision C: Shaving horse with a foot-operated swinging clamp

**Status: RELEASED 2026-12-30 after independent review; not yet physically tested.** An independent review recommended release (engineering/review.md) and the maintainer released it. Run the acceptance tests on the first build and record them in `commissioning/test-record.csv`. Limitations: `manifest.json`, `status.limitations`.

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

- `pack.html` and `pack.pdf`: the whole pack in one file, to read offline or print.
- `design-basis.md`; `design/parameters.json`: the controlled dimensions, from which every derived file comes.
- `design/drawings/`: HS-001 general arrangement, HS-002 parts, HS-003 joints and clamp, HS-004 cutting plan, nameplate. `design/cad/`: OpenSCAD and STL.
- `materials/`: BOM, cut list, stock plan, dated prices, tools, procurement.
- `construction/instructions.md` with step figures.
- `engineering/`: calculations, risk assessment, review record.
- `commissioning/`: acceptance tests and blank test record. `operation/`: operating guide, maintenance.
- `tools/`: `build.py` regenerates the derived files, `check.py` checks them, `test_pack.py` tests the checks.

To change a dimension, edit `design/parameters.json`, then run `python3 tools/build.py` and `python3 tools/check.py`.
