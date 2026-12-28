# Review record

**Status: the basis stage (draft job 3296) was reviewed by AC's worker (pack review 30: approve); the calculations stage is being drafted.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis, as returned by draft job 2372

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md, design/parameters.json |
| Date | 2026-12-23 |
| Recommendation (approve, revise, reject) | approve to proceed to calculations, with seven conditions; the basis text is corrected when the calculations are accepted |

What holds: one design is selected (an 18 mm plywood cabinet, 600 x 400 x 200 mm, on a 45 degree cleat, 20 kg of contents); the wall fixing is named as the part whose failure hurts someone and is given to a competent person with a proof load; assumptions are listed as assumptions; no price or test result is invented.

Conditions the calculations stage must settle (each is an error or a gap in the basis as it stands):

1. **The cabinet's own weight is missing.** The fixings are loaded with the 20 kg of contents only; the carcass, door and cleat add about 10 kg.
2. **The cleat engagement is wrong.** A cleat ripped at 45 degrees from 18 mm plywood engages over the panel thickness: an 18 mm vertical overlap on a 25 mm bevel, not "90 x sin 45 = 63.6 mm". The cleat itself is not checked (bearing, the plywood lip, its fixing to the back). No spacer strip is given at the bottom of the back, so the cabinet would not hang plumb.
3. **The doors are not decided.** One door or a pair, and whether tools hang on it. The stated load is "with its doors open", but the case of open doors carrying tools is not worked.
4. **The wall fixings rest on a maker's blog figure and on inch-size anchors.** Capacities are needed from declared values for metric fixings sold in Europe, for timber stud, concrete and solid masonry, and for perforated brick, lightweight block and aerated concrete or a plain statement that those walls are not covered. Grouted block fails in the basis only because the whole pull-out is put on one of six screws, and is then listed as acceptable.
5. **The proof load equals the working load.** A factor, a duration and a pass criterion are needed.
6. **design_calc.py is cited and is not a pack file.**
7. **Pounds, inches and psi** where the other packs use millimetres, newtons and kilograms.

Not checked in this review: the source quotations against the sources; the plywood strength values against the manufacturer's table.

### Model, as returned by draft job 2452

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design/model.json and the files the model tool derives from it |
| Date | 2026-12-25 |
| Recommendation (approve, revise, reject) | revise: three findings; a redraft is queued (job 2604) |

The tool's checks all pass and it found nothing, because the checks were written to the placement drawn. The placement is wrong at the joint that matters.

1. **The cleat pair is drawn so that nothing hooks.** The cabinet cleat is inside the back panel, lower than the wall cleat, and touches it face to face. Both cleats belong in one layer between the wall and the back panel, the cabinet cleat above the wall cleat, their bevels overlapping by one panel thickness.
2. **The doors are the size of the opening but stand in front of the carcass.** Overlay or inset is not decided, and no hinge is named or placed.
3. **The wall fixings are 300 mm apart**, which reaches two studs at neither 400 nor 600 mm centres. The wall cleat's length and the fixing positions for each wall type are not given.

Also asked of the redraft: the screws that carry the load from the carcass into the back and from the back into the cabinet cleat as named points; a statement that the cabinet stands 218 mm from the wall (200 mm of cabinet and the 18 mm cleat layer).

What holds: the spacer strip at the bottom of the back; a pair of doors; the load point; every size taken from design/parameters.json. From the parts list the cabinet without contents is about 11 kg.

**Calculations (job 2442): no result.** The first run finished the work in four hours and handed back a reference to a file in place of the file text, which the queue refused; eleven further runs ended before handing anything back. Two causes are the pipeline's, not the worker's: a result of about 50,000 characters has to be pasted in one piece, and the review's condition 6 asked for the calculation library while the stage's instructions asked for a standard-library script and did not supply the library. The calculations are queued again when the model is accepted.

### Model redraft, as returned by draft job 2604

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design/model.json and the model report the tool derives from it |
| Date | 2026-12-26 |
| Recommendation (approve, revise, reject) | approve to proceed to calculations, with two points carried to them |

The redraft settles the five findings. Worked by the reviewer from the file, with the cabinet top at 1400: the cabinet cleat stands at z 1310 to 1400 and the wall cleat at 1238 to 1328, both in the 18 mm layer between the wall and the back panel, overlapping by 18 mm. The back panel is planted on the back edges of the carcass. Overlay doors of 299 x 400 each stand in front of the carcass with a 2 mm gap. The cabinet stands 218 mm from the wall. The wall cleat is 700 mm long and shows 50 mm at each side, so that studs at 600 mm centres are reached. Sixteen screws carry the load from the carcass into the back and from the back into the cabinet cleat, each a named point. Eighteen checks pass and the tool found nothing.

