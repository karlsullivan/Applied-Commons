# Construction instructions: AC-BP-ST revision C

**DRAFT revision C, not yet independently reviewed.** Revision B is the released revision; do not build from this draft.

## Skills needed

- Measuring and marking to 1 mm, and checking a frame square by its diagonals and plumb with a level.
- Straight, square crosscuts and plumb angled cuts with a circular saw or mitre saw; cutting plywood to size against a guide.
- Drilling pilot holes and counterbores square to the face and to a depth, and driving screws flush without splitting the timber.
- Finding studs in a lined wall, and working safely at the top of a 2 m rack from a stepladder.
- Setting up a 3D printer from OpenSCAD files, for the Gridfinity baseplates and bins.

## Before you start

Time: an estimate, not a measured figure: 5 hours of cutting and drilling and 5 hours of assembly for the rack, for two people, and 3 hours for the cleat wall and shelves, plus printing time for the baseplates.
Assistance: a second person for steps 5 to 10: the frames are tall and the slats are long.
Preparation: choose the place (below) and find the studs first; cut and drill on the workbench (AC-BP-WB) and the sawhorses (AC-BP-SH); eye and hearing protection for sawing and drilling, a dust mask for sanding; a stepladder for the anchors.

- Tools: see materials/tools.csv. Material: see materials/bom.csv.
- Safety: clamp the workpiece. Lift long and tall parts with a helper. Do not load the rack before it is anchored.
- **The place:** a firm floor, against a wall the rack can be anchored to, with at least 1.6 m clear at one end for sliding sheets in and out of the slot; the cleat wall needs 1300 mm of the same wall. Packers under the posts may make up an uneven floor (step 7), but the posts must end plumb within 5 mm over their height with no rocking.
- **The wall.** All wall fixings are 5 x 90 screws into solid timber, without plugs. This revision covers two walls (design-basis.md, Assumptions and limits):
  - a timber-frame wall: studs at no more than 600 mm centres, at least 45 x 95 mm, bare or lined with at most 12 mm of wood-based board (plywood, OSB, boards). Plasterboard does not count: behind the top rail and each cleat, cut it out and screw a 12 mm plywood or OSB packer to the studs in its place. If the studs are at other centres, set stud_spacing in design/parameters.json and rebuild before cutting the cleats; if a fixing would miss a stud, fix a 45 x 95 nogging between the studs first.
  - a dry log wall of spruce or pine: fix where studs would be, at no more than 600 mm apart.
  - Masonry, concrete, aerated concrete, steel studs and plasterboard alone are outside this revision: do not build the rack against them without an anchor chosen and checked for that wall (design-basis.md gives the force).
