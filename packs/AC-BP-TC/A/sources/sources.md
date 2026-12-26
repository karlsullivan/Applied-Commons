# Sources — AC-BP-TC revision A

Every source this pack relies on, with URL, licence and what it supports. All six were retrieved and verified in the drafting workspace (SHA-256 pins recorded for the PDFs; verbatim quotes checked against the fetched text). No source is cited that was not actually retrieved.

| Key | Source | Used for | Licence / access | Pinned |
|---|---|---|---|---|
| S1 | US OSHA, 29 CFR 1910.176 "Handling materials — general" (secure storage (b), housekeeping (c)) | storage-stability and housekeeping principles applied to the hanging load and the maintenance/limits-of-use sections | U.S. public domain (federal regulation); https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.176, read 2026-12-22 | sha256 02a798306f18daf407f2252cbe988549b88136a7211171acc5972721126ef2d3 |
| S2 | ITW/Tapcon, "Performance Tables — Blue, White, Stainless" (concrete and CMU screw load tables) | concrete and masonry screw tension/shear ultimate values and the 25% safe-working-load rule | Manufacturer technical data, free to read; https://www.tapcon.com/data-sheets/charts_performancetables_bluewhitestainless_v0-(1).pdf, read 2026-12-22 | sha256 cb39e191d5ec0f8ee7f8c6c993b2064d8e1399bde29f82c37ca435760d72fae4 |
| S3 | NCMA TEK 12-3C, "Design of Anchor Bolts in Masonry" (NCMA Technical Note) | the rule that post-installed anchors follow the manufacturer's literature; anchor embedment guidance | NCMA technical note, reproduced on a public mirror; https://www.multibriefs.com/briefs/ncmaorg/TEK_12-03C.pdf, read 2026-12-22 | sha256 1ffcdbdc6e6bea0744d85b040452f180b8454a45cdab586025bfdd05af5c9cbb |
| S4 | Metsä Wood, "Birch ply: technical data and design for concrete formwork" (Form / FormPLUS strength table, 18 mm standard lay-up) | plywood characteristic bending strength, modulus, planar shear and mass per m² for the carcass and back-panel check | Manufacturer technical data, free to read; https://www.metsagroup.com/contentassets/139c3bf415c04a2e981d33add1e8dc36/metsa_wood_plywood_for_concrete_formwork_technical_data.pdf, read 2026-12-22 | sha256 b527ee9668980979a77c844c1a91f22390f940dff4191c583521abbf6b5f644b |
| S5 | Suburban Toolbox, "French Cleat: How Much Weight It Holds & How to Hang Heavy Wood" | real-world cleat capacity figures (per-cleat and per-lag) and cleat construction (45°, plywood into studs) | Public web article; commercial use not asserted — quoted as guidance only; https://www.suburbantoolbox.com/blogs/news/french-cleat-hanging-heavy-wood, read 2026-12-22 | sha256 397832472ae5a3ba65483bb8855595f762dde6bd29657c2c425809a9474c3d90 |
| S6 | Krovel Furniture Co., "Determining Weight Capacity: How Much Can a French Cleat Hold?" | cross-check on properly-mounted cleat capacity and the stud-centre fastening requirement | Public web article; commercial use not asserted — quoted as guidance only; https://www.krovelmade.com/blogs/shop-notes/how-much-weight-will-this-hold, read 2026-12-22 | sha256 e3fead703fe26042210a4c6232ebcd967525b059614e36bedaa0bce51ad20025 |

## Verbatim quotes relied on

- S2 (Tapcon): "Safe working loads for single installation under static loading should not exceed 25% of the ultimate load capacity." Concrete screw 3/16 in @ 1-1/4 in embedment, f'c 3000 psi: 858 lb (3.8 kN) tension / 720 lb (3.2 kN) shear ultimate. Medium-weight grouted block @ 1 in: 340 lb (1.5 kN) / 730 lb (3.2 kN).
- S3 (NCMA TEK 12-3C): post-installed anchors "should be in accordance with the anchor manufacturer's literature and is beyond the scope of this TEK".
- S5 (Suburban Toolbox): a plywood cleat "fastened into two studs with lag screws or heavy structural screws is commonly good for roughly 160–200 lb — figure each lag into a wood stud at around 80–100 lb".
- S6 (Krovel): "100 pounds is not a problem for a properly mounted French cleat." Properly mounted means the anchoring screw hits the stud centre; off-centre screws "blow out the side and weaken the wall stud".
- S4 (Metsä Wood): 18 mm standard lay-up — bending strength fm 40.2 / 34.1 N/mm² (a/b), modulus E 10 048 / 7 452 N/mm², planar shear 206 / 183 N/mm², approx. weight 12.2 kg/m², thickness tolerance 17.1–18.1 mm.
- S1 (OSHA 1910.176(b)): "Storage of material shall not create a hazard. Bags, containers, bundles, etc., stored in tiers shall be stacked, blocked, interlocked and limited in height so that they are stable and secure against sliding or collapse." 1910.176(c): "Storage areas shall be kept free from accumulation of materials that constitute hazards from tripping, fire, explosion, or pest harborage."

## Notes on use and licence

- S1 is a U.S. federal regulation and is in the public domain; it is cited for its storage-stability and housekeeping principles, applied by analogy to a wall-hung load.
- S2, S3 and S4 are manufacturer/industry technical data, free to read. Values are used, not reproduced in full; the pack quotes only the rows and rules it relies on.
- S5 and S6 are public web articles giving real-world capacity guidance. They are **not** engineering standards and are used only to cross-check the order of magnitude of cleat capacity and to state the stud-centre fastening requirement. No commercial reuse of their text is asserted; short quotes are used for attribution.
- No priced source, tool-weight source, or test report was available for this design; the stated load and the dynamic factor are flagged as assumptions to check in `design-basis.md`.
