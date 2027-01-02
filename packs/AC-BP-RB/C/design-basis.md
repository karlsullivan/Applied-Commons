# Design basis: AC-BP-RB revision C

## Need and use

- **Capability:** cultivate soil and prepare beds.
- **Enables:** vegetables on wet, shallow, stony or unsuitable ground; a place for nursery plants from the propagation bench AC-BP-PB.
- **Replaces:** bought planters and bed kits.
- **Depends on:** treated timber, a galvanised rod, a plastic membrane, soil, water in dry weeks.

## When to build it

| Ground | Do this |
|---|---|
| Drains, can be dug, not contaminated | Permanent beds without a box: loosen with a fork or broadfork, keep feet off, add compost. No timber, no bought soil |
| Wet in spring, shallow, stony or full of roots | This bed: 260 mm of soil above the wet, open to the ground below |
| Contaminated, or paved | Not this bed: it is open below, and roots reach the ground |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Growing vegetables, herbs and nursery plants outdoors, in soil, on level or gently sloping ground. |
| Required performance | Holds 260 mm of soil, wet or dry, without breaking, opening or bulging more than 15 mm. Drains to the ground below. |
| Capacity and working envelope | 2.42 m2 of growing area; 0.62 m3 of soil. Reach 586 mm from a long side to the middle. |
| Height | 290 mm; soil 30 mm below the edge. Fixed. A third course needs new calculations. |
| Operating environment | Outdoors, all year, with frost. Timber in service class 3. |
| Duty cycle | Filled all year. One person leaning on the edge. No standing on the edge, no vehicle within 1 m. |
| Accuracy and tolerances | Parts within 2 mm. Bed level within 5 mm. |
| Available materials and components | 28 x 145 treated deck board in 4500 mm lengths, 70 x 70 posts, deck screws, M10 rod: all in an Estonian shop on 2026-12-29. |
| Manufacturing constraints | Saw, drill and driver. No glue, no welding. |
| Maintenance requirements | Yearly inspection; boards replaced from outside without emptying the bed. |
| Safety requirements | No creosote and no old salvaged treated timber. Rod ends short and capped. |
| Cost constraints | 70.10 EUR for the priced lines of the box, 136.70 EUR with bagged soil. Not priced: `MEMBRANE`, `GRAVEL`, `ENDSEAL`. |
| Acceptance criteria | Tests T1 to T7 (`commissioning/acceptance-tests.md`). |

## How it works

- **Size from the stock.** Three boards of 4500 mm make the whole wall: two sides from each of two boards, four ends from the third. Under 35 mm of each board is left over (C1).
- **Posts inside.** The boards are screwed to the posts from outside. A board can be unscrewed and changed while the soil stands.
- **One rod.** The soil pushes the long sides apart most at their middle. An M10 rod ties them there, 105 mm above the gravel, where the full push acts, and 150 mm below the soil's surface.
- **Timber kept off the soil.** Shops treat deck boards for use above ground. The seller of the board priced here advises against long contact with the ground. So a dimpled membrane, dimples towards the timber, keeps the soil off boards and posts and lets water run down; and the wall stands on 50 mm of gravel, not on soil.
- **No bottom.** Water drains and roots go on into the ground, which is loosened 200 mm deep first: 460 mm for roots in all (C8).

## Loads

| Load | Value | Factor |
|---|---|---|
| Soil at rest, waterlogged to the surface | 15 kN/m2 for each metre of depth | 1.35 |
| Person kneeling in the bed, or a heap of compost | 2.5 kN/m2 | 1.5 |
| Person leaning outward on the edge | 250 N at the worst place | 1.5 |
| Drained soil, for the long-term bulge | 10 kN/m2 for each metre of depth | 1.0 |

Timber: as C16, service class 3, gamma_M 1.3. k_mod by the shortest load that acts: 0.50 soil alone (S11 to S13), 0.65 with a surcharge, 0.70 with a person leaning.

## Assumptions and limits

Assumptions A1 to A5 are in `engineering/calculations/results.md`.

- The boards are not strength graded (A2). Test T1 loads each one as hard as the calculation counts on (S14).
- Frost pressure is not calculated (A5). Test T7 measures the bed after its first winter.
- Service life is not known, and none is claimed.
- Ground slope 1:20 or less along the bed: the high side is dug in, the wall stays level.
- No protection from water voles, slugs or deer.

## Acceptance criteria

1. The model checks C1 to C15 and the calculation checks S1 to S14 pass.
2. Tests T1 to T6 pass on the built bed, and T7 after its first winter.
3. An independent review is recorded and the maintainer releases the revision.
