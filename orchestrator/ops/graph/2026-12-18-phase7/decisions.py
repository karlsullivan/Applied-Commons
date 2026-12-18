"""Closeout phase 7 (policies/capability-rationalisation.md, 2026-12-18): the
disposition of every capability, as data. register.py renders the register
the maintainer approves in one batch; apply.py applies the same data.

A capability is a function with a measurable output, independent of the
technology that delivers it. The rules used throughout:

  R1  A method that delivers a function is a technology of it (crop rotation).
  R2  A step that only decides, plans, reviews or keeps records for other
      functions is a procedure: a map assumption or acceptance criterion
      (precedent: elec-load-assessment, exc-performance-review, 2026-12-15).
      Measuring a physical property with instruments is a function
      (water, soil, air testing; site survey; building heat-loss assessment).
  R3  Buying a product or using an outside service is a route (access
      "service" or "purchase") or a map external dependency, not a capability.
  R4  One canonical function per output and failure mechanism, reused by every
      map that needs it; functions whose requirements, outputs or failure
      mechanisms differ materially stay separate.
  R5  Cross-cutting technical functions belong to a technical domain; need
      links come from the maps that place a capability (policy section 4).
"""

DAY = "2026-12-18"
WHY = "closeout phase 7, capability rationalisation"

RETAIN, RENAME, MERGE, SPLIT = "retain", "rename", "merge", "split"
TECH, REQ, EXT, CLASS = "technology", "requirement", "external", "classification"
DISPOSITIONS = {
    RETAIN: "Retain", RENAME: "Rename", MERGE: "Merge", SPLIT: "Split",
    TECH: "Reclassify as a technology or method",
    REQ: "Reclassify as a requirement, procedure or acceptance criterion",
    EXT: "Reclassify as an external supply or service dependency",
    CLASS: "Correct technical classification",
}
RETIRING = (MERGE, TECH, REQ, EXT)   # and SPLIT where "keep" is not set

ENERGY = "Energy"
INFO = "Information, computing and communications"
MANUF = "Manufacturing and fabrication"
MATER = "Materials and resource processing"
MEAS = "Measurement, instrumentation and control"
TRANS = "Transport and logistics"

D = {}


def _put(code, **kw):
    assert code not in D, code
    D[code] = kw


def keep(code, why="", **kw):
    _put(code, d=RETAIN, why=why, **kw)


def rename(code, name, why, **kw):
    _put(code, d=RENAME, name=name, why=why, **kw)


def merge(code, to, why, **kw):
    _put(code, d=MERGE, to=[to], why=why, **kw)


def split(code, to, why, **kw):
    _put(code, d=SPLIT, to=list(to), why=why, **kw)


def technology(code, to, why, **kw):
    _put(code, d=TECH, to=[to], why=why, **kw)


def requirement(code, where, why, **kw):
    _put(code, d=REQ, where=where, why=why, **kw)


def external(code, where, why, **kw):
    _put(code, d=EXT, where=where, why=why, **kw)


def classify(code, why, **kw):
    _put(code, d=CLASS, why=why, **kw)


# ------------------------------------------------------------------ air
keep("air-quality-assessment", "Measurement of indoor air hazards, including the long-term radon test (R2).")
keep("air-respiratory-protection", "Distinct output (a protected breathing zone), reused by workshop, timber, "
     "sanitation and materials work. Three designs are 3D-printed respirator frames: see decisions.")
keep("clean-cooking")
keep("safety-fire-co-alarms", "Certified life-safety alarms; not merged with condition monitoring (R4).")
rename("safety-radon", "Keep radon out of living spaces",
       "Bundled measurement and protection: the test is air-quality-assessment; this is the protection, "
       "required where the test exceeds the reference level.",
       description="Indoor radon kept below the national reference level where the long-term test "
                   "(air-quality-assessment) exceeds it: sealed slab and radon barrier, sub-slab "
                   "depressurisation with a fan where soil radon is high, and balanced ventilation, "
                   "checked by retesting after the work. Soil gas is the main source; well water and "
                   "building materials add to it.")
keep("shel-indoor-air-cleaning")
keep("shel-ventilation-moisture")

# ------------------------------------------------------------------ care
keep("care-accessible-facilities")
keep("care-assistive-access", "Access to external providers and approved aids; routes are services.")
keep("care-carer-support")
keep("care-childcare-access")
keep("care-household-help")
rename("care-needs-preferences", "Agree and arrange the help a person needs",
       "Determining needs alone is a plan (policy section 6); the function is agreeing and arranging "
       "the help, and reviewing it with the person (care-quality-review folded in).",
       description="The help a person wants agreed with them, with consent and privacy respected; help "
                   "arranged from family, volunteers or services, urgent and specialist needs referred, "
                   "and the arrangement reviewed with the person when their needs change.")
requirement("care-quality-review", "CM-CARE improved acceptance",
            "A review step, not a function (precedent exc-performance-review).",
            text="Help reviewed with each person when their needs change; the person says whether it "
                 "works for them (formerly care-quality-review).")
keep("care-safeguarding")
merge("care-service-access-transport", "mob-passenger-access",
      "Transport to appointments is passenger transport with accessible and patient-transport routes; "
      "making appointments is part of arranging help.")

# ------------------------------------------------------------------ clothing
rename("clo-footwear-care", "Maintain, repair and make ordinary footwear",
       "Its technology and seven designs are footwear making; the name covered only care.",
       description="Footwear cleaned, relaced, resoled and repaired, and simple ordinary footwear "
                   "(sandals, mukluks, moccasins) made. Never a repair or substitute that compromises "
                   "certified safety footwear.")
rename("clo-garment-assembly", "Make simple garments and household textiles",
       "\"Simple products\" did not say what is made.")
rename("clo-knit-weave", "Knit, weave and felt textiles", "\"Produce suitable textiles\" named no function.")
merge("clo-textile-reuse", "mat-item-recovery",
      "Exchange, repair and authorised recycling of textiles is item recovery applied to textiles (R4).")
keep("textile-clothing-production", "Description corrected: it named the retired clo-protective-clothing.",
     description="Mending and altering clothing and household textiles by hand or machine: seams, patches "
                 "and fastener replacement. Fibre and fabric production is clo-knit-weave; protective "
                 "clothing is certified PPE, bought.")
split("san-bathing-laundry", ["san-bathing", "clo-laundry"],
      "Bundled (policy section 3): bathing serves sanitation, laundry serves clothing; their equipment, "
      "water use and failure modes differ.")

# ------------------------------------------------------------------ communications
keep("comms-emergency-calling")
keep("comms-internet-backhaul")
keep("comms-offgrid-messaging")
keep("comms-offline-knowledge")
keep("comms-public-warning")
merge("comms-resilience-check", "elec-battery-storage",
      "Backup energy for routers, phones and radios is supplying critical loads through an outage; the "
      "second path is comms-offgrid-messaging.")
keep("comms-sensor-network", "The telemetry link; the monitoring is ctrl-condition-monitoring.")
keep("comms-site-network")

# ------------------------------------------------------------------ continuity
requirement("con-disruption-scenarios", "CM-CONTINUITY assumption",
            "Risk analysis for the other functions (R2; precedent elec-load-assessment).",
            text="The disruptions likely in the area, and those that would take out several services "
                 "at once, come from local hazard history, service records and emergency authority "
                 "guidance (formerly con-disruption-scenarios).")
rename("con-essential-inventories", "Keep stocks of essentials and spares",
       "Canonical stock-keeping: also holds maintenance spares (mnt-spares-services).",
       description="Food, fuel, medicines, water-treatment supplies, spares and consumables stocked to "
                   "cover a likely outage or repair lead time, rotated and used before they expire, with "
                   "reorder levels for critical spares.")
requirement("con-exercises", "CM-CONTINUITY baseline and improved acceptance",
            "Testing fallbacks is how the baseline is accepted, not a function.",
            text="Each fallback shown to work in a safe functional test or tabletop exercise before it "
                 "is needed; lessons from real outages recorded (formerly con-exercises).")
merge("con-fallback-supply", "elec-battery-storage",
      "An umbrella over per-service fallbacks: the continuity map now names the canonical functions "
      "(backup power, stored water, heating without grid power, stocks, emergency calling).",
      also=["safe-water-storage", "space-heating-cold-climate"])
merge("con-safe-restoration", "mnt-fault-response",
      "Restoring a service is repairing it safely and testing it before use.")
requirement("con-service-criticality", "CM-CONTINUITY assumption",
            "Requirements analysis (R2; precedent elec-load-assessment).",
            text="The services the household cannot do without, who depends on them, how long each can "
                 "be lost and which comes back first are listed, vulnerable people first (formerly "
                 "con-service-criticality).")
rename("con-warning-coordination", "Coordinate neighbours through disruptions",
       "Receiving warnings is comms-public-warning; a warning is not continuity (policy section 6). "
       "What remains is coordination and mutual aid.",
       description="People contacted and coordinated during outages and emergencies: offline contact "
                   "lists, check-ins on vulnerable neighbours, group messages and agreed meeting points. "
                   "Receiving public warnings is comms-public-warning.")

