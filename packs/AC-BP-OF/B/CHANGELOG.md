# Change log

## Revision B (draft, 2027-01-02)

Corrective instruction of 2 January 2027, section 4: complete the pricing, the assembly documentation and the saw compatibility checks. Revision A stays released and unchanged until the maintainer releases B. No part, dimension or calculated value changes.

- Prices: every line is priced, from AC's shared materials catalogue. The structural screws are priced as fischer PowerFast II CTP 5 x 90, an accepted substitute for HBS; the glue at Espak; the feet from RS Components Ireland's search listing, an evidenced estimate; the T-nuts at Espak, their flange not stated. prices.csv gains the region and match columns; the summary names the estimate.
- Structural screws: FPF II (ETA-19/0175) accepted for HBS in 3 mm pilot holes, with its declared values (procurement.md, design-basis.md, an assumption in results.md).
- Assembly: the instructions follow the current assembly format (ac-assembly/2): skills, time, assistance and preparation, then each step with its tools, details, drawing, check and correction. Every step has a drawing, including the cutting (step 1). Finishing and commissioning follow the steps; the step checks replace the separate hold-point list.
- Saw compatibility: the build repeats the geometry and checks for other saw table heights, blade positions under five mitre-slot patterns, and gives the least spindle distance and the deepest runner (results.md, Saw compatibility; results.json).
- Data: design/parameters.json gives every value its unit and source (ac-engineering-data/1); the cut list and stock plan carry the current columns.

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
