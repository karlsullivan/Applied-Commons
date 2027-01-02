# Assembly

AC-BP-FD revision A. Draft: do not build before release. Dimensions are in mm. Left and right as seen from the front, where the trays come out. Steps 1 to 3 are for both variants, step 4 for the stove rack, steps 5 to 10 for the cabinet.

## Skills needed

Ripping narrow strips safely. Cabinet: crimping, and reading a circuit drawing with a multimeter in hand.

## Before you start

Time: Not measured. Glue needs a night
Assistance: One person; two for hanging the rack and the door
Preparation: Stove rack: measure from the hot plate to the joist. Less than 1650: it does not fit. Cabinet: have the data sheets of adapter, relay and thermal fuses at hand and compare the values in materials/bom.csv

## Steps

1. **Saw the aspen into strips.** Rip the boards with a push stick, cross-cut by the plan and sand all sides and edges. Stove rack alone: leave out E, G and H.
   Tools: Table saw, push stick, mitre saw, sandpaper 120, goggles, ear protection, mask
   Details: 24 x 28: 12 A 470 | 12 B 414 | 4 C 430 | 2 K 374 | 4 D 530 | 2 E 520 | 2 G 560 | 17 x 28: 12 F 470 | 4 H 70 x 70 from the spare board
   Drawing: Every strip, ends of the boards
   Check: The twelve A are equal within 0.5, the twelve B too.
   If outside limits: A strip thinner than 23: use it for G or K.
2. **Make six trays.** Glue and screw B between A, flat on a table, and compare the diagonals. Cut the mesh, file its edges. When the glue is dry, screw the mesh on from below.
   Tools: Driver, bits 3 and 4, countersink, square, tin snips, file, cut-proof gloves
   Details: 1 `S4.5x60SS` in each corner, bored 4 through A and 3 into B, 12 from either face | mesh 436 x 436, edge 17 from the tray's outside | 12 `S4x16SS` a tray, four along each side, 22 from the outside, heads over the crossing wires
   Drawing: Tray from below, corner, tray on its runner
   Check: Outside 470 within 1, diagonals equal within 2. A hand drawn along the mesh's edge catches nowhere.
   If outside limits: Wider than 471: plane A. A wire stands out: file it, never bend it under.
3. **Build the rack.** Lay two posts C on the table, screw six runners F on them. Make the second side as its mirror. Join the sides with the four rails D, a tray in the lowest and one in the top place as gauges. Screw in the back stop. Fit the keeper.
   Tools: Driver, bits 3, 4 and 5, square, two trays, strips of card 2 thick
   Details: first runner 30 above the post's foot, each next one 60 higher | 1 `S4x40SS` through F into each post, 14 up | rails outside the posts, flush with their ends, 1 `S4x40SS` at each end | back stop K: 1 `S4.5x60SS` through each rail into its end | keeper K: a screw without head stands 10 out of its foot in a hole in the lower rail; a nail of 5 x 60 drops through the upper rail into its top
   Drawing: Whole rack; three trays drawn out, keeper in front
   Check: T1. Width outside 530 within 1.
   If outside limits: A tray sticks: loosen one side's rails, put card behind them.
4. **Stove rack: hang it up.** Find the joist with a thin drill. Bore and screw in the two hooks. Bolt the chains to the posts and hang each pair in its carabiner. Load it with water bottles before any fire.
   Tools: Drill, bit 6, spirit level, tape, two people for the lifting
   Details: lowest tray 1000 or more above the hot plate, more if the stove's papers say so; 300 or more to the flue pipe | hooks 544 apart, both in the middle of one joist, bored 6 deep 70 | bolts 25 below the post's top, 12 from its edge, washers on both sides of wood and chain | smoke alarm on the same ceiling, 2 m or more away
   Drawing: From the side, from the front, bolt in the post
   Check: T2, then T3 with the hottest fire you ever make.
   If outside limits: T3 over 70 C: shorten the chains. No height left: do not use it here; build the cabinet.
5. **Cabinet: saw plywood and battens.** Saw the three sheets and six battens by the plan. Mark every piece.
   Tools: Table saw or track saw, mitre saw, goggles, ear protection, mask
   Details: sheet 1: 4 of 697 x 630, 2 of 560 x 259 | sheet 2: 4 of 652 x 697 | sheet 3: 2 of 652 x 744, 2 of 538 x 630 | battens: 8 of 697, 6 of 540, 6 of 562, 2 of 538, 2 of 744, 1 of 560
   Drawing: Three sheets, battens
   Check: Skins that belong together are equal within 1.
   If outside limits: A skin too small by up to 3: put it inside and seal the edge with foil tape.
