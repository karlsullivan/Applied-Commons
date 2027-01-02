# Construction: AC-BP-CS revision C

**Draft: do not build before release.** Dimensions are in mm. Left and right are as seen by the operator, who stands behind the fence and faces the blade. Drawing: `design/drawings/CS-001-general-arrangement.svg`.

## Skills needed

Accurate marking and drilling, safe use of a table saw.

## Before you start

Time: Not measured. Allow the stated glue cure time.
Assistance: Assistance requirements not established. Review before release.
Preparation: Review only. No powered trial pending independent guarding review. Protection: eye and ear protection, dust mask; no gloves at the saw.

## Steps

1. **Measure the saw.** Unplug the saw. Measure the mitre slots (width, depth, distance of each centre from the blade's plane), the kerf, the blade's diameter, and, with the blade raised, the table in front of and behind the blade's axis. Put the values under `saw` in `design/parameters.json`. If the slots are not at equal distances from the blade, stop: this design needs both the same. Then run: `python3 tools/model.py . --write` `python3 engineering/calculations/calc.py` Every check must pass before you cut anything. The sizes below are for the reference saw.
   Tools: Calliper, rule and square
   Details: Use the measured saw dimensions
   Drawing: Mitre slots - plan
   Check: All model and calculation checks must pass before cutting.
   If outside limits: Stop if the slots are asymmetric or any calculation fails. Review the measurements and model inputs.
2. **Cut the parts.** Cut to `materials/cut-list.csv`. Pick a straight, flat piece for the fence. The base must be square: its diagonals within 1 mm.
   Tools: Saw and square
   Details: Follow the cutting list
   Drawing: Reference stock · cut list
   Check: Check the fence stock is straight and flat and the base is square.
   If outside limits: Set aside warped stock or an out-of-square base before assembly.
3. **Base and runners.** **1.** Turn the base over. Counterbore 32 across and 9 deep at 65 from the trailing edge and 250 each side of the middle; then drill 9 through. **2.** Make the runners to the size in `results.md`. They slide in the slots by hand without side play and stand 1 below the table's top. **3.** Lay the runners in the slots on 1 mm card strips, so that they stand level with the table. Put double-sided tape on them. Lower the base onto them, its middle over the blade's plane and its trailing edge square to the slots. Lift it off with the runners stuck on. **4.** Drill 4 clearance holes in the runners, countersunk, and 2.5 pilot holes 14 deep in the base. Fix each runner with four 4 x 25 screws, 40 from the ends and evenly between. No screw may stand above the runner. **5.** Test the slide. Ease a tight runner with a scraper. Remove the tape's residue and wax the runners.
   Tools: Drill and Forstner bit
   Details: Counterbores · 32 mm across, 9 mm deep
   Drawing: Base and runners - assembly view
   Check: Check travel by hand without side play and look for projecting screws.
   If outside limits: Do not use runners with play, binding or projecting fasteners. Review the fit against the results sheet.
4. **Bridge.** Glue the bridge on the leading edge, flush. From below, drive six 5 x 60 screws at 75, 200 and 280 each side of the middle, 22 from the leading edge, heads flush. **No screw within 35 of the middle, here or anywhere.**
   Tools: Drill driver
   Details: 6 screws · 5 × 60 mm
   Drawing: Bridge · underside
   Check: Check the bridge sits flush on the leading edge.
   If outside limits: Stop and check the bridge position and screw exclusion zone against the drawing.
5. **Fence.** **1.** Drill the foot at 65 from its rear edge: a 9 hole at 250 right of the middle (the pivot), and a slot 9 wide and 17 long, along the feed, at 250 left (the adjustment). **2.** Cut the stop slot in the fence: 9 wide, from 210 to 430 left of the middle, centre 77 above the bottom edge. **3.** Glue the fence to the front of the foot, bottoms level and flat. From the fence's face, drive ten 5 x 90 screws 17 above the bottom edge, at 70, 110, 170, 290 and 410 each side of the middle, heads just below the surface. Check that the face is square to the bottom within 0.3. **4.** Fix the ledger to the fence's face with its top 95 above the fence's bottom edge, in the middle: glue, and two 5 x 90 screws from behind the fence, 80 above its bottom edge and 45 each side of the middle. **5.** Glue the exit block on the foot against the fence, in the middle: it covers the ledger's screws. Drive four 5 x 60 screws down through it, 50 each side of the middle, 25 and 70 from the rear edge. Longer screws would reach the base and lock the fence. Paint the block red, and a strip on the fence's top 190 each side of the middle. Let the glue cure for the time on the bottle.
   Tools: Drill, jigsaw and square
   Details: Stop slot · 9 mm wide
   Drawing: Fence - assembly view
   Check: Check the bottoms are level and flat. Allow the full glue cure time.
   If outside limits: Do not bolt the fence on until alignment and glue cure are verified.
6. **Bolt the fence to the base.** Put an M10 large washer on each M8 x 70 bolt, push the bolts up through the base and hold the heads below the surface. Lower the fence over them. Add an M10 large washer and a lock nut to each. Set the fence's face 140 from the trailing edge at both ends and tighten to 3 N m: firm with a short spanner.
   Tools: Spanner and rule
   Details: M8 × 70 mm bolts | 3 N m
   Drawing: Fence alignment · plan view
   Check: Check the fence face is 140 mm from the trailing edge at both ends.
   If outside limits: Stop and recheck the two offsets and bolt seating before continuing.
7. **Hold-downs.** **1.** In each bracket drill a 10 hole for the T-nut from below, 22.5 from the face that meets the fence and in the middle of its length, then 9 through. Press the T-nut in from below with a clamp. **2.** Drill two 9 holes through each bracket for the rods, 40 above its bottom and 60 apart. **3.** Clamp the brackets to the fence, inner ends 80 from the middle and bottoms 67 above the fence's bottom edge. Drill on through the fence. Fit the 115 rods with a large M8 washer and a lock nut at each end. Tighten to 3 N m. File the front ends smooth. **4.** Screw a lock nut and then a knob hard together on the flat end of each 140 stud. Turn the studs into the T-nuts from above, rounded end down. The studs stand in the hole of the loose pads.
   Tools: Drill, clamps and spanners
   Details: Rod holes · 9 mm
   Drawing: Hold-downs - assembly view
   Check: Compare the bracket positions with the drawing before fastening.
   If outside limits: Hold the assembly for review if the brackets or pads do not match the drawing.
8. **Length stop.** Drill the plate. Push the carriage bolts through it from the front and through the slot. Add a large M8 washer and a knob to each behind the fence.
   Tools: Drill and rule
   Details: M8 washers
   Drawing: Length stop - assembly view
   Check: Check the washers and knobs are behind the fence.
   If outside limits: Do not use the stop if the washers or knobs are misplaced.
9. **Cover.** Drill four 6 holes in the cover, 45 each side of the middle, 20 from the ends. Fix it to the ledger and the bridge with 4 x 25 screws and light pressure: the sheet must be able to move. The cover goes on before the first cut.
   Tools: Drill and driver
   Details: Cover · 4 × 25 mm screws
   Drawing: Cover - assembly view
   Check: Check the sheet can move. The cover must be fitted before the first cut.
   If outside limits: Keep the saw disconnected if the cover is missing or constrained.
10. **Travel stop.** **1.** With the saw unplugged and the blade 70 above the table, push the sled until the fence's face is 25 behind the blade's axis. The axis is midway between the points where the blade meets the table. Measure along the table beside the sled. **2.** Lay the travel stop block against the base's leading edge, 60 or more from the blade. Clamp it with two F-clamps. Mark its place on the table. **3.** Do tests T1 to T3 now.
   Tools: Two F-clamps and rule
   Details: Saw unplugged for setup
   Drawing: Stop location - plan
   Check: Complete T1 to T3 before proceeding.
   If outside limits: Stop if any of T1 to T3 fails. Keep the saw disconnected pending review.
11. **Review only - Cut the kerf.** **Review only. Do not perform this powered procedure under the draft.** **1.** Fit the riving knife. Take off the guard over the blade. Set the fence in place, cover on, no board on the sled. Draw the sled back until the blade is clear in front of it. **2.** Blade 30 above the table. Start the saw. Push the sled steadily by the fence, hands outside the red strip, to the travel stop. Stop the saw and wait until the blade stands still before drawing back. **3.** Repeat with the blade at 70.
   Tools: See the machine safety assessment
   Details: Review the guarding arrangement
   Drawing: Guarding review
   Check: Resolve the guarding requirements in the safety review before any powered trial.
   If outside limits: Keep the saw unplugged. Refer the guard arrangement for independent engineering review.
12. **Review only - Square the fence: the five-cut test.** **Review only. Do not perform this powered procedure under the draft.** **1.** Cut a square of plywood or MDF, 210 x 210. The part on the left of the blade is the one you keep. **2.** Trim its four edges in turn. After each cut turn the square so that the edge just cut lies against the fence. Take no more than the blade's width each time. **3.** Turn it the same way once more and cut a strip about 10 wide off the first edge. Measure the strip's width at the end cut first, away from the fence (`start`), at the end cut last, at the fence (`end`), and the distance between them (`length`, about 200). **4.** The fence is out by (end - start) / (4 x length). Move the adjusting end by 500 times that. If `end` is larger, move it towards the blade; if smaller, away. **5.** Loosen the adjusting nut fully and the pivot nut a quarter turn. Move the fence against a feeler gauge or a dial gauge. Tighten both and repeat until test T8 passes. **6.** Drive two 5 x 60 lock screws down through the foot into the base, 65 from the rear edge and 300 each side of the middle, heads flush. Their points must not come through the base.
   Tools: Calliper and feeler gauge
   Details: Test piece · 210 × 210 mm
   Drawing: Test strip · measurement points
   Check: Check T8 and verify that the lock screws do not project through the base.
   If outside limits: Keep the sled out of use and record the failed T8 or fastener check for review.
13. **Finish.** Mark the sled with a waterproof pen: **boards 45 thick and 210 wide at most; blade 70 at most; riving knife on; travel stop clamped.** Do the remaining tests and fill in `commissioning/test-record.csv`.
   Tools: Waterproof pen
   Details: Operating limits and test record
   Drawing: Marking review
   Check: Check the markings and complete the remaining acceptance tests.
   If outside limits: Withhold the sled if markings or acceptance records are incomplete.
