# Attribution

AC-BP-FT revision A.

## Upstream design

There is no upstream design. This is an Applied Commons original ("Fixture tables and work-holding (AC original)"): no open design of this technology was ready to build from, so the configuration — 1200 x 600 mm top at 850 mm height, 12 mm plate, 80 x 80 x 4 mm square-tube welded frame, D16/50 fixture-hole grid, levelling feet — was chosen and specified in-house for this revision. Its duty, dimensions and materials are each given a source or marked an assumption in design-basis.md and design/parameters.json.

The related design named in the brief, the Hitsauskurssi welding table (Finland), has an unknown licence; nothing was copied from it, and it is named here only so the decision is on the record.

## What is cited, not copied

- The D16/50 grid dimensions (16 mm holes, 50 mm pitch, 25 mm edge offset) are confirmed against the public MIT-licensed repository WEBzaytsev/welding-table-generator; no code or geometry is copied from it.
- The fire-prevention duty quoted in design-basis.md is OSHA 29 CFR 1910.252(a)(1)(i), a US public regulation, quoted in one clause and cited; the equivalent duty applies under the workplace rules of the country of use.
- EN 10025-2:2019 (S235JR grade, 235 MPa minimum yield at t <= 16 mm) is cited, not reproduced.
- Applied Commons technology record ws-fixture-tables findings 3768-3775 are internal Applied Commons material used as anchors and assumptions; their confidence weights are stated where they are relied on.
- The Fireball Tool product page is used only to confirm that the 3/4 in on 2 in grid is a distinct proprietary system; no text or geometry is copied.

## What this pack adds or changes

The pack adds, over everything it cites: the chosen configuration and its controlled dimensions (1200 x 600 x 850 mm, 12 mm plate, 80 x 80 x 4 mm frame), the declared single grid system for this revision (D16/50), the duty envelope (200 kg distributed, 100 kg on a 200 x 200 mm patch), the locally declared flatness limit derived from the 0.1 mm/m2 industry reference (0.07 mm over the 0.72 m2 top), the maintenance regime, and the acceptance criteria. The calculations, materials, costs, build, commissioning and operation stages add their own files.

## Licences

This pack's files carry the Applied Commons licences: CERN-OHL-S-2.0 for design files, CC-BY-SA-4.0 for documents, GPL-3.0-or-later for software. No non-commercial material is included; all cited external material is used under its stated licence or is a public regulation.
