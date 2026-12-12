# Construction instructions: AC-BP-PB revision A

**DRAFT, NOT BUILD-READY.** These steps have not been checked by an independent reviewer or by a physical build.

Time: an estimate, not a measured figure, is 3 hours to cut and drill and 3 hours to assemble, for one competent person with a helper for steps 7 and 9.

## Before you start

- Tools: see materials/tools.csv. Material: see materials/bom.csv.
- Safety: wear eye and hearing protection when sawing and drilling, a dust mask and gloves when cutting or sanding treated timber, and wash your hands before eating. Burn no offcuts of treated timber; dispose of them as the local waste rules say. Clamp the workpiece; never hold it by hand while sawing.
- All dimensions are in millimetres. Every screw is a stainless A2 5 x 80 in a 3 mm pilot hole drilled through the outer part, countersunk. Clamp parts tight before screwing: the screws are fully threaded and do not pull the parts together.

## Parts

| part | name | material | qty | length_mm | width_mm | thickness_mm | stock_mm | notes |
|---|---|---|---|---|---|---|---|---|
| P01 | Slat | T45x95T | 16 | 780 | 95 | 45 | 780 | laid flat across the long rails; the 2 end slats carry 2 more holes |
| P02 | Upper long rail | T45x95T | 2 | 1880 | 95 | 45 | 1880 | on edge; the slats rest on it |
| P03 | Lower long rail | T45x95T | 2 | 1700 | 95 | 45 | 1700 | on edge |
| P04 | Side leg | T45x95T | 4 | 805 | 95 | 45 | 805 | 95 face along the bench, behind the long rails |
| P05 | End leg | T45x95T | 4 | 805 | 95 | 45 | 805 | 95 face across the bench, against the side leg's end |
| P06 | End rail | T45x95T | 4 | 650 | 95 | 45 | 650 | two at each end, upper and lower |
| P07 | Brace | T45x95T | 2 | 837 | 95 | 45 | 915 | ends parallel, cut at 50.9 deg to the long edges (39.1 deg from square); length on each edge |

## Steps

1. **Cut the timber.** Follow PB-004 and materials/stock-plan.csv: 8 lengths of 4200 mm. All ends square except the braces.
   - P01 slats: 16 at 780.
   - P02 upper long rails 1880; P03 lower long rails 1700; take them from the straightest lengths.
   - P04 side legs and P05 end legs: 805, cut with a stop block so all eight match.
   - P06 end rails: 4 at 650.
   - P07 braces: cut 915 mm blanks; their ends are marked in step 4.
2. **Drill and seal.** Mark and drill the pilot holes from PB-002: slats (4 each, 42.5 mm from each end; 2 more in the 2 end slats), upper long rails (2 groups of 4 and one single hole at each end), lower long rails (2 groups of 4), end rails (4 at each end, 35 and 65 mm from the end, 35 and 70 mm below the top edge), end legs (2 tie holes each, at 400 and 560 mm above the foot). Brush end-grain preservative onto every cut end and into every hole. Let it dry.
3. **Make an end frame.** Lay two P05 end legs on the bench, tie holes up, feet on one line. Lay an upper end rail across them, its top flush with the leg tops and its ends flush with the legs' outer edges, and a lower end rail with its top 250 mm above the feet. Clamp each joint and drive 4 screws through the rail into the leg. Measure both diagonals: equal within 2 mm.
   [figure step-1]
4. **Fit the brace.** Lay a P07 blank on the rails from the bottom corner of the lower rail at one leg to the top corner of the upper rail at the other leg, its edges touching those corners. Mark along the top edge of the upper rail and the bottom edge of the lower rail, and cut both ends on the marks (about 39.1 degrees from square; 837 along each edge). Put it back, clamp, drill two holes on its centreline into each rail, 35 and 70 mm in from each cut end measured vertically, and drive the screws.
   [figure step-2]
5. **Make the second end frame** the same way, with the brace on the same face. Mark the brace face "OUTSIDE" on both frames.
   [figure step-3]
6. **Make the side frames.** Lay two P04 side legs on the floor, parallel, their end-facing faces 1610 mm apart. Lay an upper long rail on them, its top flush with the leg tops and overhanging 135 mm beyond each leg, and a lower long rail with its top 250 mm above the feet and overhanging 45 mm beyond each leg. Clamp and drive 4 screws per joint, 30 and 65 mm from the leg's end-facing face and 35 and 70 mm below the rail top. Make the second side frame as a mirror image: rails on the other face of the legs.
   [figure step-4]
7. **Join the frames.** With a helper, stand the side frames up, rails outside, 740 mm apart over the outer faces of the rails. Slide an end frame between them at each end, brace outwards, so each end leg stands against the end of a side leg and against both long rails. Clamp. Drive 2 tie screws per corner through the end leg into the side leg. Drive the single screw at each end of each upper long rail into the end leg behind it. Measure the diagonals of the frame from above: equal within 3 mm.
   [figure step-5]
8. **Fit the slats.** Lay the first and last slats flush with the ends of the upper long rails, overhanging the rails by 20 mm each side. Space the rest evenly between them: gaps 24 mm (cut two spacers). Drive 4 screws per slat into the long rails, and 2 more through each end slat into the upper end rail, 150 mm either side of the middle.
   [figure step-6]
9. **Set it up.** Bed four paving slabs level on firm ground, one under each corner's pair of legs. Stand the bench on them; shim under a slab, not under a leg.
10. **Fix the nameplate.** Print `design/drawings/nameplate.svg` on a weatherproof label or engrave it, fill in the maker and build date, and fix it to the outer face of an upper long rail with two small stainless screws or a waterproof adhesive.
11. **Commission it:** commissioning/acceptance-tests.md.

## Inspection points

- After step 1: the eight legs lie on top of each other with ends flush.
- After step 3 and step 5: the two end frames match when laid one on the other.
- After step 7: the bench stands square; no screw head stands proud.
- Every screw is stainless (a magnet barely holds on A2).
