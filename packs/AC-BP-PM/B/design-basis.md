# Design basis: AC-BP-PM revision B

## Need and use

- **Capability:** make concrete paving slabs from cement, sand and stone.
- **Enables:** paths between beds and buildings, a dry floor in front of a workshop, slabs under a water tank or a shed's posts where the ground is firm.
- **Replaces:** bought slabs.
- **Depends on:** cement, clean sand and stone, a scale, a place above 10 degrees.

## When to build it

| You need | Do this |
|---|---|
| Fewer than about 40 slabs | Buy them: the moulds do not pay |
| A path of 10 m and more | These moulds |
| A place for a car | Not these slabs. Buy blocks of 60 to 80 mm |
| A floor in one piece | Pour a slab on the spot instead |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Casting flat slabs for footpaths. |
| Required performance | Slabs alike within 3 mm; bending strength of concrete C30/37. |
| Capacity and working envelope | Two slabs and a test bar in each mould; four moulds. |
| Operating environment | Under a roof, 10 to 25 degrees, level floor. |
| Duty cycle | One casting a day. How many castings a mould lasts is not known (test T7). |
| Accuracy and tolerances | Bays 400 within 2 mm, walls 50 within 0.5 mm. |
| Available materials and components | Film-faced plywood, planed battens, screws; shop read on 2026-12-30. |
| Manufacturing constraints | Saw, router or chisel, drill driver. |
| Maintenance requirements | Every part can be made again alone. |
| Safety requirements | A slab is light enough for one person; cement stays off skin and out of lungs. |
| Cost constraints | 207.90 EUR for four moulds, without paint, oil and plastic sheet. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Base:** plywood, smooth film up, on three bearers that leave room for fingers.
- **Walls:** two long and four cross walls, 50 mm high. The cross walls sit in housings 6 mm deep in the long walls. Nothing is screwed.
- **Cleats and wedges:** one long wall leans on a loose packing strip and a fixed cleat. Three pairs of wedges press the other against the cross walls.
- **Taking apart:** wedges and packing strip out; both long walls then move sideways off the concrete; the cross walls then stand loose; the bar goes out at one end, a slab at the other, and the second slab follows when the inner cross walls are lifted away. No wall is pulled up while concrete presses on both its sides.
- **Test bar:** 50 x 50 x 400 mm of the same concrete, for a strength test with bags of cement as the weight.
- **Which side up:** the side struck off and brushed is walked on. The film makes the other side smooth and slippery: it goes down.
- **Order of the bays:** the same mould can be made with other bays; change `slab` and `bar_w` and run the checks.

## Loads

| Load | Value |
|---|---|
| Wheel of a full barrow, or a heel | 1500 N |
| Wet concrete and tamping on a wall | 6.2 kPa |
| A pair of wedges | 300 N |

## Assumptions and limits

Assumptions A1 to A8 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.93 (S2: a corner carries the wheel on a full bed).
- **A slab without bed under a corner breaks.** The whole slab must lie on its bed.
- **Frost:** wet slabs that freeze need concrete with 4 to 6 % of fine air bubbles, made with an admixture. Without it they may scale or crack. Whether slabs from this mould stand a winter is not tested (T8). De-icing salt makes it worse.
- **Vibrating table:** tamping only is calculated. The walls and wedges are not checked for vibration.
- Slabs made here have no CE mark and no declared strength.

## Acceptance criteria

1. The model checks C1 to C11 and the calculation checks S1 to S13 pass.
2. Tests T1 to T6 pass on the first casting. T7 and T8 follow with use.
3. An independent review is recorded and the maintainer releases the revision.
