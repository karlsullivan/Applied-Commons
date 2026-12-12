# Review record

**Status: no review yet.** This pack revision has not been reviewed by anyone other than the run that generated it. It must not be released as build-ready until the record below is complete.

## Required before release

1. **Deterministic checks:** `python3 tools/check.py` passes on the exact revision being released. The result and the manifest hash go in the review record.
2. **Independent review:** by a reviewer that is not the generating run, with access to every file in this folder. For this low-hazard item, a bounded AI review is acceptable where policy permits. It should cover:
   - the duty and service class (design-basis.md), in particular the distributed load and whether service class 3 is right;
   - the calculations and whether they match the drawn geometry: the corner joints (side leg, end leg, upper rail), the braced side and end frames, and the screw set-out against EN 1995-1-1 Table 8.2;
   - the screw set-out (results.md): the loaded-end and loaded-edge distances that fall short of EN 1995-1-1 Table 8.2;
   - materials for wet service: treatment, the C18 grading of treated timber, stainless screws;
   - buildability: the order of assembly, access for every screw (the tie screws behind the brace), the brace marked from the frame;
   - tipping and the push limits in the operating guide;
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
