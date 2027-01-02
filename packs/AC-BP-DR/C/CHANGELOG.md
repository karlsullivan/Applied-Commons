# Change log

## Revision C (draft, 2026-12-28)

Value engineering of revision B (maintainer decision 2026-12-28), written by Claude Code in the maintainer's session. Not reviewed.

- Anchors: B's eight screw-in ground anchors (283.20 EUR; their hold in a given soil unknown until tested) are replaced by eight anchors, each a 500 x 500 x 50 concrete paving flag in a 600 x 600 hole, underside 650 mm below ground, with a hot-dip galvanised M12 rod (8.8) through its centre, a square washer and nuts, and a DIN 582 eye nut: 164.66 EUR (prices.csv, 2026-12-28). The total falls from 1149.83 to 1031.29 EUR.
- The weight of a flag and the backfill over it, 2.6 kN with no soil strength counted, exceeds the 2000 N proof load (ANCHOR-PROOF 0.75; ANCHOR-SOIL 0.67 under the design tension). New checks: ANCHOR-SOIL, ANCHOR-PROOF, ANCHOR-ROD, ANCHOR-ROD-BEND, ANCHOR-EYE, ANCHOR-FLAG, ANCHOR-PUNCH, ANCHOR-CLEAR.
- Each flag lies square to its strap, which now runs 8.0 degrees from vertical (anchor_offset 200, was 100; limits 150 to 450), so the rod is in tension along its own line; the lowest stack the limits allow turns the strap 3.7 degrees off it (ANCHOR-ROD-BEND 0.44). STRAP and ANCHOR take the strap's angle (ANCHOR 0.81, was 0.80).
- Build order: the anchors are dug and backfilled first (instructions step 2, steps after it renumbered), their holes 74 mm clear of the pads in plan, so no pad is built beside an open hole. T4 pulls along the rod. Maintenance: re-tension after the spring thaw; repeat T4 once in the first wet autumn. Risk 11 (digging) added; tools added for drilling the flags and cutting the rods.
- Stickers need no strength grade: they carry about 0.13 N/mm2 across the grain under the full green stack. Ripping the 45 x 95 stays the cheapest source (bought 18 x 45 and 21 x 45 laths cost about 3 to 4.2 EUR a metre in Finnish retail against 0.67 EUR per metre of sticker ripped), so the stock and cost are unchanged.
- Ground: B's description of one site's soil is replaced by the design case, topsoil over firm clay, with firmer free-draining ground covered too.
- DR-003 section A at 1:20 (was 1:15) with the anchor in section; note K added; DR-002's bought items updated.
- Unchanged and still open from B: the blocks' axial screw set-out outside EN 1995-1-1 Table 8.6 (design-basis.md); five set-out checks at a utilisation of exactly 1.00.

## Revision B (draft, 2026-12-13)

- Release corrections, 2026-12-28 (maintainer decision; written by Claude Code), answering review 1730's three minor findings:
  - Clause references: laterally loaded screws of d <= 6 mm take the nail values of Table 8.2 through EN 1995-1-1 8.7.1; axially loaded screws come under Table 8.6 (8.7.2). The purlin, seat and bearer screws in withdrawal meet Table 8.6's end and edge distances, but the 45 mm blocks are thinner than the 12d Table 8.6 assumes and two screws in a block are 5d apart against its 7d. design-basis.md and results.md state this as open for release.
  - TT95: the certificate (C18 or better, use class 3 treatment) is a gate in the instructions before P01 or P03 is cut, and a safety constraint in the manifest.
  - Roof sheet: a comparable 0.50 mm 20 mm-profile sheet's load table (Blachotrapez T-20 PLUS) and its limits are in design-basis.md and sources.md. Ruukki's own T20 documents found give no load table.
  - No geometry, quantity, price or check value changed.

- Design basis C18 (EN 338), because Estonian builders' merchants sell ungraded or C18 timber more often than C24; C24 kept as a sensitivity run (results.md, Timber grade). Procurement asks for C18 graded or better.
- The foundation beam failed bending on C18 (utilisation 1.10 with piers 150 mm in from the stack sides). Piers moved to 250 mm in (pier centres 900 mm); the lower limit of `pier_inset` is now 200 mm.
- Site: black loamy topsoil over clay. Topsoil stripped under each pier; free-draining 16-32 mm gravel pads, 200 mm deep, on the clay, standing above the ground, with a drain trench where a hole would hold water. GROUND check against 100 kPa firm clay, pad weight included.
- Ground anchors pull-tested on site before strapping (instructions step 9, T4).
- Prices added for SHEET, GRAVEL, SROOF, STRAP, ANCHOR and PRES from Finnish retailers (Netrauta, K-Rauta, Taloon); no Estonian price was found for them. The priced sheet covers 1090 mm, not the 1100 mm drawn. The roofing screw priced is 4.8 x 38.
- Screw set-out to EN 1995-1-1 Table 8.2 unchanged: already enforced by tools/build.py.

## Revision A (draft, 2026-12-12)

- First issue. An outdoor air-drying stack for locally sawn boards: concrete-block piers, treated foundation beams under every sticker line, C24 stickers, a two-frame steel-sheet roof on treated 95 x 95 bearers, strapped to ground anchors.
- Every screw is set out to EN 1995-1-1 Table 8.2 for the direction of its force; the build refuses a set-out that falls short.
- Every derived file is generated from `design/parameters.json` by `tools/build.py` and checked by `tools/check.py`.
- Open: national snow and wind values; independent review; physical build and tests; prices of sheets, gravel, roofing screws, straps, anchors and preservative.
