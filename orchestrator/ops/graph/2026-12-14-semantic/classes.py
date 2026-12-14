"""Classification of AC records against the hierarchy of the maintainer
instruction of 2026-12-14 (semantic consolidation, section 2):

    Need -> Capability map -> Capability -> Technology -> Engineering project

Proposals for the maintainer, read by audit.py; nothing here changes a
record. A capability not listed is taken as functional and technology
neutral. Written by Claude Code from the records at graph revision 2890;
not an independent review.
"""

# A functional capability whose name or description names technologies.
# The scope stays as it is, so the new name is not a material change.
RENAME = {
    "ws-metal-fabrication-welding": "Join metal components",
    "ws-machining": "Make precise turned, milled and ground parts",
    "ws-woodworking": "Cut and shape timber parts",
    "ws-hand-tools-fastening": "Assemble, fasten and finish parts",
    "ws-casting-forging": "Form metal parts by casting and hot working",
    "comms-sensor-network": "Collect sensor readings across the property",
    "comms-offgrid-messaging": "Exchange messages without mobile networks or internet",
    "comms-internet-backhaul": "Connect the property to the internet",
    "trans-light-cargo": "Make short trips and move light loads locally",
    "safety-fire-co-alarms": "Detect fire and carbon monoxide at home",
    "shel-indoor-air-cleaning": "Remove smoke and fine particles from indoor air",
    "shel-insulation-airtightness": "Limit heat loss through the building envelope",
    "store-hermetic-dry-storage": "Store dry grain and pulses safely",
    "store-root-cellar": "Keep produce cool and humid",
    "mat-ceramics": "Make fired clay products",
    "water-filtration": "Reduce turbidity and remove pathogens physically",
}

# A technology recorded as a capability: it should be a technology
# (implementation) of the functional capabilities named, which list it as a
# route. An empty list means no functional capability exists for it yet.
TECHNOLOGY = {
    "elec-solar-pv-generation": ["elec-local-generation"],
    "elec-small-wind-generation": ["elec-local-generation"],
    "elec-micro-hydro-generation": ["elec-local-generation"],
    "elec-biomass-power": ["elec-local-generation"],
    "elec-engine-generation": ["elec-local-generation", "elec-battery-storage", "con-fallback-supply"],
    "elec-power-conversion-control": ["elec-local-generation", "elec-battery-storage",
                                      "elec-demand-management"],
    "food-aquaponics": ["winter-protected-cultivation"],
    "food-hydroponics": ["winter-protected-cultivation"],
    "food-growing-environment-control": ["winter-protected-cultivation"],
    "irrigation-control": ["soil-water-management"],
    "store-evaporative-cooling": ["store-root-cellar", "off-grid-cold-storage"],
    "store-ice-and-passive-cold": ["off-grid-cold-storage"],
    "trans-road-vehicle": ["mob-passenger-access", "mob-goods-transport"],
    "ws-digital-fabrication": ["ws-woodworking", "ws-metal-cutting-forming", "ws-design-cad"],
    "mech-electric-motors": [],
    "farm-shared-power-modules": [],
    "trans-electric-drive-control": ["trans-light-cargo"],
}

TECHNOLOGY_NOTE = {
    "food-aquaponics": "fish production has no functional capability; aquaponics is a technology of both",
    "mech-electric-motors": "no capability for providing rotary power to machines (motor, engine, "
                            "hydraulic unit, human or water power); created 2026-12-14 as shared knowledge",
    "farm-shared-power-modules": "a shared machine module (library MOD01, MOD02) providing power to machines",
    "trans-electric-drive-control": "motor controllers: a component of electric-assist vehicles",
}

# A record that bundles the functions of other capabilities, so the same
# function is described twice.
COMPOSITE = {
    "food-field-crops-soil-fertility": ["food-soil-preparation", "food-sowing-transplanting",
                                        "food-pest-weed-management", "food-harvest-cleaning",
                                        "soil-rotation-planning", "soil-cover-organic-matter",
                                        "soil-nutrient-acidity"],
    "food-planning-distribution": ["store-storage-planning", "exc-demand-aggregation",
                                   "exc-delivery-collection"],
    "water-household-treatment": ["water-treatment-selection", "water-filtration",
                                  "water-disinfection", "safe-water-storage"],
    "water-community-treatment": ["water-treatment-selection", "water-filtration",
                                  "water-disinfection"],
    "waste-solid-recovery": ["mat-source-demand", "mat-collection-storage", "mat-item-recovery",
                             "mat-regional-recycling", "mat-hazardous-streams",
                             "san-nutrient-recovery"],
    "ws-mechanical-maintenance": ["mnt-fault-response", "mnt-tasks-triggers",
                                  "mech-power-transmission", "ws-workshop-handling-storage"],
    "elec-metering-payment": ["elec-service-maintenance", "exc-settlement"],
    "health-offline-reference": ["comms-offline-knowledge", "skl-learning-materials"],
}

