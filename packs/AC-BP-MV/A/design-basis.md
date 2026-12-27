# Design basis — Moxon vise, twin-screw, clamped to a bench top

AC-BP-MV revision A. Stage: basis. Format: ac-pack-draft/1. This pack is a development instruction: it is written so that a competent amateur with hand tools and a drill/driver can build, install, commission, operate and maintain the vise without further design work. Every dimension is in millimetres; forces in newtons; masses in kilograms. Upstream design: Joseph Moxon's twin-screw vise, *Mechanick Exercises*, 1677 [S6].

## Scope

This pack covers the design, construction, bench installation, commissioning, operating rules and maintenance of one small-workshop vise: a twin-screw (Moxon-pattern) wood vise, driven by two M20 threaded rods, built from European softwood or hardwood, assembled with hand tools and a drill/driver, and fixed to the front edge of a workbench of not less than 50 kg mass. The vise holds boards upright at a raised working height for sawing joints and planing end grain, and supports joinery work: sawing, chiselling and glue-up within the force limits below.

This pack leaves out, by design:

- The workbench itself. A bench of not less than 50 kg mass, fixed to the floor or braced, is a prerequisite, not a deliverable. The companion Applied Commons pack AC-BP-WB (timber workbench, screwed construction-timber frame) is the bench this vise is normally fitted to; its top is 1200 x 600 mm at 900 mm working height.
- Metallurgy of the purchased steel. Rods, nuts and washers are bought to standard ISO property classes; this pack specifies size, fit and finish, not alloy or heat treatment.
- Finishes other than a drying oil or shellac sealer.
- Machine production of parts. Hand tools and a drill/driver only; no jointer, planer, CNC or welder is required.
- A quick-release or holdfast mechanism. The Moxon pattern is screw-driven by definition; adding one changes the design class.

## Design selected and why

The selected design is an original Applied Commons Moxon-pattern twin-screw vise, dimensioned for a small workshop and re-expressed entirely in metric: two M20 threaded rods instead of the 3/4-10 UNC rod pair used by the commercial designs that document the pattern [S1][S2][S3].

Why this design, against the alternatives the pack's source record names:

- Twin-screw Moxon pattern vs. single-screw face vise. The twin-screw layout, work held between two parallel jaw faces, is the configuration Moxon specified in 1677 [S6] and the configuration every commercial reference in the source set uses [S1][S2][S3][S4]. It holds a board between parallel faces without bending the bench top the way a holdfast does, and it frees both hands.
- Two screws vs. one screw plus bench dog. Two screws let the front jaw travel and skew independently of the rear jaw, which is what squares the vise to tapered work. The front jaw's screw holes are elongated sideways so the jaw can pivot a few degrees; a single-screw design cannot do this.
- Timber jaws vs. all-steel. The commercial designs use hardwood jaws precisely because wood does not mar the work and is replaceable [S1][S3]; this pack keeps that property.
- M20 threaded rod vs. Tr 20 x 4 trapezoidal screw. Metric threaded rod (property class 8.8) with ISO nuts and washers is stocked at European hardware retailers; trapezoidal screws need matching nuts or bronze shoes that are not general retail. The clamp force derivation shows M20 rod at hand torque is sufficient for the stated duty.
- European stock only. C24 softwood to EN 338 [S9], or European hardwoods (beech, birch, oak, ash), with metric fasteners. No inch-system stock.

