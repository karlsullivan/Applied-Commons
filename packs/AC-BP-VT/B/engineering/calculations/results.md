# Calculations: AC-BP-VT revision B

Written by `calc.py` from `design/parameters.json` (sha256 `7d0404a871d8`), with accalc version 4. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the full mould is shaken hard enough | 3 g | 3.91 g | 0.77 | yes |
| S2 | the ends are not shaken too hard | 6.11 g | 7 g | 0.87 | yes |
| S3 | the table on its rubber swings far more slowly than the motor turns | 18.4 Hz | 20 Hz | 0.92 | yes |
| S4 | the stand does not hop on the floor | 525 N | 623 N | 0.84 | yes |
| S5 | a mount carries its share, with the load 100 mm off the middle | 425 N | 1.41e+03 N | 0.30 | yes |
| S6 | the table does not tip when the full mould is set on its edge first | 3.16e+04 Nmm | 5.17e+04 Nmm | 0.61 | yes |
| S7 | the table is too stiff lengthways to swing along with the motor | 75 Hz | 95.8 Hz | 0.78 | yes |
| S8 | the sides of the table are too stiff to flap | 75 Hz | 150 Hz | 0.50 | yes |
| S9 | the mould's base does not drum between the stiffeners | 75 Hz | 223 Hz | 0.34 | yes |
| S10 | the ribs stand the shaking where they are notched | 3.99 N/mm2 | 5 N/mm2 | 0.80 | yes |
| S11 | the motor's bolts stay tight | 1.95e+03 N | 4.98e+03 N | 0.39 | yes |
| S12 | the motor's foot does not slide | 4e+03 N | 5.98e+03 N | 0.67 | yes |
| S13 | the washers do not sink into the ribs | 9.61 N/mm2 | 12 N/mm2 | 0.80 | yes |
| S14 | the clamps hold the mould down | 807 N | 900 N | 0.90 | yes |
| S15 | a clamp beam bears a nut turned too far | 14.7 N/mm2 | 16.4 N/mm2 | 0.90 | yes |
| S16 | the wet concrete presses on the walls less than they were reckoned for | 4.95 kPa | 6.2 kPa | 0.80 | yes |
| S17 | the wedges hold the long wall | 292 N | 540 N | 0.54 | yes |
| S18 | the empty table does not tip when somebody leans on it | 1.5e+05 Nmm | 1.76e+05 Nmm | 0.85 | yes |
| S19 | two people lift the full mould off | 26.8 kg | 30 kg | 0.89 | yes |

Governing: S3 at 0.92.

## Basis of each check

- **S1:** 3335 N on 87 kg; with the first shovel of concrete in the mould it is 7.2 g, half full 5.1 g.
- **S2:** the motor hangs 207 mm below the common centre of gravity and rocks the table: 6.1 g at the ends of the mould, 3.9 g in the middle.
- **S3:** a mount 121 N/mm at rest, taken a third stiffer; mould half full. Full it is 16 Hz.
- **S4:** mould half full, movement 0.58 mm to each side; the stand and what lies on it weigh 91 kg, seven tenths of it counted. With an empty mould it could hop: do not run it so.
- **S5:** 107 kg on the table, 20 kg of spilt concrete with it. The maker's figure is for a load at rest; for shaking he gives none, so T11 looks at the bond of rubber and steel.
- **S6:** half the mould's weight on the long edge; the mounts' bolts are left out.
- **S7:** a free bar with four rib lines and the mass spread evenly; the top is left out.
- **S8:** four cross ribs, half their height left at the notches, sticking out 247 mm from the main ribs; without them the bare top would flap at about 48 Hz.
- **S9:** stiffeners 190 mm apart. On its three bearers alone the base would drum at about 51 Hz between them, close to the motor's 50.
- **S10:** bending 359 Nm to and fro; main ribs with half their height, edge ribs whole, top left out.
- **S11:** each gives and takes 1302 N; preload 8300 N, of which 60 % are counted.
- **S12:** friction only; the bolts would not touch their holes.
- **S13:** washer 37 mm on a rib of 36 mm, hole 14.
- **S14:** a rod; the full mould wants to jump with 6.1 g, the empty one with 11.3 g.
- **S15:** 2000 N on each rod, the walls 87 mm inside the rods.
- **S16:** mean over the height: 0.6 at rest, 3.5 from moving up and down, 2.6 from moving lengthways, the last two a quarter turn apart.
- **S17:** the table does not shake across the mould; three pairs of wedges, 60 % of their push counted.
- **S18:** 200 N sideways at the height of the top; 58 kg.
- **S19:** mould with its stiffeners 13.7 kg, concrete 40 kg.

## Weights and movement

- What moves: 87.1 kg with a full mould, 47.1 kg with an empty one. The table alone, with its motor: 32.5 kg. Everything with the stand: 58 kg.
- Acceleration: 3.9 g in the middle and 6.1 g at the ends, full mould.
- Movement: 0.39 mm to each side of rest, full mould; 0.58 mm half full.
- Mounts: 100 kg on the table should press them in by 2.0 mm. Less than 1.73 mm: they are too stiff for S3 (test T3).

## Assumptions

- A1: the table moves as one stiff body, with all of the concrete moving along. The motor runs at 50 turns a second. Its force turns in the plane across its shaft, so the table moves up and down and lengthways, not sideways.
- A2: a mount of 55 Shore A has a shear modulus of 0.8 N/mm2 and is 1.4 times as stiff at 10 to 50 Hz. The maker gives only the highest load. Rubber differs by a third either way.
- A3: the plywood bends with 7000 N/mm2, flat or on edge, in either direction. For the main ribs the top is left out.
- A4: glued birch plywood stands 5 N/mm2 of bending to and fro without end. About an eighth of its short-time strength; not tested.
- A5: a bolt keeps 60 % of its preload between two checks; plywood pressed on its edge carries 12 N/mm2; friction between motor foot and plywood is 0.3.
- A6: concrete that vibrates presses like a liquid. Its pressure grows with the acceleration upwards; the push of an end wall sets only a shallow layer in motion (Housner's formula for a tank).
- A7: the pull on the clamps is reckoned as if mould and concrete were one stiff block held by the clamps alone.
