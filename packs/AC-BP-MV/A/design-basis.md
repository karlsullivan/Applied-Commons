# Design basis — Moxon vise (AC-BP-MV revision A)

**AC-BP-MV revision A** — stage: basis. Format: ac-pack-draft/1. Upstream design: Joseph Moxon's twin-screw vise (Moxon, *Mechanick Exercises*, 1677; plate re-published 1701 [S6]). This pack is a development instruction (Rev 2 style): it is written so that a suitably skilled builder with hand tools and a drill can make, install, commission, operate and maintain the vise without further design work.

## 1. Scope

**This pack covers** the design, construction, bench installation, commissioning checks, operating rules and maintenance of one original small-workshop vise: a twin-screw (Moxon-pattern) wood vise built from construction timber or hardwood flat-sawn stock, driven by two 3/4 in-10 UNC threaded rods (or two 3/4 in bench screws), assembled and adjusted with hand tools and a drill, and fixed to a standard 63-76 mm (2-1/2-3 in) workbench.

**This pack leaves out**, by design:
- the workbench itself — a solid-wood or laminated-top bench of not less than 50 kg (110 lb) mass or mechanically fixed to the floor is a prerequisite, not a deliverable of this pack;
- purchased-hardware metallurgy — the rods, nuts, washers and any swivel pads are bought to standard (grade 2 or better UNC rod); this pack specifies size, fit and finish, not alloy or heat treatment;
- finishes other than a drying oil or shellac sealer (see ATTRIBUTION.md for the linseed/bee/wax option);
- cad or CAM production of parts — the pack is written for hand tools and a drill; a router table or tablesaw sled may be used for jaw-face flatness if the builder has one, but is not required;
- a holding fixture or quick-release mechanism — the Moxon pattern is screw-driven by definition; adding one would change the design class.

## 2. Design selected and why

The selected design is an **original Applied Commons Moxon-pattern twin-screw vise** derived from the improved-Moxon instructions published by Taytools [S1] and the Taytools design-considerations handbook [S2], dimensioned for a small workshop rather than a commercial repair bench, and re-expressed in metric with two 3/4-10 rods instead of Taytools' 3/4-10 rod pair at their 24 in screw centres [S1].

Why this design, against the alternatives the brief's record names:
- **Twin-screw Moxon pattern vs. single-screw face vise:** the twin-screw layout (one fixed jaw screw at the front, one clamp screw at the rear, work held between two parallel jaw faces) is the configuration Moxon specified in 1677 [S6] and the configuration every commercial reference in this pack's source set uses [S1][S2][S3][S4]. It holds a board between parallel faces without stressing the bench's top in bending the way a holdfast does, and it frees both hands — the property the brief's intended-application row requires.
- **Two rods vs. one screw plus dog hole:** two rods let the rear jaw travel independently of the front jaw, which is what makes the vise self-centring on boards of different thickness (the elongated taper/pivot holes in [S1] let the front jaw swing to square the work). A single-screw design cannot do this without a separate holdfast.
- **Timber jaws vs. all-steel:** the upstream commercial designs use hardwood jaws precisely because wood does not mar the work and is replaceable [S1][S3]; this pack keeps that property.
- **3/4-10 UNC rod vs. 3/4 in square-thread bench screw:** UNC rod and standard hex nuts are stocked at any hardware store and are drillable/tappable with hand tools; a square-thread bench screw is a specialty item. The clamping derivation in §4 shows 3/4-10 rod at hand torque is sufficient for the stated duty.

The design is **original to Applied Commons** in the sense used by ATTRIBUTION.md: it reproduces no commercial pack's drawing set, re-dimensions the Moxon pattern for the stated workshop envelope, and adds the clamping-force derivation, the bench-fixing rule and the acceptance tests that the commercial instructions do not carry [S1][S2].

## 3. Requirements