- Find the studs with a stud finder or by the lining's screw lines and confirm each with a 3 mm test hole; mark their centrelines up the wall.
- All dimensions are in millimetres. Let the timber stand in the workshop for a few days before cutting.
- The structural screws are Rotho Blaas HBS or fischer PowerFast II CTP (materials/procurement.md), always in 3 mm pilot holes. Clamp the parts tight before driving: a partial thread that crosses the joint does not pull the parts together.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | stock_mm | per_stock_piece | notes |
|---|---|---|---|---|---|---|---|---|---|
| P01 | Post | T45x95 | 12 | 1900 | 95 | 45 | 1900 |  | square ends; 95 mm face front to back |
| P02 | Long rung | T45x95 | 8 | 1018 | 95 | 45 | 1018 |  | bottom and top of each frame; 6 counterbored holes |
| P03 | Short rung | T45x95 | 12 | 705 | 95 | 45 | 705 |  | 4 counterbored holes |
| P04 | Slat | T45x95 | 15 | 3575 | 95 | 45 | 3575 |  | laid flat; a counterbored hole over each rung |
| P05 | Sill | T45x95 | 2 | 3575 | 95 | 45 | 3575 |  | laid flat on the bottom rungs, in the sheet slot |
| P06 | Top rail | T45x95 | 1 | 3575 | 95 | 45 | 3575 |  | on edge on the backs of the rear posts; carries the wall anchors |
| P07 | Back panel | PLY18 | 2 | 1175 | 1515 | 18 |  |  | end bays; face grain vertical |
| P08 | Lower brace | T45x95 | 4 | 744 | 95 | 45 | 776 |  | both ends cut plumb, 19 degrees off square and parallel; 4 counterbored holes |
| P09 | Upper brace | T45x95 | 4 | 763 | 95 | 45 | 802 |  | both ends cut plumb, 22 degrees off square and parallel; 4 counterbored holes |
| P10 | Wall cleat | PLY18 | 5 | 1300 | 71 | 18 |  |  | ripped at 45 degrees from a 130 mm strip, two cleats a strip; bevel up, sloping down to the wall |
| P11 | Shelf base | PLY18 | 4 | 253 | 127 | 18 |  |  | takes a 6 x 3 Gridfinity baseplate |
| P12 | Shelf back | PLY18 | 4 | 253 | 303 | 18 |  |  | between the cheeks |
| P13 | Shelf lip | PLY18 | 4 | 253 | 33 | 18 |  |  | in front of the base |
| P14 | Hanging cleat | PLY18 | 4 | 289 | 71 | 18 |  |  | ripped at 45 degrees from a 130 mm strip, two cleats a strip; bevel down, sloping down to the wall |
| P15 | Shelf cheek | PLY18 | 8 | 163 | 303 | 18 |  |  | tapers from 303 mm at the back to 33 mm at the front; two cheeks from one 163 x 336 piece cut on the diagonal |

## Steps

1. **Cut the timber.** Follow ST-004 and materials/stock-plan.csv: 33 lengths of 3600 mm. Cut the P04 slats, P05 sills and P06 top rail at 3575, one per length. Cut the P01 posts at 1900, then the P02 long rungs (1018) and P03 short rungs (705) from the remainders; use a stop block so that equal parts are equal; these cuts are square. Cut the P08 lower braces and P09 upper braces at 744 and 763 on the long edges, both ends plumb, 19 and 22 degrees off square, the two end cuts parallel (ST-002).
   Tools: Circular saw or mitre saw, square, tape measure, a stop block
   Details: 33 lengths of 3600 mm | P01 1900 | P02 1018 | P03 705 | P04, P05, P06 3575 | P08 744 and P09 763 on the long edges
   Drawing: The timber lengths and their cuts, from the stock plan
   Check: Laid on top of each other, equal parts have flush ends within 1 mm; every square cut square; each brace's end cuts parallel.
   If outside limits: Recut a long part; replace a short one from an offcut shown in the stock plan.
