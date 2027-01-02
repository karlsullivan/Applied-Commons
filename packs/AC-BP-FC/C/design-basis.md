# Design basis: AC-BP-FC revision C

## Need and use

- **Capability:** make hard fruit give up its juice.
- **Enables:** pressing apples and pears on the day they are picked, without a freezer.
- **Replaces:** freezing and thawing; pounding in a tub; a bought crusher.
- **Depends on:** a press, AC-BP-FP or another.

## When to build it

| You have | Build |
|---|---|
| 50 kg of apples or more in a season | This |
| Less, and room in the freezer | Freeze the fruit whole, thaw it, press it |
| Berries, grapes | Nothing: bruise them with a stick |
| Several hundred kilos | A crusher with a motor. This one is not made for it |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Apples and pears for a household press. |
| Required performance | 5 kg in 7 minutes or less; 18 of 20 bits 6 mm or less. |
| Capacity and working envelope | Halved fruit up to 80 mm; hopper of 5.5 litres. |
| Operating environment | Outdoors or in a shed, on firm ground. Hosed down after use. |
| Duty cycle | Some hours each autumn. |
| Accuracy and tolerances | Drum round within 1 mm; gap 3 mm or more everywhere. |
| Available materials and components | Construction timber, aspen sauna boards, a kitchen board, stainless rods. |
| Manufacturing constraints | No welding, no lathe. |
| Maintenance requirements | Teeth, bearings and breaker plate replaced one by one with a screwdriver. |
| Safety requirements | Stops when the hand stops. Teeth 200 mm or more below the rim. |
| Cost constraints | 208.97 EUR; about 103 EUR beside the press. |
| Acceptance criteria | Tests T1 to T9 (`commissioning/acceptance-tests.md`). |

## How it works

- **Teeth:** screw heads stand 4 mm out of the drum. They scrape and tear, they do not cut. Sixteen rings of four cover the whole width; no two neighbouring rings bite at once.
- **Breaker plate:** the drum's top runs towards it and wedges the fruit in. What passes the gap is small enough. Washers behind the plate set the gap.
- **Drum:** eight discs of kitchen board, screwed to each other and clamped on a stainless rod. A cross pin in a groove turns it, so a slack nut does not stop it. The pin is thin, 5 mm: its hole is the shaft's weakest place.
- **Bearings:** two plastic blocks. A stainless sleeve turns in them, wet with juice. No grease near the fruit.
- **Wheel:** solid, so no arm sweeps past the frame. Its 4 kg carry the drum over hard spots.
- **Tread:** a foot on it holds the crusher down.

## Assumptions and limits

Assumptions A1 to A4 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.90 (S3: the shaft holds at the drum's cross pin). Without a foot on the tread it can tip (S9).
- **Speed and effort are estimates** from the size of motors on bought mills. Tests T4 and T5 answer them.
- **150 N on the grip give 394 N at the teeth.** Whether that is enough for the hardest apples is not known. If not: smaller pieces.
- **No motor, no drill on the shaft.** The open hopper is only acceptable because the drum stops with the hand.

## Acceptance criteria

1. The model checks C1 to C16 and the calculation checks S1 to S10 pass.
2. Tests T1 to T3 and T7 pass before the fruit is used. The others follow in use.
3. An independent review is recorded and the maintainer releases the revision.
