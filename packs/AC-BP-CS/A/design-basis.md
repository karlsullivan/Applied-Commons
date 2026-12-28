# Design basis: AC-BP-CS revision A

## Need and use

A table saw crosscuts accurately only if the work is registered square to the cut and held flat while the blade passes. A mitre gauge alone asks the operator to hold long or wide work steady at arm's length; a fence that drifts out of square makes every cut slightly wrong. This sled runs in the saw's mitre slots, registers the work against a fence squared by the five-cut method, holds the work down next to the fence with a two-bracket hold-down guard, and carries length stops for repeatable cuts. The graph links it as design `ac-bp-cs` under technology `ws-stationary-sawing` (capability `ws-woodworking`).

- **Capabilities it establishes:** crosscutting boards and panels to length on a table saw by one person, square to the work edge and repeatable without measuring each cut; holding work flat next to the blade with a guard that stays clear of the blade plane.
- **Designs it enables:** repeatable panel and frame cutting behind the woodshop's production for other systems (AC-BP-PB, AC-BP-CH, AC-BP-DR); it works with the outfeed and assembly bench AC-BP-OF revision A, which supports long work leaving the saw.
- **Resources it replaces:** a mitre gauge and a separate measuring step for every cut; a second person steadying long work at the saw.
- **External dependencies it reduces:** bought hardware is the screws, bolts, T-nuts, star knobs and epoxy; the rest is the woodshop's own stock (C24 45 x 95, 18 mm birch plywood) and a hardwood or PE-UHMW runner bar.

Users are adults working a table saw. Building it needs a competent amateur with basic power-tool and drilling skills, including blind holes and a blind slot in the fence's bottom edge. It is not a ripping aid: the saw's own rip fence, guard, riving knife and push sticks stay in use, and this pack does not change them.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Crosscutting to length on a table saw: a sled on runners in the mitre slots, a five-cut fence, a hold-down guard and two length stops. |
| Required performance | Cuts square to the work edge within 1 mm over 600 mm after five-cut adjustment; runners slide in the slots without play and never bear on the slot floors; the hold-down guard keeps work flat next to the fence; stops repeat lengths within 1 mm; every check in engineering/calculations/results.md and tools/model.py passes at a utilisation of 1.0 or less. |
| Capacity and working envelope | Base 700 x 450 mm on the saw table (reference table height 900 mm); blade slot from 250 to 500 mm from the base's front edge; fence 400 mm long and 95 mm high; the hold-down guard suits work 100 mm or more wide (from the fence towards the operator), 400 mm or more long (along the fence) and 18 to 45 mm thick. |
| Height | Works on the saw table at its own height; the reference saw's table is 900 mm (measured placeholder). The base lies flat on the table: all fixings are counterbored or sit above the work. |
| Mitre slots | The runners are sized from the measured slots by accalc v3 `runner`: reference slot width 10 mm, depth 12 mm, slots at +/-150 mm from the blade plane. The saw values are placeholders the builder measures (assumption A1). |
| Operating environment | Service class 2 (EN 1995-1-1): a sheltered building that may be unheated; not outdoors. Used on a table saw with its guard and riving knife in place. |
| Duty cycle | Daily crosscutting of boards and panels. Work side push 150 N at a stop; push along the feed 150 N; guard hand torque 1 N m; stop knob torque 3 N m; fence screw torque 5 N m. Safety factor 1.5 on the push limits. |
| Accuracy and tolerances | Parts within 1 mm of size; runners fitted to the measured slots with 0.05 to 0.5 mm side clearance and 0.5 to 3 mm below; fence square within 0.5 mm/m after five-cut adjustment; stops repeat within 1 mm; guard parts at least 30 mm clear of the blade plane. |
| Available materials and components | Planed C24 45 x 95 spruce in 3600 mm lengths, 18 mm birch plywood 1525 x 1525 (EN 636-2 class 2 or 3), structural screws 5 x 60 and 5 x 90 with an ETA, wood screws 4 x 30 and 5 x 40, M6 and M8 bolts, M8 drive-in T-nuts, M6 and M8 star knobs, two-part epoxy, hardwood or PE-UHMW runner bar, all from retail (materials/procurement.md). |
| Manufacturing constraints | Hand-held tools only: circular saw, jigsaw, drill/driver, clamps, chisel and an auger bit for the fence's blind hole and slot. One person builds it. The plywood parts come from one 1525 mm sheet and its offcuts; the timber from 45 x 95 stock. |
| Maintenance requirements | Recheck the fence's squareness with the five-cut test when cuts drift; re-tighten the stop knobs and the guard through-bolts monthly in regular use; replace a worn hold-down block or runner (operation/maintenance.md). |
| Safety requirements | The saw's own guard, riving knife and push sticks remain the primary protection. Every guard part stays at least 30 mm clear of the blade plane; the hold-down blocks keep the work flat beside the fence; push limits are stated in the operating guide. This is a safety-critical design under ws-stationary-sawing: no build from this revision until an independent review is recorded and the maintainer releases it. |
| Cost constraints | Lowest-cost retail materials that meet these requirements: Total unknown: prices are to be checked at purchase (Estonia, retail); materials/prices.csv lists every line as unknown for this draft. |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T8 in commissioning/acceptance-tests.md. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Work side push at a length stop | 150 N | short-term |
| Push along the feed | 150 N | short-term |
| Guard hold-down force (hand torque 1 N m on M8) | about 625 N | short-term |
| Fence screw clamping (hand torque 5 N m on M6 through-bolts of the guard) | about 4170 N preload per bolt | assembly |
| Stop knob torque | 3 N m | assembly |
| Safety factor on the push limits | 1.5 | |

