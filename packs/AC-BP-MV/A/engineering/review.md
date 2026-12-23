# Review record

**Status: the basis stage was reviewed on 2026-12-23 and sent back for a redraft.** Nothing in this revision is released, built or tested, and the pack has not had its independent review before release.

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

## Required before release

1. Deterministic checks pass on the exact revision being released.
2. Independent review of the whole pack by a reviewer that is not the generating run.
3. The maintainer accepts or rejects that review and grants package maturity.