# ------------------------------------------------------------------ electricity
keep("elec-battery-storage", "Canonical backup supply; its non-electrical route did not supply the "
     "loads (policy section 6) and moves to the continuity map.",
     description="Supply for the agreed critical loads, including communications devices, for the "
                 "required duration when the normal supply fails: a battery with a management system "
                 "and inverter, a power bank or UPS for small loads, a permitted or hired generator, or "
                 "a shared backup. The route follows from the load profile and the outage to be covered; "
                 "each route has its own hazards and controls.",
     routes_minus=["Non-electrical fallback for selected loads"],
     routes_plus=[{"name": "Power bank or UPS for router, phones and radios", "access": "purchase"}])
classify("elec-demand-management", "Metering and load control are energy and instrumentation functions.", domains=[ENERGY, MEAS])
keep("elec-local-generation")
keep("elec-protection-isolation-transfer")
keep("elec-site-distribution")
keep("elec-supply-access", "The supply agreement; grid and mini-grid routes are services.")

# ------------------------------------------------------------------ exchange
merge("exc-delivery-collection", "mob-goods-transport", "Handing over goods is goods transport (R4).")
keep("exc-demand-aggregation")
keep("exc-dispute-resolution", "Consumer disputes differ in law from member disputes (gov-disputes-protection).")
merge("exc-preparation-tracing", "store-packaging-traceability", "The same function under two names.")
rename("exc-procurement-orders", "Take and place orders",
       "Canonical ordering for buying and selling; also holds liv-market-delivery's sales channels.",
       description="Sales and purchase orders taken and placed within agreed budgets and what can be "
                   "supplied, through markets, shops, direct sale or shared buying. Delivery is "
                   "mob-goods-transport.")
keep("exc-settlement")
keep("exc-terms-offers")

# ------------------------------------------------------------------ food
rename("farm-traction-earthmoving", "Excavate, grade and move earth",
       "Bundled traction, earthworks and lifting: traction for implements is mobile power "
       "(mech-machine-power), lifting and loading is mob-onsite-handling; earthworks remain.",
       description="Trenches, foundations, ditches, ponds and tracks dug, graded and compacted: by hand "
                   "for small work, by compact excavator or loader, or by a contractor, with buried "
                   "services located first, trench sides supported or battered, and rollover protection, "
                   "guarding and a competent operator on machines.",
       domains=[])
keep("food-aquaculture", "Candidate placed 2026-12-18 (FD22); proposed for approval.")
requirement("food-basket-planning", "CM-FOOD minimum and baseline acceptance",
            "How sufficiency is measured (its own node note), not a function; a plan is not delivery.",
            text="The household's food over a year checked against its energy and nutrient needs with "
                 "food composition tables, from what is grown, stored and bought (formerly "
                 "food-basket-planning).")
keep("food-beekeeping")
keep("food-butchery")
keep("food-dairy-processing")
technology("food-farm-tools-self-build", "ws-metal-fabrication-welding",
           "Making implements is fabrication applied to a product class (R4, policy section 4); its "
           "technology (L'Atelier Paysan self-build) moves to Join metal parts permanently.")
split("food-harvest-cleaning", ["food-harvesting", "food-post-harvest-handling"],
      "Bundled (policy section 3): harvest timing and field work differ from cleaning, drying and "
      "grading, which the stores depend on.")
keep("food-pest-weed-management", routes_link={"Rotation and cultivation": "soil-rotation-planning"})
split("food-processing-milling-pressing", ["food-grain-milling", "food-oil-pressing"],
      "Bundled (policy section 3): dust and flour spoilage differ from press safety and oil rancidity.")
keep("food-seed-commons")
rename("food-small-livestock", "Keep poultry",
       "Named like the other husbandry capabilities (goats and sheep, bees).",
       description="Poultry kept for eggs and meat: housing, feed, water, predator protection, health "
                   "care, and the registration the law requires.")
keep("food-small-ruminants-bees", "Code kept as a stable identifier; the bees moved to food-beekeeping.")
rename("food-soil-preparation", "Cultivate soil and prepare beds",
       "Covers the soil-cultivation gap (policy section 5).",
       description="Soil cultivated and beds and fields prepared for sowing by hand tools, a two-wheel "
                   "tractor, tractor implements or a contractor, matched to soil, moisture and crop, with "
                   "as little tillage as the crop allows.")
keep("food-soilless-cultivation", "Canonical home of hydroponics and aquaponics; protected growing is an "
     "application (phase 6 section 3). Proposed for approval.")
keep("food-sowing-transplanting")
keep("winter-protected-cultivation", "Its hydroponic and aquaponic routes belong to soilless cultivation; "
     "its 15 soilless designs move there; its controller technology moves to ctrl-process-automation.",
     routes_minus=["Hydroponic growing under cover", "Aquaponics under cover"])

# ------------------------------------------------------------------ soil
rename("env-soil-weather-monitoring", "Observe and record local weather",
       "Bundled: soil testing joins soil-zone-assessment; weather observation keeps the code.",
       description="Local temperature, frost, rainfall, wind and sunshine observed with a weather station "
                   "or gauges and recorded, and forecasts used, to time sowing, frost protection, drying "
                   "and building work. Soil testing is soil-zone-assessment.",
       domains=[MEAS])
merge("soil-amendments", "soil-nutrient-acidity",
      "Lime and nutrients from soil tests are the same function as amending composition; organic "
      "matter is soil-cover-organic-matter and compost making mat-organic-processing. Reverses the "
      "2026-12-15 naming (\"Amend soil composition\").")
rename("soil-cover-organic-matter", "Maintain soil cover and organic matter",
       "Home of crop rotation as a technology.",
       description="Soil kept covered and supplied with organic matter: mulch, cover crops and leys in "
                   "the rotation, compost and retained clean residues of known provenance.")
keep("soil-erosion-compaction")
rename("soil-nutrient-acidity", "Correct soil nutrients and acidity",
       "Canonical fertility function; holds soil-amendments.",
       description="Lime, nutrients and other amendments of known source and safety (approved manure, "
                   "compost, mineral amendments) applied to the crop's needs from soil tests.")
merge("soil-response-monitoring", "soil-zone-assessment",
      "Repeat soil testing over seasons is the same measurement repeated; the multi-season result is "
      "the improved acceptance.")
technology("soil-rotation-planning", "soil-cover-organic-matter",
           "Crop rotation is a method (policy section 3); kept under the same code as a technology.")
keep("soil-water-management")
rename("soil-zone-assessment", "Test and assess the soil of each growing area",
       "Canonical soil measurement: holds soil testing and its repetition over seasons.",
       description="Soil type, depth, drainage, erosion, contamination and past use of each growing area "
                   "assessed, and the soil tested by representative sampling (pH, nutrients, organic "
                   "matter) by a laboratory or field kits and interpreted for the crop; repeated over "
                   "seasons to follow change.",
       domains=[MEAS])

# ------------------------------------------------------------------ governance
keep("gov-disputes-protection")
rename("gov-finance-controls", "Manage money: budgets, accounts and reserves",
       "One financial-management function for the group, the business and the sharing service.",
       description="Budget, bookkeeping, approval of spending, a cash forecast for seasonal gaps, and "
                   "reserves for tax, debts and replacing equipment, scaled to the money handled; fees, "
                   "subscriptions or grants covering running and replacement costs; accounts open to "
                   "members, examined or audited where the law or the group's size requires.")
merge("gov-membership-rights", "gov-purpose-scope", "One founding agreement (R4).")
keep("gov-ownership-legal")
rename("gov-purpose-scope", "Agree the group's purpose, membership and decision rights",
       "Purpose, membership and decision rights are one written agreement with one failure mechanism.",
       description="Written rules agreed by those taking part: the group's purpose, beneficiaries and "
                   "limits; who may join and leave, and members' rights and duties; who may decide and "
                   "spend what, how conflicts of interest are handled and who acts in an emergency.")
merge("gov-review-reporting", "gov-finance-controls", "Reporting accounts to members is financial control.")
keep("gov-risk-accountability")
merge("gov-roles-authority", "gov-purpose-scope", "One founding agreement (R4).")
keep("gov-succession-closure")

# ------------------------------------------------------------------ health and home safety
keep("health-first-aid")
keep("health-maternal-infant-care", "Access to external clinical care; routes are services.")
keep("health-medicines-access")
keep("health-mental-health-support", "Access to external care.")
keep("health-prevention-screening", "Access to external care.")
keep("health-primary-care-access", "Access to external care.")
keep("health-tick-borne-disease-prevention")
keep("safety-fire-response")
keep("safety-home-hazard-control")

# ------------------------------------------------------------------ infrastructure
requirement("infra-layout-access-planning", "CM-INFRA assumption; infra-site-access-routes description",
            "A plan for the routes and zones that deliver access (R2).",
            text="Routes and zones are laid out on a site plan that separates people and vehicles and "
                 "keeps emergency and accessible access (formerly infra-layout-access-planning).")
keep("infra-site-access-routes", "Canonical on-site routes; holds mob-walking-routes.",
     description="Paths and tracks people can walk or roll on and vehicles can use through the seasons "
                 "for the declared traffic, with drainage, laid out to separate people and vehicles and "
                 "keep emergency and accessible access. Public paths beyond the site are external.")
