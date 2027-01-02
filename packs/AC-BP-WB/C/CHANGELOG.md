# Change log

## Revision C (2026-12-28)

- The pack's own checks: a build-ready claim or granted maturity needs the latest recorded review to recommend approve (independent audit 2026-12-28); the test of a claim without a review removes the review it inherits. No change to the design.

## Revision B (released 2026-12-18; draft 2026-12-17)

- Released 2026-12-18 by the maintainer after independent pack review 14 (job 1940), which recommended approve. Not yet physically tested: the acceptance tests are run on the first build and recorded. A printable PDF (pack.pdf) is added.
- Racking: the lapped rail joints of revision A worked as moment joints, and their screws could not meet the EN 1995-1-1 Table 8.2 spacings in a 95 mm leg. The joints are now treated as pins, and braces take the racking: P06 across the back and P07 across each end, in the plane of the rails. The front stays open. New checks: brace force and buckling, leg bending, the force at a rail joint, and the screws that hold the top to the rails.
- Structural screws: rail joints and brace ends use HBS 5 x 90 with an ETA (ETA-11/0030), 2 per joint, 3 mm pilot, instead of generic 6.0 x 100 wood screws. Capacity is calculated to EN 1995-1-1 8.2.2 from the ETA yield moment. Every spacing, edge and end distance meets Table 8.2, and the build refuses a set-out that does not.
- Assembly order: the shelf (1100 x 550) is larger than the opening between the upper rails (1010 x 460, less the legs), so the order in revision A could not be followed. The shelf now goes onto the back frame before the front frame is brought up (instructions step 5).
- The short rails get strength and deflection checks.
- The calculations use the Applied Commons calculation library (accalc, version 1), copied into `engineering/calculations/accalc`. The manifest follows pack contract 0.2.
- BOM quantities are written to two decimals. At one decimal, the stock check compared 15.5 m with 15.53 m and failed after a dimension change.
- Added: okh.yml, a nameplate drawing, seven step figures, the skills needed, and quality-control hold points. T5 compares the measured sway with the calculated sway; T7 includes the braces. Text tied to one site has been removed.
- Stability is checked as EN 527-2:2016, 4.3 requires (test method EN 1730:2012, 7.2): 750 N down on the edge must not tip the empty bench. The bench resists it with the load at the very edge. Wall or floor fixing and shelf ballast are no longer conditions of use, and WALLFIX leaves the BOM.
- The horizontal working forces of revision A (300 N along, 150 N across) had no published source. They remain the duty for the strength and racking checks; pushing at the top is now a limit of use stated in the operating guide.
- Review of revision A (pack review job 1459): the lamination screw count was consistent (6 per leg, 4 legs, 24 in all; the review counted the 8 laminae as legs), but the pattern was fixed in code. It now follows `fixing.lamination_screws_per_leg`, and the joints drawing states the total. The plywood partial factor is 1.2 (EN 1995-1-1 Table 2.3 for plywood), not 1.1 as the review read; no change.
- Acceptance test T6 adds the edge load; T5 blocks the feet instead of fixing the bench; T7 no longer checks a fixing.

## Revision A (draft, 2026-12-10)

- First issue. Screwed and glued frame of 45 x 95 C24 spruce with laminated legs, an 18 mm birch plywood top and shelf, and lapped rail joints with set screw patterns.
- Every derived file is generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- Open: independent review; physical build and tests; prices for glue and the wall fixing; systematic screening of existing open designs (sources/selection.md).
