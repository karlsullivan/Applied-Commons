# Design basis: AC-BP-ST revision C

## Need and use

The proving ground's workshop needs somewhere to keep its stock off the floor, dry, sorted and reachable: timber lengths, plywood sheets, and tools and parts. This is roadmap item 3 of the workshop stage (organised production), after the workbench (AC-BP-WB) and the sawhorses (AC-BP-SH). AC library item X142 (reusable storage rack system, capability CAP32, move and store materials within workshops) asks for it; its acceptance dimensions are load ratings, stability, ergonomics and inspection. The graph links it under the need `local-make-and-repair` (capabilities `ws-woodworking` and `ws-hand-tools-fastening`).

Users are adults doing ordinary workshop tasks. A competent amateur builds it from the workbench's materials with the same tools. It is not a ladder, a pallet rack or a store for loads moved by machine.

## Why one rack for all three

The three kinds of stock want different things (`../research/G-01-adopt-screen.md`):

- **Timber** wants straight, level support at short spacings, low down, where the heaviest lifting is safest. Kiln-dried timber in a closed shed is solid piled, without stickers (USDA Agriculture Handbook 531; Wood Handbook chapter 10).
- **Sheets** sag permanently if stored flat on supports more than 2 feet (610 mm) apart (Agriculture Handbook 531), so flat storage needs a full platform as big as the sheet. On edge, near vertical, a sheet needs only its own thickness of floor and support at the top.
- **Tools and parts** want shelves between knee and head height.

One rack serves all three in one footprint: the timber zone and the shelves share the same frames, and the sheet slot uses the depth behind them. The deep footprint that the slot adds is also what keeps the rack from tipping forward.

## Form

4 ladder frames, 1130 mm apart, joined along the rack by slats, sills and a top rail (ST-001).

- **Frames:** three posts each (front, middle, rear), with rungs lapped onto the side of the posts: long rungs at the bottom (95 mm) and the top (1900 mm) from the front post to the rear post; short rungs at 500, 950 and 1400 mm from the front post to the middle post.
- **Timber zone:** between the front and middle posts, 515 mm deep. Timber lies on the rungs at 95 and 500 mm, open at the front and at both ends.
- **Shelves:** 5 slats laid flat on the rungs at 950 mm, 1400 mm and the top, 10 mm apart, each one piece the length of the rack.
- **Sheet slot:** between the middle posts and the rear posts, 200 mm clear. Sheets stand on 2 sills (140 mm high) and pass under the top rungs with 140 mm to spare. The slot is open at both ends: sheets slide in and out along the rack.
- **Bracing:** along the rack, 18 mm plywood back panels on the middle posts of the two end bays (they also line the slot). Across the rack, two diagonal braces in every frame, one in each shelf panel between the front and middle posts, on the face opposite the rungs. A brace in the frame plane can only go where nothing has to pass through the frames: the timber below the lower shelf and the sheets in the slot slide in along the rack. So the braces make the shelf zone a rigid truss, and below it the front and middle posts stand as columns held by that truss. Each frame carries its own horizontal force; the wall anchors only stop the rack tipping.
- **Cleat wall and Gridfinity shelves** (ST-005): 5 rows of 18 mm plywood French cleats, 1300 mm long, 200 mm apart, screwed to the wall beside the rack, and 4 shelves that hang on them anywhere. Each shelf is a plywood tray whose base takes a 6 x 3 Gridfinity baseplate (42 mm grid). The baseplate and bins are printed from the Gridfinity OpenSCAD files held in design/cad/gridfinity/ (MIT, copied unchanged from upstream with its licence). Small parts then live in bins on the wall instead of in boxes on the shelves, and the shelves can move as needs change.

The braces' ends are cut plumb at 19 and 22 degrees, and the cleats are ripped at 45 degrees; every other cut is square. There are no notches and no glue.

## AC standards

- `ac-build-pack-docs`: this pack's contents, `okh.yml` and the nameplate (`design/drawings/nameplate.svg`). STEP files, the QR code and the PDF are added to all packs later.
- `ac-transport-dimensions`, partly: no part or sub-assembly a person carries weighs more than 25 kg (the heaviest part is P07 (back panel, 21.7 kg); an assembled frame 20.4 kg), and the build refuses a variant that breaks this. The rack does not pack onto a 1200 x 800 pallet: it is built in place from 3600 mm stock lengths, which travel as timber.

## Duty

| Item | Value | Duration class |
|---|---|---|
| Each shelf, each bay, spread | 150 kg | long-term (storage) |
| Each timber level, along the whole rack | 200 kg (twenty 45 x 95 x 3600 lengths, four layers of five, weigh about 130 kg; the margin covers damp or denser stock) | long-term |
| Sheets in the slot | 300 kg (ten 18 mm birch sheets 1525 x 1525) | long-term |
| Point load on one slat at mid-span | 50 kg | short-term |
| Horizontal force at the top shelf, forward or along | 300 N, plus 1/200 of all vertical loads | short-term |
| Safety factor against tipping, empty and unanchored | 1.5 | |
| Gridfinity shelf | 0.5 kg per grid unit, 9 kg a shelf (full bins of steel screws: a 1 x 1 bin 12 units tall holds about 0.45 kg) | long-term |
| Each wall cleat | 40 kg per metre | long-term |
| Horizontal force on one frame across the depth, without the wall | 1.5 x 300 N plus 1/200 of the frame's design vertical load: 516 N | short-term |

