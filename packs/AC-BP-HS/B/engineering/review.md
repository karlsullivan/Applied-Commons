# Review record

**Status: not reviewed.** Revision B was written by Claude Code in the maintainer's session (2026-12-29). Release is the maintainer's decision; no physical test is recorded.

## Required before release

1. `python3 tools/check.py` passes on the exact revision.
2. Independent review by a reviewer that did not write it. Cover:
   - the clamp: does the crossbar meet the work over the table at every thickness, is the grip formula right, is friction used the same way throughout;
   - opening under its own weight, and clearance of the arms from the posts' fixings, the front trestle and the floor;
   - reach for a small user, and the thighs either side of the frame;
   - pivot, crossbar and post joints; the trestle joints against racking; tipping;
   - buildability, missing dimensions, cost and status claims.
3. The maintainer accepts or rejects the review.

## How this revision answers revision A's reviews

Revision A stopped at its design basis after four rejections (packs/AC-BP-HS/A/engineering/review.md). Its two-lever linkage is replaced.

| Finding on revision A | Revision B |
|---|---|
| mechanism not pinned down; the head did not meet the work over the table | one frame on one pivot; positions calculated at both ends of each range (HS-003 A) |
| foot force inconsistent; friction counted differently in different places | one friction value, two faces, one formula (calc.py) |
| no user load | 120 kg, x 1.5 for sitting down hard |
| tipping check used a force that does not occur | pull and push are internal; an outside push and leaning are checked |
| seat arithmetic did not match the boards | five 45 x 95 boards across the beam |
| reach not shown | REACH, with cited body dimensions |
| parts in the leg space; frame against seat width | 275 mm over the arms; feet push outside them |
| a guard was claimed that did not exist | none claimed |

## Reviews

None yet.
