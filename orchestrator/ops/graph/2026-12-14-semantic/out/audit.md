# Entity classification audit, graph revision 2890

Read-only. Proposals from `classes.py`, applied to the live records by `audit.py`. Written by Claude Code; not an independent review.

## Hierarchy

| Level | AC record | Count |
|---|---|---|
| Need | need category, track 'need' (Maslow) | 20 |
| Enabling domain | need category, track 'enabler' | 12 |
| Capability map | need record with a map (key CM-*); the API and site call it a need | 22 (1 need record without a map) |
| Capability | capability | 237 |
| Technology | implementation without a catalogue project; a route names the access | 70 |
| Engineering project | implementation with a catalogue project; catalogue project; AC engineering pack | 176 |

Needs and domains with no capability map (12): Air and breathing, Communication and relationships, Computing and open data, Creativity and discovery, Environmental stability and resource security, Instrumentation and control, Learning, competence and achievement, Mapping and geospatial, Meaning and purposeful contribution, Personal safety and protection, Reproductive and early-life needs, Sleep and rest.

## Capabilities

237 records: capability 193, composite 8, rename 16, route 2, technology 17, tool 1. 20 approved. In several maps: env-soil-weather-monitoring (CM-FOOD, CM-SOIL), food-harvest-cleaning (CM-FOOD, CM-PRESERVE), soil-rotation-planning (CM-FOOD, CM-SOIL), soil-water-management (CM-FOOD, CM-SOIL), ws-woodworking (CM-WORKSHOP, CM-TIMBER). In no map: 37.

### Technologies recorded as capabilities

| Record | Status | Maps | Technology of | Note |
|---|---|---|---|---|
| elec-biomass-power (Biomass gasification power) | candidate | - | elec-local-generation |  |
| elec-engine-generation (Engine-generator power) | candidate | - | elec-local-generation, elec-battery-storage, con-fallback-supply |  |
| elec-micro-hydro-generation (Micro- and pico-hydro generation) | candidate | - | elec-local-generation |  |
| elec-power-conversion-control (Charge control, conversion and energy management) | candidate | - | elec-local-generation, elec-battery-storage, elec-demand-management |  |
| elec-small-wind-generation (Small wind generation) | candidate | - | elec-local-generation |  |
| elec-solar-pv-generation (Solar photovoltaic generation) | candidate | - | elec-local-generation |  |
| farm-shared-power-modules (Shared power modules (hydraulic and rotary)) | candidate | - | no functional capability yet | a shared machine module (library MOD01, MOD02) providing power to machines |
| food-aquaponics (Aquaponics (fish and plants in one recirculating system)) | approved | CM-FOOD | winter-protected-cultivation | fish production has no functional capability; aquaponics is a technology of both |
| food-growing-environment-control (Growing environment monitoring and control) | approved | CM-FOOD | winter-protected-cultivation |  |
| food-hydroponics (Hydroponics and vertical growing) | approved | CM-FOOD | winter-protected-cultivation |  |
| irrigation-control (Irrigation scheduling and control) | candidate | - | soil-water-management |  |
| mech-electric-motors (Electric motors: selection, protection and upkeep) | candidate | - | no functional capability yet | no capability for providing rotary power to machines (motor, engine, hydraulic unit, human or water power); created 2026-12-14 as shared knowledge |
| store-evaporative-cooling (Evaporative cooling) | candidate | - | store-root-cellar, off-grid-cold-storage |  |
| store-ice-and-passive-cold (Ice houses and passive refrigeration) | candidate | - | off-grid-cold-storage |  |
| trans-electric-drive-control (Electric drive controllers) | candidate | - | trans-light-cargo | motor controllers: a component of electric-assist vehicles |
| trans-road-vehicle (Road vehicle for all seasons) | candidate | - | mob-passenger-access, mob-goods-transport |  |
| ws-digital-fabrication (Digital fabrication (3D printing, CNC routing, laser cutting)) | candidate | - | ws-woodworking, ws-metal-cutting-forming, ws-design-cad |  |

### Composites: one record bundling the functions of others

