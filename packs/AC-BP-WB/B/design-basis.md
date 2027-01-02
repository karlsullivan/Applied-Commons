# Design basis: AC-BP-WB revision B

## Need and use

A workshop needs a solid general-purpose bench before anything else is built in it. The bench serves marking out, sawing, drilling, assembly, small repairs and holding work in clamps. The graph links it as an enabling tool under the need `local-make-and-repair` (capabilities `ws-woodworking` and `ws-hand-tools-fastening`).

Users are adults doing ordinary workshop tasks. Building it needs a competent amateur with basic power-tool skills. It is not designed for children's use, heavy metalwork (forging or a heavy vice under hammering), or work outdoors.

## Requirements

| Requirement | Basis |
|---|---|
| Intended application | General-purpose workshop bench: marking out, sawing, drilling, assembly, small repairs, holding work in clamps; a shelf below. |
| Required performance | Carries the duty below with every strength and stiffness check at a utilisation of 1.0 or less; does not rack, rock or tip in normal use. |
| Capacity and working envelope | 200 kg spread over the top, 100 kg on a 200 mm patch; top 1200 x 600 mm at 900 mm; 519 mm clear above the shelf. |
| Operating environment | Service class 2 (EN 1995-1-1): a sheltered building that may be unheated; not outdoors. |
| Duty cycle | Daily hand-tool and portable power-tool work. No heavy hammering over the middle of the top; no vice or heavy fixture without a new check. |
| Accuracy and tolerances | Parts within 1 mm of length; frame diagonals within 3 mm; screws within 2 mm of their set-out; no corner rocks more than 1 mm. |
| Available materials and components | Planed C24 45 x 95 spruce, 18 mm birch plywood, structural screws 5 x 90 with an ETA, ordinary 5 mm wood screws and D3 PVA glue, all from retail (materials/procurement.md). |
| Manufacturing constraints | Hand-held tools only: saw, drill/driver, clamps. One timber section; the top and shelf from one plywood sheet; one person, two for lifting the frame. |
| Maintenance requirements | Check and re-tighten the screws monthly in regular use; turn or replace the top when worn (operation/maintenance.md). |
| Safety requirements | 750 N down on the edge does not tip the empty bench (EN 527-2:2016, 4.3); push limits in the operating guide and on the nameplate; edges rounded; not a step or a seat. |
| Cost constraints | Lowest-cost retail materials that meet these requirements: Total unknown: 143.35 EUR for the priced lines, plus 2 line(s) without a price (S5x90, GLUE-D3). Estonia, retail, prices checked 2026-12-10. |
| Acceptance criteria | The section "Acceptance criteria" below, and tests T1 to T7 in commissioning/acceptance-tests.md. |

## Duty

| Item | Value | Duration class |
|---|---|---|
| Distributed load on the top | 200 kg | medium-term |
| Point load on a 200 x 200 mm patch anywhere on the top | 100 kg | short-term |
| Horizontal working force at the top, along the length (planing, sawing) | 300 N | short-term |
| Horizontal working force at the top, across the width | 150 N | short-term |
| Vertical force on the edge of the top, empty bench (EN 527-2:2016, 4.3; test method EN 1730:2012, 7.2) | 750 N | must not tip |
| Safety factor on the push limits of use | 1.5 | |

Loads are factored by 1.5 (EN 1990, variable actions) for the strength checks. Deflections are computed under unfactored loads.

## Size and variants

Controlled dimensions (from `design/parameters.json`): length 1200, width 600, height 900, top overhang 50 at the ends and 25 at the sides, shelf on rails whose top is 250 above the floor. The working height can be set for the user between the limits in the parameters file, and so can the length and width. The length is limited so that the top is cut from one 1525 mm plywood sheet. Every derived file is regenerated, including the calculations, which must still pass, and the screw set-out, which the build refuses if any distance falls below EN 1995-1-1 Table 8.2. The timber section is fixed at 45 x 95 mm in this revision, because the set-out is drawn for it.

## Structure

The frame is four laminated legs with long rails lapped on their front and back faces and short rails lapped on their end faces, at the top and at shelf level. Every joint is two screws in one column: a 95 mm leg is too narrow for a screw group that resists a moment and still meets the end and edge distances of EN 1995-1-1 Table 8.2. Braces therefore take the racking: one in the back frame and one in each end frame, between the shelf and the upper rails. The front stays open for the shelf. The top, screwed to every upper rail, carries a force at the front to the back brace and, as a twist, to the end braces.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated, not exposed to rain. Outdoor use is outside the basis.
- Timber: strength class C24 to EN 338, planed (kalibreeritud), kiln dried.
- Plywood: birch, 18 mm, bonding class EN 314-2 class 2 or 3 (EN 636-2 or EN 636-3). Interior plywood (EN 636-1, class 1 bond) is acceptable only in a heated, dry workshop.
- Structural screws (rail joints and braces): Rotho Blaas HBS 5 x 90 or an equal screw with an ETA and the same or better values; the calculations use the ETA's values.
- Other screws (lamination, top and shelf): zinc-plated countersunk Torx wood screws 5 x 70 and 5 x 45.
- Glue: PVA wood glue, EN 204 class D3.

## Assumptions and limits

- The bench stands on a level, firm floor. On an uneven floor, shim the legs; do not cut them.
- The top is a replaceable wearing surface, fixed with screws only, so it can be turned over or replaced. It is also the diaphragm that carries racking forces to the braces: refit all its screws after replacing it.
- No vice is included. A vice, or any heavy fixture bolted to the top, is a change to the design and needs its own check of the top and the frame.
- Stability is checked on the empty bench, which errs low. The horizontal working forces are for the strength checks; pushing at the top is a limit of use.

## Acceptance criteria

1. Calculations: all strength and stiffness checks pass at a utilisation of 1.0 or less (current maximum 0.80).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions all match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): square within 3 mm on the diagonals; no rocking; deflection under the duty loads within the predicted limits, with no residual set over 1 mm; no joint movement; tipping force within 25 % of the calculated value.
4. Release: an independent review is recorded in engineering/review.md, with no open safety blockers.
