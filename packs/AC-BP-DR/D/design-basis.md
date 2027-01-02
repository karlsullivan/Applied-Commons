# Design basis: AC-BP-DR revision D

## Need and use

Boards sawn from the proving ground's own logs (spruce, pine, birch) must dry before they are used for building or joinery. Air drying outdoors costs no energy and brings boards to about 20% moisture, low enough that stain and decay fungi stop growing and good enough for unheated buildings and outdoor work (FPL-GTR-117). Kiln drying (AC library item X002) is a later, separate step. The rack is the conditioning stage of AC process route PROC08 (saw and condition timber) under capability CAP04; it uses the moisture meter W030. Capability: `ws-woodworking`.

Users are adults stacking and unstacking boards by hand. A competent amateur builds it with the workshop's hand and power tools. It is not a shelter, a store for people or a climbing frame.

## Form

A stack of boards on stickers, on a raised foundation, under a strapped-down roof (DR-001).

- **Piers:** 14 piers of 2 hollow concrete blocks (390 x 190 x 190) on compacted free-draining gravel pads (450 x 450 x 200) on firm ground under the stripped topsoil, two under each foundation beam, 900 mm apart. No timber touches the ground.
- **Foundation beams:** 7 treated 95 x 95 beams across the stack, one under every sticker line, their tops 475 mm above the pads: inside the 460 to 610 mm that FPL-GTR-117 recommends so that wind clears the moist air from under the stack. A block screwed under each beam ("stop") keeps it from sliding off its piers.
- **Stack:** boards up to 3600 mm long laid edge to edge across a width of 1400 mm, with 7 sticker lines at 592.5 mm. Stickers are 21.5 x 45 mm, ripped from dry 45 x 95, all one thickness, each layer exactly over the beams. They carry the stack only across the grain, at about 0.13 N/mm2 under the full green load, so they need no strength grade: any dry, sound softwood will do, and later stacks can take them from the rack's own dried boards. The first course lies directly on the beams.
- **Roof:** two frames, each of two treated 95 x 95 bearers across the top sticker layer, seat blocks and three purlins along the stack; 4 trapezoidal steel sheets screwed to the purlins through their valleys, with the ribs down a 3.9 degree slope. The roof overhangs the board ends by 400 mm (FPL-GTR-117: about 300 mm) and the sides by 250 mm, and leaves a ventilated gap of at least 95 mm over the top course.
- **Hold-down:** a ratchet strap round each end of each bearer to a ground anchor beside the stack (8 in all). The roof is too light to stay on by its weight: weighting it instead would need about 844 kg of ballast on it.
- **Anchors:** each is a concrete paving flag (500 x 500 x 50) in a hole 600 x 600, its underside 650 mm below ground, with an M12 galvanised rod through its centre and an eye nut at the top (DR-003 K). The flag is laid square to the strap, which runs 8.0 degrees from vertical, so the rod is in tension along its own line. The weight of the flag and of the backfill over it, 2.6 kN with no help from the soil's strength, is more than the 2000 N proof test, so the hold is known before the test rather than found by it. The holes are dug and backfilled before the pads and stay 74 mm clear of them. Revision B used bought screw-in anchors, which cost more (CHANGELOG.md) and whose hold in a given soil was unknown until tested.

All cuts are square. The only machining is ripping stickers, drilling pilot holes and drilling one hole through each paving flag.

Screws are set out to EN 1995-1-1 8.7.1, which gives laterally loaded screws of d <= 6 mm the nail values of Table 8.2, for the direction of the force each carries (results.md): the blocks are 210 mm long so a screw sits 75 mm (12d) from either end, and every 6 mm screw in a 95 mm face sits on the centreline, 47.5 mm from both edges, because the roof's sideways forces reverse. That is why the roof bearers are 95 x 95 (a 45 mm edge cannot hold a screw loaded across it) and why each crossing has one screw. Horizontal forces reach the piers only through a stop's end bearing on a block.

