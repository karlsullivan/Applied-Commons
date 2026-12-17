# Review record

**Status: this draft has not been reviewed.** An earlier draft of this revision was reviewed (below), and this draft answers its findings. It must not be released as build-ready until a review of this draft is recorded and accepted.

## Required before release (Rev 2, section 8)

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** carried out by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. The review should cover:
   - adequacy of the duty and the assumptions (design-basis.md);
   - correctness of the calculations and that they relate to the drawn geometry (calc.py, results);
   - buildability: steps, tolerances, tools and the joint patterns (instructions, WB-003);
   - the stability check against EN 527-2:2016 and the push limits in the operating guide;
   - completeness against Rev 2, sections 6 and 10, and any missing or unclear dimension;
   - the honesty of the cost and status claims.
3. **Human decision:** the maintainer accepts or rejects the review and grants package maturity. The generating run may not grant it.

## Record format

| Field | Value |
|---|---|
| Reviewer identity and type | |
| Scope | |
| Revision and manifest sha256 | |
| Date | |
| Findings and exceptions | |
| Blockers | |
| Recommendation (approve, revise, reject) | |

## Reviews

### Pack review 2, of an earlier draft (2026-12-12)

| Field | Value |
|---|---|
| Reviewer identity and type | ac-research worker, AI (pack-review job 1472) |
| Scope | 21 of 49 manifest files: the text files, calc.py, and the drawings' dimensions and notes; not the drawings, build or check scripts |
| Revision and manifest sha256 | B, earlier draft; 314384eee032c5eb62c5c32876fc699403d3d967fb0d1de65116157966cb2c26 |
| Date | 2026-12-12 |
| Recommendation | revise |

| Finding | Severity | This draft |
|---|---|---|
| The racking check applied the horizontal force between the rail rings, not at the top | major | The moment joints are gone. Braces take the force applied at the top; each leg is checked in bending below the brace's lower node (RACK-LEG). |
| Joint A screws 45 mm from the end, below EN 1995-1-1 Table 8.2 | minor | All structural screws are 5 mm, set out to Table 8.2 with the force angle at each joint; rail end distance 60 mm. The build refuses a shorter set-out. |
| No deflection check for the short rail | minor | RAIL-SHORT-SLS added. |
| Plywood values come from a formwork datasheet | minor | Procurement asks for an all-birch lay-up and for the sheet's datasheet to be kept with the as-built record. |
| Paid standards not opened; drawings and scripts not in the request | note | Unchanged: the standards are paid. The request for this draft adds okh.yml, the change log and the library files that calc.py uses. |
| The tipping arm was not traceable | note | results.md states the self-weight, the arms from the centre of mass of the modelled parts, and the edge-load arm. |


