# Build instructions: AC-BP-HS revision D

**DRAFT: not released for construction.** Revision D has no independent review and no physical test yet. Revision C is the released revision.

The English shaving horse, from one size of timber, 45 x 95. Dimensions are in millimetres. Drawings: HS-001 general arrangement, HS-002 parts, HS-003 joints and clamp (its letters are used below), HS-004 cutting plan. Each step has a figure in `construction/figures/` (step-1.svg to step-12.svg).

## Skills needed

- Measuring and marking to 1 mm, and to 0.5 mm with a marking gauge; setting a sliding bevel to an angle and sawing to it.
- Ripping 45 x 95 along its length against a fence or a guide, and planing a strip square.
- Drilling 11 and 13 mm holes square through 45 to 90 mm of timber on a punched centre, with a drill guide or a drill press; boring a flat-bottomed recess.
- Sawing and chiselling a notch to a push fit.
- Cutting threaded rod with a hacksaw and locking two nuts against each other.

## Before you start

Time: an estimate, not a measured figure: about a day for one person.
Assistance: a second person to turn the beam over and stand it on its trestles (step 7); the finished horse weighs about 21 kg.
Preparation: a flat floor, on which the horse is levelled in step 7; eye and hearing protection for sawing and drilling; the tools in `materials/tools.csv` and the material in `materials/bom.csv` at hand.

- Every 6 x 80 screw gets a 3.5 mm pilot hole, 80 mm deep. Countersink where the text says so.
- Keep knots out of the arms' holes and notch, and out of the crossbar.
- Clamp small pieces; never hold them by hand at a saw.
- Several bolt holes sit at the smallest edge and end distances EN 1995-1-1 allows (`engineering/calculations/results.md`, Narrow margins). Mark them with a marking gauge from one face, punch the centre and drill square. The arms' holes have 0.3 mm to spare from the arms' edges.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | stock_mm | per_stock_piece | notes |
|---|---|---|---|---|---|---|---|---|---|
| P01 | Beam half | T45x95 | 2 | 1270 | 95 | 45 | 1270 | 1 | two, screwed face to face |
| P02 | Crosspiece | T45x95 | 2 | 360 | 95 | 45 | 360 | 1 | on edge under the beam |
| P03 | Leg | T45x95 | 4 | 350 | 95 | 45 | 350 | 1 | both ends cut 15 degrees, parallel |
| P04 | Main post | T45x95 | 2 | 301 | 95 | 45 | 305 | 1 | top cut 15 degrees; the long edge faces the seat |
| P05 | Near post | T45x95 | 2 | 346 | 95 | 45 | 350 | 1 | top cut 15 degrees; the long edge faces the seat |
| P06 | Table bearer | T45x95 | 2 | 300 | 46 | 45 | 300 | 2 | one 45 x 95 ripped down the middle gives two |
| P07 | Table plank | T45x95 | 2 | 520 | 88 | 45 | 520 | 1 | 45 x 95 ripped to 88 wide |
| P08 | Arm | T45x95 | 2 | 810 | 95 | 45 | 810 | 1 | three 13 mm holes and a notch for the foot bar (HS-002) |
| P09 | Foot bar | T45x95 | 1 | 500 | 46 | 45 | 500 | 2 | ripped from 45 x 95; round the edges |
| P10 | Seat board | T45x95 | 5 | 240 | 95 | 45 | 240 | 1 | across the beam; round the edges |
| P11 | Crossbar | T45x95 | 1 | 180 | 45 | 45 | 180 | 2 | from a ripped strip, planed to 45 x 45; 13 mm hole end to end; edges rounded |
| P12 | Inner cleat | T45x95 | 2 | 90 | 95 | 45 | 90 | 1 | flat under the beam, against the crosspiece |
| P13 | Outer cleat | T45x95 | 1 | 90 | 60 | 45 | 90 | 1 | ripped to 60 wide; flat under the beam's rear end |
| P14 | Front outer cleat | T45x95 | 1 | 90 | 48 | 45 | 90 | 1 | ripped to 48 wide; flat under the beam's front end |

## Steps