The design is original to Applied Commons in the sense used in ATTRIBUTION.md: it reproduces no commercial pack's drawing set, it re-dimensions the Moxon pattern for the stated workshop envelope and metric stock, and it adds the clamp force derivation, the geometry-check table, the bench-fixing rule and the acceptance tests that the commercial instructions do not carry.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Holding boards, panels and small assemblies for hand-tool joinery (sawing, chisel work, planing support, glue-ups clamped by the vise's own jaws) in a home or small professional wood workshop. Not a machining vise: no interrupted cuts, no power hacking, no mallet-struck work. |
| Required performance | Hold a board up to 300 mm wide and 15 to 50 mm thick against hand-tool forces (hand-saw strokes, chisel paring, light planing) without the work slipping at mid-jaw. Verified by the slip test in Acceptance criteria, test 4, not by assertion. |
| Capacity and working envelope | Jaw opening 0 to 100 mm between parallel faces; screw centres 360 mm apart; clear width between the screws 340 mm; jaw height 150 mm; jaws 500 mm long. Timber projection beyond the bench front edge is limited to 200 mm (rear carrier 50 + front carrier 50 + front jaw 50 = 150 mm actual, inside the limit); the hardware-inclusive projection (timber + screw tip) is evaluated at 250 mm, the screw tip sitting at 249 mm (Size and variants, overhang check). |
| Operating environment | Heated indoor workshop, 5 to 35 °C, relative humidity 20 to 80 % non-condensing. Not for outdoor use; timber jaws move with humidity (Assumptions and limits, A4). |
| Duty cycle | Intermittent hand-work duty: minutes at a time, not production cycles. No impact loading. |
| Accuracy and tolerances | Jaw faces parallel within 0.5 mm over the jaw height, measured closed on a straightedge with a feeler gauge at both ends and at mid-height (Acceptance criteria, test 1); screw axes parallel within 0.5 mm over the screw-centre distance; jaw faces square to the bench top within 0.5 mm over 200 mm. Achievable with hand tools and a drill guide (Design parameters, holes and fits). |
| Available materials and components | Jaws and carriers: beech or birch hardwood, or C24 softwood (a first build may use C24; expect to replace jaw faces sooner). Screws: M20 threaded rod, property class 8.8, ISO 4014 hex bolts or ISO 4017 fully threaded rod. Nuts: ISO 4032 M20, class 8. Washers: ISO 7089 M20, 50 mm outside diameter (large series; the standard 37 mm washer fails the bearing check at full torque — see Size and variants, bearing check). All from general hardware retail; sizes and estimated prices are given in the Cost constraints row, assumption A7. |
| Manufacturing constraints | Hand tools and a drill/driver: handsaw or crosscut saw, chisels, block plane, 21 mm, 22 mm and 24 mm brad-point or Forstner bits, files, clamp set. No jointer, planer, CNC or welder. Glue: PVA wood glue, EN 204 class D3 [S5], for gluing the jaw faces to the carriers only; no glued joint carries clamp load. |
| Maintenance requirements | Annual: check nut and anchor tightness, re-check jaw parallelism (Acceptance criteria, test 1), lightly plane or sand any swollen jaw face. Every 25 h of use or yearly: wipe the screws clean and apply light machine oil or wax; check jaw faces for bruising. Timber jaw faces are consumables: expect 10 or more years of hand-work duty before faces need replacement (operation/maintenance.md, a later-stage file). |
| Safety requirements | (1) The vise must be fixed to the bench before any clamping load is applied — an unfixed Moxon vise can tip under clamp load (Bench fixing, and Moxon's own rule [S6]). (2) Do not extend a tommy bar or fit a pipe for leverage: the hand torque in the derivation is already at the design bound; a cheater bar yields the screw or strips the nut. (3) Eye protection when drilling steel; dust mask when planing or sanding timber. (4) The safety-critical steps — drilling the screw holes square and parallel to the jaw faces, and the bench fixing — are named in Bench fixing and checked by Acceptance criteria tests 5 and 6. The competent person for these steps is a builder who can read a tape measure to 0.5 mm and use a square; no certification is required, but the steps are checked by test, not by trust. A square-drilled hole is what keeps the clamp load axial rather than bending the screw. |
| Cost constraints | Target under 120 EUR for hardware plus timber at 2026 general-hardware retail, all lines estimates under assumption A7 (no supplier was queried): two M20 class 8.8 screws about 16-24 EUR; four ISO 4032 M20 nuts about 4 EUR; four ISO 7089 M20 washers about 2 EUR; two 10 x 100 mm coach screws about 2 EUR; timber for two 500 x 150 x 50 mm carriers and two jaw faces about 25-40 EUR (C24 at the low end, beech at the high end); PVA D3 glue and finish about 10 EUR. Total about 60-82 EUR, inside the 120 EUR target. The pack total is not carried in a price file at this stage; a priced procurement list is a later-stage deliverable. |
| Acceptance criteria | The eight tests in Acceptance criteria. The vise passes only if all eight pass; a test not done is not done. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Clamp force at the jaw faces, both screws at the stated hand torque | 4500 N design figure (2250 N per screw, from the clamp force derivation) | continuous during clamping |
| Hand-saw stroke force along the joint | 200 N | short-term |
| Chisel or paring force at the jaw face | 300 N | short-term |
| Light planing or pushing work at the jaw | 150 N | short-term |
| Safety factor, slip resistance vs. holding-test load | 1.5 | |

The slip test load is worked out in Acceptance criteria, test 4: the largest working force, 300 N, times the safety factor 1.5, gives 450 N; using correct gravity conversion (9.81 N/kg), 450 / 9.81 = 45.9 kg. A 46 kg hanging load is used in test 4 (rounded up to the next whole kilogram).

## Clamp force derivation

The clamp force is derived from hand torque, not asserted. The relation is the standard torque-tension form:

T = K · F · d

where T is the torque applied at the screw (N·m), K is the nut factor (dimensionless), F is the clamp force produced by one screw (N), and d is the nominal screw diameter (m).

Inputs, each marked:

- T = 9 N·m: a firm adult pull of 60 N on a 150 mm tommy bar or wrench. Assumption A2; check with a torque wrench at the user's grip (Acceptance criteria, test 7).
- K = 0.20: a textbook nut factor for lightly oiled steel-on-steel. Assumption A1; no source in this pack's source set publishes it. Check by the slip test (Acceptance criteria, test 4) and the torque check (test 7).
- d = 0.020 m: the M20 nominal diameter.

Solving for one screw:

F = T / (K · d) = 9 / (0.20 × 0.020) = 2250 N per screw.

Two screws, so the total clamp force at the jaw faces is:

F_total = 2 × 2250 = 4500 N.

Bound check against the published hand-clamp force band [S7]: commercial clamp forces run 370 to 1350 lbf (1.6 to 6.0 kN) **per screw**. The derived per-screw figure, 2250 N = 506 lbf, sits inside that band, so the design target is consistent with what a single hand-clamped joint actually achieves; it is not an invention. (The 4500 N figure is the two-screw total and is not the quantity the per-screw band bounds.)

This figure is an estimate until the slip test is performed. Until then, do not rely on it for pressure-critical glue-ups beyond the open-assembly times the adhesive maker publishes. Glue pressure guidance for the joint itself (pressure promotes wetting of the glue line; a starved joint is weak) is carried in `design/parameters.json` from the USDA Wood Handbook [S5].

## Size and variants

Coordinate frame: x across the jaw length, y up from the bench top, z out from the bench front edge. Origin at the centre of the bench front edge, on the top surface. All dimensions from `design/parameters.json`.

Controlled dimensions: screw centres at x = −180 mm and x = +180 mm (360 mm apart, 70 mm in from each jaw end); screw axis at y = +75 mm above the bench top, in the rear carrier plane; jaw height 150 mm (y = 0 to 150); jaw length 500 mm (x = −250 to +250); maximum opening 100 mm; screw length 250 mm each (M20 stock cut length, see arithmetic below); rear carrier 500 x 150 x 50 mm; front carrier 500 x 150 x 50 mm; screw diameter 20 mm.

The arithmetic behind the controlled dimensions:

- Screw centres: 360 = jaw length 500 − 2 × 70 end margin, so each screw sits 70 mm in from a jaw end.
- Clear width between the screws: 360 − 20 = 340 mm, so a 300 mm board passes down between the screws and bears on the jaw faces.
- Jaw length: 360 + 2 × 70 = 500 mm: each screw has 70 mm of timber outside its hole, against the 1.5 × screw diameter = 30 mm lower bound (A5).
- Screw length: rear carrier 50 + maximum opening 100 + front carrier 50 + washer and nut bearing 3 + nut height 16 + protrusion past nut 30 = 249 mm working length. The pack's calculations stage (model.json, calc.py) sets the stock cut at 250 mm: 249 <= 250. This supersedes the previous basis figure of 530 mm and the two-rod coupler scheme; the working length is worked from the actual stack, not from an unexplained margin.
- Maximum opening 100 mm: the front carrier face travels from touching the rear carrier (0) to 100 mm away; the nut then sits at least 20 mm from the end of travel.

Consistency checks, all with the arithmetic shown:

| Check | Arithmetic | Result |
|---|---|---|
| Clear width greater than the widest board | 360 − 20 = 340 > 300 | pass |
| Screw length covers the actual stack | 50 + 100 + 50 + 3 + 16 + 30 = 249 <= 250 mm stock | pass (model.json C3, calc.py) |
| Each hole larger than the rod that passes through it | front-carrier clearance holes 22 > 20; front-jaw skew slots 24 wide > 20; rear-carrier anchor holes 21 > 20 (see Design parameters, holes and fits) | pass |
| End distance, screw centre to jaw end | 70 > 1.5 × 20 = 30 | pass |
| Bearing stress of washer on timber (per screw) | Each screw carries 2250 N. Washer annulus, ISO 7089 M20 large series 50 mm OD over a 21 mm bore: π/4 × (50² − 21²) = 1617 mm². Stress = 2250 / 1617 = 1.39 N/mm² ≤ 1.54 N/mm² (C24 design value for compression perpendicular to grain: EN 338:2016 characteristic fc,90,k = 2.5 N/mm², design value 1.54 N/mm² per the pack's calculations stage) | pass with the 50 mm washer. **The standard ISO 7089 M20 37 mm washer (annulus π/4 × (37² − 21²) = 729 mm²) gives 2250 / 729 = 3.09 N/mm² > 1.54 and FAILS at full torque**; the 50 mm large-series washer is therefore a required part, not an option |
| Screw tension stress, worst case at the derivation figure | 2250 N / (π/4 × 20² mm²) = 2250 / 314 = 7.2 N/mm² ≪ 8.8-class yield 640 N/mm² | pass |
| Overhang past the bench edge and what limits it | rear carrier back face sits against the bench front edge; the vise timber projects rear carrier 50 + front carrier 50 + front jaw 50 = 150 mm beyond the bench front edge at zero opening, inside the **200 mm timber-projection** limit (model.json C9, timber only, pass). The **hardware-inclusive** projection (timber + screw tip) is evaluated at **250 mm**; the screw tip sits at 249 mm, so it is inside the evaluated limit (model.json C10). calc.py must read both limits from `design/parameters.json` rather than hardcoding 250; test 6 checks tipping by load at the hardware-inclusive limit | pass at the settled limits |

Controlled dimensions that may vary within the stated limits: none in this revision. The screw-centre distance, jaw height and opening are fixed by the duty and the stock; a larger variant is a change to the design and needs its own checks.

## Structure

The vise is a rear carrier bolted to the bench front edge, a front carrier carried on two screws, and the jaw faces on the carriers.

- Rear jaw (rear carrier): 500 x 150 x 50 mm, its back face flat against the bench front edge, bolted to it. It is fixed to the bench; it never moves. Its front face is the fixed jaw face. Two M20 screws are anchored in it, one at each screw position, so the screws are held in the rear jaw, not in the front jaw. Each screw is anchored by a hex nut let into a recess in the carrier's back face (the nut bears on the bench when the carrier is fitted), or by a head formed on the rod.
- Front jaw (front carrier): 500 x 150 x 50 mm, carrying the working jaw face. It slides on the two screws and can skew a few degrees because its screw holes are elongated sideways. Its rear face is the moving jaw face.
- Two screws: M20, one near each end of the carriers, 360 mm apart. Each screw is anchored in the rear carrier; each screw passes through a clearance hole in the front carrier; an ISO nut with an ISO washer (or a tommy-bar handle) outside the front carrier presses the front carrier onto the work. Turning the nut draws the front carrier towards the rear carrier; the work is held between the rear carrier face and the front carrier face. This is the configuration Moxon specified in 1677 [S6] and the configuration the commercial instructions use [S1][S3].
- Two nuts with washers: ISO 4032 M20 nuts with ISO 7089 M20 large-series washers (50 mm outside diameter), one per screw, outside the front carrier. The washer spreads the nut's bearing over the timber; a 50 mm washer bears on a 50 mm deep carrier with no overhang. The standard 37 mm washer is not used: at full torque it puts 3.09 N/mm² on the timber against a 1.54 N/mm² design value and fails (Size and variants, bearing check).
- Bench fixing: two 10 x 100 mm coach screws through the rear carrier into the bench front edge or apron (Bench fixing below).

There are no rails or clamping ledges in this design. If a builder adds a bench-clamping ledge, it is a modification: state what it is fixed to and what load it carries, and re-run the checks in Size and variants.

Load path: clamp force runs screw → nut → washer → front carrier → work → rear carrier → bench fixing → bench. Working forces on the held work run into the jaws and the same path. The screws carry tension only; the carriers and the bench fixing carry the reaction.

## Environment and materials

- Service environment: heated indoor workshop, 5 to 35 °C, 20 to 80 % relative humidity non-condensing. Outdoor use is outside the basis; timber jaws move with humidity and the steel screws rust.
- Timber: beech or birch hardwood (flat-sawn, kiln dried, moisture content 8 to 12 %), or C24 softwood to EN 338 [S9]. European species only.
- Steel: M20 threaded rod or hex bolts, property class 8.8; ISO 4032 M20 nuts class 8; ISO 7089 M20 washers, 50 mm outside diameter (large series). Zinc-plated or plain; no grade is harder than 8 next to the timber.
- Coach screws: 10 x 100 mm, galvanised, for the bench fixing only.
- Glue: PVA wood glue, EN 204 class D3 [S5], for laminating the jaw faces to the carriers. Glued joints carry no clamp load; the jaw faces are also screwed.
- Finish: drying oil or shellac, sealed on all six faces of every timber part before first use.

## Assumptions and limits

- A1 — K = 0.20 in the clamp force derivation is a textbook nut factor for lightly oiled steel-on-steel; no source in this pack's source set publishes it. It is marked as an assumption, not a fact. Raise confidence by measuring: the slip test (Acceptance criteria, test 4) proves holding capacity, and a torque wrench reading at the user's grip (test 7) checks the torque side.
- A2 — Hand torque of 9 N·m (a firm adult pull of 60 N on a 150 mm tommy bar or wrench on the hex nut) is representative. Check: torque wrench at the user's grip.
- A3 — The 340 mm clear width is enough for a 300 mm board to pass between the screws without touching them. Check: test 2 with a 300 mm offcut.
- A4 — Timber jaw movement within 20 to 80 % humidity stays inside the 0.5 mm parallelism tolerance. Check: annual parallelism test (Acceptance criteria, test 1) across seasons.
- A5 — 70 mm of timber outside each screw hole is enough end distance; the check in Size and variants uses 1.5 × screw diameter as the lower bound, a design rule, not a sourced value. The 200 mm timber-projection overhang limit and the 250 mm hardware-inclusive evaluation limit are design assumptions in this territory, checked by test 6. They are settled limits, not the previous draft's single ambiguous 200 mm figure: the timber limit governs the wood, the hardware-inclusive limit governs the screw tip.
- A6 — Friction between a dry jaw face and dry softwood or hardwood work is at least 0.3. This is a working assumption for the slip arithmetic; the slip test is the real check. If the test fails at 46 kg, the fix is a cleaner or sandpaper-faced jaw, not a higher torque.
- A7 — Cost figures are 2026 general-hardware retail estimates; no supplier quote was obtained. Check: current supplier prices at build time.
- A8 — M20 class 8.8 rod is stocked as 250 mm or 1000 mm lengths; a 250 mm screw is a standard stock cut, or the end of a 1000 mm rod. Check: stock at build time.

Limits of use:

- Not for machining, power-tool cutting, or impact loads.
- Not for work thicker than 100 mm or wider than 300 mm.
- Not outdoors, and not in unheated spaces.
- Do not modify the screws: no shortening, re-threading, welding, or a pipe over the tommy bar. The derivation and the tests assume the supplied M20 class 8.8 screw.

## Bench fixing

Moxon's own instruction is the governing rule: "The Vice must be set up very firmly that it shake not, and stand upright with its Chaps, parallel or range with your Work-bench" [S6]. The pack operationalises it as follows.

1. The rear carrier's back face sits flat against the bench front edge, at the front of the top, over solid bench edge or apron — never over a hollow or mitred corner.
2. Two 10 x 100 mm coach screws, one through each end of the rear carrier, driven into the bench front edge or apron. Pilot holes 6 mm in the carrier (so the shank, not the thread, is drawn up) and 7 mm in the bench timber. The screws carry the tipping reaction of the clamp force; they are the safety-critical step, checked by Acceptance criteria tests 5 and 6.
3. With the vise clamped, no detectable rocking at the jaw faces by hand (test 5); at the 250 mm hardware-inclusive projection limit, a 46 kg static load on the jaw faces produces no visible bench rocking or vise tipping (test 6).
4. Removal for bench storage: undo the two coach screws. Do not clamp to the bench with F-clamps alone as the permanent fixing; the removable option is for commissioning checks only.

The overhang limits come from the geometry and are settled as two distinct limits. The **timber projection** (rear carrier 50 + front carrier 50 + front jaw 50 = 150 mm at maximum opening) is capped at **200 mm**; the actual 150 mm is inside it (model.json C9, timber only). The **hardware-inclusive projection** (timber + screw tip) is evaluated at **250 mm**; the screw tip sits at 249 mm, inside it (model.json C10). Beyond these limits the clamp moment can rock the bench; test 6 checks it by load at the hardware-inclusive limit. These limits are design assumptions (A5), not sourced figures, and calc.py reads them from `design/parameters.json` rather than hardcoding a value.

## Acceptance criteria

All eight tests must pass. A test not done is not done. The builder records the date, the reading and the pass or fail for each test in the commissioning log kept with the vise.

1. Geometry check. Jaw faces parallel within 0.5 mm over the 150 mm jaw height: close the jaws on a straightedge and feeler-gauge at both ends and at mid-height. Screw axes parallel within 0.5 mm over the 360 mm centre distance: measure the gap between screw and hole at both ends of each carrier with a feeler gauge.
2. Capacity check. A 300 x 50 mm offcut passes down between the screws and is held firmly at mid-jaw without rocking at the stated hand torque; a 15 mm board is held at the jaw ends without twisting.
3. Parallelism under load. With a 25 mm board clamped at mid-jaw, the feeler gap at both jaw ends is within 0.5 mm of the gap at mid-jaw: the jaws do not splay under load.
4. Slip (holding) test. Clamp a 25 mm board at mid-jaw at the stated hand torque. Hang a 46 kg weight (46 × 9.81 = 451 N) from the board's outer end, pulling the board straight out of the jaws. The board must not slip. Arithmetic behind the load: the vise must resist a 300 N chisel or saw force with a safety factor of 1.5, so 300 × 1.5 = 450 N; 450 / 9.81 = 45.9 kg, rounded up to the next whole kilogram, 46 kg. Friction arithmetic: the board is gripped on two faces, and with a friction coefficient of at least 0.3 (assumption A6) the resisting force is 2 × 0.3 × 4500 = 2700 N, against the 451 N test load: pass with a margin of 6.0. Even the conservative single-face figure, 0.3 × 4500 = 1350 N, exceeds the test load with a margin of 3.0. If the test fails, clean or lightly sand the jaw faces and re-test (A6); do not increase torque beyond the stated hand torque.
5. Fixing check. With the coach screws fitted, no detectable rocking at the jaw faces by hand, and the rear carrier flat against the bench edge with no gap greater than 0.5 mm at a 0.5 mm feeler.
6. Overhang check. At the 250 mm hardware-inclusive projection limit (timber + screw tip), a 46 kg static load applied at the jaw faces produces no visible bench-top rocking and no vise tipping.
7. Torque check (optional instrumented check). If a torque wrench is available, confirm the hand torque used is 9 N·m ± 2 at the tommy bar; record it. This checks the input to the derivation, not the clamp force; the clamp force is proven by test 4.
8. Finish check. All screw ends de-burred and capped or recessed; no sharp edges on timber faces; finish sealed on all six faces of each timber part before first use.

A vise that passes tests 1 to 8 is accepted for the duty in Requirements.

## Design parameters

Every governing parameter is carried in `design/parameters.json`, each as `{"value", "unit", "source"}`. The source is the standard, the file, or the pack calculation that produces the number. Parameters marked `assumption` carry an A-number from Assumptions and limits and are to be checked, not trusted.