rename("infra-site-assessment", "Survey and map the site",
       "A survey is a measurement function reused by soil, water, drainage and foundations (R2).",
       description="The site's boundaries, rights, utilities, watercourses, levels, frost, groundwater, "
                   "existing assets and permitted uses surveyed and mapped: by walkdown and existing "
                   "plans, GIS, a surveyor or a geotechnical investigation.",
       domains=[INFO, MEAS])
keep("infra-surface-water-drainage")
requirement("infra-utility-interfaces", "CM-INFRA safety boundary; water-distribution description",
            "Coordination of qualified installers and records: a requirement on the connections, which "
            "the distribution functions deliver.",
            text="Utility connections are made by qualified installers, with approved conduits, backflow "
                 "prevention where drinking water meets other systems, as-built records, and inspection "
                 "and testing before first use where the law requires them (formerly "
                 "infra-utility-interfaces).")
keep("infra-zoning-fencing")

# ------------------------------------------------------------------ livelihood
merge("liv-cash-management", "gov-finance-controls", "Financial management of a business (R4).")
requirement("liv-compliant-production", "CM-LIVELIHOOD safety boundary",
            "Compliance is a requirement on production, not a function (precedent "
            "clo-protective-clothing).",
            text="Production meets the food, product safety and tax rules that apply, with quality "
                 "checked before sale (formerly liv-compliant-production).")
rename("liv-demand-evidence", "Find a product or service customers will pay for",
       "Choosing the product and finding customers are one market-validation function, accepted by "
       "first orders, not by research alone.",
       description="Who would buy, what they use now, when and at what price; a product or service chosen "
                   "that the available skills and equipment can make lawfully to the quality expected, "
                   "tested by first orders or sales.")
keep("liv-economics")
merge("liv-market-delivery", "exc-procurement-orders",
      "Selling is taking orders, agreeing terms and settling (CM-EXCHANGE functions); delivery is "
      "mob-goods-transport.")
merge("liv-proposition", "liv-demand-evidence", "One market-validation function.")
requirement("liv-review-decision", "CM-LIVELIHOOD improved acceptance",
            "A review step (precedent exc-performance-review).",
            text="Results compared with the costing after each trial period, and the activity "
                 "continued, changed or stopped on that evidence (formerly liv-review-decision).")

# ------------------------------------------------------------------ maintenance
rename("mnt-asset-register", "Keep an asset register",
       "Canonical register for maintained and shared assets (shr-asset-inventory's register part).",
       description="Each asset that needs maintaining or is shared recorded with its owner, keeper, "
                   "location, model, condition, limits on use and instructions, kept where its users can "
                   "see it.",
       domains=[])
classify("mnt-defect-inspection", "Inspection measures condition; it is not fabrication.", domains=[MEAS])
rename("mnt-fault-response", "Repair faults and return equipment to use safely",
       "Canonical repair: holds the test before reuse (mnt-restoration-records), restoring services "
       "after disruption and keeping shared items in working order.",
       description="Faults repaired by competent people with safe isolation, or referred to a qualified "
                   "repairer; repaired equipment tested, or released by a qualified person, before use, "
                   "with a note of the work; services restored after a disruption the same way.",
       domains=[MANUF])
requirement("mnt-reliability-renewal", "CM-MAINTENANCE improved acceptance",
            "A review of failure and cost history (precedent exc-performance-review).",
            text="Repeat failures and rising costs reviewed at least yearly, and maintenance changed or "
                 "the asset replaced on that evidence (formerly mnt-reliability-renewal).")
merge("mnt-restoration-records", "mnt-fault-response", "Testing before reuse completes a repair.")
merge("mnt-spares-services", "con-essential-inventories",
      "Stocking spares is stock-keeping; specialist services are CM-MAINTENANCE external dependencies.")
rename("mnt-tasks-triggers", "Carry out planned maintenance",
       "Deciding tasks is a plan; the function is doing them (policy section 6). Holds water-supply and "
       "sanitation servicing.",
       description="Servicing, inspection and testing tasks set from the manufacturer, statutory "
                   "requirements or the asset's condition, with most attention where a failure would be "
                   "unsafe or costly, done on time and recorded: water supplies (tanks cleaned, pipework "
                   "and pumps serviced, disinfection after repair) and sanitation systems (pathogen "
                   "exposure controlled during servicing) included.",
       domains=[])

# ------------------------------------------------------------------ materials
requirement("mat-balance-economics", "CM-MATERIALS metrics and improved acceptance",
            "Accounting for the recovery functions (R2).",
            text="A batch ledger of mass in and out, cost and disposal, without double-counting avoided "
                 "cost and sale revenue (formerly mat-balance-economics).")
keep("mat-ceramics")
rename("mat-collection-storage", "Store materials and stock safely",
       "Canonical storage of materials: recovered stock, timber and workshop stock (R4).",
       description="Materials, recovered items, timber and workshop stock held on stable racking or in "
                   "bins, protected from collapse, fire, weather, moisture and pests, incompatible "
                   "materials apart, lawfully: timber flat, dry and ventilated, sheets supported, parts "
                   "in bins.")
requirement("mat-essential-chemicals", "water-disinfection and san-handwashing acceptance; CM-WATER and "
            "CM-SANITATION external dependencies",
            "Bundled supply and handling: making hypochlorite is a disinfection technology already; safe "
            "strength, labelling and storage are requirements on the functions that use the chemicals.",
            text="Disinfectants, soap and food acids bought or made to a known strength, labelled and "
                 "dated, stored away from food, heat and incompatible chemicals, and disposed of safely; "
                 "chlorine solutions lose strength in storage, faster when warm (formerly "
                 "mat-essential-chemicals).")
merge("mat-fitness-verification", "ws-materials-quality",
      "Inspecting stock against acceptance criteria for its use is one function (R4).")
keep("mat-hazardous-streams")
keep("mat-item-recovery", "Canonical reuse of items; holds textile reuse.",
     description="Items, garments and textiles cleaned, inspected and reused as they are, exchanged or "
                 "repaired, or parts harvested by competent people, with functional and safety checks; "
                 "textiles not reused go to authorised textile recycling.")
keep("mat-mineral-building-materials")
external("mat-regional-recycling", "CM-MATERIALS external dependency; waste-solid-recovery route",
         "Authorised collectors are an outside service; the map already lists them.")
requirement("mat-source-demand", "CM-MATERIALS assumption",
            "Requirements analysis (R2).",
            text="Material sources, their lawful ownership, volumes, intended uses and collection terms "
                 "are listed before collection starts (formerly mat-source-demand).")
keep("mat-stock-preparation")
keep("waste-solid-recovery", "Description points to the new compost and recycling homes.",
     description="Household, farm and workshop waste and recovered material separated into streams "
                 "where it arises: labelled containers, a record of where material came from, and "
                 "unknown items quarantined until assessed. Organic residues go to "
                 "mat-organic-processing, hazardous items to mat-hazardous-streams, residual waste to the "
                 "municipal service.",
     routes_plus=[{"name": "Authorised collector with verified acceptance criteria", "access": "service"}])

# ------------------------------------------------------------------ machines
rename("mech-machine-power", "Drive machines with rotary, hydraulic or pneumatic power",
       "Covers the compressed-air gap (policy section 5) and tractors as mobile power.",
       description="Matching a power source to a machine's duty (power, speed, starting load, duty cycle, "
                   "mounting and enclosure) and to the supply available, and keeping it running: electric "
                   "motors and their controllers, shared engine-driven hydraulic and rotary power units, "
                   "tractors as mobile power for implements (PTO, hydraulics, drawbar), and compressors "
                   "with air receivers for pneumatic tools, the receivers inspected as pressure systems.")
rename("mech-power-transmission", "Transmit mechanical power and motion",
       "Covers the motion and actuation gap (policy section 5) with linear drives.",
       description="Getting power and motion from a motor or engine to a machine at the speed, force and "
                   "torque it needs: shafts and keys, bearings and their lubrication, couplings, belt and "
                   "chain drives, gears and gearboxes, lead and ball screws, rails and linear actuators. "
                   "Selecting and sizing them for the load, aligning and tensioning them, and guarding "
                   "moving parts.")

# ------------------------------------------------------------------ mobility
keep("mob-goods-transport", "Canonical goods movement; holds delivery and collection.",
     description="Goods delivered or collected lawfully, with load restraint: handed over at a pickup "
                 "point, market or shared round, by commercial delivery, shared vehicle, approved trailer "
                 "or freight service, kept cold or protected where needed.")
requirement("mob-journey-coordination", "CM-MOBILITY baseline acceptance",
            "Pooling and agreeing fallbacks is planning for the transport functions (R2).",
            text="Journeys and deliveries pooled where it saves cost, and a winter fallback agreed for "
                 "each essential journey (formerly mob-journey-coordination).")
keep("mob-onsite-handling", "Canonical on-site handling; holds workshop carts and lifting aids and machine "
     "loading.",
     description="Loads moved around the site and the workshop within rated capacities: handcart, "
                 "wheelbarrow, workshop carts and lifting aids, pallet equipment, a tractor front loader, "
                 "or a hired service.")