The placement of the cleats is the one the first model review prescribed. This review checks that it was followed; it is not independent of that choice.

Carried to the calculations:

1. **The wall fixings are close together.** Only 72 mm of the 90 mm wall cleat is full thickness, so the model puts two fixings in each stud 24 mm apart, and for masonry two rows of three 24 mm apart. The calculations check spacing and edge distances and state the layout or the cleat width that meets them; the model is corrected from that.
2. **Twelve screws through the back into the edges of the carcass panels and four through the back into the cabinet cleat carry everything in the cabinet.** Their size, and whether the joints are also glued, is for the calculations.

Not yet corrected in design-basis.md and design/parameters.json: the 63.6 mm cleat engagement, what the 200 mm depth includes, the mounting height. Check C18 is worded as the overlap of the two cleats; its expression tests the cabinet cleat only.

Not checked in this review: the hinge against a product; the drawing and CAD files the tool derived.

### Model stage, as returned by draft job 2604: pack review 19

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 2657): a run of AC's worker that is not the drafting run, on the same model; queued by the pipeline |
| Scope | the model stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

The model stage is geometrically sound and internally consistent, and the cited material and fixing values check out against live sources. However, two figures in design/parameters.json that determine the wall-fixing PASS/FAIL conclusions are not supported by any derivation in the pack: the 672 N dynamic pull-out (no derivation; the drawn 24 mm fixing-row spacing would imply a far larger tension if the moment were taken as a fixing couple) and the fixing load, which excludes the ~12.4 kg cabinet self-weight that the basis review already flagged. Neither is on the redraft's carry-to-calculations list, so the calculations stage could inherit them on trust. Fix or explicitly defer both, and address the check-quality, bevel-direction and moisture-limit points, before proceeding.

1. (major), design/parameters.json fixing_concrete.utilisation_pullout_dynamic / fixing_masonry_block.utilisation_pullout_dynamic (672 N dynamic pull-out): The 672 N dynamic pull-out drives the concrete utilisation (0.70) and the grouted-block FAIL (1.78), but no pack file derives it; design_calc.py is cited yet is not a pack file. The model places the two wall-cleat fixing rows only 24 mm apart (z 1262 and z 1286), so if the dynamic moment (47.1 N m) were resisted as a fixing tension couple the lever is 0.024 m and the pull-out would be ~1960 N, more than double the 954 N tension SWL. 672 N instead corresponds to a ~70 mm lever (the full-thickness cleat zone), i.e. an undocumented pivot/bearing assumption. The redraft review's carry-to-calculations list does not mention this figure. Suggested: In the calculations stage, derive the pull-out from the actual fixing geometry and an explicit bearing/pivot assumption (cleat-face bearing vs fixing couple), or remove the utilisation values until derived. Add 'derive or remove the 672 N pull-out' to the carry-to-calculations list so the next stage does not inherit it on trust.

2. (major), design/parameters.json duty.service_shear_N / duty.dynamic_load_N and fixing_concrete.utilisation_shear_dynamic (load case omits cabinet self-weight): The fixing load cases use only the 20 kg contents (196 N service, 392 N dynamic). The cabinet's own mass is ~12.4 kg (parts.csv areas x 12.2 kg/m2, recomputed: back 2.93, two sides 1.60, top/bottom/shelf 3.39, two doors 2.92, two cleats 1.54 = 12.37 kg), which the basis review (condition 1) already flagged as missing. Including it, the dynamic shear at the fixings is ~635 N against the 801 N shear SWL (utilisation ~0.79, not 0.49) and the pull-out moment rises correspondingly. The redraft review notes the ~11 kg mass but does not carry the self-weight correction to the calculations stage. Suggested: Add the cabinet self-weight to the service and dynamic load cases in parameters.json/design-basis.md, or explicitly defer the load-case correction to the calculations stage with a flag, before the fixing utilisations are relied on.

3. (minor), design/model.json checks C10, C12, C15, C18, C11: Several deterministic checks cannot fail: C10/C12/C15 compare named points to their own defining expressions (tautological), C18 is worded as the overlap of the two cleats but its expression tests only screw-c1 (the cabinet cleat), and C11 samples 6 of the 12 carcass-to-back fixings. A check that compares a value with itself or with a constant proves nothing. Suggested: Make the placement checks independent of the expressions that define the points so they can actually fail; word C18 to test the cabinet-cleat/wall-cleat overlap as stated and have the expression do so; test all 12 fixings, not a sample.

