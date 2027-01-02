# Design basis: AC-BP-PG revision B

## Need and use

- **Capability:** raise strong seedlings from February, whatever the sky does.
- **Enables:** tomatoes, peppers and cucumbers planted out weeks earlier; even germination.
- **Replaces:** a window sill; a bought closed lamp that nobody can repair.
- **Depends on:** bench AC-BP-PB; a 230 V socket behind a 30 mA protection switch; a dry place within 2.5 m of the bench.

## When to build it

| You need | Build |
|---|---|
| Seedlings between October and March | Lamp and tray |
| Early sowing in a house at 18 degrees or more | The lamp; most seeds need no tray |
| Sowing from April under good daylight | The tray alone, or neither |
| A crop grown to harvest in winter | Not this: fruiting plants need two to three times the light |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Light and bottom heat for seeds and seedlings on AC-BP-PB. |
| Required performance | 13 mol/m2 of light a day on the heated tray, without daylight; 24 degrees in the sand in air of 10. |
| Capacity and working envelope | Lamp over the whole bench top; plants up to 500 mm; four module trays on the heat. |
| Operating environment | Greenhouse, tunnel or room, 5 to 30 degrees, damp. No water jet at the lamp. |
| Duty cycle | Lamp 16 h a day; tray day and night for weeks. |
| Accuracy and tolerances | Heating loop 7.5 ohm within 0.3; sand within 2 degrees of the setting. |
| Available materials and components | LED strip, aluminium angle, alarm cable, planed battens, closed adapters. |
| Manufacturing constraints | Saw, drill, soldering iron, multimeter. No mains wiring. |
| Maintenance requirements | One bar comes out with four screws and four wires; adapter, thermostat and timer unplug. |
| Safety requirements | 24 V at everything wet; mains parts closed, dry and behind 30 mA; bearable to the touch if the thermostat sticks. |
| Cost constraints | 593.20 EUR without the unpriced small parts. |
| Acceptance criteria | Tests T1 to T12 (`commissioning/acceptance-tests.md`). |

## How it works

- **Light:** neutral white strip. White light holds all the colours seedlings use, and people can see sick leaves under it. Bars stand closer at the edges, so the light stays even.
- **Two halves:** bars 1, 3, 5 on one adapter, 2, 4, 6 on the other, each with its own timer. If one fails, the other half still lights the whole bench.
- **Cooling:** the strip glues to the angle, which gives its heat to the air. The varnish keeps damp off the copper.
- **Height:** the lamp is pinned to four posts. The posts are bolted to the bench's end rails and come off again.
- **Heat:** a long thin copper wire gets warm. The four cores of the alarm cable are joined one after another into one wire about 88 m long. At 24 V it takes 75 W, spread over 22 m of cable.
- **No joint in the wet:** both ends of the cable leave the sand and all joints sit in a box above it.
- **Insulation:** 50 mm below the sand; clear lids above the trays. Open wet trays lose about three times as much heat.

## Light by height

| Strip above the trays | Heated tray | Whole bench |
|---|---|---|
| 225 mm | 266 umol/m2s, 15.3 mol/m2 | 233 umol/m2s, 13.4 mol/m2 |
| 300 mm | 236 umol/m2s, 13.6 mol/m2 | 205 umol/m2s, 11.8 mol/m2 |
| 375 mm | 209 umol/m2s, 12.0 mol/m2 | 182 umol/m2s, 10.5 mol/m2 |
| 450 mm | 186 umol/m2s, 10.7 mol/m2 | 162 umol/m2s, 9.3 mol/m2 |
| 525 mm | 165 umol/m2s, 9.5 mol/m2 | 145 umol/m2s, 8.3 mol/m2 |
| 600 mm | 147 umol/m2s, 8.5 mol/m2 | 130 umol/m2s, 7.5 mol/m2 |

Sums for 16 hours, no daylight. The bench's corners get about half the mean.

## Assumptions and limits

Assumptions A1 to A6 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.96 (S1: the lamp alone gives seedlings on the heated tray a full day's light).
- The lamp's bars take 23 % of the daylight. Take the lamp off its pins in May.
- **13 mol/m2 a day** is what Michigan State gives for tomato, pepper and cucumber transplants (S3). It lies a little above the 4 to 12 that Purdue gives for propagation in general: lettuce and herbs need less, so raise the lamp or shorten its day.
- **Not measured:** light, temperatures, how long varnished strip lasts in damp air. Tests T5 to T8 and T11 answer that.
- Watering, climate records and a humidity cover are separate modules, not in this pack.

## Acceptance criteria

1. The model checks C1 to C15 and the calculation checks S1 to S15 pass.
2. Tests T1 to T4, T6 and T8 to T10 pass before plants depend on it. T5, T7, T11 and T12 follow in use.
3. An independent review is recorded and the maintainer releases the revision.