rename("mob-passenger-access", "Make journeys beyond walking and cycling distance",
       "Canonical passenger travel; holds transport to appointments.",
       description="Journeys to work, services and appointments by public transport, ride share, licensed "
                   "or volunteer transport, patient transport, or a private or shared vehicle, in every "
                   "season, including for people who cannot travel by their own means.",
       routes_plus=[{"name": "Patient or volunteer transport", "access": "service"}])
rename("mob-safe-handling-transfer", "Help people with limited mobility to travel",
       "Bundled people and goods: goods restraint is mob-goods-transport, on-site handling "
       "mob-onsite-handling.",
       description="Ramps, rated aids and trained assistance that get people with limited mobility on and "
                   "off vehicles and to their destination safely.")
merge("mob-walking-routes", "infra-site-access-routes",
      "On-site paths are site routes; public paths beyond the site are external.")
classify("trans-asset-tracking", "Tracking goods and assets is logistics carried by information systems.", domains=[TRANS, INFO])
keep("trans-light-cargo")
keep("trans-snow-travel", "Candidate; proposed for approval.")

# ------------------------------------------------------------------ preserve
rename("off-grid-cold-storage", "Keep food chilled and frozen",
       "Off-grid is a route, not the function.")
merge("store-cold-chain-monitoring", "ctrl-condition-monitoring",
      "Storage temperature logging and alarms are condition monitoring (policy section 4).")
keep("store-drying")
keep("store-fermentation-canning", "Candidate; proposed for approval.")
keep("store-hermetic-dry-storage")
rename("store-packaging-traceability", "Package, label and trace goods",
       "Canonical packaging and traceability for food and goods sold.",
       description="Food and goods packed in food-safe or suitable containers and labelled, with batch "
                   "and date records and stock rotation; legal labelling and batch records where food or "
                   "regulated goods are sold.")
keep("store-root-cellar")
requirement("store-storage-planning", "CM-PRESERVE assumption",
            "Requirements analysis (R2; precedent elec-load-assessment).",
            text="What to store, how much and for how long comes from the household's food basket and "
                 "the gap between harvests (formerly store-storage-planning).")
keep("store-thermal-preservation")

# ------------------------------------------------------------------ sanitation
keep("san-emptying-conveyance", "Candidate; proposed for approval.")
keep("san-excreta-treatment")
keep("san-greywater-treatment", "Candidate; its treatment steps reuse the new process functions.",
     description="Greywater and other wastewater treated for safe discharge or reuse: by sewer to "
                 "municipal treatment, or an approved on-site system (settling, biological treatment such "
                 "as a reed bed or aerobic unit, and disinfection where water is reused).")
keep("san-handwashing", description="A handwashing facility with water and soap at or near the toilet and "
     "where food is prepared; soap bought, or made to a known recipe and stored safely.")
keep("san-lawful-disposal", "Disposal is not recovery (policy section 6): the map counts it only at "
     "minimum and baseline.")
rename("san-nutrient-recovery", "Use treated excreta on land lawfully",
       "Clean organics and manure have different pathogen risks and go to mat-organic-processing; "
       "what remains is human-derived material.",
       description="Faecal sludge, compost from excreta and other human-derived products used on land only "
                   "after a process validated to reduce pathogens (composting held at set temperatures for "
                   "set times, prolonged storage) and as authorised under the law of the place of use (for "
                   "sewage sludge, EU Directive 86/278/EEC or US 40 CFR 503). Urine is "
                   "san-urine-management.",
       routes_minus=["Composting clean organics", "Managed animal manure"])
merge("san-operation-maintenance", "mnt-tasks-triggers",
      "Servicing, inspection and failure response are the maintenance functions; pathogen exposure "
      "during servicing is the node's requirement.")
requirement("san-sanitation-safety-planning", "CM-SANITATION minimum acceptance",
            "A sanitation safety plan is the assessment that precedes choosing controls (R2).",
            text="A sanitation safety plan (WHO sanitation safety planning) names the users, waste "
                 "streams, site, groundwater, receptors, rules and exposure pathways before a system is "
                 "chosen (formerly san-sanitation-safety-planning).")
keep("san-stream-separation")
keep("san-toilet-containment")
keep("san-urine-management")

# ------------------------------------------------------------------ shared assets
merge("shr-access-allocation", "shr-asset-inventory", "Booking and lending are one service (R4).")
rename("shr-asset-inventory", "Lend and return shared items",
       "Canonical lending; its register part is mnt-asset-register.",
       description="Shared items booked and allocated by rules users agree are fair (priority, emergency "
                   "use, overdue items), lent under recorded custody, checked for condition out and back "
                   "in and carried safely, with damage and incidents reported; ownership, insurance and "
                   "liability settled first.")
merge("shr-availability-condition", "mnt-fault-response",
      "\"Through the maintenance capabilities\", its own description.")
merge("shr-competence-check", "skl-competence-assessment", "The same assessment of competence (R4).")
requirement("shr-demand-eligibility", "CM-SHARED assumption; eligibility rules in shr-asset-inventory",
            "Deciding what to share is requirements analysis (R2).",
            text="What to share and with whom is decided from members' requests and observed hire and "
                 "use, and revisited as demand becomes known (formerly shr-demand-eligibility).")
merge("shr-funding-renewal", "gov-finance-controls", "Fees and replacement reserves are financial control.")

# ------------------------------------------------------------------ skills
keep("skl-competence-assessment", "Canonical competence check; holds skill records and the shared-item "
     "check.",
     description="The learner does the task to a stated standard, with clear stop conditions, observed in "
                 "proportion to its hazard, or holds the qualification the law requires; results "
                 "recorded with renewal dates for hazardous or regulated tasks, including before anyone "
                 "uses a shared item that can injure.")
merge("skl-knowledge-retention", "skl-learning-materials",
      "Written, versioned procedures are the instructions; teaching others is supervised practice.")
rename("skl-learning-materials", "Find, write and keep practical instructions",
       "Canonical instructions: found, written, versioned and kept.",
       description="Manuals, extension bulletins, older practical texts and recognised courses found and "
                   "checked against current safety practice; procedures written down, versioned and kept "
                   "where they survive an outage, so no essential task depends on one person.")
merge("skl-practice-environment", "skl-supervised-instruction", "Practice is part of supervised learning.")
merge("skl-skill-records", "skl-competence-assessment", "The record of an assessment.")
rename("skl-supervised-instruction", "Learn by supervised practice",
       "Holds the practice environment.",
       description="Apprenticeship, demonstration, peer teaching or a course with a competent teacher, "
                   "practising on mock-ups or real tasks where mistakes harm no one.")
requirement("skl-task-skill-gaps", "CM-SKILLS assumption",
            "Training-needs analysis (R2).",
            text="The skills, hazards and legal qualifications each task needs are listed by task "
                 "analysis, with who has them (formerly skl-task-skill-gaps).")

# ------------------------------------------------------------------ thermal
keep("shel-building-energy-design", "Heat-loss and moisture assessment is engineering measurement and "
     "analysis used by insulation, heating, ventilation and overheating (R2).")
classify("shel-domestic-hot-water", "Heating water is an energy function.", domains=[ENERGY])
keep("shel-frost-safe-foundation", "Candidate; proposed for approval.")
split("shel-heat-storage-distribution", ["heat-storage", "heat-distribution"],
      "Bundled (policy section 3): storing heat is an energy function reused by heating, hot water and "
      "greenhouses; distributing it to rooms is a building service.")
split("shel-indoor-climate-control", ["ctrl-condition-monitoring", "ctrl-process-automation"],
      "Bundled measuring, maintaining and controlling: monitoring and automatic control are cross-cutting "
      "(policy section 4); maintenance of heating and ventilation is CM-MAINTENANCE.")
keep("shel-insulation-airtightness")
keep("shel-moisture-exclusion")
keep("shel-overheating-control")
keep("shel-structure-envelope")
classify("space-heating-cold-climate", "Space heating is an energy function.", domains=[ENERGY])

# ------------------------------------------------------------------ timber
keep("timber-drying")
rename("timber-grading", "Identify, grade and allocate timber",
       "Canonical timber classification; holds identification and sorting.",
       description="Species identified, logs and boards sorted and assessed for defects and "
                   "contamination, each piece measured, moisture-checked and allocated to a use, with "
                   "qualified structural grading where required and traceability.")
keep("timber-harvest-extraction")
merge("timber-identification-sorting", "timber-grading", "Sorting by use is allocation (R4).")
rename("timber-residue-use", "Recover timber residues",
       "Disposal is not recovery (policy section 6); disposal stays as the fallback route.",
       description="Offcuts reused; sawdust and bark used as mulch or bedding or composted "
                   "(mat-organic-processing); clean wood burned as fuel where suitable; residues not "
                   "recovered disposed of lawfully. Treated or unknown wood never burned as ordinary fuel "
                   "or used for food contact.")
keep("timber-sawmilling")
merge("timber-stock-storage", "mat-collection-storage", "Canonical materials storage (R4).")
keep("timber-supply")

# ------------------------------------------------------------------ transport (light) and water
keep("safe-water-storage")
keep("water-acquisition")
keep("water-disinfection", "Candidate; now in every map level where its hazard applies. Proposed for "
     "approval after its graph review.",
     description="Inactivating pathogens in drinking water: boiling, solar disinfection (SODIS), "
                 "chlorination and on-site hypochlorite generation, with disinfectant of known strength, "
                 "labelled, dated and stored away from food and heat. Chlorine does not kill "
                 "Cryptosporidium.")