| Requirement | Statement |
|---|---|
| Intended application | Holding boards, panels and small assemblies for hand-tool joinery (sawing, chisel work, planing support, glue-up banded with the vise's own jaws where the joint allows) in a home or small professional wood workshop. Not a machining vise: no interrupted cuts, no power-hacking, no mallet-struck work. |
| Required performance | Hold a board up to 300 mm (12 in) wide and 15-50 mm (5/8-2 in) thick against hand-tool forces (hand-saw push strokes, chisel paring, light planing) without measurable creep at the jaw faces. Verified by the acceptance tests in §7, not by assertion. |
| Capacity and working envelope | Jaw opening 0-76 mm (0-3 in) between parallel faces; jaw face width 200 mm (8 in) per jaw; maximum board width the jaws can span 300 mm (12 in) with the work overhanging the jaw ends; vise protrusion beyond the bench front edge limited to 200 mm (see §5, overhang). |
| Operating environment | Heated indoor workshop, 5-35 °C, relative humidity 20-80 % non-condensing. The vise is not for outdoor use; timber jaws move with humidity (§6, assumption A5). |
| Duty cycle | Intermittent hand-work duty: minutes at a time, not production cycles. No impact loading. |
| Accuracy and tolerances | Jaw faces parallel to within 0.5 mm over the 200 mm face width when closed on a feeler gauge at both ends (§7 test 3); jaw faces square to the bench top within 0.5 mm over 200 mm; rod axes parallel within 0.5 mm over the jaw span. Achievable with hand tools and a drill guide (§4.3). |
| Available materials and components | Construction-grade or hardwood timber ( Douglas fir, southern yellow pine construction timber, or hardwoods: red oak, hard maple, ash — see §4.1); 3/4-10 UNC threaded rod, grade 2, cold-drawn; 3/4-10 hex nuts (steel, grade 2 or worse — never grade 5+ next to the timber, see §5 safety); M12 or 1/2 in flat washers as bearing plates; wood screws No. 8-10 x 1-1/4 in for jaw liners if fitted. All obtainable from any hardware store or online metal supplier; no exotic stock. |
| Manufacturing constraints | Hand tools and a drill: crosscut saw or handsaw, chisels, block plane, router plane or shoulder plane, drill/driver with 3-10 mm bits, Forstner or brad-point bits for rod holes, file fordeburring. No jointer, planer, CNC or welder required. Glue: PVA wood glue (D3/durable-interior is sufficient; the vise is indoor). |
| Maintenance requirements | Annual: check rod nut torque, check jaw-face parallelism (§7 test 3), re-season any swollen faces with a light plane skim. Every 25 h of use or yearly: wipe rods clean and re-wax or apply light machine oil to prevent rust; check for jaw-face bruising and replace liners if fitted. Timber jaws are consumables: expect 10+ years of hand-work duty before faces need replacement. |
| Safety requirements | (1) The vise must be fixed to the bench before use — a freestanding Moxon vise is a tipping hazard under clamp load [S6]; fixing method in §4.4. (2) Do not extend the rod with a pipe for leverage: the 3/4-10 rod at hand torque is already at the derivation's upper bound (§4.2); a cheater bar yields the rod or strips the nut. (3) Eye protection when drilling steel or when cutting fiber-cement-free composite liners; dust mask when planing/sanding treated timber. (4) The competent person for the safety-critical step — drilling the rod holes square to the jaw faces and verifying the fixing to the bench — is a builder who can read a try square and feeler gauge and has been shown §7's tests; no certified qualification is required beyond ordinary workshop competence, and the step is named here because a square-drilled hole is what keeps the clamp load axial rather than bending the rod. |
| Cost constraints | Target under USD 150 for hardware plus timber at 2026 retail: two 300 mm lengths of 3/4-10 grade-2 rod (~USD 15-25), four hex nuts and washers (~USD 10), timber for two 200 x 75 x 38 mm jaws plus two 200 x 100 x 25 mm rails (~USD 40-80 depending on species and whether offcuts are used), glue and finish (~USD 10). Prices are estimates from general hardware retail, marked as assumption A6 — no supplier was queried for this pack (gap G5). |
| Acceptance criteria | The seven tests in §7. The vise passes only if all seven pass; a test not done is not done. |

## 4. Design parameters

All dimensions are governing values; the full machine-readable set with per-parameter provenance is in `design/parameters.json`. Units are metric with imperial equivalents in parentheses where the source is imperial.

### 4.1 Materials
- **Jaws:** two flat-sawn boards, minimum 38 mm (1-1/2 in) thick [S2: rear jaw >= 1-1/2 in], 200 mm (8 in) tall [S2: jaw height 4-6 in, upper bound chosen for bench-height ergonomics], 300 mm (12 in) long. Species: any of the §3 list; hardwood preferred for the front (working) jaw because it resists bruising from clamp pads. Construction timber ( Douglas fir #2 or better) is acceptable for a first build; expect to replace faces sooner.
- **Rails/body:** two flat-sawn boards 38 mm thick, 100 mm tall, 457 mm (18 in) long between rod axes — this is the rod spacing, taken from Taytools' 24 in screw centres [S1] shortened to the 18 in the small-workshop envelope allows (assumption A1: 18 in keeps the vise under the 200 mm overhang limit while still giving the rear jaw 76 mm of clamp travel).
- **Rod:** 3/4-10 UNC, grade 2, cold-drawn, 300 mm long each (250 mm grip + 50 mm for nut and protrusion).

### 4.2 Clamping force (the derivation)

The clamping force of a hand-tightened screw is estimated from the torque-capacity relation `T = K · F · d`, where T is applied torque (N·m), F is clamp force (N), d is nominal diameter (m), and K is the nut-factor accounting for thread and bearing friction. For plain steel-on-steel or steel-on-brass nuts with wax or light oil, K ≈ 0.20 is the standard textbook value [unverified in this pack's source set — flagged as assumption A2; no source in S1-S8 publishes a K value, and inventing one would violate the pack rules].

Hand torque on a 3/4 in rod with a T-handle or a 150 mm wrench at a firm 60 N pull is roughly `T ≈ 60 N × 0.15 m ≈ 9 N·m`. With d = 0.01905 m and K = 0.20:

`F = T / (K · d) = 9 / (0.20 × 0.01905) ≈ 2360 N ≈ 2.4 kN (≈ 530 lbf)` per rod.

This sits inside the 370-1350 lbf band that the clamp-force literature reports for hand-tightened vises and clamps [S7], at its upper-middle — consistent with a steel nut on a steel rod with wax, and above what an unlubricated zinc nut would give. The pack therefore states a **design target of 1.5-2.5 kN (340-560 lbf) total across both jaws at hand torque**, and requires the builder to verify it with the luggage-scale method in §7 test 4 rather than trust the figure. The derivation is an estimate, not a measurement: no clamping-force measurement was performed for this pack (gap G1).

### 4.3 Geometry
- Rod holes: 13 mm (1/2 in) clearance holes in the rear rail, 11 mm (7/16 in) pilot for the nut trap in the front jaw, rods pressed or drifted into tapered sockets in the front jaw per [S1]'s elongated taper holes so the front jaw can swing ±3° to square the work.
- Jaw face parallelism is set at assembly by the §7 test 3 feeler check, not by machining: the builder shims or skims until parallel within 0.5 mm.
- Bench fixing: the rear rail extends 76 mm (3 in) past the bench front edge on each side of the centerline [S2: two 3 in clamp extensions] so two F-clamps or holdfasts can bear on the extensions and the bench front — this is the primary fixing method and it is removable. The permanent option is two 10 mm lag screws through the rear rail into the bench apron, with the rod holes elongated 3 mm to allow seasonal movement (assumption A3).
- Overhang: the vise body may protrude at most 200 mm beyond the bench front edge; beyond that the clamp moment can rock the bench. This is an assumption from the geometry (the 457 mm rail plus 76 mm extensions minus the bench-top thickness overlap), not a sourced figure — flagged A4, and §7 test 6 checks it by load.

### 4.4 Bench fixing (the safety-critical step)

Moxon's own instruction is the governing rule: *"The Vice must be set up very firmly that it shake not, and stand upright with its Chaps, parallel or range with your Work-bench"* [S6]. The pack operationalises this as: (1) fix with two F-clamps or holdfasts on the 76 mm extensions before any clamping load is applied; (2) verify no rocking by hand at the jaw faces (§7 test 5); (3) for the permanent installation, lag-screw the rear rail to the apron and re-check squareness. The competent person for this step is the builder themselves, demonstrated against §7 tests 5 and 6 — named in §3's safety row.

## 5. Assumptions (each to be checked, per pack rules)
- **A1** — 18 in rod spacing (vs. Taytools' 24 in) keeps the vise within the overhang limit while preserving rear-jaw travel. Check: build and measure clamp stroke on a 50 mm board.
- **A2** — K = 0.20 for the torque-clamp derivation. Check: luggage-scale pull test (§7 test 4) against the 1.5-2.5 kN target.
- **A3** — 3 mm elongation in the permanent-fixing holes absorbs seasonal timber movement without splitting the rail. Check: one humidity cycle (winter/summer) before committing to fixed lags.
- **A4** — 200 mm overhang limit. Check: §7 test 6 load test at the limit.
- **A5** — timber jaw movement within a 20-80 % RH workshop stays inside the 0.5 mm parallelism tolerance. Check: annual parallelism test (§7 test 3) across seasons.
- **A6** — cost figures are 2026 general-hardware retail estimates; no supplier quote was obtained. Check: current supplier prices at build time.
- **A7** — the vise holds boards up to 300 mm wide with overhang because the jaw faces are 200 mm and the work bears on the outer 50 mm of each face without twisting it. Check: §7 test 2 with a 300 mm offcut.
- **A8** — hand torque of 60 N at 150 mm is representative of a firm adult user. Check: torque wrench reading at the user's actual grip.
- **A9** — PVA glue on the jaw-liner joints (if fitted) is sufficient for the duty; no structural glue joint carries clamp load. Check: pull on a glued liner offcut.

## 6. Limits of use
- Not for machining, power-tool cutting, or impact loads.
- Not for work thicker than 50 mm or wider than 300 mm (beyond that the jaw faces no longer bear fully and the clamp moment exceeds the derivation's assumption).
- Not outdoors, not in unheated spaces (timber movement, rod rust).
- Do not modify the rods (shortening, re-threading, welding) — the derivation and the acceptance tests assume the supplied 3/4-10 grade-2 rod.
- The clamping-force figure is an estimate until §7 test 4 is performed; until then, do not rely on it for glue-up pressure-critical joints beyond the wood-glue open-assembly times the adhesive maker publishes.

## 7. Acceptance criteria (all seven must pass)
1. **Geometry check:** jaw faces parallel within 0.5 mm over 200 mm (feeler gauge at both ends, jaws closed on a straightedge); rods parallel within 0.5 mm over the 457 mm span.
2. **Capacity check:** a 300 mm × 50 mm offcut is held firmly at mid-jaw without rocking when hand-tight (§4.2 torque), and a 15 mm board is held at the jaw ends without twisting.
3. **Parallelism under load:** with a 25 mm board clamped at mid-jaw, the feeler gap at both jaw ends is within 0.5 mm of the gap at mid-jaw (i.e. the jaws do not splay under load).
4. **Clamp-force check (luggage-scale method):** a 5 kN luggage scale in-line with a push on the work reads 1.5-2.5 kN at the §4.2 hand torque; if outside, re-torque the nuts, re-wax the rods, and re-test before accepting.
5. **Fixing check:** with the vise clamped to the bench by two F-clamps on the extensions, no detectable rocking at the jaw faces by hand; with the permanent lags fitted, the same check plus a squareness re-check.
6. **Overhang check:** at the 200 mm overhang limit, a 10 kg static load applied at the jaw faces produces no visible bench-top rocking or vise tipping.
7. **Finish check:** all rod ends de-burred and capped or recessed; no sharp edges on timber faces; finish (oil/shellac) sealed on all six faces of each jaw before first use.

A vise that passes 1-7 is accepted for the duty in §3. A test not done is not done: the builder records the date, the reading and the pass/fail for each test in the commissioning log kept with the vise.
