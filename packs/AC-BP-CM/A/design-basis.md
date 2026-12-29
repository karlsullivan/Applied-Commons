# Design basis: AC-BP-CM revision A

## Need and use

- **Capability:** saw logs into boards and beams.
- **Enables:** your own timber for sheds, benches, doors and frames, dried in AC-BP-SK.
- **Replaces:** a hired mobile sawmill, or bought boards, for a few logs at a time.
- **Depends on:** a chainsaw and somebody trained in its use; fuel, chain oil, a file.

## When to build it

| You have | Do this |
|---|---|
| Straight logs a lorry can reach, more than a few cubic metres | Hire a mobile band sawmill: thinner kerf, more boards, less work |
| A few logs, or logs nobody can move | This mill |
| Thick slabs and beams | This mill: few cuts, little waste |
| Thin boards | A bandsaw. Here each cut turns 8 mm of wood into chips: with boards of 25 mm, a quarter of the log |
| A small saw of 40 to 50 cc | Logs to 250 mm at most, slowly. One maker asks for 52 cc or more (S1) |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Sawing round logs along the grain, outdoors, where they lie. |
| Required performance | Boards even in thickness within 3 mm. |
| Capacity and working envelope | Logs to 450 mm thick and 4 m long, with a bar of 600 mm; boards of 20 to 150 mm. |
| Operating environment | Outdoors on firm ground. Never in a building: exhaust gas kills. |
| Duty cycle | A few logs a year; cuts of up to a quarter of an hour. |
| Accuracy and tolerances | Four rods level within 0.5 mm; ladder straight within 2 mm. |
| Available materials and components | Steel tube cut to length, M8 and M12 fixings, C24 timber; shops read in December 2026. |
| Manufacturing constraints | Metal saw and drill. No welding, no holes in the bar. |
| Maintenance requirements | Every part can be made again alone. |
| Safety requirements | The tip of the bar is covered; both hands have a place away from the chain; the log cannot roll; no steel lies in the way of the chain. |
| Cost constraints | 154.30 EUR without the saw. |
| Acceptance criteria | Tests T1 to T10 (`commissioning/acceptance-tests.md`). |

## How it works

- **Frame:** two cross rails lie over the log, 300 mm apart, joined by two end pieces. They slide on the ladder, later on the sawn face.
- **Yokes:** beside the saw's body and before the tip, the bar is clamped between two pairs of short tubes with steel pads. The pads press on the bar's middle; the chain runs free round them.
- **Rods:** four M12 rods carry the yokes. Nuts above and below the end pieces set the height, and so the board's thickness.
- **Hood:** timber covers the tip on its end, both sides and above. Chips fall out below.
- **Grip:** a tube 200 mm above the frame for the left hand. The right hand stays on the saw's throttle.
- **Which way:** the saw lies on its side with the clutch cover up. You walk with the log on your left. The chain then cuts with the edge that runs towards the saw. It pulls the saw against the log and does not throw it back.
- **Ladder:** two straight timbers on edge with five rungs. It rests on a block at each end of the log, in height with its top.
- **End blocks:** the first cut is always made with the mill set to 150 mm. It passes 55 mm under the ladder, below blocks and screws (C14).

## Loads

| Load | Value |
|---|---|
| Steady pull of the chain | 165 N |
| Chain that jams | 1000 N along the bar |
| Push of the person | 250 N at most; 241 N needed on level ground |
| Hand on the grip, downwards | 100 N |
| Log | 509 kg, 450 mm thick and 4 m long, green |

## Assumptions and limits

Assumptions A1 to A7 are in `engineering/calculations/results.md`.

- **Your saw decides:** length and width of the bar, the chain, how deep the body reaches below the bar. Measure them before you cut steel.
- **A shorter bar** saws narrower logs: bar length less 150 mm.
- The highest use of a limit is 0.96, the push needed (`results.md`). Slope the log a little downhill; keep the chain sharp and the rails waxed.
- Pushing force, time, evenness of boards and vibration are not measured.
- **Vibration** is not calculated. The saw's manual gives its figure for each hand. The European action value is 2.5 m/s2 over eight hours (S4): with 5 m/s2 at the handle it is reached after two hours of sawing.
- Your saw's maker may not allow it to be used on a mill. Ask.

## Acceptance criteria

1. The model checks C1 to C18 and the calculation checks S1 to S12 pass.
2. Tests T1 to T6 pass with the engine off, before the first cut; T7 to T10 on the first log.
3. An independent review is recorded and the maintainer releases the revision.