keep("water-distribution", "Holds backflow prevention and drinking-water materials.",
     description="Getting water from the source to households: carrying in containers, gravity-fed pipes "
                 "and tapstands, pumped networks; pipe and fittings approved for drinking water (no "
                 "lead), and backflow prevention where drinking water meets other systems.")
keep("water-filtration")
keep("water-lifting")
merge("water-operation-maintenance", "mnt-tasks-triggers",
      "Routine servicing, cleaning and disinfection after repair are planned maintenance; testing is "
      "water-quality-testing; its pump-seal procedure is a repair technology.")
classify("water-quality-testing", "Testing water with instruments is measurement.", domains=[MEAS])
keep("water-source-protection")
merge("water-system-monitoring", "ctrl-condition-monitoring",
      "Tank level, flow and pump status monitoring is condition monitoring (policy section 4).")
keep("water-treatment-selection", "Hazard list completed (radon, uranium, pesticides).",
     description="Chemical and radiological contaminants found by source tests (arsenic, fluoride, "
                 "nitrate, iron, manganese, uranium, radon, pesticides and others) removed by "
                 "adsorption, ion exchange, aeration, oxidation and filtration or reverse osmosis, "
                 "chosen from the test results and shown to work by retesting. Clarification and pathogen "
                 "removal are water-filtration and water-disinfection; lead from plumbing is controlled "
                 "by water-distribution's materials.")

# ------------------------------------------------------------------ workshop
split("ws-casting-forging", ["ws-casting", "ws-forging"],
      "Bundled (policy section 3): molten-metal and mould hazards differ from forging and heat "
      "treatment.")
keep("ws-design-cad")
keep("ws-digital-fabrication")
rename("ws-electronics-repair", "Make and repair electronic assemblies",
       "Covers the electrical assembly production gap (policy section 5); its PCB design tools already "
       "sit here.",
       description="Low-voltage electronic and electrical assemblies diagnosed, repaired and made: testing, "
                   "soldering, reflashing firmware, replacing boards, PCB design and assembly, wiring looms "
                   "and control panels. Mains wiring is qualified work (elec-site-distribution). "
                   "Production library CAP25.")
keep("ws-hand-tools-fastening")
keep("ws-machining")
rename("ws-materials-quality", "Inspect and accept materials and parts",
       "Canonical acceptance inspection; holds mat-fitness-verification.",
       description="Stock and recovered items labelled and segregated, inspected and, where needed, tested "
                   "or certified against acceptance criteria for the intended use, with records and "
                   "traceability; no ungraded stock in safety-critical service.")
keep("ws-metal-cutting-forming")
keep("ws-metal-fabrication-welding", "Candidate; also holds farm-implement self-build. Proposed for approval "
     "after its graph review.")
classify("ws-metrology", "Dimensional measurement for fabrication.", domains=[MANUF, MEAS])
keep("ws-polymer-recycling")
keep("ws-safe-workspace")
keep("ws-tool-sharpening", "Abrasive sharpening is a workshop process, not maintenance management.")
keep("ws-woodworking")
split("ws-workshop-handling-storage", ["ws-work-holding"],
      "Bundled (policy section 3): work-holding stays a workshop function; storage joins "
      "mat-collection-storage and handling mob-onsite-handling.",
      also=["mat-collection-storage", "mob-onsite-handling"])


# ======================================================================
# New capabilities: splits and gaps (policy sections 3 and 5)
# ======================================================================
def cap(name, description, purpose, failure_modes, sc, domains, source, routes=(), produces=()):
    return {"name": name, "description": description, "purpose": purpose,
            "failure_modes": list(failure_modes), "safety_critical": sc, "domains": domains,
            "source": source, "routes": list(routes), "produces": list(produces)}


NEW = {
    "san-bathing": cap(
        "Bathe and wash", "Facilities to bathe or shower and wash the body, with hot water at a safe "
        "temperature, privacy, slip-resistant floors and drainage to greywater treatment.",
        "Personal hygiene.", ["Scalding from hot water above a safe outlet temperature.",
                              "Slips in wet areas."], False, [], "split of san-bathing-laundry"),
    "clo-laundry": cap(
        "Wash, dry and care for clothing and textiles", "Clothing and household textiles washed by "
        "hand or machine, dried indoors or out without causing damp, and stored clean, with laundry "
        "greywater to treatment.", "Clean, dry clothing and bedding.",
        ["Indoor drying adding moisture that causes condensation and mould."], False, [],
        "split of san-bathing-laundry"),
    "food-harvesting": cap(
        "Harvest crops", "Crops harvested at the right stage for eating, storing or seed, by hand tools "
        "or machines, handled to avoid bruising and contamination, and moved to cleaning or storage "
        "promptly.", "Crops off the field at their best.",
        ["Harvest too early or late, or delayed by weather, losing yield or storage life."], False, [],
        "split of food-harvest-cleaning"),
    "food-post-harvest-handling": cap(
        "Clean, sort and condition harvested crops", "Threshing, winnowing, washing, sorting, grading, "
        "curing and drying crops to the condition their store needs, on cleanable surfaces with safe "
        "water.", "Crops fit for storage or sale.",
        ["Wet or damaged produce stored, so it rots or grows moulds.",
         "Wash water contaminating produce."], False, [MATER], "split of food-harvest-cleaning"),
    "food-grain-milling": cap(
        "Mill grain into flour and meal", "Clean, dry grain dehulled where needed and milled to flour or "
        "meal by hand or powered stone or burr mills, sifted and kept from moisture and pests, with "
        "dust controlled.", "Flour and meal from local grain.",
        ["Flour dust: respiratory exposure, and a fire or explosion risk in enclosed mills.",
         "Moist or mouldy grain milled, carrying mycotoxins into food."], True, [MATER],
        "split of food-processing-milling-pressing"),
    "food-oil-pressing": cap(
        "Press and clarify oil from seed", "Oil seed cleaned, conditioned and pressed in screw or ram "
        "presses, the oil settled or filtered and stored away from light, heat and air; press cake "
        "used as feed where safe.", "Edible oil and press cake from local seed.",
        ["Entanglement at the press screw and drive.", "Rancid or contaminated oil from poor "
         "clarification or storage."], True, [MATER], "split of food-processing-milling-pressing"),
    "heat-storage": cap(
        "Store heat", "Heat from an intermittent source (a wood fire, solar heat, off-peak or surplus "
        "electricity) stored in thermal mass, a water buffer tank or a heat store for the hours it is "
        "needed, with temperature and pressure limits kept.", "Heat available when the source is off.",
        ["An unvented store overheating or overpressurising without a working relief valve."], True,
        [ENERGY], "split of shel-heat-storage-distribution"),
    "heat-distribution": cap(
        "Distribute heat within buildings", "Heat carried from a heat source or store to rooms by "
        "hydronic circuits with pumps and valves, ducts, or warm-air paths, balanced so each room gets "
        "the heat it needs.", "Warmth in each room that needs it.",
        ["Unbalanced circuits leaving rooms cold.", "Freezing of hydronic circuits in unheated spaces."],
        False, [ENERGY], "split of shel-heat-storage-distribution"),
    "ws-casting": cap(
        "Cast metal parts", "Metal melted and poured into sand or permanent moulds from patterns, "
        "cooled, fettled and inspected, by a local foundry setup or a foundry service.",
        "Metal parts in shapes that are hard to machine or fabricate.",
        ["Molten metal splash, and steam explosions from damp moulds or tools.",
         "Furnace fumes and carbon monoxide."], True, [MANUF], "split of ws-casting-forging"),
    "ws-forging": cap(
        "Forge and heat-treat metal", "Steel and iron heated and shaped by hammer or press, and tool "
        "steel hardened and tempered to a set hardness, by a smith or a local forge.",
        "Tools and parts from bar and scrap.",
        ["Burns and flying scale.", "Quench-oil fires.", "Carbon monoxide from forge fires indoors."],
        True, [MANUF], "split of ws-casting-forging"),
    "ws-work-holding": cap(
        "Hold and support work", "Benches, vices, clamps, sawhorses, fixture tables and jigs that hold "
        "and support work securely at a working height for cutting, joining and assembly, within their "
        "stated loads.", "Safe, accurate work at the bench.",
        ["Work moving under a tool because it is not held securely.",
         "A bench or support overloaded or unstable."], False, [MANUF],
        "split of ws-workshop-handling-storage"),
    "ctrl-condition-monitoring": cap(
        "Monitor conditions and raise alarms", "Sensors, loggers and alarms that track temperature, "
        "humidity, CO2, water level, flow, pump status or dissolved oxygen against set limits and alert "
        "a person in time to act; calibrated where a decision depends on the reading, as for vaccines "
        "and medicines.", "Problems caught before food, medicines, water supply or animals are lost.",
        ["An alarm that does not reach anyone, or a sensor that drifts unnoticed.",
         "Loss of power to the monitor at the moment it is needed."], True, [MEAS, INFO],
        "store-cold-chain-monitoring, water-system-monitoring and the monitoring of "
        "shel-indoor-climate-control"),
    "ctrl-process-automation": cap(
        "Control processes automatically", "Controllers and actuators that keep heating, ventilation, "
        "greenhouse climate, irrigation, pumps or loads within set limits without a person present, and "
        "fail to a safe state: thermostats and relays, microcontroller and PLC controllers, and home "
        "automation platforms.", "Processes kept in range unattended.",
        ["A controller fails on, overheating, flooding or draining a system.",
         "Software or network failure stops control with no manual fallback."], False, [MEAS],
        "gap (policy section 5); the control half of shel-indoor-climate-control"),
    "proc-aeration": cap(
        "Aerate water and transfer gases", "Oxygen dissolved into water, and carbon dioxide stripped "
        "from it, by blowers and diffusers, airlifts, paddles or cascades, sized to the oxygen demand "
        "with a backup for animals that depend on it: fish tanks and ponds, aquaponics, aerobic "
        "wastewater treatment and forced-air composting.", "Dissolved oxygen kept above the limit of "
        "the animals or process.",
        ["Air supply failure: fish can die within minutes to hours at high stocking."], True, [MATER],
        "gap (policy section 5)"),
    "proc-solid-liquid-separation": cap(
        "Separate solids from liquids", "Solids removed from process water and slurries by settling, "
        "swirl separators, screens and filters, and the solids collected for treatment or use: fish "
        "solids in aquaculture, greywater pre-treatment, manure slurry, and oil and juice "
        "clarification. Drinking-water filtration is water-filtration.",
        "Clear water for the next process step, and solids recovered.",
        ["Solids carried over, clogging biofilters, pipes or soakaways."], False, [MATER],
        "gap (policy section 5)"),
    "proc-biological-treatment": cap(
        "Treat water biologically", "Bacteria in a biofilter, reed bed or aerobic unit convert ammonia "
        "to nitrate and break down organic matter: nitrifying biofilters in aquaculture and aquaponics, "
        "constructed wetlands and aerobic units for greywater, sized to the load with the conditions "
        "the bacteria need.", "Water with ammonia and organic load removed.",
        ["Biofilter not yet established, or killed by a chemical or loss of flow: ammonia and nitrite "
         "rise."], False, [MATER], "gap (policy section 5)"),
    "mat-organic-processing": cap(
        "Compost and digest organic residues", "Kitchen and garden waste, crop residues, manure, "
        "bedding and timber residues composted, vermicomposted or anaerobically digested into soil "
        "amendments and biogas, with the temperature, moisture and time the process needs; human "
        "excreta excluded (san-excreta-treatment).", "Organic residues returned as compost or energy.",
        ["Compost too cool or short to kill weed seeds and pathogens in manure.",
         "Runoff from heaps or digestate reaching water; methane or hydrogen sulphide in enclosed "
         "digesters."], True, [MATER], "gap (policy section 5); clean organics from "
        "san-nutrient-recovery and the compost route of soil-amendments",
        routes=[{"name": "Hot composting", "access": "practice"},
                {"name": "Vermicomposting", "access": "practice"},
                {"name": "Anaerobic digestion", "access": "fabricate"}]),
    "food-animal-feed": cap(
        "Produce and conserve animal feed", "Forage and feed for the household's livestock grown, cut, "
        "dried as hay or ensiled, and grain and press cake stored and mixed into rations, kept free of "
        "mould and contamination.", "Feed for livestock through the winter without buying it all.",
        ["Hay baled damp heating and catching fire.", "Mouldy or soil-contaminated silage causing "
         "listeriosis or mycotoxin poisoning.", "Silage effluent reaching water."], True, [],
        "gap (policy section 5)"),
}