1. **Cut the timber.** Cross-cut the 3 lengths of 4200 mm as HS-004 and `materials/stock-plan.csv` show: trim 10 mm off each end first, then cut the parts in order along each length. Label each piece with its part number as you cut it.
   Tools: Hand saw or circular saw, tape measure, square, pencil
   Details: length 1: P01 1270, P01 1270, P08 810, P08 810 | length 2: P07 520, P07 520, P09 500, P02 360, P02 360, P03 350, P03 350, P03 350, P03 350, P05 350, P12 90 | length 3: P05 350, P04 305, P04 305, P06 300, P10 240, P10 240, P10 240, P10 240, P10 240, P11 180, P12 90, P13 90, P14 90
   Drawing: The timber lengths and their cuts, from the stock plan
   Check: Every piece at its stock_mm within 1 mm and square at both ends; the two beam halves P01 alike within 1 mm.
   If outside limits: Recut a long piece. Cut a short piece again from the last length, which has 1231 mm to spare.
2. **Rip the strips and cut the angles.** Rip one 300 mm piece down the middle for the two bearers P06, and the foot bar P09, to 46 wide; the table planks P07 to 88; the outer cleats P13 to 60 and P14 to 48. Rip a strip for the crossbar P11 and plane it to 45 x 45. Cut both ends of each leg P03 at 15 degrees, parallel, to 346 mm between the long points. Cut the tops of the posts P04 and P05 at 15 degrees: 301 and 346 are their long edges.
   Tools: Rip saw or table saw, hand plane, sliding bevel or protractor, hand saw, clamps
   Details: P06, 2 of 300 x 46 from one piece | P09 500 x 46 | P07, 2 of 520 x 88 | P11 180, planed to 45 x 45 | P13 90 x 60; P14 90 x 48 | P03, 4, ends at 15 degrees, parallel, 346 long point to long point | P04, 2 of 301, and P05, 2 of 346, on the long edge; tops at 15 degrees
   Drawing: The ripped parts and the angled ends of the legs and posts
   Check: The four legs alike within 1 mm laid side by side; every post top at 15 degrees to the bevel; P11 square and 45 x 45 within 1 mm.
   If outside limits: Make a short leg or post again from the last length's spare. A wrong angle: recut it if the piece stays long enough, or make it again.
3. **Drill and notch the arms; drill the crossbar.** Mark each arm P08 on the centreline of its face with a marking gauge, from the foot end: the pivot at 430, the lower crossbar hole at 665 and the upper at 725. Punch the centres and drill each arm on its own, square, with a drill guide or a drill press: through 45 mm the bit wanders less than through both arms. Saw and chisel the notch in the edge that will face the seat, 22.5 to 67.5 from the foot end and 46 deep, a push fit on P09. Drill P11 13 mm end to end through its centre, half way from each end, and round its four long edges to about 5 mm.
   Tools: Drill with a drill guide or a drill press, wood bit 13 mm and 180 mm long, marking gauge, centre punch or awl, square, saw, 25 mm chisel and mallet, hand plane
   Details: three 13 mm holes at 430, 665 and 725 from the foot end, on the centreline | 85 from the upper hole to the arm's end | notch 22.5 to 67.5 from the foot end, 46 deep, in the edge towards the seat | P11 drilled end to end, half from each end | P11's long edges rounded about 5 mm
   Drawing: The arms' holes and notch, and the crossbar's hole
   Check: On both faces of each arm, every hole's centre within 0.3 mm of the centreline, measured from both edges; the upper hole 85 mm or more from the end; the foot bar P09 pushes into both notches.
   If outside limits: A hole more than 0.3 mm off the centreline is nearer an edge than EN 1995-1-1 allows (SETOUT-ARM-EDGE): make that arm again from the last length's spare. A crossbar whose two drillings miss each other by more than 1 mm: make it again.
4. **Drill the posts and crosspieces; cut the rods.** On the outer face of each main post P04, bore the recess, 35 mm across and 14 mm deep, centred on the centreline 82.5 mm from the bottom; then the 11 mm hole in its centre. One main post is the mirror of the other. Clamp the two P04 together and drill the 13 mm pivot hole 195 mm from the bottom, on the centreline. Drill each near post P05 11 mm, 82.5 mm from the bottom. Drill each crosspiece P02 11 mm at 65 and 295 mm from one end, on the centreline. Cut the rods: M12, two of 325; M10, one of 205, one of 176 and four of 115. File the ends so that a nut starts.
   Tools: Drill, wood bits 11 and 13 mm, Forstner or flat bit 35 mm, marking gauge, square, clamps, hacksaw and file
   Details: P04 recess 35 across and 14 deep, on the outer face | P04 and P05, 11 mm at 82.5 from the bottom | P04 13 mm pivot at 195 from the bottom, both posts clamped together | P02 11 mm at 65 and 295 | rods: M12 2 x 325; M10 205, 176 and 4 x 115
   Drawing: The holes in the posts and crosspieces, and the main posts' recesses
   Check: Recesses 14 mm deep within 0.5 mm and flat; every 11 mm post hole 80 mm or more from the bottom; the pivot holes 195 mm from the bottom within 2 mm; a nut runs onto every rod end.
   If outside limits: Deepen a shallow recess. A post hole nearer the bottom than 80 mm is nearer the end than EN 1995-1-1 allows (SETOUT-POST-END): make that post again.
