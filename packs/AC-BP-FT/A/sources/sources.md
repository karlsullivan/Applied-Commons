# Sources

AC-BP-FT revision A. Every source this pack relies on, with URL, licence and what it supports. The pack relies on no source whose licence forbids the use made of it; nothing is copied from a design whose licence is unknown or restricted.

| Key | Source | Used for | Access | Licence |
|---|---|---|---|---|
| S1 | Applied Commons technology record ws-fixture-tables, revision A (2026-12-27), findings 3768, 3769, 3771, 3772, 3773, 3774, 3775 | flatness reference and commercial anchors (3768, 3769); DIY cost anchor (3771); stitch/skip welding, levelling feet, bare grounded top (3772); grid systems not interchangeable (3773); cold-shop condensation rust and coating interval (3774); spatter is routine (3775) | internal record, read 2026-12-28 | Applied Commons (CERN-OHL-S-2.0 design files / CC-BY-SA-4.0 documents) |
| S2 | OSHA 29 CFR 1910.252, General requirements (welding, cutting, brazing): 1910.252(a)(1)(i) fire prevention, 1910.252(c) ventilation | the duty that, because fixtured work cannot readily be moved, all movable fire hazards in the vicinity are taken to a safe place; fume and coating hazards under (c) | https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.252, read 2026-12-28 | US public regulation, not copyright-restricted; cited, not reproduced beyond the quoted clause |
| S3 | WEBzaytsev/welding-table-generator (public repository README) | the public D16/50 grid profile: 16 mm holes, 50 mm pitch, 25 mm edge offset; used only to confirm the declared grid system's dimensions, no code or geometry copied | https://github.com/WEBzaytsev/welding-table-generator, read 2026-12-28 | MIT (permissive) |
| S4 | EN 10025-2:2019, Hot rolled products — Technical delivery conditions for non-alloy structural steels | the S235JR grade for plate and frame; minimum yield 235 MPa at thickness <= 16 mm (widely reproduced value) | standard, purchase required; scope confirmed via the public EN 10025 description, read 2026-12-28 | copyright standard; cited, not reproduced |
| S5 | Fireball Tool, HD Welding Fixture Table 78x54 product page | the commercial anchor: 3/4 in holes on a 2 in proprietary grid (confirms the Fireball system is distinct from D16/50), published flatness figures; read to confirm finding 3768's claims | https://www.fireballtool.com/products/fireball-tool-welding-table-78-x-54, read 2026-12-28 | commercial product page; facts used for comparison only, no text copied |

Notes:

- S1 findings carry their own confidence weights in the record (3768: 0.75, 3769: 0.65, 3771: unverified single field report, 3772: 0.55 guide-level, 3773: 0.75, 3774: 0.65, 3775: anecdotal). The basis uses them as anchors and assumptions, and says so; none is treated as measured data for this design.
- The values of S4 used here (grade, minimum yield by thickness band) must be confirmed from the mill certificate of the plate and section actually bought; the costs and materials stages record the grade purchased.
- No price from S5 or from any retail listing is used as a specification; the costs stage prices the bill of materials in euro from listings read at that stage.
