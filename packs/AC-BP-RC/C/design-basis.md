# Design basis: AC-BP-RC revision C

## Need and use

- **Capability:** store fresh produce at the conditions each crop needs.
- **Enables:** roots and cabbage from the garden eaten until spring.
- **Replaces:** a second refrigerator, or a cellar the house does not have.
- **Depends on:** dry ground, dry leaves or straw each winter, a weekly look at a thermometer.

## When to build it

| You have | Do this |
|---|---|
| A cellar or cold room that stays at 0 to 5 C and damp | Use it: crates on slats |
| 20 to 50 kg of roots, for one winter | A heap on straw, covered with straw and soil (S2, S3). It costs nothing, but once opened in frost it must be emptied |
| 50 to 120 kg every year, taken out week by week, and dry ground | This store |
| Water within 0.85 m of the surface in any season | Not this. A heap on the surface, or a cold shed |
| Several hundred kilograms | A walk-in cellar with a designed roof. No AC pack yet |

## Which crops

| Crop | Wants (S3) | Keeps there | In this store |
|---|---|---|---|
| Carrot | 0 C, very damp | 4 to 5 months | yes |
| Beet | 0 C, very damp | 3 to 5 months | yes |
| Swede, turnip | 0 C, very damp | 2 to 5 months | yes |
| Celeriac, parsnip | 0 C, very damp | 2 to 6 months | yes |
| Late cabbage | 0 C, very damp | 3 to 4 months | yes, wrapped or in its own crate: it smells |
| Potato | 4 to 7 C, dark, damp | 2 to 9 months | only to December: the store is colder afterwards |
| Apple, pear | 0 C | months | not with vegetables: their ethylene spoils them (S3) |
| Onion, garlic, pumpkin | dry | | no: too damp |

Months are for stores held at that temperature. This one is warmer in November, so expect less.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Winter storage of a household's roots and cabbage. |
| Required performance | About 0 to 4 C, never below -0.9 C, from December to March; damp; dark; mouse-proof. |
| Capacity and working envelope | 120 kg in eight crates. |
| Height | 145 mm of wall and a lid of 28 mm above ground; 580 mm below. |
| Operating environment | Outdoors, in drained soil: service class 3. |
| Duty cycle | Filled once in autumn, opened weekly. |
| Accuracy and tolerances | Box square within 6 mm; lids flat within 4 mm. |
| Available materials and components | 28 x 145 treated deck board, 45 x 45 batten, 50 mm polystyrene sheet, stacking crates; shops read in December 2026. |
| Manufacturing constraints | Saw, drill, driver, knife, spade. No masonry. |
| Maintenance requirements | Lids, slats and crates lift out. The walls can be changed only by digging. |
| Safety requirements | Nobody inside. Lids bear a person. No latch that can shut someone in. |
| Cost constraints | 268.80 EUR for the priced lines without crates. Not priced: `MESH`, `GRAVEL`, `CORD`, `LEAVES`, `BOTTLES`. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **The ground gives warmth back.** It cools months after the air does, and freezing soil gives off more heat, which slows the frost.
- **The cover does the most.** Without leaves the store falls to -1.2 C even in a normal winter. The cover reaches 1.2 m past the box, because frost comes in from the side.
- **100 mm of insulation in the lids, 50 round the walls, none under the floor,** where the warmth comes from.
- **Bare gravel floor** keeps the air damp. Mesh under it keeps mice and voles out.
- **Two lids on a middle beam.** Half is opened at a time; a lid weighs 13 kg. The beam also holds the long walls apart.
- **Two holes of 40 mm** let stale and wet air out.
- **Shallow on purpose.** The bottom crate can be lifted from the edge, and the sides of a hole of 0.63 m stand by themselves in firm soil.

## Loads

| Load | Value | Factor |
|---|---|---|
| Soil against the walls | 18 kN/m3, half of it sideways | 1.35 |
| People at the edge | 5 kN/m2 | 1.5 |
| A person's foot on a lid. Test T4 puts 125 kg there, 1226 N | 1200 N | 1.5 |
| Snow, and a soaked cover | 1.4 kN/m2; 1.5 kN/m3 | 1.5; 1.35 |
| Wind on a lid | 392 N/m2, lifting with a factor of 0.9 | 1.5 |

Timber as C16, service class 3, gamma_M 1.3.

## Assumptions and limits

Assumptions A1 to A5 and T1 to T4 are in `engineering/calculations/results.md`.

- **The temperatures are calculated, not measured.** In a normal winter the store comes down to 0.2 C and the first of its crops freezes at -0.9 C. That margin is about twice the method's own error.
- The hard winter is this pack's choice: January and February 6.5 degrees colder than normal, a week at -25, no snow. It is not a statistic.
- The highest use of a limit is 0.81 (`results.md`).
- Standing water round the box is not calculated. It would fill the store and may lift it.
- No vehicle, horse or cow within 2 m.
- Losses in store and service life are not known.

## Acceptance criteria

1. The model checks C1 to C12 and the calculation checks S1 to S11 pass.
2. Tests T1 to T6 pass before the first harvest goes in, T7 in the first winter, T8 at every opening and each spring.
3. An independent review is recorded and the maintainer releases the revision.
