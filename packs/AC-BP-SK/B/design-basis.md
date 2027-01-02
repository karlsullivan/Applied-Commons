# Design basis: AC-BP-SK revision B

## Need and use

- **Capability:** dry timber to the moisture its use needs.
- **Enables:** furniture, doors, windows and floors from local logs.
- **Replaces:** bought kiln-dried boards, or a kiln on mains power.
- **Depends on:** boards from the drying rack AC-BP-DR, a summer, a scale and an oven for sample boards.

## When to build it

| You have | Do this |
|---|---|
| Boards for sheds, fences, cladding | The drying rack alone: 20 per cent is dry enough |
| A few boards for one piece of furniture | Stack them on stickers in a heated room for some weeks |
| One to four loads a year for indoor work | This kiln |
| Boards needed in winter | A kiln with a dehumidifier. No AC pack yet |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Drying air-dried boards for indoor use. |
| Required performance | 20 to 8 per cent within a month, May to August. |
| Capacity and working envelope | 0.77 m3; boards to 2400 mm long and 50 mm thick; stack 900 wide, 705 high. |
| Operating environment | Outdoors, full sun from the south from 9 to 17 o'clock. Service class 3. |
| Duty cycle | Up to four or five loads a year; open and empty in winter. |
| Accuracy and tolerances | Floor level within 5 mm; doors tight on their seal; stickers of one thickness. |
| Available materials and components | Planed timber 45 x 45 and 45 x 95, sawn boards, OSB, polystyrene, twin-wall sheet, 24 V fans, 50 W panel; shops read in December 2026. |
| Manufacturing constraints | Circular saw, drill, hand tools. |
| Maintenance requirements | Fans, clear sheets and doors come off with a screwdriver. |
| Safety requirements | No mains. No heater. A cord opens the doors from inside. |
| Cost constraints | 1221.38 EUR for the priced lines. Not priced: `NUTS`, `WIRE`, `TAPE`, `HSCREW`, `CORD`, `GRAVEL`, `THERMO`. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Heat:** 4.1 m2 of clear roof, 5.3 m2 for each cubic metre of boards. Virginia Tech's kiln has about 4 (S1); this summer is cooler.
- **Air:** six fans in a baffle draw the hot air from under the roof and press it down behind the stack. It goes through between the boards, comes out in front and rises to the roof again. In full sun about 1260 m3 an hour.
- **Vents:** two holes in the doors, where the fans press, let moist air out. Two in the side walls, where they suck, let fresh air in. Slides over them set how much.
- **Fans on the panel, no battery:** they run when the sun shines and rest at night. Then the boards even out, which eases the stresses in them (S1).
- **Roof at 35 degrees,** for a season from March to September. Steeper is better only in winter, when it does not dry anyway.
- **Insulation:** 50 mm of polystyrene in floor and walls, 30 in the doors.

| Load | Calculated time from 20 to 8 per cent |
|---|---|
| 25 mm boards started on 1 March | 36 to 58 days |
| 1 April | 19 to 30 |
| 1 May | 12 to 22 |
| 1 June | 8 to 14 |
| 1 July | 9 to 14 |
| 1 August | 8 to 13 |
| 1 September | 12 to 38 |
| 1 October | not dry by 30 November |
| June, half a load | 6 to 12 |
| June, boards 50 mm thick | 20 to 44 |
| June, from 60 per cent | 19 to 32 |

From the slowest and the fastest of the years 2021 to 2025.

## Loads

| Load | Value | Factor |
|---|---|---|
| Snow on the roof | 1.75 kN/m2 on the ground, 0.8 of it on the roof | 1.5 |
| Wind on the empty kiln | 400 N/m2, factor 1.3 | 1.5 |
| Boards | 592 kg | 1.5 |

Timber C24 for rafters and header, as C16 for the rest; service class 3, gamma_M 1.3.

## Assumptions and limits

Assumptions A1 to A4 and D1 to D5 are in `engineering/calculations/results.md`.

- **Drying times are calculated, not measured.** The board model was tried on published air-drying times: right within a fifth for boards stacked in May, a third too fast for July. Plan with half as many days again.
- **The load is calculated as sugar maple,** because no matching value was found for Estonian spruce, pine or birch. Those should dry faster.
- **If the fans stop on a hot day** the air reaches 74 C with the vents open and 78 with them shut. The fans stand 70 and polystyrene about 75.
- The fans' lowest and highest voltage were not on the pages read. The panel gives 25.6 V without a load and more in frost, the fans are rated for 24: test T4, and switch them off in winter.
- The highest use of a limit is 0.95 (`results.md`).
- Service life is not known. OSB doors are the first to go.

## Acceptance criteria

1. The model checks C1 to C14 and the calculation checks S1 to S15 pass.
2. Tests T1 to T6 pass before the first load, T7 and T8 on it.
3. An independent review is recorded and the maintainer releases the revision.
