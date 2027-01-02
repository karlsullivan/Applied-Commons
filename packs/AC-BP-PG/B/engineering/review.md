# Review record: AC-BP-PG

**Revision B has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - the light: strip output, losses, lux to plant light, evenness, needs of seedlings;
   - the heating cable: loop of four cores, resistance, heat in wet and dry sand, stuck thermostat;
   - the 24 V wiring: currents, joints, leads, adapters without splash protection;
   - varnished strip in damp air;
   - posts and lamp on the bench, tipping.
3. The maintainer's decision. The writer may not grant it.

## How this revision answers revision A's review

Pack review job 3504, 2026-12-30: revise. By a run of AC's worker that did not write the pack.

| Finding | Severity | Revision B |
|---|---|---|
| accalc is incomplete | major | it is in the pack and always was; the review request left it out to save room. The request now says so |
| T5 passes at 12.5 klx, which is less light than the design promises | major | right. 15 klx: 13 mol/m2 in 16 hours. What to do with less is in the test |
| drawings, figures, STL, tools and licence are missing | major | they are in the pack; the request left them out and now says so |
| T8 does not say how warm the room is | minor | T6 and T8 now count from the room's temperature and say when to stop |
| no fuse on the 24 V side and no word about it | minor | said under the risk table: the adapters' own protection, and only adapters that have it |
| alarm cable is 0.30 to 0.35 EUR now | minor | the page could not be read again on 2027-01-01; the price stays with its date. 1.20 EUR at most |
| the weight is not derived | minor | results.md adds it up |
| 13 mol is above Purdue's range | minor | said in design-basis.md, with the reason |
| 433 + 161 is not 593.20 | note | about 430 and about 160; the total stands |

## Reviews

None yet.
