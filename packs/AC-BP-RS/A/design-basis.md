# Design basis: AC-BP-RS revision A

Pack: AC-BP-RS revision A (basis stage). An original Applied Commons design; hardware files are released under CERN-OHL-S-2.0 and documents under CC-BY-SA-4.0 (see ATTRIBUTION.md).

## Scope

This pack is the complete set of documents from which a suitably skilled builder makes, installs, commissions, operates and maintains one folding, height-adjustable roller stand for supporting long stock at a bench, a saw or a planer. It covers the stand itself: frame, head, rollers, adjustment and their fixings. It does not cover the machine the stand serves, a sheet panel (supported at two stands plus the machine table, this stand carrying only one end), the stock being machined, or any powered function: the stand has none. Design decisions left to suppliers are limited to buying the standard components named in design/parameters.json.

## Need and use

When one person saws, planers or crosscuts long boards, panels and sheet goods, the far end of the stock needs a support at machine-table height, or the stock sags, binds and the cut wanders. Applied Commons knowledge records sagging of long stock without a mid-span support as a failure mode of workshop work-holding, with supports spaced about 1.2 to 1.8 m (4 to 6 ft) apart for long material. A roller stand lets one person carry long stock through a machine without a second pair of hands: the stock rests on two rollers and is pushed or pulled along, the rollers turning with it. The graph links this stand as a work-holding aid under the capability `ws-work-holding` and the technology `ws-timber-workbenches`.

Users are adults doing ordinary workshop tasks. Building it needs a competent amateur with basic power-tool skills: saw, drill/driver, clamps. It is not designed for children's use, for powered machinery fixtures, outdoors, or as a seat or step.

## Reference design

The reference design is the WORKPRO folding roller stand (ASIN B0CJM1YGDK), a commercial folding, height-adjustable roller stand; its published dimensions are recorded in design/parameters.json under `reference` (roller length 295, base width 430, height 686 to 1092, load capacity 113). What is kept from it: the overall arrangement — a folding A-frame base whose legs swing in about a pivot, a height-adjustable frame, and a roller head across the stock. What is changed and why: the reference is a steel tube-and-clamp product; this pack rebuilds the same arrangement in timber (C24 45 x 95) with a pin-indexed lap-joint height adjustment instead of clamp collars, and a removable quick-release pin instead of the reference's locking lever, so every part is cuttable with hand tools from one timber section. The published duty of 113 kg is not carried over: this pack states its own duty (100) and checks it in the calculations stage. No drawing or text is copied from the reference; only its published dimensions, which are facts.

## Design selected and why

No open design of this technology was found that is ready to build from: commercial roller stands are bought products with unknown design files, and the Applied Commons library holds no roller-stand design. The configuration is therefore specified in-house, following the house rule of the simplest configuration that meets the capability's outcome, with fixed or simply pivoted parts and no linkages.

Selected: a folding A-frame stand with a twin-roller head.

- Two side trestles of C24 45 x 95 spruce. Each trestle is a pair of legs splayed across the stock, pivoted at the head by one M10 bolt each whose axis lies along the stock, so the legs swing in across the stand when folding. A removable locking pin through both legs holds the splay fixed; pull the pin to fold. Rubber feet. Each leg pivots on a fixed head block: a C24 45 x 95 cleat screwed and glued to the underside of the two side beams at each trestle station, with the leg bearing between two plywood cheeks bolted to the cleat. Nothing is glued or screwed to a leg that rotates; the only joint at a leg top is the M10 pivot bolt, so the fold has no fastener to fatigue.
- Height adjustment: pin-indexed lapped leg extensions on both legs of each trestle. A fixed hole row in the leg and a matching hole row in the extension give discrete working heights on two M12 through-bolts; the legs are plain sawn timber, so no manufactured telescoping tube is needed.
- Head: two side beams running along the stock, one each side of the roller, 700 long and 95 deep, each one 18 mm birch plywood plate. Each side beam carries both roller axles through its thickness at the two roller stations: an M10 axle bolt passes through coaxial holes in the two side beams and the 500 steel tube of 26.9 turns on a sleeve between them, the axle across the stock so the stock feeds lengthwise over the turning tubes. The axle holes are set 40 below the side-beam top edges; the tubes turn between the beams and the stock bears on the tubes, the two beams standing beside the stock and guiding it. The two rollers stand 300 apart along the stock, supporting it at two points; the side beams are screwed and glued to the fixed head blocks on the leg tops, and the beams carry the axle loads in double shear on the bolts.
- Load path: stock -> rollers -> axles -> side beams -> head blocks -> legs -> feet -> floor. Every link is a straight bearing or a pinned connection; nothing blocks the fold or the adjustment.

