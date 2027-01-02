# AC-BP-TC revision A — design basis

Wall-hung tool cabinet (design record 707, capability `mat-collection-storage`, technology `ws-modular-storage`). This is the basis stage of an Applied Commons engineering pack: the documents from which a suitably skilled builder makes, installs, commissions, operates and maintains the design without further design work.

## Scope

This pack covers the cabinet body (carcass, door, lock), the French-cleat hanging system (cleat geometry and its fixings), the tool layout inside the cabinet, and the stated load the cabinet carries with its doors open. It states the design parameters with units and sources, the assumptions to check, and the limits of use.

This pack does **not** cover:

- the wall structure itself. The wall is assumed to be timber-frame, masonry or concrete of sound condition; the pack gives the fixing method and the load the fixing must carry, but the builder must confirm the wall condition on site. The wall fixing is the part whose failure hurts someone, so it is the part this pack flags hardest.
- hand tools and their individual masses. No tool-weight source was available, so the stated load is an assumption to check (see Assumptions).
- the lock hardware selection. A cabinet lock is specified by type and function, not by manufacturer; the builder selects a compatible lock.
- finishing, hinge and hardware manufacturers' instructions. These are supplier documents, not part of this pack.
- any structural certification. This pack is a concept-stage (E0) design basis, not a certified structural design.

## Design selected and why

A lockable cabinet of 18 mm plywood, hung on a pair of mating 45° French cleats, was selected because:

1. **The French cleat is an established, simple hanging system.** It transfers the cabinet load into the wall as shear on fasteners driven into studs or masonry, which is the strongest and most predictable load path. Both maker guides consulted (Suburban Toolbox, Krovel) report the system as "incredibly strong" when the cleat is properly mounted into studs.
2. **18 mm plywood is a single, widely available stock.** The Metsä Wood technical data gives characteristic strength and stiffness values for 18 mm birch ply (standard lay-up), so the carcass can be specified from a published table rather than a bespoke calculation.
3. **A lockable cabinet keeps tools in view and in reach with their edges protected**, which is the stated purpose of the design record. The lock is the reason the cabinet is closed rather than open shelving.

The prior AC-BP-WB workbench pack (a different design, used here only as a structural template) is not copied; this design is original to Applied Commons.

## Requirements

| Requirement | Statement | Source / basis |
|---|---|---|
| Intended application | A lockable wall-hung cabinet that keeps hand tools in view, in reach, and with their cutting edges protected, in a workshop or garage. | Design record 707 description. |
| Required performance | Carry the stated contents load plus the cabinet's own weight, with the doors open, without the cleat fixings failing, for the cabinet's service life. Every strength check at a utilisation of 1.0 or less. | Design record 707; wall fixing is the safety-critical element. Self-weight added per review finding (major). |
| Capacity and working envelope | External envelope 600 × 400 × 200 mm (W × H × D), 18 mm ply; contents load **20 kg** stated with doors open (assumption to check — no tool-weight source); cabinet self-weight **12.51 kg** (computed from part areas × 12.2 kg/m², S4 — see Assumptions; now includes spacer strip P11 per review finding). Cleat system must carry the cabinet plus contents into the wall. | Dimensions are pack decisions (Assumptions); load is an assumption to check; self-weight is computed, check against the final cut list. |
| Operating environment | Indoor or covered workshop/garage, dry service conditions. Plywood specified for interior use; not for prolonged wet exposure. | Metsä Wood data is for interior/bonded plywood; wet service would require a different bonding class. |
| Duty cycle | Occasional access (tool retrieval), doors opened and closed per use; not a high-cycle or load-bearing platform. The cabinet is not a seat or a step. | Design record 707 use; no duty-cycle source available — stated as a use limit. |
| Accuracy and tolerances | Carcass cut to ±1 mm; cleat bevel angle 45° ±0.5° so the two halves seat fully; fastener holes drilled, not forced. | Pack decision; a cleat that does not seat fully reduces engagement and capacity. |
| Available materials and components | 18 mm birch plywood (Metsä Wood Form/FormPLUS class or equivalent); wood screws/lag screws for timber frame; concrete screws for masonry/concrete; hinges; a cabinet lock; wood glue (D3/D4 class) for carcass joints. | Metsä Wood data (S4); fixing types per wall (see Load and fixing calculations). |
| Manufacturing constraints | Builder must have: saw or track saw for ply, drill/driver, stud finder, and the ability to drill into masonry/concrete. No CNC or machining required. All parts cuttable from standard sheet. | Design intent; no special machinery. |
| Maintenance requirements | Check cleat fixings for tightness periodically (annual); keep the wall fixing area free of impact; re-torque loose fasteners. Do not exceed the stated load. | OSHA 1910.176(b) secure-storage principle applied to a hanging load; design record maintenance intent. |
| Safety requirements | The wall fixing is safety-critical: it must be installed by a person competent to locate studs and drill into masonry/concrete, and the load must be proven before the cabinet is loaded (see Installation and commissioning). The cabinet must not be used as a step or seat. | Design record hazard note; OSHA 1910.176(b),(c) storage and housekeeping principles. |
| Cost constraints | No budget was given in the design record. Material cost is driven by one 18 mm ply sheet and standard fixings; no priced source is available, so no cost figure is stated. | Not applicable: no cost source in the brief. |
| Acceptance criteria | (1) Cleat fixings installed per the method for the wall type and torqued; (2) cabinet hangs level and does not rock when loaded; (3) a proof load of the stated contents is applied and held before service; (4) door closes and locks without binding. | Derived from the design intent; the proof-load step is the acceptance test (see Installation and commissioning). |

