# Review record

**Status: the basis stage (draft job 2440) was reviewed by AC's worker (pack review 18: revise); the basis stage is being redrafted on its findings (third rejection: the reference design and its assumptions are reassessed).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

### Basis stage, as returned by draft job 2440: pack review 18

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker (pack-review job 2636): a run of AC's worker that is not the drafting run, on the same model; queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

The basis stage is under-dimensioned and internally inconsistent. The linkage cannot be built because link points T and K have no coordinates or angular offsets, and the two valid closure branches (tail behind vs forward of pivot P) are not distinguished. The 'bottoms at 5 mm' point is geometrically impossible with the stated arm radius. The mechanical advantage claim (1.79) is not reproducible from the basis's own coordinate table, so the clamp-force and hold-criterion checks that depend on it are unverified. Several checks cite values not in the table or are tautological. The basis must be revised to add T/K coordinates, correct the bottom point, and reconcile the check-table arithmetic before the calculations stage builds on it.

1. (blocker), design-basis.md Mechanism section; coordinate table in design/parameters.json: The link points T (jaw tail, |PT|=100) and K (treadle link point, |QK|=120) have no coordinates or angular offsets given anywhere in the basis. The mechanism text gives the arm lengths and the link length L=752.7 but never specifies where T and K sit relative to their pivots P=(1150,760) and Q=(560,190). An independent closure solve (requiring |TK|=L at both the open and 30mm states) finds two valid (phi, chi) branches: one with the tail behind pivot P and one forward. The basis states 'the head and tail are both forward of P' but does not pin the angles, so the intended branch is ambiguous and the linkage cannot be fabricated or its mechanical advantage reproduced from the stated parameters. Suggested: Add explicit (x, z) coordinates for T and K to the coordinate table, or state the angular offsets that fix their positions relative to P and Q. Specify which closure branch is intended (tail forward or behind P) and make the 'both forward of P' statement consistent with the chosen branch.

2. (blocker), design-basis.md Coordinate table, row 'Head closed (bottoms at 5 mm)': The point 'Head closed (bottoms at 5 mm)' is listed as (1231, 615). Distance from jaw pivot P=(1150,760) to (1231,615) is 166.1 mm, but the head arm |PH| is stated as 150 mm. The other three head points (open 1291,709; 60mm 1270,670; 30mm 1240,640) all lie exactly on r=150.0 from P. The bottom state is therefore geometrically impossible with the stated arm radius: either the arm is ~166 mm or the bottom coordinate is wrong. (At z=615 the r=150 circle gives x=1188.4, not 1231.) Suggested: Either correct the head arm radius to ~166 mm and update every derived value, or correct the bottom coordinate to lie on the r=150 circle (z=615 corresponds to x=1188.4). Re-derive the stroke and check-table values after the correction.

3. (blocker), design-basis.md Check table, checks 5, 6, 7: Check 5 claims 'Foot pad does not reach floor (closed): min z = 28 above floor', but the coordinate table's lowest foot z is 92 (foot_pad_closed_on_30 at z=92); the value 28 appears nowhere in the table. Check 6 claims 'Head stroke open to bottom: 709 to ~615 = ~69 mm', but 709-615 = 94 mm, not 69 (69 is the open-to-30mm stroke, 709-640). Check 7 repeats the same fabricated foot travel (170 to 28) to assert monotonic press direction. These checks cite values not present in the data, so they do not verify what they claim. Suggested: Correct check 5 to cite the actual foot min z from the table (92 mm, or re-derive after fixing T/K and the bottom point). Correct check 6 to cite the correct stroke (94 mm open-to-bottom, or relabel as the 69 mm open-to-30mm working stroke). Re-derive check 7 from the corrected travel.

