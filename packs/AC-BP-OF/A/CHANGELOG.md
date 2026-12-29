# Change log

## Revision A released (2026-12-29)

- Released by the maintainer after independent pack review job 3439, which recommended approve. Not yet physically tested: the acceptance tests are run on the first build and recorded.
- After the review only text changed: the status lines, this log, the review record, and one line in sources/selection.md that called AC-BP-WB revision C released (revision B is). A printable PDF (pack.pdf) is added. No design, calculation, material or test changed.

## Corrections to revision A (2026-12-29)

Settles the independent review of revision A (review 3328, engineering/review.md). No part or dimension changes.

- New check FOOT-TNUT: the feet's T-nuts in the legs' end grain. The load presses the flange into the wood; the T-nut must have a flange of 25 mm or more.
- The acceptance criteria name tests T1 to T8 (was T7).
- results.md says what the self-weight counts.
- Procurement: choose 18 mm on Bregvald's page and check its stock.
- The review request carries the calculation library's method file and names the files it leaves out.

## Revision A (draft, 2026-12-28)

- First issue. A take-off (outfeed) and assembly bench behind a table saw, on the frame of AC-BP-WB revision C: laminated legs, long and short rails lapped on them with two HBS 5 x 90 per joint, braces at the back and both ends, open front, shelf.
- Changes from WB C: 1550 x 1000 mm; a middle leg in each end frame carrying a middle rail, so the top spans half the depth; the top in panels with gaps on the saw's mitre-slot lines; six M10 levelling feet; height set from the saw table's measured height less a 1 to 3 mm drop.
- New checks: point load beside a gap (a free edge), the middle rail's share of the distributed load, a middle panel's push carried by the long rails bending flat (RACK-SPLIT), the panel screws on the back rail, the feet's rating and studs, the take-off reach against HSE's 1200 mm, and runner clearance in the gaps. Stability tips about the feet's centrelines.
- Commissioning adds T8 at the saw: height at nine points, the mitre gauge through each gap, and a rip and a cross-cut.
- Every derived file is generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- Open: physical build and tests; prices for the structural screws, glue, feet and T-nuts; systematic screening of existing open designs (sources/selection.md).