4. (minor), design/model.json cleat bevel orientation (wall cleat top edge): The model gives the cleat placement and the 45 degree bevel but does not state which corner of the 18 mm thickness is removed on the wall cleat's top edge (or equivalently the hand of the bevel). A reversed cut would push the cabinet away from the wall instead of hooking, and the geometry as placed would still 'pass' the overlap check. Suggested: State the bevel direction (which face of the thickness is beveled, and the resulting hook sense) in the model or in the drawing stage so fabrication cannot reverse the cut.

5. (minor), design-basis.md cleat engagement (63.6 mm): The stated 63.6 mm 'engagement' is the bevel-face length (90 x sin 45), not the vertical bearing overlap, which equals the panel thickness (18 mm). The model does not use the 63.6 mm figure. The basis review (condition 2) and the redraft review both already record this as uncorrected. Suggested: Correct the engagement to the 18 mm vertical overlap when the basis text is revised at calculations acceptance.

6. (note), design-basis.md limits of use / environment: The pack does not state a dry-interior limit. Related knowledge (Applied Commons findings 2930/2931 on modular workshop storage) documents moisture and condensation as the dominant durability failure mode for workshop storage; 18 mm birch plywood will swell and delaminate in a damp or unheated shop, degrading the carcass and the cleat bearing. Suggested: Add a dry-interior-only limit to the limits of use, and note that the pack does not cover damp or external locations.

Not checked in this review: Hinge selection against a specific product (prior review also did not check it).; The derived drawing/CAD artifacts (model.stl, SVG, model.scad) - listed in the manifest as later-stage outputs, not present in this revision's text files.; The proof-load commissioning procedure (commissioning/operation stage not drafted).; Actual tool weights - the 20 kg contents load is an unsourced assumption flagged in the basis.; Wall types beyond timber stud, concrete and grouted block (perforated brick, lightweight block, aerated concrete are stated as not covered).; Cost and price claims (costs stage not drafted; no prices stated)..

### Basis stage, as returned by draft job 2680: pack review 25

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 2682): a run of AC's worker that is not the drafting run, on the same model; queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

revise: correct the back-panel material-direction mislabel (major - the check uses the b-direction value 40.2 MPa while labelling it fm,a, whose true value is 34.1 MPa) and the two minor items (self-weight breakdown omits spacer strip P11; the governing timber capacity is a blog figure, not a declared-capacity metric fixing) before the calculations stage builds on design/parameters.json. No blocker; the pack is not unsafe or unworkable.

1. (major), design/parameters.json carcass_check.back_panel_characteristic_fm_a_MPa (and sources/sources.md S4 verbatim quote): The back-panel bending check sets the characteristic strength to 40.2 MPa and cites it as 'Metsa Wood 18 mm standard lay-up fm a-direction (S4)'. The live Metsa table (18 mm standard lay-up row) gives fm,a = 34.1 and fm,b = 40.2 N/mm2, so 40.2 is the b-direction (cross-grain) value, not the a-direction value. sources/sources.md repeats the error, listing 'fm 40.2 / 34.1 N/mm2 (a/b)' with the order reversed. The back-panel grain/span direction is itself an unstated assumption: a 600 x 400 back panel bent over 300 mm batten supports has its span direction set by the carcass layout, and the check must use the characteristic strength for that actual direction. The carcass is still not the weak link either way (corrected utilisation against fm,a = 34.1 is 0.008, still << 1), but the record stat Suggested: State the back-panel grain/span direction explicitly, then use the matching Metsa value (34.1 MPa for a-direction, 40.2 MPa for b-direction) in carcass_check.back_panel_characteristic_fm_a_MPa; correct the fm a/b ordering in sources/sources.md so the verbatim quote matches the publisher table.

2. (minor), design/parameters.json duty.cabinet_self_weight (breakdown vs design/parts.csv part P11): cabinet_self_weight = 12.37 kg carries a documented breakdown (back 2.93, two sides 1.60, top/bottom/shelf 3.39, two doors 2.92, two cleats 1.54) that sums to 12.38 kg and matches the stated total. But parts.csv lists an eleventh part, P11 'Spacer strip (hangs plumb)' at 600 x 18 x 18 mm (~0.13 kg at 12.2 kg/m2), which appears in neither the breakdown nor the 12.37 kg total. The self-weight figure therefore does not reconcile to the cut list it claims to be computed from. The omission is small (~1%) and conservative for the load cases, but it is a real parts-list-vs-weight mismatch. Suggested: Either add the spacer strip to the breakdown and the 12.37 kg total, or state explicitly that P11 is excluded from the self-weight figure and why.