Why this and not the alternatives: a telescoping-tube stand needs drawn tube and clamp hardware and a locked-length check, and a sliding-carriage head adds a linkage; the pin-indexed lap joint meets the same outcome with parts a shop can cut from one timber section and ISO fasteners. Folding matters because the stand must be carried to and from the machine and stored in a shop corner.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Supporting long stock (boards, panels, sheet goods) at the working height of a bench, saw or planer table, for one person feeding the stock by hand; supports the far end of stock with supports spaced about 1.2 to 1.8 m apart (Applied Commons technology knowledge, finding on support spacing). |
| Required performance | Carries the duty below with every strength, stiffness and stability check at a utilisation of 1.0 or less (checked in the calculations stage, in code); rollers turn freely by hand; the stand does not rack, rock, collapse or tip in normal use; folds and unfolds without tools. |
| Capacity and working envelope | One stand: 100 vertical on the rollers, centred; 300 horizontal push or pull along the stock direction at roller height; head height 700 to 1000 in 50 steps; two rollers, axis 500 across the stock, centres 300 apart along the stock; two side beams along the stock, 700 long and 95 deep, one each side of the roller, the head 536 across the stock; foot spacing across the stock 564 mm at the lowest height to 782 mm at the highest (centreline, at the design splay, pivots 80 mm from the head centreline), on a trestle base 500 long along the stock. |
| Operating environment | Service class 2 (EN 1995-1-1): a sheltered building that may be unheated; not outdoors. Level, firm floor. |
| Duty cycle | Intermittent use, a few hours at a time, one person feeding stock by hand. No impact loading, no one standing on the stand or the stock it carries. |
| Accuracy and tolerances | Head height steps at 50; leg lengths within 1 mm of the cut list; pin holes within 0.5 mm of their set-out; both trestles level to within 2 mm at the head; rollers free to turn with no side play that binds the stock. |
| Available materials and components | Planed C24 45 x 95 spruce; 18 mm birch plywood for the head beams and feet pads; steel tube roller (26.9 OD x 2 mm wall, S235) or a bought roller of equal or greater declared capacity; M10 pivot and axle bolts, M12 height-lock through-bolts, all ISO 8.8 with washers and nuts; rubber feet; structural screws 5 x 90 with an ETA (as AC-BP-WB revision A uses); ordinary 5 mm wood screws; D3 PVA glue where a lapped joint is glued as well as bolted. All from retail (materials/procurement.md, a later stage). |
| Manufacturing constraints | Hand-held tools only: saw, drill/driver, clamps, tape. One timber section (45 x 95). The head beams and foot pads cut from one 18 mm plywood sheet. One person builds it; two for lifting assembled stands above 1.8 m of stock length. |
| Maintenance requirements | Check and re-tighten the pivot and height-lock bolts monthly in regular use — re-tightening a pivot bolt clamps only the two fixed head plates onto the sleeve ends and cannot clamp the rotating leg, which turns on the sleeve (the pivot detail in Structure); check the sleeve for wear and the leg holes for ovalisation at the same time, check the hole rows for elongation before each season of heavy use; keep the roller axles clean and re-grease lightly yearly; replace a roller whose tube is bent or whose bearing has play (operation/maintenance.md, a later stage). |
| Safety requirements | The stand does not tip under the four tip-check cases below at full head height — across the stock and along the stock, each empty and loaded (stability check, calculations stage); no pinch points in the fold that trap fingers when set up (the fold is a hazard only while folding — the operating guide, a later stage, says so); edges broken; not a step or a seat; the height-lock bolts must be hand-tight plus tool-tight before loading, and the pin/index must be visible from the operator's position. |
| Cost constraints | Lowest-cost retail materials that meet these requirements; euro prices, Estonia, to be checked at the procurement stage (materials/procurement.md). No price is asserted in this basis. |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T4 in commissioning/acceptance-tests.md (a later stage). |

