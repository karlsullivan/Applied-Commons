# Construction instructions: AC-BP-ST revision B

**RELEASED 2026-12-29.** An independent reviewer has checked these steps; no physical build has been recorded yet.

Time: an estimate, not a measured figure, is 5 hours of cutting and drilling and 5 hours of assembly for the rack, for two people, and 3 hours for the cleat wall and shelves, plus printing time for the baseplates. Cut and drill on the workbench (AC-BP-WB) and the sawhorses (AC-BP-SH). Steps 6 to 10 need two people: the frames are tall and the slats are long.

## Before you start

- Tools: see materials/tools.csv. Material: see materials/bom.csv.
- Safety: wear eye and hearing protection when sawing and drilling, and a dust mask when sanding. Clamp the workpiece. Lift long and tall parts with a helper.
- Choose the place first: a level floor, against the timber-frame wall, with at least 1.6 m clear at one end of the rack for sliding sheets in and out of the slot. The cleat wall needs 1300 mm of wall. Find the studs with a stud finder or by the lining's screw lines and confirm each with a 3 mm test hole; mark their centrelines up the wall. The design assumes studs at 600 mm centres, at least 45 x 95 mm, under at most 12 mm of wood-based lining. If they are at other centres, set stud_spacing in design/parameters.json and rebuild before cutting the cleats; if a fixing would miss a stud, fix a 45 x 95 nogging between the studs first. Fix only into studs or noggings, never into the lining alone, and use no plugs.
- All dimensions are in millimetres. Let the timber stand in the workshop for a few days before cutting.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | stock_mm | notes |
|---|---|---|---|---|---|---|---|---|
| P01 | Post | T45x95 | 12 | 1900 | 95 | 45 | 1900 | square ends; 95 mm face front to back |
| P02 | Long rung | T45x95 | 8 | 1018 | 95 | 45 | 1018 | bottom and top of each frame; 6 counterbored holes |
| P03 | Short rung | T45x95 | 12 | 705 | 95 | 45 | 705 | 4 counterbored holes |
| P04 | Slat | T45x95 | 15 | 3575 | 95 | 45 | 3575 | laid flat; a counterbored hole over each rung |
| P05 | Sill | T45x95 | 2 | 3575 | 95 | 45 | 3575 | laid flat on the bottom rungs, in the sheet slot |
| P06 | Top rail | T45x95 | 1 | 3575 | 95 | 45 | 3575 | on edge on the backs of the rear posts; carries the wall anchors |
| P07 | Back panel | PLY18 | 2 | 1175 | 1515 | 18 |  | end bays; face grain vertical |
| P08 | Lower brace | T45x95 | 4 | 744 | 95 | 45 | 776 | both ends cut plumb, 19 degrees off square and parallel; 4 counterbored holes |
| P09 | Upper brace | T45x95 | 4 | 763 | 95 | 45 | 802 | both ends cut plumb, 22 degrees off square and parallel; 4 counterbored holes |
| P10 | Wall cleat | PLY18 | 5 | 1300 | 71 | 18 |  | ripped at 45 degrees from a 130 mm strip, two cleats a strip; bevel up, sloping down to the wall |
| P11 | Shelf base | PLY18 | 4 | 253 | 127 | 18 |  | takes a 6 x 3 Gridfinity baseplate |
| P12 | Shelf back | PLY18 | 4 | 253 | 303 | 18 |  | between the cheeks |
| P13 | Shelf lip | PLY18 | 4 | 253 | 33 | 18 |  | in front of the base |
| P14 | Hanging cleat | PLY18 | 4 | 289 | 71 | 18 |  | ripped at 45 degrees from a 130 mm strip, two cleats a strip; bevel down, sloping down to the wall |
| P15 | Shelf cheek | PLY18 | 8 | 163 | 303 | 18 |  | tapers from 303 mm at the back to 33 mm at the front; two cheeks from one 163 x 336 piece cut on the diagonal |

