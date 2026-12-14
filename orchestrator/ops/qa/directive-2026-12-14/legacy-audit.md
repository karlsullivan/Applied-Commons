# Legacy knowledge audit, 2026-12-14

Directive 2026-12-14, section 7. Read-only, at graph revision 3684; `legacy_audit.py` finds the candidates by address and text matching, and each group below was then read. Written by Claude Code; not an independent review.

## Result

| Check | Found | Proposed |
|---|---|---|
| Repeated research findings | none: 0 exact and 0 near repeats among 1,579 findings (word overlap 0.55 or more); a read of the largest project's findings shows distinct, sourced claims | nothing |
| Duplicate sources | 6 groups: one document held under 2–3 keys | keep every row; the duplicates become aliases and their claims move to one key |
| Repeated citations | 2,675 of 11,759 evidence rows cite an address another job already cited for the same project; each row is one job's citation with its own note | keep the rows; project pages list each source once |
| Overlapping projects | 2 duplicate pairs; 4 related pairs with no relation | merge the pairs; record the relations |
| Conflated capabilities | 5 off-map records described by technology or bundling functions | none now: improve the descriptions; split or retire when a map needs them |
| Redundant modules | 1 group of 3 modules for one function; 2 modules not linked to their project | consolidate the group; link the 2 |
| Superficial descriptions | 7 capabilities and 3 implementations described in one short line | rewrite them from their sources |

AirGradient, OpenEnergyMonitor and Ushahidi were merged in piece 5; their projects, implementations and sources are single now.

## Duplicate sources

| Document | Keep | Duplicates (become aliases) |
|---|---|---|
| CAWST Biosand Filter Manual, version 10, 2009 | `cawst-bsf-manual-2009` (85) | 27, 353: the same PDF on SSWM and CTAHR |
| IFRC International First Aid, Resuscitation and Education Guidelines 2025 | 401 (the PDF) | 228 (library catalogue entry), 400 (document page) |
| Compendium of Sanitation Systems and Technologies, 2nd revised edition | `eawag-compendium-2014` (39) | 292 (Eawag copy) |
| EN 15250:2007, slow heat release appliances | 426 (BS EN) | 450 (DS/EN, the same European text) |
| Universal Pellet Extruder V3 | `gh-pellet-extruder` (199) | 319 (GitHub API address) |
| Open-Source Plastic Lab | `gh-plastic-lab` (200) | 320 (its README) |

Not duplicates: IFRC 2020 and 2025 editions; CAWST 2016 copy (299, edition unclear); Power Cube wiki and project page; NorTrackTor page and report; chimney dryer manual and page.

## Projects

Duplicates, to merge (the merge keeps sources, findings, questions, relations and history):

- 468 "MIT D-Lab / Solar Freeze forced-air evaporative cooling chamber" into 231 "MIT D-Lab CoolVeg forced-air evaporative cooling chamber": the same design page.
- 442 "Affordable Open-Source Turbidimeter" into 148 "wash4all open-turbidimeter-project": Kelley et al. 2014 (Sensors 14(4):7142) documents the wash4all design; both cite the repository and the paper.

Related, with no relation recorded:

| Project | Relation | Project |
|---|---|---|
| 461 OSE LifeTrac | part of | 181 OSE Global Village Construction Set |
| 475 Canada Plan Service "Ventilation of barns" | part of | 454 Canada Plan Service Archive |
| 237 CCHRC Passive Refrigeration | part of | 433 CCHRC technical library |
| 371 OpenMRS telemedicine-consult module | uses | 99 OpenMRS |

## Capabilities and technologies

Off-map records whose description is a technology or bundles functions. They stay as they are until a map needs them, so no taxonomy change is made for them now:

- ws-polymer-recycling: shredding, extrusion and moulding of plastic; its stock is MAT05 for plastics, its moulded parts fabrication.
- food-processing-milling-pressing: milling, pressing, butchery and dairy in one record (the meal preparation gap).
- trans-snow-travel and trans-asset-tracking: described as snowmobiles and GPS.
- san-bathing-laundry (on CLOTHING and SANITATION): bathing and laundry in one record.

## Modules

- tank-level-monitor, water-level-telemetry-node and water-storage-telemetry-node: three records for one function on project 39 (ESP32 level sensing and telemetry). Keep one, carrying the others' BOM lines and notes.
- ac-emon-th-temperature-node and point-of-use-biosand-filter have no project link; their projects are 153 (OpenEnergyMonitor) and 250 (CAWST biosand filter). solar-disinfection-unit has no project; SODIS is held as a source (Eawag manual), not a project.
- Seven sleep modules have no project; they belong to the deferred sleep gap.

## Descriptions

Capabilities: trans-asset-tracking, trans-snow-travel, clean-cooking, san-greywater-treatment, shel-indoor-air-cleaning, san-bathing-laundry, food-small-ruminants-bees (no purpose). Implementations: snow-used-snowmobile, evap-smartcool-iot, grain-ehgs-app. The map capabilities with short descriptions (exchange, governance, shared assets) are concise and functional; they are not superficial.

## Technology and design relationships (continued after the capability corrections, revision 3931)

Read-only scan of 277 implementations (`ops/qa/directive-2026-12-14/techaudit.py`), each flag read by hand. Corrected already: L'Atelier Paysan, now a design library realising the technology tools-farm-workshop-self-build. Proposed, not applied:

- Design and simulation tools recorded as a way of doing a physical function (role candidate_implementation): design-tespy (off-grid-cold-storage), san-modelica-wastewater (san-excreta-treatment), water-aguaclara-design (water-treatment-selection), san-redbasica-sewer-design (san-emptying-conveyance). Their peers heat-ghedesigner, water-watertap and water-usepa-treatment-models are already role alternative. Proposal: the same role, and the description says what the tool designs.
- Collections and programmes recorded as single designs: shel-open-building-institute (a CC BY-SA library of building designs) and cook-aprovecho-rocket-stove (thirty years of a research centre's cookstove work). Proposal: as for L'Atelier Paysan, describe each as a design source realising its capability's technology, or move the specific designs it holds into their own records.
- Machine-control firmware recorded as a way of doing the function: dfab-grbl, dfab-meerk40t and dfab-openbuilds-control (ws-woodworking), dfab-klipper (ws-digital-fabrication), drive-ebics (mech-machine-power). They are components of a machine, not routes to the function. Proposal: role alternative with the machine they control named, until component records exist.
- The technology layer is incomplete: 115 designs with a project realise no technology; on 45 of them the capability has technologies, none of which fits (DIY heat-recovery ventilators beside a "commercial HRV/ERV" technology; masonry heater and rocket mass heater beside a heat-pump technology). Proposal: per map, one generic technology per process (heat recovery ventilation, solid-fuel heat storage heater, composting toilet), and each design linked to it. Work, not a policy: done map by map with the map's next revision.
- Not misclassified, though the scan flagged them: control software for climate control and irrigation (ESPHome, Tasmota, Home Assistant, SIP), network services (The Things Network, Open-Meteo), offline content (Kiwix WikiMed), first-aid courses, and specific designs by organisations (the L'Atelier Paysan poultry house, the UNHCR UDDT drawings).