# A way of obtaining a capability recorded as the capability itself.
ROUTE = {
    "food-farm-tools-self-build": "Obtain and maintain farm tools and implements: self-build is one "
                                  "route beside buying, sharing and repair",
    "food-seed-commons": "Obtain seed suited to the site: saving open-pollinated seed is one route "
                         "beside buying and exchange",
}

# Software or a design aid recorded as a capability: a supporting tool.
TOOL = {
    "store-refrigeration-design": "design software for refrigeration, heat pump and absorption cycles",
}

# A capability in no map, and the map it would serve. A hint for the
# maintainer: adding a node to an approved map reopens it.
ORPHAN_HOME = {
    "san-greywater-treatment": "CM-SANITATION (a waste stream with no pathway)",
    "san-urine-management": "CM-SANITATION (a waste stream with no pathway)",
    "ws-polymer-recycling": "CM-MATERIALS",
    "ws-electronics-repair": "CM-MAINTENANCE",
    "ws-casting-forging": "CM-WORKSHOP (improved, optional)",
    "trans-snow-travel": "CM-MOBILITY (conditional on snow)",
    "farm-traction-earthmoving": "CM-SOIL or CM-INFRA",
    "food-processing-milling-pressing": "CM-FOOD or CM-PRESERVE",
    "food-small-ruminants-bees": "CM-FOOD (split from the approved poultry capability)",
    "clean-cooking": "CM-THERMAL or CM-FOOD",
    "health-first-aid": "household-health-and-home-safety (a need with no map)",
    "health-tick-borne-disease-prevention": "household-health-and-home-safety",
    "safety-fire-co-alarms": "household-health-and-home-safety",
    "safety-radon": "household-health-and-home-safety or CM-THERMAL",
    "mat-mineral-building-materials": "CM-INFRA",
    "mat-ceramics": "CM-MATERIALS or CM-INFRA",
    "mat-essential-chemicals": "CM-WATER (chlorine) and CM-SANITATION (soap)",
}

# Implementations. Without overrides: one with a catalogue project is a
# design (an engineering project realising a technology); one bought is a
# commercial solution; the rest are technologies.
IMPL_KNOWLEDGE = {
    "cook-aprovecho-rocket-stove": "a research centre's body of work",
    "ref-where-there-is-no-doctor": "a handbook",
    "fa-ifrc-course": "a training course (a service route)",
    "ref-wikimed-kiwix": "content for an offline reader",
    "tools-atelier-paysan": "a cooperative and its factsheet library",
    "cold-solar-cold-rooms-handbook": "a handbook with a design workbook",
}
IMPL_TOOL = [  # design and analysis software: supporting tools
    "aqua-blueprint-design-tools", "elec-watershed-model", "design-energyplus", "design-openstudio",
    "design-tespy", "heat-ghedesigner", "water-aguaclara-design", "water-usepa-treatment-models",
    "water-watertap", "san-modelica-wastewater", "san-redbasica-sewer-design",
]
# The same technology recorded twice under different capabilities.
IMPL_DUPLICATES = [
    ["biosand-filter-concrete", "water-cawst-biosand-v10"],
    ["ceramic-pot-filter", "water-ceramic-pot-filter"],
]
# Implementations pointing at a collection rather than the design itself.
IMPL_COLLECTION_PROJECT = {181: "Open Source Ecology GVCS (a set of about 50 machines)",
                           103: "Libre Solar Project (a family of boards)"}
# Implementations with no project where a catalogue project holds the design.
IMPL_MISSING_PROJECT = {
    "afridev-hand-pump": 72, "rope-pump": 457, "trac-nortracktor": 460,
    "tools-atelier-paysan": 385, "mach-salvage-recondition": 386, "forge-weygers-blacksmithing": 387,
    "mach-gingery-bootstrap": 388, "shel-frost-protected-shallow-foundation": 389,
    "heat-masonry-heater": 390, "shel-passive-house-envelope": 391,
    "elec-piggott-axial-flux-turbine": 392, "ferm-lactic-fermentation": 393,
    "can-usda-tested-canning": 394,
}
# An implementation whose project is a collection, and the specific one.
IMPL_BETTER_PROJECT = {"trac-ose-lifetrac": 461, "elec-libresolar-mppt-2420-hc": 446}

