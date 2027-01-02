# Construction instructions: AC-BP-OF revision B

**DRAFT, NOT BUILD-READY.** These steps have not been checked by an independent reviewer or by a physical build.

## Skills needed

- Measuring and marking to 1 mm, and checking a frame square by its diagonals.
- Straight, square crosscuts with a circular saw or hand saw; angled cuts for the braces; ripping plywood against a straightedge guide.
- Drilling pilot holes square to the face and to a depth, and driving screws flush without splitting the timber.
- Gluing and clamping.
- Setting a surface to another with a straightedge and feeler gauges or spacers.

## Before you start

Time: an estimate, not a measured figure: 8 to 12 hours for one competent person, plus the glue's curing time.
Assistance: a second person for steps 5, 6, 8 and 9: the bench weighs about 78 kg with the top.
Preparation: measure the saw and set its values in `design/parameters.json` (README, "Before cutting"), then rebuild; a level floor with room for the frame beside the saw; eye and hearing protection for sawing and drilling, a dust mask for sanding.

- Every length below comes from the saw's values. Check `saw_table_height` with a tape from the floor to the table at the blade, on the floor where the saw will stand.
- Tools: see materials/tools.csv. Material: see materials/bom.csv.
- Safety: clamp the workpiece; never hold it by hand while sawing. Keep both hands behind the saw's cutting line. Read the tool makers' instructions.
- Work on a level floor. All dimensions are in millimetres. Measure from the same end of every piece.
- Let the timber stand in the workshop for a few days before cutting, so that it adjusts to the room's moisture.
- The rail joints and the braces use structural screws 5 x 90 with an ETA: Rotho Blaas HBS, or fischer PowerFast II CTP (materials/procurement.md), always in 3 mm pilot holes. Do not use ordinary wood screws there: the calculations depend on the structural screw's values.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | notes |
|---|---|---|---|---|---|---|---|
| P01A | Top panel A (left) | PLY18 | 1 | 534 | 1000 | 18 | edges at the gaps and the saw side chamfered 2 mm |
| P01B | Top panel B (middle) | PLY18 | 1 | 268 | 1000 | 18 | edges at the gaps and the saw side chamfered 2 mm |
| P01C | Top panel C (right) | PLY18 | 1 | 684 | 1000 | 18 | edges at the gaps and the saw side chamfered 2 mm |
| P02 | Shelf | PLY18 | 1 | 1450 | 950 | 18 | corner notches 140 x 135 mm; a 140 x 90 mm notch at each end for the middle legs |
| P03 | Leg lamina | T45x95 | 12 | 860 | 95 | 45 | two laminae glued and screwed make one leg; six legs, two of them middle legs |
| P04 | Long rail | T45x95 | 5 | 1360 | 95 | 45 | two upper, two lower, one middle (upper) |
| P05 | Short rail | T45x95 | 4 | 950 | 95 | 45 | two upper, two lower |
| P06 | Back brace | T45x95 | 1 | 1509 | 95 | 45 | ends parallel, cut at 73.9 deg to the long edges; length along each long edge |
| P07 | End brace | T45x95 | 2 | 1036 | 95 | 45 | ends parallel, cut at 66.5 deg to the long edges; length along each long edge |

## Steps

1. **Cut the timber.** Follow OF-004 and materials/stock-plan.csv: 8 lengths of 3600 mm. Cut 12 P03 leg laminae at 860, 5 P04 long rails at 1360 and 4 P05 short rails at 950. Use a stop block, so that each set comes out the same length within 1 mm. Cut the braces P06 (1509 on each long edge, ends parallel at 73.9 deg to the long edges) and P07 (two, 1036, ends at 66.5 deg) from the lengths marked for them, or leave them long and mark them from the frame in step 8. Mark the screw holes of P04 and P05 from OF-002 on their outer faces. Each P05 has a third pair of holes for the middle leg, 397.5 mm from its front end: mark that end "front".
   Tools: Saw, square, tape measure and a stop block
   Details: 8 lengths of 3600 mm | 12 P03 at 860 | 5 P04 at 1360 | 4 P05 at 950
   Drawing: The timber lengths and their cuts, from the stock plan
   Check: Count the parts and measure each against the parts table within 1 mm; every end square when checked with a square.
   If outside limits: Recut a long or out-of-square part; replace a short one from the offcuts shown in the stock plan.
