# Review record

**Status: blocked: the basis stage (draft job 2679) was reviewed by Mistral (pack review 22: revise); the basis stage has had 4 substantive rejections (a correction, a root-cause revision and a reassessment did not settle them), so it takes no development place; diagnosis: its reviews kept finding fault in design-basis.md (2 reviews); its newest draft says: Requirement wording to correct: the requirements list a '>=500 N frictional hold (two clamping faces)' AND a separate '250 N drawknife pull' as if the latter demanded 500 N of normal force. It does not: with mu = 0.5 and two faces the 250 N tangential pull needs only 250 N of normal force, and the 500 N frictional hold is already a margin above it. The prior draft's 506 N foot force at the 60 mm p.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

### Basis stage, as returned by draft job 2679: pack review 22

| Field | Value |
|---|---|
| Reviewer identity and type | Mistral 5 Nano (mistral5-nano, reasoning effort low; one request with the pack's files, no web access): a different model from the drafting run, in the daily review window (pack-review job 2932); queued by the pipeline |
| Scope | the basis stage's files, read against the stages drafted before it |
| Date | 2026-12-27 |
| Recommendation (approve, revise, reject) | revise |

Stage review by Mistral 5 Nano: verdict revise, 9 findings (0 critical, 7 major, 2 minor). Must change: The basis requires the clamp to hold without continuous foot effort and claims self-locking by friction and geometry, but the mechanism has no latch, brake, or over-centre feature and no zero-foot-force static analysis. The force model requires positive foot force to generate clamp force; work-face friction resists tangential slip but cannot itself create normal clamping force. The jaw-closure check constrains only head height, not whether the jaw contacts the workpiece over the bridge. As the jaw closes, its head moves far forward of the named bridge-top point: at the 60 mm gap H is at x=1270 versus bridge_top x=1180, and at the 30 mm gap H is at x=1240. Thus the published check does not demonstrate clamping contact at the working thicknesses. The stated seat width cannot fit between the stated rails. The seat spans y=-95 to +95 mm, while the rail inner faces are at y=-80 and +80 mm, leaving only 160 mm clear. The seat therefore overlaps each rail by 15 mm in y if placed between them as described.

1. (major), design-basis.md design-basis.md — Requirements (Safety requirements) and Safety controls: The basis requires the clamp to hold without continuous foot effort and claims self-locking by friction and geometry, but the mechanism has no latch, brake, or over-centre feature and no zero-foot-force static analysis. The force model requires positive foot force to generate clamp force; work-face friction resists tangential slip but cannot itself create normal clamping force. Evidence: design-basis.md states 'hold without continuous foot effort' and 'hold requires no static foot force once set', while its force model is foot force = hold_normal / (eta x MA) and its check table requires 239–304 N at the four states. design/parameters.json mechanism lists only two levers and one pinned link, with no retention member. Suggested: Add and dimension a positive retention feature with a defined release action, or remove the self-locking requirement and require continuous foot pressure. Verify the chosen arrangement with a zero-foot-force static load case before relying on it.

2. (major), design/parameters.json design/parameters.json — coordinate_table and governing bridge dimensions: The jaw-closure check constrains only head height, not whether the jaw contacts the workpiece over the bridge. As the jaw closes, its head moves far forward of the named bridge-top point: at the 60 mm gap H is at x=1270 versus bridge_top x=1180, and at the 30 mm gap H is at x=1240. Thus the published check does not demonstrate clamping contact at the working thicknesses. Evidence: coordinate_table gives bridge_top=(1180,610), gap_60mm head=(1270,670), gap_30mm head=(1240,640), and bottom_5mm head=(1188.4,615). design-basis.md 'Jaw closure check' checks only z=610+t and link closure. Suggested: Define the bridge-top extent and jaw contact patch, then revise the geometry or closure check so the workpiece is supported by the bridge and contacted by the jaw at every working thickness, including x-alignment and contact-patch overlap.

3. (major), design/parameters.json design/parameters.json — governing and cross_section_y seat/rail dimensions: The stated seat width cannot fit between the stated rails. The seat spans y=-95 to +95 mm, while the rail inner faces are at y=-80 and +80 mm, leaving only 160 mm clear. The seat therefore overlaps each rail by 15 mm in y if placed between them as described. Evidence: governing seat_width=190 and rail_section_thickness=45; rail_centreline_y=102.5 gives inner faces at +/-80 mm. cross_section_y gives seat_y_min=-95, seat_y_max=95, rail_left_y_max=-80, and rail_right_y_min=80. ATTRIBUTION.md describes the seat boards as between the rails. Suggested: Reconcile the cross-section: move the rail centrelines to at least +/-117.5 mm for the 190 mm seat, reduce/reconfigure the seat to fit within 160 mm, or change the arrangement to seat-on-rails and revise the description. Update the thigh-passage dimensions consistently.

4. (major), design/parameters.json design/parameters.json — cross_section_y foot and treadle members: The user's feet are assigned to y=-240 and +240 mm, but the only treadle member is a central lever at y=0. No foot-pad crossbar or other member connects those foot positions to the central lever, so the foot forces have no defined load path. Evidence: cross_section_y gives foot_left_y=-240 and foot_right_y=240, but members contains only 'connecting link' y=0, 'jaw lever' y=0, and 'treadle lever' y=0. design-basis.md says both feet are on the foot pad. Suggested: Add the treadle crossbar/foot-pad geometry and its connection to the y=0 lever, including its y extents in the member list and interference checks.

5. (major), design-basis.md design-basis.md — Verified check table and Assumptions: Seated reachability is asserted without a reach envelope or an anthropometric leg/foot-reach calculation. The cited S8/S9 material supports seat or popliteal height, not whether the foot pad positions are reachable from the seated posture. Evidence: design-basis.md claims the pad x=664–780 mm is within seated reach, but gives no reach limit. The seat front is x=380 mm, so the pad is approximately 284–400 mm forward of the seat front. sources/sources.md describes S8/S9 only as seat-height anthropometry. Suggested: Add a seated hip/knee/foot reach model with cited limits and check both the open and closed foot-pad positions, or mark reachability as unverified and gate it before the geometry is used downstream.

6. (major), design-basis.md design-basis.md — Link path and cross-section: The leg-clearance verification uses the wrong direction and does not demonstrate clearance. It says the link at x>=425 mm is behind the user's shins, but x increases toward the bridge and the seat front is x=380 mm; the link is therefore forward of the seat front, in the leg/foot region. Evidence: design-basis.md gives seat front x=380 mm, link x>=425 mm, and foot-pad x=663.8–779.6 mm. parameters.json defines x as increasing toward the bridge, so x>=425 is ahead of, not behind, the seat front. Suggested: Correct the clearance statement and provide a seated leg/shin envelope showing that the y=0 link clears it throughout the stroke, or relocate/guard the link and reassess the interference.

7. (major), design/parameters.json design/parameters.json — assumptions_to_check friction entry: The central friction assumption is inconsistent between files: parameters.json describes mu=0.5 as hardwood on wet hardwood, while design-basis.md assumes mu=0.5 for dry timber-on-timber and specifies a dry operating environment. The friction-face pairing is also listed as unresolved. Evidence: parameters.json assumptions_to_check says 'friction coefficient mu = 0.5 (hardwood on wet hardwood)'; design-basis.md Requirements and Assumptions say dry mu=0.5, Limits of use say wet or oily faces reduce mu, and Gaps / open items says the face pairing is not fixed. Suggested: Select and state one actual face pairing and environment consistently in both files, or mark the friction parameter unresolved and prevent it from being used for final force calculations until the slip test.

8. (minor), design-basis.md design-basis.md — Safety controls, treadle/link pinch-point row: The verification column says the shroud is specified in parameters.json, but no shroud member or geometry is present there; the Gaps section says the shroud is only recommended and its form is left to a later stage. Evidence: design-basis.md Safety controls says 'Shroud specified in parameters.json'; parameters.json cross_section_y members lists only connecting link, jaw lever, and treadle lever. design-basis.md Gaps / open items calls the shroud recommended. Suggested: Either add the shroud parameter/member now or correct the verification claim and keep pinch guarding explicitly open rather than presenting it as specified.

9. (minor), design-basis.md design-basis.md — Requirements and Design parameters citations: Several citations do not support the figures attributed to them: mu=0.5 and eta=0.7 cite S8, which is anthropometry, and the cost row cites supplier prices from S5–S7 although those sources provide no prices. Evidence: design-basis.md cites '(assumed — S8)' for mu and eta and 'supplier prices (S5–S7)' for cost. sources/sources.md defines S8 as popliteal height, S5 as blade safety, and S6/S7 as build/plan references; manifest.json also records that no price source was retrieved. Suggested: Remove the S8 citation from mu and eta and label them as unsourced assumptions; remove the supplier-price citation and identify the cost target as an unsourced estimate unless an actual supplier source is retrieved.

Not checked in this review: sources, standards clauses and prices: this review had no web access; calculations: re-done by hand from the files, not run.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