# Gaps investigated (policy section 5): outcome for each.
GAPS = [
    ("Soil cultivation", "food-soil-preparation, renamed Cultivate soil and prepare beds", "existing"),
    ("Process automation", "ctrl-process-automation", "new"),
    ("Gas transfer and aeration", "proc-aeration", "new"),
    ("Solid-liquid separation", "proc-solid-liquid-separation", "new"),
    ("Biological water treatment", "proc-biological-treatment", "new"),
    ("Compressed air", "mech-machine-power, extended to pneumatic power", "existing"),
    ("Motion and actuation", "mech-power-transmission (linear drives) with ctrl-process-automation "
     "(actuators)", "existing"),
    ("Electrical assembly production", "ws-electronics-repair, renamed Make and repair electronic "
     "assemblies", "existing"),
    ("Organic resource processing", "mat-organic-processing", "new"),
    ("Animal feed production", "food-animal-feed", "new"),
]

# ======================================================================
# Implementations moved (technologies first; designs follow their technology)
# ======================================================================
MOVE_TECH = {
    "ctrl-air-quality-monitoring": "ctrl-condition-monitoring",
    "ctrl-building-automation": "ctrl-process-automation",
    "food-growing-environment-control": "ctrl-process-automation",
    "irrigation-control": "ctrl-process-automation",
    "mon-temp-logging": "ctrl-condition-monitoring",
    "water-tank-level-sensing": "ctrl-condition-monitoring",
    "env-soil-moisture-sensing": "soil-water-management",
    "harvest-root-washer": "food-post-harvest-handling",
    "trac-used-tractor": "mech-machine-power",
    "tools-farm-workshop-self-build": "ws-metal-fabrication-welding",
    "pump-seal-replacement": "mnt-fault-response",
    "ws-sand-casting": "ws-casting",
    "ws-blacksmithing": "ws-forging",
    "ws-fixture-tables": "ws-work-holding",
    "ws-modular-storage": "mat-collection-storage",
}
# Designs and references whose stored capability differs from their
# technology's (18 found 2026-12-18) are set to their technology's capability.
# New technology record for a method that was a capability (R1).
NEW_TECH = {
    "soil-rotation-planning": {
        "capability": "soil-cover-organic-matter", "name": "Crop rotation with cover crops",
        "pathway": "practice",
        "description": "Crops grown in a planned sequence, with cover crops and leys, so each field "
                       "alternates crop families: breaks pest and disease cycles, balances nutrient "
                       "demand and keeps the soil covered, following regional guidance."},
}

# ======================================================================
# Technical domains (policy section 4): the full set of domain links after
# the migration. Capabilities not listed have none. Entries in D or NEW with
# "domains" override the current links; others keep them.
# ======================================================================

# ======================================================================
# Library links (production library records linked to capabilities)
# ======================================================================
LIBRARY_FIX = [
    # (record, capability, action, note)
    ("CAP14", "winter-protected-cultivation", "reject",
     "Livestock and aquaculture are not protected cultivation (phase 6 section 3)."),
    ("CAP14", "food-aquaculture", "confirm", "Aquaculture (phase 7)."),
    ("CAP14", "food-small-ruminants-bees", "confirm", "Livestock (phase 7)."),
]

# ======================================================================
# Dependencies added (reconciling the new and canonical functions)
# ======================================================================
NEW_DEPS = [
    ("food-soilless-cultivation", "food-aquaculture", "requires", "aquaponics"),
    ("food-soilless-cultivation", "proc-aeration", "requires", ""),
    ("food-soilless-cultivation", "proc-biological-treatment", "requires", "aquaponics"),
    ("food-soilless-cultivation", "proc-solid-liquid-separation", "requires", "aquaponics"),
    ("food-soilless-cultivation", "ctrl-condition-monitoring", "requires", ""),
    ("food-aquaculture", "proc-aeration", "requires", "tank culture"),
    ("food-aquaculture", "proc-biological-treatment", "requires", "recirculating tanks"),
    ("food-aquaculture", "proc-solid-liquid-separation", "requires", "recirculating tanks"),
    ("food-aquaculture", "ctrl-condition-monitoring", "requires", "tank culture"),
    ("san-greywater-treatment", "proc-solid-liquid-separation", "requires", "on-site treatment"),
    ("san-greywater-treatment", "proc-biological-treatment", "benefits-from", "on-site treatment"),
    ("soil-cover-organic-matter", "mat-organic-processing", "benefits-from", ""),
    ("soil-nutrient-acidity", "mat-organic-processing", "benefits-from", ""),
    ("timber-residue-use", "mat-organic-processing", "benefits-from", ""),
    ("food-small-livestock", "food-animal-feed", "benefits-from", ""),
    ("food-small-ruminants-bees", "food-animal-feed", "benefits-from", ""),
    ("food-small-ruminants-bees", "infra-zoning-fencing", "requires", ""),
    ("food-grain-milling", "food-post-harvest-handling", "requires", ""),
    ("food-oil-pressing", "food-post-harvest-handling", "requires", ""),
    ("food-oil-pressing", "proc-solid-liquid-separation", "benefits-from", ""),
    ("heat-distribution", "heat-storage", "benefits-from", ""),
    ("space-heating-cold-climate", "heat-distribution", "benefits-from", ""),
    ("shel-domestic-hot-water", "heat-storage", "benefits-from", ""),
    ("winter-protected-cultivation", "heat-storage", "benefits-from", ""),
    ("winter-protected-cultivation", "ctrl-process-automation", "benefits-from", ""),
    ("soil-water-management", "ctrl-process-automation", "benefits-from", ""),
    ("ctrl-process-automation", "ctrl-condition-monitoring", "requires", ""),
    ("ctrl-process-automation", "mech-power-transmission", "benefits-from", ""),
    ("ctrl-process-automation", "ws-electronics-repair", "benefits-from", ""),
]
# Every other dependency with a retired end is moved to the canonical target
# (merge: its target; split: SPLIT_EDGE below or the first new code), or
# rejected with a note where the content became a requirement or a technology,
# where the move would duplicate an edge, or where it would point at itself.
SPLIT_EDGE = {
    "food-harvest-cleaning": "food-post-harvest-handling",
    "san-bathing-laundry": "san-bathing",
    "shel-heat-storage-distribution": "heat-distribution",
    "shel-indoor-climate-control": "ctrl-condition-monitoring",
    "ws-casting-forging": "ws-casting",
    "ws-workshop-handling-storage": "ws-work-holding",
    "food-processing-milling-pressing": "food-grain-milling",
}