2. **Laminate the legs and fit the feet.** For each of the six legs, spread D3 glue thinly over one 95 mm face of a P03 lamina and press a second lamina onto it, ends and edges flush. Drive six 5 x 70 screws (3 mm pilot) through one lamina, 25 mm from each edge, at heights 273, 506.5, 740 mm from the bottom end (OF-003 E). These heights stay clear of the rail and brace screws. Clamp, wipe off the glue that squeezes out, and leave it to cure for the time on the glue label. Mark which face has the screw heads: on a corner leg it is the inner face; on a middle leg it is the back face. When the glue has cured, drill into the centre of each leg's bottom end, on the glue line, for the M10 T-nut (the hole size on the T-nut's packet, usually 12 or 13 mm), as deep as the foot's stud plus 10 mm. Drive the T-nut in flush and screw a foot in until the leg's end stands 20 mm above the floor (OF-003 G).
   Tools: Drill with a 3 mm bit and the T-nut's bit, driver, clamps, glue spreader
   Details: 6 screws 5 x 70 per leg at 273, 506.5, 740 mm | T-nut on the glue line | foot set to 20 mm
   Drawing: Six laminated legs with their T-nuts and feet
   Check: Each leg straight along its length, with no gap at the glue line; each T-nut flush and square; every foot set to 20 mm.
   If outside limits: Clamp and reglue an open glue line before the glue cures; a T-nut that is not square comes out and goes into a new hole on the glue line.
3. **Build the front frame.** Lay two corner legs on a flat floor with their screw-head (inner) faces down, so that the face that will be the front is up. Lay one P04 across them at the top, flush with the leg tops, with each end flush with a leg's outer edge. P05 will later cover these ends. Lay a second P04 with its top 250 mm above the floor, that is 250 less 20 mm above the legs' bottom ends. Check the frame with a square, then drill 3 mm pilots 90 mm deep and drive two structural screws 5 x 90 per joint (OF-003 A): 60 mm from the rail end, 35 and 60 mm below the rail top.
   Tools: Drill with a 3 mm bit, driver, square, tape measure
   Details: 2 screws 5 x 90 per joint | 60 mm from the rail end | 35 and 60 mm below the rail top
   Drawing: Front frame: two legs and two long rails
   Check: Every rail screw within 2 mm of its mark, its head flush and no split at a rail end; the frame's diagonals equal within 2 mm.
   If outside limits: A screw that split the rail end comes out: move the joint to sound timber or replace the rail.
4. **Build the back frame** in the same way. Check that the two frames match: lay one on the other. The back frame faces the saw.
   Tools: Drill with a 3 mm bit, driver, square, tape measure
   Details: 2 screws 5 x 90 per joint | the front frame's set-out
   Drawing: Back frame: the same as the front
   Check: Laid on the front frame, the back frame matches it within 2 mm at every rail and leg.
   If outside limits: Reset the rail of whichever frame differs from OF-003 before going on.
5. **Put the shelf in and bring the frames together.** The shelf cannot go in later: it is wider than the gap between the upper rails. Cut P02 to 1450 x 950 mm, cut a notch 140 x 135 mm out of each corner, and at each end a notch 140 mm deep and 90 mm wide whose edge nearer the front is 362.5 mm from the front edge, for the middle legs (OF-002). Stand the back frame up on its feet, inner faces of the legs toward you, and have a helper hold it or clamp it to a trestle. Lay the shelf on its lower rail, the back edge flush with the frame's outer face and the back legs in the notches, and rest the shelf's front part on two blocks 250 mm tall standing about 200 mm in front of the back legs. Bring the front frame up from the front: its lower rail slides under the shelf's front edge and its legs enter the notches. Clamp the shelf to both lower rails and pull the blocks out at the ends.
   Tools: Circular saw or hand saw, jigsaw for the notches, two clamps, two blocks 250 mm tall, a helper
   Details: Shelf 1450 x 950 mm | corner notches 140 x 135 mm | end notches 140 x 90 mm
   Drawing: The shelf on the back frame's lower rail, the front frame brought up
   Check: The shelf lies on both lower rails, its back edge flush with the back frame's outer face, each leg in its notch without forcing.
   If outside limits: Ease a notch that binds; forcing the frames splits the rail ends.
6. **Join the frames with the short rails and the middle legs.** Stand a middle leg in each end notch of the shelf, its screw-head face toward the back and its foot on the floor at the same setting as the others. Fit a P05 across each end, at the top and at the lower rail level, its front end at the front. Each P05 covers the ends of the two P04s and lies flat on the legs' end faces; the lower ones slide in under the shelf's ends. Drive two structural screws 5 x 90 per joint (OF-003 B): at the corner legs 80 mm from the rail end, at the middle legs through the holes 397.5 mm from the front end; 35 and 60 mm below the rail top. Before tightening, check that the diagonals of the frame in plan differ by no more than 3 mm. The outer frame must measure 1450 x 950 mm. Then screw the shelf down with 32 screws 5 x 45 on the rail centrelines (3 mm pilot, at most 150 mm apart, positions in OF-002 and panels.dxf).
   Tools: Drill with 3 mm and 3 mm bits, driver, tape measure, a helper
   Details: 2 screws 5 x 90 per joint | 32 screws 5 x 45 in the shelf | frame 1450 x 950 mm
   Drawing: The frames joined with the short rails and the middle legs
   Check: The plan diagonals differ by no more than 3 mm; all six feet touch the floor; the outer frame measures 1450 x 950 mm within 2 mm.
   If outside limits: Loosen the short-rail screws, push the frame square and retighten them before the shelf is screwed down.
