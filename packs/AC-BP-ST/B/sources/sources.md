# Sources

## Standards and data (cited, not redistributed)

- EN 1995-1-1:2004+A2:2014, Eurocode 5: design of timber structures, general rules. Strength, connection and stability method; Table 2.2 (storage is a long-term action); Table 3.2 (k_def); 5.4.4 (initial inclination 1/200).
- EN 1990:2002, basis of structural design: partial factor 1.5 on variable actions; Table A1.1, psi_2 = 0.8 for storage areas.
- EN 338:2016, structural timber, strength classes: C24 values.
- Metsä Wood, plywood technical data for concrete formwork (18 mm, standard lay-up, EN 789 values): plywood bending, stiffness and rolling shear.
- EN 314-2 and EN 636: plywood bonding class and use class.

## Storage practice

- R. C. Rietz, "Storage of Lumber", USDA Forest Service Agriculture Handbook No. 531, 1978 (public domain): kiln-dried lumber solid piled in closed sheds; plywood sags permanently between supports in long storage, so stored flat it needs a platform with cross supports no more than 2 feet apart; plywood not stored outdoors. https://www.govinfo.gov/content/pkg/GOVPUB-A-PURL-gpo29896/pdf/GOVPUB-A-PURL-gpo29896.pdf
- USDA Forest Products Laboratory, Dry Kiln Operator's Manual, chapter 10 "Log and lumber storage" (public domain): kiln-dried lumber is solid piled to limit moisture pickup; closed sheds protect it best; stickers only above 20 % moisture content. https://www.woodweb.com/knowledge_base/fpl_pdfs/chapter10.pdf
- US OSHA 29 CFR 1910.176(b): material stored in tiers shall be stacked, blocked, interlocked and limited in height so that it is stable and secure against sliding or collapse (public domain; cited for the principle).
- UK Health and Safety Executive, "Simple manual handling risk filters" (https://www.hse.gov.uk/msd/manual-handling-risk-filters.htm): guideline weights are lower for handling at high and low levels and with the arms extended. Cited for the principle that heavy stock goes between knee and shoulder height; no figures are taken from it.

## Designs consulted for the arrangement

- Roger and Judy Sanwald, "Smarter lumber rack", Fine Woodworking, 2013-10-03: https://www.finewoodworking.com/2013/10/03/smarter-lumber-rack (all rights reserved). A rack with a separate bay on the back side for sheets on edge. Read for the arrangement only; nothing is copied.

## Small-parts storage

- Gridfinity, by Zachary Freedman (Voidstar Lab), a modular storage system on a 42 mm grid. The pack sizes its shelf to the grid and holds the OpenSCAD generator for the baseplates and bins in `design/cad/gridfinity/`, copied unchanged from kennetek, gridfinity-rebuilt-openscad, MIT licence (copyright 2023 Kenneth Hodson; based on Gridfinity, MIT, copyright 2023 Zachary Freedman and Voidstar Lab LLC), https://github.com/kennetek/gridfinity-rebuilt-openscad, revision 910e22d8607fd7f5f51ad5e5cbc5287a76810bfd. The upstream LICENSE is kept in that folder.
- French cleat: a generic joinery technique (two strips ripped at 45 degrees, one on the wall, one on the hung item). No design is copied.

## Shared with AC-BP-WB and AC-BP-SH

- Material prices, the 4 mm screw model and the material values come from AC-BP-WB and AC-BP-SH revision A.
- ETA-11/0030, Rotho Blaas self-tapping screws and threaded rods, ETA-Danmark, issued 2022-01-18 (https://www.rothoblaas.com/attachments/161110/ETA_11_0030_RB_screws_2022.pdf): yield moment, withdrawal and head pull-through parameters and tensile strength of the HBS screws. A later issue is listed by EOTA; check it before release.
- Rotho Blaas HBS data sheet (https://www.rothoblaas.com/attachments/646/HBS-en.pdf): codes, threaded lengths and head diameters.

## AC library

- Item X142 "Reusable storage rack system" (UNVERIFIED_SEED, REQUIRES_DESIGN_SELECTION; output "accessible inventory"; process "organise stock").
- Capability CAP32 "Move and store materials within workshops": acceptance dimensions load ratings, stability, ergonomics and inspection; coverage state EQUIPMENT_SEEDS_ONLY, no located design.
