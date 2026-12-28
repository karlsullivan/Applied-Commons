# Design basis: AC-BP-RS revision A

Pack: AC-BP-RS revision A (basis stage). An original Applied Commons design; hardware files are released under CERN-OHL-S-2.0 and documents under CC-BY-SA-4.0 (see ATTRIBUTION.md).

## Scope

This pack is the complete set of documents from which a suitably skilled builder makes, installs, commissions, operates and maintains one folding, height-adjustable roller stand for supporting long stock at a bench, a saw or a planer. It covers the stand itself: frame, head, rollers, adjustment and their fixings. It does not cover the machine the stand serves, a sheet panel (supported at two stands plus the machine table, this stand carrying only one end), the stock being machined, or any powered function: the stand has none. Design decisions left to suppliers are limited to buying the standard components named in design/parameters.json.

## Need and use

When one person saws, planers or crosscuts long boards, panels and sheet goods, the far end of the stock needs a support at machine-table height, or the stock sags, binds and the cut wanders. Applied Commons knowledge records sagging of long stock without a mid-span support as a failure mode of workshop work-holding, with supports spaced about 1.2 to 1.8 m (4 to 6 ft) apart for long material. A roller stand lets one person carry long stock through a machine without a second pair of hands: the stock rests on two rollers and is pushed or pulled along, the rollers turning with it. The graph links this stand as a work-holding aid under the capability `ws-work-holding` and the technology `ws-timber-workbenches`.

Users are adults doing ordinary workshop tasks. Building it needs a competent amateur with basic power-tool skills: saw, drill/driver, clamps. It is not designed for children's use, for powered machinery fixtures, outdoors, or as a seat or step.

## Design selected and why

No open design of this technology was found that is ready to build from: commercial roller stands are bought products with unknown design files, and the Applied Commons library holds no roller-stand design. The configuration is therefore specified in-house, following the house rule of the simplest configuration that meets the capability's outcome, with fixed or simply pivoted parts and no linkages.

Selected: a folding A-frame stand with a twin-roller head.

- Two side trestles of C24 45 x 95 spruce. Each trestle is a pair of legs splayed across the stock, pivoted at the head by one M10 bolt each whose axis lies along the stock, so the legs swing in across the stand when folding. A pivoted spreader bar of fixed length holds each pair of legs open at a fixed splay; rubber feet.
- Height adjustment: pin-indexed lapped leg extensions on both legs of each trestle. A fixed hole row in the leg and a matching hole row in the extension give discrete working heights on two M12 through-bolts; the legs are plain sawn timber, so no manufactured telescoping tube is needed.
- Head: two head beams, one screwed along the stock to the leg tops of each trestle, 700 mm long. Each beam carries one roller: 500 mm of 26.9 mm steel tube on an M10 axle, the axle across the stock so the stock feeds lengthwise over the turning tubes. The two rollers stand 300 mm apart along the stock, supporting it at two points.
- Load path: stock -> rollers -> head beams -> legs -> feet -> floor. Every link is a straight bearing or a pinned connection; nothing blocks the fold or the adjustment.