| Record | Status | Maps | Overlaps |
|---|---|---|---|
| elec-metering-payment (Metering, monitoring and payment) | candidate | - | elec-service-maintenance, exc-settlement |
| food-field-crops-soil-fertility (Field and garden crop production with soil fertility) | approved | CM-FOOD | food-soil-preparation, food-sowing-transplanting, food-pest-weed-management, food-harvest-cleaning, soil-rotation-planning, soil-cover-organic-matter, soil-nutrient-acidity |
| food-planning-distribution (Food planning, information and local distribution) | approved | CM-FOOD | store-storage-planning, exc-demand-aggregation, exc-delivery-collection |
| health-offline-reference (Offline health reference) | candidate | - | comms-offline-knowledge, skl-learning-materials |
| waste-solid-recovery (Solid waste segregation, composting and residuals) | candidate | CM-MATERIALS | mat-source-demand, mat-collection-storage, mat-item-recovery, mat-regional-recycling, mat-hazardous-streams, san-nutrient-recovery |
| water-community-treatment (Community water treatment) | candidate | CM-WATER | water-treatment-selection, water-filtration, water-disinfection |
| water-household-treatment (Household water treatment) | candidate | CM-WATER | water-treatment-selection, water-filtration, water-disinfection, safe-water-storage |
| ws-mechanical-maintenance (Mechanical maintenance and heavy handling) | candidate | CM-WORKSHOP | mnt-fault-response, mnt-tasks-triggers, mech-power-transmission, ws-workshop-handling-storage |

### Routes recorded as capabilities

| Record | Status | Maps | Proposed |
|---|---|---|---|
| food-farm-tools-self-build (Self-built and repaired farm tools) | approved | CM-FOOD | Obtain and maintain farm tools and implements: self-build is one route beside buying, sharing and repair |
| food-seed-commons (Seed saving and open seed varieties) | approved | CM-FOOD | Obtain seed suited to the site: saving open-pollinated seed is one route beside buying and exchange |

### Functional, but named after a technology (rename only, scope unchanged)

| Record | Status | Maps | Proposed name |
|---|---|---|---|
| comms-internet-backhaul (Internet connection to a rural property) | approved | CM-COMMS | Connect the property to the internet |
| comms-offgrid-messaging (Off-grid messaging) | approved | CM-COMMS | Exchange messages without mobile networks or internet |
| comms-sensor-network (Long-range sensor network (LoRaWAN)) | approved | CM-COMMS | Collect sensor readings across the property |
| mat-ceramics (Ceramics: clay preparation, forming and kiln firing) | candidate | - | Make fired clay products |
| safety-fire-co-alarms (Smoke and carbon monoxide alarms) | candidate | - | Detect fire and carbon monoxide at home |
| shel-indoor-air-cleaning (Indoor particle filtration) | candidate | - | Remove smoke and fine particles from indoor air |
| shel-insulation-airtightness (Thermal insulation and airtightness) | candidate | CM-THERMAL | Limit heat loss through the building envelope |
| store-hermetic-dry-storage (Hermetic and dry grain storage) | candidate | CM-PRESERVE | Store dry grain and pulses safely |
| store-root-cellar (Cool, humid storage (root cellars)) | candidate | CM-PRESERVE | Keep produce cool and humid |
| trans-light-cargo (Cycling and light cargo transport) | candidate | CM-MOBILITY | Make short trips and move light loads locally |
| water-filtration (Turbidity reduction and pathogen removal by settling and filtration) | candidate | CM-WATER | Reduce turbidity and remove pathogens physically |
| ws-casting-forging (Casting, forging and heat treatment) | candidate | - | Form metal parts by casting and hot working |
| ws-hand-tools-fastening (Hand tools, fastening and finishing) | candidate | CM-WORKSHOP | Assemble, fasten and finish parts |
| ws-machining (Machining: turning, milling, drilling and grinding) | candidate | CM-WORKSHOP | Make precise turned, milled and ground parts |
| ws-metal-fabrication-welding (Join metal: fasteners, brazing and welding) | candidate | CM-WORKSHOP | Join metal components |
| ws-woodworking (Woodworking: cutting and shaping timber stock) | candidate | CM-WORKSHOP, CM-TIMBER | Cut and shape timber parts |

### In no map

