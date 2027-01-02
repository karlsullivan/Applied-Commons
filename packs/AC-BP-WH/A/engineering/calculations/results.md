# Calculations: AC-BP-WH revision A

Written by `calc.py` from `design/parameters.json` (sha256 `fa8f4b889215`), with accalc version 4. The geometry checks are in `design/model-report.md`. Loads are multiplied by 1.5.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | a person can push the hoe at 30 mm depth | 155 N | 245 N | 0.63 | yes |
| S2 | the pole does not break at the lock rod | 6.26 N/mm2 | 8.62 N/mm2 | 0.73 | yes |
| S3 | the rods do not crush the pole | 6.06 N/mm2 | 7.87 N/mm2 | 0.77 | yes |
| S4 | the rods do not split the pole | 2.82e+03 N | 3.31e+03 N | 0.85 | yes |
| S5 | the lock rod does not bend | 3.31e+04 Nmm | 6e+04 Nmm | 0.55 | yes |
| S6 | the cheeks do not break at the stirrup's holes | 2.37 N/mm2 | 17.5 N/mm2 | 0.14 | yes |
| S7 | the axle does not bend | 2.08e+04 Nmm | 6e+04 Nmm | 0.35 | yes |
| S8 | the bearings carry the wheel | 1.12e+03 N | 3e+03 N | 0.38 | yes |
| S9 | the bearings do not work loose in the wood | 3.52 N/mm2 | 10.5 N/mm2 | 0.33 | yes |
| S10 | a leg of the stirrup does not bend | 170 N/mm2 | 235 N/mm2 | 0.72 | yes |
| S11 | the blade does not bend upwards | 163 N/mm2 | 235 N/mm2 | 0.70 | yes |
| S12 | the stirrup's pivot rod does not bend | 3.82e+04 Nmm | 6e+04 Nmm | 0.64 | yes |
| S13 | the rods do not crush the packers | 23.6 N/mm2 | 31.8 N/mm2 | 0.74 | yes |
| S14 | the grip does not break | 4.04 N/mm2 | 8.62 N/mm2 | 0.47 | yes |
| S15 | the grip does not twist off the pole | 1.19 N/mm2 | 1.72 N/mm2 | 0.69 | yes |

Governing: S4 at 0.85.

## Basis of each check

- **S1:** 139 N of soil on a blade 163 wide, 15 N to roll.
- **S2:** 300 N square to the pole, 940 mm from the lock rod, hole taken off.
- **S3:** 2180 N on the lock rod, 1880 N on the pivot, across the grain.
- **S4:** EN 1995-1-1 equation 8.4, rods in the middle of 95; the greater shear is 1880 N.
- **S5:** carried by both cheeks, lever from the middle of a cheek to the middle of half the pole.
- **S6:** 300 N straight forward at the highest grip, blade caught: the wheel then carries 1088 N.
- **S7:** 1500 N on the wheel, 18.5 mm from the middle of a bearing to the middle of a cheek.
- **S8:** half on each of two.
- **S9:** seat 32 x 10; plywood on its edge taken at 60 % of its bending strength.
- **S10:** 600 N on one corner, all of it on one leg; hole of 12.5 taken off.
- **S11:** 600 N under its middle, ends held by the bent corners, new blade.
- **S12:** 2550 N from one leg, taken to act 10 mm outside its support in the packer; the stop rod gets 1950 N.
- **S13:** 2550 N at the end of a rod: the outermost wood taken to get four times the mean over 54 mm.
- **S14:** 150 N on each end, 200 mm from the middle; hole taken off.
- **S15:** one hand pushes 75 N more than the other; glue face 45 x 45 alone, without notch and rod.

## Push at each depth

Soil as in A1. A person keeps up 60 N without tiring and 245 N for a short time (source S1).

| Depth, mm | Push, N |
|---|---|
| 10 | 62 |
| 15 | 85 |
| 20 | 108 |
| 30 | 155 |
| 50 | 247 |

## Weight and lengths

- Whole hoe 10.5 kg.
- Flat bar for the stirrup 695 mm before bending, rods 903 mm in all.
- Grip 865, 968 or 1058 mm above the ground.

## Assumptions

- A1: the soil resists as in the field trial of source S1: 384 N for a cut 450 wide and 30 deep, 0.028 N/mm2, dry loam, weeds one month old. That draft was itself worked out from a soil resistance, not read from a scale. Wet clay and old turf resist several times more. Test T5 measures it.
- A2: the wheel takes 15 % of the hoe's weight to roll on loose soil.
- A3: the wood is taken as C16 whatever is bought; outdoor work, short loads.
- A4: birch plywood bends at 30 N/mm2 or more in any direction and weighs 680 kg/m3.
- A5: a 6201 bearing carries 3000 N standing still.
- A6: the loads of 300, 600 and 1500 N are chosen, not measured: a person of 80 kg who runs into a stone, or lets the hoe drop off a kerb.