Why this and not the alternatives: a telescoping-tube stand needs drawn tube and clamp hardware and a locked-length check, and a sliding-carriage head adds a linkage; the pin-indexed lap joint meets the same outcome with parts a shop can cut from one timber section and ISO fasteners. Folding matters because the stand must be carried to and from the machine and stored in a shop corner.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Supporting long stock (boards, panels, sheet goods) at the working height of a bench, saw or planer table, for one person feeding the stock by hand; supports the far end of stock with supports spaced about 1.2 to 1.8 m apart (Applied Commons technology knowledge, finding on support spacing). |
| Required performance | Carries the duty below with every strength, stiffness and stability check at a utilisation of 1.0 or less (checked in the calculations stage, in code); rollers turn freely by hand; the stand does not rack, rock, collapse or tip in normal use; folds and unfolds without tools. |
| Capacity and working envelope | One stand: 100 kg vertical on the rollers, centred; 300 N horizontal push or pull along the stock direction at roller height; head height 700 to 1000 mm in 50 mm steps; two rollers, axis 500 mm across the stock, centres 300 mm apart along the stock; head beams 700 mm along the stock; foot spacing across the stock 477 mm at the lowest height to 695 mm at the highest. |
| Operating environment | Service class 2 (EN 1995-1-1): a sheltered building that may be unheated; not outdoors. Level, firm floor. |
| Duty cycle | Intermittent use, a few hours at a time, one person feeding stock by hand. No impact loading, no one standing on the stand or the stock it carries. |
| Accuracy and tolerances | Head height steps at 50 mm; leg lengths within 1 mm of the cut list; pin holes within 0.5 mm of their set-out; both trestles level to within 2 mm at the head; rollers free to turn with no side play that binds the stock. |
| Available materials and components | Planed C24 45 x 95 spruce; 18 mm birch plywood for the head beams and feet pads; steel tube roller (26.9 mm OD x 2 mm wall, S235) or a bought roller of equal or greater declared capacity; M10 pivot and axle bolts, M12 height-lock through-bolts, all ISO 8.8 with washers and nuts; rubber feet; structural screws 5 x 90 with an ETA (as AC-BP-WB revision A uses); ordinary 5 mm wood screws; D3 PVA glue where a lapped joint is glued as well as bolted. All from retail (materials/procurement.md, a later stage). |
| Manufacturing constraints | Hand-held tools only: saw, drill/driver, clamps, tape. One timber section (45 x 95). The head beams and foot pads cut from one 18 mm plywood sheet. One person builds it; two for lifting assembled stands above 1.8 m of stock length. |
| Maintenance requirements | Check and re-tighten the pivot and height-lock bolts monthly in regular use; check the hole rows for elongation before each season of heavy use; keep the roller axles clean and re-grease lightly yearly; replace a roller whose tube is bent or whose bearing has play (operation/maintenance.md, a later stage). |
| Safety requirements | The stand does not tip under 300 N horizontal at full head height with the load on the rollers (stability check, calculations stage); no pinch points in the fold that trap fingers when set up (the fold is a hazard only while folding — the operating guide, a later stage, says so); edges broken; not a step or a seat; the height-lock bolts must be hand-tight plus tool-tight before loading, and the pin/index must be visible from the operator's position. |
| Cost constraints | Lowest-cost retail materials that meet these requirements; euro prices, Estonia, to be checked at the procurement stage (materials/procurement.md). No price is asserted in this basis. |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T4 in commissioning/acceptance-tests.md (a later stage). |

## Duty

The basis states the loads the calculations stage checks against; it does not check them.

| Item | Value | Duration class |
|---|---|---|
| Vertical load on the rollers, centred | 100 kg | medium-term |
| Vertical load on one roller (worst off-centre case, load 100 mm from the nearer roller axis) | 66.7 kg (2/3 of the 100 kg duty to the nearer roller, rollers 300 mm apart; the absolute worst case, stock directly over one roller axis, puts the full 100 kg on that roller) | short-term |
| Horizontal force at roller height, along the stock direction | 300 N | short-term |
| Horizontal force at roller height, across the stock direction | 150 N | short-term |
| Tip check: horizontal force at full head height, empty stand | 300 N | must not tip |
| Safety factor on the tip check | 1.5 | |

Loads are factored by 1.5 (EN 1990, variable actions) in the calculations stage. Deflections are computed under unfactored loads. The one-roller figure is statics, not a separate assumption: with the rollers 300 mm apart, stock carried 100 mm off centre puts two thirds of the 100 kg duty (66.7 kg) on the nearer roller; directly over a roller axis it puts the full 100 kg on that roller, which is the case the roller axle and beam fixings are checked against. The 100 kg and 300 N figures are assumptions to check, set for consistency with AC-BP-WB revision A's duty (200 kg distributed, 100 kg point, 300 N horizontal) at the scale of a single support stand; a heavier duty is a change to the design and needs its own check.

## Size and variants

