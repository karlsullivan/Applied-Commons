# Review record

**Status: the basis was passed on with conditions on 2026-12-23; the model was reviewed on 2026-12-25 and accepted with one requirement restated; the calculations are queued (job 2605).** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

## Stage reviews

### Basis, as returned by draft job 2370

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md |
| Date | 2026-12-23 |
| Recommendation (approve, revise, reject) | revise: five findings |

This draft was not published when it returned: its section headings are numbered ("## 3. Requirements") and the pack checker reads them by name, so the export refused it.

Findings that must be settled:

1. **Headings** as the template has them, without numbers.
2. **The vise is described the wrong way round and its holes cannot take the rod.** A Moxon vise has a rear jaw fixed to the bench, two screws held in it, and a front jaw pressed onto the work by a nut or handle on each screw. The draft has a "fixed jaw screw at the front" and a "clamp screw at the rear", rods pressed into the front jaw, 13 mm clearance holes for a 19 mm rod, and "rails/body" boards with no stated job.
3. **The jaw is shorter than the screw spacing**: jaws 300 long, rods 457 apart, work up to 300 wide between them.
4. **Inch-size rod, lag screws, Douglas fir and dollar prices** where the other packs use metric stock sold in Europe.
5. **The clamp-force test cannot be done as written**: a luggage scale reads to about 0.5 kN and cannot be put in line with a clamp force; and 2.4 kN from one screw is given as "1.5 to 2.5 kN total" from two.

What holds and should be kept: the scope; the torque-to-force arithmetic (9 N m / (0.20 x 0.019 m) = 2.4 kN) with its factor marked as an assumption; the rule that the vise is fixed to the bench before any load, with its tests; the assumptions list and the limits of use.

Not checked in this review: design/parameters.json; the source quotations against the sources.

### Basis redraft, as returned by draft job 2441

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design-basis.md |
| Date | 2026-12-23 |
| Recommendation (approve, revise, reject) | approve to proceed to the model stage, with conditions; the basis text is corrected when the model and the calculations are accepted |

Settled since the first review: the headings are the template's; the vise is described as it is (a rear jaw fixed to the bench with the two screws held in it, a front jaw pressed on by a nut on each screw, holes larger than the screw); one set of dimensions (screws 360 apart, 340 clear, jaws 500 long, opening 100); M20 rod, ISO nuts and washers, C24 or European hardwood; a holding test in place of the luggage scale.

Errors in the basis as it stands, each a condition on a later stage:

1. **The holding test load is five times too small.** "49 N per kilogram" makes 10 kg stand for 490 N; 10 kg is 98 N. The 450 N the vise must resist is about 46 kg. For the calculations stage.
2. **The washer bearing check is wrong three ways.** It puts the force of both screws (4500 N) on one washer, takes the washer's bearing area as 763 mm2 where it is 729, and compares with 12 N/mm2 where C24 compression across the grain is 2.5 N/mm2 (EN 338; the calculation library's value). Done properly, 2250 N on 729 mm2 is 3.1 N/mm2: more than C24 allows, so softwood jaws need a larger washer. For the calculations stage.
3. **Where the vise sits is contradictory.** The coordinates put the jaws above the bench top; the fixing puts the rear carrier against the bench's front edge. For the model stage.
4. **The parts are not one list**: a rear carrier 50 thick and 60 thick; a front carrier and a separate "front jaw". For the model stage.
5. **The screw is 530 long by an unexplained 245 mm margin**, to be made from two rods and a coupler; and the 200 mm overhang limit is reached by the jaws alone at maximum opening, before nuts and screw ends. For the model stage.
6. EN 338 is cited as [S1], which is another source.

The arithmetic in the basis prose is where the errors are: the checks belong in the calculations stage, done with the calculation library.

Not checked in this review: design/parameters.json, sources/sources.md and ATTRIBUTION.md; the source quotations against the sources.

### Model, as returned by draft job 2453

| Field | Value |
|---|---|
| Reviewer identity and type | Claude (claude-fable-5-2), an AI reviewer that is not the drafting run |
| Scope | design/model.json and the files the model tool derives from it |
| Date | 2026-12-25 |
| Recommendation (approve, revise, reject) | approve to proceed to calculations; the overhang limit is restated by this review |

The model settles the four conditions set on it. The vise hangs on the bench's front edge with the jaw tops level with the bench top. The carriers are the jaws; there are no separate jaw faces. Each screw is 250 mm, worked from the stack (50 + 100 + 50 + 3 + 16 + 30), in place of the basis's 530 mm and its coupler. Twelve checks pass.

**Check C10 fails as it should**: the screws are held in the rear jaw, so their tips stand 249 mm past the bench edge at every opening, against the basis's 200 mm limit. The opening and the jaw thickness are fixed by the duty, so the limit changes: **nothing projects more than 250 mm past the bench's front edge, hardware included.** The calculations check the bench against tipping at that limit.

Carried to the calculations: the holding test mass (450 N is about 46 kg, not 10 kg); the washer bearing on C24 across the grain; the clamp force a user can apply with the chosen handle, from published nut factors and hand torques, where the basis takes only the force the work needs; the jaws in bending for a narrow workpiece; the two coach screws into the bench rail.

design-basis.md still contradicts the model where the model's gaps say so (the placement datum, the 60 mm carrier, the separate front jaw, the 530 mm screw, the 200 mm limit, the costed jaw faces). It is corrected when the calculations are accepted.

Not checked in this review: the standard washer and nut sizes the model carries; the bench reference dimensions against AC-BP-WB.

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
