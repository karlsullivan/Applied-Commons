# Construction instructions: AC-BP-TC revision C

One day in the workshop and a night for the glue, then two hours at the wall. Two people hang it. Dimensions are in millimetres. `design/drawings/TC-002-section.svg` shows the cleats, the fixings and the true bevel. The figures in `construction/figures/` draw the bevel as a square step; figure 1 goes with steps 2 and 3, figure 2 with step 4, figure 3 with steps 7 and 8, figure 4 with steps 9 and 10, figure 5 with step 11.

## Skills needed

- Cutting sheet material square and straight; a 45 degree rip with a guided saw.
- Drilling to a depth; gluing up square.
- For the wall: finding studs and services with certainty. If you cannot, have someone who can fix the cleat.

## Before you start

- **Check the wall first.** This cabinet is fixed only to solid timber studs, at least 45 wide and 70 deep, at 600 or 400 centres, behind a lining no thicker than 13. If the wall is masonry, concrete, aerated block, steel studs or anything you are not sure of, stop: this revision has no fixing for it (`design-basis.md`, Walls).
- Measure the screws' heads (12) and the plywood (17.1 or more).
- Wear eye and hearing protection and a dust mask when cutting plywood. Clamp the work.

## In the workshop

**1. Cut the parts** to `materials/cut-list.csv`, following `materials/stock-plan.csv`. Mark the sheet's face grain first: it runs along the 664 of the top, bottom and shelf, or they sag too far. Rip the cleat blank (E, 700 x 246) lengthwise with the saw at 45 degrees, so that one piece measures 170 on its longer face and 90 is left on the longer face of the other. The 170 piece is the wall cleat; the 90 piece is the cabinet cleat. Plane a flat 2 wide on the sharp tip of each. *Check: face grain along the length of all three C parts; the two bevels laid together show no light over 0.5 anywhere along 700.*

**2. Drill the back and the cabinet cleat.** Lay the cabinet cleat on the back's rear face, top edges flush, bevel down and with its sharp tip away from the back (figure 1). Clamp. Drill four 6.5 holes through both, 35 above the cleat's lower tip and 75, 258, 442 and 625 from one end. On the cleat's face that will touch the wall, counterbore each 18 wide and 5 deep. *Check: at least 12 of plywood is left under each counterbore.*

**3. Glue and bolt the cleat to the back.** Spread glue over the whole joint. Fit the bolts with their heads in the counterbores, large washers and lock nuts inside. Tighten until the washers just begin to mark the plywood. *Check: every head is below the cleat's surface.*

**4. Assemble the carcass.** Glue and screw the top, bottom and shelf between the sides, two 4 x 40 screws in each end, pilot holes 2.5. The shelf's underside is 190 above the cabinet's underside. Then glue and screw the back on, four screws into each side, top, bottom and shelf. Glue every edge fully: the glue carries the load; the screws only hold it while it sets. *Check: diagonals equal within 2. Leave overnight.*

**5. Hang the doors.** Each door covers its side and stops 1 short of the middle; the tops are flush and the bottoms hang 10 below, which is the finger grip. Bore the hinge cups and fix the plates as the hinge maker's sheet says, two hinges to a door. Fit one padlock eye to each door at the meeting edges. *Check: the doors shut by themselves, with an even gap of 2; the padlock passes through both eyes.*

## At the wall

**6. Find the studs.** Check for cables and pipes. Find **both edges** of two studs by probing with a 2 mm bit where the cleat will cover, and mark each centre line. The studs must be 600 apart (50 in from each end of the cleat) or 400 apart (150 in from each end, within 25). *Check: stud width 45 or more. Any probe that finds no solid timber: stop.*

**7. Fix the wall cleat.** Level, bevel up, its sharp tip away from the wall, longer face outward. The cabinet's underside will come 158 below the cleat's lower edge; 1000 above the floor suits most people. On each stud's centre line drill four 4 pilot holes, 25, 55, 85 and 118 above the cleat's lower edge, through the cleat and 62 into the wall. Drive four 6 x 80 screws at each stud, heads flush and not deeper. *Check: every screw pulls up tight. A screw that spins has missed or stripped: take the cleat down and find out why. Do not move the hole within 30 of an old one.*

**8. Fix the lower batten.** Level, its lower edge 158 below the wall cleat's lower edge. One 6 x 80 screw at each stud, 20 above the batten's lower edge, pilot 4. Pack behind it if the wall is hollow there, so that its face is in line with the cleat's face. *Check with a straightedge across both.*

**9. Hang the empty cabinet.** Doors off, two people: 10 kg. Lower it on the wall cleat until the bevels seat. *Check the seating: from below, with a torch, no light shows between the bevels; the cabinet's back touches the cleat and the batten; the cabinet does not rock. A strip of paper must not pull out from between the bevels at either end.*

**10. Drive the retaining screws.** Inside the back, on each stud's line, 55 above the cabinet's underside. One 6 x 100 screw at each, through the back, the batten and the lining into the stud, pilot 4. *Check: pushed up hard from below, the cabinet does not move.*

**11. Hang the doors and run the acceptance tests** in `commissioning/acceptance-tests.md` before anything is stored in it. Write the load limit, 20 kg, inside a door.