## Steps

1. **Cut the timber.** Follow ST-004 and materials/stock-plan.csv: 33 lengths of 3600 mm.
   - P04 slats, P05 sills and P06 top rail: 3575, one per length.
   - P01 posts: 1900, then cut the P02 long rungs (1018) and P03 short rungs (705) from the remainders. Use a stop block so that equal parts are equal. These cuts are square.
   - P08 lower braces and P09 upper braces: 744 and 763 on the long edges, both ends cut plumb, 19 and 22 degrees off square, the two end cuts parallel (ST-002).
2. **Drill the rungs and braces** (ST-002). Each rung gets two holes where it crosses each post (P02 long rungs: three posts, six holes; P03 short rungs: two posts, four holes), one above the other, 35 and 60 mm below the top edge and 60 mm from the rung's end: from the front end at the front post, from the rear end at the rear post, and 60 mm in from the middle post's rear face at the middle post (positions from the rung's front end on ST-002). Each brace gets two holes at each end, one above the other, at the positions on ST-002. Counterbore 10 mm diameter, 10 mm deep from one face, then drill 3 mm through. Mark the counterbored face "out".
3. **Drill the slats, sills and top rail.** In each P04 slat and P05 sill, one hole on the centreline at each rung station: 137.5, 1267.5, 2397.5, 3437.5 mm from the left end. Counterbore 10 mm diameter, 10 mm deep, then 3 mm through. In the P06 top rail, one hole at each rear-post station (92.5, 1222.5, 2352.5, 3482.5 mm from the left end), 70 mm below the top edge, 3 mm, countersunk.
4. **Cut and drill the back panels.** Cut each P07 panel 1175 x 1515 from its sheet (ST-004), face grain vertical. Drill two rows of 11 holes, 22.5 mm in from the side edges (3 mm, countersunk; ST-002 or plywood-parts.dxf).
5. **Assemble a frame.** Lay three posts flat on the floor, 95 mm faces up, in the order front, middle, rear, their bottom ends on a straight line. Space them with the two long rungs: the front post's front face flush with the rungs' front ends, the rear post's rear face flush with their rear ends, and the middle post's rear face 200 mm plus 18 mm from the rear post's front face. Lay the rungs on the posts with their counterbored faces up: long rungs with their top edges at 95 mm and 1900 mm from the post bottoms (the top rung flush with the post tops), short rungs at 500, 950 and 1400 mm. Square each rung to the posts and drive a 5 x 70 screw through each counterbore into the post. Turn the frame over. Lay the P08 brace across the front and middle posts, counterbores up, its ends flush with the front post's front face and the middle post's rear face, low end at the front: its lowest corner 968 mm and its highest corner 1305 mm above the post bottoms. Lay the P09 brace the same way, 1411 and 1805 mm. Drive two 5 x 70 screws at each end, 60 mm in from the post's outer face and 30 mm apart one above the other (ST-003 I).
   [figure step-1]
6. **Make all 4 frames.** The rungs go on the inner side at the end frames and on the same side as each other at the inner frames, so make one end frame as a mirror of the others (ST-001); the braces are always on the other face. Check that each frame matches the first by laying it on top.
   [figure step-2]
7. **Stand the frames and fit the top rail and top slats.** With a helper, stand the frames 1130 mm apart centre to centre (left faces at 70, 1200, 2330, 3460 mm from the rack's left end), rungs as on ST-001, about 100 mm from the wall. Clamp the top rail to the backs of the rear posts, its top flush with the post tops and its ends 70 mm beyond the end frames, and drive one 5 x 90 screw at each post, 70 mm below the top. Lay the 5 top slats on the top rungs, the first tight against the front posts and the others 10 mm apart (use spacers), and screw each to each rung (5 x 70). Check the frames for plumb and the diagonals of the top for square before driving the last screws.
   [figure step-3]
8. **Fit the back panels** to the rear faces of the middle posts in the two end bays: bottom edge on the bottom rungs' top (95 mm), side edges on the outer faces of the end frame's post and the next frame's post. Drive the 5 x 45 screws.
   [figure step-4]
9. **Fit the shelf slats and the sills.** Lay the slats on the rungs at 950 and 1400 mm as in step 7 and screw them down. Lay the 2 sills on the bottom rungs in the slot, centred in it, and screw each to each rung.
   [figure step-5]
10. **Anchor the rack.** Push it back until the top rail touches the wall. Find every stud behind the top rail and mark its centreline on the rail's top edge. At each stud at least 10 mm clear of a rear post or top rung and 60 mm from the rail's ends, drive two 5 x 90 screws through the rail into the stud, 30 and 65 mm below the rail top (3 mm pilots; ST-003 C and J). Work from above the top shelf with a compact or right-angle driver. Expect 3 to 6 usable studs. If the studs are more than 600 mm apart, or fewer than 3 are clear, stop: move the rack along the wall, or set stud_spacing in design/parameters.json and rebuild. Do not load the rack before it is anchored.
11. **Fix the cleat wall** (ST-005). Cut 130 mm strips 1300 mm long and rip each at 45 degrees down its middle into two P10 cleats (71 mm on the long face, 53 mm on the short face). Mark level lines on the wall with the cleat tops at 900, 1100, 1300, 1500, 1700 mm above the floor. Fix each cleat with its long face out and its bevel up, sloping down towards the wall, its ends 50 mm beyond the outer studs: one 5 x 90 screw into every stud it crosses (3 a cleat), 35 mm above its bottom edge, countersunk, 3 mm pilot.
12. **Make the Gridfinity shelves** (ST-005). For each of the 4 shelves cut a P11 base 253 x 127, a P12 back 253 x 303, a P13 lip 253 x 33 and a 163 x 303 piece, and cut that piece on the diagonal into two P15 cheeks (163 deep, 303 mm high at the back and 33 mm at the front). Rip P14 hanging cleats, 289 long, from strips as in step 11. Screw the back and the lip to the base edges (4 screws 4 x 40 each), then the cheeks to the base, back and lip (4 x 40, 2.5 mm pilots). Screw the hanging cleat to the back of P12, flush with its top, long face against P12 and bevel down, sloping towards the wall (4 screws 4 x 30).
    Print one 6 x 3 baseplate per shelf, and bins, from the Gridfinity OpenSCAD files in design/cad/gridfinity/ (MIT; copied from https://github.com/kennetek/gridfinity-rebuilt-openscad, revision 910e22d8607f): for the baseplate, `openscad -D gridx=6 -D gridy=3 -D style_plate=0 -D enable_magnet=false -o baseplate.stl gridfinity-rebuilt-baseplate.scad`; for bins, open gridfinity-rebuilt-bins.scad and set the size. About 360 g of PLA for the baseplates. Lay each baseplate in its shelf.
    Hang each shelf on any cleat row but the lowest, leaving a row free above it: lift it over the cleat and let the hanging cleat drop into the groove. Its back bears on the cleat below.
    [figure step-6]
13. **Finish.** Round over exposed edges and sand off splinters, in particular the front edges of the slats, rungs and shelf cheeks.
14. **Fix the nameplate.** Print design/drawings/nameplate.svg at 100 % (120 x 74 mm) on durable label stock, fill in the maker and the build date, and screw or staple it to the front face of the left-hand front post at eye height. Then commission the rack and shelves: commissioning/acceptance-tests.md.

## Inspection points

- After step 1: the posts lie on top of each other with ends flush.
- After step 6: the frames match; the overall depth is 1063 mm; the braces sit clear of the rung screws.
- After step 7: the frames are plumb within 5 mm over their height.
- After step 10: every anchor is tight, and the rack does not move when pushed at the top.
- After step 12: each shelf hangs plumb with its back on the cleat below, and lifting the front by hand does not unhook it until the shelf is raised over the cleat.
