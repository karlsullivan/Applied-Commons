# Design basis: AC-BP-MV revision B

## Need and use

A Moxon vise holds a board upright, edge up, with its end 113 mm above the bench top, so that joints can be sawn and pared standing up: dovetails, tenons and the shoulders of both. It also holds boards for planing end grain and edges, and panels for marking out. Two screws close a loose front chop against a rear chop that is fixed to the bench, so a board up to 500 mm wide is gripped across its whole width.

The graph places it under the capability `ws-work-holding` (need `local-make-and-repair`) as the design `ac-bp-mv`, in the technology `ws-timber-workbenches`. Users are adults doing hand-tool joinery. Building it needs basic power-tool skills and some chisel work. It is used indoors.

## What it establishes

| | |
|---|---|
| Capability | `ws-work-holding`: boards up to 500 mm wide and 75 mm thick held at a raised working height for sawing and paring joints and planing end grain. |
| Designs it enables | Anything joined by hand-cut dovetails or tenons in boards up to 500 mm wide: boxes, drawers, tool chests, cabinets, furniture frames; and accurate end-grain work on any timber design. |
| Resources it replaces | A bought twin-screw vise or vise hardware kit; a heavy face vise built into a bench. Its screws, nuts and handwheels are stock threaded rod, standard nuts and plywood. |
| External dependencies it reduces | Specialised vise hardware from a few makers abroad: everything here comes from an ordinary hardware shop. No machine tools: a saw, a drill with a drill guide, a chisel and a hacksaw. |

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Hold boards upright at a raised height for sawing and paring joints, and for planing end grain and edges; hold panels for marking out. Bolted to a bench top at its front edge. |
| Required performance | Holds work against 300 N down, 150 N along and 100 N across at a normal hand torque of 5 N m; the jaws stay parallel within 0.5 mm at that torque; every check in engineering/calculations/results.md at a utilisation of 1.0 or less. |
| Capacity and working envelope | Boards up to 500 mm wide (524 mm clear between the screws) and 75 mm thick (opening 0 to 100 mm); jaw top 113 mm above the bench top; vise 700 mm long, base 250 mm deep, reaching 248 mm in front of the bench edge at full opening; 9.2 kg. |
| Operating environment | Service class 1 or 2 (EN 1995-1-1): a sheltered workshop, which may be unheated; not outdoors. |
| Duty cycle | Daily hand-tool joinery; each grip lasts minutes. Not an anvil: chop and hammer on the bench, not on the vise. |
| Accuracy and tolerances | Chops 700 mm long within 1 mm; jaw faces flat and meeting along their length within 0.5 mm when closed; rod holes square to the jaw face within 1 degree and on centre within 1 mm; the rear jaw face flush with the bench's front edge within 1 mm. |
| Available materials and components | Planed C24 45 x 95 spruce, 18 mm birch plywood, threaded rod M16 class 4.8, standard nuts and washers, carriage bolts M10, structural screws 5 x 70 with an ETA, D3 PVA glue and epoxy, all from retail (materials/procurement.md). |
| Manufacturing constraints | Hand-held tools: saw, drill/driver with a drill guide, Forstner bits, chisel, hacksaw, two 24 mm spanners (materials/tools.csv). One person. |
| Maintenance requirements | Wax the screws; check the anchor nuts and the fixing bolts monthly in regular use; plane the jaw faces flat when they wear (operation/maintenance.md). |
| Safety requirements | 750 N down on the open front chop's front edge (the EN 527-2:2016, 4.3 force for a table edge) does not yield the screws, open the base joint, lift the vise or tip the bench; the companion bench is fixed or carries 60 kg (section The bench); screw ends covered by acorn nuts; pinch points stated in the operating guide. |
| Cost constraints | Lowest-cost retail parts that meet these requirements: 127.86 EUR for the priced lines with a new plywood sheet, 54.75 EUR with the companion bench's plywood offcut, plus 2 lines without a price (S5x70E, GLUE-D3). Estonia, retail, prices read 2026-12-10 and 2026-12-28. |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T7 in commissioning/acceptance-tests.md. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Hand torque on a handwheel, normal | 5 N m (assumption A2) | short-term |
| Hand torque on a handwheel, largest credible (two hands on the 150 mm wheel) | 20 N m (A2) | short-term |
| Working force on the held work: down / along / across | 300 N / 150 N / 100 N (A7) | short-term |
| Pull toward the user at the work top, 50 mm above the jaws | 100 N (A7) | short-term |
| Force down on the open front chop's front top edge (EN 527-2:2016, 4.3; test method EN 1730:2012, 7.2) | 750 N | short-term |
| Ballast on the companion bench's shelf | 60 kg | permanent |
| Safety factor on working forces and on the 750 N force for strength checks | 1.5 | |