# ======================================================================
# Maps (policy section 6). Operations, applied in order to each map:
#   ("swap", old, new, note)        node and every rule reference re-pointed
#   ("strip", code)                 node and rule references removed
#   ("strip_level", code, level)    rule reference removed at one level
#   ("cond", code, condition, levels)  a bare or conditional reference made
#                                   conditional with this text at these levels
#   ("add", code, condition|None, levels, note)  new node (optional when
#                                   conditional) and rule reference
#   ("note", code, text)            node note
#   ("threshold", level, text)      the need's threshold and the map outcome
#   ("label", level, text)          rule label
#   ("assume", text) ("external", text) ("boundary", text) ("metric", text)
#   ("accept", level, text)         appended to the level's acceptance
# Duplicate references within a rule are removed after the operations.
# ======================================================================
ALL = ("minimum", "baseline", "improved")
BI = ("baseline", "improved")
IMP = ("improved",)


def _req(code):
    return D[code]["text"]


def IF(code, condition):
    return {"if": {"then": code, "condition": condition}}


_CON_MIN = ["safe-water-storage", "con-essential-inventories", "comms-emergency-calling",
            IF("space-heating-cold-climate", "the outage can fall in the cold season"),
            IF("elec-battery-storage", "a critical load needs power through the outage (medical device, "
                                       "water pump, heating controls, sump pump)")]
_CON_BASE = ["con-warning-coordination", "mnt-fault-response"]


