# Construction instructions: AC-BP-ST revision A

**DRAFT, NOT BUILD-READY.** These steps have not been checked by an independent reviewer or by a physical build.

Time: an estimate, not a measured figure, is 4 hours of cutting and drilling and 5 hours of assembly, for two people. Cut and drill on the workbench (AC-BP-WB) and the sawhorses (AC-BP-SH). Steps 6 onwards need two people: the frames are tall and the slats are long.

## Before you start

- Tools: see materials/tools.csv. Material: see materials/bom.csv.
- Safety: wear eye and hearing protection when sawing and drilling, and a dust mask when sanding. Clamp the workpiece. Lift long and tall parts with a helper.
- Choose the place first: a level floor, against a wall that can take the anchors, with at least 1.6 m clear at one end of the rack for sliding sheets in and out of the slot.
- All dimensions are in millimetres. Let the timber stand in the workshop for a few days before cutting.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | stock_mm | notes |
|---|---|---|---|---|---|---|---|---|
| P01 | Post | T45x95 | 12 | 1900 | 95 | 45 | 1900 | square ends; 95 mm face front to back |
| P02 | Long rung | T45x95 | 8 | 1018 | 95 | 45 | 1018 | bottom and top of each frame; 12 counterbored holes |
| P03 | Short rung | T45x95 | 12 | 705 | 95 | 45 | 705 | 8 counterbored holes |
| P04 | Slat | T45x95 | 15 | 3575 | 95 | 45 | 3575 | laid flat; a counterbored hole over each rung |
| P05 | Sill | T45x95 | 2 | 3575 | 95 | 45 | 3575 | laid flat on the bottom rungs, in the sheet slot |
| P06 | Top rail | T45x95 | 1 | 3575 | 95 | 45 | 3575 | on edge on the backs of the rear posts; carries the wall anchors |
| P07 | Back panel | PLY18 | 2 | 1175 | 1515 | 18 |  | end bays; face grain vertical |

## Steps

1. **Cut the timber.** Follow ST-004 and materials/stock-plan.csv: 31 lengths of 3600 mm. All cuts are square.
   - P04 slats, P05 sills and P06 top rail: 3575, one per length.
   - P01 posts: 1900, then cut the P02 long rungs (1018) and P03 short rungs (705) from the remainders. Use a stop block so that equal parts are equal.
2. **Drill the rungs** (ST-002). Each rung gets four holes where it crosses each post (P02 long rungs: three posts, twelve holes; P03 short rungs: two posts, eight holes), in a square: 35 and 70 mm below the top edge, and 35 and 60 mm from the post's front face (positions from the rung's front end on ST-002). Counterbore 10 mm diameter, 10 mm deep from one face, then drill 3 mm through. Mark the counterbored face "out".
3. **Drill the slats, sills and top rail.** In each P04 slat and P05 sill, one hole on the centreline at each rung station: 137.5, 1267.5, 2397.5, 3437.5 mm from the left end. Counterbore 10 mm diameter, 10 mm deep, then 3 mm through. In the P06 top rail, two holes at each rear-post station (92.5, 1222.5, 2352.5, 3482.5 mm from the left end), 4 mm, countersunk.
4. **Cut and drill the back panels.** Cut each P07 panel 1175 x 1515 from its sheet (ST-004), face grain vertical. Drill two rows of 11 holes, 22.5 mm in from the side edges (3 mm, countersunk; ST-002 or plywood-parts.dxf).
5. **Assemble a frame.** Lay three posts flat on the floor, 95 mm faces up, in the order front, middle, rear, their bottom ends on a straight line. Space them with the two long rungs: the front post's front face flush with the rungs' front ends, the rear post's rear face flush with their rear ends, and the middle post's rear face 200 mm plus 18 mm from the rear post's front face. Lay the rungs on the posts with their counterbored faces up: long rungs with their top edges at 95 mm and 1900 mm from the post bottoms (the top rung flush with the post tops), short rungs at 500, 950 and 1400 mm. Square each rung to the posts and drive two 5 x 70 screws through each counterbore pair into each post.
   [figure step-1]
6. **Make all 4 frames.** The rungs go on the inner side at the end frames and on the same side as each other at the inner frames, so make one end frame as a mirror of the others (ST-001). Check that each frame matches the first by laying it on top.
   [figure step-2]
7. **Stand the frames and fit the top rail and top slats.** With a helper, stand the frames 1130 mm apart centre to centre (left faces at 70, 1200, 2330, 3460 mm from the rack's left end), rungs as on ST-001, about 100 mm from the wall. Clamp the top rail to the backs of the rear posts, its top flush with the post tops and its ends 70 mm beyond the end frames, and drive two 6 x 100 screws at each post. Lay the 5 top slats on the top rungs, the first tight against the front posts and the others 10 mm apart (use spacers), and screw each to each rung (5 x 70). Check the frames for plumb and the diagonals of the top for square before driving the last screws.
   [figure step-3]
8. **Fit the back panels** to the rear faces of the middle posts in the two end bays: bottom edge on the bottom rungs' top (95 mm), side edges on the outer faces of the end frame's post and the next frame's post. Drive the 5 x 45 screws.
   [figure step-4]
9. **Fit the shelf slats and the sills.** Lay the slats on the rungs at 950 and 1400 mm as in step 7 and screw them down. Lay the 2 sills on the bottom rungs in the slot, centred in it, and screw each to each rung.
   [figure step-5]
10. **Anchor the rack.** Push it back until the top rail touches the wall. Fix the top rail to the wall at every frame (4 anchors) with a steel angle bracket and fixings chosen for the wall; each anchor must carry at least 1000 N in that wall (procurement.md). Do not load the rack before it is anchored.
11. **Finish.** Round over exposed edges and sand off splinters, in particular the front edges of the slats and rungs.
12. **Fix the nameplate.** Print design/drawings/nameplate.svg at 100 % (120 x 74 mm) on durable label stock, fill in the maker and the build date, and screw or staple it to the front face of the left-hand front post at eye height. Then commission the rack: commissioning/acceptance-tests.md.

## Inspection points

- After step 1: the posts lie on top of each other with ends flush.
- After step 6: the frames match; the overall depth is 1063 mm.
- After step 7: the frames are plumb within 5 mm over their height.
- After step 10: every anchor is tight, and the rack does not move when pushed at the top.
