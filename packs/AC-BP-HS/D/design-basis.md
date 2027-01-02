# Design basis: AC-BP-HS revision D

## Use

One seated user shaves wood with a drawknife or spokeshave: tool handles, stakes, shakes, chair parts, spoons roughed out. Indoors or under a roof (service class 2); it may be carried outside in dry weather.

## The mechanism

A rigid frame, two arms (P08) joined by a foot bar (P09) and a crossbar (P11), turns on one rod through the main posts, 135 mm below the table's top measured square to it. The feet push the foot bar away; the crossbar comes back and down on the work. There is no link and no second pivot.

- The crossbar meets the table at every thickness from 5 to 95 mm, in two pairs of holes: 235 mm above the pivot for 5 to 45 mm, 295 mm for 45 to 95 mm.
- Grip is 1.2 to 2.1 times the foot push (results.md, "The clamp").
- Let go, the frame hangs open: gap about 61 mm in the lower holes and 109 mm in the upper ones.
- The pull drags the crossbar towards the user, which tightens the grip. The calculated hold leaves this out.

## Duty

| Load | Value | Basis |
|---|---|---|
| Drawknife pull to hold | 250 N | assumption, measured in T4 |
| Foot push for that hold | 350 N or less | assumption: the pull's own reaction plus 100 N; measured in T4 |
| Foot push, strength | 700 N | about what seat friction and the pull can hold the user against |
| Pull, strength | 400 N | assumption |
| User | 120 kg, x 1.5 for sitting down hard | chosen |
| Friction, wood on wood | 0.3, at both faces of the work | low end for smooth dry wood; USDA Wood Handbook gives 0.3 to 0.5 dry, 0.7 to 0.9 near fibre saturation (S11) |

Pull and foot push both act through the user's body, so they do not tip the horse. The tipping checks take a 200 N push from outside.

## Fit

- Seat 450 mm. Allowed 440 to 500: change `seat_height` and rebuild; do not shorten finished legs, because the arms need their clearance from the floor.
- Small user: reach is checked for women of the 5th percentile (back of knee to sole 360 mm, S8; buttock to back of knee 441 mm, S12), sitting well forward. It passes only with little to spare, so a smaller user must try the reach first (REACH 0.97).
- The clamp frame is 275 mm wide over the arms; the thighs pass outside it.
- The foot bar's centre is 92 to 129 mm above the floor.

## Limits

| Parameter | Range |
|---|---|
| Seat height | 440 to 500 mm |
| Beam length | 1265 to 1400 mm |
| Table slope | 12 to 18 degrees |
| Work | 5 to 95 mm |

A combination inside the ranges can still fail a check: `build.py` reports it. Timber is 45 x 95 mm, C18 or better.

## Narrow margins

14 checks reach 0.85 or more: HOLD-UPPER, OPEN-UPPER, REACH, CLEAR-FRONT, CLEAR-NUTS, CLEAR-NEAR, TABLE-NEAR, TIP-SIDE, SETOUT-ARM-TOP, SETOUT-ARM-EDGE, SETOUT-POST-TOP, SETOUT-POST-END, SETOUT-JOINT-EDGE, SETOUT-JOINT-BOLT. `engineering/calculations/results.md`, Narrow margins, gives for each what it depends on, the value at which it reaches 1.0, what happens there and what confirms it. HOLD-UPPER, REACH, OPEN-UPPER and the clearances are limits of use: at 1.0 the work slips (risk 1), the foot bar is out of reach or a part knocks; no part is loaded harder. TIP-SIDE is a fall, checked with factors of 1.5 on the push and 0.9 on the weight. The set-out checks sit at the smallest edge and end distances of EN 1995-1-1: SETOUT-ARM-EDGE leaves 0.3 mm, so the instructions ask for the arms' holes within that of the centreline, and SETOUT-JOINT-BOLT leaves less than 0.5 mm for screws that no strength check counts.

## Acceptance

T1 to T6 in commissioning/acceptance-tests.md, all passed and recorded, and an independent review.

## What is assumed and open

- Pull, foot push and friction are not measured.
- Bark, sap film, mud or ice lowers friction below the value used.
- Softwood arms, table and crossbar wear: life is not known.
- Thin, flexible work (chair spindles) can buckle under the crossbar rather than hold.
