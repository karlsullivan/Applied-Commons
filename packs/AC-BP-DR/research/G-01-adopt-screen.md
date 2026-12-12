<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# G-01: screen for an open timber air-drying design to adopt

Made on 2026-12-12 by Claude Code (claude-opus-5-5) for the maintainer, before revision A. AC was searched before the design was engineered; the web screen followed.

## What AC already holds

Queries run (read only, AC database, 2026-12-12):

- `library_records` by record id: X002, K009, CAP04, PROC08, ENT07, MAT10, MAT11, MAT12, MAT51, X001, W030, LEAD06, RES04, RES34, ROUTE02, dimensional-sawmill; and names and payloads matching `timber|lumber|drying|sawmill` (about 60 records, mostly unrelated dryers and cabinets).
- `projects` by name and summary; `findings` matching `air.dry|lumber|kiln|sticker|seasoning|moisture content|timber drying|sawn` and `timber|lumber|sticker|kiln|sawn|green wood|wood moisture`.
- `design_archives` matching `dry|lumber|timber|kiln|sawmill`.
- `library_research`, `library_findings` (joined to `library_records`) and `library_tasks` for the keys above.
- `standards`: all codes, and the specification of `ac-build-pack-docs`.

| AC record | What it is | What it changed in this pack |
|---|---|---|
| PROC08 (library_records 1125) "Saw and condition timber" | process route; acceptance tests: species and grading, moisture, dimensions, drying defects; equipment X001, X002, W030 | The rack implements its conditioning step (`library_items`). Its acceptance tests set the operating guide's moisture checks and the defect record. |
| CAP04 (841, 2223) "Convert timber into usable stock" | capability; acceptance dimensions: species, moisture, dimensions, grading and yield | Same moisture and defect records; yield (volume in, volume dry) is recorded in the economics. |
| MAT11 (1029) "Sawn timber", MAT12 (1030) "Conditioned timber" | material specs: moisture, dimensions, defects | The rack's input and output; the 20% moisture end point and the records follow FPL-GTR-117 within these specs. |
| W030 (141, 1345, 2084) "Moisture meter wood" | tool, local core candidate | Named in the moisture checks, tools.csv and test T7, alongside the oven-dry method. |
| X002 (506, 1710) "Timber drying kiln" | seed item, design selection required | Not implemented. Air drying comes first; the operating guide points to X002 for drying below outdoor equilibrium. |
| X001 (505, 1709) "Portable band sawmill" | equipment | Upstream; sets the board sizes (25 and 50 mm assumed). |
| K009 (374, 1578) "Grain drying rack" | grain, not timber | Nothing. |
| ENT07 (970) "Custom sawmilling", status revenue potential not proven; library task `enterprise-evidence:ENT07` (open) | enterprise | The economics claims no saving or revenue. |
| library task `discovery:LEAD06` (open), record 2191 "Find sawmill and timber-processing design packages" | open discovery task | This pack is a timber-processing package; the G-01 screen below is evidence for it. |
| library_research 23, task `reconcile:CAP04`; library_findings 165 and 166 (record 841) | CAP04 overlaps capability `ws-woodworking`; open question whether timber conversion becomes its own capability | Manifest graph uses `ws-woodworking`. The open question is listed for the maintainer. |
| findings 826 (project 176) | L'Atelier Paysan mobile shelter with a low-pitch steel roof | A precedent for a low-slope steel roof; no values taken. |
| standards `ac-build-pack-docs` | pack documentation standard | Applied: `okh.yml`, nameplate, standards by code. No other AC standard applies. |
| design_archives | only UNHCR toilet files (project 265) matched | Nothing. |

**What AC lacked:** no design, drawing or calculation for an air-drying stack; no findings on air-drying practice, sticker size or spacing, foundation height, green densities of local species, drying times in Estonia, or Estonian snow and wind loads. All of these came from the web sources below and from engineering. AC was checked before the design was engineered, so no change to the design was needed afterwards.

## Practical-document libraries (2026-12-12, time-boxed)

| Library | Query | Found | Use |
|---|---|---|---|
| USDA Farmers' Bulletins (archive.org, US public domain) | collection `usda-farmersbulletin`, titles with lumber, timber, seasoning | FB 1975 *Farm buildings from home-grown timber in the South* (1945), p. 15-16: pile on a foundation off the ground, stickers of uniform size, a board roof, air-dry to about 20%; 1-inch pine takes 1.5 to 2 months in spring and summer, 2-inch about two weeks longer; saw in winter and pile until midsummer; boards sloped front to rear about 1 in 12. FB 1756 *Selection of lumber for farm and home building* (rev. 1958), p. 37-38: a shrinkage test of 1-inch cross-sections to judge whether stock is seasoned. | Agrees with FPL-GTR-117 on 20% and the summer times. The shrinkage test is added to the operating guide as a check without scales. The front-to-rear pile slope is not adopted: the roof keeps rain off the boards and level piers are simpler to set. |
| Canada Plan Service (CSBE archive, plan index) | lumber drying shed | No air-drying stack or shed plan found in the search; the plan index was not read in full. | None. |
| Whole Earth index (API, leads only) | air drying lumber stickers stack roof | Whole Earth review of NCAT *Drying Wood with the Sun* (1983), a solar firewood dryer. | Not relevant to sawn boards. |
| DIGAR and Estonian sources (web search in Estonian) | saematerjali õhkkuivatamine, vahepulgad | A TalTech woodworking textbook (*Puidutöötlemise õpik*, 2024) lists wood drying; its content was not read. No Estonian drying times or sticker practice found. | Open: Estonian air-drying times remain to be measured. |

Practical Action, the Appropriate Technology Library, CD3WD, New Alchemy, Gutenberg and Runeberg were not searched in the time box.

## Open-design screen

Tests, as for the earlier packs: to adopt, a design needs a confirmed open licence with no non-commercial clause, enough documentation to build without guessing, and a fit to the envelope (locally sawn boards, the workshop's tools, Estonian loads).

| # | Source | Licence | Documentation | Verdict |
|---|---|---|---|---|
| 1 | Forest Products Laboratory, *Air Drying of Lumber*, FPL-GTR-117 (1999) | No statement in the report; US Government work, public domain in the US (sources.md) | Practice: foundations, piles, stickers, roofs, yard layout, drying times, moisture measurement. Figures of piles, no dimensioned design, BOM or calculations. US yards and climate. | **Source of values.** Not a design to adopt. |
| 2 | University of Missouri Extension G5550 | All rights reserved | Short guide with a sketch of a pile and roof | Reference only. |
| 3 | Oregon State EM 8612; Ohio State F-73; Oklahoma State fact sheet; Popular Woodworking | All rights reserved | Practice guides | Reference only. |
| 4 | Web searches for an openly licensed lumber drying stack or rack design | | None with a stated open licence and dimensions found | None. |

## Conclusion

No design passes. **Invent**: a stickered pile on block piers under a strapped steel roof, using FPL-GTR-117's practice values and Eurocode loads. No file or drawing from another source is used.
