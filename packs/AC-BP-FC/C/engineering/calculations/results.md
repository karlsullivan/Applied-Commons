# Calculations: AC-BP-FC revision C

Written by `calc.py` from `design/parameters.json` (sha256 `5adab8d34f6c`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the shaft holds at the bearing beside the wheel | 198 N/mm2 | 409 N/mm2 | 0.48 | yes |
| S2 | the shaft holds at the wheel's cross pin | 249 N/mm2 | 409 N/mm2 | 0.61 | yes |
| S3 | the shaft holds at the drum's cross pin | 368 N/mm2 | 409 N/mm2 | 0.90 | yes |
| S4 | the cross pins are not cut | 2.18e+03 N | 4.77e+03 N | 0.46 | yes |
| S5 | the drum's groove holds the pin | 8.34 N/mm2 | 16 N/mm2 | 0.52 | yes |
| S6 | the wheel's groove holds the pin | 8.34 N/mm2 | 31.8 N/mm2 | 0.26 | yes |
| S7 | the plastic bearings carry shaft and jam | 2.15 N/mm2 | 5 N/mm2 | 0.43 | yes |
| S8 | one tooth holds when a stone jams it | 1.18e+03 Nmm | 2.68e+03 Nmm | 0.44 | yes |
| S9 | it does not tip while someone cranks | 1.31e+05 Nmm | 1.55e+05 Nmm | 0.84 | yes |
| S10 | the shaft holds under a jammed ring | 265 N/mm2 | 409 N/mm2 | 0.65 | yes |

Governing: S3 at 0.90.

## Basis of each check

- **S1:** 225 N on the grip, 168 mm outside the bearing.
- **S2:** hole of 5 taken off.
- **S3:** 29273 Nmm of bending there, the worst of a jam at any ring (here 75 from the drum's middle, on the pin's side) with the grip pushing either way; hole taken off; with the jam at the middle 21458 Nmm.
- **S4:** M5 A4-70, cut at both sides of the shaft.
- **S5:** 34875 Nmm over a pin of 60.
- **S6:** the clamping of the nut not counted.
- **S7:** 381 N from the grip and 479 of the 591 N at the teeth, jammed at the ring next to the wheel.
- **S8:** the whole push on one head; plastic.
- **S9:** 100 N forwards at the top of the turn, one foot on the tread.
- **S10:** 57136 Nmm, the worst ring and direction; the drum's own stiffness not counted.

## Weights and measures

- Crusher 22 kg; drum 1.4 kg, wheel 4.2 kg. The hopper holds 5.5 litres above the teeth.
- One filling of the press, 11 kg, takes about 15 minutes of cranking by A3.

## Assumptions

- A1: PE-HD (PE 300 or PE 500) yields at 20 N/mm2, runs wet and slow against stainless steel at up to 5 N/mm2 and weighs 950 kg/m3.
- A2: the teeth are 5 mm stainless screws with a core of 3.4 mm. A stuck stone presses on the middle of one head.
- A3: crushing takes 6 kJ for each kg of apples, a person turns with 75 W. Taken from the size of motors on bought mills, not measured.
- A4: the person cranking keeps 300 N on the tread.
