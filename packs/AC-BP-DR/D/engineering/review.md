# Review record

**Status: not reviewed.** Revision D was written by Claude Code in the maintainer's session (2026-12-29) from revision C. Release as build-ready is the maintainer's decision; the physical acceptance tests are not yet recorded.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. It should cover:
   - the duty: green density, the assumed snow and wind values against the Estonian national annexes;
   - the roof hold-down: uplift, strap and anchor forces, the anchor proof test, and the strap loop round the bearer ends;
   - revision D's uplift path: the wide-head screws from purlin to bearer, their heads in recesses, their withdrawal in C18, and the roofing screws in the valleys;
   - the anchors (new in revision C): a paving flag in a backfilled hole holding by the weight over it, the rod on the strap line, the build order (anchors before pads) and the proof test;
   - stability of a dried stack in wind (tipping and sliding), and the stops under the beams;
   - the foundation beams: treated spruce or pine, use class, bending over the piers;
   - the roof sheet span and overhang against a seller's table;
   - buildability and working at height when fitting the roof;
   - any missing or unclear dimension, and the honesty of the cost and status claims.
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

None yet. Revision B's record (pack review 1730, approve) is in packs/AC-BP-DR/B/engineering/review.md. Revision C was reviewed on 2026-12-28 (review job 3327, approve with notes). Neither review reported the uplift faults this revision corrects (CHANGELOG.md).
