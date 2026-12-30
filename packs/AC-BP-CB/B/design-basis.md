# Design basis: AC-BP-CB revision B

## Need and use

- **Capability:** process organic matter.
- **Enables:** compost for the raised bed AC-BP-RB and for open beds; garden and kitchen waste kept on the site.
- **Replaces:** bought composters and bagged compost.
- **Depends on:** boards, screws, a thermometer, and enough green and brown material at one time.

## When to build it

| You have | Do this |
|---|---|
| A little waste each week and no hurry | One heap on the ground, or a ring of welded mesh. It rots cold, in a year or more, and weed seeds live |
| Four to seven sound pallets, heat-treated (stamp HT), not painted | Stand them up as bays and tie them. Same work, almost free |
| 0.79 m3 of material at a time, several times a year, and no good pallets | These bays |
| Waste with meat, dairy or fat, or many rats | Not these bays: they are open below and have 15 mm gaps |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Hot composting of garden waste, raw kitchen vegetables and stable manure, outdoors, for the site's own use. |
| Required performance | Holds a full, wet heap in any bay with the next one empty. Lets air in at the sides. The front opens from the top down. |
| Capacity and working envelope | Three bays of 0.79 m3. The smallest heap that heats well is 0.76 m3 (S6). |
| Height | 990 mm; heap 900 mm. Fixed. A higher wall needs new calculations. |
| Operating environment | Outdoors, all year, on soil. Timber wet all the time: service class 3. |
| Duty cycle | Full for months. Turned two to four times a batch, by hand. |
| Accuracy and tolerances | Parts within 2 mm, frame within 10 mm. The front boards need 25 mm of bearing. |
| Available materials and components | 22 x 150 sawn boards, 45 x 45 battens, deck screws: all in an Estonian shop on 2026-12-29. |
| Manufacturing constraints | Saw, drill and driver. |
| Maintenance requirements | Back, end and front boards change from outside without touching the frame. |
| Safety requirements | No treated or painted timber against the compost. No claim that the heap kills germs. |
| Cost constraints | 164.00 EUR for the priced lines. Not priced: `GRAVEL`, `THERMO`. |
| Acceptance criteria | Tests T1 to T7 (`commissioning/acceptance-tests.md`). |

## How it works

- **Size.** A smaller heap loses its heat too fast. The bay is the smallest that passes (C2), so the boards stay short and thin.
- **Three bays.** Turning moves the heap one bay along and brings its outside in.
- **Size from the stock.** Wall boards, front boards and battens are each three from a 3000 mm length (C3).
- **Air.** Gaps of 15 mm between boards, and a layer of twigs below.
- **Two front rails.** A full bay pushes its walls apart. The rails tie the walls at the foot and at the top; the back boards tie them behind. The rails stay on when the front boards are out.
- **Ends that do not split.** Rails and back boards run 20 mm past the end walls, so their end screws stand 55 mm from the board's end (C15).
- **Front boards.** They drop into a 30 mm channel behind the front stops. Screws in their lower edges keep the gaps.
- **Untreated boards.** Preservative stays out of the compost. The boards rot and are replaced: a board costs 4.10 EUR.

## Loads

| Load | Value | Factor |
|---|---|---|
| Moist heap, 900 mm high | 7 kN/m3, half of it sideways | 1.35 |
| Material heaped higher, or a fork pressing | 1 kN/m2 on top | 1.5 |

Timber: as C16, service class 3, k_mod 0.55 (long-term, for all loads), gamma_M 1.3.

## Assumptions and limits

Assumptions A1 to A4 are in `engineering/calculations/results.md`.

- The boards are not strength graded (A2). Test T1 sorts them.
- **Screws near ends.** At the front stops and back battens the screws stand 25 mm from the ends of the wall boards and 20 mm from the batten's loaded edge. EN 1995-1-1 asks for 54 and 32. There is no room for that beside the rails. Pilot holes, checks S10 and S11 and test T4 stand in for it.
- An empty set without stakes tips at a gust of roughly 21 m/s. The stakes are not calculated (A4).
- Service life is not known, and none is claimed.
- The heap is not assumed to reach a germ-killing temperature everywhere: its outside stays cool.

## Acceptance criteria

1. The model checks C1 to C15 and the calculation checks S1 to S11 pass.
2. Tests T1 to T6 pass on the built set, and T7 each spring.
3. An independent review is recorded and the maintainer releases the revision.