Clamp force follows from torque by T = K F d with K = 0.20 (A1): 1.56 kN per screw at 5 N m and 6.25 kN at 20 N m. The strength checks on clamping use the 6.25 kN; holding and stiffness use the 1.56 kN.

## Form and size

The controlled dimensions are in `design/parameters.json`; the model (`design/model.json`) places every part and its checks C1 to C22 confirm the geometry. Frame: x along the vise from its centre, y out from the bench's front edge, z up from the bench top.

- **Base:** 18 mm birch plywood, 700 x 250, under the rear chop, its front edge flush with the bench's front edge.
- **Chops:** each two laminae of C24 45 x 95 x 700, glued face to face and screwed, giving 90 x 95 x 700. The rear chop is glued to the base and screwed to it from below with ten structural screws 5 x 70 in two rows of five (x = 0, ±150, ±300; 22.5 and 67.5 mm behind the jaw face). Its jaw face is flush with the base's front edge, so long work passes down in front of the bench.
- **Screws:** two lengths of M16 threaded rod, class 4.8, 340 mm long, at 540 mm centres and 65.5 mm above the bench top. Clear width between them 524 mm. Rear holes 18 mm (a close fit); front holes 20 mm, which let the front chop skew about 2.5 degrees each way for tapered work.
- **Rear anchor:** each rod is locked between two nuts tightened against a square washer DIN 436 (50 x 50 x 5). The washer sits in a housing 50 wide and 5 deep that runs the full height of the rear chop's back face; the inner nut sits in a counterbore 30 mm across and 16 deep below it. The locked stack cannot turn: the square washer bears on the housing's walls. Clamping force passes from the outer nut through the square washer into the housing floor.
- **Front:** a large washer (17 x 50 x 3) bears on the front chop. The handwheel is an octagon of 18 mm plywood, 150 across flats, with a nut set in a hexagonal recess with epoxy and standing 1 mm proud, so the nut, not the plywood, pushes the washer. An acorn nut on each rod end stops the wheel just past 100 mm of opening and covers the thread.
- **Fixing:** two carriage bolts M10 x 60 through the base and the bench top, 200 mm behind the bench's front edge and 300 mm either side of the centre, with a large washer and a wing nut under the top. On the companion bench the bolts pass behind its front rail (C12). The 60 mm bolt suits a top 14 to 28 mm thick (C21, C22).

The vise can be made for a different board width by changing `screw_centres` within the limits in the parameters file. The chop length, base length and bolt positions follow it (C20). Re-run `tools/model.py` and `engineering/calculations/calc.py` after any change; both must pass.

## Load path and checks

The calculations are in `engineering/calculations/results.md`; all pass, and the governing utilisation is 0.89 (S13, the handwheel recess).

- **Clamping (6.25 kN per screw):** rod tension S1 (0.14), washer bearing on the front chop S2 (0.73), square washer bearing on the housing floor S3 (0.67) and bending over the counterbore S4 (0.68), front chop bending S8 (0.71) and shear at its glue line S9 (0.59).
- **Turning:** the anchor nuts' friction holds 1.5 times the largest handwheel torque, S5 (0.76); their preload stays within the rod's resistance, S6 (0.41); the square washer bears on the housing walls, S7 (0.41); the handwheel recess drives its nut, S13 (0.89).
- **Holding:** friction at both jaws holds 1.5 times the largest working force at normal torque, S14 (0.24); the jaws bow 0.16 mm at normal torque, S10 (0.32 of the 0.5 mm limit).
- **750 N on the open front chop:** the screws bend as cantilevers from the rear jaw face, S11 (0.80); they bear in the rear chop's holes, S12 (0.41); the rear chop's joint to the base holds, S15 (0.81); the fixing bolts hold the vise down, S16 (0.79) and S17 (0.51); the bolts stop it sliding, S18 (0.04).

