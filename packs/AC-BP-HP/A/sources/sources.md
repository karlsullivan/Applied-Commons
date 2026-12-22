# Sources — AC-BP-HP revision A (Afridev hand pump), basis-stage draft, 2026-12-22

AC-BP-HP revision A — draft; not a released pack. Every figure in `design-basis.md` and
`design/parameters.json` traces to a source below. Quotes are verbatim from the fetched
evidence files (whitespace-insensitive); the citation ledger for this task (`ledger.json`)
holds the same quotes with `source_uri` fields.

## 1. Afridev Installation and Maintenance Manual, Revision 2-2007 (SKAT / RWSN)

- Publisher: SKAT - HTN Publication / SKAT-RWSN; first edition 1995, revised edition 2-2007 (Karl Erpf).
- URL: https://www.rural-water-supply.net/_ressources/documents/default/286.pdf
- Ledger id: 1
- Rights: "Copyright: SKAT - RWSN — Provided the source SKAT - RWSN is acknowledged, extracts of this publication may be reproduced." (manual front matter). Extracts used in this pack carry that acknowledgement.
- Evidence file: `evidence/afridev_manual.txt` (full text extraction of the PDF, page-delimited).

Figures taken from it (with manual section numbers):

- Well siting: elevated place; at least 40 m from a latrine and uphill; at least 30 m from a cattle kraal and uphill; away from depressions (§4.1.2).
- Platform: concrete layer 12 cm, tamped (§4.5.3); wire netting panels 1.7 x 1.7 m, mesh 50 x 50 x Ø3 mm (§4.3.2); drainage channel at 2 % gradient (§4.5.4); cement work cured at least one week and watered regularly during curing (§4.6).
- Disinfection: "Mix 300 grams of bleaching powder thoroughly in 15 litres of water in a bucket and pour the solution into the borehole."; dug wells "between 150 to 200 grams of bleaching powder per cubic meter water" (§4.9).
- Rising-main jointing: 115 mm bell-end insertion mark (§5.3.6); chamfered 5 x 15 degrees inside and outside (§5.3.8); jointing surfaces roughened with "sand paper 60 – 80 grit" (§5.3 tooling list); cleaned with cleaning fluid free of oil or grease (§5.3).
- Test pumping: "the test pump should be set for 1000 litres per hour (maximum)" to find the DWL (§5.1.2); marginal holes yield test at approx. 800 litres/hour (§5.1.2).
- Cylinder placement: "The cylinder should always be placed below the static water level" and "the bottom of the cylinder should not be placed below the dynamic water level" (§5.2).
- Rod option table (p6): MS threaded option A drawing A2206, SS threaded option B drawing A2209, SS hook & eye option C drawing A2110, FRP brass connectors option D drawing A5889. Legend flags, read from the rendered page image (the text extraction lost the "<" glyph and the footnote markers): option A "not recommended when PH value is < 6.5"; option C "not any longer recommended".
- Commissioning: "Water discharge (approx. 40 strokes per minute) is above 16 litres" (§6.2.29); discharge test "The water collected should be generally not less than 15 litres" in one minute at ~40 full strokes/min (§7.1.4); "about six full strokes are required for lifting the water by 1 m" (§6.2.28); initial priming strokes = installation depth ÷ maximum stroke (§6.2.27); flush "approximately 30 minutes" before first use (§6.2.32); first water may be turbid and smell of chlorine, clearing after 15-30 minutes (§6.2.28).
- Leak check: "If more than 5 strokes are required before water comes out from the spout, it means the pump is leaking" (§7.1).
- Deep installations "between 30 to 45 m" use Resting tool B2415 and Connecting tool B2420 (§8.2.1).
- Maintenance: preventive not breakdown-based (§8.0); weekly checks of flange bolts, fulcrum and hanger pins (§7.1); diagnosis via the Trouble-Shooting Chart, Annex I (§8.1).

Blank figures in the printed manual (recorded, not filled in):

- §6.1.8 "Allow the joint to set at least for ___ minutes" — the number is blank in the printed text. The safety review's "5-minute set per joint" is an assumption, not a manual figure.
- §6.1.7 "___ mm, Nylon rope" — the rope diameter is blank. The safety review's "6 mm nylon rope" is an assumption, not a manual figure.

## 2. RWSN public-domain handpump page — Afridev

- URL: https://www.rural-water-supply.net/en/implementation/public-domain-handpumps/afridev
- Ledger id: 3
- Evidence file: `evidence/afridev_page.txt` (extracted text).

Figures taken from it:

- "The Afridev Pump is a conventional lever action handpump. It is designed for heavy-duty use, serving communities of up to 300 persons. The maximum recommended lift is 45 m."
- Pump head, handle and stand galvanised steel; rods stainless steel or FRP; rising main PVC-U Ø 63 mm; cylinder PVC-U Ø 50 mm with brass liner; plunger and foot valve brass or plastic.
- "Maximum Stroke: 225 mm"; "Cylinder dia.: 50.0 mm"; "Depths to be used: 10-45 m"; "Population served: ~ 300 people"; "Households: 30 - 50 hh"; "Water cons.: 15 - 20 lt/per capita"; "Approx. discharge (75 watt input) 1.4 m3/hour @ 10 m head, 1.1 @ 15 m, 0.9 @ 20 m, 0.7 @ 30 m".
- "It is fully corrosion resistant, easy to install and has excellent potential for community-based maintenance."

## 3. RWSN public-domain handpump page — India Mark II (comparison only)

- URL: https://www.rural-water-supply.net/en/implementation/public-domain-handpumps/india-mark-ii
- Ledger id: 4
- Evidence file: `evidence/markii_page.txt` (extracted text).

Used only as a comparison point for the design selection: "The India Mark II Pump is a robust conventional lever action handpump. It is designed for heavy-duty use, serving communities of 300 persons. The maximum recommended lift is 50 m." and "The India Mark II pump is not corrosion resistant." The Afridev's corrosion-resistant rod options and community-maintenance design are the reason this pack designs around the Afridev.

## 4. India Mark II Installation & Maintenance Manual (ed. 2008, RWSN) — retrieved, not used

- URL: https://www.rural-water-supply.net/_ressources/documents/default/1-328-34-1384355371.pdf
- Ledger id: 2
- Evidence file: `evidence/markii_manual.txt` (extracted text).
- Retrieved during source discovery; no figure from it appears in this pack. Listed for completeness of the retrieval record.

## Notes on confidence

- All quotes above were attached to ledger sources with verbatim-evidence matching (`quote_in_evidence` passed); the matching quotes live in `ledger.json` under each source's `quotes` list.
- The manual is Revision 2-2007; national standards (e.g. current WHO water-quality guidance, national borehole codes) are not yet incorporated — flagged as a basis-stage gap in `design-basis.md`.
- Derived values (cylinder area, stroke volume) are marked as derivations in `design/parameters.json` and are arithmetic, not quoted figures.
- Two figures the safety review relies on (5-minute joint set; 6 mm nylon rope) are blank in the manual's printed text and are carried as assumptions in `design/parameters.json`, not sourced figures.
