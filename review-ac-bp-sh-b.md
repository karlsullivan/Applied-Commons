# Construction instructions: AC-BP-SH revision B

**DRAFT, NOT BUILD-READY.** These steps have not been checked by an independent reviewer or by a physical build.

The steps make one sawhorse; make the second the same way. Time: an estimate, not a measured figure, is 3 to 4 hours for the pair's cutting and 2 hours to assemble each, for one competent person. Work on the workbench (AC-BP-WB).

Review companion only. Do not build from this draft.

## Skills needed

- Measuring and marking to 1 mm, and setting a bevel gauge or saw to one angle.
- Square and angled crosscuts with a circular saw or hand saw, using a stop block.
- Drilling counterbores and pilot holes square and to a depth, and driving screws flush without splitting the timber.

## Before you start

Time: an estimate, not a measured figure, is 3 to 4 hours for the pair's cutting and 2 hours to assemble each, for one competent person. Work on the workbench (AC-BP-WB).
Assistance: The time estimate assumes one competent person.
Preparation: Tools: see materials/tools.csv. Material: see materials/bom.csv. Safety: wear eye and hearing protection when sawing and drilling, and a dust mask when sanding. Clamp the workpiece; never hold it by hand while sawing. Keep both hands behind the saw's cutting line. All dimensions are in millimetres. Let the timber stand in the workshop for a few days before cutting.

## Parts (for the pair)

| part | name | material | qty | length_mm | width_mm | thickness_mm | stock_mm | notes |
|---|---|---|---|---|---|---|---|---|
| P01 | Beam | T45x95 | 2 | 900 | 95 | 45 | 900 | on edge; the wearing part |
| P02 | Leg | T45x95 | 8 | 580 | 95 | 45 | 606 | ends parallel, at 15 degrees to square; length on each edge |
| P03 | Cleat | T45x95 | 4 | 197 | 95 | 45 | 197 | laid flat across the leg tops; 2 counterbored holes |
| P04 | Spreader | T45x95 | 4 | 441 | 95 | 45 | 441 | ends at 15 degrees, opposite ways; length on the long (bottom) edge |
| P05 | Stretcher | T45x95 | 2 | 610 | 95 | 45 | 610 | on edge, on the spreaders |
| P06 | Gusset | PLY18 | 4 | 280 | 200 | 18 |  | six-sided, see SH-002; face grain across |
| P07 | Web | PLY18 | 2 | 510 | 450 | 18 |  | face grain along |

## Steps

1. **Cut the timber.** Follow SH-004 and materials/stock-plan.csv: 3 lengths of 3600 mm. - P01 beam 900 and P05 stretcher 610: square ends. - P02 legs: 580 along each edge, both ends cut at 15 degrees from square and parallel to each other, so that each leg is a long parallelogram (SH-002). Set a bevel gauge or the saw to 15 degrees once, mark all eight legs from one edge, and cut them with a stop block. Each uses 606 mm of stock. - P03 cleats: 197, square ends. - P04 spreaders: 441 on the long edge, both ends at 15 degrees, sloping inwards towards the short edge (a trapezoid, SH-002).
   Tools: Saw, square, tape
   Details: Cutting plan
   Drawing: design/drawings/SH-004-cutting-plans.svg
   Check: Match part marks and quantities to the cutting plan. Hold point: the eight legs lie on top of each other with edges and ends flush.
   If outside limits: Set aside legs that do not match when stacked. Recheck the cut list.
2. **Cut and drill the plywood.** Cut the P07 web 510 x 450. Cut each P06 gusset from a 280 x 200 rectangle to the six-sided outline on SH-002: top edge 197, square for 45 mm down, then sloping out to the full width. Mark and drill the holes (3 mm, countersunk) from SH-002 or plywood-parts.dxf.
   Tools: Saw, drill
   Details: Web and gussets
   Drawing: design/drawings/SH-004-cutting-plans.svg
   Check: Check plywood shapes against SH-004.
   If outside limits: Compare any mismatched panel with the plywood cutting plan before drilling further.
3. **Counterbore the timber parts** before assembly (SH-003): - each cleat P03: two holes on the middle of its length, 55 and 80 mm from the edge that will face outwards, from the face that will be underneath: counterbore 12 mm diameter, 20 mm deep, then a 3 mm hole through; - each spreader P04: four holes on the face that will be inside, positions on SH-002: counterbore 12 mm diameter, 10 mm deep, then 3 mm through; and one hole up through the middle of its long (bottom) edge, in the middle of its thickness: counterbore 12 mm diameter, 50 mm deep, then 3 mm through.
   Tools: Drill, depth stop
   Details: Counterbores
   Drawing: design/drawings/SH-003-joints.svg
   Check: Compare hole faces with SH-003. Hold point: every cleat counterbore is 12 mm diameter, 20 mm deep; a deeper counterbore puts the screw tip closer to the beam top.
   If outside limits: Set aside cleats with incorrect counterbores. Report excess depth before assembly.
