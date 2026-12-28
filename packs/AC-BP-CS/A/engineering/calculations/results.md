# Calculations: AC-BP-CS revision A

Digital checks only; they do not replace the physical tests in commissioning/acceptance-tests.md.
Parameters sha256 (12): `86cd82d59e7e`. Calculation library: accalc v3.

## Checks

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | runner width leaves at least 0.05 mm side clearance in the slot | 9.9 mm | 10 mm | 0.990 | yes |
| S2 | runner thickness leaves at least 0.5 mm below it in the slot | 11.5 mm | 12 mm | 0.958 | yes |
| S3 | the fence adjusting slot takes the correction for a 5 mm/m fence error | 0.729 mm | 10 mm | 0.073 | yes |
| S4 | the five-cut test board is long enough for the method | 200 mm | 600 mm | 0.333 | yes |
| S5 | a knob-clamped length stop resists the work's side push with the safety factor | 225 N | 562 N | 0.400 | yes |
| S6 | the guard stud preload is within the epoxied nut's assumed uplift (assumption A3) | 625 N | 1.2e+03 N | 0.521 | yes |
| S7 | the hold-down block's bearing pressure on the work is low | 0.26 N/mm2 | 14.5 N/mm2 | 0.018 | yes |
| S8 | the guard arm cap's bending and deflection under the hold-down force | 2.89 N/mm2 | 22.5 N/mm2 | 0.129 | yes |
| S9 | the guard reaction block's through-bolts keep the block clamped to the fence | 3.75e+04 Nmm | 1.37e+05 Nmm | 0.273 | yes |
| S10 | a stop plate registers the full work thickness | 45 mm | 60 mm | 0.750 | yes |

Notes:
- runner 9.85 mm in a 10.0 mm slot
- runner 11.00 mm in a 12.0 mm slot; the runner never bears on the slot floor
- 5 mm/m gives 0.729 mm at the adjusting screw (arm 350 mm); the slot takes 10.0 mm each way
- the worked example measures over 600 mm; the method needs 200 mm or more
- 3 N m on M8 gives 1875 N preload and 562 N slip resistance (mu 0.15, 2 faces)
- 1 N m on M8 gives 625 N; assumed uplift resistance 1200 N - confirm by review and test T6
- 625 N over a 40 x 60 mm block; C24 f_c,0,d = 14.5 N/mm2
- 625 N at 15 mm from the block: stress 2.89 N/mm2, deflection 0.004 mm
- 37500 N m at the fence; bolt preload 4167 N over 33 mm spacing gives 137500 Nmm
- work up to 45 mm thick; the plate stands 60 mm above the base

Governing check: S1 at 0.990.

Worked example (five-cut): {"mm_per_m": 2.0833333333333335, "deg": 0.11936603462520555, "move_mm": 0.7291666666666666}

Mass estimate: 5.5 kg (plywood 12.2 kg/m2, C24 420 kg/m3, plus 0.5 kg hardware).

## Assumptions

- A1: the saw section of design/parameters.json holds reference placeholders; the builder measures the saw and re-runs this file and tools/model.py before building.
- A2: the torque-preload relation T = K F d with K = 0.2 for plain dry steel threads; hand-tightened knobs scatter widely, so the checks use a low torque and a low friction coefficient.
- A3: the epoxied M8 nut in the plywood arm cap resists 1200 N uplift (parameters.json materials.insert_uplift_assumed_N); this is an assumption, not a tested value: the independent review and physical test T6 must confirm it.
- A4: the guard through-bolts are tightened to 5 N m; the joint is checked as staying clamped, so friction at the block-fence interface is not needed for S9.
- A5: runners of hardwood are fitted in the season of use; PE-UHMW bar is the alternative for a stable fit. A timber runner moves with humidity.
- A6: the five-cut test board is turned the same way between cuts with the same edge to the fence, and is at least 200 mm between the measurements.
- A7: plywood strengths use the weaker direction of the Metsä Wood formwork data; C24 values from EN 338:2016 Table 1.
