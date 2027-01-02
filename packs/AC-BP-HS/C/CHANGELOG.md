# Change log

## Revision C released (2026-12-30)

- Released by the maintainer after independent pack review job 3458, which recommended approve. Not yet physically tested.
- After the review, answering its two findings: how to rig test T5 safely (commissioning/acceptance-tests.md) and what friction the hold assumes (operation/operating-guide.md).
- The two straps of that test are in the tools list. tools/check.py knows a released pack and passes over pack.pdf.
- The status lines, the review record, this log and the stamps on drawings changed; pack.pdf was added. No part, dimension, price, material or calculation changed.

## Revision C (draft 2026-12-29)

- Answers pack review job 3353 of revision B (revise). No part, dimension, price or calculated value changes.
- Tests: what T4 and T5 each prove is stated; T4 also tries 45 mm work in the upper holes, the weakest hold.
- HOLD-UPPER and REACH are named as passes with little to spare; the guide sends 45 mm work to the lower holes and tells a small user to try the reach first.
- The timber is named as bought: C24, calculated as C18. The clause in calc.py's Johansen function is given in full.
- Not built, not independently reviewed, not released.

## Revision B (draft 2026-12-29)

- New design. Revision A's two-lever linkage is replaced by one swinging frame on one pivot. Nothing of A's geometry is kept.
- First complete revision: parameters, calculations, drawings, CAD, cut list, BOM with dated prices, instructions, tests, risk assessment, operation. engineering/review.md lists how it answers A's reviews.
- Not built, not independently reviewed, not released.

## Revision A (draft 2026-12-27)

- Design basis only, by AC build-pack jobs 2371, 2418, 2440 and 2679. Superseded.
