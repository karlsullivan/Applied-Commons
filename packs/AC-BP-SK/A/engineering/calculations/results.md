# Calculations: AC-BP-SK revision A

Written by `calc.py` from `design/parameters.json` (sha256 `56e9a3115fca`), with accalc version 3. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the clear roof carries full snow | 0.9394 kN/m2 | 1.73 kN/m2 | 0.54 | yes |
| S2 | a rafter carries the snow, notched at its seats | 8.465 N/mm2 | 14.16 N/mm2 | 0.60 | yes |
| S3 | the header carries the roof over the doors | 9.812 N/mm2 | 14.16 N/mm2 | 0.69 | yes |
| S4 | the header does not sag onto the doors | 7.386 mm | 10 mm | 0.74 | yes |
| S5 | a joist carries its share of the load | 2.528 N/mm2 | 7.417 N/mm2 | 0.34 | yes |
| S6 | a floor beam carries load, kiln and snow | 8.009 N/mm2 | 9.439 N/mm2 | 0.85 | yes |
| S7 | the ground carries a block | 50.69 kN/m2 | 100 kN/m2 | 0.51 | yes |
| S8 | the anchors keep the empty kiln standing in a storm | 1189 N | 2430 N | 0.49 | yes |
| S9 | wind does not push the empty kiln along | 4168 N | 4665 N | 0.89 | yes |
| S10 | the upper hinge holds a door | 162.9 N | 2701 N | 0.06 | yes |
| S11 | the air stays cool enough for the fans with a load inside | 53.9 degrees C | 70 degrees C | 0.77 | yes |
| S12 | a load is dry within a month, May to August | 21.5 days | 30 days | 0.72 | yes |
| S13 | the boards do not dry too fast | 2.98 points a day | 6.1 points a day | 0.49 | yes |
| S14 | the panel drives six fans in full sun | 39.96 W | 50 W | 0.80 | yes |
| S15 | the drying model uses the kiln's heat loss | 22.9 W/K | 24.15 W/K | 0.95 | yes |

Governing: S15 at 0.95.

## Basis of each check

- **S1:** 476 mm clear between rafters; from the maker's 0.8 kN/m2 at 700 mm, by the square of the width.
- **S2:** 2.24 kN/m2 on plan, span 1445 mm, the notched depth taken over the whole length.
- **S3:** two boards on edge over 2470 mm.
- **S4:** full snow; the doors overlap it by 21 mm.
- **S5:** 592 kg of boards on seven joists; span 995 mm, the overhangs' help left out.
- **S6:** 915 mm clear between blocks; one block's share spread over a span; without snow it is lower against the long-term strength.
- **S7:** each block 390 x 190 mm on firm ground or tamped gravel; loads without factors.
- **S8:** wind 4168 N on the back at 1.10 m; two anchors in tension, each a buried flag with the soil straight above it.
- **S9:** friction 1819 N, sunk blocks 903 N, two anchors with their nuts tight 1944 N.
- **S10:** door of 28 kg on four hinges; three screws 4 x 25 in the upper one.
- **S11:** hottest hour of five years, vents open, fans turning.
- **S12:** slowest of twenty loads, from 20 to 8 per cent.
- **S13:** Virginia Tech's limit for 1 inch yellow birch.
- **S14:** power of a fan taken with the cube of its voltage, 21.6 of 24 V.
- **S15:** clear roof 13.1, the rest 9.8; joints are counted as air change.

## Days to dry

From `drying.py`: 0.77 m3 of 25 mm boards from 20 to 8 per cent, in the weather of each year. A load that is not dry by 30 November is given with the moisture left.