## Design parameters

All values in mm unless stated. Each parameter's value, unit and source are given in `design/parameters.json`.

- Cabinet external: 600 W × 400 H × 200 D (pack decision; Assumptions).
- Panel thickness: 18 (Metsä Wood 18 mm standard lay-up; S4).
- Cleat: two mating 45° cleats, 90 mm leg width, cut from the same 18 mm ply (pack decision; S5/S6 describe the same construction).
- Cleat engagement: the vertical bearing overlap of the two mating cleats is the panel thickness, **18 mm**. (A prior draft stated 63.6 mm = 90 × sin 45°, which is the bevel-face length — a cut/geometric quantity — not the bearing engagement; corrected per review finding.) Neither figure is used as a capacity input; the fixing checks below govern.
- Wall fixings, timber frame: lag/heavy structural screws into ≥2 studs (S5). **Not yet a declared-capacity fixing** — see the timber-frame paragraph below and Fixings verification required.
- Wall fixings, masonry/concrete: concrete screws into sound masonry or concrete (S2/S3).
- Stated contents load, doors open: 20 kg (assumption to check; no tool-weight source).
- Cabinet self-weight: 12.51 kg (computed from the carcass part areas × 12.2 kg/m², S4 — see Load and fixing calculations; now includes the P11 spacer strip per review finding; assumption to check against the final cut list).

## Load and fixing calculations

Revision A is corrected on review: every vertical force below includes the cabinet's own weight, which the earlier figures omitted (review finding, major), and the self-weight now includes the P11 spacer strip (review finding, minor). The dynamic pull-out of the earlier figures (672 N) is **removed**: it is not derived by any pack file and implied an undocumented ~70 mm pivot lever between fixing rows that are only 24 mm apart (review finding, major). It must be re-derived at calculations acceptance from the actual fixing geometry and an explicit bearing/pivot model before any tension utilisation is relied on.

**Load.** Stated contents 20 kg → 196 N (20 × 9.80665). Cabinet self-weight 12.51 kg → 123 N (12.51 × 9.80665); the self-weight is computed from the carcass part areas × 12.2 kg/m² (S4): back 2.93 kg, two sides 1.60 kg, top/bottom/shelf 3.39 kg, two doors 2.92 kg, two cleats 1.54 kg, spacer strip P11 (600 × 18 × 18 mm) 0.13 kg. Total service shear **319 N**. A dynamic factor of 2.0 is applied to the total for door-slam/tool-drop → dynamic shear **638 N** (assumption; flagged). The loaded centre of gravity is assumed 120 mm outboard of the wall face for the contents (assumption; flagged); the carcass self-weight acts at half the 200 mm depth (100 mm) but is conservatively taken at the same 120 mm lever, giving a service moment of **38.3 N·m** and a dynamic moment of **76.5 N·m** about the wall fixing line. (Split levers — contents at 120 mm, self-weight at 100 mm — give 35.8 and 71.6 N·m; the conservative single-lever figures are used.)