Controlled dimensions are in design/parameters.json. Head height is set in 50 mm steps from 700 to 1000 mm by the pin-indexed leg extensions; the splay is fixed by the spreader bars and is not adjustable in this revision. Each roller is 500 mm of tube across the stock; the two rollers stand 300 mm apart along the stock, and the head beams are 700 mm long. The geometry is fixed completely by these numbers and can be checked by hand: at 1000 mm head height with the splay as set, the legs bear on the floor at about 695 mm spacing across the stock, a base wide enough for the head; along the stock the stand is 700 mm long at the head beams. Every derived file in the pack is regenerated from these parameters, including the calculations, which must still pass.

## Structure

Each trestle is two legs pivoted at the head by one M10 bolt each, the pivot axes along the stock, so the legs swing in across the stand when folding. A spreader bar of fixed length, pivoted at each end, holds the legs open at a fixed splay; lifting the stand off the floor lets the bars go slack and the legs swing in, so the stand folds flat with nothing to remove and no tools. The front legs carry the pin-indexed extensions: a row of 13 mm holes (for M12) in the leg and a matching row in the extension, locked by two M12 through-bolts. The head is two 18 mm plywood beams, 700 mm long, screwed and glued to the leg tops of each trestle; each beam carries one roller of 500 mm of 26.9 mm steel tube on an M10 axle through the beam, the axle across the stock, the tube turning on a sleeve. The two rollers stand 300 mm apart along the stock. Feet are 18 mm plywood pads with a rubber sole. Folding is done with the stock off the stand and fingers clear of the leg heads; the operating guide (a later stage) says so.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated, not exposed to rain. Outdoor use is outside the basis.
- Timber: strength class C24 to EN 338, planed, kiln dried. The calculations stage uses the EN 338 C24 values (fm k = 24 N/mm2, E0,mean = 11 000 N/mm2) as AC-BP-WB revision A does.
- Plywood: birch, 18 mm, bonding class EN 314-2 class 2 or 3 (EN 636-2 or EN 636-3). Interior plywood (EN 636-1, class 1 bond) is acceptable only in a heated, dry workshop.
- Steel tube roller: S235 minimum, 26.9 mm OD x 2 mm wall, or a bought roller with a declared capacity equal to or greater than the duty.
- Bolts: ISO 4014/4017 M10 and M12, class 8.8, with flat washers and nuts (ISO 4032). Structural screws: 5 x 90 with an ETA, equal to or better than the AC-BP-WB revision A specification.
- Glue: PVA wood glue, EN 204 class D3.
- Feet: rubber, 60 mm diameter, bonded or screwed.

## Assumptions and limits

- The stand stands on a level, firm floor. On an uneven floor, shim the feet; do not cut the legs.
- The duty figures (100 kg, 300 N, 150 N) are assumptions to check, consistent with AC-BP-WB revision A at the scale of one support stand. They are not a rated capacity: no consumer standard or rating scheme for timber support stands was found, and commercial rated-capacity practice exists for steel stands but not timber ones. The stand is marked with its checked capacity only after the calculations stage passes.
- The 50 mm height steps are a design choice, not a measured requirement; finer steps would need more holes and a stronger lap.
- Stability is checked with the 300 N tip force at full head height in the worst position of the load: the empty stand, then the stand with the 100 kg load shifted to the worst roller so its centre of gravity moves toward the tipping edge. The worst load position governs; the calculations stage confirms which case governs.
- The spreader bars are pivoted at both ends and of fixed length: they set the splay when the stand is on the floor and go slack when it is lifted, so the stand folds flat with nothing to remove. The fold is done with the stock off the stand.
- No vice, no clamp, no powered function is part of this design.

## Acceptance criteria

1. Calculations: all strength, stiffness and stability checks pass at a utilisation of 1.0 or less (the calculations stage does this in code; the basis asserts nothing about the result).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions all match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): T1 height steps hold within 2 mm; T2 rollers turn freely by hand with no bind; T3 the stand does not rock on a level floor under 300 N horizontal at full height; T4 the fold and unfold cycle ten times with no loose or split fixing.
4. Release: an independent review is recorded in engineering/review.md, with no open safety blockers.
