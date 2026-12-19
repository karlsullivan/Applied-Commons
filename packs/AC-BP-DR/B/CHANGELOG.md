# Change log

## Revision B (draft, 2026-12-13)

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
