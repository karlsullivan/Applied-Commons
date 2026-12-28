# Calculation library

Tested engineering methods shared by the AC build packs (`accalc`, plain Python, no dependencies). The method index, with each method's basis, units, assumptions, limits and status, is [METHODS.md](METHODS.md).

## Use in a pack

A pack must work offline, so a new pack revision copies `accalc/` into `engineering/calculations/accalc/` and names the library version (`accalc.VERSION`) in its manifest. Its `calc.py` imports from that copy. A released revision keeps the copy it was built with.

Use a library method where one exists; do not re-derive it in `calc.py`. When a pack needs a method the library lacks, add it here with its record, a worked example and a test, then use it.

## Tests

    python3 calc/tests/test_worked_examples.py
    python3 calc/tests/test_methods.py
    python3 calc/tests/test_pack_regression.py

or `python3 -m pytest calc/tests`. The regression test loads every pack revision's own `calc.py` and checks that the library gives the same results.

A method's status says what has been done to it. "Regression-tested" means it reproduces the pack code it replaced, not that it has been independently checked.

## Changes

| Version | Date | Change |
|---|---|---|
| 3 | 2026-12-28 | Saw-side workshop family (`workshop.py`: support height, mitre-slot runner, five-cut squaring, tube roller, friction clamp, tipping margin, and the family's common materials); stock and costing (`stock.py`: cutting plans for lengths and sheets, BOM pricing with unknowns reported); drawing generation from a pack model (`drawing.py`: dimensioned views, isometric and exploded views, cutting plans, nameplates; no method records). The version 2 methods compute as before. |
| 2 | 2026-12-18 | Titles, equations and executable worked examples for every method (`explained.py`); ten aquaculture and aquaponics methods (`aquaculture.py`). The version 1 methods compute as before. Packs built on version 1 keep their copies. |
| 1 | 2026-12-17 | First issue: the methods used by AC-BP-CH A, DR A and B, PB A, SH A, ST A and B, WB A. Differences from the pack code: `kh` is 1 at depths of 150 mm or more; `wall_cpe` follows EN 1991-1-4 Table 7.1 up to h/d = 5; `screw_withdrawal` refuses screws under 6 mm and threads under 6 d unless extrapolation is allowed. |