| Record | Class | Would serve |
|---|---|---|
| clean-cooking | capability | CM-THERMAL or CM-FOOD |
| elec-biomass-power | technology |  |
| elec-engine-generation | technology |  |
| elec-metering-payment | composite |  |
| elec-micro-hydro-generation | technology |  |
| elec-power-conversion-control | technology |  |
| elec-small-wind-generation | technology |  |
| elec-solar-pv-generation | technology |  |
| farm-shared-power-modules | technology |  |
| farm-traction-earthmoving | capability | CM-SOIL or CM-INFRA |
| food-processing-milling-pressing | capability | CM-FOOD or CM-PRESERVE |
| food-small-ruminants-bees | capability | CM-FOOD (split from the approved poultry capability) |
| health-first-aid | capability | household-health-and-home-safety (a need with no map) |
| health-offline-reference | composite |  |
| health-tick-borne-disease-prevention | capability | household-health-and-home-safety |
| irrigation-control | technology |  |
| mat-ceramics | rename | CM-MATERIALS or CM-INFRA |
| mat-essential-chemicals | capability | CM-WATER (chlorine) and CM-SANITATION (soap) |
| mat-mineral-building-materials | capability | CM-INFRA |
| mech-electric-motors | technology |  |
| mech-power-transmission | capability |  |
| safety-fire-co-alarms | rename | household-health-and-home-safety |
| safety-radon | capability | household-health-and-home-safety or CM-THERMAL |
| san-greywater-treatment | capability | CM-SANITATION (a waste stream with no pathway) |
| san-urine-management | capability | CM-SANITATION (a waste stream with no pathway) |
| shel-indoor-air-cleaning | rename |  |
| store-evaporative-cooling | technology |  |
| store-ice-and-passive-cold | technology |  |
| store-refrigeration-design | tool |  |
| trans-asset-tracking | capability |  |
| trans-electric-drive-control | technology |  |
| trans-road-vehicle | technology |  |
| trans-snow-travel | capability | CM-MOBILITY (conditional on snow) |
| ws-casting-forging | rename | CM-WORKSHOP (improved, optional) |
| ws-digital-fabrication | technology |  |
| ws-electronics-repair | capability | CM-MAINTENANCE |
| ws-polymer-recycling | capability | CM-MATERIALS |

## Map nodes that are not functional capabilities

| Map | Status | Nodes | Not functional |
|---|---|---|---|
| CM-MOBILITY | approved | 9 | MOB03 trans-light-cargo (rename) |
| CM-FOOD | candidate | 16 | FD03 food-seed-commons (route), FD06 food-field-crops-soil-fertility (composite), FD12 food-planning-distribution (composite), FD13 food-farm-tools-self-build (route), FD14 food-aquaponics (technology), FD15 food-hydroponics (technology), FD16 food-growing-environment-control (technology) |
| CM-WORKSHOP | approved | 12 | W05 ws-woodworking (rename), W06 ws-hand-tools-fastening (rename), W08 ws-metal-fabrication-welding (rename), W09 ws-machining (rename), W10 ws-mechanical-maintenance (composite) |
| CM-TIMBER | approved | 9 | T07 ws-woodworking (rename) |
| CM-COMMS | candidate | 8 | CO02 comms-internet-backhaul (rename), CO05 comms-offgrid-messaging (rename), CO06 comms-sensor-network (rename) |
| CM-WATER | candidate | 13 | WA08 water-filtration (rename), WA10 water-household-treatment (composite), WA11 water-community-treatment (composite) |
| CM-PRESERVE | candidate | 10 | P03 store-hermetic-dry-storage (rename), P04 store-root-cellar (rename) |
| CM-MATERIALS | approved | 9 | MAT02 waste-solid-recovery (composite) |
| CM-THERMAL | candidate | 8 | H03 shel-insulation-airtightness (rename) |

Every node functional: CM-MAINTENANCE, CM-CLOTHING, CM-CONTINUITY, CM-ELECTRIC, CM-EXCHANGE, CM-CARE, CM-SKILLS, CM-SOIL, CM-SANITATION, CM-GOVERNANCE, CM-SHARED, CM-INFRA, CM-LIVELIHOOD.

## Routes and technologies

449 routes (manual 116, service 115, purchase 85, practice 51, other 21, shared 20, fabricate 18, restore 16, hire 7). 2 name an implementation, 0 of them another capability's; 244 implementations are on no route. Packs on routes: AC-BP-DR, AC-BP-PB, AC-BP-SH, AC-BP-ST, AC-BP-WB. 61 capabilities have no routes.

## Implementations

246: commercial 21, design 162, knowledge 6, technology 46, tool 11.