Under uplift the purlins are held by 12 wide-head screws (ESSVE W (WAF) 6 mm, ETA-23/0747), one at each crossing, driven from the purlin through any seats into the 95 mm bearer: 6 x 120 for the low purlins, 6 x 160 for the middle, 6 x 220 for the high. The seats carry no tension, and the axial set-out meets EN 1995-1-1 Table 8.6 in the bearer (12d deep; SETOUT-AXIAL). The head is what decides: an ordinary 6 mm countersunk head pulls through the purlin at a lower load than its thread pulls out. Head pull-through is at 0.61 of its design value, withdrawal at 0.53. Each head lies in a recess 17 mm wide and 3 mm deep, because the sheet clears the purlin's centreline by only about 3 mm; the purlin's bending check (PURLIN-BEND, 0.83) takes the recess off. The 6 x 100 screws in the seats only hold them in place.

The roofing screws go in the sheet's valleys, where the sheet lies on the wood. Through a rib top a 4.8 x 38 screw would have about 15 mm in the purlin. In uplift the thread is at 0.56 (an estimate: EN 1995-1-1 eq. 8.38 starts at 6 mm) and the sheet at 0.47 of its pull-over value.

## Duty (one rack)

| Item | Value | Basis |
|---|---|---|
| Green boards | up to 3880 kg: 50 mm boards, courses edge to edge, 1100 mm high, 1000 kg/m3 | green density = basic density x (1 + green moisture content), rounded up (below) |
| Dried boards, for stability | about 1340 kg: 25 mm boards at 450 kg/m3 | lightest likely full stack |
| Snow on the roof | 1.60 kN/m2 = 0.8 x s_k, s_k = 2.00 kN/m2 | EN 1991-1-3; s_k assumed (below) |
| Wind | v_b,0 = 23 m/s, terrain category II, q_p = 471 Pa | EN 1991-1-4; v_b,0 assumed (below) |
| Roof uplift | c_p,net = 1.4 on the whole roof | EN 1991-1-4 Table 7.6, monopitch canopy fully blocked beneath |
| Wind across the stack | c_f = 1.3 on the gross side area | EN 1991-1-4, walls of a box, gaps ignored |

Green density. Basic densities (oven-dry mass per green volume) from IPCC Good Practice Guidance for LULUCF Table 3A.1.9-1: Norway spruce 0.40, Scots pine 0.42, birch 0.51 t/m3. Green moisture contents from FPL-GTR-117 Table 1 for the nearest North American species: pine sapwood up to 134% (red pine), spruce sapwood 113% (black spruce), birch 89% (paper birch). Hence spruce about 850, all-sapwood pine about 980 and birch about 960 kg/m3; the design uses 1000.

Snow and wind. The Estonian national annex to EN 1991-1-3 gives ground snow loads of 1.25 to 1.75 kN/m2 across Estonia, and the annex to EN 1991-1-4 gives v_b,0 = 21 m/s (sources/sources.md). s_k = 2.00 kN/m2 and v_b,0 = 23 m/s with open terrain (category II) are above both for any site in Estonia. Both national values were read from sources that quote the annexes; the annex texts are sold by EVS and were not read (checked 2026-12-28).

Loads are factored by 1.35 (self-weight, 0.9 where it helps) and 1.5 (stack, snow, wind) for the strength and stability checks (EN 1990). Deflections use unfactored loads with creep.

## Size and variants

Controlled dimensions (from `design/parameters.json`): stack length 3600, width 1400, height 1100, 7 sticker lines, pier inset 250, roof side overhang 250, typical and maximum board thickness 25 and 50. Each can be changed within the limits in the parameters file; every derived file is regenerated, including the calculations, which must still pass. The timber sections are fixed in this revision.

The width is set by stability, not by drying: a narrower stack of dried spruce tips or slides in the design wind.

## Environment and materials