## The bench

The vise sits in front of the bench's front legs and raises the work, so it makes a bench tip forward more easily. The companion bench, AC-BP-WB revision B (43.7 kg), standing free and empty with the vise on it, tips forward at an 81 N pull at the work top. The vise must therefore be used on it only when the bench is either:

- **fixed** at its back legs to the floor or wall, with two fixings each holding 250 N or more of uplift (B3: 119 N each under 750 N on the front chop); or
- **ballasted** with 60 kg on its shelf, laid across the middle (three 20 kg bags of sand or gravel). B1 (0.75) and B2 (0.91) check the pull and the 750 N force, and B4 (0.69) the shelf under the ballast.

The companion bench's operating guide asks for a check before a vise is fitted. This section is that check. Any other bench is checked the same way: its weight times the distance from its centre of mass to its front legs' tipping edge, plus any ballast or fixing, must exceed the overturning moments in results.md. Its top must be 14 to 28 mm thick for the 60 mm bolts. Nothing under the top within 25 mm of the bolt line may block the washer and wing nut.

## Assumptions and limits

| ID | Assumption | Check |
|---|---|---|
| A1 | Nut factor K = 0.20 for zinc-plated threads, dry, in T = K F d. | T5 measures the bow, which follows the clamp force. |
| A2 | Hand torque 5 N m in normal use, 20 N m at most (two hands on a 150 mm wheel). | T3 applies the largest torque. |
| A3 | Two 24 mm spanners lock the anchor nuts to 40 N m (about 160 N on a 250 mm spanner). | T3. |
| A4 | Friction between steel nut faces and the square washer 0.15. | T3. |
| A5 | Friction between the jaws and the work 0.3 (bare planed spruce on timber). | T4. |
| A6 | Birch plywood compressive strength in the plane of the sheet 15 N/mm2 (characteristic), for the hex recess. | T3 (no movement of the nut in its recess). |
| A7 | Working forces: 300 N down, 150 N along and 100 N across the held work, and a 100 N pull at the work top. | Judgement for hand-tool joinery; T4 and T7 test them. |
| A8 | DIN 436 washers (steel, 100 HV) have a yield strength of 200 N/mm2 or more. | No test: the washer is a stock part; S4 is at 0.68. |
| A9 | Birch plywood bending strength 30 N/mm2 across the face grain (the weaker direction). | B4 is at 0.69. |
| A10 | Birch plywood under a bolt head or washer bears at least what C24 bears across the grain, 2.5 N/mm2 characteristic, without the factor 3.0 of EN 1995-1-1 8.5.2(2). A lower bound. | T6. |
| A11 | The structural screw's assessment gives f_ax,k of 11 N/mm2 or more and f_head,k of 10.5 N/mm2 or more at 350 kg/m3, and allows 5 mm screws 22.5 mm from the faces of a 90 mm glued member (EN 1995-1-1 Table 8.6: a2,CG = 4d = 20 mm, member thickness 12d = 60 mm). The plywood base is taken at 350 kg/m3. | Builder confirms against the chosen screw's assessment (procurement.md); T6. |

Limits: indoors only; boards up to 500 mm wide and 75 mm thick; not for hammering or chopping on the vise; not to be used on a bench that fails the check in The bench.

## Acceptance criteria

The vise is accepted when, on the first build:

1. its dimensions, jaw fit and position on the bench are within the tolerances above (T1);
2. both handwheels run the full opening by hand, the front chop skews for tapered work and the acorn nuts stop the wheels at or past 100 mm (T2);
3. the screws do not turn in the rear chop at the largest hand torque (T3);
4. a held board does not slip under 300 N down (T4);
5. the jaws, closed on a narrow strip at mid-length, show 0.5 mm or less at their ends (T5);
6. 750 N on the open front chop's front edge tips nothing, lifts nothing and leaves no set (T6); and
7. a 150 N pull at the work top does not tip the fixed or ballasted bench (T7).
