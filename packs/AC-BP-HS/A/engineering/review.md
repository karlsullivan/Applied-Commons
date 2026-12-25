# Review record

**Status: the basis has been reviewed three times (2026-12-22, 2026-12-23, 2026-12-25) and sent back each time; the maintainer has been told; a third redraft from published dimensions is queued (job 2606).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

### Basis redraft, as returned by draft job 2418

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md, design/parameters.json |
| Date | 2026-12-23 |
| Recommendation (approve, revise, reject) | revise: two findings; the second and last redraft before the maintainer decides |

Settled since the first review: the seated load (100 kg, factor 2.0) is a requirement; the tipping case that cannot occur is replaced by sitting down at the seat end, mounting from one side and the clamp letting go; "self-energising" is dropped; legs are cut to the user; C24 softwood, European hardwood and a screw specification are named; an overall length is given.

Findings that must be settled:

1. **The clamp cannot close as dimensioned** (finding 1 of the first review, still open). The bridge top is 190 above the seat, the pivot 200 above the bridge top and the head face 100 above the pivot, so the head sits 300 above the bridge and never meets the work. The foot bar, 350 below the pivot, hangs 40 above seat height, where a seated foot cannot press it. A second "treadle pivot" 120 above the floor has nothing connecting it to the arms. The redraft is asked for one mechanism, a coordinate table in one side-elevation frame and a table of checks worked from those coordinates (pivot below the head contact, foot bar 100 to 250 above the floor and within reach, travel, lever ratio).
2. **The cross-section does not hold together** (new, from how finding 4 was settled). A seat one board 95 wide "sliding between two rails", a frame 390 wide and a bridge 330 wide: the board does not reach the rails, 95 mm is too narrow to sit on and 390 too wide to sit astride. The redraft is asked for one end view by coordinates, a seat at least 180 wide, no more than 250 across where the thighs pass, and which members carry the seated load.

Smaller point: the clamp force acts on both faces of the work, head and bridge, and both resist the pull; counting one face is a reserve, not a correction of double counting. With both, the stated 490 N against 500 N shortfall goes.

Not checked in this review: the source quotations against the sources; the anthropometric figures.

The reviewer set the form of the geometry the redraft must give (the coordinate frame and the checks). A later review of that geometry by this reviewer is not independent of it.

### Second basis redraft, as returned by draft job 2440

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md |
| Date | 2026-12-25 |
| Recommendation (approve, revise, reject) | revise: the clamp is redesigned as a linkage that does not suit the user; reported to the maintainer |

Settled since the second review: the cross-section holds together (a seat 190 wide on two rails, 250 across where the thighs pass); friction is counted on both faces of the work; the geometry is given as coordinates with a check table.

1. **The clamp is now a two-lever linkage that no published shaving horse uses, and it does not work for the person on it.** The bridge is a bar across the bench with the clamp 860 mm ahead of the seat's front edge, out of reach for drawknife work. The treadle is pressed down 410 mm ahead of the seat, so the foot force is carried by the user's weight and no longer balances the pull. The 753 mm link runs where the user's lower legs are. The post that carries the jaw pivot is not described.
2. **The design forces are above what people are measured to give.** A 400 N foot force held through the work and a 250 N pull, against a 5th percentile seated leg push of 261 N and a mean two-handed pull of 176 N in the literature now recorded.

Why three drafts failed at the same place: each had to invent the mechanism's geometry, with no published dimensions in the record. The literature asked on 2026-12-23 has since returned dimensions of six published horses and measured push and pull forces. The third redraft is asked for the form those horses share (one swing arm between two rails on one pin, a head above, a foot bar below pushed forward, the work on a sloping bridge), with each main dimension beside the published figure it follows. The published figures are used as facts; no plan's drawing or cut list is copied.

The reviewer set the form the third redraft must take. A later review of it by this reviewer is not independent of that choice.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
