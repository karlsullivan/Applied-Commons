# Sources

| Key | Source | Where | Licence | What it supports |
|---|---|---|---|---|
| S1 | Joseph Moxon, *Mechanick Exercises* (joinery, 1677; reissued 1703) | https://archive.org/details/mechanickexercis00moxo | public domain | The form: two screws through two chops, the work held between them at the bench's front edge. |
| S2 | EN 338:2016, Structural timber: strength classes | standard, referenced | © CEN; referenced, not copied | C24 values: f_m,k 24, f_c,0,k 21, f_c,90,k 2.5, f_v,k 4.0 N/mm2; E_0,mean 11 000 N/mm2; density 350 characteristic, 420 mean. |
| S3 | EN 1995-1-1:2004+A2:2014, Eurocode 5: design of timber structures | standard, referenced | © CEN; referenced, not copied | k_mod (Table 3.1), gamma_M (Table 2.3), k_h (3.2), k_cr (6.1.7), embedment (8.5.1.1, (8.32), (8.33)), washer bearing 3.0 f_c,90,k (8.5.2(2)), axially loaded screws (8.7.2, Table 8.6), service classes. |
| S4 | EN 1993-1-8:2005, Eurocode 3: design of joints | standard, referenced | © CEN; referenced, not copied | Bolt classes (Table 3.1: class 8.8, f_yb 640, f_ub 800 N/mm2) and tension resistance (Table 3.4). |
| S5 | EN 1990:2002, Basis of structural design | standard, referenced | © CEN; referenced, not copied | The factor 1.5 on variable actions. |
| S6 | EN 527-2:2016, Office furniture: work tables, and EN 1730:2012, Furniture: tables, test methods | standards, referenced | © CEN; referenced, not copied | The 750 N vertical force on a table's edge (EN 527-2 4.3, test method EN 1730 7.2), used here as the force on the open front chop. |
| S7 | Fastener standards: DIN 976-1 (threaded rod), ISO 898-1 (property classes), DIN 934 and ISO 4032 (hex nuts), DIN 436 (square washers), DIN 9021 and ISO 7093-1 (large washers), DIN 1587 (acorn nuts), DIN 603 (carriage bolts), DIN 315 (wing nuts) | standards, referenced | © DIN, ISO; referenced, not copied | Part dimensions in `design/parameters.json`. |
| S8 | Rotho Blaas, HBS screw technical data (ETA-11/0030) | https://www.rothoblaas.com/attachments/646/HBS-en.pdf | © Rotho Blaas; referenced, not copied | An example of the structural screw the base joint needs; its assessment gives the values A11 assumes: f_head,k 8 N/mm2 for wood-based panels 12 to 20 mm thick. |
| S9 | AC-BP-WB revision B, the companion bench | packs/AC-BP-WB/B | CC-BY-SA-4.0 (documents), CERN-OHL-S-2.0 (design) | The bench's mass, centre of mass, tipping edges, top and rail positions used in checks B1 to B6 and C12. |
| S10 | Retail listings | `materials/prices.csv` | public listings | Prices, read on the dates given there. |
| S11 | Finnish Forest Industries Federation, *Handbook of Finnish Plywood* | https://koskisen.fi/wp-content/uploads/materials/Handbook-of-Finnish-Plywood.pdf (read 2026-12-29; sha256 8b18d0f588b0df5f…) | © the publisher; referenced, not copied | Birch plywood, 18 mm, 13 plies, characteristic: bending 40.2 along and 34.1 across the face grain, compression 27.2 and 24.8 (Table 3-2), panel shear 9.5 N/mm2 (Table 3-7); bearing on the face 9 N/mm2 (section on floors). |

## What was read

The standards S2 to S7 were not retrieved for this revision. The values used are their published values as widely reproduced. Neither the author nor the reviewer checked them against the standards' text. S8 was read for AC-BP-WB revision B and not re-read here. S11 was read for this revision. The retail listings were read on the dates in `prices.csv`; some carry older dates on the sellers' pages, as their notes say.