5. **Beam.** Lay the beam halves P01 (1270 mm) face to face, ends and edges flush, and screw them together (HS-003 C): four screws from each side at 190, 380, 850 and 1050 mm from the rear end, alternately 30 and 65 mm above the underside; on the other side 65 and 30, so that they miss each other. Drill the two 11 mm holes through both halves, square, on the centreline, 545 and 715 mm from the rear end.
   Tools: Drill/driver with Torx 30 bit, 3.5 mm pilot bit with a countersink, wood bit 11 mm and 180 mm long, clamps, square
   Details: 8 screws 6 x 80 | at 190, 380, 850 and 1050 from the rear end | 30 and 65 above the underside, alternating, the other side 65 and 30 | 11 mm holes at 545 and 715 from the rear end | holes square through 90 mm
   Drawing: The beam halves screwed together face to face
   Check: Ends and edges flush within 1 mm; a 11 mm bit in each hole lines up with a square stood on the beam's face.
   If outside limits: A hole more than 2 mm out of square across the beam: glue an 11 mm dowel into it, let it set and drill again.
6. **Trestles.** Lay a crosspiece P02 flat and put two legs P03 on its outer face, their tops level with its top edge and their feet splayed outwards. Clamp them, drill 11 mm through each leg from the crosspiece's hole, and bolt them with the 115 mm M10 rods, a washer and nut at each end. Drive the joint's two screws (HS-003 B): 29 mm beside the bolt and 28 mm above or below it, one high on the right, one low on the left. Make the second trestle the same.
   Tools: Drill, wood bit 11 mm, 3.5 mm pilot bit, drill/driver with Torx 30 bit, 17 mm spanners, clamps, rule
   Details: 2 legs P03 on the outer face of each crosspiece P02 | leg tops level with the crosspiece's top edge | M10 x 115, a washer and nut at each end | 2 screws 6 x 80 per joint, 29 beside and 28 above or below the bolt, at the smallest spacing EN 1995-1-1 allows
   Drawing: The legs bolted to the crosspieces
   Check: Each leg's bolt 49.2 mm from its top cut within 2 mm; the two trestles alike, stood back to back; no split at a screw.
   If outside limits: A screw that splits the wood: take it out and drive a new one 10 mm further along the grain, away from the bolt and the edge. Trestles that differ by more than 2 mm: slacken the bolt and set the leg again.
7. **Cleats; trestles to the beam.** Turn the beam upside down. Screw the inner cleats P12 to it, flat and square across it, their outer edges 105 mm from the rear end and, at the front, 1177 mm from it (HS-003 D). Stand each trestle on the beam, its crosspiece against the outer edge of its cleat and its legs outside the cleat; two screws through the crosspiece into the cleat's edge and two through the cleat up into the beam. Then screw the outer cleats P13 at the rear and P14 at the front, tight against the crosspieces and between the legs, with two screws each up into the beam. Turn the horse over onto a flat floor.
   Tools: Drill/driver with Torx 30 bit, 3.5 mm pilot bit with a countersink, square, tape measure
   Details: P12 outer edges 105 from the rear end and 1177 from it at the front | crosspieces against the P12s' outer edges, legs outside | 2 screws through each crosspiece into its P12; 2 through each P12 into the beam | P13 (60 wide) at the rear, P14 (48 wide) at the front, 2 screws each | horse turned over onto a flat floor
   Drawing: The cleats and trestles under the beam
   Check: On the flat floor the horse rocks 3 mm or less; the crosspieces square to the beam.
   If outside limits: Pare the long leg's foot; do not pack the short one.