- Service class 3 (EN 1995-1-1), outdoors. Use class 3.2 (EN 335) for the foundation beams: outdoors, above ground, often wet.
- Foundation beams and roof bearers: pressure-treated 95 x 95, strength graded C18 or better (EN 338), treated for use class 3 or better (Nordic NTR class AB). Spruce takes treatment poorly; treated pine is preferred where it can be bought. Cut ends treated on site.
- Purlins and blocks: planed spruce 45 x 95, strength graded C18 or better, kiln dried, the workshop's stock. Under the roof; replaceable.
- Stickers: any dry, sound softwood ripped to one thickness; no grade needed (above). Bought from the same 45 x 95 for the first stack, where ripping it is the cheapest source.
- Roof: trapezoidal steel sheet, about 0.5 mm and 20 mm profile, zinc or coated. Its span over 1100-wide sheets on purlins about 650 mm apart, with about 300 mm overhang beyond the outer purlin, must be inside the seller's span table for 1.60 kN/m2 snow. Evidence (sources.md, Roof sheet): a 0.50 mm 20 mm-profile sheet of another maker (Blachotrapez T-20 PLUS, S250GD, roof side) carries, on a 0.75 m span, 7.67 kN/m2 single span and 5.67 kN/m2 over two spans at the ultimate limit state, and 4.15 kN/m2 single span at deflection L/300; the design snow is 1.5 x 1.60 kN/m2. The 300 mm overhang is a cantilever no table covers: its moment, q x 0.30^2 / 2, is below the support moment of two 650 mm spans, q x 0.65^2 / 8, which the two-span table covers. Limits: the table is that maker's, not the priced Ruukki sheet's, for which no load table was found; the sheets are not bought until their maker's table covers these values and the wind uplift in materials/procurement.md.
- Screws: corrosion class C4 coated 6 x 100 and wide-head 6 mm (EN 1995-1-1 Table 4.1 asks for Fe/Zn 25c or equivalent in service class 3) and roofing screws with EPDM washers.
- Ground anchors: a concrete paving flag of any make, taken as plain C12/15 concrete because sellers seldom state a bending class; M12 rod of property class 8.8, hot-dip galvanised (it is buried), with standard-thread nuts to match it; a DIN 582 eye nut with a stated working load of at least 340 kg. Each anchor is pull-tested on site to 2000 N (T4).
- The checks use C18. With C24 values the largest utilisation is 0.86. Ungraded timber has no strength class: it is not equivalent to either.

## Assumptions and limits

- Ground: topsoil over firm clay is the design case. The topsoil is stripped under every pier and the pads bear on firm ground, taken as 100 kPa design bearing (check GROUND in results.md), to be confirmed in the pier holes; sand and gravel are at least as good, while soft clay, peat and fill are excluded. The pads are free-draining and stand above the ground so the blocks never sit in water.
- Anchors: the backfill over each flag is counted at 16 kN/m3, drained. A hole that holds water after rain is drained like a pier hole (instructions step 3): backfill under water weighs about half as much, and the anchor then relies on the strength of the soil, which the proof test shows but the calculation does not count. The flags lie within the depth that frost reaches in winter: frost heave lifts them a little and tightens the straps; check the straps after the thaw (operation/maintenance.md).
- Boards no longer than the stack, no thicker than 50 mm, no higher than 1100 mm above the beams.
- The straps are on and tight whenever the roof is on.
- Snow deeper than 300 mm on the roof is cleared.

## Standards

- `ac-build-pack-docs` (AC): documentation set and Open Know-How manifest (`okh.yml`), nameplate (`design/drawings/nameplate.svg`). STEP export, QR code and the PDF are added to all packs later by the lead session; this revision ships OpenSCAD and STL.
- EN 1990, EN 1991-1-3, EN 1991-1-4, EN 1992-1-1, EN 1993-1-8, EN 1995-1-1, EN 338, EN 335, EN 12195-2, DIN 582 (cited, not redistributed).

## Acceptance criteria

1. Calculations: every strength, stiffness and stability check at a utilisation of 1.0 or less (current maximum 1.00, SETOUT-J1-P04).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): pier tops in one plane within 3 mm; stops clear of the blocks; stickers plumb; every anchor holds 2000 N; the roof sheds water clear of the stack; settlement under the first full load 5 mm or less.
4. Release: an independent review recorded in `engineering/review.md`, with no open safety blockers, and the national snow and wind values confirmed.
