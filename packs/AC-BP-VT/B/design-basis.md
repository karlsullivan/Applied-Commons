# Design basis: AC-BP-VT revision B

## Need and use

- **Capability:** make dense concrete parts in moulds: slabs, blocks, caps, posts.
- **Enables:** stiffer concrete with less water and cement; smooth faces; many castings without tamping.
- **Replaces:** tamping by hand, as in AC-BP-PM.
- **Depends on:** a mould that closes well, 230 V with a 30 mA protection switch, a mixer for more than one mould at a time.

## When to build it

| You need | Do this |
|---|---|
| Slabs for one path | Tamp by hand: AC-BP-PM alone |
| Hundreds of slabs, or shapes that cannot be tamped | This table |
| A floor or wall poured on the spot | A poker vibrator, not a table |
| Moulds over 55 kg full, or larger than 960 x 570 mm | Not this table |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Compacting concrete in one clamped mould at a time. |
| Required performance | 3 g or more in a full mould at 50 turns a second. |
| Capacity and working envelope | One mould up to 960 x 570 mm and 55 kg full; clamp height 113 mm above the top, others with other rods. |
| Operating environment | Under a roof, level firm floor, above 5 degrees; wet concrete about. |
| Duty cycle | Up to 60 seconds a mould, then a pause of 3 minutes or more. |
| Accuracy and tolerances | Main ribs flat within 0.5 mm under the motor. |
| Available materials and components | Film-faced plywood, C24 battens, rubber mounts, a bought motor and a bought switch lead. |
| Manufacturing constraints | Saw, drill press or guide, clamps, torque wrench. No welding, no wiring. |
| Maintenance requirements | Motor off with four nuts; every wooden part can be made again alone. |
| Safety requirements | No bare moving part; power off within reach; no restart after a power cut. |
| Cost constraints | 773.89 EUR, of which motor and switch lead 492 EUR. |
| Acceptance criteria | Tests T1 to T11 (`commissioning/acceptance-tests.md`). |

## How it works

- **Motor:** unbalanced weights on its shaft pull outwards with 3335 N, 50 times a second. It hangs crosswise under the middle, so the table moves up and down and a little lengthways, never across.
- **Why lengthways:** the wedges of the mould press across it. Shaking in that direction would work them loose.
- **Grid:** two main ribs take the motor's bolts directly. Four cross ribs and two edge ribs carry the top. Without cross ribs the sides of the top would flap in step with the motor.
- **Plywood ribs, not timber:** a timber rib 100 mm high shrinks 1 to 2 mm as it dries and the motor's bolts go slack. Plywood on edge hardly shrinks.
- **Rubber mounts:** the table swings on them about 16 to 18 times a second, far below the motor's 50, so little of the shaking reaches the stand.
- **Clamps:** two wooden beams press the ends of the mould's walls down. Their rods stand in open notches: loosen the nut two turns, lower the rod's washer out of its recess and swing the rod out. While it is tight the washer sits in the recess and cannot slip out.
- **Stiffeners:** the mould's base rests on three bearers. Between them it would drum in step with the motor. Four battens screwed under the base stop that.
- **Stand:** legs and rails, braced by plywood at the back and both ends. The front is open to reach nuts and cable.

## Loads

| Load | Value |
|---|---|
| Motor | 3335 N, turning |
| Full mould | 54 kg |
| Acceleration, full mould | 3.9 g in the middle, 6.1 g at the ends |
| Acceleration, half full | 5.1 g in the middle |
| Clamp rod | 1500 N, one turn of the nut after the beam touches |
| Motor rod | 8300 N, 20 Nm |

## Assumptions and limits

Assumptions A1 to A7 are in `engineering/calculations/results.md`.

- The highest use of a limit is 0.92 (S3: the table on its rubber swings far more slowly than the motor turns).
- **Least load: a mould half full, 67 kg moving in all.** With an empty mould the shaking rises to 7.2 g, the table swings faster than S3 allows and the stand may hop.
- **S3 rests on a guess at the rubber's stiffness** (A2), a third either way. Test T3 measures it before the motor first runs; S3 holds only if T3 passes.
- **Not measured:** the movement, the noise, how long the glued ribs and the mould stand it. Tests T4, T10 and T11 answer that.
- **The mould's walls** were reckoned for 6.2 kPa in AC-BP-PM; the table gives less by calculation (S16). Watch the wedges in test T5.
- **Its own weight decides the shaking:** a lighter mould is shaken harder. For moulds under 40 kg full, turn the motor's weights down as its maker says, both ends alike.

## Acceptance criteria

1. The model checks C1 to C12 and the calculation checks S1 to S19 pass.
2. Tests T1 to T8 pass before regular use. T9 to T11 follow.
3. An independent review is recorded and the maintainer releases the revision.