8. **Posts.** Stand the near posts P05 at 545 mm and the main posts P04 at 715 mm from the rear end, one of each on both sides of the beam, their long edges towards the seat and the recesses of P04 outwards. Put in the M10 rods, 205 mm through P05 and 176 mm through P04, with a washer and nut at each end; the washers and nuts of P04 sit in its recesses. Lay a straightedge along the tops: the four slopes must lie in one plane. Tighten, then drive the joint's two screws in each post (HS-003 B), countersunk on P04.
   Tools: 17 mm spanners, straightedge, drill/driver with Torx 30 bit, 3.5 mm pilot bit with a countersink, clamps
   Details: P05 at 545 and P04 at 715 from the rear end | long edges towards the seat | M10 x 205 through P05; M10 x 176 through P04 | P04's washers and nuts in the recesses, rod ends 2 mm inside the faces | 2 screws per post, countersunk on P04
   Drawing: The posts bolted to the beam
   Check: Nothing on the main posts' outer faces stands proud: a 45 x 95 offcut slides over them (CLEAR-NUTS has 1.6 mm to spare); the four post tops lie in one plane under the straightedge.
   If outside limits: A nut or rod end proud: deepen the recess or cut the rod back. A high post top: plane it down to the plane of the others.
9. **Table.** Set the two bearers P06 side by side between the posts, their top edges level with the post tops and their near ends 24 mm short of the table's near end (HS-003 F). Drive two screws through each post into the bearer beside it, countersunk flush. Lay the planks P07 side by side on the posts and bearers, centred on the beam, and drive three screws up through each bearer into its plank.
   Tools: Drill/driver with Torx 30 bit, 3.5 mm pilot bit with a countersink, straightedge, clamps
   Details: 2 bearers P06, 300 long, between the posts | bearer tops level with the post tops | near ends 24 short of the table's near end | 2 screws from each post, countersunk flush | 2 planks P07, 520 x 88; 3 screws up through each bearer
   Drawing: The bearers and table planks
   Check: No screw or metal shows on the table's top; a straightedge across both planks rocks 1 mm or less.
   If outside limits: A screw point showing: take the screw out and drive it again square, 20 mm along. A high plank: plane it level.
10. **Seat.** Screw the seat boards P10 across the beam from its rear end, edge to edge, two screws each, 22 mm either side of the seam between the beam halves, the heads 3 mm deep. Round the outer edges well.
   Tools: Drill/driver with Torx 30 bit, 3.5 mm pilot bit with a countersink, rasp or hand plane, sandpaper
   Details: 5 boards P10, 240 x 95, from the rear end: 475 of seat | 2 screws each, 22 either side of the seam | heads 3 mm deep | outer edges rounded
   Drawing: The seat boards
   Check: Boards tight together and flush; no screw head above the surface; no sharp edge.
   If outside limits: Drive a proud screw deeper; plane or sand a step between boards.
11. **Clamp.** Slide an M12 pivot rod through an arm P08, a washer, both main posts, a washer and the other arm, the notches towards the seat and the longer ends down. A washer and two nuts at each end: turn the first nut until it just touches, back it off a quarter turn and lock the second against it. Fit the crossbar P11 between the arms in the lower holes on the second M12 rod, a washer at each end, fastened the same way. Push the foot bar P09 into the notches, equal both sides, and drive one screw through it into each arm. File the rod ends smooth and cap or tape them: they pass beside the user's shins and hands. Grease the pivot rod lightly; leave the table and the crossbar bare.
   Tools: Two 19 mm spanners (18 mm for ISO 4032 nuts), file, drill/driver with Torx 30 bit, 3.5 mm pilot bit
   Details: M12 x 325 pivot: arm, washer, posts, washer, arm | M12 x 325 crossbar rod in the lower holes | a washer and two locked nuts outside each arm | foot bar P09 in the notches, 1 screw into each arm | rod ends filed and capped | pivot greased; table and crossbar bare
   Drawing: The clamp: arms, crossbar and foot bar on their rods
   Check: The arms, 810 mm long, swing freely and fall open by themselves; with the crossbar in the lower holes the gap over the table is more than 45 mm (test T1).
   If outside limits: Arms that bind: back the nuts off further. An arm that rubs a post's nut: see step 8.
12. **Finish and test.** Oil the seat, beam and legs if you like, not the table or the crossbar. Fix the nameplate (`design/drawings/nameplate.svg`) on the beam's side. Do the tests in `commissioning/acceptance-tests.md` in order and record them in `commissioning/test-record.csv`.
   Tools: The scales and straps in materials/tools.csv, tape measure, feeler gauge or shims
   Details: oil on the seat, beam and legs only | nameplate on the beam's side | tests T1 to T6 in order | T5 rigged as commissioning/acceptance-tests.md describes | results in commissioning/test-record.csv
   Drawing: The finished horse, with the nameplate on the beam's side
   Check: T1 to T6 passed and recorded.
   If outside limits: A failed test stops use until the cause is found, corrected and the test repeated.