2. **Drill the rungs and braces** (ST-002). Each rung gets two holes where it crosses each post (P02 long rungs: three posts, six holes; P03 short rungs: two posts, four holes), one above the other, 35 and 60 mm below the top edge and 60 mm from the rung's end: from the front end at the front post, from the rear end at the rear post, and 60 mm in from the middle post's rear face at the middle post (positions from the rung's front end on ST-002). Each brace gets two holes at each end, one above the other, at the positions on ST-002. Counterbore 10 mm diameter, 10 mm deep from one face, then drill 3 mm through. Mark the counterbored face "out".
   Tools: Drill with a 3 mm bit and a 10 mm flat or Forstner bit with a depth stop, square, tape measure
   Details: Rung holes 35 and 60 mm below the top edge, 60 mm from the ends | counterbore 10 mm diameter, 10 mm deep | 3 mm through
   Drawing: Rungs and braces, with their holes
   Check: Every hole within 2 mm of its mark and square to the face; each counterbore at its depth within 1 mm.
   If outside limits: A counterbore too deep puts the screw's tip through the post: replace the part.
3. **Drill the slats, sills and top rail.** In each P04 slat and P05 sill, one hole on the centreline at each rung station: 137.5, 1267.5, 2397.5, 3437.5 mm from the left end. Counterbore 10 mm diameter, 10 mm deep, then 3 mm through. In the P06 top rail, one hole at each rear-post station (92.5, 1222.5, 2352.5, 3482.5 mm from the left end), 70 mm below the top edge, 3 mm, countersunk.
   Tools: Drill with a 3 mm bit, a 10 mm bit with a depth stop and a countersink, tape measure
   Details: Slat and sill holes at 137.5, 1267.5, 2397.5, 3437.5 mm | counterbore 10 mm diameter, 10 mm deep | top rail holes at 92.5, 1222.5, 2352.5, 3482.5 mm, 70 mm below the top edge
   Drawing: Slats, sills and the top rail, with their holes
   Check: Lay the slats side by side: every hole station lines up within 2 mm; each counterbore at its depth within 1 mm.
   If outside limits: Redrill a hole more than 2 mm out at the correct station; a slat with two wrong holes at one station is replaced.
4. **Cut and drill the back panels.** Cut each P07 panel 1175 x 1515 from its sheet (ST-004), face grain vertical. Drill two rows of 11 holes, 22.5 mm in from the side edges (3 mm, countersunk; ST-002 or plywood-parts.dxf).
   Tools: Circular saw with a guide rail or straightedge, drill with a 3 mm bit and a countersink
   Details: P07 1175 x 1515, face grain vertical | 2 rows of 11 holes, 22.5 mm from the side edges
   Drawing: A back panel, with its holes
   Check: Each panel within 1 mm of size and its diagonals equal within 2 mm; the holes on their rows within 2 mm.
   If outside limits: Recut an oversize panel; an undersize one is replaced from the sheet's offcut.
5. **Assemble a frame.** Lay three posts flat on the floor, 95 mm faces up, in the order front, middle, rear, their bottom ends on a straight line. Space them with the two long rungs: the front post's front face flush with the rungs' front ends, the rear post's rear face flush with their rear ends, and the middle post's rear face 200 mm plus 18 mm from the rear post's front face. Lay the rungs on the posts with their counterbored faces up: long rungs with their top edges at 95 mm and 1900 mm from the post bottoms (the top rung flush with the post tops), short rungs at 500, 950 and 1400 mm. Square each rung to the posts and drive a 5 x 70 screw through each counterbore into the post. Turn the frame over. Lay the P08 brace across the front and middle posts, counterbores up, its ends flush with the front post's front face and the middle post's rear face, low end at the front: its lowest corner 968 mm and its highest corner 1305 mm above the post bottoms. Lay the P09 brace the same way, 1411 and 1805 mm. Drive two 5 x 70 screws at each end, 60 mm in from the post's outer face and 30 mm apart one above the other (ST-003 I).
   Tools: Drill-driver, square, tape measure, clamps, a helper
   Details: Long rungs at 95 and 1900 mm | short rungs at 500, 950 and 1400 mm | P08 corners at 968 and 1305 mm | P09 corners at 1411 and 1805 mm | screws 5 x 70
   Drawing: A frame: posts, rungs and braces
   Check: Each rung square to the posts; rung heights within 2 mm; the frame's depth 1063 mm within 2 mm; the braces clear of the rung screws.
   If outside limits: Back out the screws and reset the rung or brace before the next frame is made.
6. **Make all 4 frames.** The rungs go on the inner side at the end frames and on the same side as each other at the inner frames, so make one end frame as a mirror of the others (ST-001); the braces are always on the other face.
   Tools: Drill-driver, square, tape measure, clamps
   Details: 4 frames | one end frame a mirror of the others | braces on the face opposite the rungs
   Drawing: All 4 frames
   Check: Laid on top of the first, each frame matches it within 2 mm at every rung and post; the overall depth is 1063 mm.
   If outside limits: Reset the rung or brace of the frame that differs before standing the frames.
7. **Stand the frames and fit the top rail and top slats.** With a helper, stand the frames 1130 mm apart centre to centre (left faces at 70, 1200, 2330, 3460 mm from the rack's left end), rungs as on ST-001, about 100 mm from the wall. Pack under any post that does not bear, with plywood or hardwood packers the size of the post's end. Clamp the top rail to the backs of the rear posts, its top flush with the post tops and its ends 70 mm beyond the end frames, and drive one 5 x 90 screw at each post, 70 mm below the top. Lay the 5 top slats on the top rungs, the first tight against the front posts and the others 10 mm apart (use spacers), and screw each to each rung (5 x 70). Check the frames for plumb and the diagonals of the top for square before driving the last screws.
   Tools: Drill-driver, level, tape measure, clamps, 10 mm spacers, packers, a helper
   Details: Frames 1130 mm apart centre to centre | top rail 70 mm beyond the end frames, one 5 x 90 at each post | 5 top slats 10 mm apart
   Drawing: Frames standing: top rail and top slats
   Check: Every post plumb within 5 mm over its height and bearing on the floor or a packer; the top's diagonals equal within 5 mm.
   If outside limits: Loosen the slat screws, push the frames plumb and square, and retighten before fitting the back panels.
8. **Fit the back panels** to the rear faces of the middle posts in the two end bays: bottom edge on the bottom rungs' top (95 mm), side edges on the outer faces of the end frame's post and the next frame's post. Drive the 5 x 45 screws.
   Tools: Drill-driver, clamps, a helper
   Details: One P07 in each end bay | bottom edge at 95 mm | 2 rows of 11 screws 5 x 45
   Drawing: Back panels in the end bays
   Check: Each panel's side edges flush with the posts' outer faces within 2 mm; every screw head flush and the plywood not split at its edge.
   If outside limits: A split at a screw: move the screw 20 mm along the row into sound plywood.
9. **Fit the shelf slats and the sills.** Lay the slats on the rungs at 950 and 1400 mm as in step 7 and screw them down. Lay the 2 sills on the bottom rungs in the slot, centred in it, and screw each to each rung.
   Tools: Drill-driver, 10 mm spacers, tape measure
   Details: Shelves at 950 and 1400 mm, 5 slats each | 2 sills centred in the 200 mm slot | screws 5 x 70
   Drawing: Shelf slats and sills
   Check: Each slat screwed at every rung, gaps 10 mm within 2 mm; the slot clear to 200 mm over its length.
   If outside limits: Reset a slat that narrows the slot or leaves a gap over 2 mm out.
10. **Anchor the rack.** Push it back until the top rail touches the wall (or the packers behind it). Find every stud behind the top rail and mark its centreline on the rail's top edge. At each stud at least 10 mm clear of a rear post or top rung and 60 mm from the rail's ends, drive two 5 x 90 screws through the rail into the stud, 30 and 65 mm below the rail top (3 mm pilots; ST-003 C and J). Work from above the top shelf with a compact or right-angle driver. Expect 3 to 6 usable studs. If the studs are more than 600 mm apart, or fewer than 3 are clear, stop: move the rack along the wall, or set stud_spacing in design/parameters.json and rebuild. On a log wall, fix at the same positions as for studs at 600 mm.
   Tools: Drill-driver with a 3 mm bit, compact or right-angle driver, stud finder, stepladder
   Details: 2 screws 5 x 90 at each clear stud | 30 and 65 mm below the rail top | at least 10 mm from a post or rung and 60 mm from the rail's ends | 3 to 6 studs
   Drawing: The top rail anchored to the studs
   Check: At least 3 studs carry two anchors each; every anchor tight; the rack does not move when pushed and pulled at the top.
   If outside limits: A screw that spins has missed the stud or stripped: fill the hole, move 20 mm along the stud centreline and drive it again; fewer than 3 studs: stop and move the rack.
11. **Fix the cleat wall** (ST-005). Cut 130 mm strips 1300 mm long and rip each at 45 degrees down its middle into two P10 cleats (71 mm on the long face, 53 mm on the short face). Mark level lines on the wall with the cleat tops at 900, 1100, 1300, 1500, 1700 mm above the floor. Fix each cleat with its long face out and its bevel up, sloping down towards the wall, its ends 50 mm beyond the outer studs: one 5 x 90 screw into every stud it crosses (3 a cleat), 35 mm above its bottom edge, countersunk, 3 mm pilot.
   Tools: Circular saw or table saw with the blade at 45 degrees, level, drill-driver with a 3 mm bit and a countersink
   Details: 5 cleats 1300 mm long | tops at 900, 1100, 1300, 1500, 1700 mm | one 5 x 90 at every stud, 35 mm above the bottom edge
   Drawing: The cleat wall
   Check: Each cleat level within 2 mm over its length; its bevel up and sloping to the wall; a screw into every stud it crosses.
   If outside limits: Refix a cleat that is out of level; a screw that missed its stud is moved onto the stud centreline.
12. **Make and hang the Gridfinity shelves** (ST-005). For each of the 4 shelves cut a P11 base 253 x 127, a P12 back 253 x 303, a P13 lip 253 x 33 and a 163 x 303 piece, and cut that piece on the diagonal into two P15 cheeks (163 deep, 303 mm high at the back and 33 mm at the front). Rip P14 hanging cleats, 289 long, from strips as in step 11. Screw the back and the lip to the base edges (4 screws 4 x 40 each), then the cheeks to the base, back and lip (4 x 40, 2.5 mm pilots). Screw the hanging cleat to the back of P12, flush with its top, long face against P12 and bevel down, sloping towards the wall (4 screws 4 x 30). Print one 6 x 3 baseplate per shelf, and bins, from the Gridfinity OpenSCAD files in design/cad/gridfinity/ (MIT; copied from https://github.com/kennetek/gridfinity-rebuilt-openscad, revision 910e22d8607f): for the baseplate, `openscad -D gridx=6 -D gridy=3 -D style_plate=0 -D enable_magnet=false -o baseplate.stl gridfinity-rebuilt-baseplate.scad`; for bins, open gridfinity-rebuilt-bins.scad and set the size. About 360 g of PLA for the baseplates. Lay each baseplate in its shelf. Hang each shelf on any cleat row but the lowest, leaving a row free above it: lift it over the cleat and let the hanging cleat drop into the groove. Its back bears on the cleat below.
   Tools: Circular saw or jigsaw, drill-driver with a 2.5 mm bit, clamps, a 3D printer
   Details: P11 253 x 127 | P12 253 x 303 | P13 253 x 33 | P15 163 deep | P14 289 | 6 x 3 baseplate per shelf
   Drawing: The Gridfinity shelves on the cleats
   Check: Each shelf hangs plumb with its back on the cleat below; lifting its front by hand does not unhook it until the shelf is raised over the cleat; the baseplate lies flat in it.
   If outside limits: A shelf that leans out or unhooks: check the hanging cleat's bevel faces down towards the wall and refit it.

## Finish and commission

- **Finish.** Round over exposed edges and sand off splinters, in particular the front edges of the slats, rungs and shelf cheeks.
- **Nameplate.** Print design/drawings/nameplate.svg at 100 % (120 x 74 mm) on durable label stock, fill in the maker and the build date, and screw or staple it to the front face of the left-hand front post at eye height.
- **Commission.** Carry out commissioning/acceptance-tests.md and record the results in commissioning/test-record.csv before loading the rack.

## Quality control

Each step's check is a hold point: do not go on to the next step until it passes. Record any deviation as an as-built change in commissioning/test-record.csv.
