# Illustration standards: Applied Commons packs

From the maintainer's handbook direction of 2026-12-28. These standards govern the drawings and
figures in engineering packs and on the site.

## Deterministic where accuracy matters

- Engineering drawings and CAD are generated from the pack's parameters: `tools/model.py`
  (packmodel, `design/model.json`) or `calc/accalc/drawing.py`. Never hand-drawn or generative
  images for engineering content.
- Generative images are only for editorial illustration, never for a part, joint or calculation.

## Dimensioned drawings

- Every part's size comes from `design/parameters.json`; the cut list and parameters give the
  sizes. A reader never scales from a screen: use the dimensions.
- Drawings carry their part ids and titles so the instructions, BOM and cut list can reference them.

## Consistent isometric equipment drawings

- One isometric style across a pack's figures: `accalc/drawing.py` `draw_iso` gives shaded
  isometric views with optional labels, highlights and exploded offsets. Use it for the general
  arrangement and the construction steps so the family looks consistent.
- Step figures are drawn from the same model as the general arrangement (`tools/figures.py`), so
  they cannot drift from the design.

## Look and photographs

- Site look: warm off-white, charcoal type, muted forest green; figures use the same line weight
  and palette as the site.
- Build photos once builds begin: commissioning evidence photographs live in `evidence/` and are
  referenced from the acceptance tests, not illustrated from imagination.

## Status

- `tools/model.py` (packmodel) draws the current packs' three-view general arrangement, CAD and
  parts list. `accalc/drawing.py` (v3) adds isometric, exploded, cutting-plan and nameplate
  drawings for the stream's packs.
- Regenerating an existing pack's drawings waits for its next revision after independent review;
  a pack under review keeps the files its review names.
