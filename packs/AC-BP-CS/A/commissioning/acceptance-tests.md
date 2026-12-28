# Acceptance tests: AC-BP-CS revision A

Physical tests after building, before release. Record each result in commissioning/test-record.csv with evidence in evidence/. These tests do not replace the independent review; a draft is not built from until they pass and the maintainer releases the design.

| Test | What to do | Predicted or limit | Result |
|---|---|---|---|
| **T1** | Slide the base on the saw in both mitre slots through the full travel; press the base down at the corners | runners slide without play; no runner touches a slot floor; base lies flat on the table at every point | not done |
| **T2** | Inspect the blade slot cut on first use | slot along the blade plane from 250 to 500 mm from the base's front edge (reference values); ends before the fence; fence not kerfed | not done |
| **T3** | Five-cut test on a straight square board at least 600 mm long (construction/instructions.md, step 8) | fifth cut's offcut tapers by no more than 1 mm over 600 mm: fence error 0.5 mm/m or less (calc S3, S4) | not done |
| **T4** | With the sled off the saw, loosen and re-tighten the two fence screws; refit and repeat T3 | the adjusting slot takes the correction; screw heads stay in their counterbores; the base still lies flat; fence error returns within the T3 limit | not done |
| **T5** | Set stop 1 to 65 mm and stop 2 to 145 mm (reference values); cut two pieces with each; push each stop sideways with 150 N | every piece within 1 mm of the set length; no stop slips (calc S5: 562 N resistance against 225 N factored push) | not done |
| **T6** | With work 18 mm and then 45 mm thick inside the envelope, clamp both guard blocks and push the work sideways with 150 N | both blocks hold the work flat; no epoxied nut pulls out (assumption A3, calc S6); no block slips; every guard part stays at least 30 mm from the blade plane | not done |
| **T7** | Check the guard through-bolts and reaction blocks under the T6 load | nuts behind the fence tight; no reaction block moves (calc S9) | not done |
| **T8** | Make a full crosscut of a board inside the envelope at a steady push of 150 N or less | the cut is square to the work edge within 1 mm over 600 mm; the sled runs without binding; no kickback; the base never rises off the table | not done |

Release gate: T1 to T8 recorded as pass, the independent review recorded in engineering/review.md with no open safety blockers, and the maintainer's release of this safety-critical design.
