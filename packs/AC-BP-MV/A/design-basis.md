# Design basis — Moxon vise, twin-screw, fixed below the bench top

AC-BP-MV revision A. Stage: basis. Format: ac-pack-draft/1. This pack is a development instruction: it is written so that a competent amateur with hand tools and a drill/driver can build, install, commission, operate and maintain the vise without further design work. Every dimension is in millimetres; forces in newtons; masses in kilograms. Upstream design: Joseph Moxon's twin-screw vise, *Mechanick Exercises*, 1677 [S6].

Revision A corrects the review findings issued against the previous draft: the bench-fixing datum is settled (carriers hang below the bench top), the screw anchorage has a valid bearing load path, the parts enumeration matches the model and parts list, the overhang arithmetic is restated from the actual carrier geometry, the washer and screw-rod standards are corrected to procurable specifications, the skew slots are fully dimensioned, the holding/tipping test loading is reconciled with the tipping arithmetic, the stress areas are recomputed on the actual openings, the bearing design value is cited to its real source, the tooling envelope is completed, and the acceptance rule no longer contradicts itself. Each correction is marked where it lands.

## Scope

This pack covers the design, construction, bench installation, commissioning, operating rules and maintenance of one small-workshop vise: a twin-screw (Moxon-pattern) wood vise, driven by two M20 threaded rods, built from European softwood or hardwood, assembled with hand tools and a drill/driver, and fixed to the front rail of a workbench of not less than 50 kg mass. The vise holds boards upright at a raised working height for sawing joints and planing end grain, and supports joinery work: sawing, chiselling and glue-up within the force limits below.

This pack leaves out, by design:

- The workbench itself. A bench of not less than 50 kg mass, fixed to the floor or braced, is a prerequisite, not a deliverable. The companion Applied Commons pack AC-BP-WB (timber workbench, screwed construction-timber frame) is the bench this vise is normally fitted to; its top is 1200 x 600 mm at 900 mm working height and its front rail is solid timber 95 mm deep.
- Metallurgy of the purchased steel. Rods, nuts and washers are bought to standard ISO/DIN property classes; this pack specifies size, fit and finish, not alloy or heat treatment.
- Finishes other than a drying oil or shellac sealer.
- Machine production of parts. Hand tools and a drill/driver only; no jointer, planer, CNC or welder is required.
- A quick-release or holdfast mechanism. The Moxon pattern is screw-driven by definition; adding one changes the design class.

## Design selected and why

The selected design is an original Applied Commons Moxon-pattern twin-screw vise, dimensioned for a small workshop and re-expressed entirely in metric: two M20 threaded rods to DIN 976-1 instead of the 3/4-10 UNC rod pair used by the commercial designs that document the pattern [S1][S2][S3].

Why this design, against the alternatives the pack's source record names:

- Twin-screw Moxon pattern vs. single-screw face vise. The twin-screw layout, work held between two parallel jaw faces, is the configuration Moxon specified in 1677 [S6] and the configuration every commercial reference in the source set uses [S1][S2][S3][S4]. It holds a board between parallel faces without bending the bench top the way a holdfast does, and it frees both hands.
- Two screws vs. one screw plus bench dog. Two screws let the front jaw travel and skew independently of the rear jaw, which is what squares the vise to tapered work. The front jaw's screw holes are elongated sideways (Design parameters, holes and fits, gives the full slot definition); a single-screw design cannot do this.
- Timber jaws vs. all-steel. The commercial designs use hardwood jaws precisely because wood does not mar the work and is replaceable [S1][S3]; this pack keeps that property. The carriers themselves are the jaws: each 500 x 150 x 50 mm carrier's inner face is the working jaw face. There are no separate jaw-face parts (see Structure).
- M20 threaded rod vs. Tr 20 x 4 trapezoidal screw. Metric threaded rod (property class 8.8 to ISO 898-1 [S11]) with ISO nuts and washers is stocked at European hardware retailers; trapezoidal screws need matching nuts or bronze shoes that are not general retail. The clamp force derivation shows M20 rod at hand torque is sufficient for the stated duty.
- European stock only. C24 softwood to EN 338 [S9], or European hardwoods (beech, birch, oak, ash), with metric fasteners. No inch-system stock.