7. **Fit the middle rail.** The fifth P04 lies against the back faces of the two middle legs, between the short rails, its top flush with the upper rails: its front face is 452.5 mm from the frame's front face. Drive two structural screws 5 x 90 at each end from its back face, 60 mm from the rail end, 35 and 60 mm below its top (OF-003 A). Lay a straightedge across the three upper long rails at several places: their tops must be in one plane within 1 mm.
   Tools: Drill with a 3 mm bit, driver, straightedge
   Details: Front face 452.5 mm from the frame's front | 2 screws 5 x 90 at each end
   Drawing: The middle rail on the two middle legs
   Check: A straightedge across the three upper long rails shows their tops in one plane within 1 mm.
   If outside limits: Plane down a high rail, or reset a low one at its joints; recheck before the top goes on.
8. **Fit the braces.** Each brace lies in the plane of the rails, between the shelf and the upper rail, with its ends flush with the frame's outer faces (OF-003 C and D). Seen from outside, every brace rises to the left. Put an 18 mm plywood offcut on the lower short rail under the brace's lower corner, and push the upper corner against the underside of the upper short rail. Check against the marks: the brace's lower edge crosses the outer edge of the leg 261 mm (back) or 268 mm (ends) above the leg's bottom end, and its upper edge crosses the other leg's outer edge at 752 or 745 mm. An end brace passes over the middle leg's outer face; it is not screwed there. If you left the braces long, mark the end cuts now in line with the frame's outer faces, take the brace off and cut. Clamp the brace and drive two structural screws 5 x 90 at each end, 15 mm either side of its centreline and on the leg's centreline (96 mm along the brace from the end cut on P06, 98 mm on P07), 3 mm pilot 90 mm deep. Fit the back brace P06 first, then the two end braces P07.
   Tools: Saw for the brace ends, drill with a 3 mm bit, driver, clamps, an 18 mm plywood offcut
   Details: P06 ends at 73.9 deg | P07 ends at 66.5 deg | 2 screws 5 x 90 at each end
   Drawing: The back brace and both end braces
   Check: Each brace bears at both corners, its screws sit on the leg's centreline, and the frame does not move when pushed by hand at the top.
   If outside limits: Recut a brace that does not bear at both corners; a frame that still moves has a brace screw missing or in split timber.
9. **Set the bench at the saw and fit the top panels.** Cut the panels from one sheet (OF-004): cross-cut at 1000 mm first, then rip P01A, P01B, P01C to the widths in the parts table. Chamfer their long edges 2 mm on the top face, and the edge that will face the saw. Stand the bench behind the saw, back frame to the saw, its top's back edge to be 10 mm from the saw table. Lay the panels on the frame in order, the end panels overhanging 50 mm at the ends and all of them 25 mm at the front and back. Set the height: lay a straightedge on the saw table, square to the saw's back edge, reaching over the bench; adjust the feet until the panels' tops are 2 mm below it (a 2 mm spacer just slides between) at both ends and the middle of the bench, near the saw and at the far edge. Align the gaps: put the mitre gauge's bar (or a runner the size of the slot) in each slot and slide it back over the bench; move the panels until the bar runs through each gap with an even clearance either side, about 32 less the bar's width, halved. Clamp each panel and fix it with its screws 5 x 45 (52 in all, positions in OF-002 and panels.dxf: on the rail centrelines, 30 mm in from every panel edge), heads 1 to 2 mm below the surface. Do not glue the panels: they are wearing parts and can be replaced. Every screw matters: the panels carry the racking force into the frame. Recheck the height after screwing.
   Tools: Straightedge, a 2 mm spacer, the saw's mitre gauge, drill with a 3 mm bit, driver, clamps
   Details: Top 2 mm below the saw table | gaps 32 mm on the mitre slots | 52 screws 5 x 45
   Drawing: The top panels set against the saw
   Check: The top 1 to 3 mm below the saw table at every point checked and never above it; the mitre gauge's bar through each gap without touching; no screw head proud.
   If outside limits: Reset the feet for height; move a panel to centre its gap on the slot; drive a proud screw 1 to 2 mm below the surface.

## Finish and commission

- **Finish.** Round over the remaining exposed edges and corners to about 2 mm radius and sand off splinters. A finish is optional (for example, one coat of oil, or paste wax on the top so that work slides). Fix the nameplate (design/drawings/nameplate.svg, printed and laminated) to an end rail and fill in the maker and the build date.
- **Commission.** Carry out commissioning/acceptance-tests.md and record the results in commissioning/test-record.csv before putting the bench into use.

## Quality control

Each step's check is a hold point: do not go on to the next step until it passes. Record any deviation as an as-built change in commissioning/test-record.csv.
