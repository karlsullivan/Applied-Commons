# Design basis: AC-BP-FS revision A

## Need and use

- **Capability:** cut and shape timber parts.
- **Enables:** table tops, doors, bench tops and wide shelves from your own dried boards.
- **Replaces:** a wide planer, or paying a joinery for its use.
- **Depends on:** dry boards (AC-BP-DR, AC-BP-SK), a plunge router, a pair of sawhorses (AC-BP-SH), a class M extractor.

## When to build it

| You have | Do this |
|---|---|
| One board, once | A hand plane, two straight sticks and an hour |
| Many boards under about 250 mm wide | A bought planer-thicknesser: many times faster |
| Boards or glued panels of 250 to 500 mm, or badly twisted ones | This sled |
| Wider than 500 or longer than 1400 mm | Cut or split it first, flatten the pieces, glue them. Or wait for a larger revision |

Cut boards to rough length before flattening. A bend that costs 10 mm of thickness over 2.4 m costs about 2.5 mm over half the length.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Flattening both faces of dry boards and glued panels. |
| Required performance | Flat within 0.5 mm over 1 m; thickness equal within 0.5 mm. |
| Capacity and working envelope | Boards to 1400 x 500 mm; finished 16 to 44 mm on the tray, 44 to 74 mm without it. |
| Operating environment | Workshop, or outdoors on a dry day. |
| Duty cycle | Now and then: hours a month, not a production machine. |
| Accuracy and tolerances | Rails straight within 0.2 mm and in one plane; holes for the pin within 1 mm. |
| Available materials and components | 45 x 95 C24, birch plywood 12 and 18 mm, M10 bolts, a 30 mm cutter; shops read in December 2026. |
| Manufacturing constraints | Circular saw, drill, jigsaw, hand plane. |
| Maintenance requirements | Rails and sled can be planed or remade alone. |
| Safety requirements | The cutter cannot reach rails, bolts or screws; the sled cannot leave the rails; it is locked during each cut. |
| Cost constraints | 218.70 EUR with the cutter, without router and extractor. |
| Acceptance criteria | Tests T1 to T8 (`commissioning/acceptance-tests.md`). |

## How it works

- **Bed:** two sheets of 18 mm plywood glued together, with a 45 x 95 rail on edge along each side. Bed and rails are one piece: if the bed gives a little on its sawhorses, board and sled move together.
- **Tray:** a loose platform 30 mm high. Thin boards lie on it, so that the cutter need not reach far down.
- **Sled:** a trough 800 mm long. The router slides in it for 550 mm. Two blocks stop it, so the cutter stays 10 mm or more from the rails.
- **Steps:** a bolt through the sled's cleat locks the sled to the rail. Two holes in the cleat and a row of holes 40 mm apart give steps of 20 mm.
- **Holding:** plywood strips screwed round the board, and wedges. They are 12 mm high, under the lowest cut. No clamp stands in the cutter's way.
- **Direction:** the cutter turns clockwise seen from above. The uncut wood must lie to the left of the way it moves (S1). Pushing the router away from you, that means: start at the right end, work to the left.

## Why a small cutter

Cutters of 50 mm are common on such sleds and need half the crossings. This design uses 30 mm because:

- The router's maker allows only cutters rated above the router's highest speed, here 22000 rpm (S1). Of the cutters read in one shop, those of 39 and 50 mm are limited to 16000, one of 28 mm to 18000. The 30 mm cutter chosen stands 24000 (S2).
- The shop names a hand router among the machines for the 30 mm cutter, but only router table and CNC for the 39 and 50 mm ones (S2).

A dial set too high, or knocked, then does not overspeed the cutter.

## Loads

| Load | Value |
|---|---|
| Router and hands on the sled | 6.1 kg and 100 N |
| A person leaning on sled or rail end | 500 N |
| Cutter on the board | motor about to stall, 2100 W at 27 m/s |

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- **Your router decides two sizes:** its base (drawn: 170 mm) and how far the cutter reaches below it (needed: 45 mm). Measure both before cutting. The reach of the router read was not in its manual.
- Flatness is calculated from sags; how straight you make the rails counts most.
- Time, cutter wear and dust in the air are not measured.
- Plywood on which water or wet boards have lain does not stay flat. Dry boards only.
- The highest use of a limit is 0.92, the cutter's speed (`results.md`).

## Acceptance criteria

1. The model checks C1 to C17 and the calculation checks S1 to S11 pass.
2. Tests T1 to T5 pass before the first cut, T6 to T8 on the first board.
3. An independent review is recorded and the maintainer releases the revision.
