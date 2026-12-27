# Review record

**Status: the model stage (draft job 2604) was reviewed by AC's worker (pack review 19: revise); the basis stage is being redrafted on its findings.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