- Same technology under two capabilities: biosand-filter-concrete and water-cawst-biosand-v10; ceramic-pot-filter and water-ceramic-pot-filter.
- Pointing at a collection, not the design: dfab-ose-d3d (project 181); elec-libresolar-bms-c1 (project 103); elec-libresolar-mppt-2420-hc (project 103, use 446); fab-ose-cnc-torch-table (project 181); trac-ose-lifetrac (project 181, use 461).
- No project although the catalogue holds one: afridev-hand-pump (72), rope-pump (457), trac-nortracktor (460), tools-atelier-paysan (385), mach-salvage-recondition (386), forge-weygers-blacksmithing (387), mach-gingery-bootstrap (388), shel-frost-protected-shallow-foundation (389), heat-masonry-heater (390), shel-passive-house-envelope (391), elec-piggott-axial-flux-turbine (392), ferm-lactic-fermentation (393), can-usda-tested-canning (394).
- Knowledge sources recorded as technologies: cook-aprovecho-rocket-stove, ref-where-there-is-no-doctor, fa-ifrc-course, ref-wikimed-kiwix, tools-atelier-paysan, cold-solar-cold-rooms-handbook.
- Design and analysis software recorded as technologies: aqua-blueprint-design-tools, elec-watershed-model, design-energyplus, design-openstudio, design-tespy, heat-ghedesigner, water-aguaclara-design, water-usepa-treatment-models, water-watertap, san-modelica-wastewater, san-redbasica-sewer-design.

## Catalogue projects

520 records, 12 merged. Of the rest: design or software 405, tool 39, source 33, method 15, organisation 13, collection 3. Designs and software with no implementation, so no route to a capability: active 7, candidate 228, completed 21, parked 4.

| Duplicate group | Projects | Related |
|---|---|---|
| Canada Plan Service archive | 435, 454 | 475 |
| NDSU agricultural building plans | 434, 485 |  |
| New Alchemy Institute publications and designs | 438, 469 |  |
| Cold Climate Housing Research Center | 433, 455 |  |
| Libre Solar | 103, 356 | 446 |
| OSoCooL cookstove library | 198, 473 |  |
| Rocket mass heater (Evans, Jackson) | 418, 474 | 282, 256, 326 |
| Piggott / Scoraig axial-flux wind turbine | 378, 392, 412 | 379 |
| UMN Deep Winter Greenhouse | 202, 482 |  |
| OSE straw-bale house | 295, 486 |  |
| Zeer pot-in-pot cooler | 136, 470 |  |
| MIT D-Lab / CoolVeg forced-air evaporative chamber (probable) | 6, 231, 468 |  |
| PICS hermetic bags | 233, 467 |  |
| Biosand filter | 250, 488 |  |
| One Community vermiculture eco-toilet | 268, 511 |  |
| OpenInverter stm32-sine | 242, 321 |  |
| OSE Liberator compressed earth block press | 207, 314 |  |
| Open-source turbidimeter (probable) | 148, 442 |  |
| OSE LifeTrac (181 is the whole GVCS) (probable) | 181, 461 |  |

Sources, archives and libraries recorded as projects (33): 73 Lifewater Hand Pump Repair Manual [candidate]; 76 iFixit [candidate]; 77 NRCan — Energy generation & storage in cold climates [candidate]; 78 WBDG — Biomass for Heat (US DOE / NIBS) [candidate]; 79 NREL — Solar in K-12 Curriculum (public domain) [candidate]; 198 OSoCooL - Open Source Cookstove Library (EWB-HK) [candidate]; 213 Solar Cookers International / Solar Cooking Wiki [completed]; 214 IRCwash (IRC) open WASH resource hub [active]; 215 RWSN - Community Training for Hand Pump Maintenance [candidate]; 293 Earthbag Building (EarthbagBuilding.com, Owen Geiger) [candidate]; 297 Open Building Institute [candidate]; 357 OpenEI (Open Energy Information) [candidate]; 358 Energypedia [candidate]; 359 Oxygen Alliance Technical Guides [candidate]; 360 Home Power magazine archive [candidate]; 362 Third-Party Repair Wiki (wiki.thirdparty.repair) [candidate]; 363 SPC 'Sustainable Energy for All' portal (prdrse4all.spc.int) [candidate]; 364 IRC / Riva legacy WASH resource library (ircwash.org) [candidate]; 432 Appropedia [candidate]; 433 Cold Climate Housing Research Center (CCHRC) — technical library and REMOTE wall manual [candidate]; 434 NDSU Extension agricultural building plans [candidate]; 435 Canada Plan Service (historical archive on Internet Archive) [candidate]; 437 CD3WD (CD for Third World Development) [candidate]; 438 New Alchemy Institute — ecological design publications (The Green Center) [candidate]; 454 Canada Plan Service Archive (CSBE) [candidate]; 455 Cold Climate Housing Research Center (CCHRC) [candidate]; 473 OSoCooL (Open Source Cookstoves Library) — Engineers Without Borders HK [candidate]; 477 Bioenergy Lists biomass cookstove design compendium [candidate]; 483 DOE Passive Solar Home Design Guide [candidate]; 485 NDSU Building Plans (Land-Grant Universities) [candidate]; 491 USDA / Farm Security Administration farmstead water supply plans (public domain) [candidate]; 507 A Manual of Shoemaking (1912) [candidate]; 510 Urine Diverting Toilets in Climates with Cold Winters (saniHUB compilation) [candidate].

