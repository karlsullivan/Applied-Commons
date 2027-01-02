# Calculations: AC-BP-PG revision B

Written by `calc.py` from `design/parameters.json` (sha256 `a01f7b2c3316`), with accalc version 4. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the lamp alone gives seedlings on the heated tray a full day's light | 13 mol/m2 a day | 13.6 mol/m2 a day | 0.96 | yes |
| S2 | the light is even over the heated tray | 0.7 - | 0.796 - | 0.88 | yes |
| S3 | the strip stays cool enough for its varnish | 50.6 C | 60 C | 0.84 | yes |
| S4 | an adapter is not loaded over nine tenths | 102 W | 108 W | 0.94 | yes |
| S5 | little voltage is lost on the way to the strips | 0.424 V | 0.72 V | 0.59 | yes |
| S6 | the cable holds the sand warm with lids on the trays | 57.6 W | 75.2 W | 0.77 | yes |
| S7 | the heating cable does not overload its adapter | 79.1 W | 108 W | 0.73 | yes |
| S8 | the cable fits in its rows | 22.1 m | 23.7 m | 0.93 | yes |
| S9 | a thermostat that sticks does not burn anybody | 51.8 C | 55 C | 0.94 | yes |
| S10 | the cable's own insulation stands that | 59.3 C | 70 C | 0.85 | yes |
| S11 | the bench carries the full tray | 84.3 kg/m2 | 100 kg/m2 | 0.84 | yes |
| S12 | a light bar does not sag visibly | 3.24 mm | 5.85 mm | 0.55 | yes |
| S13 | a post stands a pull at the lamp | 4.13 N/mm2 | 8.62 N/mm2 | 0.48 | yes |
| S14 | a batten holds where it is slotted | 1.67 N/mm2 | 8.62 N/mm2 | 0.19 | yes |
| S15 | the empty bench does not tip when somebody pulls at the lamp | 1.83e+05 Nmm | 2.21e+05 Nmm | 0.83 | yes |

Governing: S1 at 0.96.

## Basis of each check

- **S1:** 236 umol/m2s on average, 300 mm below the strips, 16 h; lowest 188, highest 260.
- **S2:** lowest over mean; over the whole bench top the corners get 46 % of the mean.
- **S3:** air of 30 C; the bar runs 16 K warmer, the strip 5 K more.
- **S4:** three bars on each of two adapters: 102 W, 4.25 A.
- **S5:** 3.3 m of 1.5 mm2, then 0.7 m of alarm cable with two cores side by side for each pole.
- **S6:** 24 C in air of 10 C; 110 W/m2 at full power. Without lids it holds about 17 C.
- **S7:** loop at its lowest allowed 7.2 ohm.
- **S8:** 22.1 m for 7.5 ohm; 18 rows of 1190 mm take 22.2 m, up to 1.5 m may stay in the two tails.
- **S9:** full power without end, lids on, lamp on (35 W of light on the tray), air of 25 C. Seedlings die of it.
- **S10:** 3.4 W a metre in dry sand.
- **S11:** 34 kg of wet sand, box 8 kg, four module trays 22 kg.
- **S12:** 0.21 kg a metre, resting on both battens.
- **S13:** 75 N sideways at the highest hole, one end's two posts take it, all on one of them; hole of 10 taken off.
- **S14:** half the lamp, 4.3 kg in all, and 50 N of a hand on its middle.
- **S15:** 75 N across the bench at the highest hole; no tray on it.

## Light at other heights, 16 hours a day

| Strip above the trays, mm | Heated tray, umol/m2s | mol/m2 a day | Whole bench top, umol/m2s | mol/m2 a day |
|---|---|---|---|---|
| 225 | 266 | 15.3 | 233 | 13.4 |
| 300 | 236 | 13.6 | 205 | 11.8 |
| 375 | 209 | 12.0 | 182 | 10.5 |
| 450 | 186 | 10.7 | 162 | 9.3 |
| 525 | 165 | 9.5 | 145 | 8.3 |
| 600 | 147 | 8.5 | 130 | 7.5 |

## Weights and power

- Lamp 4.3 kg, posts with blocks and rods 6.9 kg, empty tray 8 kg, wet sand 34 kg: 53.5 kg together.
- Lamp: 204 W at 24 V, about 227 W from the socket, 3.6 kWh a day. Tray: 75 W while it heats, about 1.5 kWh a day at 14 K above the air.
- The bars cover 23 % of the bench's width and take that much daylight.

## Assumptions

- A1: of the strip maker's highest figure 80 % reaches the open air: less than the best figure, a warm strip, the varnish, a little lost voltage and age. 1000 lumens of white light carry 15 micromoles a second; the source gives 7 % either way. Each millimetre of strip shines like a matt surface. Light thrown back by walls and white wood is left out.
- A2: a core of 0.22 mm2 copper has 0.085 ohm a metre. Reels differ, copper-clad aluminium has more: step 7 measures the reel and cuts to 7.5 ohm.
- A3: a clear lid or film over the trays lets 4.5 W/m2K through, from the sand to the air of the room. The insulation board conducts 0.035 W/mK. An open wet tray loses about three times as much, mostly by drying.
- A4: wet sand weighs 2000 kg/m3, a watered module tray 5.5 kg.
- A5: the aluminium angle is 1.5 mm thick; the shop page does not say. 14 of the strip's 20 W a metre turn into heat; the bar gives off 10 W/m2K.
- A6: the battens are not graded; taken as C16 with 9000 N/mm2.