## Duty

The basis states the loads the calculations stage checks against; it does not check them.

| Item | Value | Duration class |
|---|---|---|
| Vertical load on the rollers, centred | 100 | medium-term |
| Vertical load on one roller (worst off-centre case, load 100 from the nearer roller axis) | 66.7 (2/3 of the 100 duty to the nearer roller, rollers 300 apart; the absolute worst case, stock directly over one roller axis, puts the full 100 on that roller) | short-term |
| Horizontal force at roller height, along the stock direction | 300 | short-term |
| Horizontal force at roller height, across the stock direction | 150 | short-term |
| Tip check, case 1: empty stand, force 300 across the stock at roller height, full head height | 300 | must not tip |
| Tip check, case 2: loaded stand, 100 load shifted 100 toward the tipping side across the stock, same 300 across-stock force at full head height | 300 | must not tip |
| Tip check, case 3: empty stand, force 300 along the stock at roller height, full head height | 300 | must not tip |
| Tip check, case 4: loaded stand, 100 load shifted 100 toward the tipping end along the stock, same 300 along-stock force at full head height | 300 | must not tip |
| Safety factor on the tip checks, applied once to the unfactored forces above | 1.5 | |

Loads are factored by 1.5 (EN 1990, variable actions) in the calculations stage. Deflections are computed under unfactored loads. The one-roller figure is statics, not a separate assumption: with the rollers 300 apart, stock carried 100 off centre puts two thirds of the 100 duty (66.7) on the nearer roller; directly over a roller axis it puts the full 100 on that roller, which is the case the roller axle and beam fixings are checked against. The 100 and 300 figures are assumptions to check, set for consistency with AC-BP-WB revision A's duty (200 kg distributed, 100 point, 300 horizontal) at the scale of a single support stand; a heavier duty is a change to the design and needs its own check.

## Size and variants

Controlled dimensions are in design/parameters.json. Head height is set in 50 steps from 700 to 1000 by the pin-indexed leg extensions on all four legs; the splay is fixed by the quick-release pin and is not adjustable in this revision. Each roller is 500 of tube across the stock; the two rollers stand 300 apart along the stock, and the two side beams are 700 long along the stock and 95 deep, one each side of the roller, the roller axle passing through both beams at each of the two roller stations. The geometry is fixed completely by these numbers and can be checked by hand: the head-height datum is the top face of the side beams, the pivots sit 145 below that face at 80 each side of the head centreline, and with the design splay the legs bear on the floor at 564 mm spacing across the stock (centreline) at the lowest head height, widening to 782 mm at the highest; along the stock the stand is 700 long at the head, the two roller stations 300 apart. Every derived file in the pack is regenerated from these parameters, including the calculations, which must still pass.

## Structure

