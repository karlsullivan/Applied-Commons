# Review record

**Status: no review yet.** This pack revision has not been reviewed by anyone other than the run that generated it. It must not be released as build-ready until the record below is complete.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. It should cover:
   - the duty: green density, the assumed snow and wind values against the Estonian national annexes;
   - the roof hold-down: uplift, strap and anchor forces, the anchor proof test, and the strap loop round the bearer ends;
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

None yet.
