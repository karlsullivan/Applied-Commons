# Calculations: AC-BP-FC revision B

Written by `calc.py` from `design/parameters.json` (sha256 `d08102cbc957`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the shaft holds at the bearing beside the wheel | 198 N/mm2 | 409 N/mm2 | 0.48 | yes |
| S2 | the shaft holds at the wheel's cross pin | 327 N/mm2 | 409 N/mm2 | 0.80 | yes |
| S3 | the shaft holds at the drum's cross pin | 227 N/mm2 | 409 N/mm2 | 0.55 | yes |
| S4 | the cross pins are not cut | 2.18e+03 N | 6.75e+03 N | 0.32 | yes |
| S5 | the drum's groove holds the pin | 6.95 N/mm2 | 16 N/mm2 | 0.43 | yes |
| S6 | the wheel's groove holds the pin | 6.95 N/mm2 | 31.8 N/mm2 | 0.22 | yes |
| S7 | the plastic bearings carry shaft and jam | 1.69 N/mm2 | 5 N/mm2 | 0.34 | yes |
| S8 | one tooth holds when a stone jams it | 1.18e+03 Nmm | 2.68e+03 Nmm | 0.44 | yes |
| S9 | it does not tip while someone cranks | 1.31e+05 Nmm | 1.55e+05 Nmm | 0.84 | yes |

Governing: S9 at 0.84.

## Basis of each check

- **S1:** 225 N on the grip, 168 mm outside the bearing.
- **S2:** hole of 6 taken off.
- **S3:** 6689 Nmm of bending there: the grip's push and the jam at the middle of the drum pull the same way; hole taken off.
- **S4:** M6 A4-70, cut at both sides of the shaft.
- **S5:** 34875 Nmm over a pin of 60.
- **S6:** the clamping of the nut not counted.
- **S7:** 381 N from the grip and half of 591 N at the teeth.
- **S8:** the whole push on one head; plastic.
- **S9:** 100 N forwards at the top of the turn, one foot on the tread.

## Weights and measures

- Crusher 22 kg; drum 1.4 kg, wheel 4.2 kg. The hopper holds 5.5 litres above the teeth.
- One filling of the press, 11 kg, takes about 15 minutes of cranking by A3.

## Assumptions

- A1: PE-HD (PE 300 or PE 500) yields at 20 N/mm2, runs wet and slow against stainless steel at up to 5 N/mm2 and weighs 950 kg/m3.
- A2: the teeth are 5 mm stainless screws with a core of 3.4 mm. A stuck stone presses on the middle of one head.
- A3: crushing takes 6 kJ for each kg of apples, a person turns with 75 W. Taken from the size of motors on bought mills, not measured.
- A4: the person cranking keeps 300 N on the tread.
