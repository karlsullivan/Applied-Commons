# Change log

## Revision C (draft, 2026-12-30)

Answers pack review job 3345 of revision B.

- The shelf's own weight was missing from its checks. With it, revision B's shelf sagged 2.82 mm against a limit of 2.66. The face grain of the top, bottom and shelf now runs along their length, which makes them a third stiffer. The stock plan is rearranged to suit; the parts, sizes and cost are the same.
- K5 also counts shear and uses the creep factor for service class 2 (2.0, not 1.8), since the cabinet may hang in either class.
- K4 to K6 are stated for the bottom as well as the shelf.
- New checks L1 and L2 cover the lower batten.

## Revision B (draft, 2026-12-29)

Written by Claude in a maintainer's Claude Code session. It keeps revision A's idea and most of its carcass, and replaces the cleat geometry, the wall fixing and the calculations. It is now a whole pack: revision A stopped at the calculations.

How it answers review 34 of revision A:

| # | Finding on revision A | In revision B |
|---|---|---|
| 1 | The cleats shared space in the model; the bevel's length was wrong | One flat 45 degree plane through 18 mm, 25.5 along the slope. No parts overlap (C1); the seating is checked in steps 1 and 9 and test T2. The model tool draws only boxes, so it shows the bevel as an equal-area step; drawing TC-002 is the true section. |
| 2 | Stack-up, stud size, screw length, embedment and head bearing not stated | The stack-up table in design-basis.md; C7 to C15; studs 45 x 70 or more; lining 0 to 13; head pull-through checked in plywood (W1 to W3). |
| 3 | Capacities without sources | Every screw value is from ETA-11/0030, read for this revision. The carcass screws' 900 N and 1400 N are gone: no screw in plywood's edge is counted. Concrete claims removed. |
| 4 | The withdrawal formula was dimensionally wrong | f_ax,k d l_ef (rho_k / rho_a)^0.8, with k_mod and gamma_M, for C18 at 320 kg/m3. |
| 5 | Checks that could not fail | Every check compares a demand with a capacity; the self-weight is worked out from the parts; the proof load is "not run". |
| 6 | Back bending used battens that do not exist | K1: the back spans between the sides, on a stated strip. |
| 7 | Prying used a horizontal spacing as its lever | W1 to W3 and B1 use heights: the bevel's and the screws', above or below the edge the cleat turns about. |
| 8 | The basis still held the retired web-article and Tapcon checks | Removed, with their sources. |
| 9 | Grouted block both excluded and accepted | Only timber studs are covered. The loads for anyone designing another fixing are in results.md. |
| 10 | Envelope 600 x 400 x 200 against 700 x 400 x 218 installed | One envelope, installed: 700 x 410 x 218. The cabinet is now as wide as its cleats. |
| 11 | Self-weight rounded from old areas | 13.19 kg from the parts. |
| 12 | Two values for the proof load | One: 40 kg. |
| 13 | Plywood direction inconsistent | The weaker direction everywhere. |

Found while writing it: the screw's assessment gives 8 N/mm2 for a head in plywood 12 to 20 mm thick, not the 10.5 revision A used, which is for softwood and thicker panels.

Also new: retaining screws and a lower batten in place of the spacer; bolts for the cabinet cleat; load cases for a loaded door, a knock from below and a stuck door; concealed hinges.

## Revision A (draft, 2026-12-22 to 2026-12-28)

Basis and calculations drafted by AC build-pack jobs. Review 34 asked for changes. Kept as the record.

### Assembly v2 draft, 2026-12-30

Numbered the model views by assembly step. Added site and detail sketches, tools, checks and responses to failed checks for review. The model generator rebuilds the model views only. The other SVGs are editable drawing sources. No release decision.
