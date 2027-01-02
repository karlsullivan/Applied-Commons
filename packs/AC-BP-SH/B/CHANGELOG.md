# Change log

## Revision B (draft, 2026-12-17)

- Structural screws: the 5 x 70 screws at the cleats and spreaders and the 6 x 100 screws at the stretcher are now Rotho Blaas HBS 5 x 70 and 5 x 90 with an ETA (ETA-11/0030). Revision A took the withdrawal capacity of its 5 mm screws from EN 1995-1-1 8.7.2, which the calculation library does not apply below 6 mm; the values now come from the ETA. The stretcher counterbore is 50 mm deep, so the 5 x 90 thread lies wholly in the stretcher. Counterbores are 12 mm across, for the 10 mm HBS head.
- The calculations use the Applied Commons calculation library (accalc, version 1), copied into `engineering/calculations/accalc`. The manifest follows pack contract 0.2; the design basis has a requirements table, and the instructions list the skills needed and the quality-control hold points.
- Reviews 4 and 6 of revision A (both approve):
  - SH-003 gives the steel-free depth as required (45 mm) and as built (50 mm).
  - The push limits are worded per direction.
  - The BOM is stated to count the pair.
  - The web screw spacing is dimensioned.
  - The shear cracking factor is cited to EN 1995-1-1 6.1.7(2), eq. (6.13a).
- AC-BP-WB revision B is cited for the material values and service class only, not for a screw model. Text tied to one site has been removed.

## Revision A (draft, 2026-12-12)

- First issue. A pair of trestle sawhorses of 45 x 95 C24 and 18 mm birch plywood, screwed, with a replaceable beam kept free of steel in its top 45 mm.
- Every derived file is generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- Open: independent review; physical build and tests.
