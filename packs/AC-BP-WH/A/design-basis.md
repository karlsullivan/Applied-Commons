# Design basis: AC-BP-WH revision A

## Need and use

- **Capability:** keep a garden or a small field free of weeds without spray and without kneeling.
- **Enables:** row crops on more ground than one person can hoe by hand.
- **Replaces:** a hand hoe between the rows; a bought wheel hoe.
- **Depends on:** crops sown or planted in straight rows, 250 mm apart or more.

## When to build it

| You have | Build |
|---|---|
| Rows 250 mm or more apart, 200 m2 or more | This |
| Raised beds, close or mixed planting | A hand hoe |
| Turf or old weeds with thick roots | First a spade or a plough: this blade skids over them |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Cutting young weeds between rows, breaking a crust. |
| Required performance | 80 % of the weeds gone after one pass; up to 196 m2 an hour at 20 m a minute, turning not counted. |
| Capacity and working envelope | Cut 163 mm wide; 10, 30 or 50 mm deep with level cheeks. |
| Operating environment | Soil dry enough to crumble. Kept under a roof. |
| Duty cycle | A few hours a week from April to September. |
| Accuracy and tolerances | Wheel within 2 mm sideways; holes within 1 mm of each other from cheek to cheek. |
| Available materials and components | Birch plywood, planed spruce, threaded rod, flat bar, two common bearings. |
| Manufacturing constraints | No welding, no lathe. One size of rod and one bit for all of it. |
| Maintenance requirements | Stirrup off with four nuts; a new one is one bent bar. |
| Safety requirements | A stone at walking pace bends or breaks nothing. |
| Cost constraints | 119.81 EUR, about 66 EUR of it used up in one hoe. |
| Acceptance criteria | Tests T1 to T9 (`commissioning/acceptance-tests.md`). |

## How it works

- **Blade:** flat bar bent to a stirrup, sharp in front and behind. It hangs on a rod and swings about 6 degrees each way until the second rod stops it. Pushed, its front edge dips and cuts; pulled, the rear edge does. It cuts on both strokes and shakes off the weeds.
- **Wheel:** carries the front and keeps the depth. It runs ahead of the blade.
- **Pole:** turns on one rod between the cheeks; a second rod locks it in one of three holes.
- **Depth:** the pair of holes for the stirrup sets it. Hands higher by 100 mm lift the blade by about 25 mm.
- **Other tools:** a tool as wide as the packers, or one that goes between the cheeks, bolts to the same six holes.

## Assumptions and limits

Assumptions A1 to A6 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.85 (S4: the rods do not split the pole).
- **A person keeps up 60 N without tiring (source S1).** That is about 10 mm depth. 85 N at 15 mm is work for minutes at a time, 155 N at 30 mm for single hard spots.
- **Not measured:** push, wear of the soft steel blade, life of a plywood wheel on wet ground. Tests T5, T8 and T9 answer that.

## Acceptance criteria

1. The model checks C1 to C16 and the calculation checks S1 to S15 pass.
2. Tests T1 to T4 pass before use. T5 to T9 follow in use.
3. An independent review is recorded and the maintainer releases the revision.