# Catalogue projects that are not engineering projects.
PROJECT_SOURCE = {  # archives, libraries, portals, compilations: canonical sources
    73: "hand pump repair manual", 76: "repair wiki", 77: "agency guidance", 78: "guidance site",
    79: "curriculum", 213: "wiki", 214: "resource hub", 215: "training material", 357: "portal",
    358: "wiki", 359: "guide collection", 360: "magazine archive", 362: "repair wiki",
    363: "portal", 364: "resource library", 432: "wiki", 433: "technical library",
    434: "plan archive", 435: "plan archive", 437: "document archive", 438: "publication archive",
    454: "plan archive", 455: "technical library", 477: "design compendium", 483: "design guide",
    485: "plan archive", 491: "plan collection", 507: "book", 510: "manual compilation",
    198: "design library", 473: "design library", 297: "design library", 293: "website",
}
PROJECT_ORGANISATION = {
    74: "training programme", 145: "programme", 155: "foundation", 210: "organisation",
    211: "organisation", 212: "network", 282: "research centre", 285: "seed pledge",
    296: "research programme", 311: "foundation", 385: "cooperative", 453: "volunteer network",
    456: "community platform",
}
PROJECT_METHOD = {  # a generic technology recorded as a project
    283: "root cellar", 284: "high tunnel", 340: "ice house", 315: "cordwood masonry",
    294: "earthbag dome", 389: "frost-protected shallow foundation", 390: "masonry heater",
    391: "Passive House envelope", 393: "lactic fermentation", 394: "tested home canning",
    386: "machine tool reconditioning", 423: "ice harvesting", 489: "sand dam", 490: "ice stupa",
    488: "biosand filter",
}
PROJECT_COLLECTION = {181: "GVCS: about 50 machines", 103: "Libre Solar: a family of boards",
                      356: "Libre Solar: a family of boards"}
PROJECT_TOOL = [  # design, simulation and analysis software
    15, 34, 37, 38, 59, 60, 66, 139, 174, 201, 253, 300, 327, 373, 374, 375, 376, 377, 487, 492,
    88, 90, 92, 93, 94, 223, 224, 225, 226, 228, 229, 344, 345, 426, 427, 428, 429, 430, 431,
]
# The same thing recorded more than once (probable = check before merging).
PROJECT_DUPLICATES = [
    {"ids": [435, 454], "what": "Canada Plan Service archive", "related": [475]},
    {"ids": [434, 485], "what": "NDSU agricultural building plans"},
    {"ids": [438, 469], "what": "New Alchemy Institute publications and designs"},
    {"ids": [433, 455], "what": "Cold Climate Housing Research Center"},
    {"ids": [103, 356], "what": "Libre Solar", "related": [446]},
    {"ids": [198, 473], "what": "OSoCooL cookstove library"},
    {"ids": [418, 474], "what": "Rocket mass heater (Evans, Jackson)", "related": [282, 256, 326]},
    {"ids": [378, 392, 412], "what": "Piggott / Scoraig axial-flux wind turbine", "related": [379]},
    {"ids": [202, 482], "what": "UMN Deep Winter Greenhouse"},
    {"ids": [295, 486], "what": "OSE straw-bale house"},
    {"ids": [136, 470], "what": "Zeer pot-in-pot cooler"},
    {"ids": [6, 231, 468], "what": "MIT D-Lab / CoolVeg forced-air evaporative chamber", "probable": True},
    {"ids": [233, 467], "what": "PICS hermetic bags"},
    {"ids": [250, 488], "what": "Biosand filter"},
    {"ids": [268, 511], "what": "One Community vermiculture eco-toilet"},
    {"ids": [242, 321], "what": "OpenInverter stm32-sine"},
    {"ids": [207, 314], "what": "OSE Liberator compressed earth block press"},
    {"ids": [148, 442], "what": "Open-source turbidimeter", "probable": True},
    {"ids": [181, 461], "what": "OSE LifeTrac (181 is the whole GVCS)", "probable": True},
]

# Library sections and the level each one sits at.
LIBRARY_LEVEL = {
    "capabilities": "capability taxonomy of its own (CAP01-32): coarser than the graph's capabilities",
    "community_systems": "productive systems (COM01-08): the maps list them; supporting",
    "industries": "industrial domains (IND01-10): a grouping beside the graph's categories",
    "shared_modules": "modules (MOD01-10): equipment, supporting",
    "process_routes": "processes (PROC01-45): supporting",
    "items": "equipment and materials: supporting",
    "designs": "designs (DES01-19): engineering projects",
    "enterprises": "enterprises: supporting",
}
