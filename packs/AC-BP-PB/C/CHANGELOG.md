# Change log

## Revision C (2026-12-28)

- The pack's own checks: a build-ready claim or granted maturity needs the latest recorded review to recommend approve (independent audit 2026-12-28); the test of a claim without a review removes the review it inherits. No change to the design.

## Revision B (released 2026-12-18; draft 2026-12-17)

- Released 2026-12-18 by the maintainer after independent pack review 12 (job 1942), which recommended approve. Not yet physically tested: the acceptance tests are run on the first build and recorded. A printable PDF (pack.pdf) is added.
- Answers review job 1729 (2026-12-15, revise, documentation only); see engineering/review.md.
  - Tray layouts name the side that runs along the bench; three of A's four were impossible as written. The counts are unchanged.
  - Risk assessment: self-weight about 58 kg, as in the calculations.
  - Procurement: the buyer must source graded timber; the cost total covers ungraded timber only. The timber price's VAT is not stated by the seller; the difference is given.
- Calculations use the Applied Commons calculation library (`accalc` version 1, copied into `engineering/calculations/accalc/`). Results are unchanged from A.
- Manifest to pack contract 0.2: requirements table in the design basis, skills and quality-control hold points in the instructions, the deliverables listed, the library named.
- Site-specific and certification text removed.
- The review request sends tools/check.py and the library.

## Revision A (draft, 2026-12-12)

- First issue. A slatted propagation bench of pressure-treated 45 x 95 timber and stainless A2 screws 5 x 80, for service class 3, with braced end and side frames and a top sized to standard seed trays and 31 x 53 module trays.
- Every derived file, including `okh.yml` and the nameplate, is generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- Review round: screw set-out to EN 1995-1-1 Table 8.2 for the force direction at each joint, enforced by the build; braces moved between the rails and lapped on the legs, so no leg top is a loaded end; side braces added in place of portal action along the bench; end-rail joints 2 screws, braces 1 screw per end; strength graded C18 is the design basis, C24 the sensitivity.
- Review round 2 (2026-12-14, after independent review job 1482, recommendation revise):
  - Shear strength kept at EN 338:2016 values (C18 3.4, C24 4.0 N/mm2), checked against Swedish Wood, Design of timber structures vol. 2 (2022), Table 3.3. The reviewer's 2.0/2.6 come from a 2006 handbook that predates EN 338:2016.
  - New national-annex run: gamma_M 1.35 and k_cr * f_v,k at most 2.0 N/mm2, because both are nationally determined and the Estonian annex has not been read.
  - The BOM and price notes ask for C18 or better, not C24; procurement and README say the priced timber is not graded as listed.
  - stock-plan.csv shows the 2 x 10 mm end trim per board.
  - results.md: the 12.5 mm figure is labelled as the closest approach of crossing screws, and the set-out is stated as for predrilled holes.
- Open: a graded, treated timber source; two prices; independent review; physical build and tests.
