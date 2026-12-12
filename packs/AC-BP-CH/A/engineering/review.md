# Review record

**Status: no review yet.** This pack revision has not been reviewed by anyone other than the run that generated it. It must not be released as build-ready until the record below is complete.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. This item houses animals and is anchored against wind: the review must be by a competent reviewer; an AI review alone is not enough to release it. It should cover:
   - the duty and assumptions (design-basis.md);
   - the calculations and whether they match the drawn geometry, in particular the wind load paths, the end-wall racking model and the anchoring;
   - the snow and wind values against the Estonian national annexes, and the cpe values used;
   - buildability: the order of assembly, access for every screw and bolt, and the roll-away nest geometry;
   - stability, the anchor force and the anchor pull test; towing forces;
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
