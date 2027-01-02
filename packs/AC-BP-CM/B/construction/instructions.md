# Assembly

AC-BP-CM revision B. Draft: do not build before release. Dimensions are in mm.

## Skills needed

Sawing and drilling steel to 0.5 mm, using a torque wrench, sawing timber square. To use it: training and practice in chainsaw work.

## Before you start

Time: Not measured, for building and for setting up
Assistance: One person builds; two roll and set up a large log (step 10); never saw alone
Preparation: A vice, a bench, a flat floor; goggles, hearing protection and gloves for cutting and drilling steel; all tools in `materials/tools.csv`

"Front" is the side the mill moves towards; "near" is the saw's side, where you walk; "far" is the tip's side.

## Steps

1. **Measure your saw and cut the steel.** Engine off, plug cap pulled. Measure the bar: from the saw's body to its tip (drawn: 600), its width without the chain (80), its thickness (4.6), and from the tip to the last rivet of the nose wheel (60 or less). Lay the saw on its side, clutch cover up: how far does it reach below the bar (180 or less)? If one of these differs, set it in the parameters and run the model first. Take off the bumper spikes and keep them. Cut the steel, file off every burr, round the rods' ends.
   Tools: Tape, metal saw or angle grinder with thin disc, file, vice
   Details: `materials/cut-list.csv` | bar shorter: cross rails and grip shorter by as much | spikes stay if they are under 8 long | goggles and hearing protection
   Drawing: All steel parts lying flat, with number, length and count
   Check: Lay the pairs side by side: lengths equal within 1.
   If outside limits: File the longer one of the pair.
2. **Drill.** Mark each hole from the left end as drawn and centre-punch it. Drill all with 5 first, then to size, with cutting oil. In the cross rails drill the 9 mm holes through both walls, then widen those in the bottom wall to 15. Sink the hole in each pad so that the screw's head lies 1 deep. File every edge smooth, above all under the rails.
   Tools: Centre punch, drill press or drill, bits 5, 5.5, 6.5, 9 and 13, step drill to 15, countersink, cutting oil, file, vice
   Details: holes within 0.5 | parts held in a vice, never by hand | the two holes at 110 and at 390 through the sides are in one rail only: that is the rear rail
   Drawing: Every part with its holes, in red, measured from its left end
   Check: Lay an end piece on both rails: a screw goes through all four holes by hand.
   If outside limits: Widen the end piece's holes to 10.
3. **Bolt the frame.** Lay the rails 270 apart, 50 upright, the wide holes down. Lay the end pieces across, flush with the rails' ends. Push the screws up through the wide holes: their heads sit inside the rail. Washer and lock nut on top. Measure both diagonals, tap the frame square, tighten.
   Tools: Hexagon key 6, socket 13, torque wrench, tape
   Details: 8 `CS8`, 8 `W8`, 8 `NL8` | 15 N m | no head may stand out under a rail
   Drawing: The whole frame in orange, as it lies on the log
   Check: Diagonals equal within 2 (test T1).
   If outside limits: Loosen the screws, press the longer diagonal in, tighten again.
4. **Make the yokes.** Screw a pad to the middle of each yoke, its longer side along the yoke, the screw through the tube, lock nut on the far side. Round the front end of the two nose plugs with a file and drive them into the front ends of the two near yokes until 12 stands out.
   Tools: File, hammer, spanner 10, screwdriver, bit 1
   Details: 4 `S6x50`, 4 `NL6` | screw heads below the pad's face | plugs: 1 mm hole and a thin nail through the tube so that they stay
   Drawing: Four yokes, the pairs pulled apart so that the pads show. Plugs at the front of the near pair
   Check: Lay a straightedge over a pad: it does not touch the screw.
   If outside limits: Sink the pad's hole deeper.
5. **Hang the yokes on the rods.** Put a rod through each hole of the end pieces, a nut and a washer above and below. Slide on an upper yoke, pad down, with washer and nut above it, then a lower yoke, pad up, with washer and lock nut. The two with plugs go beside the saw, plugs forward. Set all four rods to 150: from the lower side of a rail to the bar's middle that is 154.
   Tools: Two spanners for M12 nuts, tape
   Details: 6 out of the lower lock nut, 5 or more above the upper nut | 12 `N12`, 4 `NL12`, 16 `W12` | the far rods also carry the hood's arms: leave the two far lock nuts loose
   Drawing: Yokes and rods in orange
   Check: The upper yokes lie level: distances to the rails equal within 0.5 at all four rods.
   If outside limits: Turn the nuts under and over the end pieces.