3. (minor), design/parameters.json fixing_timber_frame.cleat_shear_capacity_lower_bound_N: The governing timber-frame case (635 N dynamic shear against a 712 N lower-bound cleat capacity = 0.89 utilisation) is arithmetic on a single lower-bound figure quoted from a public US DIY article ('each lag into a wood stud at around 80-100 lb'), not a declared-capacity fixing. House conventions require metric stock and fixings with declared capacities (C24/ISO, European Technical Assessment or a manufacturer's declared load). sources/sources.md correctly flags the article as non-standard guidance, and the thin 0.89 margin is disclosed, but the pack does not state what the calculations stage must resolve to turn this into a verified margin. Suggested: At the calculations stage, replace the blog-derived 712 N with a declared-capacity metric fixing appropriate to the actual lag/screw and substrate, state the partial factors, and build the bearing/pivot fixing model (the same re-derivation already required for the withdrawn 672 N pull-out) so the 0.89 becomes a modelled margin rather than a number 

Not checked in this review: S1 (OSHA 1910.176), S2 (Tapcon performance tables), S3 (NCMA TEK 12-3C) and S6 (Krovel) primary documents were not independently re-fetched; I relied on the pack's verbatim quotes for those and checked them for internal consistency only. The Metsa (S4) and Suburban Toolbox (S5) values are the two I re-retrieved and verified directly.; The pivot/bearing fixing model for the wall-cleat tension/pull-out case is deferred by the pack to the calculations stage; I could not verify the 0.89 timber utilisation or any tension utilisation as a modelled joint, only as single-line arithmetic.; The actual grain direction of the back panel in the built carcass (which sets whether fm,a or fm,b governs) depends on the final cut orientation and is not stated in the pack.; Physical buildability, fabrication tolerances and assembly were not tested; this is a basis-stage document review, and the calculations, materials, costs, build and operation stages are not yet drafted (per check_report), so their files are not findings..

### Basis stage, as returned by draft job 3296: pack review 30

| Field | Value |
|---|---|
| Reviewer identity and type | Claude Opus 5.5 (claude-opus-5-5) in the maintainer's Claude Code session, 2026-12-28, at the maintainer's request: a different model from the drafting run; the same brief and files as the Mistral review; no web access (pack-review job 3302); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-28 |
| Recommendation (approve, revise, reject) | approve |

Stage review by Claude Opus 5.5: verdict pass, 5 findings (0 critical, 0 major, 5 minor).

1. (minor), design-basis.md design-basis.md: The '24 mm fixing-row couple' premise is wrong: the couple is formed by the cabinet cleat and the bottom spacer P11, about 310 mm apart (model: cabinet cleat z 1310-1400, wall cleat 1238-1328, bottom 1000). The dynamic moment 76.5 N m gives about 247 N; the 45 degree bevel can add up to about 638 N outward on the wall cleat. Per fixing that is at most 160 N (4 timber fixings) or 106 N (6 concrete), against 954 N SWL tension for concrete. Evidence: model.json cleat and spacer positions; design-basis.md fixing section. Suggested: State this load path for the calculations stage (its two earlier attempts failed after 65 h).

2. (minor), design-basis.md design-basis.md: Fixings come from US sources (Tapcon 3/16 in, a DIY 712 N figure). Evidence: design-basis.md fixings and sources. Suggested: Use European fixings with declared capacities: HBS to ETA-11/0030 into timber (as in AC-BP-WB and AC-BP-ST) and a concrete screw with an ETA.

3. (minor), design-basis.md design-basis.md: The heading 'Grouted masonry block is NOT acceptable' contradicts the body and installation step 3, which accept grouted block. Evidence: design-basis.md wall types. Suggested: Make the heading say hollow block.

4. (minor), design-basis.md design-basis.md: A proof load equal to the service load shows no margin. Evidence: design-basis.md acceptance. Suggested: Proof at 1.5 x the service load or more.

5. (minor), design-basis.md design-basis.md: The back-panel '300 mm batten' bending check describes supports that do not exist and cannot fail. Evidence: design-basis.md back-panel check. Suggested: Replace it with checks of the cleat-to-back screw and glue shear and of the back-to-carcass joints.

Not checked in this review: sources, standards clauses and prices: this review had no web access; standard part sizes are quoted from the reviewer's knowledge and are to be confirmed against a supplier listing; calculations: re-done by hand from the files, not run.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