Organisations recorded as projects (13): 74 OS4BME (Open-Source Biomedical Engineering for Africa) [candidate]; 145 Potters for Peace (Ceramic Water Purifier program) [parked]; 155 OpenAgriculture Foundation / Open Ag Data Alliance (OADA) [candidate]; 210 REAP (Renewable Energy Alaska Project) [candidate]; 211 WindAid Institute [candidate]; 212 Repair Cafe International [candidate]; 282 Aprovecho Research Center - Rocket Stove / rocket mass heater [active]; 285 Open Source Seed Initiative (OSSI) [candidate]; 296 New Frameworks Natural Building - Straw Bale Buildings Research Program (Vermont) [candidate]; 311 Overture Maps Foundation [active]; 385 L'Atelier Paysan self-build farm tools [active]; 453 e-NABLE [candidate]; 456 Farm Hack [candidate].

Generic methods (technologies) recorded as projects (15): 283 Root cellar - open, documented underground food-storage technique [candidate]; 284 Polytunnel / Hoop house - open, documented low-cost growing structure [candidate]; 294 Earthbag Dome / Superadobe 'Nubian Zigzag' curved-wall construction [candidate]; 315 Cordwood masonry (Flatau / Cordwood Construction Resources) [candidate]; 340 Ice house / ice harvesting (documented local-materials design) [candidate]; 386 Machine tool reconditioning (hand scraping, Connelly) [candidate]; 389 Frost-protected shallow foundation (FPSF) [candidate]; 390 Masonry heater (kachelofen / contraflow) [candidate]; 391 Passive House envelope method [candidate]; 393 Lactic fermentation of vegetables [candidate]; 394 USDA tested home canning procedures [candidate]; 423 Gifford-Wood How to Harvest Ice (1912, public domain) [candidate]; 488 Biosand (bio-sand) water filter [candidate]; 489 Sand dam (rain-harvested subsurface dam) [candidate]; 490 Ice Stupa (artificial glacier, Ladakh) [candidate].

Collections recorded as projects (3): 103 Libre Solar Project (open DC energy building blocks: charge controllers, BMS, energy management, OER) [candidate]; 181 Open Source Ecology - Global Village Construction Set (GVCS) [candidate]; 356 Libre Solar [candidate].

## Means-of-production library

| Section | Records | Level | Mapping status | Links |
|---|---|---|---|---|
| capabilities | 32 | capability taxonomy of its own (CAP01-32): coarser than the graph's capabilities | PROPOSED_PENDING_AC_RECONCILIATION: 32 | category:confirmed 43, capability:confirmed 86 |
| community_systems | 8 | productive systems (COM01-08): the maps list them; supporting | - | - |
| industries | 10 | industrial domains (IND01-10): a grouping beside the graph's categories | - | - |
| shared_modules | 10 | modules (MOD01-10): equipment, supporting | - | capability:candidate 14 |
| process_routes | 45 | processes (PROC01-45): supporting | - | capability:candidate 3 |
| items | 837 | equipment and materials: supporting | - | capability:candidate 13 |
| designs | 19 | designs (DES01-19): engineering projects | - | project:confirmed 13 |
| enterprises | 22 | enterprises: supporting | - | - |

Confirmed library CAP links by the class of the graph capability they point at: rename 16, composite 7, capability 47, route 1, tool 1, technology 14.

