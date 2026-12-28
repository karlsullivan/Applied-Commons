# Review record

**Status: no review yet.** This pack revision has not been reviewed by anyone other than the run that generated it. It must not be released as build-ready until the record below is complete.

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

## Changes after review

**2026-12-28, after the independent audit of that date:** `tools/check.py` accepts a build-ready claim only when the latest review recorded above recommends approve, and `tools/test_pack.py` tests that. No design, calculation, drawing, material, instruction or acceptance test changed. The review above covered manifest sha256 3ee8393f6f9fa732331e31418aad7129cc75c9fcb178c8032856798231923349; the files that differ from it are the ones named here, this section and the manifest.