The design is original to Applied Commons in the sense used in ATTRIBUTION.md: it reproduces no commercial pack's drawing set, it re-dimensions the Moxon pattern for the stated workshop envelope and metric stock, and it adds the clamp force derivation, the geometry-check table, the bench-fixing rule and the acceptance tests that the commercial instructions do not carry.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | Holding boards, panels and small assemblies for hand-tool joinery (sawing, chisel work, planing support, glue-ups clamped by the vise's own jaws) in a home or small professional wood workshop. Not a machining vise: no interrupted cuts, no power hacking, no mallet-struck work. |
| Required performance | Hold a board up to 300 mm wide and 15 to 50 mm thick against hand-tool forces (hand-saw strokes, chisel paring, light planing) without the work slipping at mid-jaw. Verified by the slip test in Acceptance criteria, test 4, not by assertion. |
| Capacity and working envelope | Jaw opening 0 to 100 mm between parallel faces; screw centres 360 mm apart; clear width between the screws 340 mm; jaw height 150 mm; jaws 500 mm long. Timber projection beyond the bench front face is 100 mm closed and 200 mm at maximum opening (rear carrier 50 + opening 100 + front carrier 50), inside the 200 mm timber-projection limit; the hardware-inclusive projection (timber + screw tip) is evaluated at 250 mm, the screw tip sitting at 249 mm (250 mm if the full stock cut is used) (Size and variants, overhang check). |
| Operating environment | Heated indoor workshop, 5 to 35 °C, relative humidity 20 to 80 % non-condensing. Not for outdoor use; timber jaws move with humidity (Assumptions and limits, A4). |
| Duty cycle | Intermittent hand-work duty: minutes at a time, not production cycles. No impact loading. |
| Accuracy and tolerances | Jaw faces parallel within 0.5 mm over the jaw height, measured closed on a straightedge with a feeler gauge at both ends and at mid-height (Acceptance criteria, test 1); screw axes parallel within 0.5 mm over the screw-centre distance; jaw faces square to the bench top within 0.5 mm over 200 mm. Achievable with hand tools and a drill guide (Design parameters, holes and fits). |
| Available materials and components | Jaws and carriers: beech or birch hardwood, or C24 softwood (a first build may use C24; expect to replace carriers sooner). Screws: M20 coarse threaded rod to DIN 976-1, property class 8.8 to ISO 898-1 [S11] — a threaded-rod standard, not the ISO 4014/4017 bolt standards the previous draft mis-cited. Nuts: ISO 4032 M20, class 8. Washers: ISO 7093-1 M20 large series, 50 mm outside diameter, 21 mm bore, 3 mm thick — the standard the 37 mm washer does NOT meet: the standard ISO 7089 M20 normal-series 37 mm washer fails the bearing check at full torque (Size and variants, bearing check); ISO 7089 M20 is the normal series, and the 50 mm large-series washer is ISO 7093-1. Four washers total: two handle washers outside the front carrier and two anchor washers inside the rear-carrier recesses. All from general hardware retail; sizes and estimated prices are given in the Cost constraints row, assumption A7. |
| Manufacturing constraints | Hand tools and a drill/driver: handsaw or crosscut saw, chisels, block plane, 6 mm, 7 mm, 21 mm, 22 mm and 24 mm brad-point or Forstner bits (the 6 mm and 7 mm are the coach-screw pilot bits for Bench fixing), a countersink or chamfer tool, hex keys for the M20 nuts, files, clamp set. No jointer, planer, CNC or welder. No glue is used in the vise construction: the carriers are solid timber (see Structure). PVA D3 guidance [S5] applies to the user's own glue-ups, not to this build. |
| Maintenance requirements | Annual: check nut and anchor tightness, re-check jaw parallelism (Acceptance criteria, test 1), lightly plane or sand any swollen jaw face. Every 25 h of use or yearly: wipe the screws clean and apply light machine oil or wax; check jaw faces for bruising. Timber jaw faces are consumables: expect 10 or more years of hand-work duty before faces need replacement (operation/maintenance.md, a later-stage file). |
| Safety requirements | (1) The vise must be fixed to the bench before any clamping load is applied — an unfixed Moxon vise can tip under clamp load (Bench fixing, and Moxon's own rule [S6]). (2) Do not extend a tommy bar or fit a pipe for leverage: the hand torque in the derivation is already at the design bound; a cheater bar yields the screw or strips the nut. (3) Eye protection when drilling steel; dust mask when planing or sanding timber. (4) The safety-critical steps — drilling the screw holes square and parallel to the jaw faces, and the bench fixing — are named in Bench fixing and checked by Acceptance criteria tests 5 and 6. The competent person for these steps is a builder who can read a tape measure to 0.5 mm and use a square; no certification is required, but the steps are checked by test, not by trust. A square-drilled hole is what keeps the clamp load axial rather than bending the screw. |
| Cost constraints | Target under 120 EUR for hardware plus timber at 2026 general-hardware retail, all lines estimates under assumption A7 (no supplier was queried): two M20 class 8.8 screws about 16-24 EUR; four ISO 4032 M20 nuts about 4 EUR; four ISO 7093-1 M20 washers about 2 EUR; two 10 x 100 mm coach screws about 2 EUR; timber for two 500 x 150 x 50 mm carriers about 20-32 EUR (C24 at the low end, beech at the high end); finish about 5 EUR. Total about 49-69 EUR, inside the 120 EUR target. The pack total is not carried in a price file at this stage; a priced procurement list is a later-stage deliverable. |
| Acceptance criteria | The eight tests in Acceptance criteria. Tests 1-6 and 8 are mandatory for every vise; test 7 is conditional (a torque wrench is not general equipment) and carries a recorded alternative when no wrench is available. A test not done is not done. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Clamp force at the jaw faces, both screws at the stated hand torque | 4500 N design figure (2250 N per screw, from the clamp force derivation) | continuous during clamping |
| Hand-saw stroke force along the joint | 200 N | short-term |
| Chisel or paring force at the jaw face | 300 N | short-term |
| Light planing or pushing work at the jaw | 150 N | short-term |
| Safety factor, slip resistance vs. holding-test load | 1.5 | |

The slip test load is worked out in Acceptance criteria, test 4: the largest working force, 300 N, times the safety factor 1.5, gives 450 N; using correct gravity conversion (9.81 N/kg), 450 / 9.81 = 45.9 kg. A 46 kg load (46 x 9.81 = 451 N) is used in test 4 (rounded up to the next whole kilogram), applied as a horizontal pullout pull as stated there.

## Clamp force derivation

The clamp force is derived from hand torque, not asserted. The relation is the standard torque-tension form:

T = K · F · d

where T is the torque applied at the screw (N·m), K is the nut factor (dimensionless), F is the clamp force produced by one screw (N), and d is the nominal screw diameter (m).

Inputs, each marked:

- T = 9 N·m: a firm adult pull of 60 N on a 150 mm tommy bar or wrench. Assumption A2; check with a torque wrench at the user's grip (Acceptance criteria, test 7, conditional).
- K = 0.20: a textbook nut factor for lightly oiled steel-on-steel. Assumption A1; no source in this pack's source set publishes it. Check by the slip test (Acceptance criteria, test 4) and the torque check (test 7).
- d = 0.020 m: the M20 nominal diameter.

Solving for one screw:

F = T / (K · d) = 9 / (0.20 x 0.020) = 2250 N per screw.

Two screws, so the total clamp force at the jaw faces is:

F_total = 2 x 2250 = 4500 N.

Bound check against the published hand-clamp force band [S7]: commercial clamp forces run 370 to 1350 lbf (1.6 to 6.0 kN) **per screw**. The derived per-screw figure, 2250 N = 506 lbf, sits inside that band, so the design target is consistent with what a single hand-clamped joint actually achieves; it is not an invention. (The 4500 N figure is the two-screw total and is not the quantity the per-screw band bounds. The band is a general published hand-clamp band; no vise-specific measured clamp-force data exists in this source set.)

This figure is an estimate until the slip test is performed. Until then, do not rely on it for pressure-critical glue-ups beyond the open-assembly times the adhesive maker publishes. Glue pressure guidance for the joint itself (pressure promotes wetting of the glue line; a starved joint is weak) is qualitative context from the USDA Wood Handbook [S5] and applies to the user's glue-ups, not to vise construction.

## Size and variants

Coordinate frame (one frame, carried by every file in the pack): x across the jaw length, y up from the bench top surface, z out from the bench front face. Origin at the centre of the bench front face, at the top surface level. The rear carrier's back face is at z = 0. All dimensions from `design/parameters.json`.

Placement (settled in revision A — the previous draft's placement and fixing datums were mutually incompatible): the carriers hang BELOW the bench top. Jaw height 150 mm occupies y = -150 to 0, so the jaw tops are flush with the bench top surface and the screw axis sits at y = -75 mm, 75 mm below the top. This is what makes horizontal coach-screw fixings into the bench front rail physically possible: at the previous draft's sits-on-top placement (jaws y = 0 to 150, screw axis y = +75) there is no bench edge or front rail at that height for horizontal screws to enter. The drafted model (model.json: carriers at y = -150 to 0, screw axis y = -75) is the placement adopted here, and every datum below and in Bench fixing is stated on it.

Controlled dimensions: screw centres at x = -180 mm and x = +180 mm (360 mm apart, 70 mm in from each jaw end); screw axis at y = -75 mm; jaw height 150 mm (y = -150 to 0); jaw length 500 mm (x = -250 to +250); maximum opening 100 mm (front carrier face travels from touching the rear carrier, z = 50, to z = 150); working screw length 249 mm each (M20 stock cut 250 mm); rear carrier 500 x 150 x 50 mm (z = 0 to 50); front carrier 500 x 150 x 50 mm (z = 150 to 200 at maximum opening); screw diameter 20 mm.

The arithmetic behind the controlled dimensions:

- Screw centres: 360 = jaw length 500 - 2 x 70 end margin, so each screw sits 70 mm in from a jaw end.
- Clear width between the screws: 360 - 20 = 340 mm, so a 300 mm board passes down between the screws and bears on the jaw faces.
- Jaw length: 360 + 2 x 70 = 500 mm: each screw has 70 mm of timber outside its hole, against the 1.5 x screw diameter = 30 mm lower bound (A5).
- Screw length: rear carrier 50 + maximum opening 100 + front carrier 50 + handle washer 3 + nut height 16 + protrusion past nut 30 = 249 mm working length. The pack's calculations stage (model.json, calc.py) sets the stock cut at 250 mm: 249 <= 250. This supersedes the previous basis figure of 530 mm and the two-rod coupler scheme; the working length is worked from the actual stack, not from an unexplained margin.
- Maximum opening 100 mm: the front carrier face travels from touching the rear carrier (0) to 100 mm away; the nut then sits at least 20 mm from the end of travel.

Consistency checks, all with the arithmetic shown:

| Check | Arithmetic | Result |
|---|---|---|
| Clear width greater than the widest board | 360 - 20 = 340 > 300 | pass |
| Screw length covers the actual stack | 50 + 100 + 50 + 3 + 16 + 30 = 249 <= 250 mm stock | pass (model.json C3, calc.py) |
| Each hole larger than the rod that passes through it | front-carrier clearance holes 22 > 20; front-jaw skew slots 24 wide > 20; rear-carrier anchor holes 22 > 20 (all holes in this pack use the same 22 mm reference diameter — see Design parameters, holes and fits) | pass |
| End distance, screw centre to jaw end | 70 > 1.5 x 20 = 30 | pass |
| Bearing stress of washer on timber (per screw) | Each screw carries 2250 N. Washer annulus, ISO 7093-1 M20 large series 50 mm OD over the ACTUAL 22 mm timber opening: pi/4 x (50^2 - 22^2) = 1583 mm^2. Stress = 2250 / 1583 = 1.42 N/mm^2 <= 1.54 N/mm^2 (C24 design value for compression perpendicular to grain: EN 338:2016 characteristic fc,90,k = 2.5 N/mm^2 [S9], design value derived as k_mod x fc,90,k / gamma_M = 0.8 x 2.5 / 1.3 = 1.54 N/mm^2 per the pack's calculations stage) | pass with the 50 mm washer. **The standard ISO 7089 M20 normal-series 37 mm washer (annulus pi/4 x (37^2 - 22^2) = 695 mm^2 on the actual 22 mm opening) gives 2250 / 695 = 3.24 N/mm^2 > 1.54 and FAILS at full torque**; the 50 mm ISO 7093-1 large-series washer is therefore a required part, not an option |
| Screw tension stress, worst case at the derivation figure | 2250 N / 245 mm^2 (ISO M20 coarse tensile stress area, not the gross 314 mm^2) = 9.2 N/mm^2 << 8.8-class yield 640 N/mm^2 [S11] | pass |
| Overhang past the bench front face and what limits it | rear carrier back face sits against the bench front face; the vise TIMBER projects 50 mm closed (rear carrier only) and 50 + 100 + 50 = 200 mm at maximum opening, inside the **200 mm timber-projection** limit (model.json C9, timber only, at the limit, pass). The **hardware-inclusive** projection (timber + screw tip) is evaluated at **250 mm**; the screw tip sits at 249 mm (250 mm if the full stock cut is used untrimmed), so it is inside the evaluated limit (model.json C10). calc.py must read both limits from `design/parameters.json` (overhang_limit_timber = 200, overhang_evaluated_hardware_inclusive = 250) rather than hardcoding 250; test 6 checks tipping by load at the hardware-inclusive limit | pass at the settled limits |

The screw anchorage bearing check (settled in revision A): each screw's anchor nut and 50 mm washer sit inside a circular recess in the rear carrier's BACK face — recess diameter 51 mm, depth 19 mm (nut height 16 + washer 3) — and the washer bears on the recess BOTTOM (carrier timber), not on the bench. Bearing annulus pi/4 x (50^2 - 22^2) = 1583 mm^2 at the recess bottom, giving 1.42 N/mm^2 <= 1.54 N/mm^2 (same C24 fc,90 design value; grain runs along the 500 mm carrier length, so the load is perpendicular to grain). The previous draft's claim that a nut recessed flush in the back face bears on the bench had no valid load path — screw tension pulls the nut INTO the carrier, away from any flush bench contact — and is removed, as is the undefined "head formed on the rod" alternative that conflicts with the hand-tool/no-welder envelope.

Controlled dimensions that may vary within the stated limits: none in this revision. The screw-centre distance, jaw height and opening are fixed by the duty and the stock; a larger variant is a change to the design and needs its own checks.

## Structure

The vise is a rear carrier fixed below the bench front edge, a front carrier carried on two screws, and the carriers themselves as the jaws.

- Rear carrier (fixed jaw): 500 x 150 x 50 mm, its back face flat against the bench front face below the top (y = -150 to 0, back face at z = 0), fixed to the bench front rail with two coach screws (Bench fixing below). It never moves. Its front face is the fixed working jaw face. Two M20 screws are anchored in it, one at each screw position, so the screws are held in the rear carrier, not in the front carrier. Each screw is anchored by an ISO 4032 M20 hex nut and a 50 mm washer sitting inside a circular recess (diameter 51 mm, depth 19 mm) in the carrier's BACK face, centred on the screw axis: the nut and washer sit inside the recess and the washer bears on the recess bottom — carrier timber — which is the valid load path. The bearing check is in Size and variants above. No head is formed on the rod; the standard is a plain DIN 976-1 cut length.
- Front carrier (moving jaw): 500 x 150 x 50 mm. It slides on the two screws and can skew a few degrees because its screw slots are elongated sideways (full dimensioning in Design parameters, holes and fits). Its rear face is the moving working jaw face.
- Two screws: M20 coarse to DIN 976-1 class 8.8 to ISO 898-1 [S11], one near each end of the carriers, 360 mm apart, cut to 249 mm working length from 250 mm stock. Each screw is anchored in the rear carrier; each screw passes through a clearance hole in the front carrier (22 mm, or through its skew slot); an ISO nut with a 50 mm washer and a tommy-bar handle outside the front carrier presses the front carrier onto the work. Turning the nut draws the front carrier towards the rear carrier; the work is held between the rear carrier face and the front carrier face. This is the configuration Moxon specified in 1677 [S6] and the configuration the commercial instructions use [S1][S3].
- Four washers, two nuts per screw position are NOT both outside: the parts are two handle washers (ISO 7093-1 M20, 50 mm OD) outside the front carrier, one per screw, and two anchor washers (same specification) inside the rear-carrier recesses, one per screw. Four washers total. The parts list must carry the quantity 4 (the previous draft's parts.csv carried 2; correcting parts.csv is a downstream pack-export action, recorded here so the enumeration is not silently inconsistent again). The handle washer spreads the nut's bearing over the timber; a 50 mm washer bears on a 50 mm deep carrier with no overhang. The standard 37 mm washer is not used: at full torque it puts 3.24 N/mm^2 on the timber against a 1.54 N/mm^2 design value and fails (Size and variants, bearing check).
- The carriers ARE the jaws. There are no separate jaw-face parts: each carrier's inner face is machined or planed flat and is the working face. The previous draft priced and glued two separate jaw faces that the model and parts list do not contain; that enumeration is removed. If a builder later fits sacrificial face pads, it is a modification: state what they are fixed to and re-run the bearing checks.
- Bench fixing: two 10 x 100 mm coach screws driven HORIZONTALLY through the rear carrier into the bench front rail (Bench fixing below).

There are no rails or clamping ledges in this design. If a builder adds a bench-clamping ledge, it is a modification: state what it is fixed to and what load it carries, and re-run the checks in Size and variants.

Load path: clamp force runs screw → nut → washer → front carrier → work → rear carrier → coach screws → bench front rail → bench. Working forces on the held work run into the jaws and the same path. The screws carry tension only; the carriers and the bench fixing carry the reaction. The anchor load path (revision A) runs screw → anchor nut → anchor washer → recess bottom (rear-carrier timber) → rear carrier → coach screws → bench rail; it does not pass through the bench.

## Environment and materials

- Service environment: heated indoor workshop, 5 to 35 °C, 20 to 80 % relative humidity non-condensing. Outdoor use is outside the basis; timber jaws move with humidity and the steel screws rust.
- Timber: beech or birch hardwood (flat-sawn, kiln dried, moisture content 8 to 12 %), or C24 softwood to EN 338 [S9]. European species only. Two solid carriers, 500 x 150 x 50 mm each. No glue is used in the vise construction; the EN 204 D3 guidance from [S5] is qualitative context for the user's own glue-ups.
- Steel: M20 coarse threaded rod to DIN 976-1, property class 8.8 to ISO 898-1 [S11]; ISO 4032 M20 nuts class 8; ISO 7093-1 M20 large-series washers (50 mm OD, 21 mm bore, 3 mm thick), quantity 4 (two handle, two anchor). Zinc-plated or plain; no grade is harder than 8 next to the timber.
- Coach screws: 10 x 100 mm, galvanised, for the bench fixing only.
- Finish: drying oil or shellac, sealed on all six faces of every timber part before first use.

## Assumptions and limits

- A1 — K = 0.20 in the clamp force derivation is a textbook nut factor for lightly oiled steel-on-steel; no source in this pack's source set publishes it. It is marked as an assumption, not a fact. Raise confidence by measuring: the slip test (Acceptance criteria, test 4) proves holding capacity, and a torque wrench reading at the user's grip (test 7) checks the torque side.
- A2 — Hand torque of 9 N·m (a firm adult pull of 60 N on a 150 mm tommy bar or wrench on the hex nut) is representative. Check: torque wrench at the user's grip.
- A3 — The 340 mm clear width is enough for a 300 mm board to pass between the screws without touching them. Check: test 2 with a 300 mm offcut.
- A4 — Timber jaw movement within 20 to 80 % humidity stays inside the 0.5 mm parallelism tolerance. Check: annual parallelism test (Acceptance criteria, test 1) across seasons.
- A5 — 70 mm of timber outside each screw hole is enough end distance; the check in Size and variants uses 1.5 x screw diameter as the lower bound, a design rule, not a sourced value. The 200 mm timber-projection overhang limit and the 250 mm hardware-inclusive evaluation limit are design assumptions in this territory, checked by test 6. They are settled limits: the timber limit governs the wood (actual 100 mm closed, 200 mm at maximum opening — at the limit), the hardware-inclusive limit governs the screw tip (actual 249-250 mm).
- A6 — Friction between a dry jaw face and dry softwood or hardwood work is at least 0.3. This is a working assumption for the slip arithmetic; the slip test is the real check. If the test fails at 46 kg, the fix is a cleaner or sandpaper-faced jaw, not a higher torque.
- A7 — Cost figures are 2026 general-hardware retail estimates; no supplier quote was obtained. Check: current supplier prices at build time.
- A8 — M20 class 8.8 rod to DIN 976-1 is stocked as 250 mm or 1000 mm lengths; a 250 mm screw is a standard stock cut, or the end of a 1000 mm rod. Check: stock at build time.
- A9 — The built vise weighs about 10 kg design mass (two carriers about 4.1 kg at beech density plus steel hardware about 2 kg, stated with margin). The tipping arithmetic (test 6) carries this mass explicitly rather than as an unstated term; check by weighing the built vise at commissioning.

Limits of use:

- Not for machining, power-tool cutting, or impact loads.
- Not for work thicker than 100 mm or wider than 300 mm.
- Not outdoors, and not in unheated spaces.
- Do not modify the screws: no shortening, re-threading, welding, or a pipe over the tommy bar. The derivation and the tests assume the supplied M20 class 8.8 screw.

## Bench fixing

Moxon's own instruction is the governing rule: "The Vice must be set up very firmly that it shake not, and stand upright with its Chaps, parallel or range with your Work-bench" [S6]. The pack operationalises it as follows, on the settled placement (carriers below the bench top, screw axis y = -75):

1. The rear carrier's back face sits flat against the bench front face, immediately below the top, over the solid bench FRONT RAIL — never over a hollow or mitred corner. On the companion bench AC-BP-WB the front rail is solid timber 95 mm deep; the rail must be solid timber at least 95 mm deep at the fixing points on any bench.
2. Two 10 x 100 mm coach screws, driven HORIZONTALLY, one through each end of the rear carrier at 40 mm in from the jaw ends (x = +/-210, clear of the screw holes at x = +/-180), into the bench front rail. Pilot holes 6 mm in the carrier (so the shank, not the thread, is drawn up) and 7 mm in the bench rail, giving 50 mm engagement in the rail. The screws carry the tipping reaction of the clamp force; they are the safety-critical step, checked by Acceptance criteria tests 5 and 6. The 6 mm and 7 mm bits are named in the manufacturing tooling envelope for this reason.
3. With the vise fixed, no detectable rocking at the jaw faces by hand (test 5); at the 250 mm hardware-inclusive projection limit, the defined 451 N test load produces no visible bench rocking or vise tipping (test 6).
4. Removal for bench storage: undo the two coach screws. Do not clamp to the bench with F-clamps alone as the permanent fixing; the removable option is for commissioning checks only.

Coach-screw capacity: the calculations stage computes a withdrawal capacity of 3375 N and a lateral capacity of 7153 N per screw, and a torque limit of 13.5 N·m, from EN 1995-1-1 [S10]. **These are CALCULATED ESTIMATES, not sourced capacities**: the EN 1995 formula forms were taken from a published worked example (Calctree) and have NOT been verified against the clause bodies (review finding 10; sources/sources.md S10). The required standard check against EN 1995-1-1 is an open downstream action. Until it is done, treat these figures as estimates; the physical tests 5 and 6, not the computed capacity, are what accept the fixing. The same status applies to the density-scaled hardwood strength figures (beech density from wood-database.com [S12], an estimate) and the ISO 898-1 class 8.8 yield value of 640 N/mm² [S11] used in the screw-tension check.

The overhang limits come from the geometry and are settled as two distinct limits. The **timber projection** is 50 mm closed and 200 mm at maximum opening (rear carrier 50 + opening 100 + front carrier 50), capped at **200 mm** (model.json C9, timber only, at the limit). The **hardware-inclusive projection** (timber + screw tip) is evaluated at **250 mm**; the screw tip sits at 249 mm (250 mm untrimmed), inside it (model.json C10). Beyond these limits the clamp moment can rock the bench; test 6 checks it by load at the hardware-inclusive limit. These limits are design assumptions (A5), not sourced figures, and calc.py reads them from `design/parameters.json` rather than hardcoding a value.

## Acceptance criteria

Tests 1-6 and 8 are mandatory for every vise; test 7 is conditional — a torque wrench is not general equipment, so a builder without one is not unable to pass. When no torque wrench is available, the recorded alternative is: a 60 N pull (spring balance or luggage scale on the tommy bar at 150 mm from the axis) applied at the bar end, and the slip test 4 passed at that setting. A test not done is not done. The builder records the date, the reading and the pass or fail for each test in the commissioning log kept with the vise.

1. Geometry check. Jaw faces parallel within 0.5 mm over the 150 mm jaw height: close the jaws on a straightedge and feeler-gauge at both ends and at mid-height. Screw axes parallel within 0.5 mm over the 360 mm centre distance: measure the gap between screw and hole at both ends of each carrier with a feeler gauge.
2. Capacity check. A 300 x 50 mm offcut passes down between the screws and is held firmly at mid-jaw without rocking at the stated hand torque; a 15 mm board is held at the jaw ends without twisting.
3. Parallelism under load. With a 25 mm board clamped at mid-jaw, the feeler gap at both jaw ends is within 0.5 mm of the gap at mid-jaw: the jaws do not splay under load.
4. Slip (holding) test. Clamp a 25 mm board at mid-jaw at the stated hand torque. Apply the test load HORIZONTALLY: a cord from the board's outer end over a pulley (or a simple lever at jaw height) pulls the board straight out of the jaws with 451 N. The board must not slip. Load direction and point are explicit: horizontal, at the board's outer end, at jaw height (y = -75 plane). Arithmetic behind the load: the vise must resist a 300 N chisel or saw force with a safety factor of 1.5, so 300 x 1.5 = 450 N; 450 / 9.81 = 45.9 kg, rounded up to 46 kg, and 46 x 9.81 = 451 N. Friction arithmetic: the board is gripped on two faces by the two screws' clamp force (total 2 x 2250 = 4500 N, Clamp force derivation), and with a friction coefficient of at least 0.3 (assumption A6) the resisting force is 2 x 0.3 x 4500 = 2700 N, against the 451 N test load: pass with a margin of 6.0. Even the conservative single-face figure, 0.3 x 4500 = 1350 N, exceeds the test load with a margin of 3.0. If the test fails, clean or lightly sand the jaw faces and re-test (A6); do not increase torque beyond the stated hand torque.
5. Fixing check. With the coach screws fitted, no detectable rocking at the jaw faces by hand, and the rear carrier flat against the bench front face with no gap greater than 0.5 mm at a 0.5 mm feeler.
6. Tipping check. The test load is 451 N (46 kg), applied VERTICALLY (hung), from the front jaw face at maximum opening, at z = 200 mm from the bench front face. Overturning moment about the bench front edge: 451 N x 200 mm = 90.2 kN mm. Restoring moment from the prerequisite bench mass: 50 kg x 9.81 N/kg x 300 mm lever = 147.15 kN mm (the 300 mm lever is the bench top's half-depth from the front face to its centre of gravity on a 600 mm top). The vise's own mass (about 10 kg, A9) sits behind the front edge and adds to the restoring side; it is carried explicitly in `design/parameters.json` (vise_mass_design), not as an unstated term. Margin 147.15 / 90.2 = 1.6: the vise must show no visible bench-top rocking and no tipping. The previous draft's mixed formulation (a 450 N force on a 75 mm vertical arm plus an unstated 28 kg vise/work mass) is removed; downstream calc.py and model.json must be regenerated to this definition (recorded as a downstream pack-export action).
7. Torque check (conditional). If a torque wrench is available, confirm the hand torque used is 9 N·m +/- 2 at the tommy bar; record it. If no torque wrench is available, record the A5-alt alternative above (60 N pull verified with a spring or luggage scale, plus test 4 passed). This checks the input to the derivation, not the clamp force; the clamp force is proven by test 4.
8. Finish check. All screw ends de-burred and capped or recessed; no sharp edges on timber faces; finish sealed on all six faces of each timber part before first use.

A vise that passes every mandatory test, plus test 7 or its recorded alternative, is accepted for the duty in Requirements.

## Design parameters

Every governing parameter is carried in `design/parameters.json`, each as `{"value", "unit", "source"}`. The source is the standard, the file, or the pack calculation that produces the number. Parameters whose source names an assumption carry an A-number from Assumptions and limits and are to be checked, not trusted.

Revision A makes `design/parameters.json` the single machine-readable source of truth the previous draft claimed but did not deliver: `overhang_timber_actual` is corrected to 200 mm; the two limit keys are `overhang_limit_timber` = 200 and `overhang_evaluated_hardware_inclusive` = 250, and calc.py and the model must read those keys rather than hardcoding 250.0 or expecting a nonexistent `parameters.overhang_limit`; and every governing value the model and calculations previously held only in model.json — washer and nut thicknesses, screw protrusion past the nut, the coach-screw inset (40 mm in from the jaw ends), and the bench reference dimensions (mass >= 50 kg, top 1200 x 600 at 900 mm, front rail 95 mm deep) — is now carried in parameters.json for the model and calc.py to consume. Regenerating the model and calculations against the corrected parameters.json also settles the pack-check failure: results.json currently carries a stale `parameters_sha256_12` (b5ef0149f9f9) against the manifest (db56789e5e7d); after this revision the hash is recomputed on export and the mismatch is resolved by regeneration, not by editing the recorded hash.

`design/holes-and-fits` — complete hole, slot and recess definition (the subsection the previous draft referenced but never wrote):

| Feature | Shape and dimensions | Orientation and location | Quantity | Edge distances | Permitted travel |
|---|---|---|---|---|---|
| Front-carrier clearance holes (used when the front carrier is fitted without skew) | round, diameter 22 mm | on the screw axis, x = +/-180, y = -75, through the 50 mm carrier thickness | 2 | hole edge to carrier end 250 - 180 - 11 = 59 mm > 30 mm rule | none (fixed position) |
| Front-carrier skew slots | slot, width 24 mm, length 44 mm, full-round ends (slot = 20 mm rod + 2 x 12 mm travel), cut through the 50 mm thickness | slot centred on the screw axis, long axis along x (across the jaw length) | 1 per screw | slot end to carrier end 250 - 180 - 22 = 48 mm > 30 mm rule | rod centre travels +/-12 mm sideways in the slot; front-jaw skew about +/-1.9 degrees over the 360 mm screw-centre distance (tan theta = 12/360), total about 3.8 degrees, consistent with the S2 reference of about 6 degrees pivot slots |
| Rear-carrier anchor holes | round, diameter 22 mm | on the screw axis, x = +/-180, y = -75, through the 50 mm carrier | 2 | 70 mm centre to end, minus 11 mm hole radius = 59 mm | none |
| Anchor recesses (back face of rear carrier) | circular recess, diameter 51 mm, depth 19 mm (anchor nut height 16 + anchor washer thickness 3), concentric with the anchor hole | back face (z = 0), centred on each screw axis | 2 | recess edge to carrier end 70 - 25.5 = 44.5 mm; recess edge to top/bottom edge 75 - 25.5 = 49.5 mm; both > 30 mm rule | none |
| Coach-screw pilot holes (rear carrier) | round, diameter 6 mm | y = -75 (mid jaw height), x = +/-210 (40 mm in from each jaw end, clear of the anchor holes at +/-180), through the 50 mm carrier | 2 | pilot edge to carrier end 40 - 3 = 37 mm > 30 mm rule | none |
| Coach-screw pilot holes (bench front rail) | round, diameter 7 mm | through the rail face, at the same x = +/-210, y = -75 datum mapped onto the rail | 2 | rail must be solid timber >= 95 mm deep; 50 mm engagement | none |

Bearing demonstration through the travel range (required by the skew finding): the 50 mm handle washer outside the front carrier ALWAYS bears on solid timber over the full slot travel, because the slot length 44 mm is smaller than the washer OD 50 mm — no part of the travel can put the nut or washer bearing over the slot void; the washer overlaps the slot edge by at least (50 - 44)/2 = 3 mm at every slot end. The anchor bearing does not travel at all: the anchor nut and washer bear on the recess bottom, which is stationary timber.

Tooling for these features: 6 mm and 7 mm bits (coach-screw pilots), 22 mm bit (clearance and anchor holes), 24 mm bit started then the slot finished with a router guide, file or chisel to the 44 mm length, and a 51 mm Forstner bit or router for the anchor recesses. All are inside the stated manufacturing envelope.