**Timber-frame cleat.** Suburban Toolbox (S5) reports a plywood cleat fastened into two studs is "commonly good for roughly 160–200 lb", and "each lag into a wood stud at around 80–100 lb". Taking the lower bound (160 lb = 72.6 kg = 712 N) as the cleat shear capacity: utilisation at the service load is **0.45**, and at the dynamic load **0.90** (0.89 before the P11 correction). The fixings, not the cleat, are the first thing to give out (S5). **This capacity figure is not a declared-capacity fixing value.** It is a single lower bound quoted from a public US DIY article, and House conventions require metric stock with declared capacities (C24/ISO, European Technical Assessment, or a manufacturer's declared load) (review finding, minor). The 712 N figure is therefore indicative only. **Fixings verification required at the calculations stage:** replace the blog-derived 712 N with a declared-capacity metric fixing appropriate to the actual lag/screw and substrate, state the partial factors, and build the bearing/pivot fixing model — the same re-derivation already required for the withdrawn 672 N pull-out — so that the 0.90 becomes a modelled margin rather than a number. Until then the dynamic utilisation above 0.8 is a flag, and the physical proof-load step remains the real check.

**Concrete/masonry cleat.** The Tapcon performance tables (S2) give, for a 3/16 in concrete screw at 1-1/4 in embedment in 3000 psi concrete, an ultimate tension of 858 lb (3.8 kN) and shear of 720 lb (3.2 kN) per screw. S2's rule: "Safe working loads for single installation under static loading should not exceed 25% of the ultimate load capacity." → per-screw SWL tension 954 N, SWL shear 801 N. The dynamic shear (638 N total, shared by the 6 screws; comparing the total against one screw's SWL is the deliberately conservative convention carried from the earlier figures) is **0.80** of the SWL shear. **Pass for sound concrete on shear.** The tension (pull-out) check is **not stated in this revision**: the earlier 672 N figure is withdrawn (see above). The tension SWL of 954 N per screw stands as the capacity limit; whether the dynamic moment of 76.5 N·m is resisted as cleat-face bearing or as a fixing tension couple is a calculations-stage question with a real answer — at the 24 mm fixing-row spacing, a fixing couple would demand far more tension than the screws have, so the design must show the bearing path. NCMA TEK 12-3C (S3) states that post-installed anchors "should be in accordance with the anchor manufacturer's literature and is beyond the scope of this TEK", so the manufacturer table (S2) governs.

**Grouted masonry block is NOT acceptable for this load.** The exclusion stands, but on grounds other than the withdrawn 1.78 utilisation figure it was based on. The block SWL tension is 378 N per screw (340 lb ultimate × 25%, S2) — less than half the concrete value — and the same 24 mm fixing-row spacing that makes the tension model mandatory on concrete applies with less capacity here. Until the calculations stage builds the pull-out/bearing model, no tension utilisation for block can be verified at all. A cabinet of this size on a hollow/block wall needs either grouted block, a fixing into a structural element, or a load reduction — and must be assessed by the competent person, not assumed.

**Carcass back panel.** The back panel (600 × 400 mm) is bent over assumed 300 mm batten supports; its span runs across those supports, i.e. along the 600 mm width of the panel. **Grain/span direction is now stated explicitly** (review finding, major): the panel is cut so the veneer grain (the Metsä a-direction, panel lengthwise) runs along the 600 mm width, parallel to the span. The matching characteristic value is therefore the **a-direction bending strength fm,a = 34.1 MPa** (Metsä Wood 18 mm standard lay-up, EN 789 values, MC 12%, S4) — not the 40.2 MPa an earlier draft used, which is the **b-direction (cross-grain) value fm,b**. Bending of the back panel under the revised service load (319 N, self-weight incl. P11) over the 300 mm span is 0.28 MPa against fm,a = 34.1 MPa — utilisation **0.008**. (Had the grain run across the span, fm,b = 40.2 MPa would apply and the utilisation would be 0.007; the carcass is not the weak link either way. The wall fixing is.) The calculations stage must confirm the actual grain orientation of the cut back panel against this assumption.

