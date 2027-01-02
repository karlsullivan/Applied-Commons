# Changelog

## AC-BP-CS revision C (2026-12-30)

Answers pack review job 3440 of revision B.

- The part numbers in the cut list, stock plan and BOM are those of the model and design/parts.csv. No part, size, price or calculation changes.

## AC-BP-CS revision B (2026-12-29)

A new layout. Written by Claude in a maintainer's Claude Code session, at the maintainer's request. Revision A was found unworkable while its parts list was being prepared:

| Fault in revision A | In revision B |
|---|---|
| The blade slot was closed at both ends and stopped 50 mm short of the fence, so no board could be cut through | The kerf runs from the leading edge through bridge, base and fence and ends inside the fence's foot |
| 5 mm fence screws stood in a 6 mm hole and a 6 mm slot, without grip, and no calculation covered them | Two M8 bolts clamp the fence's foot to the base; checked in S2 to S5; two lock screws after squaring |
| The operator stood on the blade's side of the fence and pushed the board, not the fence | The operator pushes the fence; the board lies in front of it |
| The saw's own guard was to stay on, but the fence would strike it | A fixed clear cover over the blade, an exit block behind the fence and a travel stop; the riving knife stays |
| The nearer of the two length stops blocked the farther one, and carriage bolts were to be turned by knobs on their heads | One stop on two bolts, knobs behind the fence |
| The piece between length stop and blade lay loose | Both sides of the cut are held down; the stop is on a held side |
| The hold-down hung on a nut glued into plywood (an untested 1200 N) | A drive-in T-nut that the load pushes into the timber; no glue in the load path |
| 4 x 30 runner screws were longer than runner and base together | 4 x 25 screws |
| The parts list named parts, not purchases, and had no prices; two tables had broken quoting | Parts, purchases, prices and their sources in AC's data format |

## AC-BP-CS revision A (2026-12-28)

- First draft, by an AI engineering run (Mistral Vibe, in a maintainer's session). Superseded; do not build.

### Assembly v2 draft, 2026-12-30

Numbered the model views by assembly step. Added site and detail sketches, tools, checks and responses to failed checks for review. The model generator rebuilds the model views only. The other SVGs are editable drawing sources. No release decision.
