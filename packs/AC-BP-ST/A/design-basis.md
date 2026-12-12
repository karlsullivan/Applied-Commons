# Design basis: AC-BP-ST revision A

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
- **Bracing:** along the rack, 18 mm plywood back panels on the middle posts of the two end bays (they also line the slot); across the rack, the wall anchors at the top rail.

All cuts are square. There are no angles, notches or glue.

## AC standards

- `ac-build-pack-docs`: this pack's contents, `okh.yml` and the nameplate (`design/drawings/nameplate.svg`). STEP files, the QR code and the PDF are added to all packs later.
- `ac-transport-dimensions`, partly: no part or sub-assembly a person carries weighs more than 25 kg (the heaviest part is P07 (back panel, 21.7 kg); an assembled frame 17.7 kg), and the build refuses a variant that breaks this. The rack does not pack onto a 1200 x 800 pallet: it is built in place from 3600 mm stock lengths, which travel as timber.

## Duty

| Item | Value | Duration class |
|---|---|---|
| Each shelf, each bay, spread | 150 kg | long-term (storage) |
| Each timber level, along the whole rack | 200 kg (twenty 45 x 95 x 3600 lengths, four layers of five, weigh about 130 kg; the margin covers damp or denser stock) | long-term |
| Sheets in the slot | 300 kg (ten 18 mm birch sheets 1525 x 1525) | long-term |
| Point load on one slat at mid-span | 50 kg | short-term |
| Horizontal force at the top shelf, forward or along | 300 N, plus 1/200 of all vertical loads | short-term |
| Safety factor against tipping, empty and unanchored | 1.5 | |

Loads are factored by 1.5 (EN 1990) for the strength checks; deflections are computed under unfactored loads, with creep for stored goods. EN 1995-1-1 Table 2.2 classes storage as a long-term action. The values are engineering judgement for a workshop rack, not values from a standard; the timber and sheet loads come from the stock they hold (C24 mean density 420 kg/m3; birch plywood 12.2 kg/m2) with a margin.

## Size and variants

Controlled dimensions (from `design/parameters.json`): length 3575, bays 3, height to the top rungs 1900, levels 95, 500, 950 and 1400, 5 slats per shelf 10 mm apart, slot 200, end overhang 70. Each can be changed within the limits in the parameters file; the build refuses a variant whose frames are more than 1200 mm apart, whose levels are too close, or whose slot will not pass a sheet. Every derived file is regenerated, including the calculations, which must still pass. The timber section and plywood thickness are fixed in this revision.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated. Plywood and kiln-dried timber regain moisture outdoors and in open sheds (Wood Handbook chapter 10); keep the rack in a closed building.
- Timber: C24 to EN 338, planed, kiln dried, 45 x 95.
- Plywood: birch, 18 mm, EN 636-2 or EN 636-3.
- Fasteners: zinc-plated countersunk Torx wood screws, 5 x 45, 5 x 70 and 6 x 100.
- Wall anchors: one steel angle bracket per frame, with fixings chosen for the wall; each must carry at least 1000 N (design value) in that wall.

## Assumptions and limits

- The rack stands on a level, firm floor against a wall that can take the anchors.
- Stored goods sit behind the front faces of the front posts, so they make the rack more stable, never less.
- The frames are not braced across the depth: the anchors are part of the structure.
- Heavy stock goes low: timber on the timber levels, never on the top shelf.

## Acceptance criteria

1. Calculations: every strength, stiffness and stability check at a utilisation of 1.0 or less (current maximum 0.76).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): frames plumb, a sheet passes the slot, slat deflection within the predicted limit, full duty load without damage, the anchored top rail does not move under the horizontal force.
4. Release: an independent review recorded in `engineering/review.md`, with no open safety blockers.