Loads are factored by 1.5 (EN 1990) for the strength checks; deflections are computed under unfactored loads, with creep for stored goods. EN 1995-1-1 Table 2.2 classes storage as a long-term action. The values are engineering judgement for a workshop rack, not values from a standard; the timber and sheet loads come from the stock they hold (C24 mean density 420 kg/m3; birch plywood 12.2 kg/m2) with a margin.

## Size and variants

Controlled dimensions (from `design/parameters.json`): length 3575, bays 3, height to the top rungs 1900, levels 95, 500, 950 and 1400, 5 slats per shelf 10 mm apart, slot 200, end overhang 70; cleat wall 5 rows of 1300 mm, 200 mm apart, lowest at 900 mm; 4 Gridfinity shelves of 6 x 3 units. Each can be changed within the limits in the parameters file; the build refuses a variant whose frames are more than 1200 mm apart, whose levels are too close, or whose slot will not pass a sheet, whose braces would be flatter than 1 in 5 or meet the rung screws, or whose shelves do not fit the cleat wall. Every derived file is regenerated, including the calculations, which must still pass. The timber section and plywood thickness are fixed in this revision.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated. Plywood and kiln-dried timber regain moisture outdoors and in open sheds (Wood Handbook chapter 10); keep the rack in a closed building.
- Timber: C24 to EN 338, planed, kiln dried, 45 x 95.
- Plywood: birch, 18 mm, EN 636-2 or EN 636-3.
- Fasteners: Rotho Blaas HBS structural screws (ETA-11/0030), or fischer PowerFast II CTP (ETA-19/0175) in the 3 mm pilot holes, wherever the frames, top rail, wall anchors and wall cleats carry load: 5 x 45, 5 x 70 and 5 x 90 (top rail and wall studs), checked with HBS's characteristic values, which FPF II's equal or exceed in solid timber and in 18 mm plywood for the lateral loads these screws carry (materials/procurement.md). Their positions meet EN 1995-1-1 Table 8.2 (lateral) and Table 8.6 (axial) for the force each carries, except where a force crosses a 45 mm face (slat, sill and back panel screws); those are checked for splitting instead (results.md, Screw set-out). Zinc-plated countersunk Torx wood screws 4 x 30 and 4 x 40 in the Gridfinity shelves only.
- Wall anchors: two 5 x 90 screws through the top rail into every stud clear of the frames; with studs at no more than 600 mm centres, at least 3 are clear of the frames wherever they fall (ANCHOR-STUD 0.35).

- Gridfinity baseplates and bins: printed in PLA from design/cad/gridfinity/.

## Assumptions and limits

- The rack stands on a firm floor. Packers under the posts (plywood or hardwood, the size of the post's end) may make up an uneven floor, provided every post ends plumb within 5 mm over its height with no rocking (T1).
- It is anchored at its top rail to one of these walls, with every wall fixing a 5 x 90 screw into solid timber, without plugs:
  - a timber-frame wall: studs at no more than 600 mm centres, at least 45 x 95 mm, grade unknown so taken as C18, bare or lined with at most 12 mm of wood-based board. If the studs are at other centres, set stud_spacing in design/parameters.json and rebuild; if a fixing would miss a stud, fix a 45 x 95 nogging between the studs first and screw into that. Plasterboard is not a wood-based board: the cleat screws' lateral check takes no gap between the cleat and the stud, which holds for a wood-based lining bearing on the screw and not for plasterboard. Behind the top rail and each cleat, cut it out and screw a 12 mm plywood or OSB packer to the studs in its place, or fix to the bare studs.
  - a dry log wall of spruce or pine, taken as C18 like the studs: the fixings go where studs at 600 mm would be, clear of the frames. A new log wall settles for some years: check the anchors and the posts for plumb each year and refix the anchors if the top rail is pulled out of level.
- Other walls are outside this revision: masonry, concrete, aerated concrete, steel studs and plasterboard alone. An anchor for them would have to resist, at each of at least 3 positions clear of the frames, a design tension of 516 N (344 N characteristic; ANCHOR-STUD), with an ETA for that wall material; this revision does not check it.
- Stored goods sit behind the front faces of the front posts, so they make the rack more stable, never less.
- The anchors stop tipping; they are not needed for strength. An unanchored, empty rack still tips forward at about 614 N at the top shelf.
- A Gridfinity shelf hangs on any row but the lowest and bears on the row below; deeper shelves lean out sooner (the check is at 0.92 for 3 units deep with rows 200 mm apart).
- Heavy stock goes low: timber on the timber levels, never on the top shelf.

## Acceptance criteria

1. Calculations: every strength, stiffness and stability check at a utilisation of 1.0 or less (current maximum 0.94).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): frames plumb, a sheet passes the slot, slat deflection within the predicted limit, full duty load without damage, a frame does not rack visibly under the horizontal force, a loaded Gridfinity shelf stays hooked.
4. Release: an independent review recorded in `engineering/review.md`, with no open safety blockers.
