# Review record

**Status: released 2026-12-30 by the maintainer.** Review 3353 of revision B recommended revise; review 3458, of C, recommended approve. Written by Claude Code in the maintainer's session (2026-12-29); the reviews came from other reviewers. No physical test is recorded.

## Required before release

1. `python3 tools/check.py` passes on the exact revision.
2. Independent review by a reviewer that did not write it. Cover:
   - the clamp: does the crossbar meet the work over the table at every thickness, is the grip formula right, is friction used the same way throughout;
   - opening under its own weight, and clearance of the arms from the posts' fixings, the front trestle and the floor;
   - reach for a small user, and the thighs either side of the frame;
   - pivot, crossbar and post joints; the trestle joints against racking; tipping;
   - buildability, missing dimensions, cost and status claims.
3. The maintainer accepts or rejects the review.

## How this revision answers revision B's review

Pack review job 3353, 2026-12-29: revise.
By a run of AC's worker that did not write the pack. It worked the clamp, strength and stability arithmetic out again and got the pack's figures.

| Finding | Severity | Revision C |
|---|---|---|
| tools, drawings, step figures, STL, results.json and pack.html missing | blocker | they are in the pack; the review request left them out for size. The request now lists what is not attached and carries the outcome of the checks run by code |
| T4 pulls 350 N on the foot bar while the strength checks assume 700 N | blocker | T5 already applied 700 N, three times for a minute; the tests now say what each proves |
| HOLD-UPPER (0.96) and REACH (0.97) pass only on their assumptions | major | said in the calculations, the design basis, the risk assessment and the guide; 45 mm work goes to the lower holes (441 N against 260 N); T4 tries the weak case. Moving the change of holes to 50 or 55 mm was calculated: it gains 2 to 5% of hold and takes the pivot rod to 0.92 or past its limit, so 45 mm stays |
| calc.py names (8.6) as if it were a clause | minor | expression (8.6) of clause 8.2.2 |
| the grade bought is C24, listed as "C18 or better" | note | named C24; the calculation stays on C18 |

## How revision B answered revision A's reviews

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

### Revision C: review 3458, 2026-12-29

| Field | Value |
|---|---|
| Reviewer identity and type | independent AI reviewer (AC pack-review job 3458) |
| Scope | the whole pack and the five findings of review 3353; tools, drawings and step figures were left out of the request for size |
| Revision and manifest sha256 | C, 27930fd01f222a2e315689bb5203340fb94417df0b2d48de8f4035f45ea6a878 |
| Blockers | none |
| Recommendation | approve |

The reviewer worked the clamp geometry and the grip formula out again and got the pack's figures. It could not work out BEAM-BEND and the exact 37 mm of CLEAR-FLOOR, whose geometry is in tools/build.py, nor read the clauses of EN 1995-1-1.

| Finding | Severity | Answer |
|---|---|---|
| T5 pulls 700 N without saying how the load is held and where to stand | minor | the rig is described in commissioning/acceptance-tests.md |
| The hold depends on a friction of 0.3; oily, painted or very wet work holds less | note | said in operation/operating-guide.md |

## Changes after review

**2026-12-30, released:** the maintainer released revision C as build-ready, with the two additions above, which are not independently reviewed. What else changed is in CHANGELOG.md.
