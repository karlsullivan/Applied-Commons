# Review record

**Status: the basis stage was reviewed on 2026-12-22 and sent back for a redraft.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis, as returned by draft job 2371

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md, design/parameters.json, sources/sources.md, ATTRIBUTION.md |
| Date | 2026-12-22 |
| Recommendation (approve, revise, reject) | revise: five findings to settle before the calculations stage |

Findings that must be settled:

1. **The mechanism is not pinned down.** The basis says "a foot-operated pivoting head whose two V-notched jaws close on the workpiece" and gives a lever ratio, but not which shaving horse this is: a single swinging arm through a slot in the bench, or two side arms with a crossbar. The work platform (bridge) the head presses the work onto, its height and slope, the arm's length above and below the pivot, and where the pivot sits along the bench are not given. The drawings stage cannot be generated from these parameters.
2. **The main load is missing.** A person sits on this bench. There is no design user mass and nothing to check the seat, the legs and their joints against.
3. **The tipping check tests a force that does not occur.** The drawknife pull and the foot push are both reacted through the user's body, so no net horizontal force acts on the bench. The cases that do occur are sitting down at the end of the seat or mounting from one side, and the clamp letting go under a hard pull.
4. **The seat plank arithmetic does not work.** Two 45 x 95 mm boards make 190 x 45 mm or 95 x 90 mm, not 190 x 90 mm.
5. **"Self-energising" is claimed of the head**, but the quoted source describes the user's legs pushing harder as the pull rises. The hold arithmetic does not say whether friction is counted at one contact face or two.

Smaller points: seat height by shims in 25 mm steps where the legs could be cut to the user; North American timbers named where the other packs use C24 softwood and European hardwoods; "wood screws or nails" in place of a screw specification; two malformed rows in the parameters table; no published figure behind the foot force and pull assumptions; no overall length.

What holds and should be kept: assumptions are marked as assumptions; no price, measurement or test result is invented; sources that could not be trusted were rejected and named; each source has its licence; the commissioning tests are stated as tests not yet run.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
