# Sources

| Key | Source | Used for | Access | Pinned |
|---|---|---|---|---|
| S1 | EN 338:2016 Structural timber: strength classes, Table 1 (C24) | timber strength, stiffness and density | standard, purchase required; values are widely reproduced | edition 2016 |
| S2 | EN 1995-1-1:2004+A2:2014 Eurocode 5: design of timber structures, general | method: kmod, gamma_M, kh, buckling (6.3.2), screws (8.2.2, 8.7.1), minimum screw spacings (Table 8.2) | standard, purchase required | edition cited |
| S3 | EN 1990:2002 Basis of structural design | partial factor 1.5 on variable actions | standard | edition cited |
| S4 | Metsä Wood, "Birch ply: technical data and design for concrete formwork", p.3, table "Strength and elasticity properties of Metsä Wood Form and FormPLUS", 18 mm standard lay-up (EN 789 values) | plywood bending strength, modulus and planar shear, weaker direction; mass per m2 | https://www.metsagroup.com/contentassets/139c3bf415c04a2e981d33add1e8dc36/metsa_wood_plywood_for_concrete_formwork_technical_data.pdf, read 2026-12-10 | sha256 b527ee9668980979a77c844c1a91f22390f940dff4191c583521abbf6b5f644b |
| S5 | EN 314-2 and EN 636 (plywood bonding classes and service conditions) | plywood specification for service class 2 | standards | cited |
| S6 | EN 204 (classification of thermoplastic wood adhesives, D3) | glue specification | standard | cited |
| S7 | Retail listings in `materials/prices.csv` | prices | public web pages, read on the dates given there | date of reading |
| S8 | HSE, "Circular saw bench (rip saw)", https://hse.gov.uk/woodworking/ripsaw.htm | take-off reach: "the distance between the saw blade spindle and the rear edge of the table is at least 1200 mm", and longer for a tall operator; a take-off table or a person to take off | public web page, page updated 2024-10-18, read 2026-12-28 | date of reading |
| S9 | AC-BP-WB revision C (Applied Commons) | frame, joints, screw set-out, calculation method and stock, adapted here | packs/AC-BP-WB/C | revision C |
| S10 | EN 1993-1-1:2005 Eurocode 3, 6.1 and 6.2.5; ISO 724 (M10 coarse thread, minor diameter 8.160 mm) | the levelling foot's stud in bending | standards | editions cited |
| S11 | EN 527-2:2016, 4.3, and EN 1730:2012, 7.2 | stability: vertical force on the edge | standards | editions cited |

Note on S4: the values are for Metsä Wood's film-faced Form plywood, which has a standard all-birch lay-up. Generic 18 mm all-birch plywood is assumed to have equal or better strength in its weaker direction. This is an assumption to check if a different lay-up is bought (for example combi plywood with conifer inner plies). The calculations use the weaker-direction values and the minimum thickness of 17.1 mm.

Note on S8: HSE gives no figure for the take-off table's height. The drop of 1 to 3 mm below the saw table is workshop practice (work leaving the blade must not meet an edge above the table, and too large a drop lets long work sag); it is a parameter, and test T8 checks it.

The standards are cited, not reproduced; only the values used are given, in `engineering/calculations/calc.py`.