Loads are factored by 1.5 (EN 1990, variable actions) for the strength checks. The calculations are in engineering/calculations/calc.py with accalc v3.

## Size and variants

Controlled dimensions (from `design/parameters.json`): base 700 long (feed) x 450 wide x 18 thick; blade slot from `blade_x` 250 to `slot_end_x` 500 from the base's front edge; fence front face at 550, 45 thick, 95 high, 400 long; runners 500 long. The saw's values (slot offset 150, slot width 10, slot depth 12, blade kerf 3.2, table height 900) are measured by the builder; the shipped values are placeholders. The guard brackets stand at y = -100 and -160; the length stops work on the +y side, stop 1 about 30 to 98 mm and stop 2 about 110 to 178 mm from the blade plane. Every derived file is regenerated by `tools/model.py`, and the calculations by `engineering/calculations/calc.py`, which must still pass. The build refuses a runner outside the method's clearances, a blade slot reaching the fence, a guard part within 30 mm of the blade plane, or a stop whose bolt leaves its plate (model checks C1 to C14).

## Structure

The base is one plywood panel. Two runners screw to its underside and project into the mitre slots. The fence stands on the base at the rear and is fixed by two structural screws 5 x 60 from below the base into a blind hole (the pivot) and a blind slot (the adjustment) in its bottom edge; the screw heads sit in counterbores under the base, so nothing protrudes above the table or into the work path. Five-cut adjustment is made with the sled off the saw: loose the two screws, tap the fence end, re-tighten, and test cut again.

Each hold-down guard bracket hangs on the fence above the work: a C24 reaction block through-bolted through the fence with two M6 bolts (washers and nuts behind the fence, bolt heads counterbored into the block's front face), a plywood arm cap screwed down onto the block, and an M8 stud with a star knob threading into an M8 nut epoxied in a hex recess in the arm cap's underside. The stud presses a plywood hold-down block onto the work beside the fence. Both brackets are on the -y side, so the work, registered against a stop on the +y side, reaches under both blocks.

The two length stop plates stand on the base against the fence on the +y side. Each plate has a slot along its length and clamps to the fence with an M8 carriage bolt, star knob and a flush-driven T-nut; its side face registers the work's end.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated, not exposed to rain.
- Timber: strength class C24 to EN 338, planed, kiln dried.
- Plywood: birch, 18 mm, bonding class EN 314-2 class 2 or 3 (EN 636-2 or EN 636-3).
- Structural screws: Rotho Blaas HBS or an equal screw with an ETA and the same or better values; the calculations use the ETA's values.
- Bolts and knobs: M6 and M8 zinc-plated steel; star knobs for hand adjustment; M8 drive-in T-nuts driven flush in the fence's front face.
- Adhesive: two-part epoxy for the guard's epoxied nuts; PVA D3 for the runner fixings where the runner material allows it.
- Runners: hardwood (beech) fitted in the season of use, or a PE-UHMW bar for a stable fit (accalc v3 `runner` limitations).

## Assumptions and limits

- Assumptions A1 to A7 are listed in engineering/calculations/results.md. Above all: the saw values are placeholders until measured (A1); the torque-preload relation is assumed, not measured (A2); the epoxied M8 nut's 1200 N uplift resistance is an assumption to be confirmed by the independent review and physical test T6 (A3).
- The guard suits work 100 mm or more wide and 400 mm or more long and 18 to 45 mm thick. Smaller or thicker work is cut with the saw's own hold-down and push stick, not with this guard.
- Five-cut adjustment is made with the sled off the saw table, because the fence screws are tightened from below the base.
- The blade slot is cut by the builder on first use, from 250 to 500 mm from the base's front edge, and ends before the fence: the fence is never kerfed in normal use.
- No ripping with the sled, and no work thicker than 45 mm under the guard.

## Acceptance criteria

1. Calculations: all checks in engineering/calculations/results.md pass at a utilisation of 1.0 or less, and model checks C1 to C14 pass (tools/model.py).
2. Consistency: the drawings, cut list, BOM, CAD and instructions all derive from design/parameters.json and design/model.json.
3. Physical, after building (commissioning/acceptance-tests.md): runners slide without play; the blade slot ends before the fence; the five-cut test shows the fence square within 0.5 mm/m; stops repeat lengths within 1 mm without slipping; the guard holds 18 mm and 45 mm work without the epoxied nut pulling out; a full cut runs without binding or kickback.
4. Release: an independent review is recorded in engineering/review.md, with no open safety blockers, and the maintainer releases this safety-critical design.
