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

## Changes after review

**2026-12-28, after the independent audit of that date:** `tools/check.py` accepts a build-ready claim only when the latest review recorded above recommends approve, and `tools/test_pack.py` tests that; the open-design screen G-01 is now inside the revision (`research/G-01-adopt-screen.md`, unchanged), so the download's check and tests run on their own. No design, calculation, drawing, material, instruction or acceptance test changed. The review above covered manifest sha256 35bbbfea36c4689b744820b5c2bf737ed7282870ad8c3c879eb266037d86fb95; the files that differ from it are the ones named here, this section and the manifest.
