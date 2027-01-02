# Design basis: AC-BP-FP revision A

## Need and use

- **Capability:** turn a glut of fruit into juice that keeps, or into cider and vinegar.
- **Enables:** heated and bottled juice, cider, vinegar; pomace for compost or animals.
- **Replaces:** a bought basket press.
- **Depends on:** fruit made soft first; a pan and a thermometer.

## When to build it

| You have | Build |
|---|---|
| 50 kg of apples or more in a season | This |
| A few kilos of berries | A cloth hung over a bowl |
| Tonnes | A larger press, or a pressing service |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Juice for a household from apples, pears and berries. |
| Required performance | 0.5 kg of juice or more from each kg of apples. |
| Capacity and working envelope | About 11 kg in four layers of 250 x 250 x 50 mm; 2 t. |
| Operating environment | Outdoors in dry weather or in a shed, on a firm floor. Kept dry. |
| Duty cycle | Some days each autumn, a few fillings a day. |
| Accuracy and tolerances | Racks flat within 1 mm; frame square within 3 mm. |
| Available materials and components | Construction timber, birch plywood, aspen sauna boards, M12 rods, a car jack. |
| Manufacturing constraints | No welding, no lathe. |
| Maintenance requirements | Racks, cloths and tray come out without tools. |
| Safety requirements | The frame carries one and a half times the jack's 2 t. Only aspen, cloth, silicone and stainless steel touch the juice. |
| Cost constraints | 287.20 EUR for the priced lines. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Stack:** rack, cloth full of fruit, rack, and so on. The juice has 25 mm to the nearest rack instead of the whole width of a basket. It runs off between the slats.
- **Force:** the jack stands upright on the pressing plate and pushes against the head beam. Blocks fill the space as the stack sinks: two at the start, the third when the jack has reached its end.
- **Frame:** four rods M12 pull base and head together, 4905 N each at 2 t. They run in the gaps between the beams, so no beam is drilled. Glued posts keep the frame square and carry nothing while it presses.
- **Oil:** the pressing plate has a rim. What drips from the jack stays there. A silicone mat covers the plate's underside.
- **Tray:** bought, with one hole of 25 mm in front of the frame, over the bucket.

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.89 (S1: the fruit gets the pressure wanted). The frame's highest is 0.78, shear in the head beam.
- **No larger jack.** With 6 t the beams would break.
- **The yield is expected, not measured.** It depends most on how soft the fruit is. Test T5 answers it.
- **Whole hard apples give next to nothing.** Crush them, or freeze them whole and thaw them. A crusher is not part of this pack.

## Acceptance criteria

1. The model checks C1 to C15 and the calculation checks S1 to S12 pass.
2. Tests T1 to T4 pass before anyone drinks the juice. T5 to T8 follow in use.
3. An independent review is recorded and the maintainer releases the revision.
