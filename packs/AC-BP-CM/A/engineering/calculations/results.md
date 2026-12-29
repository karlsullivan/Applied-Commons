# Calculations: AC-BP-CM revision A

Written by `calc.py` from `design/parameters.json` (sha256 `ab988c23ce89`), with accalc version 4. The geometry checks are in `design/model-report.md`.

| ID | Check | Action | Resistance | Utilisation | Pass |
|---|---|---|---|---|---|
| S1 | the pads hold the bar when the chain jams | 1500 N | 4000 N | 0.38 | yes |
| S2 | a yoke carries its nuts' pull | 143.9 N/mm2 | 235 N/mm2 | 0.61 | yes |
| S3 | the four rods stand a jam at the greatest height | 233.8 N/mm2 | 640 N/mm2 | 0.37 | yes |
| S4 | the frame hardly sways over the bar while cutting | 0.07298 mm | 0.5 mm | 0.15 | yes |
| S5 | the bar bows no more than allowed | 1.988 mm | 3 mm | 0.66 | yes |
| S6 | a hand on the grip keeps the mill flat on the ladder | 67.2 N | 100 N | 0.67 | yes |
| S7 | the frame stays square when pushed at one end only | 1507 N | 5760 N | 0.26 | yes |
| S8 | one person can push it | 240.9 N | 250 N | 0.96 | yes |
| S9 | one person can lift it | 19.7 kg | 25 kg | 0.79 | yes |
| S10 | the ladder hardly sags between its rungs | 0.09267 mm | 0.5 mm | 0.19 | yes |
| S11 | the two screws of an end block carry the ladder's end | 566.5 N | 722.2 N | 0.78 | yes |
| S12 | four chock screws keep a small log from being pushed along | 375 N | 3900 N | 0.10 | yes |

Governing: S8 at 0.96.

## Basis of each check

- **S1:** nuts at 8 N m give 3333 N in each rod; both yokes, two faces each, friction only.
- **S2:** twice that torque would still not bend it; hole for the pad's screw taken off.
- **S3:** 136 mm of rod free between the nuts, held at both ends.
- **S4:** steady pull of the chain 165 N.
- **S5:** 1.4 mm because the saw hangs on its root, no hand holding it, and 0.6 mm for 30 N up or down on the chain.
- **S6:** saw 265 mm outside the ladder's near side; without the hand the mill may tip towards the saw.
- **S7:** 250 N at the saw against a stuck tip; each corner has two M8 screws 28 mm apart.
- **S8:** 115 N into the wood, 68 N for the rails sliding, 58 N for the near yoke, which the chain pulls against the log; level ground.
- **S9:** mill 11.4 kg, saw with bar 8.3 kg.
- **S10:** rungs 1024 mm apart, each packed up on the log.
- **S11:** ladder 19 kg, half of it, and the whole mill with a pressing hand over this end; screws 6 x 120, 50 mm in the block, end grain taken at a third.
- **S12:** log 200 mm thick, 2 m long, 50 kg; its own friction left out.

## Time, chips, weight

- A cut 450 mm wide and 4 m long: about 15 minutes, 0.26 m a minute (A1, A2). A cut half as wide takes half the time. Not measured.
- Such a cut makes about 43 litres of loose chips, taken as three times the wood.
- Log 450 mm thick and 4 m long: 0.64 m3, about 509 kg green.
- Mill 11.4 kg; with a saw 19.7 kg. Ladder 19 kg.

## Assumptions

- A1: a saw of about 60 cc gives 3300 W, drives its chain at 20 m/s, weighs 7 kg ready to work, and its centre of mass lies 150 mm behind the bar's root. Look yours up.
- A2: sawing along the grain takes 1.5 times the energy measured for sawing across it (sources S2), and 70 % of the engine's power reaches the wood. Neither was found measured for a ripping chain.
- A3: a chain that jams pulls with 1000 N, about five times its steady pull at full torque, for the flywheel's push. Not measured.
- A4: friction 0.15 between oily steel faces, 0.35 between steel and wet wood.
- A5: green logs weigh 800 kg/m3.
- A6: the push into the wood is 0.7 times the pull of the chain.
- A7: the bar bends like a solid strip of steel; bars made of three sheets bend more.
