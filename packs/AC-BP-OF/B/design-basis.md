# Design basis: AC-BP-OF revision B

## Need and use

A table saw cuts sheet and long stock accurately only if the work is supported as it leaves the blade. Without support, a long board tips off the back of the table, pinches the blade or is caught by a person reaching across; HSE asks for a take-off table reaching at least 1200 mm from the blade spindle, or a person to take off. This bench is that table, and between cuts it is the assembly table for what the saw produces. The graph links it as design `ac-bp-of` under the need `local-make-and-repair` (capability `ws-work-holding`, technology `ws-timber-workbenches`; it also serves `ws-woodworking`).

- **Capabilities it establishes:** ripping and crosscutting full sheets and long boards on a table saw by one person; a flat, level assembly surface at a known height; a crosscut sled or mitre gauge running fully through the cut.
- **Designs it enables:** the crosscut sled AC-BP-CS (its runners pass through the gaps), and the repeatable panel and frame cutting behind the woodshop's production for other systems (AC-BP-PB, AC-BP-CH, AC-BP-DR).
- **Resources it replaces:** a second person at the take-off end; a bought outfeed table or roller stands.
- **External dependencies it reduces:** bought hardware is the screws, glue and six levelling feet; the rest is the woodshop's own stock (C24 45 x 95, 18 mm birch plywood).

Users are adults working a table saw. Building it needs a competent amateur with basic power-tool skills. It is not a feed table: the saw's own guard, riving knife and push sticks stay in use.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Take-off (outfeed) table behind a table saw, and assembly bench; a shelf below. |
| Required performance | Carries the duty below with every strength and stiffness check at a utilisation of 1.0 or less; does not rack, rock or tip in normal use; work leaving the saw never meets an edge higher than the saw table. |
| Capacity and working envelope | 200 kg spread over the top, 100 kg on a 200 mm patch anywhere, also beside a gap; top 1550 x 1000 mm at 898 mm; 517 mm clear above the shelf. |
| Height | 2 mm below the saw table at every point, never above it: the saw table at 900 mm (measured), levelling feet adjusting the bench to it. |
| Take-off reach | At least 1200 mm from the blade spindle to the bench's far edge (HSE): 1310 mm with the values set. |
| Mitre slots | A 32 mm gap on each of the saw's mitre-slot lines, through the top, so a bar or runner up to 10 mm deep passes over the rails below with 3 mm to spare. |
| Operating environment | Service class 2 (EN 1995-1-1): a sheltered building that may be unheated; not outdoors. |
| Duty cycle | Daily: work sliding off the saw, assembly, clamping. No heavy hammering over a gap; no vice or heavy fixture without a new check. |
| Accuracy and tolerances | Parts within 1 mm of length; frame diagonals within 3 mm; screws within 2 mm of their set-out; gaps within 2 mm of their lines; top 2 mm (1 to 3) below the saw table across its full width. |
| Available materials and components | Planed C24 45 x 95 spruce, 18 mm birch plywood, structural screws 5 x 90 with an ETA, ordinary 5 mm wood screws, D3 PVA glue and M10 levelling feet, all from retail (materials/procurement.md). |
| Manufacturing constraints | Hand-held tools only: circular saw, jigsaw, drill/driver, clamps. One timber section; the top panels from one plywood sheet and the shelf from a second. One person builds it; two lift it. |
| Maintenance requirements | Recheck the height against the saw whenever either moves; check and re-tighten the screws monthly in regular use; replace a worn panel (operation/maintenance.md). |
| Safety requirements | Never above the saw table; 750 N down on the edge does not tip the empty bench (EN 527-2:2016, 4.3); push limits in the operating guide and on the nameplate; gap and saw-side edges chamfered; not a step or a seat. |
| Cost constraints | Lowest-cost retail materials that meet these requirements: Total 323.34 EUR (Estonia, Finland, Ireland, retail, prices checked 2027-01-02; FOOT-M10 an evidenced estimate). |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T8 in commissioning/acceptance-tests.md. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Distributed load on the top | 200 kg | medium-term |
| Point load on a 200 x 200 mm patch anywhere on the top, including beside a gap | 100 kg | short-term |
| Horizontal working force at the top, along the length (sliding work, assembly) | 300 N | short-term |
| Horizontal working force at the top, across the width (work leaving the saw) | 150 N | short-term |
| Vertical force on the edge of the top, empty bench (EN 527-2:2016, 4.3; test method EN 1730:2012, 7.2) | 750 N | must not tip |
| Safety factor on the push limits of use | 1.5 | |