## Assumptions (to check)

1. **Stated load 20 kg with doors open.** No tool-weight source was available. This is an assumption, not a measurement. The builder must weigh the actual contents and confirm the total is within the stated load and the cleat capacity. If the contents exceed 20 kg, the fixings must be reassessed.
2. **Cabinet self-weight 12.51 kg.** Computed from the carcass part areas × 12.2 kg/m² (S4), including the P11 spacer strip (600 × 18 × 18 mm, 0.13 kg) which an earlier figure omitted (review finding, minor). Not weighed. Check against the final cut list before the calculations stage relies on it; a heavier build raises every figure above.
3. **Dynamic factor 2.0** for door-slam and tool-drop. An engineering assumption for a hand-loaded cabinet; not from a source. Applied to the total load (contents + self-weight).
4. **Loaded CG 120 mm outboard of the wall.** Depends on how deep the contents sit; a loaded-shelf arrangement that puts mass closer to the wall reduces the moment. The self-weight CG (half-depth, 100 mm) is conservatively taken at 120 mm.
5. **Cabinet dimensions 600 × 400 × 200 mm.** A pack decision consistent with the design record's "small wall-hung cabinet" intent; not a sourced dimension.
6. **Cleat leg width 90 mm and fixing counts** (4 lags into 2 studs for timber; 6 concrete screws for masonry/concrete). Pack decisions; S5/S6 describe the same construction but do not prescribe counts for this size. The 24 mm spacing of the wall-cleat fixing rows is a geometry fact of the design model, not a decision — the calculations stage must state the pivot/bearing assumption explicitly.
7. **Back-panel batten spacing 300 mm.** A pack decision for the carcass check.
8. **Back-panel grain orientation.** The check assumes the panel grain (Metsä a-direction) runs along the 600 mm span; the calculations stage must confirm the cut orientation. If the grain runs across the span, fm,b = 40.2 MPa applies (utilisation 0.007) — the conclusion is unchanged, but the stated value must match the actual direction.

## Limits of use

- Do not exceed the stated contents load (20 kg as assumed) until the builder has confirmed it against actual tool weights.
- Do not use the cabinet as a step, seat, or grab point.
- Do not install on hollow/block masonry without a structural assessment (see the block exclusion above).
- The wall fixing is safety-critical. Installation must be carried out by a competent person who can locate studs and drill into masonry/concrete, and the proof-load step in Acceptance criteria must be completed before the cabinet is put into service.
- The timber-frame capacity figure (712 N) is an article-derived lower bound, not a declared-capacity fixing value; until the calculations stage replaces it with a declared-capacity metric fixing and a modelled bearing/pivot margin, treat the timber-frame dynamic utilisation (0.90) as unverified.
- Until the calculations stage derives the pull-out/bearing model for the concrete fixings, treat the tension side of the concrete installation as unverified; the shear check passes, the tension check does not yet exist.
- This is a concept-stage (E0) basis. It is not a certified structural design and has not been physically tested.

## Installation and commissioning (competent person)

The wall fixing is the part whose failure hurts someone. A competent person — one who can identify the wall type, locate studs, and drill and fasten into masonry or concrete — must:

1. Identify the wall type and confirm sound condition.
2. For timber frame: locate ≥2 studs, fix the wall cleat with lag/heavy structural screws per S5, into stud centre (S6 warns that off-centre screws "blow out the side and weaken the wall stud").
3. For masonry/concrete: drill and fix concrete screws per S2's embedment and the 25% SWL rule; confirm the substrate is sound grouted block or solid concrete, not hollow block (which is excluded for this load).
4. Hang the cabinet on the cleat, confirm it seats fully and does not rock.
5. Apply the proof load (the stated contents, or heavier if confirmed) and hold before service.
6. Record the wall type, fixing method and proof-load result for the maintenance record.