4. (major), design-basis.md Check table, checks 8-12; Assumptions section: Check 8 claims MA=1.79 at 30mm 'from the linkage solver', but this is not reproducible from the basis's own data because T/K are unknown. Measuring the basis's own definition (MA = |dFoot_z/dHead_z|) against its own coordinate table gives a secant foot/head ratio of 78/69 = 1.13 over the open-to-30mm stroke, not 1.79. Checks 9 and 12 ('clamp force = 400 x 1.79 x 0.7 = 500 N'; 'foot force = 500/(2 x 0.5 x 1.79 x 0.7) = 400 N') are tautological: they just restate the claimed MA arithmetically and do not verify it. The hold criterion's 'met, no shortfall' status rests entirely on the unverifiable MA. If the true MA is nearer 1.13, the foot force for a 500 N hold rises to roughly 650 N, above the 450 N limit, and the criterion would fail. Suggested: After adding T/K coordinates and correcting the bottom point, re-derive the MA from the linkage and redo checks 8-12. If the corrected MA is materially below 1.79, either accept a higher foot force, raise the 450 N limit with justification, reduce the required hold, or re-optimise the linkage so the hold criterion is actually met.

5. (major), design-basis.md Mechanism section; cross-section; coordinate table: The basis asserts the link runs between T and K but never describes the link's path through the frame. On the forward closure branch the link spans roughly x=634..1187 at z=95..667, which passes through the region under and ahead of the seat where a seated user's lower legs are (the cross-section places the user's feet at y=+/-240 and the seat front at x=380). The basis does not mention the link path, so any interference with the user's legs, or the need for a guard, is unaddressed. The cross-section table also does not list the link as a member. Suggested: Document the link's swept path in the side elevation and cross-section. Assess whether it intersects the user's legs when seated astride; if it does, reroute the link, add a guard, or justify why the path is safe. Add the link to the cross-section member table.

6. (minor), design-basis.md Governing parameters table, line 82; check table check 6: The governing-parameters table lists 'Clamp head stroke (open to 5 mm): 69 mm', but the coordinate table shows head z going from 709 (open) to 615 (5mm-bottom), a stroke of 94 mm. The 69 mm figure is the open-to-30mm stroke. The parameter table and the coordinate table disagree. Suggested: Correct the parameter table to the actual open-to-bottom stroke (94 mm) or relabel the 69 mm value as the open-to-30mm working stroke.

7. (minor), design-basis.md Check table, checks 2 and 3: Check 2 ('head meets bridge on 30 mm work: 640-610 = 30') and check 3 ('on 60 mm work: 670-610 = 60') are tautological: they subtract the bridge top (610) from the head z-coordinate and confirm the result equals the workpiece thickness. This only shows the coordinate table is consistent with the bridge height; it does not verify that the jaw geometry can close on a workpiece of that thickness (i.e. that the linkage can reach the required jaw angle). Suggested: Replace checks 2-3 with a geometric closure check: for a given workpiece thickness, solve the jaw angle that places the head at z=610+thickness, then confirm the linkage can drive the jaw to that angle from the foot input.

8. (note), design-basis.md Mechanism section: The basis states foot-down drives head-down '(verified monotonic, see below)', but the check table contains no press-direction monotonicity check. An independent trace on the forward branch confirms press direction is monotonic over the working stroke (open to 5mm-bottom), but the basis does not show this verification, so the claim is asserted rather than demonstrated. Suggested: Add a press-direction monotonicity check to the check table: trace foot z and head z over the full stroke and confirm foot-down always drives head-down, documenting any point where monotonicity breaks.

Not checked in this review: Structural calculations (frame, seat, bridge, legs): not in the basis stage; drafted in a later stage.; Bill of materials, cut list, stock plan: not drafted yet.; Assembly instructions, operating guide, risk assessment: not drafted yet.; Acceptance tests on a physical prototype: criteria are stated but no prototype exists.; Fastener capacities (M12 8.8 bolt, ISO 8.8 screws): marked supplier-declared; no declared values given.; Cost estimate (<= EUR 150): marked supplier-declared; no quoted prices.; The ergonomic force figures (261 N seated leg push, 176 N drawknife pull) appear only in the prior reviewer's engineering/review.md without a verifiable source and are not in the basis or related_knowledge; they were not adopted as findings here..

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