MAPS = {
    "CM-AIR": [
        ("cond", "safety-radon", "the long-term radon test exceeds the reference level", BI),
        ("note", "air-quality-assessment", "Includes the long-term radon test from the baseline level."),
        ("note", "safety-radon", "Where the long-term test exceeds the reference level."),
    ],
    "CM-CARE": [
        ("strip", "care-quality-review"),
        ("accept", "improved", _req("care-quality-review")),
        ("swap", "care-service-access-transport", "mob-passenger-access",
         "Accessible, volunteer or patient transport to appointments and services."),
        ("threshold", "minimum", "Each person's urgent and safety needs met or referred the same day; "
         "abuse or neglect recognised and reported; the help each person has agreed to is in place or "
         "referred."),
        ("label", "minimum", "urgent needs met, safeguards, agreed help in place"),
    ],
    "CM-CLOTHING": [
        ("swap", "san-bathing-laundry", "clo-laundry", "Clean, dry and store clothing and bedding."),
        ("swap", "clo-textile-reuse", "mat-item-recovery",
         "Every household retires textiles: by exchange, repair or authorised textile recycling."),
    ],
    "CM-COMMS": [
        ("swap", "comms-resilience-check", "elec-battery-storage",
         "Router, phones and radios kept powered through outages (power bank or UPS), checked by safe "
         "non-emergency tests."),
    ],
    "CM-CONTINUITY": [
        ("strip", "con-service-criticality"),
        ("strip", "con-disruption-scenarios"),
        ("strip", "con-exercises"),
        ("swap", "con-fallback-supply", "safe-water-storage",
         "Stored drinking water for the outage period."),
        ("swap", "con-safe-restoration", "mnt-fault-response",
         "Services restored by competent repair with safe isolation, tested before use."),
        ("node", "comms-emergency-calling", False, "A way to call for help through the outage."),
        ("node", "space-heating-cold-climate", True,
         "A heat source that works without grid power, or a warm refuge."),
        ("node", "elec-battery-storage", True, "Backup supply for the critical loads."),
        # A warning or a stock is no longer an alternative to a service's fallback.
        ("rules", {"minimum": _CON_MIN, "baseline": _CON_MIN + _CON_BASE,
                   "improved": _CON_MIN + _CON_BASE}),
        ("set_basis", "essential-services", "Services the map's other needs provide; the household's "
         "own list of essential services (assumption) selects those that apply."),
        ("assume", _req("con-service-criticality")),
        ("assume", _req("con-disruption-scenarios")),
        ("accept", "baseline", _req("con-exercises")),
        ("threshold", "minimum", "Through a 72-hour loss of power, water supply, heating or "
         "communications, the household keeps drinking water, warmth, essential food and medicines, "
         "and a way to call for help, without unsafe improvisation (European Commission, Preparedness "
         "Union Strategy, March 2025: at least 72 hours of self-sufficiency)."),
        ("threshold", "baseline", "For the disruptions likely in the area, each essential service has "
         "a fallback shown to work in a safe test, and is restored safely by competent repair."),
        ("label", "minimum", "72 hours without the essential services"),
    ],
    "CM-ELECTRIC": [
        ("cond", "elec-local-generation", "there is no grid supply, or local generation is justified "
         "against grid service", ALL),
        ("note", "elec-battery-storage", "Any route that serves the agreed critical loads for the "
         "required duration: battery, power bank or UPS, permitted or hired generator, or shared "
         "backup. A non-electrical fallback for a load is a continuity measure (CM-CONTINUITY)."),
        ("threshold", "minimum", "Essential loads served safely; in an outage each essential load is "
         "either kept supplied or shut down safely with its fallback in place."),
    ],
    "CM-EXCHANGE": [
        ("swap", "exc-preparation-tracing", "store-packaging-traceability",
         "Traceability is part of the baseline."),
        ("swap", "exc-delivery-collection", "mob-goods-transport",
         "Pickup, market, shared round or carrier; cold or protected where needed."),
    ],
    "CM-FOOD": [
        ("swap", "env-soil-weather-monitoring", "soil-zone-assessment",
         "Soil tested and assessed for each growing area; CM-SOIL SOIL01."),
        ("strip", "soil-rotation-planning"),
        ("swap", "food-harvest-cleaning", "food-harvesting", None),
        ("strip", "food-basket-planning"),
        ("strip", "food-farm-tools-self-build"),
        ("add", "food-animal-feed", "livestock feed is produced on the holding rather than bought", IMP,
         None),
        ("accept", "minimum", _req("food-basket-planning")),
        ("accept", "baseline", _req("food-basket-planning")),
        ("label", "minimum", "a sufficient basket"),
    ],
    "CM-GOVERNANCE": [
        ("strip", "gov-membership-rights"),
        ("strip", "gov-roles-authority"),
        ("strip", "gov-review-reporting"),
    ],
    "CM-HEALTH": [
        ("swap", "store-cold-chain-monitoring", "ctrl-condition-monitoring",
         "Medicines or vaccines that need refrigeration at home: a calibrated thermometer or logger "
         "with an alarm; shared with CM-PRESERVE."),
        ("swap", "care-service-access-transport", "mob-passenger-access", "Shared with CM-CARE."),
    ],
    "CM-INFRA": [
        ("strip", "infra-layout-access-planning"),
        ("strip", "infra-utility-interfaces"),
        ("cond", "farm-traction-earthmoving", "earthworks are needed for foundations, drainage, tracks "
         "or ponds", IMP),
        ("assume", _req("infra-layout-access-planning")),
        ("boundary", _req("infra-utility-interfaces")),
        ("threshold", "minimum", "Site surveyed and its hazards marked; essential areas safely "
         "accessible in every season and protected against obvious water ingress; dangerous areas "
         "fenced or isolated."),
    ],
    "CM-LIVELIHOOD": [
        ("strip", "liv-proposition"),
        ("strip", "liv-compliant-production"),
        ("swap", "liv-market-delivery", "exc-procurement-orders",
         "Sales through markets, shops, orders or direct sale."),
        ("swap", "liv-cash-management", "gov-finance-controls", None),
        ("strip", "liv-review-decision"),
        ("add", "exc-procurement-orders", None, ("minimum",), None),
        ("add", "exc-settlement", None, ALL, "Payments taken and recorded for tax."),
        ("boundary", _req("liv-compliant-production")),
        ("accept", "improved", _req("liv-review-decision")),
        ("threshold", "minimum", "A product or service sold to a paying customer, or a household "
         "saving made, at a recorded cost and price."),
        ("label", "minimum", "a first costed sale"),
    ],
    "CM-MAINTENANCE": [
        ("swap", "mnt-spares-services", "con-essential-inventories",
         "Critical spares and consumables stocked with reorder levels; specialist services are "
         "external dependencies."),
        ("strip", "mnt-restoration-records"),
        ("strip", "mnt-reliability-renewal"),
        ("strip_level", "mnt-tasks-triggers", "minimum"),
        ("add", "mnt-defect-inspection", None, ("minimum",), None),
        ("accept", "improved", _req("mnt-reliability-renewal")),
        ("threshold", "minimum", "Critical assets in safe working order: each has a named keeper and is "
         "checked before use, and an asset with a defect that makes it unsafe is taken out of use until "
         "it is repaired and tested."),
        ("threshold", "baseline", "Planned maintenance done on time and recorded for the critical "
         "assets, with spares on hand and faults repaired and tested before reuse."),
        ("label", "minimum", "critical assets safe, unsafe ones out of use"),
        ("field", "boundary", "Asset information, planned and corrective maintenance and restoration. "
         "Repair stays with the maps that place mnt-fault-response (W10, E08, MOB07, CON07, SHR07); "
         "this map is their common operating system, not a catalogue of repair procedures."),
    ],
    "CM-MATERIALS": [
        ("strip", "mat-source-demand"),
        ("swap", "mat-fitness-verification", "ws-materials-quality", None),
        # The authorised-collector route stays an alternative for each stream, now as a route of
        # waste-solid-recovery (MAT02).
        ("swap", "mat-regional-recycling", "waste-solid-recovery", None),
        ("strip", "mat-balance-economics"),
        ("assume", _req("mat-source-demand")),
        ("metric", _req("mat-balance-economics")),
        ("accept", "improved", _req("mat-balance-economics")),
        ("threshold", "minimum", "Clean recoverable materials segregated, stored safely and put to an "
         "identified use or passed to an authorised recycler; suspect materials quarantined; nothing "
         "counted as recovered until it is used."),
    ],
    "CM-MOBILITY": [
        ("swap", "mob-walking-routes", "infra-site-access-routes",
         "Paths people can walk or roll on the site in every season; public paths are external."),
        ("strip", "mob-journey-coordination"),
        ("accept", "baseline", _req("mob-journey-coordination")),
        ("threshold", "minimum", "Each essential journey (health care, food, work or school) and "
         "essential delivery made safely by at least one means available in every season."),
        ("cond", "mob-safe-handling-transfer", "someone with limited mobility travels", BI),
    ],
    "CM-PRESERVE": [
        ("strip", "store-storage-planning"),
        ("swap", "food-harvest-cleaning", "food-post-harvest-handling", None),
        ("swap", "store-cold-chain-monitoring", "ctrl-condition-monitoring", None),
        ("swap", "food-processing-milling-pressing", "food-grain-milling", None),
        ("cond", "food-grain-milling", "grain is milled locally", IMP),
        ("add", "food-oil-pressing", "oil seed is pressed locally", IMP, None),
        ("assume", _req("store-storage-planning")),
        ("threshold", "minimum", "Selected staple and perishable foods stored by a safe method suited to "
         "each commodity and eaten before they spoil; unsafe batches identified and discarded."),
    ],
    "CM-SANITATION": [
        ("strip", "san-sanitation-safety-planning"),
        ("swap", "san-operation-maintenance", "mnt-tasks-triggers",
         "Sanitation systems serviced, inspected and tested, with a known response to failures and "
         "spills and pathogen exposure controlled during servicing."),
        ("swap", "san-bathing-laundry", "san-bathing", "Bathing for personal hygiene; its greywater "
         "goes to S10."),
        ("strip", "mat-essential-chemicals"),
        ("node", "mat-organic-processing", True, "Manure and clean organic waste composted or "
         "digested where it arises."),
        # Disposal or any recovery route manages a stream at the baseline; the improved level needs
        # one recovery route (disposal is not recovery).
        ("replace_bare", "improved", "san-nutrient-recovery",
         {"any": ["san-nutrient-recovery", "mat-organic-processing", "san-urine-management"]}),
        ("any_add", "san-nutrient-recovery", "mat-organic-processing"),
        ("note", "san-nutrient-recovery", "An alternative to lawful disposal at the baseline; one "
         "recovery route is required at the improved level."),
        ("accept", "minimum", _req("san-sanitation-safety-planning")),
        # A known route is a plan; the minimum needs the waste contained or removed.
        ("add", "san-emptying-conveyance", "waste is emptied or piped off the premises", ("minimum",),
         None),
        ("label", "minimum", "hygienic toilet, handwashing, waste contained or removed"),
        ("external", "soap and disinfectant, bought where not made"),
        ("threshold", "minimum", "Accessible hygienic toilet and handwashing used by everyone; no "
         "uncontrolled exposure or discharge; collected waste contained and treated where it arises or removed "
         "by an authorised service."),
    ],
    "CM-SHARED": [
        ("strip", "shr-demand-eligibility"),
        ("strip", "shr-access-allocation"),
        ("swap", "shr-competence-check", "skl-competence-assessment", None),
        ("swap", "shr-availability-condition", "mnt-fault-response",
         "Faulty items quarantined at return and repaired or replaced; planned maintenance under "
         "CM-MAINTENANCE. Availability may also be met by a regional hire provider (external)."),
        ("swap", "shr-funding-renewal", "gov-finance-controls",
         "Fees, subscriptions or grants cover running costs and a replacement reserve."),
        ("add", "mnt-asset-register", None, ALL,
         "Every shared item registered with owner, keeper, location, condition and limits on use."),
        ("assume", _req("shr-demand-eligibility")),
        ("threshold", "minimum", "Shared items lent and returned under recorded custody, each with a "
         "named keeper; hazardous items used only by people shown competent."),
    ],
    "CM-SKILLS": [
        ("strip", "skl-task-skill-gaps"),
        ("strip", "skl-practice-environment"),
        ("strip", "skl-skill-records"),
        ("strip", "skl-knowledge-retention"),
        ("assume", _req("skl-task-skill-gaps")),
        ("accept", "improved", "No essential task depends on one person."),
        ("threshold", "minimum", "Each critical task can be done safely by at least one named person "
         "following a written procedure, or is referred to a named competent person; trainees know when "
         "to stop."),
    ],
    "CM-SOIL": [
        ("strip", "env-soil-weather-monitoring"),
        ("strip", "soil-rotation-planning"),
        ("strip", "soil-amendments"),
        ("strip", "soil-response-monitoring"),
        ("add", "soil-erosion-compaction", "erosion or compaction is visible on a growing area",
         ("minimum",), None),
        ("accept", "improved", "Repeat soil tests, yields and paired plots compared over several "
         "seasons show stable or improving indicators (formerly soil-response-monitoring)."),
        ("threshold", "minimum", "Each growing area in use tested and free of unmanaged contamination; "
         "unsafe inputs kept out; visible erosion stopped."),
        ("label", "minimum", "areas tested and safe, erosion stopped"),
    ],
    "CM-THERMAL": [
        ("swap", "shel-heat-storage-distribution", "heat-storage", None),
        ("cond", "heat-storage", "heat is produced at other times than it is used", IMP),
        ("add", "heat-distribution", "heat is produced in one place and used in others", BI, None),
        ("swap", "shel-indoor-climate-control", "ctrl-condition-monitoring",
         "Indoor temperature, humidity and CO2 logged through representative seasons; heating and "
         "ventilation maintained under CM-MAINTENANCE."),
    ],
    "CM-TIMBER": [
        ("strip", "timber-identification-sorting"),
        ("swap", "timber-stock-storage", "mat-collection-storage", None),
    ],
    "CM-WATER": [
        ("swap", "water-operation-maintenance", "mnt-tasks-triggers",
         "Water supply: tanks cleaned, pipework and pumps serviced and disinfected after repair, "
         "operation logged, and a failure response for the whole supply."),
        ("swap", "water-system-monitoring", "ctrl-condition-monitoring",
         "Required at the improved level: tank level, flow and pump status measured."),
        ("strip", "mat-essential-chemicals"),
        ("add", "water-disinfection", "the source is not shown free of faecal contamination by sanitary "
         "inspection and testing, or water is carried or stored before use", ALL,
         "Microbial hazards (bacteria and viruses); chlorine does not kill Cryptosporidium."),
        ("add", "water-filtration", "turbidity exceeds the limit of the disinfection used (5 NTU for "
         "chlorine, 30 NTU for solar disinfection), or the source is surface water or under its "
         "influence (protozoa)", ALL, "Turbidity and protozoa."),
        ("cond", "water-treatment-selection", "the source test finds a chemical or radiological "
         "contaminant (arsenic, fluoride, nitrate, manganese, uranium, radon, pesticides) above its "
         "guideline value that source protection does not control", ALL),
        ("external", "disinfectant of known strength, bought where not made"),
    ],
    "CM-WORKSHOP": [
        ("swap", "ws-workshop-handling-storage", "ws-work-holding", "Verify stability and intended loads."),
        ("add", "ws-digital-fabrication", "plastic parts, jigs or spares are made locally", IMP, None),
        ("add", "ws-electronics-repair", "electronic controls or assemblies are repaired or made "
         "locally", IMP, None),
        ("swap", "ws-casting-forging", "ws-casting", None),
        ("add", "ws-casting", "metal parts are cast locally", IMP, None),
        ("add", "ws-forging", "tools or parts are forged or heat-treated locally", IMP, None),
    ],
}

# Approval after the migration (policy section 7: one batch). Changed or new
# capabilities that are not safety-critical are approved by the batch;
# safety-critical ones need their independent check (graph review) unless the
# maintainer names another (API rule, migration 035).
