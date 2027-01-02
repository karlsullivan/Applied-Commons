# Design basis: AC-BP-SD revision A

## Need and use

- **Capability:** sow long rows evenly, standing up, with little seed wasted and little thinning.
- **Enables:** straight, even rows that the wheel hoe can weed afterwards.
- **Replaces:** a hand furrow, sowing on the knees; a bought push seeder.
- **Depends on:** the wheel hoe AC-BP-WH revision A; soil raked fine.

## When to build it

| You have | Build |
|---|---|
| Rows of 10 m and more, 300 mm or more apart | This |
| Raised beds, close planting | A hand furrow and a string |
| Lettuce, cabbage, leek | Trays on the propagation bench, then transplant |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Sowing radish, beet, pea, bush bean and carrot in rows. |
| Required performance | Rollers 2 to 4: 90 to 110 seeds for every 100 pockets. 20 m of row a minute at a slow walk. |
| Capacity and working envelope | One row; 10 to 35 mm deep; 0.67 litres of seed. |
| Operating environment | Raked, crumbly soil without stones over 30 mm. Kept under a roof. |
| Duty cycle | A few hours each spring, some rows until August. |
| Accuracy and tolerances | Depth within 5 mm; roller 0.5 mm clear of throat and blocks. |
| Available materials and components | Birch plywood, a thick plastic board, threaded rod, flat bar, two common bearings. |
| Manufacturing constraints | No welding, no lathe. |
| Maintenance requirements | Roller changed with eight screws and four nuts. |
| Safety requirements | A stone at walking pace bends or breaks nothing. |
| Cost constraints | 121.67 EUR; about 37 EUR beside the wheel hoe. |
| Acceptance criteria | Tests T1 to T9 (`commissioning/acceptance-tests.md`). |

## How it works

- **Drive:** press discs and roller sit clamped on one axle. One turn is 628 mm of row, so the number of pockets sets the distance.
- **Roller:** its top runs forward under a brush. The brush holds back what does not lie in a pocket. In front the pocket passes a close curve, opens below the axle and drops the seed behind the opener.
- **Opener:** a pointed flat bar in front of the hopper, held by two bolts in a slot.
- **Covering:** the discs press both sides of the furrow, a chain draws soil over it.
- **Float:** the hoe's pivot rod carries the front. The second rod sits in a hole of 20, so the drill follows the ground 33 mm up and down whatever the hands do. Lifted, it hangs on that rod and the roller stands still.

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.95 (S1: the drill's weight keeps the opener down at its deepest). That is why the opener stops at 35 mm.
- **One axle for discs and roller** means the distance can only be 628 mm divided by the pockets. Other distances need another roller.
- **81 N at the middle depth is more than the 60 N a person keeps up without tiring.** Rake first and sow shallow.
- **Not measured:** pocket sizes, slip, seed damage, push. Pockets are drawn for usual seed sizes. Tests T3, T4, T6 and T7 answer that.

## Acceptance criteria

1. The model checks C1 to C16 and the calculation checks S1 to S10 pass.
2. Tests T1 to T4 pass before use. T5 to T9 follow in use.
3. An independent review is recorded and the maintainer releases the revision.
