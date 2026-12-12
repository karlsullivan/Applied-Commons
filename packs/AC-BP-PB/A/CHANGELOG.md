# Change log

## Revision A (draft, 2026-12-12)

- First issue. A slatted propagation bench of pressure-treated 45 x 95 timber and stainless A2 screws 5 x 80, for service class 3, with braced end and side frames and a top sized to standard seed trays and 31 x 53 module trays.
- Every derived file, including `okh.yml` and the nameplate, is generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- Review round: screw set-out to EN 1995-1-1 Table 8.2 for the force direction at each joint, enforced by the build; braces moved between the rails and lapped on the legs, so no leg top is a loaded end; side braces added in place of portal action along the bench; end-rail joints 2 screws, braces 1 screw per end; strength graded C18 is the design basis, C24 the sensitivity.
- Open: a graded, treated timber source; two prices; independent review; physical build and tests.
