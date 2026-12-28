# Design basis: AC-BP-FT revision A

AC-BP-FT revision A. This basis fixes what the design must do and what it is; it does not check strength, stiffness or stability — the calculations stage does that in code.

## Scope

This pack covers a steel fixture table for a metal workshop, built by its owner: the top with its fixture-hole grid, the welded frame, the levelling feet, and the maintenance regime that keeps the top flat and rust-free. The design is an Applied Commons original; no open design of this technology was ready to build from, so one configuration is chosen and specified here.

The pack leaves to suppliers or other documents: the fixture-hole accessories themselves (dogs, stops, clamps and jigs bought for the declared grid system — the technology record covers the technology, not each accessory), the welding machine and its power supply, the shop's fire-prevention and ventilation equipment, and the builder's own hazard assessment under the workplace rules of the country of use. The calculations, materials, costs, build, commissioning and operation stages produce the checks, cut list, prices, instructions and tests this basis calls for.

## The design selected, and why

A single plate top with a fixture-hole grid, carried on a welded square-tube frame with levelling feet. The work registers against the grid, so repeated setups come out the same; the grid is the interface that makes dogs, stops and clamps interchangeable between jobs.

The grid system is declared: 16 mm holes on a 50 mm square grid (D16/50), holes starting 25 mm from the datum edges. This is the metric European system named in the technology's related designs (the public D16/50 profile). It is not the US 5/8 in (15.875 mm) hole on a 2 in grid, and it is not the proprietary 3/4 in hole on a 2 in grid; those are different systems and their accessories do not fit this table (AC technology finding 3773: the systems are not interchangeable, and re-drilling a grid is major rework). A single declared system is chosen because every accessory bought for it then fits every job, and because re-drilling the grid into plate is rework, not a variant.

The simplest configuration that meets the outcome: one fixed plate on one fixed frame, no moving parts, no pivots, no linkages. The table stands on four legs with levelling feet so it can be levelled on an uneven or cold-shop floor; every load has a path to the ground through the legs. The geometry is fixed completely by the controlled dimensions and the declared grid, and can be checked by hand.

## Requirements

| Requirement | Statement |
|---|---|
| Intended application | General-purpose metal-shop fixture table: holds work square and repeatably for welding, assembly and light machining, registering work against a 16 mm hole grid on a 50 mm pitch. For adults doing ordinary metal shop work; not for children's use, not for overhead or structural welding without a separate risk assessment, not for outdoor use. |
| Required performance | The top stays flat within the declared tolerance over the declared reference area under the duty loads; no rocking on a level floor; the hole grid pitch is within tolerance so declared accessories fit; clamp force is directed against a solid component. |
| Capacity and working envelope | Distributed load 200 kg on the top; point load 100 kg on a 200 x 200 mm patch anywhere on the top; top 1200 x 600 mm at 850 mm working height; fixture-hole grid 16 mm holes on a 50 mm square grid, 24 holes along the length and 12 across the width (288 holes, derived in design-basis.md). |
| Operating environment | Indoor, sheltered building, may be unheated; not exposed to rain. In a cold or unheated shop the governing failure mode is condensation-driven rust on the steel surface (AC technology finding 3774), not direct weather. |
| Duty cycle | Regular daily use in a small shop. Weld spatter and surface damage are routine maintenance, not a defect (AC technology finding 3775, anecdotal weight). |
| Accuracy and tolerances | Flatness of the top declared locally over a reference area, not as one global figure: industry reference about 0.1 mm/m2, which over the 0.72 m2 top is 0.07 mm (derived below). Commercial cast-iron tables publish +/-0.005 in to +/-0.0075 in (0.13 mm to 0.19 mm) over the whole table (AC technology finding 3768). Hole pitch and hole diameter per the declared D16/50 grid. |
| Available materials and components | Steel plate top and steel square-tube frame, all from retail; European stock (mm, ISO fasteners). Plate and tube grades are fixed in design/parameters.json with their sources. Fixture accessories bought for the declared D16/50 grid system. |
| Manufacturing constraints | One builder with basic metalworking tools (welder, drill, angle grinder, clamps). The plate is cut to size and the grid drilled on a jig; the frame is welded and levelled. The plate is stitch/skip welded to the frame to limit warping (AC technology finding 3772, guide-level). |
| Maintenance requirements | Clean and dry the top after use; apply a thin sacrificial rust-preventive film (paste wax, way oil or a lanolin-type coating) every 2-6 months in a damp shop, applied thin because thick coats collect grinding dust into an abrasive paste (AC technology finding 3774). |
| Safety requirements | Work clamped so a clamp cannot slip into the operator's path. Because fixtured work cannot readily be moved, movable fire hazards in the vicinity must be taken to a safe place or guarded before welding — OSHA 29 CFR 1910.252(a)(1)(i) (cited in the technology record; the equivalent duty applies under the workplace rules of the country of use). PPE per the shop's hazard assessment under OSHA 1910.132. The table is grounded for the welding return. Fume and coating hazards (galvanised, leaded or cadmium-plated steels) are covered by the shop's ventilation provisions, OSHA 1910.252(c). A competent person — the builder, a welder, or a supervisor with welding-supervision experience — approves the weld quality and the grounding before first use; this is a safety-critical step. |
| Cost constraints | Lowest-cost build that meets these requirements. A single unverified practitioner field report put a 48 x 36 in DIY table (2 x 2 x 1/8 in square-tube frame, 3/8 in hot-rolled plate top, 34 in height) at $187 in materials, against $400-$800 retail (AC technology finding 3771). Commercial cast-iron options run $1,495-$9,300 (AC technology finding 3768). These are cost anchors, not specifications; the pack's costs stage prices the actual bill of materials in euro. |
| Acceptance criteria | The section "Acceptance criteria" below, and the tests the build stage writes in commissioning/acceptance-tests.md. |

