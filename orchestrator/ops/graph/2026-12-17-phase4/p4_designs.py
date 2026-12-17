"""Phase 4 step 2 (2026-12-17): every catalogue project resolves to a design,
the design to a technology, the technology to a capability (architecture of
2026-12-17, policies/controlling-instruction-retained.md).

The 305 projects with no implementation record get a design under an
existing technology, or under a new candidate technology of an existing
capability. Projects that are not designs are listed, not linked: knowledge
goes to the technical library, organisations are sources, and projects no
capability fits go to the maintainer. A missing relationship is better than
a wrong one.

    p4_designs.py API OUT/ [--apply]
    p4_designs.py --rollback OUT/ API"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call = cc.call

DAY = "2026-12-17"
BY = "maintainer (phase 4 go-ahead 2026-12-17; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), phase 4 catalogue designs 2026-12-17"
WHY = "architecture 2026-12-17: catalogue projects resolve to designs, technologies and capabilities"

# code: (capability, name, description, pathway, safety_critical)
NEW_TECH = {
    "air-reusable-half-mask": ("air-respiratory-protection", "Reusable half-mask respirator with replaceable filters", "Elastomeric half mask with replaceable particle or gas filters. It protects only with a fit check, the right filter and a seal on clean-shaven skin. Certified masks are bought; 3D-printed frames are unproven against EN 140 and EN 143.", "purchase", True),
    "cook-solar-panel-cooker": ("clean-cooking", "Panel solar cooker", "Folded reflective panels focus sunlight on a dark pot in a clear heat-resistant bag. The cheapest solar cooker; slower than a box cooker and needs clear sun.", "fabricate", False),
    "cook-pv-electric": ("clean-cooking", "Solar PV electric cooking", "Solar panels charge a battery or feed a well-insulated electric pot or oven directly. Cooks in variable sun; costs more than a thermal solar cooker.", "fabricate", False),
    "clo-machine-knitting": ("clo-knit-weave", "Machine knitting", "Hand-operated or computer-controlled flatbed and circular knitting machines that knit yarn into fabric, panels or tubular garments.", "fabricate", False),
    "clo-footwear-making": ("clo-footwear-care", "Making and resoling simple footwear", "Sewn moccasins and mukluks, sandals cut from tyre or sheet rubber, cemented or stitched soles, and 3D-printed soles. Not for safety or medical footwear.", "fabricate", False),
    "clo-pattern-sewing": ("clo-garment-assembly", "Sewing from patterns", "Garments and household textiles cut from paper or digital patterns, graded to body measurements, and sewn by hand or machine.", "fabricate", False),
    "gov-bookkeeping-software": ("gov-finance-controls", "Double-entry bookkeeping software", "Accounts kept as double-entry ledgers in a desktop, web or plain-text program, with budgets, reports and an audit trail members can inspect.", "other", False),
    "con-inventory-software": ("con-essential-inventories", "Stock and inventory software", "Stock records with locations, quantities, expiry dates and reorder levels, kept in a program so stocks are rotated and gaps seen early.", "other", False),
    "infra-gis-mapping": ("infra-site-assessment", "GIS site mapping", "Desktop and field GIS for mapping boundaries, utilities, watercourses, slopes and land use from survey points and open data.", "other", False),
    "con-group-sms": ("con-warning-coordination", "Group SMS messaging and check-ins", "An SMS gateway (GSM modem or provider) and software that send warnings and check-in messages to ordinary phones and collect replies; the receiving phones need no internet.", "other", False),
    "comms-amateur-radio": ("comms-offgrid-messaging", "Amateur radio (voice, packet and radio email)", "Licensed HF, VHF and UHF radio for voice, packet data and radio email (Winlink), independent of mobile networks and internet. Operators need an amateur licence.", "other", False),
    "env-soil-moisture-sensing": ("env-soil-weather-monitoring", "Soil moisture sensing", "Capacitive or tensiometer probes, logged on site or sent by radio, to time irrigation and fieldwork.", "fabricate", False),
    "grow-cold-frame": ("winter-protected-cultivation", "Cold frames", "Low glazed or film-covered boxes over beds that extend the season by weeks; vented by hand or by automatic openers.", "fabricate", False),
    "ws-fixture-tables": ("ws-workshop-handling-storage", "Fixture tables and work-holding", "Steel tables or plates with a hole grid for dogs and clamps, and printed or machined clamps and jigs, that hold work square for welding, assembly and machining.", "fabricate", False),
    "ws-modular-storage": ("ws-workshop-handling-storage", "Modular workshop storage", "Bins, baseplates and racks on a standard grid, printed or cut, that keep tools, parts and fixtures in fixed places.", "fabricate", False),
    "ws-2d-cad": ("ws-design-cad", "2D CAD drafting", "Dimensioned 2D drawings and DXF files for cutting, drilling and fabrication.", "other", False),
    "shel-light-timber-frame": ("shel-structure-envelope", "Light timber frame construction", "Studs, joists and rafters of graded timber, sheathed and braced. The usual small-building method in the Nordic countries; needs graded timber and a structural check.", "fabricate", True),
    "water-hollow-fibre-membrane": ("water-filtration", "Hollow-fibre membrane filter", "Hollow-fibre membranes of about 0.1 micrometre remove bacteria and protozoa but not viruses or chemicals, and are backflushed in use. A broken fibre passes pathogens unseen, so disinfect as well where viruses matter.", "purchase", True),
    "mat-compressed-earth-blocks": ("mat-mineral-building-materials", "Compressed earth blocks", "Damp soil, often stabilised with cement or lime, pressed into blocks in a manual or hydraulic press. Strength depends on soil grading, stabiliser and curing, and must be tested.", "fabricate", False),
    "shel-cordwood-masonry": ("shel-structure-envelope", "Cordwood masonry", "Short debarked logs laid crosswise in mortar with an insulated centre. Uses low-grade wood; slow to build; wood shrinkage and mortar cracks need detailing.", "practice", True),
    "heat-pellet-stove": ("space-heating-cold-climate", "Pellet stove", "Auger-fed wood-pellet burner with a combustion fan and controls. Steady output and low emissions; needs electricity and bought pellets.", "purchase", True),
    "harvest-root-washer": ("food-harvest-cleaning", "Barrel root washer", "A rotating mesh or slatted drum with a spray bar that washes root crops; turned by hand, pedal or motor.", "fabricate", False),
    "grow-gantry-robot": ("food-sowing-transplanting", "Gantry garden robot", "A CNC gantry over a raised bed that sows, waters and weeds to a schedule. Suits small beds; needs power, a network and maintenance.", "fabricate", False),
    "dry-heated-cabinet": ("store-drying", "Heated cabinet tray dryer", "Trays in an insulated cabinet with warm air (up to about 80 degrees C) from a burner or heater through a heat exchanger and fan, so combustion gases stay out of the food. Dries in any weather.", "fabricate", True),
    "cold-solar-adsorption": ("off-grid-cold-storage", "Solar adsorption refrigeration", "The sun heats an adsorbent bed (activated carbon or silica gel) by day to drive off the refrigerant, which evaporates at night to make cold. No moving parts or electricity; low output.", "fabricate", False),
    "shel-earth-sheltered": ("shel-structure-envelope", "Earth-sheltered construction", "Walls, and sometimes roofs, bermed or buried in soil for thermal mass and shelter. Needs waterproofing, drainage and structural design for soil and water loads.", "fabricate", True),
    "shel-draught-proofing": ("shel-insulation-airtightness", "Draught-proofing and secondary window insulation", "Seals, draught stoppers, shrink film, insulating curtains and removable panels that cut draughts and heat loss through existing windows and doors. Cheap and reversible; seal draughts, not ventilation openings.", "fabricate", False),
    "timber-forest-inventory": ("timber-supply", "Forest inventory and growth modelling", "Plot measurements of species, diameter, height and regeneration, kept in survey software and projected with growth models to set a sustainable cut.", "other", False),
    "water-network-modelling": ("water-distribution", "Pipe network hydraulic modelling", "Software that computes pressures, flows and water age in a pipe network, to size pipes, tanks and break-pressure points before building.", "other", False),
    "water-sand-dam": ("water-acquisition", "Sand dam", "A masonry or concrete weir across a seasonal sandy riverbed. Sand settles behind it and stores water, drawn by a well or pipe. For dry regions with seasonal rivers.", "practice", True),
    "water-ice-stupa": ("soil-water-management", "Ice stupa (artificial glacier)", "Stream water piped and sprayed on winter nights freezes into a cone that melts slowly in spring, giving irrigation water before the snowmelt. Needs a steady sub-zero winter and a head of water.", "practice", False),
    "water-solar-pasteurisation": ("water-disinfection", "Solar water pasteurisation", "Water heated in a black absorber or solar cooker to at least 65 degrees C and held there, with a wax indicator (WAPI) showing the temperature was reached. Kills bacteria, viruses and protozoa; does not remove chemicals.", "fabricate", True),
    "food-gnss-guidance": ("food-soil-preparation", "GNSS tractor guidance and section control", "Satellite positioning steers or guides a tractor along set lines and switches implement sections to cut overlap. RTK correction is needed for row-crop accuracy.", "other", False),
    "mnt-maintenance-software": ("mnt-asset-register", "Maintenance management software", "An asset register with service schedules, work orders, spares and history in one program.", "other", False),
}

F, O, E, P, B = "fabricate", "other", "experimental", "practice", "purchase"
OP, SA, NC, UN = "open", "share-alike", "non-commercial", "unknown"

# project id: (technology, design code, design name, pathway, licence class)
DESIGNS = {
    258: ("air-reusable-half-mask", "resp-tgh-reusable-n95", "Toronto General reusable N95-class respirator", E, UN),
    259: ("air-reusable-half-mask", "resp-pnnl-mask-frames", "PNNL 3D-printed mask frames and reusable respirators", E, UN),
    25: ("air-reusable-half-mask", "resp-jpl-3d-printed", "NASA JPL 3D-printed respirator", E, UN),
    476: ("cook-solar-panel-cooker", "cook-cookit-panel", "CooKit panel solar cooker", F, UN),
    416: ("cook-solar-box-cooker", "cook-solar-brother-oven", "Solar Brother DIY solar oven", F, UN),
    417: ("cook-pv-electric", "cook-isec-solar-electric-oven", "ISEC solar electric oven (Low-tech Magazine)", F, UN),
    418: ("heat-rocket-mass-heater", "heat-rmh-evans", "Rocket mass heater build documentation (Evans et al.)", F, UN),
    466: ("heat-rocket-mass-heater", "heat-batchrocket", "Batchrocket (batch box rocket core)", F, UN),
    361: ("heat-pellet-stove", "heat-ose-pellet-stove", "OSE open-source pellet stove", E, SA),
    413: ("elec-solar-pv-generation", "elec-wood-pv-racking", "Wood variable-tilt PV racking (Pearce et al. 2022)", F, OP),
    415: ("elec-biomass-power", "elec-fema-wood-gas-generator", "FEMA simplified wood gas generator (1989)", F, OP),
    379: ("elec-small-wind-generation", "elec-openafpm-wind", "OpenAFPM small wind turbine CAD", F, UN),
    28: ("clo-machine-knitting", "knit-fossasia-ayab-software", "FOSSASIA knitting software (AYAB)", O, UN),
    29: ("clo-machine-knitting", "knit-openknit", "OpenKnit digital knitting machine", E, UN),
    30: ("clo-machine-knitting", "knit-circular-knitic", "Circular Knitic", F, OP),
    31: ("clo-footwear-making", "foot-campsandals", "CampSandals 3D-printed camp shoes", F, UN),
    269: ("clo-footwear-making", "foot-open-footwear", "Open Footwear shoe designs", F, SA),
    270: ("clo-footwear-making", "foot-open-shoe-designer", "Open Shoe Designer", O, SA),
    273: ("clo-footwear-making", "foot-knitted-mukluks", "Knitted mukluks (Handmadelytics)", F, UN),
    274: ("clo-footwear-making", "foot-leather-mukluks", "Leather mukluks (AllFreeSewing)", F, UN),
    504: ("clo-footwear-making", "foot-tyre-sandals", "Tyre sandals (Instructables)", F, UN),
    506: ("clo-footwear-making", "foot-new-world-grade", "New World Grade footwear sizing and lasts", O, OP),
    271: ("clo-pattern-sewing", "sew-uv-hat-pattern", "Wide-brim UV hat pattern (DRCOS)", F, UN),
    272: ("clo-pattern-sewing", "sew-open-pattern", "Open+Pattern garment library", F, OP),
    276: ("clo-pattern-sewing", "sew-shower-curtain-poncho", "Rain poncho from a shower curtain (Instructables)", F, NC),
    503: ("clo-pattern-sewing", "sew-uaf-cloth-parka", "UAF cloth parka (CCM-00072)", F, UN),
    502: ("clo-pattern-sewing", "sew-seamly2d", "Seamly2D pattern drafting", O, SA),
    129: ("gov-bookkeeping-software", "books-gnucash", "GnuCash", O, SA),
    130: ("gov-bookkeeping-software", "books-hledger", "hledger", O, SA),
    131: ("gov-bookkeeping-software", "books-ledgersmb", "LedgerSMB", O, SA),
    203: ("gov-bookkeeping-software", "books-erpnext", "ERPNext accounting", O, SA),
    204: ("gov-bookkeeping-software", "books-ledger-cli", "Ledger (plain-text accounting)", O, OP),
    328: ("gov-bookkeeping-software", "books-beancount", "Beancount", O, SA),
    329: ("gov-bookkeeping-software", "books-fava", "Fava (Beancount web interface)", O, OP),
    305: ("con-inventory-software", "stock-openboxes", "OpenBoxes", O, UN),
    382: ("con-inventory-software", "stock-inventree", "InvenTree", O, OP),
    383: ("con-inventory-software", "stock-quickstock-sync", "QuickStock Sync", O, OP),
    463: ("con-inventory-software", "stock-openwms", "openWMS", O, SA),
    464: ("con-inventory-software", "stock-modernwms", "ModernWMS", O, OP),
    178: ("harvest-root-washer", "wash-farmhack-pedal-root-washer", "Farm Hack pedal-powered root washer", F, UN),
    395: ("grow-gantry-robot", "grow-farmbot", "FarmBot", F, UN),
    397: ("store-evaporative-cooling", "cool-zeerbox", "ZeerBox walk-in evaporative cooling chamber", F, SA),
    421: ("cold-vapour-compression", "cold-sce-nspri-solar-cold-room", "SCE/NSPRI solar walk-in cold room", F, UN),
    471: ("dry-solar-drying", "dry-sunharvest", "SunHarvest solar dryer", F, SA),
    472: ("dry-heated-cabinet", "dry-practical-action-dryit", "DRYIT semi-continuous tray dryer (Practical Action)", F, UN),
    423: ("store-ice-and-passive-cold", "cold-ice-harvesting-gifford-wood", "Winter ice harvesting (Gifford-Wood, 1912)", P, OP),
    419: ("cold-solar-adsorption", "cold-atc-msu-solar-fridge", "ATC/MSU solar adsorption vaccine refrigerator", F, UN),
    366: ("comms-lorawan", "lorawan-lokohub", "LokoHUB solar LoRaWAN gateway", F, UN),
    447: ("comms-lora-mesh", "mesh-meshcore", "MeshCore", O, OP),
    452: ("comms-lora-mesh", "mesh-reticulum-rnode", "Reticulum and RNode", O, UN),
    451: ("net-wifi-mesh", "mesh-gluon-freifunk", "Gluon (Freifunk mesh firmware)", O, OP),
    449: ("comms-amateur-radio", "radio-pat-winlink", "Pat Winlink client", O, OP),
    450: ("comms-amateur-radio", "radio-allstarlink", "AllStarLink (app_rpt)", O, SA),
    247: ("con-group-sms", "sms-playsms", "playSMS", O, SA),
    80: ("con-group-sms", "sms-rapidpro", "RapidPro", O, SA),
    372: ("con-group-sms", "sms-kannel", "Kannel SMS gateway", O, UN),
    448: ("con-group-sms", "sms-jasmin", "Jasmin SMS gateway", O, OP),
    191: ("infra-gis-mapping", "gis-qgis", "QGIS", O, SA),
    122: ("infra-gis-mapping", "gis-qfield", "QField", O, SA),
    194: ("infra-gis-mapping", "gis-mergin-maps", "Mergin Maps", O, UN),
    148: ("water-quality-sensing", "wq-wash4all-turbidimeter", "wash4all open turbidimeter", F, UN),
    239: ("water-quality-sensing", "wq-wqm-1", "wqm-1 continuous water-quality monitor", F, UN),
    149: ("ctrl-air-quality-monitoring", "aq-airgradient", "AirGradient ONE and Open Air", F, UN),
    238: ("env-weather-station", "env-sensebox", "senseBox", F, UN),
    439: ("env-weather-station", "env-cryologger-aws", "Cryologger automatic weather station", F, UN),
    443: ("env-soil-moisture-sensing", "soil-picosmms", "picoSMMS soil-moisture station", F, UN),
    241: ("irrigation-control", "irr-opensprinkler", "OpenSprinkler with sploosh", F, SA),
    440: ("grow-cold-frame", "grow-poscas-cold-frame", "POSCAS agrivoltaic cold frame", E, UN),
    152: ("ctrl-building-automation", "auto-openhab", "openHAB", O, SA),
    398: ("ws-fixture-tables", "fix-jtmakesit-welding-table", "JTMakesIt welding table (Instructables)", F, UN),
    399: ("ws-fixture-tables", "fix-hitsauskurssi-welding-table", "Hitsauskurssi welding table (Finland)", F, UN),
    402: ("ws-fixture-tables", "fix-gadathegod-fixture-table", "Parametric welding fixture table (GadatheGod)", F, OP),
    403: ("ws-fixture-tables", "fix-vovaman-welding-table", "Welding table (Vovaman)", F, OP),
    404: ("ws-fixture-tables", "fix-alfredopalhares-welding-table", "OpenSCAD welding table (alfredopalhares)", F, OP),
    400: ("ws-fixture-tables", "fix-agsweeney-table-generator", "Welding table generator (AGSweeney)", O, OP),
    401: ("ws-fixture-tables", "fix-webzaytsev-table-planner", "Welding table layout planner (WEBzaytsev)", O, OP),
    408: ("ws-fixture-tables", "fix-gluegrid", "gluegrid clamp layout planner", O, OP),
    409: ("ws-fixture-tables", "fix-magnet-pcb-clamps", "Magnetic PCB clamps (concretedog)", F, UN),
    410: ("ws-fixture-tables", "fix-timegrapher-stand", "Timegrapher stand and watch clamp", F, UN),
    405: ("ws-modular-storage", "bins-gridfinity-rebuilt", "gridfinity-rebuilt-openscad", F, UN),
    406: ("ws-modular-storage", "bins-homeracker", "HomeRacker modular racks", F, OP),
    407: ("ws-modular-storage", "bins-cq-gridfinity", "cq-gridfinity", F, UN),
    458: ("plas-thermoplastic-recycling", "plas-recyclebot", "Recyclebot filament extruder (MTU MOST)", F, UN),
    317: ("plas-thermoplastic-recycling", "plas-recycle-rebuild-brick", "Recycle Rebuild recycled-plastic brick", F, UN),
    373: ("ws-cnc-routing", "cnc-bcnc", "bCNC", O, SA),
    374: ("ws-replacement-boards", "pcb-flatcam", "FlatCAM PCB milling", O, OP),
    376: ("ws-replacement-boards", "pcb-kicad", "KiCad", O, SA),
    375: ("ws-electronics-diagnosis", "diag-sigrok", "sigrok and PulseView", O, SA),
    377: ("ws-2d-cad", "cad-librecad", "LibreCAD", O, SA),
    140: ("shel-modular-timber-panels", "build-wikihouse", "WikiHouse", F, SA),
    480: ("shel-modular-timber-panels", "build-wikihouse-skylark", "WikiHouse Skylark", F, UN),
    141: ("shel-passive-house-envelope", "build-open-passive", "Open Passive (PassiveOpen)", F, UN),
    142: ("shel-light-timber-frame", "build-plana-house", "Plana House", F, UN),
    484: ("shel-earth-sheltered", "build-umn-earth-sheltered", "UMN earth-sheltered housing design (1979)", F, UN),
    146: ("water-hollow-fibre-membrane", "filt-faircap", "Faircap open water filter", F, UN),
    145: ("ceramic-pot-filter", "filt-potters-for-peace", "Potters for Peace ceramic water purifier", F, UN),
    207: ("mat-compressed-earth-blocks", "ceb-ose-liberator", "OSE Liberator compressed earth block press", F, SA),
    316: ("shel-straw-bale-walls", "build-straw-bale-magwood-mack", "Straw Bale Building (Magwood and Mack)", F, UN),
    315: ("shel-cordwood-masonry", "build-cordwood-flatau", "Cordwood masonry (Flatau)", P, UN),
    318: ("san-uddt-dehydration-vaults", "san-ecosan-grosan", "EcoSan and GroSan toilets (Sanitation First)", F, UN),
    512: ("san-uddt-dehydration-vaults", "san-appropedia-uddt", "Appropedia urine-diversion dry toilet", F, SA),
    319: ("san-composting-chamber", "san-oat-composting-toilet", "Open Agriculture Technology composting toilet designer", F, UN),
    262: ("san-composting-chamber", "san-ose-moldering-toilet", "OSE moldering composting toilet", F, SA),
    266: ("san-composting-chamber", "san-ose-composting-toilet", "OSE open-source composting toilet", F, SA),
    513: ("san-composting-chamber", "san-waterless-composting-manual", "Build Your Own Waterless Composting Toilet (manual)", F, UN),
    508: ("san-anaerobic-digestion", "san-duke-adpl", "Duke ADPL anaerobic digestion and pasteurisation latrine", F, OP),
    487: ("shel-energy-simulation", "sim-modelica-buildings", "Modelica Buildings Library", O, OP),
    288: ("shel-draught-proofing", "draught-bubble-wrap-windows", "Bubble-wrap window insulation (Instructables)", F, NC),
    289: ("shel-draught-proofing", "draught-removable-window-insulation", "Removable window insulation (Instructables)", F, NC),
    290: ("shel-draught-proofing", "draught-insulating-curtains", "Insulating roll-up curtains (Instructables)", F, NC),
    494: ("shel-draught-proofing", "draught-pipe-insulation-door-stopper", "Door draught stopper from pipe insulation", F, UN),
    495: ("shel-draught-proofing", "draught-sewn-door-stopper", "Sewn door draught stopper (Instructables)", F, UN),
    496: ("shel-draught-proofing", "draught-window-shrink-film", "Window shrink-film insulation kit", B, UN),
    493: ("water-solar-pasteurisation", "past-solar-water-pasteuriser", "Solar water pasteuriser (open designs)", F, UN),
    489: ("water-sand-dam", "dam-sand-dam-build", "Sand dam construction", P, UN),
    490: ("water-ice-stupa", "ice-stupa-ladakh", "Ice stupa (Ladakh)", P, UN),
    492: ("water-network-modelling", "hyd-epanet", "EPANET", O, OP),
    346: ("timber-forest-inventory", "forest-open-foris-collect", "Open Foris Collect", O, UN),
    427: ("timber-forest-inventory", "forest-usda-fvs", "USDA Forest Vegetation Simulator", O, OP),
    307: ("cargo-cycles", "cargo-itdp-cycle-rickshaw", "ITDP modern cycle rickshaw", F, UN),
    462: ("cargo-cycles", "cargo-powercircuits-tilting-trike", "Powercircuits tilting cargo trike", F, UN),
    380: ("cargo-cycles", "cargo-armadillo", "Armadillo cargo carrier (trailer, sled, cart)", F, UN),
    116: ("trans-road-vehicle", "ev-tabby-evo", "TABBY EVO open EV platform", E, SA),
    117: ("trans-road-vehicle", "ev-openev", "OpenEV", E, UN),
    459: ("food-gnss-guidance", "guide-agopengps", "AgOpenGPS", O, OP),
    75: ("mnt-maintenance-software", "cmms-ghana-mems", "Ghana MEMS medical equipment management", O, NC),
}

# Not designs: listed for the technical library, as sources, or for the maintainer.
LIBRARY = [477, 478, 479, 475, 507, 198, 414, 420, 422, 424, 425, 124, 310, 313, 355, 73, 76, 77,
           78, 79, 213, 214, 215, 357, 358, 359, 360, 362, 363, 364, 432, 433, 434, 436, 437, 438,
           454, 350, 279, 509, 510, 483, 491, 2]
ORGANISATIONS = [311, 74, 210, 211, 212, 453, 456, 155]
NO_FIT = {
    "clinical devices and health-system software: health capabilities cover reaching care, not making or running clinical equipment":
        [40, 43, 44, 47, 277, 280, 515, 516, 517, 518, 519, 154, 243, 352, 444, 70, 216, 41, 45, 46,
         278, 520, 82, 98, 99, 218, 371, 217, 281, 32, 275, 505],
    "eye and face protection: no capability (ws-safe-workspace is the nearest)": [26, 27],
    "climate, ecosystem, coastal and hydrological models and remote sensing": [
        88, 89, 90, 91, 92, 93, 94, 222, 223, 224, 225, 226, 227, 228, 229, 344, 345, 347, 348, 349,
        426, 428, 429, 430, 431, 246, 192],
    "drones and drone delivery": [120, 121, 384],
    "humanitarian mapping, data and response platforms": [123, 125, 126, 193, 312, 353, 100, 368],
    "authority-side warning systems: AC capabilities cover receiving warnings": [221, 244, 245, 365, 367, 369, 370],
    "carrier or satellite infrastructure": [84, 354],
    "general-purpose survey and data-collection platforms": [95, 96, 97],
    "banking, payment, token and savings-group platforms": [127, 128, 132, 134, 205, 206, 330, 331, 332, 333, 334, 335],
    "commercial logistics platforms and vehicle standards without a design": [115, 465],
    "sleep, noise and furniture: no capability": [17, 18, 19, 20, 21, 22, 23, 24, 500, 501, 286, 287, 291, 292, 497, 498, 499],
    "outdoor air monitoring: no capability (indoor monitoring is under shel-indoor-climate-control)": [441, 240],
    "general-purpose control platforms and component libraries": [150, 151, 351, 445],
    "remote-control models, not vehicles": [308, 381],
    "flood monitoring: no capability": [86],
    "structural joint system: no fitting technology": [411],
    "tropical passive cooling: no technology for it": [481],
    "handwashing compliance monitoring": [514],
    "e-waste collector platform": [320],
    "meal planning: food-basket-planning covers supply, not menus": [7],
    "activated-sludge plant model: no AC capability uses activated sludge (rejected 2026-12-16)": [38],
    "six-axis robot arm: no capability on the maps needs one (rejected 2026-12-16; parked, phase 4 step 4)": [156],
}


def first_sentence(text, limit=300):
    text = re.sub(r"\s+", " ", text or "").strip()
    m = re.search(r"(?<=[a-z0-9)\]])(?<!e\.g)(?<!i\.e)\. (?=[A-Z])", text[40:])
    if m:
        text = text[:40 + m.start() + 1]
    return text if len(text) <= limit else text[:limit - 1].rsplit(" ", 1)[0] + "…"


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    live = {k: v for k, v in impls.items() if v["status"] != "rejected"}
    linked = {i["project_id"] for i in live.values() if i.get("project_id")}
    projects = {p["id"]: p for p in call(api, "GET", "/projects")}
    problems = []

    listed = list(DESIGNS) + LIBRARY + ORGANISATIONS + [p for ps in NO_FIT.values() for p in ps]
    dupes = sorted({p for p in listed if listed.count(p) > 1})
    if dupes:
        problems.append(f"projects listed twice: {dupes}")
    unlinked = {pid for pid, p in projects.items()
                if pid not in linked and p["status"] not in ("merged", "rejected", "archived")}
    if unlinked - set(listed):
        problems.append(f"unlinked projects not in any list: {sorted(unlinked - set(listed))}")
    for pid in listed:
        if pid not in projects:
            problems.append(f"project {pid} not found")
        elif pid in linked:
            problems.append(f"project {pid} already has an implementation")
    for code, (cap, *_r) in NEW_TECH.items():
        if code in impls:
            problems.append(f"new technology {code} already exists")
        if caps.get(cap, {}).get("status") in (None, "rejected"):
            problems.append(f"{code}: capability {cap} missing or retired")
    techs = {c: i for c, i in live.items() if not i.get("technology")}
    codes = set()
    for pid, (tech, code, name, pathway, lic) in DESIGNS.items():
        if tech not in NEW_TECH and tech not in techs:
            problems.append(f"{pid}: {tech} is not a live technology")
        if code in impls or code in NEW_TECH or code in codes:
            problems.append(f"{pid}: code {code} already used")
        codes.add(code)
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,79}$", code):
            problems.append(f"{pid}: bad code {code}")

    def tech_cap(tech):
        return NEW_TECH[tech][0] if tech in NEW_TECH else techs[tech]["capability"]

    def tech_safety(tech):
        return NEW_TECH[tech][4] if tech in NEW_TECH else bool(techs[tech].get("safety_critical"))

    records = []
    for pid, (tech, code, name, pathway, lic) in sorted(DESIGNS.items()):
        if problems:
            break
        p = call(api, "GET", f"/projects/{pid}/record")["project"]
        cap = tech_cap(tech)
        desc = f"{first_sentence(p.get('summary'))} (catalogue project {pid}: {p['status']})"
        records.append({"code": code, "capability": cap, "technology": tech, "name": name,
                        "description": desc, "pathway": pathway, "role": "candidate_implementation",
                        "project_id": pid, "licence_class": lic,
                        "safety_critical": tech_safety(tech) or bool(caps[cap].get("safety_critical"))})

    lines = [f"new technologies {len(NEW_TECH)} | designs {len(DESIGNS)} | library {len(LIBRARY)} | "
             f"organisations {len(ORGANISATIONS)} | no fit {sum(len(v) for v in NO_FIT.values())} | "
             f"listed {len(listed)} | unlinked now {len(unlinked)}"]
    by_tech = {}
    for r in records:
        by_tech.setdefault(r["technology"], []).append(r)
    for tech in sorted(by_tech, key=lambda t: (tech_cap(t), t)):
        mark = "NEW" if tech in NEW_TECH else "   "
        lines.append(f"{mark} {tech_cap(tech)} / {tech}")
        for r in by_tech[tech]:
            sc = " SAFETY" if r["safety_critical"] else ""
            lines.append(f"      {r['project_id']:>4} {r['code']} | {r['name']} | {r['pathway']} | {r['licence_class']}{sc}")
    lines.append("")
    lines.append("LIBRARY: " + ", ".join(f"{p} {projects[p]['name']}" for p in LIBRARY if p in projects))
    lines.append("ORGANISATIONS: " + ", ".join(f"{p} {projects[p]['name']}" for p in ORGANISATIONS if p in projects))
    for why, ps in NO_FIT.items():
        lines.append(f"NO FIT, {why}: " + ", ".join(f"{p} {projects[p]['name']}" for p in ps if p in projects))
    open(os.path.join(out, "plan.txt"), "w").write("\n".join(lines) + "\n")
    print(lines[0])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0

    new = [{"code": c, "capability": cap, "name": n, "description": d, "pathway": pw,
            "role": "candidate_implementation", "safety_critical": sc}
           for c, (cap, n, d, pw, sc) in NEW_TECH.items()]
    r1 = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: new candidate technologies",
        "implementations": new})
    print("update", r1["update_id"], r1["counts"], "| skipped", r1["skipped"], "| quarantined", r1.get("quarantined"))
    r2 = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: designs for catalogue projects",
        "implementations": records})
    print("update", r2["update_id"], r2["counts"], "| skipped", r2["skipped"], "| quarantined", r2.get("quarantined"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"updates": [r1["update_id"], r2["update_id"]], "technologies": list(NEW_TECH),
               "designs": [r["code"] for r in records]}, open(os.path.join(out, "done.json"), "w"), indent=1)
    alive = [i for i in after["implementations"] if i["status"] != "rejected"]
    now_linked = {i["project_id"] for i in alive if i.get("project_id")}
    print("revision", after["graph_revision"], "| problems", after["problems"],
          "| technologies", len([i for i in alive if not i.get("technology")]),
          "| designs", len([i for i in alive if i.get("technology")]),
          "| still unlinked", len(unlinked - now_linked))
    return 0 if not (r1["skipped"] or r2["skipped"]) else 3


def rollback(out, api):
    done = json.load(open(os.path.join(out, "done.json")))
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    by = BY + " (rollback)"
    for code in done["designs"] + done["technologies"]:
        if code in now and now[code]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": f"rollback of phase 4 catalogue designs {DAY}"})
    print("rejected", len(done["designs"]), "designs and", len(done["technologies"]), "technologies; updates", done["updates"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