| Case | 2021 | 2022 | 2023 | 2024 | 2025 | Hottest air, degrees C | Fastest, points a day |
|---|---|---|---|---|---|---|---|
| on the 1st: March | 46 | 42 | 40 | 58 | 36 | 44 | 1.0 |
| on the 1st: April | 20 | 22 | 19 | 30 | 24 | 48 | 1.7 |
| on the 1st: May | 22 | 16 | 12 | 13 | 16 | 52 | 2.4 |
| on the 1st: June | 8 | 10 | 10 | 12 | 14 | 53 | 2.6 |
| on the 1st: July | 9 | 10 | 12 | 12 | 14 | 54 | 3.0 |
| on the 1st: August | 13 | 8 | 13 | 12 | 12 | 53 | 2.3 |
| on the 1st: September | 38 | 24 | 18 | 12 | 26 | 48 | 2.0 |
| on the 1st: October | not dry: 13 % | not dry: 12 % | not dry: 14 % | not dry: 12 % | not dry: 14 % | 32 | 1.2 |
| June: birch or pine sapwood from 60 % | 20 | 24 | 19 | 24 | 32 | 56 | 4.7 |
| June: slow wood, as oak | 14 | 18 | 14 | 20 | 29 | 58 | 2.0 |
| June: boards 50 mm thick | 22 | 25 | 20 | 26 | 44 | 62 | 1.6 |
| June: half a load | 6 | 8 | 8 | 8 | 12 | 58 | 3.8 |
| June: vents half shut | 8 | 10 | 9 | 10 | 14 | 59 | 2.6 |
| June: fans stopped, vents open | 10 | 14 | 12 | 16 | 20 | 74 | 1.7 |
| June: fans stopped, vents shut | 18 | 23 | 18 | 24 | 33 | 78 | 1.0 |

**How good the method is.** The same board model run on measured air drying of green 29 mm lumber to 20 per cent (source S2), with one mean climate for the whole time:

| Wood | Stacked in | Measured, days | Calculated, days |
|---|---|---|---|
| red oak | May | 65 | 69 |
| sugar maple | May | 39 | 39 |
| beech | May | 33 | 39 |
| red oak | July | 72 | 50 |
| sugar maple | July | 42 | 29 |
| beech | August | 35 | 23 |
| red oak | October | 188 | 113 |
| sugar maple | October | 170 | 80 |
| red oak | January | 115 | 268 |
| sugar maple | January | 94 | 239 |
| ponderosa pine | July | 26 | 4 |

- Stacked in May it is right within a fifth. Stacked in July or August it is about a third too fast. For autumn and winter one mean climate cannot stand for months that change so much, and the result means nothing. The pine value is far too fast and is not used.
- So plan with half as many days again as the table says.
- **If the fans stop on a hot day the air can pass 75 degrees C,** which polystyrene does not stand for long, and 70, which the fans do not.

## Loads and flows

- Snow 1.40 kN/m2 on plan. Wind peak pressure 400 N/m2, open country, 2.11 m high.
- The empty kiln weighs about 413 kg, a door 28 kg, a full load 592 kg at 20 per cent.
- Fans: about 1260 m3/h in full sun, 0.44 m/s between the boards; about 650 m3/h at 11 V in weak sun. The resistance of stack and passages is left out: at this speed it is under 1 Pa.

## Assumptions

- A1: battens of 45 x 45 are as strong as C16; they are not graded. Rafters, header and back posts are C24; floor beams and joists are taken as C16.
- A2: snow lies on the whole roof and does not slide. The snow is on no other part.
- A3: backfill over an anchor weighs 16 kN/m3; ground under a block bears 100 kN/m2; the ground in front of a sunk block resists with three times its own weight; concrete on gravel slides at 0.4.
- A4: wind presses on the whole side with a factor of 1.3 and does not lift the roof separately. The kiln is empty, doors shut. An open door in a storm is not calculated.
- D1: dry wood weighs 430 kg/m3, as spruce or pine; birch is heavier and holds more water at the same moisture content.
- D2: sugar maple stands for the load. It dries more slowly than birch or softwood sapwood should; no diffusion value for Estonian spruce, pine or birch was found in the same form.
- D3: 0.65 of the sunlight on the clear roof ends as heat inside. Wood, lining and air have one temperature. Polystyrene 0.036, wood and OSB 0.13 W/mK.
- D4: four holes of 100 mm change 80 m3 of air an hour with the fans running, joints 5 m3. Neither is measured.
- D5: the fans turn fast enough from 200 W/m2 of sun on the panel, about half speed. The fans' lowest and highest voltage were not found on the pages read.