4. **Assemble an end frame.** Lay two legs on the bench, outer faces up, with their top ends on one straight line and their inner top corners touching. Lay a gusset on them, its top edge 45 mm (the cleat's thickness) above the line of the leg tops and its sloping edges flush with the legs' outer edges: the gusset sets the splay. Drive three 5 x 45 screws through the gusset into each leg. Turn the frame over, gusset down. Put a cleat on the gusset's top strip, tight against both leg tops, its ends flush with the gusset's edges and its counterbores facing the legs. Clamp it, turn the frame back over and drive two 5 x 45 screws through the gusset into the cleat.
   Tools: Square, drill/driver
   Details: Leg pair
   Drawing: construction/figures/step-1.svg
   Check: Confirm outer faces are up.
   If outside limits: Check the leg faces and gusset orientation again before fixing the spreader.
5. **Fit the spreader.** With the frame gusset down, place a spreader across the legs' inner faces, long edge down, its top 200 mm above the feet and its ends flush with the legs' outer edges. Drive two HBS 5 x 70 structural screws through its counterbores into each leg. Check the outside width at the feet: 497 mm.
   Tools: Rule, drill/driver
   Details: Spreader
   Drawing: construction/figures/step-2.svg
   Check: Check orientation relative to the gusset.
   If outside limits: Compare the spreader with the joint drawing before making the second frame.
6. **Make the second end frame** the same way, and check that the two match by laying one on the other.
   Tools: Tape, square
   Details: Frame pair
   Drawing: construction/figures/step-3.svg
   Check: Overlay the frames and compare their outlines. Hold point: the end frames match; the feet are 497 mm apart outside.
   If outside limits: Keep the frames separate until their outlines and outside foot spacing have been verified.
7. **Fit the beam.** Lay the beam upside down on the bench. Stand both end frames upside down on it, cleats on the beam, with the legs' outer faces 700 mm apart, so that the beam overhangs 100 mm at each end, and the beam on the middle of each cleat. Square the frames to the beam. Drive two HBS 5 x 70 structural screws through each cleat's counterbores into the beam.
   Tools: Square, drill/driver
   Details: Beam position
   Drawing: construction/figures/step-4.svg
   Check: Compare end frame positions along the beam.
   If outside limits: Hold the stretcher until both end frames are positioned correctly on the beam.
8. **Fit the stretcher.** Lay the sawhorse on its side. Put the stretcher on the two spreaders, under the beam and in line with it, its ends flush with the spreaders' outer faces. Clamp it and drive one HBS 5 x 90 structural screw up through each spreader's bottom counterbore into it.
   Tools: Tape, drill/driver
   Details: Stretcher
   Drawing: construction/figures/step-5.svg
   Check: Check seating on both spreaders.
   If outside limits: Review the seating on both spreaders before fitting the web.
9. **Fit the web.** With the sawhorse still on its side, lay the web against the side of the beam and the stretcher, its top edge 50 mm below the top of the beam and its bottom edge flush with the bottom of the stretcher, centred between the cleats. Drive two rows of 4 screws 5 x 45 at 150 mm centres through the web, one row into the beam and one into the stretcher.
   Tools: Square, drill/driver
   Details: Side web
   Drawing: construction/figures/step-6.svg
   Check: Compare web orientation with the joint drawing. Hold point: the sawhorse stands without rocking; no screw head stands proud.
   If outside limits: Keep the sawhorse unloaded if it rocks or any screw head stands proud.
10. **Finish.** Stand the sawhorse up. Round over exposed edges and sand off splinters. Write on the beam: "No steel in the top 45 mm: set the saw to cut no deeper." Print design/drawings/nameplate.svg at full size (100 x 60 mm) on weatherproof label stock, fill in maker and build date, and fix it to the outside of an end frame's gusset.
   Tools: Sanding block
   Details: Exposed edges
   Drawing: design/drawings/SH-001-general-arrangement.svg
   Check: Inspect corners and edges for remaining splinters.
   If outside limits: Review remaining splinters and exposed edges before testing the pair.
11. **Make the second sawhorse.** Then commission both: commissioning/acceptance-tests.md.
   Tools: Test equipment listed in the acceptance procedure
   Details: Test record
   Drawing: commissioning/acceptance-tests.md
   Check: Record every result and flag any unmet acceptance criterion.
   If outside limits: Hold commissioning until all required tests pass and the results are recorded.

## Quality control

Hold points: do not go on to the next step until each passes.

- After step 1: the eight legs lie on top of each other with edges and ends flush.
- After step 3: every cleat counterbore is 12 mm diameter, 20 mm deep; a deeper counterbore puts the screw tip closer to the beam top.
- After step 6: the end frames match; the feet are 497 mm apart outside.
- After step 9: the sawhorse stands without rocking; no screw head stands proud.
