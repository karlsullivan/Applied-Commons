# Construction instructions: AC-BP-CS revision A

Crosscut sled with a five-cut fence, hold-down guard and length stops. Build only after the independent review and the maintainer's release; this revision is a draft. The general arrangement is design/drawings/CS-001-general-arrangement.svg; every dimension comes from design/parameters.json. Step figures are in construction/figures/.

## 1. Measure the saw and set the parameters

Measure the saw's mitre slots (width, depth, offset from the blade plane), the blade kerf and the table height. Edit the `saw` section of design/parameters.json, then run `python3 tools/model.py . --write` and `python3 engineering/calculations/calc.py` from the pack folder. Both must pass before any cutting. The shipped values are placeholders (assumption A1).

## 2. Cut the base

Cut the base P04 from 18 mm birch plywood: 700 x 450 mm. Sand flat. On the underside, drill two counterbores 11 mm diameter x 4 mm deep for the fence screw heads, at mid-fence (x = fence_x + fence_thickness / 2 = 572.5 mm with the reference values) and y = -175 mm and +175 mm from the blade centre plane. The counterbores leave the base flat on the saw table.

## 3. Fit the runners

Size the runners with accalc v3 `runner` for the measured slots (results.md, S1 and S2): reference 9.85 x 11 mm. Cut two runners 500 mm long from hardwood or PE-UHMW. Screw them to the base underside with 4 x 30 screws, two per runner, with a washer for PE-UHMW; centres on the slot lines (reference +/-150 mm), runners from 100 to 600 mm from the base's front edge. Test-slide the assembled base on the saw: each runner must slide without play and never touch the slot floor.

## 4. Cut the blade slot (first use on the saw)

With the base on the saw and the blade raised, push the sled through so the blade cuts a slot along the blade plane from 250 to 500 mm from the base's front edge. The slot ends before the fence position (550 mm): the fence is never kerfed in normal use. Do not cut beyond 500 mm.

## 5. Prepare and fix the fence

Cut the fence P01 from C24 45 x 95: 400 mm long. On its bottom edge, at mid-thickness (22.5 mm from each face), drill:
- a blind hole 6 mm diameter x 45 mm deep at y = -175 mm (the pivot);
- a blind slot 20 x 6 mm x 45 mm deep at y = +175 mm (the adjustment), along the fence's thickness direction, leaving at least 10 mm of timber beside it.

Stand the fence on the base with its front face 550 mm from the base's front edge. From below the base, drive the two structural screws 5 x 60 into the hole and the slot; the heads sit in the counterbores. Do not finally tighten: the fence must still pivot and slide for the five-cut adjustment (step 10).

## 6. Assemble the hold-down guard brackets (two, at y = -100 and -160)

For each bracket:
1. Cut the reaction block P02/P03 from C24 45 x 95 offcut: 45 x 60 x 45 mm. Its top is at 113 mm and its bottom at 68 mm above the table, so it starts above the thickest work (45 mm) with 5 mm to spare.
2. Hold the block against the fence's front face, 505 to 550 mm from the base's front edge. Drill two holes through the block and the fence at heights 75 and 108 mm. Counterbore the block's front face 6 mm deep for the M6 bolt heads. Fit the M6 x 100 bolts with washers and nuts behind the fence (the rear strip, outside the work path) and tighten to 5 N m.
3. Cut the arm cap P05/P06 from 18 mm plywood: 80 x 60 mm. Screw it down onto the reaction block with two 5 x 40 screws at 515 and 540 mm from the base's front edge; the cap spans 470 to 550 mm and its top is at 131 mm.
4. On the arm cap's underside, at 490 mm from the base's front edge, epoxy an M8 nut in a hex recess (as in the pack family's handwheel practice; assumption A3). Let the epoxy cure fully.
5. Cut the hold-down block P09/P10 from 18 mm plywood: 40 x 60 mm. Fit the M8 x 100 stud with its star knob through the arm cap into the epoxied nut. The block hangs at 470 to 510 mm from the front edge and rests on the base for now; in use it stands on the work.

Check: every guard part is at least 30 mm clear of the blade plane (model check C7), and the blocks lie over the work envelope (C8).

## 7. Fit the length stops (two, on the +y side)

Drive the M8 T-nuts flush in the fence's front face at y = +100 mm (stop 1) and y = +180 mm (stop 2), height 45 mm. Flush matters: the work bears against this face. Cut the stop plates P07/P08 from 18 mm plywood: 70 x 60 mm, each with a slot along its 70 mm length at height 45 mm. Stand a plate on the base against the fence, fit its M8 x 60 carriage bolt through the slot into the T-nut, and add the star knob. Set stop 1 to a reference length of 65 mm and stop 2 to 145 mm from the blade plane (plate side faces at 66.6 and 146.6 mm with the reference kerf).

## 8. Square the fence by the five-cut method

1. Fit a straight square board at least 600 mm long against the fence, with the same edge to the fence for every cut.
2. Make four cuts round the board, turning it the same way each time, then a fifth cut. Measure the fifth cut's offcut width at the end the cut began (`start`) and at the end it finished (`end`), over `length` (at least 200 mm; use 600 mm).
3. Compute the correction with accalc v3 `five_cut(start, end, length, arm)`, arm = 350 mm (the pivot-to-adjustment distance): engineering/calculations/calc.py gives the worked example (S3 and S4).
4. If the offcut is wider where the cut ended (`end > start`), move the fence end at the adjusting screw towards the blade; otherwise away from it. Move it by `move_mm`.
5. To adjust, take the sled off the saw, loosen the two fence screws from below the base, tap the fence end by `move_mm` in the slot, re-tighten to 5 N m, refit on the runners, and repeat the five-cut test. Accept when the offcut tapers by no more than 1 mm over 600 mm (fence error 0.5 mm/m or less).

## 9. Final checks before use

Run `python3 tools/model.py .` and `python3 engineering/calculations/calc.py`: all checks pass. Then the physical tests T1 to T8 in commissioning/acceptance-tests.md, recorded in commissioning/test-record.csv with evidence in evidence/.
