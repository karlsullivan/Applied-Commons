# Construction instructions: AC-BP-WB revision A

**DRAFT, NOT BUILD-READY.** These steps have not been checked by an independent reviewer or by a physical build.

Time: an estimate, not a measured figure, is 5 to 8 hours for one competent person, plus glue curing. Two people are needed for steps 4 and 6 (the frame weighs about 39 kg with the top).

## Before you start

- Tools: see materials/tools.csv. Material: see materials/bom.csv.
- Safety: wear eye and hearing protection when sawing and drilling, and a dust mask when sanding. Clamp the workpiece; never hold it by hand while sawing. Keep both hands behind the saw's cutting line. Read the tool makers' instructions.
- Work on a level floor. All dimensions are in millimetres. Measure from the same end of every piece.
- Let the timber stand in the workshop for a few days before cutting, so that it adjusts to the room's moisture.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | notes |
|---|---|---|---|---|---|---|---|
| P01 | Top | PLY18 | 1 | 1200 | 600 | 18 |  |
| P02 | Shelf | PLY18 | 1 | 1100 | 550 | 18 | corner notches 140 x 135 mm at all four corners |
| P03 | Leg lamina | T45x95 | 8 | 882 | 95 | 45 | two laminae glued and screwed make one leg |
| P04 | Long rail | T45x95 | 4 | 1010 | 95 | 45 | two upper, two lower |
| P05 | Short rail | T45x95 | 4 | 550 | 95 | 45 | two upper, two lower |

## Steps

1. **Cut the timber.** Follow WB-004 and materials/stock-plan.csv: 4 lengths of 3600 mm. Cut eight P03 leg laminae at 882, four P04 long rails at 1010 and four P05 short rails at 550. Use a stop block, so that each set comes out the same length within 1 mm. The ends must be square: check every end with a square.
   [figure step-1]
2. **Laminate the legs.** For each of the four legs, spread D3 glue thinly over one 95 mm face of a P03 lamina and press a second lamina onto it, ends and edges flush. Drive six 5 x 70 screws (3 mm pilot) through the inner lamina, 25 mm from each edge, at heights 293, 527.5, 762 mm from the bottom end (WB-003 C). These heights stay clear of the rail screws. Clamp, wipe off the glue that squeezes out, and leave it to cure for the time on the glue label. Mark which face is the inner face (the one with the screw heads).
3. **Build the front frame.** Lay two legs on a flat floor, 1100 - 90 = 1010 mm apart over their outer edges, with their screw-head (inner) faces down, so that the face that will be the front is up. Lay one P04 across them at the top, flush with the leg tops, with each end flush with a leg's outer end face. P05 will later cover these ends. Lay a second P04 with its top 250 mm above the legs' bottom ends. Check the frame with a square, then predrill 4 mm and drive four 6 x 100 screws per joint in the pattern of WB-003 A: 45 and 75 mm from the rail end, 42 and 77 mm below the rail top.
   [figure step-2]
4. **Build the back frame** in the same way, mirrored. Check that the two frames match: lay one on the other.
   [figure step-3]
5. **Join the frames.** Stand both frames up, with their legs' inner faces toward each other, and hold them apart with clamps or a helper. Fit a P05 across each end, at the top and at the lower rail level. Each P05 covers the ends of the two P04s and lies flat on the legs' end faces. Drive three 6 x 100 screws per joint in the pattern of WB-003 B: one at 67.5 mm from the rail end, 60 mm down; two at 112.5 mm, 42 and 77 mm down. Before tightening, check that the diagonals of the frame in plan differ by no more than 3 mm. The outer frame must measure 1100 x 550 mm.
   [figure step-4]
6. **Fit the shelf.** Cut P02 to 1100 x 550 mm and cut a notch 140 x 135 mm out of each corner (WB-002). Drop the shelf onto the lower rails around the legs. Fix it with 20 screws 5 x 45 on the rail centrelines (3 mm pilot, at most 150 mm apart, positions in WB-002 and panels.dxf).
   [figure step-5]
7. **Fit the top.** Place P01 (1200 x 600 mm, face grain along the length) on the frame, overhanging 50 mm at the ends and 25 mm at the front and back. Fix it with 26 screws 5 x 45 on the rail centrelines, with heads 1 to 2 mm below the surface. Do not glue the top: it is a wearing part and can be replaced.
   [figure step-6]
8. **Finish.** Round over all exposed edges and corners to about 2 mm radius and sand off splinters. A finish is optional (for example, one coat of oil on the top).
9. **Fix or ballast.** Fix the bench to a wall or the floor with two steel angle brackets, using fixings suited to the wall (BOM line WALLFIX). Otherwise, keep at least 51 kg of stored material on the shelf. See operation/operating-guide.md.
10. **Commission.** Carry out commissioning/acceptance-tests.md and record the results in commissioning/test-record.csv before putting the bench into use.

## Inspection points

- After step 1: count the parts and measure them against the parts table.
- After step 2: the legs are straight, with no gap at the glue line.
- After step 5: diagonals within 3 mm; all 4 legs touch the floor; every screw head is flush and none has split the timber.
- After step 7: no screw head stands proud of the top.
