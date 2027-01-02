# Change log

## Revision B (draft, 2026-12-28)

Written whole by Claude in a maintainer's Claude Code session after revision A's basis was rejected four times. Revision A stays as the draft record. Revision B is a new design from the design record (a twin-screw vise clamped to a bench top), not an edit of A.

How B answers the findings of review 3300 on revision A:

| Finding on revision A | In revision B |
|---|---|
| The bench tips: the vise and the work sit in front of the bench's legs (critical) | Checked: the companion bench tips at an 81 N pull with the vise on it, so it must be fixed at its back legs or carry 60 kg on its shelf (design-basis.md, The bench; B1 to B4; tests T6, T7). Any other bench is checked by the same rule. |
| The screws were held in a round recess and could turn | Each rod is locked by two nuts against a square washer that sits in a housing and cannot turn (S5, S7; test T3). |
| Coach screws into the bench's front edge, which conflicted with the vise sitting on the top | The vise stands on the top; two carriage bolts pass through its base and the bench top, behind the companion bench's front rail (C12, S16, S17). |
| Washer size | Large washers 17 x 50 x 3 at the front (S2) and 50 x 50 square washers at the rear (S3, S4). |
| Skew arithmetic | Front holes 20 mm for a 16 mm rod through 90 mm: about 2.5 degrees each way (C13). |
| "Raised height" undefined | The jaw top is 113 mm above the bench top (C18). |
| The handle was undefined | An octagonal plywood handwheel, 150 across flats, with an epoxied nut (S13; construction step 9). |
| A source's title misspelled ("Fine Woodwriting") | That source is not used. |
| Stale derived files | Every derived file is generated: the model files by `tools/model.py`, the step figures by `tools/figures.py`, the results by `calc.py`. |

Also new in B: the base joint is checked (S15), retail M16 nuts are DIN 934 (13 mm high, so the handwheel recess is 12 mm deep), and every part is a stock item from an ordinary hardware shop.

## Revision A (draft, 2026-12-22 to 2026-12-28)

Drafted stage by stage by AC build-pack jobs; the basis was rejected four times and the later stages were never accepted. Kept as the record of that attempt.