Loads are factored by 1.5 (EN 1990, variable actions) for the strength checks. Deflections are computed under unfactored loads.

## Size and variants

Controlled dimensions (from `design/parameters.json`): length 1550 (across the feed), width 1000 (along the feed), height 898 (the saw table's 900 less 2), feet set 20 below the legs, top overhang 50 at the ends and 25 at the sides, shelf on rails whose top is 250 above the floor. The saw's values (table height, blade position `blade_x` 700 mm from the top's left end, slot offsets -150 and +150 mm, spindle to rear edge 300 mm) are measured by the builder; the shipped values are placeholders. The length is limited so that the top panels come from one 1525 mm plywood sheet. Every derived file is regenerated, including the calculations, which must still pass, and the screw set-out, which the build refuses if any distance falls below EN 1995-1-1 Table 8.2. The build also refuses a gap over an end frame and a panel narrower than 200 mm. The timber section is fixed at 45 x 95 mm in this revision, because the set-out is drawn for it.

## Structure

The frame is the AC-BP-WB revision C frame, widened: four laminated corner legs with long rails lapped on their front and back faces and short rails lapped on their end faces, at the top and at shelf level, and braces in the back frame and both end frames between the shelf and the upper rails. The front stays open for the shelf. A middle leg in each end frame carries a middle rail on the top's centreline, so each top panel spans 452.5 mm twice instead of once across the 1000 mm depth. Every joint is two screws in one column (the WB C joints). The top is 3 panels (P01A 534 wide, 0 to 534 mm from the top's left end; P01B 268 wide, 566 to 834 mm from the top's left end; P01C 684 wide, 866 to 1550 mm from the top's left end), each screwed to the front, middle and back rails, the end panels also to the short rails. The gaps split the top, so a push on a middle panel cannot spread to the end frames through the top: it reaches the back brace through that panel's screws on the back rail, and its twist is carried by the front and back rails bending flat between the end frames (results.md, RACK-SPLIT). The bench stands on six M10 levelling feet in T-nuts in the legs' feet.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated, not exposed to rain. Outdoor use is outside the basis.
- Timber: strength class C24 to EN 338, planed (kalibreeritud), kiln dried.
- Plywood: birch, 18 mm, bonding class EN 314-2 class 2 or 3 (EN 636-2 or EN 636-3). Interior plywood (EN 636-1, class 1 bond) is acceptable only in a heated, dry workshop.
- Structural screws (rail joints and braces): Rotho Blaas HBS 5 x 90 (ETA-11/0030) or fischer PowerFast II CTP 5 x 90 (ETA-19/0175), in 3 mm pilot holes; another screw with an ETA and the same or better values is acceptable. The calculations use HBS's values, which FPF II's equal or exceed in solid timber (materials/procurement.md).
- Other screws (lamination, top and shelf): zinc-plated countersunk Torx wood screws 5 x 70 and 5 x 45.
- Glue: PVA wood glue, EN 204 class D3.
- Feet: M10 levelling feet, steel stud at least 40 mm, pad at least 40 mm, swivel, static rating at least 300 kg each; M10 drive-in T-nuts with a flange of at least 25 mm. The flange bears on the leg's end grain, so the load presses the T-nut in (results.md, FOOT-TNUT).

## Assumptions and limits

- The bench stands on a firm floor, near enough level for the feet's adjustment. The feet set the height; do not cut the legs to suit the saw.
- The saw stands still. If the saw or the bench is moved, the height and the gaps' alignment are rechecked before the next cut (operating guide).
- The top panels are replaceable wearing surfaces fixed with screws only. They also carry racking forces to the frame: refit all their screws after replacing one.
- No vice is included. A vice, or any heavy fixture bolted to the top, is a change to the design and needs its own check of the top and the frame.
- Stability is checked on the empty bench, which errs low. The horizontal working forces are for the strength checks; pushing at the top is a limit of use.

## Acceptance criteria

1. Calculations: all strength and stiffness checks pass at a utilisation of 1.0 or less (current maximum 0.92).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions all match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): square within 3 mm on the diagonals; no rocking; top 1 to 3 mm below the saw table at every point checked and never above it; a mitre gauge's bar runs through each gap without touching; deflection under the duty loads within the predicted limits, with no residual set over 1 mm; no joint movement; tipping force within 25 % of the calculated value.
4. Release: an independent review is recorded in engineering/review.md, with no open safety blockers.