6. **Fit the grip.** Bolt the posts to the rear side of the rear rail, 5 above its lower edge, and the grip to the front side of the posts.
   Tools: Two sockets 13, torque wrench
   Details: 6 `B8`, 12 `W8`, 6 `NL8` | 15 N m | file the grip's ends round or close them with tape
   Drawing: Posts and grip in orange
   Check: Pull hard at the grip: nothing gives.
   If outside limits: Tighten that post's two bolts; change a bolt that does not reach its torque.
7. **Build the hood over the tip.** Screw the block onto the arms from below, its outer face flush with the arms' ends. Screw a side board to each end of the block, flush with its top, and the lid on the block. Hang the arms on the far rods under the lower yoke: washer, lock nut.
   Tools: Drill driver, TX25, bit 3, spanner for M12 lock nuts
   Details: P08, P10, P17, P18 | 12 `S5x60`, pilot 3: 4 through the arms, 4 through the sides, 4 through the lid | arms point away from the log
   Drawing: The hood in orange, seen from the tip's side
   Check: The arms do not turn on their rods once the lock nuts are tight.
   If outside limits: Take the lock nut off and fit the missing washer.
8. **Clamp the bar.** Chain on and tensioned as in the saw's manual, plug cap off. Loosen the four lower lock nuts and lay the bar between the pads from the side of the saw: saw on its side, clutch cover up, the bar's lower edge forward. Near yoke 10 from the saw's body, pads on the bar's middle. Tighten the lock nuts in turns, a little each. Then set the four heights again.
   Tools: The saw's own spanner, socket and torque wrench for M12 nuts, tape, gloves
   Details: 8 N m on the lock nuts, 20 N m on the nuts at the end pieces | the clutch cover's nuts must stay in reach | the chain touches neither pad nor rod
   Drawing: Your saw, pale, in the mill. Its body hangs below the bar
   Check: Engine off, brake off: pull the chain round once with a gloved hand. It touches nothing (test T3).
   If outside limits: Move the bar in its pads and set the heights again.
9. **Make ladder, bearers and chocks.** Sight along the two long timbers, bends in opposite ways. Screw the five rungs between them, flat, flush with the lower edges: the outer two so that they lie over the log's end blocks, the others evenly between. Screw the bearer halves together in pairs on edge, and the riser halves. Saw one end of each chock to 45 degrees.
   Tools: Hand saw or circular saw, drill driver, TX25, string
   Details: rungs: 2 `S5x80` through each side at each end | bearers and risers: 5 `S5x80` a pair | ladder = log length + 800, 300 wide | all screws below the upper edge by 40 or more
   Drawing: Ladder, the two bearers with their chocks, and the end blocks
   Check: A string along each long timber: gap 2 or less (test T5).
   If outside limits: Turn that timber over or plane it; change it if it stays bent.
10. **Set up the log and make the first cut.** Read `operation/operating-guide.md` to its end first. Roll the log onto the bearers, near ends flush with the log's near side; a log under 350 further in, as the guide says. Screw the chocks tight against it. Screw an end block to each end of the log, flat, its top level with the log's highest place. Level the two blocks with each other, lay the ladder on them and screw the outer rungs down. Push thin wedges between the other rungs and the log. Mill set to 150. Then cut as the guide says.
   Tools: Cant hook, spirit level, drill driver, TX25 and TX30, bit 14, wedges, hammer
   Details: end block: 2 `S6x120`, 40 to each side of the middle, 22 below its top, holes widened to 14 for the first 45 | outer rungs: 3 `S5x60` each into the block | chocks: 2 `S5x80` down, 1 `S6x100` slanting into the log, below 60 | near side = where you walk
   Drawing: Left: the mill on the log. Right: from in front, and from above with the way the mill and the chain go
   Check: Engine off, slide the mill along the whole ladder: it runs freely, and the chain passes under blocks and screws at both ends (test T6).
   If outside limits: Set the end blocks again. Do not start the saw before the chain passes.