Each trestle is two legs pivoted at the head by one M10 bolt each, the pivot axes along the stock, so the legs swing in across the stand when folding. The pivot is a fixed head block at each trestle station: a C24 45 x 95 cleat screwed and glued to the underside of the two side beams, with the leg top bearing between two 18 mm plywood cheeks bolted to the cleat; the cheeks stand 48 apart along the stock, a steel sleeve of 20 outside diameter and 48 length spans that gap and the leg hole turns on the sleeve, and the M10 pivot bolt clamps the two fixed cheeks onto the sleeve ends. Tightening the bolt therefore cannot clamp the rotating leg: the sleeve sets the grip length, so the fold stays free whatever the bolt torque, and the monthly re-tightening in maintenance cannot lock it (review finding of 2027-01-01). No screw or glue joint touches a rotating leg, so the fold has no fastener to fatigue and the only worn joint is the sleeve and leg-hole bearing, which is checked in maintenance. A removable 8 mm steel quick-release pin through aligned holes in both legs, about a third of the way down from the head, holds the legs open at the fixed design splay; the pin is the only thing setting the splay, so pulling it releases the fold completely — the legs swing in about the head pivots until they hang vertical side by side under the head (the folded pair is about 48 wide across the stock plus the legs' own thickness), with nothing to remove and no tools. Both legs of both trestles carry the pin-indexed extensions: a row of 13 mm holes (for M12) in each leg and a matching row in its extension, locked by two M12 through-bolts, so every leg is adjustable and the head stays level through the full height range. The head is two 18 mm plywood side beams, 700 long along the stock and 95 deep, one each side of the roller, screwed and glued to the head blocks; each side beam carries both roller axles through its thickness at the two roller stations, an M10 axle bolt through coaxial holes in the two beams with the 500 tube of 26.9 turning on a sleeve between them, the axle across the stock. The axle holes are set 40 below the side-beam top edges, so the tubes turn between the beams and the stock bears on the tubes while the beams stand beside it and guide it. The two roller stations stand 300 apart along the stock, so the two rollers support the stock at two points and the axle bolts bear in double shear. Feet are 18 mm plywood pads with a rubber sole. Folding is done with the stock off the stand and fingers clear of the leg heads; the operating guide (a later stage) says so.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated, not exposed to rain. Outdoor use is outside the basis.
- Timber: strength class C24 to EN 338, planed, kiln dried. The calculations stage uses the EN 338 C24 values (fm k = 24 N/mm2, E0,mean = 11 000 N/mm2) as AC-BP-WB revision A does.
- Plywood: birch, 18 mm, bonding class EN 314-2 class 2 or 3 (EN 636-2 or EN 636-3). Interior plywood (EN 636-1, class 1 bond) is acceptable only in a heated, dry workshop.
- Steel tube roller: S235 minimum, 26.9 OD x 2 mm wall, or a bought roller with a declared capacity equal to or greater than the duty.
- Bolts: ISO 4014/4017 M10 and M12, class 8.8, with flat washers and nuts (ISO 4032). Structural screws: 5 x 90 with an ETA, equal to or better than the AC-BP-WB revision A specification.
- Glue: PVA wood glue, EN 204 class D3.
- Feet: rubber, 60 mm diameter, bonded or screwed.

## Assumptions and limits

- The stand stands on a level, firm floor. On an uneven floor, shim the feet; do not cut the legs.
- The duty figures (100, 300, 150) are assumptions to check, consistent with AC-BP-WB revision A at the scale of one support stand. They are not a rated capacity: no consumer standard or rating scheme for timber support stands was found, and commercial rated-capacity practice exists for steel stands but not timber ones. The stand is marked with its checked capacity only after the calculations stage passes.
- The 50 height steps are a design choice, not a measured requirement; finer steps would need more holes and a stronger lap.
- Stability is checked against four tip cases at full head height, each with an unfactored horizontal force of 300 (across the stock) or 300 (along the stock) applied at roller height: cases 1 and 2 across the stock (empty stand; loaded stand with the 100 load shifted 100 toward the tipping side across the stock), cases 3 and 4 along the stock (empty stand; loaded stand with the load shifted 100 toward the tipping end along the stock). Both directions are checked because the base is not symmetric: the across-stock foot spacing grows with head height (564 mm at the lowest to 782 mm at the highest) while the along-stock base is fixed at the 500 trestle station spacing, so the two directions tip about different axes with different resistance arms and which one governs changes with head height. The loaded case in each direction governs; the calculations stage checks all four cases at full head height and confirms which case governs. The 1.5 safety factor is applied once, to the unfactored forces, in the calculations stage.
- The splay is set by one removable 8 mm quick-release pin through both legs of each trestle: the pin alone fixes the leg spacing, so pulling it releases the fold completely and the legs swing in about the head pivots; no rigid bar or linkage constrains the fold. The fold is done with the stock off the stand.
- No vice, no clamp, no powered function is part of this design.

## Acceptance criteria

1. Calculations: all strength, stiffness and stability checks pass at a utilisation of 1.0 or less (the calculations stage does this in code; the basis asserts nothing about the result).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions all match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): T1 height steps hold within 2 mm; T2 rollers turn freely by hand with no bind; T3 the stand does not rock on a level floor under 300 horizontal at full height; T4 the fold and unfold cycle ten times with no loose or split fixing.
4. Release: an independent review is recorded in engineering/review.md, with no open safety blockers.
