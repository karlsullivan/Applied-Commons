# Design basis: AC-BP-RW revision B

## Need and use

- **Capability:** manage soil water.
- **Enables:** steady watering of the raised bed AC-BP-RB and of open beds through dry weeks, without mains water or a pump.
- **Replaces:** hose, sprinkler, bought drip sets.
- **Depends on:** a roof with a gutter and an 80 mm downpipe, a used food-grade IBC tank, a filter, water pipe and fittings.

## When to build it

| You have | Do this |
|---|---|
| One or two beds | A 260 l barrel under the downpipe and a watering can |
| A well or mains tap beside the beds | The drip set alone, fed from any raised barrel or tank |
| Three or more beds and a clean roof | This tank |
| An old asbestos-cement roof (eterniit), or a roof of tar, felt with gravel, treated wood shingles, copper or lead | Not this tank for food. OSU advises against wood shingle, tar, gravel and concrete roofs for vegetables (S2) |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Watering vegetable beds with roof water at soil level, from May to September. |
| Required performance | A day's water to a bed in under 15 minutes at any tank level; holes within 20 % of each other. |
| Capacity and working envelope | 1000 l, 850 l for use. Up to four beds of 2.4 m2, one at a time, with 10 m of supply pipe. Roof 40 m2 at most on one diverter. |
| Height | Stand 555 mm. Beds up to 260 mm high at their soil. A higher stand needs new calculations. |
| Operating environment | Outdoors, frost-free season only. Emptied and off its stand in winter. |
| Duty cycle | Once a day at most. Full for weeks. |
| Accuracy and tolerances | Stand level within 5 mm; holes in one bed within 30 mm of height. |
| Available materials and components | Blocks, straps, pipe and fittings in an Estonian shop on 2026-12-29. Used IBC tanks from food firms. |
| Manufacturing constraints | Hand tools and a drill. No glue, no mortar. |
| Maintenance requirements | Filter and lines open without tools; a blocked hole is cleaned or drilled again. |
| Safety requirements | 1420 kg on a stand near people. No drinking, no spray, lid shut. |
| Cost constraints | 202.90 EUR for the priced lines. Not priced: `IBC`, `GRAVEL`, `PIPE110`, `HOSE`, `PIPE50`, `MESH`, `FILTER`, `TAPE`. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Collect.** A diverter in the downpipe sends water into an upright pipe. The first 16 l, the dirtiest, fill that pipe and drain slowly from a 2 mm hole. The rest runs on through mesh to the tank. A 50 mm overflow leads the surplus away.
- **Store.** The tank stands on three dry walls, one under each row of pallet feet. Straps tie the two outer walls to the pallet: an empty tank catches more wind than its weight holds (S5, S6). Their tension keeps the pallet from sliding on the walls (S12); a pull test sets it.
- **Deliver.** The valve stands 445 mm above the soil in the bed. That is enough head for short lines with 1.0 mm holes: 171 l/h at the lowest level, 269 l/h full. The filter takes out what would block them.
- **Sleeves.** A jet from a bare hole would wet leaves and dig a pit. A slit piece of 25 mm pipe clips over each hole. The hole points up, so dirt settles away from it; the water runs round the pipe and out of the slit below.
- **Dose by time.** Two to four minutes for a bed. No controller.

## Loads and water

| Item | Value | Factor |
|---|---|---|
| Tank and water | 1060 kg | 1.35 on the ground, 0.9 where weight holds |
| Wind | 460 N/m2 on the long side | 1.5 |
| Person leaning on the tank | 500 N | 1.5 |
| Need of a bed | 4 mm a day | |
| Rain, May to August | 31 to 88 mm a month at five Estonian stations, 1991 to 2020 (S5) | |

## Assumptions and limits

Assumptions A1 to A6 are in `engineering/calculations/results.md`.

- Flow is calculated, not measured (A6). Test T6 decides, and T7 gives the real minutes.
- Fibo blocks are sold for non-load-bearing walls. The load here is small (S1), and the walls are dry.
- Frost lifts the pad unevenly: the level is checked each spring before filling.
- Water quality is not tested. Bird droppings and dust reach the tank even with a first flush.
- Service life is not known, and none is claimed.

## Acceptance criteria

1. The model checks C1 to C11 and the calculation checks S1 to S13 pass.
2. Tests T1 to T7 pass on the built set, and T8 each spring.
3. An independent review is recorded and the maintainer releases the revision.
