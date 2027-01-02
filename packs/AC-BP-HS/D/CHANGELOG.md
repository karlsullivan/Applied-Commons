# Change log

## Revision D (draft, 2027-01-02)

Corrective instruction of 2 January 2027, section 4: review the changes made after review and the narrow calculation margins; complete the documentation. No part, dimension, price, material or calculated value changes. Not built, not independently reviewed, not released; revision C stays the released revision.

| Area | Change |
|---|---|
| Narrow margins | engineering/calculations/results.md and results.json list every check at 0.85 or more: what it depends on, the value at which it reaches 1.0 with the other inputs held, what happens there and what confirms it (calc.py, margins). tools/test_pack.py checks three of those values against the checks themselves, and tools/check.py fails a narrow check that is not listed |
| Arm holes | SETOUT-ARM-EDGE leaves 0.33 mm: each arm is drilled on its own with a guide and checked within 0.3 mm of the centreline on both faces. Revision C drilled both arms together, through 90 mm |
| Instructions | the current assembly format (ac-assembly/2): skills, time, assistance and preparation, then twelve steps, each with its tools, details, drawing, check and what to do when it is out |
| Drawings | a drawing for every step: the cutting, the parts' angles, holes and notch, then each stage of assembly |
| After-review changes | the rigging of T5, the note on friction and the two straps in the tools list, added after review 3458, go to revision D's review |
| Status | draft stamps on the drawings, the offline page and the OKH stage; the manifest lists the review and the tests as blockers. tools/check.py refuses a build-ready claim unless the latest review is of the current revision |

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
