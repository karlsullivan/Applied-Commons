# Review record

**Status: the basis was passed on with conditions on 2026-12-23; the model was sent back on 2026-12-25 and its redraft accepted on 2026-12-26; the calculations are queued again (job 2628).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