6. **Cabinet: make six panels.** Lay one skin down, glue and screw the battens on, fill with wool, glue and screw the second skin. Bore the holes through the finished panels and close their edges with foil tape. Put foil tape on everything that faces the duct.
   Tools: Driver, clamps, bread knife for the wool, hole saws 35 and 20, gloves and mask for the wool
   Details: `S3.5x30` every 150 | wool cut 5 larger than its room | sides: one hole of 35 each, 75 above the lower edge, 90 from the front edge, as a mirror pair | top: two holes of 35, 120 from the front edge, 150 from the sides | back: one of 20 for the wires | foil: back panel inside, rear 110 of both sides, heater wall behind
   Drawing: Frame of the door, edge cut, table of the six panels
   Check: 57 thick within 1, flat within 2 over the diagonal.
   If outside limits: A panel is twisted: loosen one skin, clamp it flat, screw again.
7. **Cabinet: make the heater wall.** Cut the fan holes. Screw the fans on behind, arrow towards the duct. Bolt five resistors on each plate with thermal paste. Clamp the plate fuse on, in glass-fibre sleeve. Stand the plates on spacers. Crimp the bank.
   Tools: Jigsaw or hole saw 116, drill, tap M3 or nuts, crimping pliers, multimeter
   Details: fan: middle 85 above the foot and 124.5 from the outer edge, finger guard in front | resistors at 60, 145, 230, 315 and 390 above the foot of the wall, all five side by side electrically | plate 220 x 400, 20 above the foot, 60 behind the wall | air fuse 98 C on a ceramic or brass holder 50 above the plate, free in the air | the metal case of a thermal fuse is live: sleeve over it | no solder within 50 of a thermal fuse
   Drawing: One half from behind, cut from the side
   Check: Each bank 5.1 to 5.7 ohm from end to end. No contact between bank and plate.
   If outside limits: Ohms too high: a crimp is loose. 6.7: one resistor is not connected.
8. **Cabinet: join the box and put in the heater wall.** Screw the back panel between the sides and both on the bottom panel, feet below. Screw ledgers and cleats to the sides. Screw the seam post to the bottom panel and stand both halves of the heater wall against cleats and post. Lead the wires out through the back.
   Tools: Driver, square, clamps, sealant or foil tape
   Details: `S5x100`: 8 from below, 3 through each side into the back, 1 into the seam post | ledger E: upper edge 150 above the floor, 3 `S4x40SS` | cleat G: 82 to 110 from the back panel, 3 `S4x40SS` | each half: 4 `S4x16SS` into cleat, 4 into the post | foil tape over every inner joint
   Drawing: Box without top; new parts orange
   Check: Inside 538 wide and square within 2. Rack slides in and stands on both ledgers.
   If outside limits: Rack touches the heater wall: stop on the ledger 5 from it.
9. **Cabinet: wire it and test it open.** Mount relay, switch, diode and terminals in the plastic box on the back. Fix the two bimetal switches on the heater wall's front. Wire by the drawing. Measure before the adapter is plugged in, then run it with the top open.
   Tools: Crimping pliers, multimeter, screwdriver, two thermometers
   Details: bimetal switches: on the seam, 60 below the wall's top, in the air | diode: ring to + | pins 1, 2, 3 of the plug are +24 V, 4, 5, 6 are 0 V: measure it | plug out, S1 on fruit: + to 0 V reads the coil and the fans, not below 50 ohm | relay pressed by a wire across its contact: 2.5 to 2.9 ohm | adapter in: 24 V, relay clicks, both plates warm within 3 minutes
   Drawing: Whole circuit
   Check: T4, T5 and T6. Nobody leaves the room during T5 and T6.
   If outside limits: A fuse opened: find the cause, then put in a new one. Never bridge it.
10. **Cabinet: top, door and rack.** Screw the top on. Glue the seal on the front edges. Hang the door, set the catches so that the seal is pressed to half. Screw a flap of plywood beside each hole in the top. Slide the rack in without keeper, bolts and chains.
   Tools: Driver, two people for the door
   Details: top: 8 `S5x100` | hinges on one side, catches on the other, 150 from the ends | flaps 60 x 60 turn on one screw each | label on the door: NO MEAT - DRY FOOD ONLY - FUSE OPEN: FIND THE CAUSE
   Drawing: Door, rack and top in orange
   Check: T7 and T8. A strip of paper is held by the seal all round.
   If outside limits: Air leaks at a corner: second layer of seal there.
