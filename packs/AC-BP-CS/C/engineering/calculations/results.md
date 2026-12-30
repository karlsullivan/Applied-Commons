# Calculations: AC-BP-CS revision C

Written by `calc.py` from `design/parameters.json` (sha256 `d46e1e8fdaba`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the adjusting slot takes the correction for a fence 5 mm/m out | 2.5 mm | 4 mm | 0.62 | yes |
| S2 | the fence does not slip on the base when pushed at one end | 315 N | 375 N | 0.84 | yes |
| S3 | the fence stays tight on the base under the hold-downs | 781.2 N | 1875 N | 0.42 | yes |
| S4 | the washer on the foot does not crush the timber, over the adjusting slot | 1875 N | 2847 N | 0.66 | yes |
| S5 | the base's plywood holds the bolt's washer | 1875 N | 3221 N | 0.58 | yes |
| S6 | the screws from fence to foot hold the hold-downs' pull | 376.7 N | 726.9 N | 0.52 | yes |
| S7 | the bracket stays tight on the fence | 234.4 N | 3750 N | 0.06 | yes |
| S8 | the bracket's washers do not crush the timber | 1875 N | 2019 N | 0.93 | yes |
| S9 | friction holds the bracket up, without the bolts bearing on the timber | 468.8 N | 750 N | 0.62 | yes |
| S10 | the T-nut does not pull into the bracket | 468.8 N | 1223 N | 0.38 | yes |
| S11 | the pad does not mark the work | 312.5 N | 2769 N | 0.11 | yes |
| S12 | the length stop does not slip along the fence | 225 N | 562.5 N | 0.40 | yes |
| S13 | the length stop does not turn: its two bolts bear on the slot | 288.8 N | 4477 N | 0.06 | yes |
| S14 | the travel stop holds the pushed sled | 225 N | 300 N | 0.75 | yes |
| S15 | the bridge alone carries the sled lifted by one end, after the kerf is cut | 4.867 N/mm2 | 16.62 N/mm2 | 0.29 | yes |
| S16 | the fence does not break when pushed at its end | 0.9804 N/mm2 | 16.62 N/mm2 | 0.06 | yes |
| S17 | a hand leaning on the cover does not press it onto the blade | 5.761 mm | 33 mm | 0.17 | yes |
| S18 | the cover does not yield | 12.9 N/mm2 | 60 N/mm2 | 0.21 | yes |
| S19 | the sled does not tip off the table's front edge when drawn back for the widest work | 1.5 - | 2.797 - | 0.54 | yes |

Governing: S8 at 0.93.

## Basis of each check

- **S1:** an offcut 12 mm wider at one end over 600 mm is 5 mm/m; the fence moves 2.50 mm at the adjusting bolt, 500 mm from the pivot.
- **S2:** 225 N at the fence's end puts 315 N on the nearer bolt; 3 N m gives 1875 N preload and friction 0.2 on one face. The two lock screws are not counted.
- **S3:** 0.5 N m on the knob gives 312 N on the work, 162.5 mm in front of the foot's rear edge; the bolt is 65 mm from it and takes 781 N; compared with the bolt's preload.
- **S4:** the larger of the preload and 1.5 times the hold-down's pull; M10 large washer 30 mm, less the slot: 548 mm2 at 3 f_c,90.
- **S5:** under the base, in the counterbore; softwood's f_c,90 used for the birch plywood, which is stronger.
- **S6:** both hold-downs, 1.5 times 312 N, 67.5 mm from the joint; screws 28 mm below the foot's top edge; six of ten counted (A7). Withdrawal 1713 N, head 727 N (design).
- **S7:** the bracket's pull about its top edge, 30 mm above the bolts, against the two bolts' preload.
- **S8:** M8 large washer 24 mm at 3 f_c,90; the preload governs.
- **S9:** 1.5 times the hold-down force against friction 0.2 under two bolts at 1875 N each.
- **S10:** flange 20 mm (A6), pushed up against the bracket's underside.
- **S11:** 40 x 40 mm pad on softwood, f_c,90.
- **S12:** two bolts at 3 N m; friction 0.15 on one face each.
- **S13:** the push at the base's level, 77 mm below bolts 60 mm apart; embedment across the grain, EN 1995-1-1 (8.31) to (8.33).
- **S14:** two F-clamps at 1000 N (A4), friction 0.15 under the block only.
- **S15:** 225 N at 300 mm from the kerf; 43 mm of timber left above it; the fence is not counted.
- **S16:** 200 mm past the bolt; the fence without its foot, less the stop's slot.
- **S17:** 100 N in the middle of 215 mm; 10 mm kept in hand.
- **S18:** the same load, times 1.5.
- **S19:** 10.2 kg with its centre 178 mm from the trailing edge, table edge at 156 mm; 20 N of hands on the fence; the work's own weight, which helps, is left out.

## Results used elsewhere

- Runner for the reference slot: 18.85 x 8.50 mm.
- Mass 10.2 kg, centre of mass 178 mm from the trailing edge.
- At the travel stop the blade reaches 76.5 mm behind the fence face at the base's top.
- Five-cut example: 5.00 mm/m, move the adjusting end 2.50 mm.

## Assumptions

- A1: the values under saw in design/parameters.json are references. The builder measures the saw, replaces them and runs tools/model.py and this file before cutting.
- A2: preload follows T = K F d with K = 0.2. Hand torque scatters widely: tests T4 to T6 check what the clamps hold.
- A3: friction 0.2 between wood faces and 0.15 between steel and wood, the low end of the usual ranges.
- A4: each F-clamp on the travel stop presses with 1000 N or more. Test T3 pushes against it.
- A5: the structural screws give f_ax,k 11 N/mm2 or more, f_head,k 10.5 N/mm2 or more in softwood at 350 kg/m3, and 7.9 kN in tension. Confirm them in the assessment of the screw bought.
- A6: the T-nut's flange is 20 mm or more across.
- A7: the six fence screws nearest the hold-downs carry the hold-down force; the glue and the other four are not counted.
- A8: polycarbonate values are typical ones for solid sheet, not a maker's.
