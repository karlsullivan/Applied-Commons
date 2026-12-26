# Change log

## Revision B (2026-12-17), draft

- Answers review job 1489 (2026-12-13, revise); see engineering/review.md.
  - Flock-rule citations made exact and checked against the texts (Reg. (EU) 2020/464 Annex I Part IV point 3 and Art. 15(1); Directive 1999/74/EC Art. 1(2) and Art. 4(1)). Both are stated as welfare guidance: the flock is not certified and the directive does not apply below 350 hens.
  - Load combinations tabled in the design basis; the wind pressure coefficients used are listed in results.md.
  - Hens are not housed until T1 to T8 pass and are recorded (instructions).
- Anchors: each is proof-loaded when set to 1.25 times its design tension (6.7 kN), not to the design tension; the loss of one windward anchor is stated as not designed for, with checks at every move and after storms.
- Nest units fixed with structural screws HBS 5 x 45 (ETA-11/0030): EN 1995-1-1 gives no withdrawal value for 5 mm screws, so their withdrawal now comes from the ETA. NEST-SCREWS 0.12 to 0.11.
- Calculations use the Applied Commons calculation library (`accalc` version 1, copied into `engineering/calculations/accalc/`). Results are unchanged from A except: k_h = 1 for the 195 mm skids (EN 1995-1-1 3.2(3); A reduced it), SKID-BRIDGE 0.53 to 0.50 and SKID-UPLIFT 0.56 to 0.53; and the nest screws above.
- Ramp: none. The pop-hole sill is 225 mm, the end sill on its skid, which a hen steps; a board serves where a ramp is wanted.
- Manifest to pack contract 0.2: requirements table in the design basis, skills and quality-control hold points in the instructions, the deliverables listed, the library named.
- Site-specific text removed.
- Still open: snow and wind values from the Estonian national annexes; the end-wall racking model; graded treated timber; Estonian rules for a movable animal shelter; prices; independent review by a competent person; physical tests.

## Revision A (2026-12-12), draft

First revision. Floorless mobile house for 50 laying hens (20 to 60 by parameter) on treated timber skids; monopitch steel roof; roll-away nests with an outside egg channel; perches; pop hole with guides for an automatic opener; mesh apron; four ground anchors. Not reviewed, not built.

### Open for revision B

- Snow and wind values from the Estonian national annexes; wind cpe values checked against EN 1991-1-4 Table 7.3a.
- End-wall racking: replace the perforated-shear-wall model with an EN 1995-1-1 model, or tie down the door and centre studs.
- Prices for the lines marked unknown in the BOM.
- Ramp for the raised pop hole; automatic opener; winter option (maintainer decisions in design-basis.md).
- Physical tests T1 to T8 and an independent review.
