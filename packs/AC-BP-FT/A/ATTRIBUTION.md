# Attribution

AC-BP-FT revision A.

## Upstream design

There is no upstream design. This is an Applied Commons original ("Fixture tables and work-holding (AC original)"): no open design of this technology was ready to build from, so the configuration — 1200 x 600 mm top at 850 mm height, 12 mm plate, 80 x 80 x 4 mm square-tube welded frame inset 100 mm from the plate edges, D16/50 fixture-hole grid, levelling feet — was chosen and specified in-house for this revision. Its duty, dimensions and materials are each given a source or marked an assumption in design-basis.md and design/parameters.json.

The closest public reference design, recorded in the pack's `reference` object, is WEBzaytsev/welding-table-generator (MIT), a browser-only welding-table layout planner. It was used to confirm the declared D16/50 grid dimensions (16 mm holes, 50 mm pitch, 25 mm origin) against its published tooling-grid documentation; no code or geometry was copied from it.

The related design named in the brief, the Hitsauskurssi welding table (Finland), has an unknown licence; nothing was copied from it, and it is named here only so the decision is on the record.

## What is cited, not copied

- The D16/50 grid dimensions (16 mm holes, 50 mm pitch, 25 mm origin offset) are confirmed against the public MIT-licensed repository WEBzaytsev/welding-table-generator; no code or geometry is copied from it.
- The fire-prevention duty quoted in design-basis.md is OSHA 29 CFR 1910.252(a)(1)(i) (movable fire hazards taken to a safe place), a US public regulation, quoted in one clause and cited; the equivalent duty applies under the workplace rules of the country of use. The guarding duty for immovable hazards is 1910.252(a)(1)(ii) and the prohibition if neither can be done is 1910.252(a)(1)(iii); the coating/fume ventilation duties are 1910.252(c)(1)(iii) and (c)(6)-(c)(9). 1910.252(b) "Protection of personnel" carries no coating-specific duty (verified clause by clause against the current eCFR text 2027-01-01); it governs fall protection, welding-cable routing, eye protection and PPE. Confined-space hot work is governed by 1910.252(a)(4) "Confined spaces" and 1910.252(b)(4) "Work in confined spaces", cited in design-basis.md and sources/sources.md.
- The welding-return path is this pack's own design decision, not a 1910.252 citation: 29 CFR 1910.252 contains no grounding or return-circuit requirement (verified clause by clause against the primary text), so the return-clamp practice is fixed here as a design requirement and the electrical duty is deferred to the applicable national code and the equipment manufacturer's instructions.
- EN 10025-2:2019 (plate, S235JR) and EN 10219-1 (frame tube, S235JRH, material number 1.0039) are cited, not reproduced; the 235 MPa minimum yield at t <= 16 mm is a widely reproduced value to be confirmed from mill certificates.
- Applied Commons technology record ws-fixture-tables findings 3768-3775 are internal Applied Commons material used as anchors and assumptions; their confidence weights are stated where they are relied on.
- The Fireball Tool product page is used only to confirm that the 3/4 in on 2 in grid is a distinct proprietary system; no text or geometry is copied.

## What this pack adds or changes

The pack adds, over everything it cites: the chosen configuration and its controlled dimensions (1200 x 600 x 850 mm, 12 mm plate, 80 x 80 x 4 mm frame inset 100 mm from the plate edges), the declared single grid system for this revision (D16/50) and its usable inner field (200 of 288 holes clear of the frame, 88 over the rails drilled but non-usable), the duty envelope (200 kg distributed, 100 kg on a 200 x 200 mm patch, 300 N / 150 N horizontal at the working height), the self-weight (142.2 kg / 1395 N, derived from the final geometry), the locally declared flatness limit over a named, located 300 x 300 mm reference area, the welding-return clamp practice, the maintenance regime, and the acceptance criteria. The calculations, materials, costs, build, commissioning and operation stages add their own files.

## Licences

This pack's files carry the Applied Commons licences: CERN-OHL-S-2.0 for design files, CC-BY-SA-4.0 for documents, GPL-3.0-or-later for software. No non-commercial material is included; all cited external material is used under its stated licence or is a public regulation. The MIT-licensed reference design is used for confirmation of published dimensions only, with attribution recorded here and in the pack's `reference` object.
