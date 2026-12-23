# Review record

**Status: the basis stage was reviewed on 2026-12-23 and passed to the calculations stage with seven conditions that stage must settle.** Nothing in this revision is released, built or tested, the conditions are open, and the pack has not had its independent review before release.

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

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
