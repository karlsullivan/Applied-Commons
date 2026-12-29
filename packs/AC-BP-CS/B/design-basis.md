# Design basis: AC-BP-CS revision B

## Need and use

A table saw cuts a board square across only if the board is held to a true fence and carried past the blade without turning. The saw's mitre gauge is short and turns easily. This sled runs in both mitre slots and carries the board on a flat base against a long fence that can be set square to 0.5 mm in a metre.

- **Capability:** crosscutting boards to length, square and repeatable, by one person.
- **Works with:** the outfeed bench AC-BP-OF, for long boards; the other workshop packs, whose parts it cuts.
- **Replaces:** a mitre gauge or a bought sled.
- **Not for:** ripping, sheets, round stock, or boards wider than 210 mm or thicker than 45 mm.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Crosscutting sawn or planed boards on a table saw with a 250 mm blade, a riving knife and two mitre slots. |
| Required performance | Every board cut through in one pass. Ends square within 0.5 mm in 200 mm. The length stop repeats within 0.5 mm. |
| Capacity and working envelope | Boards to 210 mm wide and 18 to 45 mm thick. The board reaches 150 mm or more past the blade on the held side. Length stop from about 195 to 340 mm. |
| Height | The base raises the board 18 mm above the saw table. The blade stands 70 mm or less above the table. |
| Mitre slots | Reference 19 x 9.5 mm, 150 mm each side of the blade (assumption A1): measured before building. |
| Operating environment | A dry or sheltered workshop, service class 1 or 2. |
| Duty cycle | Workshop use, by hand feed; push of 150 N or less. |
| Accuracy and tolerances | Fence square to the blade within 0.5 mm/m, set by the five-cut test. Runner side clearance 0.15 mm. Other parts within 1 mm. |
| Available materials and components | C24 45 x 95 and 45 x 145, 18 mm birch plywood, M8 fittings, structural screws, clear polycarbonate, a beech offcut. |
| Manufacturing constraints | Hand-held power tools and the saw itself. No welding, no turning. |
| Maintenance requirements | Fence re-squared, runners waxed, clamps checked: `operation/maintenance.md`. |
| Safety requirements | The blade is covered from above and behind through the whole stroke. The sled cannot be pushed on until the blade comes out. Both sides of the cut are held. Hands stay on the fence outside the red strip. No metal within 35 mm of the blade's plane. |
| Cost constraints | 133.35 EUR for the priced lines, 60.24 EUR when an offcut serves for the plywood. Not priced: `BEECH`, `PC5`, `S5x90E`, `S5x60E`, `ROD8`, `PAINT`. |
| Acceptance criteria | Tests T1 to T9 (`commissioning/acceptance-tests.md`). |

## How it works

The operator stands at the trailing edge and pushes the fence. The board lies on the base in front of the fence, held down by a pad on each side of the blade. The blade enters at the leading edge through the bridge, runs through the base and the board, and goes on into the fence until the sled meets the travel stop.

- **Cut through.** A round blade cuts less far at the board's top than at its bottom. With its top 5 mm above the board the blade reaches 35 mm behind its axis at the board's top face. The sled stops with the axis 25 mm in front of the fence, so the cut is finished 10 mm before the stop (C3, C4).
- **Blade exit.** At that point the blade reaches 77 mm behind the fence's face at the base's top: through the 45 mm fence and 32 mm into its foot. The foot covers it there, with 63 mm of timber left behind it (C5, C6). The exit block on top covers a blade that was set too high.
- **Travel stop.** A plywood block clamped to the saw table ahead of the sled. If it slips, the blade has 63 mm of timber still to pass.
- **Cover.** Clear polycarbonate, 150 mm wide, from the ledger on the fence to the bridge: 43 mm above the highest blade and 50 mm above the thickest board.
- **One piece after the kerf.** The bridge and the fence, uncut above the blade, hold the two halves of the base together (C7, S15).
- **Squaring.** The foot turns about one M8 bolt and is moved along a slot at the other, 500 mm away. After the five-cut test two screws lock it.
- **Hold-down.** An M8 stud turns in a T-nut under each bracket and presses a loose plywood pad on the board. The load drives the T-nut into the timber.
- **Length stop.** A plywood plate on the fence's face, on two bolts through a slot, left of the blade. That side is held down, so the measured piece cannot shift between stop and blade.

## Saw guard

A guard mounted over the blade, or on the riving knife, strikes the bridge and the fence and must come off for this sled. The sled's cover, exit block and travel stop take its place, and only while the sled is on the saw. The riving knife stays on. Whether this exchange is acceptable is for the independent review and the maintainer to decide before release.

## Loads

| Load | Value | Factor |
|---|---|---|
| Push on the fence, at its end | 150 N | 1.5 |
| Board pushed against the length stop | 150 N | 1.5 |
| Hold-down, each: 0.5 N m on the knob | 312 N | 1.5 for strength, 1.0 for the joint staying tight |
| Sled lifted or caught by one end | 150 N at the edge | 1.5 |
| Hand leaning on the cover | 100 N | 1.5 for strength, 1.0 for bending |

Timber: C24, k_mod 0.9 (short-term), gamma_M 1.3. Clamped joints are checked to stay tight by friction, with the preload from T = K F d.

## Assumptions and limits

Assumptions A1 to A8 are listed in `engineering/calculations/results.md`. The ones to settle first:

- **A1:** the saw's sizes are references. Measure, change `design/parameters.json`, run both programs.
- **A3, A4:** friction and clamp force. Tests T3 to T5 check them on the built sled.
- **A5:** the structural screw's values, from the assessment of the screw bought.

The table needs 340 mm or more behind the blade's axis for the travel stop, or an outfeed bench at the same height to clamp it to.

## Acceptance criteria

1. The model checks C1 to C26 and the calculation checks S1 to S19 pass with the measured saw's sizes.
2. Tests T1 to T9 pass on the built sled.
3. An independent review is recorded and the maintainer releases the revision.
