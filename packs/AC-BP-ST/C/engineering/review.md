# Review record

**Status: draft, not reviewed.** Revision C completes released revision B's pricing and states its installation and anchorage conditions (CHANGELOG.md); revision B stays released. Revision B's review (job 1731) is in revision B's review record. Written by Claude.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. It should cover:
   - the duty and assumptions (design-basis.md), in particular the loads chosen for storage;
   - the calculations and whether they match the drawn geometry: rungs, slats, posts with the lapped rungs' eccentricity, sills;
   - stability: the tipping checks, the braced racking checks across the depth, and the Gridfinity shelf lean-out on the cleat;
   - racking along the rack: the back panels and their screws;
   - buildability: the order of assembly, access for every screw, standing the frames safely;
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
