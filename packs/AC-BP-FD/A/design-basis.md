# Design basis: AC-BP-FD revision A

## Need and use

- **Capability:** keep fruit, vegetables and herbs for a year at room temperature.
- **Enables:** using a glut; a store that needs no power.
- **Replaces:** freezer space; a bought dryer.
- **Depends on:** a wood stove with free height above it, or a socket with earth.

## Which variant

| You have | Build |
|---|---|
| A stove that burns most days in autumn, 1650 mm or more from hot plate to joist | Stove rack |
| No stove, a tall stove, or fruit ripe before the heating season | Cabinet |
| A stove and much fruit | The rack now, the cabinet when the first season shows that it is too slow |
| More than 5 kg every two days | A bought dryer of 1000 W |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Plant food for a household. No meat, no fish. |
| Required performance | 3 kg of apple rings to 0.55 kg without mould or sour smell. |
| Capacity and working envelope | 1.03 m2; 3 kg in one layer, 5 kg at most. |
| Operating environment | Indoors, dry. |
| Duty cycle | Some weeks each year, day and night (cabinet); while the stove burns (stove rack). |
| Accuracy and tolerances | Trays fit in every place: 2 mm of play at each side. Air 45 to 60 C, as the switch works. |
| Available materials and components | Sauna boards, plywood, battens, stone wool; electrical parts by post. |
| Manufacturing constraints | No welding. No work on mains voltage. |
| Maintenance requirements | Trays washed in a sink; every electrical part replaced with a screwdriver and crimping pliers. |
| Safety requirements | Stove rack: 1000 mm or more above the hot plate, holds on one hook. Cabinet: 24 V inside, two thermal fuses in each heater bank. |
| Cost constraints | 90 EUR and 406 EUR for the priced parts. |
| Acceptance criteria | Tests T1 to T10 (`commissioning/acceptance-tests.md`). |

## How it works

- **Trays:** aspen has no resin and little taste. The mesh is screwed on from below and hangs between the runners, so steel never drags on wood. All six are alike: swap them to even out the drying.
- **Stove rack:** warm air rises from the stove through the mesh. Two chains meet on each of two hooks; one hook holds all.
- **Cabinet, air:** the fans draw air from below the rack into a duct behind the heater wall. It warms on two aluminium plates, rises, turns over the top of the wall and comes down through the trays. Most of it goes round again. Two holes in the top let moist air out, two in the sides let fresh air in.
- **Cabinet, heat:** ten resistors on two plates, 213 W. A bimetal switch opens at 60 C (fruit) or 45 C (herbs) and a relay cuts both banks; the fans run on.
- **If the relay sticks:** the air would reach about 109 C with the vents shut. An air fuse in each bank opens at 98 C for good.
- **If a fan stops:** its plate climbs to about 152 C. Its plate fuse opens at 144 C. Foil and 30 mm of air lie between plate and wood.
- **Mains voltage** ends in a closed adapter outside the cabinet.

## Assumptions and limits

Assumptions A1 to A4 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.99 (S6: current from the adapter).
- **The drying times are estimates from the heat alone.** Test T9 answers them. 220 W is a fifth of a bought dryer; that is the price of working at 24 V from one adapter.
- **How warm it gets above a stove depends on stove and room.** Test T3 decides whether the height is right.
- **The 1000 mm are a design choice, not a rule.** The stove's papers or the local fire rules may ask for more.
- The plates' temperature rests on A2. Tests T5 and T6 measure it before the top is closed.

## Acceptance criteria

1. The model checks C1 to C17 and the calculation checks S1 to S11 pass.
2. Stove rack: T1 to T3 pass before food is dried. Cabinet: T1 and T4 to T8.
3. An independent review is recorded and the maintainer releases the revision.