## Design parameters with units and sources

The governing parameters, each with its value, unit and source, are in `design/parameters.json`. The controlled dimensions are: top length 1200 mm, width 600 mm, working height 850 mm; plate thickness 12 mm; frame square-tube 80 x 80 x 4 mm; fixture-hole grid 16 mm holes on a 50 mm square grid starting 25 mm from the datum edges. The duty loads are 200 kg distributed and 100 kg on a 200 x 200 mm patch. The flatness reference is declared locally over the top area at about 0.1 mm/m2.

Derived geometry, computed with python3 and copied from the printed values (never by hand):

- Holes along the length: 24, span 1150 mm, margins 25 mm each end.
- Holes across the width: 12, span 550 mm, margins 25 mm each side.
- Total holes: 288. Web between adjacent holes: 34 mm.
- Top plate: 0.72 m2 at 12 mm thick, mass 67.8 kg (steel at 7850 kg/m3).
- Frame square-tube 80 x 80 x 4 mm section area 1216 mm2, mass 9.55 kg/m; rail length per level 3.60 m; rail mass (two levels) 68.7 kg; leg length 838 mm, leg mass 32.0 kg.
- Total steel mass approximately 168.5 kg.
- Duty: distributed 1962 N; point 981 N on a 200 x 200 mm patch; self weight approximately 1653 N.

## Assumptions

- The table stands on a level, firm floor. On an uneven floor, use the levelling feet; do not shim with loose packs.
- The declared D16/50 grid system is fixed for this revision. A different grid system is a change to the design and needs its own accessory check.
- The 200 kg distributed and 100 kg patch loads are a duty envelope for the calculations stage to check; they are not yet verified by calculation.
- The $187 DIY figure is a single unverified field report; it is a cost anchor, not a specification.
- Flatness is declared locally over a reference area, not as one global figure; the acceptance test measures the declared reference area.

## Limits of use

- Indoor, sheltered use only; not for rain or outdoor exposure.
- The declared grid system is fixed; mixing grid systems is rework, not a variant.
- No vice or heavy fixture is included. Bolting a vice, or any heavy fixture, to the top is a change to the design and needs its own check of the top and the frame.
- Working height is 850 mm; it is not adjustable in this revision.
- The table is not a lifting anchor, not a crowd barrier, and not a substitute for the shop's fire-prevention and ventilation equipment.

## Acceptance criteria

1. Calculations: the top and frame strength and stiffness checks pass at a utilisation of 1.0 or less under the duty loads (to be produced at the calculations stage).
2. Consistency: the pack's own checks pass, so the drawings, cut list, BOM, CAD and instructions all match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): the top is flat within the declared tolerance over the declared reference area; no rocking on a level floor; the hole grid pitch is within tolerance so declared accessories fit; clamp force is directed against a solid component.
4. Release: an independent review is recorded, with no open safety blockers, and a competent person has approved the weld quality and the grounding before first use.
