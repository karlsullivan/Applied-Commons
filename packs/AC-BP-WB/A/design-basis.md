# Design basis: AC-BP-WB revision A

## Need and use

The proving ground's workshop needs a solid general-purpose bench before anything else is built there. It serves marking out, sawing, drilling, assembly, small repairs and holding work in clamps. The graph links it as an enabling tool under the need `local-make-and-repair` (capabilities `ws-woodworking` and `ws-hand-tools-fastening`).

Users are adults doing ordinary workshop tasks. Building it needs a competent amateur with basic power-tool skills. It is not designed for children's use, heavy metalwork (forging or a heavy vice under hammering), or work outdoors.

## Duty

| Item | Value | Duration class |
|---|---|---|
| Distributed load on the top | 200 kg | medium-term |
| Point load on a 200 x 200 mm patch anywhere on the top | 100 kg | short-term |
| Horizontal working force at the top, along the length (planing, sawing) | 300 N | short-term |
| Horizontal working force at the top, across the width | 150 N | short-term |
| Safety factor against tipping | 1.5 | |

Loads are factored by 1.5 (EN 1990, variable actions) for the strength checks. Deflections are computed under unfactored loads.

## Size and variants

Controlled dimensions (from `design/parameters.json`): length 1200, width 600, height 900, top overhang 50 at the ends and 25 at the sides, shelf on rails whose top is 250 above the floor. The working height can be set for the user between the limits in the parameters file, and so can the length and width. The length is limited so that the top is cut from one 1525 mm plywood sheet. Every derived file is regenerated, including the calculations, which must still pass. The timber section is fixed at 45 x 95 mm in this revision, because the screw patterns are drawn for it.

## Environment and materials

- Service class 2 (EN 1995-1-1): inside a sheltered building that may be unheated, not exposed to rain. Outdoor use is outside the basis.
- Timber: strength class C24 to EN 338, planed (kalibreeritud), kiln dried.
- Plywood: birch, 18 mm, bonding class EN 314-2 class 2 or 3 (EN 636-2 or EN 636-3). Interior plywood (EN 636-1, class 1 bond) is acceptable only in a heated, dry workshop.
- Fasteners: zinc-plated steel wood screws, countersunk Torx. The calculations assume conservative properties: an effective diameter of 4.0 mm and f_u 500 N/mm2.
- Glue: PVA wood glue, EN 204 class D3.

## Assumptions and limits

- The bench stands on a level, firm floor. On an uneven floor, shim the legs; do not cut them.
- The top is a replaceable wearing surface, fixed with screws only, so it can be turned over or replaced.
- No vice is included. A vice, or any heavy fixture bolted to the top, is a change to the design and needs its own check of the top and the frame.
- The stability calculation is for the empty bench, so it errs low; the stored load and fixing are conditions of use.

## Acceptance criteria

1. Calculations: all strength and stiffness checks pass at a utilisation of 1.0 or less (current maximum 0.74).
2. Consistency: `tools/check.py` passes, so the drawings, cut list, BOM, CAD and instructions all match the parameters.
3. Physical, after building (commissioning/acceptance-tests.md): square within 3 mm on the diagonals; no rocking; deflection under the duty loads within the predicted limits, with no residual set over 1 mm; no joint movement; tipping force within 25 % of the calculated value.
4. Release: an independent review is recorded in engineering/review.md, with no open safety blockers.
