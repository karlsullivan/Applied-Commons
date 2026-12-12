# Design basis: AC-BP-PB revision A

## Need and use

Seedlings for the proving ground's beds are raised under cover in seed trays and module trays and planted out. The bench holds the trays at a working height, drains the water that passes through them, and keeps air moving under them, which slows damping-off and keeps roots out of the soil. AC library: item A022 (seed tray blocker) defines the trays and soil blocks the bench carries; item X029 (propagation heating bench) is the heated version this bench can later take; enterprise ENT09 (seedling nursery) sells trays and plants. Capability CAP09.

Users are adults sowing, pricking out, watering and carrying trays. A competent amateur builds it with hand power tools. It is not a step, seat or platform.

## Form

A slatted table of one timber section (PB-001):

- **Top:** 15 slats, 45 x 95 laid flat across the bench, 26.8 mm apart, overhanging the long rails by 20 mm as a drip edge.
- **Side frames:** two upper and two lower long rails on edge, lapped on four side legs; each joint is a 4-screw group. A diagonal brace between the rails, lapped on both legs, resists forces along the bench.
- **End frames:** at each end, two end legs (95 face across the bench, against the side legs), an upper and a lower end rail, and one diagonal brace between the rails, lapped on both legs. They resist forces across the bench.

Every cut is square except the two ends of each brace, which are marked from the assembled frame. The braces enter the legs at mid-height and put no vertical force into the rails, so every screw meets the EN 1995-1-1 Table 8.2 distances for its force direction.

## Dimensions from the trays

The top width 780 mm takes 2 standard seed trays (375 mm) end to end across it with 30 mm to spare, or a 530 mm module tray beside a 230 mm standard tray. The length 1800 mm takes 7 standard trays (230 mm) or 5 module trays (310 mm) along it. One-sided reach across a bench is limited to about 760 mm (University of Arkansas greenhouse guide) to 900 mm (Oklahoma State HLA-6703); 780 mm is at the top of that range, so a bench against a wall should not be made wider. Height 850 mm puts a 60 mm tray at about 910 mm, 80 to 160 mm below the elbow of most adults, the band for light standing work.

| Tray | Size (mm) | Fit on the top | Layout |
|---|---|---|---|
| Standard seed tray | 375 x 230 | 14 | 7 along x 2 across |
| Half seed tray | 230 x 170 | 30 | 10 along x 3 across |
| Module tray 31 x 53 | 530 x 310 | 6 | 3 along x 2 across |
| Crate or tray 60 x 40 | 600 x 400 | 4 | 4 along x 1 across |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Wet trays or pots over the whole top | 100 kg/m2 (140 kg) | medium-term |
| Point load anywhere on the top (a sack of compost, a person leaning) | 100 kg | short-term |
| Horizontal working force at the top, along the bench | 200 N | short-term |
| Horizontal working force at the top, across the bench | 100 N | short-term |
| Load pressed on an edge of the empty bench | 100 kg, must not tip with a factor of 1.5 | short-term |

Where the distributed load comes from: saturated peat-based growing media weigh up to about 1 kg per litre (dry bulk density 0.09 to 0.16 kg/L plus 50 to 65 % water by volume at container capacity, more before draining). 100 kg/m2 is 100 mm of saturated medium over the whole top: deeper than a covered seed tray (60 mm) and equal to a top packed with 1 litre pots. It also covers a 50 mm wet sand bed for heating cables. The point and horizontal loads are engineering judgement, not values from a standard: no product standard for greenhouse benches was found. Loads are factored by 1.5 for the strength checks; deflections use unfactored loads.

## Environment and materials

- **Service class 3** (EN 1995-1-1): the bench is watered daily and stands in humid air. k_mod 0.65 (medium-term) and 0.70 (short-term), k_def 2.0.
- **Timber:** pressure-treated softwood 45 x 95, strength graded C18 or better (EN 338, CE marked to EN 14081-1), treated for use class 3 (EN 335, above ground, exposed to wetting) with a copper-based preservative. Not CCA (banned in the EU for this use), not creosote or pentachlorophenol (both damage plants under glass). Pine sapwood takes treatment fully; spruce takes it only near the surface, so pine is preferred. Every cut end and drilled hole gets end-grain preservative.
- **Contact with crops:** the trays, not the timber, hold the growing medium. Organic growers keep produce and media off treated wood (a plastic sheet on the slats meets that; Tennessee Extension W235-H). If the maintainer rejects treated timber, the alternatives are naturally durable heartwood (larch, durability class 3 to 4 under EN 350: shorter life) or thermally modified timber (strength not assured: needs a new calculation).
- **Fasteners:** stainless steel A2 countersunk Torx wood screws 5 x 80, one size throughout. Zinc-plated screws are not acceptable: EN 1995-1-1 Table 4.1 asks for at least Fe/Zn 25c in service class 3, and copper preservatives corrode zinc.
- **Feet:** each corner stands on a paving slab or brick, so no end grain sits in wet soil and the bench can be levelled.
- No glue, no plywood: end grain and glue lines are where a wet bench rots first.

## Not designed in (provisions only)

- **Bottom heat:** heat mats or a cable in a sand tray sit on the slats; the duty covers a 50 mm wet sand bed. Mains-powered mats need an RCD-protected socket (`ac-mains-inlet`). A heated bench is library item X029, a separate design.
- **Cover hoops:** hoops for fleece or film can be clipped to the outer faces of the upper long rails. Not designed or checked.
- **Lower shelf:** none; the space under a wet bench is wet. Storage under it is outside the duty.

## Size and variants

Controlled dimensions (from `design/parameters.json`): length 1800, width 780, height 850, lower rail top 250, slat overhang 20, target slat gap; the tray sizes are listed there too. Each can be changed within its limits; every derived file is regenerated, including the calculations, which must still pass. The section is fixed in this revision because the screw set-out is drawn for it.

## Assumptions and limits

- The bench stands on four firm, level slabs.
- Loads within the duty. The bench is not fixed down; the push limits in the operating guide apply when it is empty.
- The checks use C18. With C24 values the largest utilisation is 0.78. Ungraded treated timber has no strength class: it is not equivalent to either.

## Acceptance criteria

1. Calculations: every strength, stiffness and stability check at a utilisation of 1.0 or less (current maximum 0.94).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): no rocking; rail and slat deflections within the predicted limits with no residual set over 1 mm; no joint movement under the working forces; the edge load does not tip it; stainless screws throughout; no standing water.
4. Release: an independent review recorded in `engineering/review.md`, with no open safety blockers.
