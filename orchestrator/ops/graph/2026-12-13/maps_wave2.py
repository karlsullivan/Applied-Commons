"""Second-wave capability maps (handover 2026-12-13, wave 2, sections 2-14).

All thresholds are AC proposed planning thresholds. Prerequisites are hard
only on the route they apply to (condition); evidence needs are recorded
as gaps, not edges."""
from maps_common import A, AC_PROPOSED, C, Map, R, V, Y
from maps_wave1 import NOT_RELEASE, PILOT

P = AC_PROPOSED
NOTE = ("AC proposed planning thresholds (wave 2 handover 2026-12-13), testable service "
        "conditions rather than universal quantities; actual targets come from local demand "
        "and sourced or measured evidence.")
PILOT2 = PILOT + (" The site is not assumed approved for public access, food sales, childcare, "
                  "commercial workshop activity or waste processing.")


def levels(minimum, baseline, improved):
    return {k: (cond, acc, P, [], "") for k, (cond, acc) in
            zip(("minimum", "baseline", "improved"), (minimum, baseline, improved))}


# ---------------------------------------------------------------------------
# CM-INFRA
# ---------------------------------------------------------------------------
inf = Map(
    "CM-INFRA", "site-infrastructure", "Shelter and thermal comfort", "physical",
    "Build and maintain affordable site infrastructure",
    "Safe, accessible, maintainable premises and site routes support the intended activities "
    "through seasonal conditions, without preventable damage, unreasonable maintenance or "
    "unnecessary capital expenditure.",
    levels(("Site hazards and access rights known; essential areas safely accessible and "
            "protected against obvious water ingress; dangerous areas isolated.",
            "Walkdown, condition register, access check, owner or qualified referral for "
            "unresolved hazards."),
           ("Selected premises and site routes support declared users, loads, weather and "
            "service duties; approved structures and utility interfaces in place where "
            "required.",
            "Compare surveyed or as-built condition with approved criteria; inspect drainage in "
            "relevant weather; demonstrate intended access and operation."),
           ("Repairable, adaptable infrastructure supports growing production without "
            "disproportionate cost or repeated closures.",
            "Seasonal inspection, tracked cost and downtime, documented maintenance and "
            "expansion decision.")),
    baseline_note=NOTE,
    primary="Shelter, access and productive premises",
    also_serves=["Water", "Energy", "Transport and logistics", "Food and nutrition",
                 "Continuity of essential services"],
    boundary=("Household, farm and shared-site facilities and connecting infrastructure, with "
              "regional professionals for specialist works. CM-THERMAL owns indoor thermal "
              "performance and the envelope; this map owns site access, drainage, structure "
              "and physical serviceability."),
    users="Site users, including people with limited mobility; contractors for specialist "
          "works.",
    geography=PILOT2,
    assumptions=["An inspected existing building is used before any new one is designed.",
                 "Foundations and utility extensions are conditional, not mandatory new builds."],
    metrics=["usable area by activity", "access availability by season", "closures",
             "water ingress events", "observed condition", "maintenance cost",
             "construction cost, labour and materials"],
    bootstrap=["Survey the existing barn, routes and services.",
               "Identify and isolate hazards.",
               "Restore access and repair obvious defects through safe routes.",
               "Verify drainage and building use; coordinate power and water.",
               "Expand only after observed demand."],
    external_dependencies=["surveyor and geotechnical investigation", "structural engineer",
                           "earthworks and drainage contractors", "aggregate"],
    bottlenecks=["no condition register of the site", "access rights and utility routes "
                 "unverified"],
    candidate_packs=["non-structural storage", "site layout checklist",
                     "access and condition survey", "removable signage",
                     "drainage inspection checklist"],
    validation_plan=["Condition register from a walkdown; drainage observed in wet weather; "
                     "seasonal access log."],
    safety_boundary=NOT_RELEASE + " Structural, excavation, electrical and significant drainage "
                    "works need competent site-specific design and approvals; no dimensions or "
                    "load capacities from an LLM assumption.",
    library=["COM05", "CAP21", "R10"],
    sources=["ilo-rural-roads-7-8"],
)
inf.node("INF01", "infra-site-assessment", C(
    "Assess land, assets, constraints and intended use",
    "A record of rights, utilities, watercourses, frost and groundwater, the condition of "
    "existing assets and the permitted and intended uses.",
    [R("Walkdown and existing plans", "manual"), R("Surveyor", "service"),
     R("Geotechnical investigation", "service")],
    gaps=["rights, permitted use and utility routes"]))
inf.node("INF02", "infra-layout-access-planning", C(
    "Plan layout and safe access",
    "A site plan separating people and vehicles, with emergency and accessible access.",
    [R("Manual site plan", "manual"), R("Professional design", "service"),
     R("Reuse of the existing layout", "restore")]))
inf.node("INF03", "infra-site-access-routes", C(
    "Provide serviceable paths and site access",
    "Paths and tracks usable through the seasons for the declared traffic, with drainage.",
    [R("Repair the existing track", "restore"), R("Gravel routes", "fabricate"),
     R("Shared contractor", "service"), R("Approved pavement", "service")],
    gaps=["traffic loads and seasonal condition"]))
inf.node("INF04", "infra-surface-water-drainage", C(
    "Manage surface water and erosion",
    "Surface water led away from buildings, routes and growing areas to a lawful discharge, "
    "without erosion or downstream harm.",
    [R("Maintain existing drainage", "restore"), R("Graded surfaces", "manual"),
     R("Approved ditches and drains", "service")],
    gaps=["lawful discharge, soil, groundwater and downstream effects"]))
inf.node("INF05", "shel-frost-safe-foundation", V(routes=[
    R("Reuse an inspected structure", "restore"),
    R("Approved prefabrication", "purchase"), R("Qualified contractor", "service")]),
    optional=True, note="Foundations and structural support; competent structural and ground "
    "assessment; no assumed loading.")
inf.node("INF06", "shel-structure-envelope", V(routes=[
    R("Existing barn retrofit", "restore"), R("Hired space", "hire"),
    R("Approved modular building", "purchase"), R("Contractor", "service")]),
    note="Sheltered and secure usable space.")
inf.node("INF07", "infra-zoning-fencing", C(
    "Delineate zones and protect assets",
    "Fencing, gates, signage, barriers and controlled storage that separate zones and "
    "protect people, animals and assets within lawful boundaries.",
    [R("Fencing and gates", "fabricate"), R("Signage and barriers", "purchase"),
     R("Controlled storage", "fabricate")]))
inf.node("INF08", "infra-utility-interfaces", C(
    "Coordinate utility and service interfaces",
    "Power, water and sanitation routed and connected by qualified installers, with "
    "approved conduits, as-built records and statutory inspection where applicable.",
    [R("Qualified electrical and water installers", "service"),
     R("External service connection", "service")],
    gaps=["as-built records of existing services"], sc=True))
inf.node("INF09", "infra-inspection-maintenance", C(
    "Inspect, maintain and adapt infrastructure",
    "Scheduled walkdowns, repairs and competent reassessment, with defects graded by severity "
    "and closed against criteria.",
    [R("Scheduled walkdown", "manual"), R("Repair service", "service"),
     R("Competent structural reassessment", "service")]))
inf.dep("INF02", "INF01")
inf.dep("INF03", "INF01")
inf.dep("INF03", "INF02")
inf.dep("INF04", "INF01")
inf.dep("INF04", "INF02")
inf.dep("INF04", "shel-moisture-exclusion", "benefits-from",
        note="H02 owns water ingress at the building; INF04 owns site drainage")
inf.dep("INF05", "INF01", cond="new or altered foundations")
inf.dep("INF06", "INF05", cond="new structure; an inspected existing structure satisfies")
inf.dep("INF07", "INF02")
inf.dep("INF08", "INF01")
inf.dep("INF08", "INF02")
inf.dep("INF08", "elec-site-distribution", "benefits-from")
inf.dep("INF08", "water-distribution", "benefits-from")
inf.dep("INF08", "san-sanitation-safety-planning", "benefits-from")
inf.dep("INF09", "INF01")
inf.dep("INF09", "mnt-asset-register", "benefits-from")
inf.dep("ws-safe-workspace", "INF06", "benefits-from",
        cond="workshop in a building; existing suitable premises may satisfy")
inf.dep("ws-safe-workspace", "INF03", "benefits-from")
inf.rule("minimum", "known hazards, safe access", A("INF01", "INF02", "INF03", "INF09"),
         "INF03 or verified existing access.")
inf.rule("baseline", "premises fit for declared duties",
         A("INF01", "INF02", "INF03", "INF04", "INF06", "INF07", "INF08", "INF09"),
         "INF05 where new foundations are needed; equivalent existing services satisfy nodes.")

# ---------------------------------------------------------------------------
# CM-SOIL
# ---------------------------------------------------------------------------
so = Map(
    "CM-SOIL", "productive-soils", "Environment and climate", "physical",
    "Maintain productive and fertile soils",
    "Soil remains capable of supporting intended crops and land uses over successive seasons "
    "without preventable degradation, unsafe contamination or unnecessary inputs.",
    levels(("Management zones and intended use recorded; representative soil assessment and "
            "obvious erosion or contamination risks identified; unsafe inputs excluded.",
            "Sampling plan, laboratory or qualified assessment, field observations and "
            "documented constraints."),
           ("A crop- and soil-specific management plan addresses fertility, cover, water, "
            "traffic and input balance; performance tracked through a growing season.",
            "Field records, input log, repeat comparable observations, crop yield and "
            "condition; qualified interpretation where necessary."),
           ("Multi-season evidence of stable or improving soil indicators and reduced avoidable "
            "external input or erosion losses.",
            "Repeat consistent sampling and records over suitable intervals; compare weather, "
            "crop and baseline differences.")),
    baseline_note=NOTE + " No generic pH or fertiliser target: interpretation ranges come from "
                  "regional agronomy.",
    primary="Food production and environmental stewardship",
    also_serves=["Food and nutrition", "Environmental stability and resource security"],
    boundary=("Managed garden, field and woodlot soils and inputs; contaminated land "
              "remediation only with competent oversight. Owns the shared soil resource, not "
              "crop-specific production instructions."),
    users="Growers on household and community plots.",
    geography=PILOT2 + " Forest soil is not assumed suitable for annual crops, nor clearing "
              "environmentally or legally appropriate.",
    assumptions=["Improvement needs repeat measurement, not a new tool or compost pile."],
    metrics=["area, yield and quality by crop", "soil test results", "pH and organic matter as "
             "appropriate", "soil cover", "compaction and infiltration indicators",
             "water and input use per area", "nutrient balance", "cost"],
    bootstrap=["Assess a small existing plot.", "Obtain tests and crop advice.",
               "Plan rotation, cover and inputs.", "Log outcomes; compare methods in small "
               "trials; extend what is proven."],
    external_dependencies=["accredited soil laboratory", "regional extension advice",
                           "tested compost and approved amendments"],
    bottlenecks=["no soil test of any plot"],
    candidate_packs=["sampling and plot log", "hand-tool garden preparation",
                     "compost handling for clean inputs", "erosion observation",
                     "irrigation monitoring"],
    validation_plan=["One season of plot records with a repeat sample."],
    safety_boundary=NOT_RELEASE + " No human-waste fertiliser or unverified nutrient doses.",
    library=["COM01", "COM07", "CAP09", "CAP30", "ENT20"],
    sources=["fao-vgssm", "fao-recarbonizing-soils"],
)
so.node("SOIL01", "soil-zone-assessment", C(
    "Characterise zones and constraints",
    "Management zones mapped with intended crops, prior land use, erosion, contamination and "
    "drainage.",
    [R("Field history and mapped observations", "manual"), R("Agronomist", "service")]))
so.node("SOIL02", "env-soil-weather-monitoring", V(routes=[
    R("Accredited laboratory", "service"), R("Extension service", "service"),
    R("Field indicators", "manual")]),
    note="Representative sampling; interpretation by crop and soil.")
so.node("SOIL03", "soil-rotation-planning", C(
    "Plan cultivation and rotation",
    "A seasonal crop plan with a diverse rotation and suitable cover crops, from regional "
    "guidance, climate, seed availability and pest history.",
    [R("Seasonal crop plan", "manual"), R("Regional extension guidance", "service")]))
so.node("SOIL04", "soil-cover-organic-matter", C(
    "Maintain organic inputs and soil cover",
    "Soil kept covered and supplied with organic matter: mulch, cover crops, tested compost "
    "and retained clean residues of known provenance.",
    [R("Mulch and cover crops", "practice"), R("Tested compost", "purchase"),
     R("Retained clean residues", "manual")],
    gaps=["input provenance and contamination"]))
so.node("SOIL05", "soil-nutrient-acidity", C(
    "Balance nutrients and acidity",
    "A crop-specific nutrient plan with approved amendments, based on tests and qualified "
    "advice.",
    [R("Nutrient plan from tests", "practice"), R("Qualified advice", "service")],
    gaps=["regulatory requirements for amendments"]))
so.node("SOIL06", "soil-water-management", C(
    "Manage soil water",
    "Soil moisture kept within the crop's needs by drainage maintenance, irrigation where "
    "needed, cover and crop choice.",
    [R("Drainage maintenance", "manual"), R("Irrigation", "purchase"),
     R("Soil cover and crop selection", "practice")],
    gaps=["site hydrology and irrigation water quality"]))
so.node("SOIL07", "soil-erosion-compaction", C(
    "Limit erosion and compaction",
    "Permanent cover, traffic patterns and low-disturbance methods that keep soil in place "
    "and open, with engineered measures only where needed.",
    [R("Permanent cover and traffic lanes", "practice"),
     R("Low-disturbance methods", "practice")]))
so.node("SOIL08", "soil-amendments", C(
    "Produce or obtain suitable amendments",
    "Amendments of known source and safety: purchased tested compost, managed clean organic "
    "residues, approved manure.",
    [R("Purchased tested compost", "purchase"), R("Managed clean residues", "practice"),
     R("Approved manure", "purchase")],
    risks=["contaminated or pathogenic inputs"],
    gaps=["source segregation and validated process"]), optional=True)
so.node("SOIL09", "soil-response-monitoring", C(
    "Monitor response and adjust",
    "Seasonal records, repeat sampling and paired trial plots where useful, read with "
    "weather and crop confounders in mind.",
    [R("Seasonal records", "manual"), R("Paired trial plots", "practice")]))
so.link("irrigation-control", note="Route for SOIL06 where controlled irrigation is justified.")
so.link("waste-solid-recovery", note="Clean organics for SOIL04 and SOIL08.")
so.dep("SOIL02", "SOIL01")
so.dep("SOIL03", "SOIL01")
so.dep("SOIL03", "SOIL02")
so.dep("SOIL04", "SOIL03")
so.dep("SOIL04", "waste-solid-recovery", "benefits-from")
so.dep("SOIL05", "SOIL02")
so.dep("SOIL05", "SOIL03")
so.dep("SOIL05", "san-nutrient-recovery", "benefits-from",
       cond="eligible, safe, approved nutrient inputs only")
so.dep("SOIL06", "SOIL01")
so.dep("SOIL06", "irrigation-control", "benefits-from")
so.dep("SOIL06", "INF04", "benefits-from")
so.dep("SOIL07", "SOIL01")
so.dep("SOIL07", "SOIL03")
so.dep("SOIL08", "SOIL05")
so.dep("SOIL08", "waste-solid-recovery", "benefits-from")
so.dep("SOIL08", "san-nutrient-recovery", "benefits-from",
       cond="eligible, safe, approved nutrient inputs only")
so.dep("SOIL09", "SOIL02")
so.rule("minimum", "zones known, soil assessed", A("SOIL01", "SOIL02"),
        "Plus screening that excludes unsafe inputs.")
so.rule("baseline", "managed through a season",
        A("SOIL01", "SOIL02", "SOIL03", "SOIL04", "SOIL05", "SOIL06", "SOIL07", "SOIL09"),
        "SOIL08 where amendments are chosen.")

# ---------------------------------------------------------------------------
# CM-MATERIALS
# ---------------------------------------------------------------------------
ma = Map(
    "CM-MATERIALS", "useful-materials-recovered", "Materials and circularity", "physical",
    "Recover useful materials from waste and surplus",
    "Useful goods and materials are kept in service, repaired or safely recovered when "
    "technically and economically appropriate; hazardous or unsuitable materials go to "
    "authorised services.",
    levels(("Known clean recoverable materials segregated, stored safely and assigned an "
            "intended use or lawful collection; suspect materials quarantined.",
            "Inventory and walkdown, destination records and rejected-stream checks."),
           ("Regular recovery and reuse routes supply verified fit-for-purpose materials or "
            "repaired items, with traceable residual disposal.",
            "Observe representative batches, quality checks, actual mass and cost balance."),
           ("Measured avoidance of purchases or waste and reliable outlets justify expanded "
            "recovery without transferring risks or costs to users.",
            "Multi-period net-value and mass-balance review, acceptance and rejection and "
            "safety records.")),
    baseline_note=NOTE + " The waste hierarchy is a decision framework, not a mandate to "
                  "process every stream.",
    primary="Affordable productive inputs and environmental protection",
    also_serves=["Environmental stability and resource security", "Fabrication and tools",
                 "Economic and livelihood security"],
    boundary=("Non-hazardous household, workshop and enterprise material streams and authorised "
              "transfer to regional processors. Wastewater, manure and sanitation recovery are "
              "CM-SANITATION; timber processing CM-TIMBER; fabrication CM-WORKSHOP."),
    users="Households, the shared workshop and local enterprises.",
    geography=PILOT2,
    assumptions=["Regional recycling can be the best route; local melting, shredding or "
                 "extrusion is not required."],
    metrics=["mass received, reused, sold, processed, rejected and residual", "yield",
             "time", "verified avoided purchase", "net value after labour and handling",
             "storage days", "incidents"],
    bootstrap=["Audit clean offcuts and reusable items.",
               "Segregate verified timber, metals and fasteners.",
               "Labelled stock and a reject process.",
               "Use material on appropriate non-critical jobs; measure substitution and "
               "residuals.",
               "Assess specialist processing only if demand, safety and economics support it."],
    external_dependencies=["authorised scrap, textile, plastic, appliance and e-waste "
                           "collectors", "specialist hazardous-waste removal"],
    bottlenecks=["no measured material flows"],
    candidate_packs=["labelled offcut rack", "material intake and inspection card",
                     "reusable-parts bins", "repair collection station"],
    validation_plan=["Mass and destination ledger for a representative period."],
    safety_boundary=NOT_RELEASE + " No DIY hazardous waste processing, battery opening, "
                    "unknown plastic heating, suspect insulation removal or uncertified "
                    "safety-critical parts.",
    library=["COM07", "CAP29", "CAP07", "ENT05", "ENT20", "DEP15"],
    sources=["epa-waste-hierarchy"],
)
ma.node("MAT01", "mat-source-demand", C(
    "Identify sources, ownership and demand",
    "Material sources with lawful ownership, volumes, intended use and collection terms.",
    [R("Workshop offcut audit", "manual"), R("Repair intake", "manual"),
     R("Supplier agreement", "service")]))
ma.node("MAT02", "waste-solid-recovery", V(routes=[
    R("Labelled containers and visual check", "manual"),
    R("Documented provenance", "manual"), R("Specialist assessment", "service")]),
    note="Screen and segregate; unknowns quarantined; visual identification is not proof of "
    "chemical safety.")
ma.node("MAT03", "mat-collection-storage", C(
    "Collect and store materials safely",
    "Recovered materials held safely against fire, instability, weather and pests, lawfully.",
    [R("Reuse bins and covered racks", "fabricate"), R("Regional drop-off", "service"),
     R("Hired collection", "hire")]))
ma.node("MAT04", "mat-item-recovery", C(
    "Recover serviceable items and components",
    "Items cleaned, inspected and reused as-is, or parts harvested by competent people, with "
    "functional and safety checks.",
    [R("Clean, inspect and reuse", "manual"), R("Parts harvest", "practice")]),
    optional=True)
ma.node("MAT05", "mat-stock-preparation", C(
    "Prepare suitable material stock",
    "Known materials cut, sorted, deburred and cleaned into stock to a specification for its "
    "intended use, with dust and fume controls.",
    [R("Workshop preparation", "practice"), R("Regional service", "service")]),
    optional=True)
ma.node("MAT06", "mat-fitness-verification", C(
    "Verify fitness for the intended application",
    "Recovered stock or items inspected and, where needed, tested or certified for the use "
    "intended, with traceability.",
    [R("Inspection", "manual"), R("Dimensional or material testing", "service"),
     R("Specialist certification", "service")],
    risks=["recovered material used beyond its verified duty"]))
ma.node("MAT07", "mat-regional-recycling", C(
    "Access appropriate regional recycling",
    "Material that is not reused goes to authorised scrap, textile, plastic, appliance or "
    "other collectors whose acceptance criteria are verified.",
    [R("Authorised collectors", "service")]), optional=True)
ma.node("MAT08", "mat-hazardous-streams", C(
    "Manage rejected and hazardous streams",
    "Asbestos, suspect coatings, batteries, chemicals, refrigerants and e-waste quarantined, "
    "assessed by specialists and removed by authorised services.",
    [R("Quarantine and authorised removal", "service")],
    risks=["exposure during handling"], sc=True))
ma.node("MAT09", "mat-balance-economics", C(
    "Track material balance and economics",
    "A batch ledger of mass in and out, cost and disposal, without double-counting avoided "
    "cost and sale revenue.",
    [R("Paper batch ledger and scales", "manual")]))
ma.link("ws-polymer-recycling", note="Specialist processing, only if demand, safety and "
        "economics support it.")
ma.link("mat-ceramics")
ma.link("mat-mineral-building-materials")
ma.dep("MAT02", "MAT01")
ma.dep("MAT03", "MAT02")
ma.dep("MAT04", "MAT02")
ma.dep("MAT04", "MAT03")
ma.dep("MAT04", "ws-mechanical-maintenance", "benefits-from")
ma.dep("MAT05", "MAT02")
ma.dep("MAT05", "MAT03")
ma.dep("MAT05", "ws-woodworking", "benefits-from")
ma.dep("MAT05", "ws-metal-cutting-forming", "benefits-from")
ma.dep("MAT06", "MAT04", "benefits-from")
ma.dep("MAT06", "MAT05", "benefits-from")
ma.dep("MAT06", "ws-materials-quality", "benefits-from")
ma.dep("MAT06", "timber-grading", "benefits-from")
ma.dep("MAT07", "MAT02")
ma.dep("MAT07", "MAT03")
ma.dep("MAT08", "MAT02")
ma.dep("MAT09", "MAT03", "benefits-from")
ma.dep("MAT01", "timber-residue-use", "feedback", note="residues are a material source")
ma.dep("MAT01", "ws-materials-quality", "feedback",
       note="workshop rejects and offcuts are a material source")
ma.rule("minimum", "segregated, safe, assigned", A("MAT01", "MAT02", "MAT03", "MAT08"),
        "MAT08 as needed; a lawful route identified.")
ma.rule("baseline", "regular recovery and reuse",
        A("MAT01", "MAT02", "MAT03", "MAT08", Y("MAT04", "MAT05", "MAT07"), "MAT06", "MAT09"),
        "MAT06 for reuse.")

# ---------------------------------------------------------------------------
# CM-CLOTHING
# ---------------------------------------------------------------------------
cl = Map(
    "CM-CLOTHING", "durable-clothing", "Clothing and bodily protection", "physical",
    "Obtain, maintain and repair durable clothing",
    "Users have suitable, well-fitting clothing and household textiles for climate and "
    "activities, with practical means of maintenance, repair and replacement.",
    levels(("Essential seasonal clothing and suitable footwear accessible, with safe washing "
            "and drying and basic repair access.",
            "Household-defined needs and condition inventory; demonstrate a representative "
            "repair."),
           ("Recurring common garment failures repaired or replaced affordably; simple garments "
            "and household textiles made or altered when worthwhile.",
            "Representative repair and alteration basket, fit and use checks, actual costs "
            "and time."),
           ("Shared textile capability delivers repeatable useful products with acceptable "
            "durability, predictable cost and reduced replacement demand.",
            "Repeat builds, wear and use feedback, cost comparison with durable purchased "
            "alternatives.")),
    baseline_note=NOTE + " No unsupported thermal or PPE ratings.",
    primary="Clothing, warmth, dignity and affordability",
    also_serves=["Shelter and thermal comfort", "Economic and livelihood security"],
    boundary=("Everyday garments, household textiles, non-protective footwear and access to "
              "approved protective clothing. Medical devices and regulated PPE manufacture "
              "are excluded."),
    users="Households; a tailor, cobbler or shared repair service.",
    geography=PILOT2,
    assumptions=["Every activity is compared with used quality garments, a local tailor or "
                 "cobbler and purchased essentials.",
                 "Improvement does not mean producing all fabrics locally."],
    metrics=["unmet seasonal clothing needs", "repairs completed and still serviceable",
             "cost per successful repair", "labour", "material waste",
             "wash and dry availability", "fit and user satisfaction"],
    bootstrap=["Mending kit.", "Assess common repairs.",
               "Service or acquire a used domestic sewing machine if demand warrants.",
               "Repairs and alterations; simple household goods for non-protective use.",
               "Evaluate a shared service."],
    external_dependencies=["fabric, thread and fasteners", "certified PPE suppliers",
                           "cobbler and tailor services"],
    bottlenecks=["no repair basket or seasonal needs recorded"],
    validation_plan=["Representative repair basket: time, cost and serviceability after use."],
    safety_boundary=NOT_RELEASE + " No DIY substitutes for certified PPE or repairs that "
                    "compromise certified footwear.",
    library=["COM08", "CAP24", "ENT10", "ENT18"],
)
cl.node("CLO01", "clo-needs-assessment", C(
    "Determine garment needs, size and use",
    "A household inventory of seasonal clothing needs, sizes, condition and activity "
    "requirements.",
    [R("Household inventory and fitting", "manual"), R("Repair assessment", "manual")]))
cl.node("CLO02", "clo-fabric-supply", C(
    "Obtain suitable fabrics and supplies",
    "Fabric, thread, fasteners and garments of known fibre and care, safely sourced.",
    [R("Purchased fabric or garments", "purchase"), R("Known clean reclaimed textile", "restore"),
     R("Shared supplies", "shared")]))
cl.node("CLO03", "san-bathing-laundry", note="Clean, dry and store clothing.")
cl.node("CLO04", "textile-clothing-production", V(
    name="Mend and alter textiles",
    description=("Mending and altering clothing and household textiles by hand or machine: "
                 "seams, patches and fastener replacement. Fibre and fabric production is "
                 "clo-knit-weave; protective clothing is bought (clo-protective-clothing)."),
    routes=[R("Hand sewing", "manual"), R("Sewing machine", "purchase"),
            R("Tailoring service", "service")]))
cl.node("CLO05", "clo-garment-assembly", C(
    "Measure, cut and assemble simple products",
    "Simple garments and household textiles made from patterns with fit and material checks.",
    [R("Patterns, cutting tools and a sewing machine", "practice"),
     R("Shared or contract sewing", "service")]), optional=True)
cl.node("CLO06", "clo-knit-weave", C(
    "Produce knitted or woven items where justified",
    "Knitted or woven items where measured labour, cost and durability justify them.",
    [R("Hand knitting", "manual"), R("Loom", "purchase"), R("Regional supplier", "purchase")]),
    optional=True)
cl.node("CLO07", "clo-footwear-care", C(
    "Maintain ordinary footwear",
    "Footwear cleaned, relaced and resoled or replaced; no repair that compromises certified "
    "footwear.",
    [R("Cleaning, laces and insoles", "manual"), R("Cobbler", "service"),
     R("Bought replacement", "purchase")]))
cl.node("CLO08", "clo-protective-clothing", C(
    "Obtain appropriate protective clothing",
    "Certified protective clothing selected from a hazard assessment, fitted and replaced per "
    "the manufacturer.",
    [R("Approved supplier", "purchase"), R("Employer provision", "other")],
    risks=["uncertified or worn PPE in hazardous work"], sc=True), optional=True)
cl.node("CLO09", "clo-textile-reuse", C(
    "Share, reuse and retire textiles responsibly",
    "Usable items exchanged or repaired; textile waste sent to authorised recycling.",
    [R("Clothing exchange", "shared"), R("Repair service", "service"),
     R("Authorised textile recycling", "service")]), optional=True)
cl.dep("CLO02", "CLO01")
cl.dep("CLO03", "water-distribution", "benefits-from")
cl.dep("CLO04", "CLO02")
cl.dep("CLO05", "CLO01")
cl.dep("CLO05", "CLO02")
cl.dep("CLO05", "CLO04")
cl.dep("CLO06", "CLO01")
cl.dep("CLO06", "CLO02")
cl.dep("CLO07", "CLO01")
cl.dep("CLO08", "CLO01")
cl.dep("CLO09", "CLO02", "benefits-from")
cl.dep("CLO09", "MAT07", "benefits-from")
cl.dep("CLO02", "MAT06", "benefits-from", note="verified reclaimed material")
cl.rule("minimum", "seasonal clothing kept wearable", A("CLO01", "CLO02", "CLO03", "CLO04",
                                                        "CLO07"),
        "CLO08 where an activity requires PPE.")
cl.rule("baseline", "repair, alter and make when worthwhile",
        A("CLO01", "CLO02", "CLO03", "CLO04", "CLO05", "CLO07", "CLO09"),
        "CLO05 and CLO09 where demand supports; CLO06 optional.")

# ---------------------------------------------------------------------------
# CM-MOBILITY (reuses farm-transport-and-traction)
# ---------------------------------------------------------------------------
mo = Map(
    "CM-MOBILITY", "farm-transport-and-traction", "Transport and logistics", "physical",
    "Move people and goods affordably and safely, year-round",
    "People and goods reach intended destinations at required times and conditions with "
    "affordable, accessible, lawful and dependable transport.",
    levels(("Essential journeys and delivery needs identified; at least one safe feasible route "
            "for each, or an explicit unresolved access gap and contingency.",
            "Trip and delivery diary, route and service verification; check user and load "
            "accessibility."),
           ("Routine trips and goods movements served within locally agreed cost, time and "
            "availability; maintenance and seasonal alternatives defined.",
            "Representative journeys in applicable conditions; costs, missed trips and payload "
            "and handling records."),
           ("Shared or active transport and consolidated logistics measurably reduce avoidable "
            "cost and dependence without excluding users.",
            "Compare comparable trip periods, total cost, service reliability, access and user "
            "feedback.")),
    baseline_note=NOTE + " The earlier machine-based thresholds (winter vehicle, loader) are "
                  "routes, not service levels.",
    improvements=["shared and active transport", "consolidated deliveries",
                  "machines the household can repair", "electric drive charged from the farm"],
    primary="Access to work, education, healthcare, markets and essential services",
    also_serves=["Mobility and independent living", "Economic and livelihood security",
                 "Continuity of essential services"],
    boundary=("Household and community trips, internal farm logistics and regional connections. "
              "INF03 owns physical site paths and roads; this map owns transport service and "
              "equipment access. Local vehicle manufacture is not assumed."),
    users="Household members of all abilities; deliveries to and from the farm.",
    geography=PILOT2,
    assumptions=["No need to own a motor vehicle if services meet the requirements."],
    metrics=["passenger trips", "load mass and volume", "distance", "door-to-door time",
             "cost per trip or delivery", "missed journeys", "seasonal uptime", "energy and fuel",
             "accessibility", "incidents"],
    bootstrap=["Map actual trips and farm loads.", "Maintain existing vehicles and bicycles.",
               "Internal cart and safe handling.", "Pool deliveries.",
               "Specialised shared equipment only after utilisation and service evidence."],
    external_dependencies=["public transport and freight services", "vehicle servicing",
                           "fuel and spares"],
    bottlenecks=["no trip and payload record"],
    candidate_packs=["internal-use non-road garden cart (rated and tested before use)",
                     "bicycle maintenance station", "delivery checklist", "load inventory"],
    validation_plan=["Trip and delivery diary over representative seasons."],
    safety_boundary=NOT_RELEASE + " Lifting systems, child transport, road trailers, braking "
                    "and structural vehicle repairs need competent design or approval; no "
                    "ratings inferred from generic designs.",
    library=["COM08", "CAP23", "MOD09", "ENT21"],
)
mo.node("MOB01", "mob-trip-load-needs", C(
    "Determine trip and payload requirements",
    "Trips and loads recorded: distances, frequency, season, user ability, load geometry and "
    "urgency.",
    [R("Travel and delivery diary", "manual"), R("User consultation", "manual")]))
mo.node("MOB02", "mob-walking-routes", C(
    "Access walkable and rollable routes",
    "Paths and connections that people can walk or roll in all seasons, including to "
    "regional services.",
    [R("Existing paths", "restore"), R("Accessible routes", "fabricate"),
     R("Regional service connections", "service")]), optional=True)
mo.node("MOB03", "trans-light-cargo", V(
    name="Cycling and light cargo transport",
    description=("Bicycles, shared cycles, approved e-bikes and human-powered or electric-assist "
                 "cargo cycles for short trips and moving loads on the property."),
    routes=[R("Bought or used bicycle", "purchase"), R("Shared cycle", "shared"),
            R("Approved e-bike", "purchase")]), optional=True)
mo.node("MOB04", "mob-onsite-handling", C(
    "Move materials within the site",
    "Loads moved around the site within rated capacities: handcart, wheelbarrow, pallet "
    "equipment or hired service.",
    [R("Handcart and wheelbarrow", "purchase"), R("Pallet handling equipment", "purchase"),
     R("Hired service", "hire")],
    risks=["handling injuries", "overloaded equipment"]), optional=True)
mo.node("MOB05", "mob-goods-transport", C(
    "Move goods beyond the site",
    "Goods delivered or collected lawfully: commercial delivery, shared vehicle, approved "
    "trailer or freight service, with load restraint.",
    [R("Commercial delivery", "service"), R("Shared vehicle", "shared"),
     R("Approved trailer", "purchase"), R("Freight service", "service")],
    risks=["unsecured loads", "uncertified road equipment"]), optional=True)
mo.node("MOB06", "mob-passenger-access", C(
    "Access longer-distance passenger transport",
    "Public transport, ride share, licensed services or a private or shared car for journeys "
    "beyond walking and cycling.",
    [R("Public transport", "service"), R("Ride share", "shared"),
     R("Private or shared car", "purchase")]), optional=True)
mo.node("MOB07", "mob-equipment-maintenance", C(
    "Maintain transport equipment",
    "Basic checks, approved spares and bicycle repair locally; brakes, steering and structure "
    "by qualified service.",
    [R("Basic checks and bicycle repair", "practice"), R("Qualified vehicle service", "service")],
    risks=["unqualified brake, steering or structural repair"], sc=True), optional=True)
mo.node("MOB08", "mob-journey-coordination", C(
    "Coordinate journeys and seasonal contingencies",
    "Journeys and deliveries pooled and fallbacks agreed by phone, noticeboard or existing "
    "booking tools.",
    [R("Phone and noticeboard", "manual"), R("Delivery pooling", "shared"),
     R("Existing booking tools", "service")]))
mo.node("MOB09", "mob-safe-handling-transfer", C(
    "Handle and transfer people and goods safely",
    "Ramps, rated aids, packing, restraint and trained assistance suited to the people and "
    "loads moved.",
    [R("Rated aids and ramps", "purchase"), R("Trained assistance", "practice")],
    risks=["falls during transfer", "unrated aids"], sc=True), optional=True)
mo.link("trans-road-vehicle", note="Route for MOB05 and MOB06; ownership not required.")
mo.link("farm-traction-earthmoving", note="Route for MOB04 and site works; shared or hired.")
mo.link("trans-snow-travel")
mo.link("trans-electric-drive-control")
mo.link("trans-asset-tracking")
mo.link("farm-shared-power-modules")
mo.dep("MOB02", "MOB01")
mo.dep("MOB02", "INF03", "benefits-from")
mo.dep("MOB03", "MOB01")
mo.dep("MOB04", "MOB01")
mo.dep("MOB04", "INF03", cond="carts and handling on site routes; existing suitable access "
       "may satisfy")
mo.dep("MOB04", "farm-traction-earthmoving", "benefits-from")
mo.dep("MOB05", "MOB01")
mo.dep("MOB05", "trans-road-vehicle", "benefits-from")
mo.dep("MOB06", "MOB01")
mo.dep("MOB06", "trans-road-vehicle", "benefits-from")
mo.dep("MOB07", "ws-mechanical-maintenance", "benefits-from")
mo.dep("MOB07", "mnt-restoration-records", "benefits-from")
mo.dep("MOB08", "MOB01")
mo.dep("MOB09", "MOB01")
mo.rule("minimum", "a safe route for each essential trip and load",
        A("MOB01", Y("MOB02", "MOB03", "MOB06"), Y("MOB04", "MOB05"), "MOB08"),
        "People by MOB02, MOB03 or MOB06; goods by MOB04 or MOB05, as needed.")
mo.rule("baseline", "routine trips served and maintained",
        A("MOB01", Y("MOB02", "MOB03", "MOB06"), Y("MOB04", "MOB05"), "MOB07", "MOB08"),
        "MOB09 where people or loads need assisted transfer.")

# ---------------------------------------------------------------------------
# CM-CONTINUITY
# ---------------------------------------------------------------------------
cn = Map(
    "CM-CONTINUITY", "essential-service-continuity", "Continuity of essential services",
    "service", "Maintain essential services during disruptions",
    "Critical services have known tolerable interruptions, safe fallback arrangements, "
    "responsible owners and tested restoration pathways proportionate to actual risks.",
    levels(("Critical services, users, emergency contacts and immediate safe fallbacks "
            "identified; unsafe operation stops when service is lost.",
            "Review scenarios and responsibilities; tabletop check of outage and referral "
            "procedures."),
           ("Selected credible disruption scenarios have documented resource requirements and "
            "functioning fallback and restoration routes.",
            "Safe planned exercises, inventories, contact confirmation, measured fallback "
            "duration and recovery records."),
           ("Repeat exercises and real events demonstrate improved resilience; common-cause "
            "failures and vulnerable users explicitly addressed.",
            "Compare recovery time and unmet service with locally agreed targets; independent "
            "post-event review.")),
    baseline_note=NOTE + " No arbitrary universal autonomy duration.",
    primary="Continuity of essential needs and livelihoods",
    also_serves=["Personal safety and protection", "Economic and livelihood security"],
    boundary=("Household and shared-site operational resilience, with public emergency "
              "services and regional suppliers as external interfaces. A cross-map assurance "
              "layer: existing service nodes are referenced, not duplicated. Resilience is not "
              "isolation from public systems."),
    users="Households, including vulnerable members; service owners on the shared site.",
    geography=PILOT2 + " Backup supply and actual loads are verified; the existing generator "
              "is not assumed able to run the whole site.",
    assumptions=["No simulated disruption may create an actual hazard."],
    metrics=["tolerated interruption and restoration target by service", "actual downtime",
             "verified autonomy at stated load", "inventory expiry", "fallback availability",
             "exercise success", "unresolved critical risks"],
    bootstrap=["List essential winter and production services.",
               "Identify grid, pump, heat, transport and communications dependencies.",
               "Verify fallback options; safe restoration contacts.",
               "Tabletop and safe functional exercises; improve the weakest service first."],
    external_dependencies=["public emergency services and warnings", "utility and supplier "
                           "response", "qualified repairers"],
    bottlenecks=["no service criticality list"],
    validation_plan=["Tabletop exercise, then one safe functional test of a fallback."],
    safety_boundary=NOT_RELEASE + " Protection is never bypassed for a fallback.",
    library=["COM04", "COM08", "DEP11", "DEP13"],
)
cn.node("CON01", "con-service-criticality", C(
    "Identify essential services and criticality",
    "Services listed with the people, assets and impacts that depend on them, by duration "
    "of interruption.",
    [R("Service inventory and user consultation", "manual")]))
cn.node("CON02", "con-disruption-scenarios", C(
    "Characterise credible disruptions",
    "Credible weather, utility, supply and access failures and their common dependencies.",
    [R("Local hazard history and service records", "manual"),
     R("Qualified risk review", "service")]))
cn.node("CON03", "con-recovery-priorities", C(
    "Define tolerable loss and recovery priorities",
    "Owner decisions on tolerable interruption, recovery order, safe shutdown and referral, "
    "with vulnerable users first.",
    [R("Service owner decisions", "manual"), R("Emergency authority guidance", "service")]))
cn.node("CON04", "con-fallback-supply", C(
    "Access safe fallback supply",
    "Fallback power, water, shelter or service of verified capacity for the services that "
    "need it.",
    [R("Backup power (E04)", "purchase"), R("Stored safe water", "manual"),
     R("Alternate shelter", "other"), R("Regional provider", "service")],
    gaps=["verified capacity at the stated load"]))
cn.node("CON05", "con-essential-inventories", C(
    "Maintain essential inventories",
    "Rotating stock, spares and supplier arrangements sized to demand and shelf life.",
    [R("Rotating stock", "manual"), R("Mutual aid", "shared"),
     R("Supplier contracts", "service")]))
cn.node("CON06", "con-warning-coordination", C(
    "Communicate, warn and coordinate",
    "Warnings received and people reached and coordinated through outages, with offline "
    "contacts and check-in arrangements.",
    [R("Existing communications (CM-COMMS)", "other"), R("Offline contact list", "manual"),
     R("Radio where lawful", "purchase")]))
cn.node("CON07", "con-safe-restoration", C(
    "Restore service safely",
    "Service restored by qualified repairs, spares, supplier response or temporary service, "
    "with safe isolation and competent release.",
    [R("Qualified repairs", "service"), R("Spare equipment", "purchase"),
     R("Temporary service", "hire")], sc=True))
cn.node("CON08", "con-exercises", C(
    "Exercise and learn",
    "Tabletop scenarios, safe controlled functional tests and incident reviews that find "
    "gaps.",
    [R("Tabletop exercise", "manual"), R("Safe functional test", "practice")]))
cn.dep("CON02", "CON01")
cn.dep("CON03", "CON01")
cn.dep("CON03", "CON02")
cn.dep("CON04", "CON03")
cn.dep("CON04", "elec-battery-storage", "benefits-from")
cn.dep("CON04", "safe-water-storage", "benefits-from")
cn.dep("CON05", "CON03")
cn.dep("CON05", "store-packaging-traceability", "benefits-from")
cn.dep("CON05", "store-cold-chain-monitoring", "benefits-from")
cn.dep("CON05", "MNT05", "benefits-from")
cn.dep("CON06", "CON03")
cn.dep("CON06", "comms-public-warning", "benefits-from")
cn.dep("CON06", "comms-offgrid-messaging", "benefits-from")
cn.dep("CON06", "comms-resilience-check", "benefits-from")
cn.dep("CON07", "CON03")
cn.dep("CON08", "CON03")
for k in ("CON04", "CON05", "CON06", "CON07"):
    cn.dep("CON08", k, "benefits-from")
cn.rule("minimum", "critical services known, safe stop", A("CON01", "CON02", "CON03", "CON06"),
        "Plus a documented safe stop or fallback.")
cn.rule("baseline", "tested fallbacks for credible scenarios",
        A("CON01", "CON02", "CON03", "CON04", "CON05", "CON06", "CON07", "CON08"),
        "CON04, CON05 and CON07 according to service risks.")

# ---------------------------------------------------------------------------
# CM-LIVELIHOOD
# ---------------------------------------------------------------------------
lv = Map(
    "CM-LIVELIHOOD", "sustainable-livelihoods", "Economic and livelihood security",
    "organisation", "Generate sustainable local livelihoods",
    "A real productive activity provides useful goods or services at sustainable cost and "
    "workload, with documented demand, lawful operation, realistic cash needs and a credible "
    "contribution to household or community livelihoods.",
    levels(("A specific customer or household need, a feasible production route and initial "
            "actual cost and demand evidence identified.",
            "Demand interviews or observed purchases; prototype or service quote and cost "
            "sheet; unresolved constraints visible."),
           ("A pilot produces acceptable outputs and actual sales or verified household savings, "
            "with positive contribution after variable costs or a documented subsidy or "
            "mission rationale.",
            "Reconcile delivered units, invoices and receipts, labour, waste, variable costs, "
            "overhead allocation and working capital; verify compliance."),
           ("Repeated trading or service periods demonstrate sustainable cashflow and labour "
            "economics, replacement funding and manageable risk, or a funded public-benefit "
            "service model.",
            "Review accounts, cash forecast, return and rework rates, owner labour, equipment "
            "condition and demand concentration.")),
    baseline_note=NOTE + " Measured results are kept apart from scenarios; positive "
                  "contribution is not profitability or cash sufficiency.",
    primary="Economic security and productive autonomy",
    also_serves=["Autonomy and productive capability", "Meaning and purposeful contribution"],
    boundary=("Household savings, small local enterprises, service businesses and shared "
              "production, including market access and cash needs. No business structure or "
              "investment advice. Exchange owns order fulfilment; governance owns entity and "
              "accountability."),
    users="Households and small producers.",
    geography=PILOT2,
    assumptions=["Reversible low-capex experiments rank ahead of high-fixed-cost lines when "
                 "other factors are comparable.",
                 "A subsidised service may be valuable without profit; its funding need is "
                 "explicit, never hidden as revenue."],
    metrics=["delivered units", "realised prices", "external sales",
             "avoided purchases at realistic substitute cost", "direct and indirect cost",
             "labour hours", "contribution", "operating surplus", "operating cash",
             "peak working capital", "utilisation", "customer retention", "grant dependency"],
    bootstrap=["Observed household or customer demand.",
               "Choose buy, hire, share, repair or make.",
               "Check capability and competence.", "Small reversible pilot.",
               "Measure quality, time and cost; repeat, revise or stop."],
    external_dependencies=["accounting and tax advice", "markets and working capital"],
    bottlenecks=["no measured production route yet"],
    validation_plan=["One pilot with a cost sheet and cash record, reviewed against agreed stop "
                     "criteria."],
    safety_boundary=NOT_RELEASE + " No opportunity is a recommendation to buy machinery or "
                    "evidence of revenue; private financial data stays out of public records.",
    value=("Definitions (currency, tax basis, period and units mandatory): revenue is external "
           "sales only; unit contribution is net price less attributable variable cost; "
           "household avoided cost is displaced purchases at comparable price less incremental "
           "cost, never counted twice; payback only from evidence, never when benefit is zero "
           "or negative."),
    library=["ENT01", "ENT03", "ENT04", "ENT06", "ENT07", "ENT09", "ENT10", "ENT19", "ENT22",
             "DEP14", "PROFILE01", "PROFILE02"],
)
lv.node("LIV01", "liv-demand-evidence", C(
    "Identify real needs and willingness to pay",
    "Evidence of a specific customer or beneficiary, the substitute they use, seasonality and "
    "credible demand.",
    [R("Household expenditure diary", "manual"), R("Interviews and orders", "manual"),
     R("Market observation", "manual")]))
lv.node("LIV02", "liv-proposition", C(
    "Select a feasible product or service",
    "A proposition linked to a capability route, its legal limits and quality requirement.",
    [R("Repair, making, growing, shared service, resale or contract work", "other")]))
lv.node("LIV03", "liv-capacity-costing", C(
    "Determine resources, capacity and labour",
    "Actual duty, labour, yield and constrained resources from time studies, pilot batches "
    "and quotes.",
    [R("Time studies and pilot batches", "practice"), R("BOM and service costing", "manual"),
     R("Supplier quotes", "service")]))
lv.node("LIV04", "liv-economics", C(
    "Calculate economics and break-even scenarios",
    "A cost and break-even model with realistic prices, overhead, owner labour, maintenance "
    "and uncertainty.",
    [R("Paper or spreadsheet model", "manual"), R("Accountant", "service")]))
lv.node("LIV05", "liv-compliant-production", C(
    "Establish compliant production and quality",
    "Production that meets applicable safety, rights, tax, food and product requirements, "
    "with quality gates.",
    [R("Pilot", "practice"), R("Approved existing process", "other"),
     R("Qualified service", "service")]))
lv.node("LIV06", "liv-market-delivery", C(
    "Reach customers and deliver value",
    "Customers reached and products or services delivered and accepted.",
    [R("Local orders and contracts", "manual"), R("Cooperative sales", "shared"),
     R("Market stall", "other"), R("Household substitution", "manual")]))
lv.node("LIV07", "liv-cash-management", C(
    "Manage cash and replacement obligations",
    "Separate records, a cash forecast and reserves covering seasonal gaps, liabilities and "
    "equipment replacement.",
    [R("Separate records or account", "manual"), R("Cash forecast and reserves", "manual"),
     R("Approved funding", "other")]))
lv.node("LIV08", "liv-review-decision", C(
    "Review results and decide to continue, stop or scale",
    "A period review of measured performance, downside and stop criteria.",
    [R("Period review and sensitivity analysis", "manual"),
     R("Independent advice", "service")]))
lv.dep("LIV02", "LIV01")
lv.dep("LIV03", "LIV02")
lv.dep("LIV04", "LIV03")
lv.dep("LIV05", "LIV02")
lv.dep("LIV05", "LIV03")
lv.dep("LIV06", "LIV01")
lv.dep("LIV06", "LIV05")
lv.dep("LIV06", "EXC01", "benefits-from")
lv.dep("LIV06", "EXC05", "benefits-from")
lv.dep("LIV07", "LIV04")
lv.dep("LIV07", "LIV06")
lv.dep("LIV07", "GOV05", cond="shared or organised enterprise")
lv.dep("LIV07", "CON03", "benefits-from", note="downtime and continuity exposure")
lv.dep("LIV03", "CON03", "benefits-from")
lv.dep("LIV08", "LIV05")
lv.dep("LIV08", "LIV06")
lv.dep("LIV08", "LIV07")
lv.dep("ws-machining", "LIV04", "feedback",
       note="machinery bought or restored only after demand and payback evidence")
lv.rule("minimum", "need, route and first cost evidence", A("LIV01", "LIV02", "LIV03", "LIV04"))
lv.rule("baseline", "a measured pilot", A("LIV01", "LIV02", "LIV03", "LIV04", "LIV05", "LIV06",
                                         "LIV07"), "Plus actual pilot results.")
lv.rule("improved", "sustained over repeated periods",
        A("LIV01", "LIV02", "LIV03", "LIV04", "LIV05", "LIV06", "LIV07", "LIV08"))

# ---------------------------------------------------------------------------
# CM-SHARED
# ---------------------------------------------------------------------------
sh = Map(
    "CM-SHARED", "shared-productive-assets", "Autonomy and productive capability", "service",
    "Provide equitable access to shared productive assets",
    "Eligible users can reliably obtain appropriate equipment or workshop access without every "
    "household owning it, while safety, accountability, availability and replacement funding "
    "are maintained.",
    levels(("Shared inventory, owner or custodian, eligible users, condition and safe access "
            "rules documented.",
            "Verify the inventory and trial a supervised booking and return; isolate unsuitable "
            "assets."),
           ("A recurring lending or shared-space service has predictable access, condition "
            "tracking, competency checks and transparent fees or funding.",
            "Observe representative loans or sessions, returns, incidents, actual costs and "
            "maintenance."),
           ("Measured utilisation and fulfilled demand justify the asset mix; fair allocation, "
            "service continuity and replacement funding demonstrated.",
            "Periodic access and financial review, wait times, downtime, user feedback and an "
            "asset replacement plan.")),
    baseline_note=NOTE + " Utilisation that promotes unsafe or unnecessary use is not "
                  "rewarded.",
    primary="Access to tools, equipment and productive services",
    also_serves=["Fabrication and tools", "Economic and livelihood security",
                 "Community and participation"],
    boundary=("Shared tools, spaces, machinery and regional access agreements. Technical "
              "maintenance is CM-MAINTENANCE; entity governance CM-GOVERNANCE; this map owns "
              "access, allocation and custody."),
    users="Eligible households and members; a regional rental provider may meet demand.",
    geography=PILOT2,
    assumptions=["Availability can be met by a regional rental provider; no mandatory local "
                 "fleet.", "No new booking platform until the simplest existing process is "
                 "inadequate.",
                 "Lending out a machine is not the same as providing a safe work environment."],
    metrics=["eligible demand", "completed loans and sessions", "fill rate", "wait time",
             "utilisation in available hours", "downtime", "damage and loss",
             "cost per fulfilled use", "access disparities", "reserve adequacy",
             "safety incidents"],
    bootstrap=["A small curated inventory of existing low-risk tools.", "Label and inspect.",
               "Agree borrowing and access rules; paper checkout log.",
               "Train and supervise; track actual demand and costs.",
               "Buy more only where repeated unmet demand and lifecycle cost justify it."],
    external_dependencies=["insurance and liability advice", "regional hire providers"],
    bottlenecks=["no inventory of existing shareable assets"],
    candidate_packs=["shared asset record", "lending agreement for local legal review",
                     "inspection and return checklist", "acquisition decision template"],
    validation_plan=["Checkout and return pilot with a small agreed group."],
    safety_boundary=NOT_RELEASE + " High-risk tools only for competent users on suitable "
                    "premises.",
    library=["ORG03", "ORG05", "ENT19", "COM03"],
)
sh.node("SHR01", "shr-demand-eligibility", C(
    "Determine demand and eligibility",
    "Who needs which asset, how often, and the access barriers and existing services.",
    [R("Member interviews and recorded requests", "manual"),
     R("Observed purchases and hire", "manual")]))
sh.node("SHR02", "shr-ownership-custody", C(
    "Establish asset ownership and custody",
    "Each shared asset has an owner and custodian, with permissions, insurance and liability "
    "settled.",
    [R("Individually owned loan", "other"), R("Cooperative pool", "shared"),
     R("Donated asset", "other"), R("Hired fleet", "hire")]))
sh.node("SHR03", "shr-asset-inventory", C(
    "Maintain a discoverable available inventory",
    "A register of asset IDs, condition, location and restrictions, linked to maintenance.",
    [R("Paper register or noticeboard", "manual"), R("Spreadsheet", "manual"),
     R("Existing tool-library software", "service")]))
sh.node("SHR04", "shr-access-allocation", C(
    "Allocate access and resolve booking conflicts",
    "Fair rules for booking, priority, emergencies and overdue items.",
    [R("Sign-out sheet", "manual"), R("Reservations", "manual"),
     R("Staffed sessions", "practice")]))
sh.node("SHR05", "shr-competence-check", C(
    "Verify competence and safe use",
    "No access without the competency the task needs: induction, supervision or qualified "
    "user checks.",
    [R("Induction and supervision", "practice"), R("External rental operator", "hire")],
    risks=["unsafe use by an untrained borrower"], sc=True))
sh.node("SHR06", "shr-checkout-return", C(
    "Manage checkout, transport and return",
    "Condition checked out and in, custody logged, safe transport and an incident route.",
    [R("Condition check and custody log", "manual"), R("Staffed handover", "practice")]))
sh.node("SHR07", "shr-availability-condition", C(
    "Maintain availability and condition",
    "Assets kept available through the maintenance plan, quarantine of defects, repair and "
    "replacement; no duplicated maintenance plan.",
    [R("Maintenance service plan (CM-MAINTENANCE)", "other"), R("Quarantine and repair", "practice")]),
    optional=True)
sh.node("SHR08", "shr-funding-renewal", C(
    "Fund operations and renew assets",
    "Transparent costing, affordable fees or funding, and replacement provision.",
    [R("Membership or fees", "manual"), R("Grants", "other"),
     R("Service partnership", "service")]), optional=True)
sh.node("SHR09", "shr-portfolio-review", C(
    "Review access and the asset portfolio",
    "Demand, utilisation, equity and total cost reviewed against buying, sharing or hiring.",
    [R("Demand and utilisation review", "manual"), R("User feedback", "manual")]),
    optional=True)
sh.dep("SHR02", "SHR01")
sh.dep("SHR02", "GOV02", cond="pooled or organised ownership")
sh.dep("SHR03", "SHR02")
sh.dep("SHR03", "MNT01", "benefits-from")
sh.dep("SHR04", "SHR01")
sh.dep("SHR04", "SHR03")
sh.dep("SHR05", "SHR03")
sh.dep("SHR05", "SKL06", cond="assets whose use needs verified competence")
sh.dep("SHR06", "SHR04")
sh.dep("SHR06", "SHR05")
sh.dep("SHR07", "SHR03")
sh.dep("SHR07", "SHR06")
sh.dep("SHR07", "ws-mechanical-maintenance", "benefits-from")
sh.dep("SHR07", "MNT07", "benefits-from", note="one shared work record per asset and job")
sh.dep("SHR07", "CON03", "benefits-from")
sh.dep("SHR08", "SHR02")
sh.dep("SHR08", "SHR07", "benefits-from")
sh.dep("SHR08", "GOV05", cond="shared money or fees")
sh.dep("SHR09", "SHR04")
sh.dep("SHR09", "SHR06")
sh.dep("SHR09", "SHR08", "benefits-from")
sh.dep("SHR09", "LIV01", "feedback", note="demand and economics inform investment")
sh.rule("minimum", "documented, supervised access",
        A("SHR01", "SHR02", "SHR03", "SHR04", "SHR05", "SHR06"),
        "Checkout and return may be informal at this level.")
sh.rule("baseline", "a recurring lending service",
        A("SHR01", "SHR02", "SHR03", "SHR04", "SHR05", "SHR06", "SHR07", "SHR08"))
sh.rule("improved", "a justified, funded asset mix",
        A("SHR01", "SHR02", "SHR03", "SHR04", "SHR05", "SHR06", "SHR07", "SHR08", "SHR09"))

# ---------------------------------------------------------------------------
# CM-SKILLS
# ---------------------------------------------------------------------------
sk = Map(
    "CM-SKILLS", "practical-skills-transfer", "Skills and know-how", "service",
    "Transfer practical skills and knowledge",
    "People can acquire and demonstrate the knowledge and practical competence required for "
    "defined local tasks, recognise their limits and obtain specialist help when required.",
    levels(("Critical tasks have accessible procedures, prerequisites, hazards and named "
            "sources of assistance; trainees know when to stop.",
            "Procedure walk-through, comprehension and safe referral demonstration."),
           ("Selected users independently demonstrate defined non-regulated tasks under "
            "suitable assessment, or hold required external credentials for regulated work.",
            "Observed practical task against a rubric, defect and safety checks and assessor "
            "sign-off."),
           ("Skills transfer is repeatable across learners and maintainers; competence and "
            "procedure versions stay current and succession gaps reduce.",
            "Independent reproduction, periodic reassessment, training outcomes and succession "
            "review.")),
    baseline_note=NOTE + " Attendance and page views are not competency metrics.",
    primary="Learning, productive competence and autonomy",
    also_serves=["Learning, competence and achievement", "Autonomy and productive capability"],
    boundary=("Task-specific practical training, access to authoritative instructions and "
              "supervised experience. Not an accreditation body: licensing, education and "
              "regulated competencies stay with recognised providers. AC's library supports "
              "training but is not proof of competence."),
    users="Learners, mentors and maintainers on the shared site.",
    geography=PILOT2,
    assumptions=["LLM-generated training material is not an authoritative procedure without "
                 "review.",
                 "Basic measurement, tool maintenance, safe handling, assembly and crop "
                 "husbandry come before software training."],
    metrics=["priority tasks with competent coverage", "successful demonstrations",
             "time to competence", "reassessment outcomes", "defects and incidents",
             "supervision demand", "procedure currency", "external referral availability"],
    bootstrap=["Choose actual workshop and garden tasks.",
               "Identify qualified mentors and external courses.",
               "Retrieve relevant short source sections.",
               "One supervised demonstration and pass criteria per task.",
               "Record individual scope and restrictions; train only to measured gaps."],
    external_dependencies=["recognised vocational providers", "manufacturer manuals",
                           "qualified mentors"],
    bottlenecks=["no task list or competency matrix"],
    validation_plan=["One practical rubric reviewed by a competent person and piloted."],
    safety_boundary=NOT_RELEASE + " Regulated work requires the external credential.",
    library=["COM08", "CAP27", "ENT22", "MOD10", "DEP13"],
)
sk.node("SKL01", "skl-task-skill-gaps", C(
    "Identify task-specific skills and gaps",
    "A competency matrix of actual tasks, their risks and qualification requirements.",
    [R("Task analysis and competency matrix", "manual"), R("Worker consultation", "manual")]))
sk.node("SKL02", "skl-learning-materials", C(
    "Obtain trustworthy learning materials",
    "Manuals, extension and historical texts with their limitations, and recognised courses, "
    "checked for edition, rights, applicability and current safety.",
    [R("Manufacturer manuals", "purchase"), R("Extension and historical texts", "other"),
     R("Recognised courses", "service")]))
sk.node("SKL03", "skl-performance-criteria", C(
    "Define observable performance criteria",
    "Demonstration rubrics, tolerances and checklists with clear fail and stop conditions.",
    [R("Demonstration rubric", "manual"), R("Formal standard where applicable", "other")]))
sk.node("SKL04", "skl-practice-environment", C(
    "Provide a safe learning and practice environment",
    "A supervised place and equipment to practise safely.",
    [R("Supervised workshop", "practice"), R("Training centre", "service"),
     R("Mock-up", "fabricate")]))
sk.node("SKL05", "skl-supervised-instruction", C(
    "Deliver supervised instruction",
    "Apprenticeship, demonstration, peer teaching or external training by competent, "
    "accessible trainers.",
    [R("Demonstration and peer teaching", "practice"), R("External training", "service")]))
sk.node("SKL06", "skl-competence-assessment", C(
    "Assess demonstrated competence",
    "Practical observation, work samples or a formal qualification against the criteria, "
    "with an independent check where warranted.",
    [R("Practical observation", "practice"), R("Formal qualification", "service")],
    risks=["competence assumed from attendance"]))
sk.node("SKL07", "skl-skill-records", C(
    "Maintain skill records and currency",
    "A competency register of scope, expiry and reassessment triggers, kept private.",
    [R("Paper competency register", "manual"), R("Certificates and refresher plan", "manual")]))
sk.node("SKL08", "skl-knowledge-retention", C(
    "Transfer and retain operational knowledge",
    "Versioned procedures, teach-back, mentoring and handover, reviewed after changes and "
    "incidents.",
    [R("Versioned procedures", "manual"), R("Teach-back and mentoring", "practice")]))
sk.link("comms-offline-knowledge", note="Offline copies of learning materials (SKL02).")
sk.dep("SKL02", "SKL01")
sk.dep("SKL02", "comms-offline-knowledge", "benefits-from")
sk.dep("SKL03", "SKL01")
sk.dep("SKL03", "SKL02")
sk.dep("SKL04", "SKL01")
sk.dep("SKL04", "SKL03")
sk.dep("SKL04", "ws-safe-workspace", cond="workshop tasks")
sk.dep("SKL05", "SKL02")
sk.dep("SKL05", "SKL03")
sk.dep("SKL05", "SKL04")
sk.dep("SKL06", "SKL03")
sk.dep("SKL06", "SKL05", "benefits-from", note="or validated prior learning")
sk.dep("SKL07", "SKL06")
sk.dep("SKL08", "SKL02")
sk.dep("SKL08", "SKL06")
sk.dep("SKL08", "SKL07", "benefits-from")
sk.dep("ws-machining", "SKL06", "benefits-from")
sk.rule("minimum", "procedures and safe referral", A("SKL01", "SKL02", "SKL03"))
sk.rule("baseline", "demonstrated competence",
        A("SKL01", "SKL02", "SKL03", "SKL04", "SKL05", "SKL06", "SKL07"),
        "Or the external credential route for regulated work.")
sk.rule("improved", "repeatable transfer and succession",
        A("SKL01", "SKL02", "SKL03", "SKL04", "SKL05", "SKL06", "SKL07", "SKL08"))

# ---------------------------------------------------------------------------
# CM-MAINTENANCE
# ---------------------------------------------------------------------------
mn = Map(
    "CM-MAINTENANCE", "asset-maintenance", "Fabrication and tools", "service",
    "Maintain productive assets and services",
    "Assets remain safe and serviceable for their intended duty, faults are identified and "
    "managed before avoidable harm or prolonged interruption, and replacement is planned from "
    "evidence.",
    levels(("Critical assets identified, responsible owner assigned, safe-use condition known "
            "and defects escalated; essential instructions accessible.",
            "Walkdown and register sample; demonstrate quarantine and fault referral."),
           ("Maintenance tasks, intervals or triggers, competence, spares and fault response "
            "defined and executed with records for selected critical assets.",
            "Sample completed work, compare with manufacturer or competent requirements, test "
            "safe restoration and record overdue work."),
           ("Failure and cost history drives justified maintenance and renewal decisions; "
            "critical service availability improves without excessive maintenance.",
            "Trend failures, downtime and cost against baseline and service targets; "
            "independent review of critical maintenance changes.")),
    baseline_note=NOTE + " No statistical reliability estimates forced from sparse data; no "
                  "fabricated MTBF.",
    primary="Availability, reliability and lifecycle value of productive assets",
    also_serves=["Continuity of essential services", "Autonomy and productive capability"],
    boundary=("Asset information, preventive and corrective maintenance and restoration "
              "coordination. Technical maintenance stays with the canonical nodes (W10, E08, "
              "H08, P10, S09); this map is their common operating system, not a catalogue of "
              "repair procedures."),
    users="Asset owners, custodians and maintainers.",
    geography=PILOT2,
    assumptions=["Statutory work is mandatory regardless of economic comparison.",
                 "No new CMMS before the simple register and work-order workflow is "
                 "demonstrated."],
    metrics=["critical asset register coverage", "overdue critical tasks",
             "verified availability", "failure count and downtime",
             "time to restore where the sample supports it", "maintenance hours and cost",
             "spares stockouts", "repeat faults", "defect backlog", "replacement exposure"],
    bootstrap=["Start with equipment already present.",
               "Identify critical utilities, tools and transport.",
               "Label serviceable status and isolate defects; obtain manufacturer documents.",
               "Schedule critical checks and spares; record every repair and release.",
               "Review recurring failures before buying replacements."],
    external_dependencies=["manufacturer documentation and spares", "statutory inspectors",
                           "specialist repairers"],
    bottlenecks=["no asset register"],
    validation_plan=["Defect-to-release records for representative assets over a season."],
    safety_boundary=NOT_RELEASE + " No release with an unresolved critical defect.",
    library=["COM03", "CAP01", "ENT06", "ENT16", "DEP01", "DEP05", "DEP07"],
)
mn.node("MNT01", "mnt-asset-register", C(
    "Identify assets and service context",
    "A register of each asset's owner, location, model or revision, duty, linked capability "
    "and instructions.",
    [R("Asset tags and paper register", "manual"), R("Existing asset tools", "service")]))
mn.node("MNT02", "mnt-criticality", C(
    "Prioritise asset criticality and failure consequences",
    "Assets ranked by service impact, safety, environment and fallback availability.",
    [R("Simple criticality matrix", "manual"), R("Competent FMEA where justified", "service")]))
mn.node("MNT03", "mnt-tasks-triggers", C(
    "Establish maintenance tasks and triggers",
    "Tasks and intervals or condition triggers from manufacturer schedules, statutory "
    "inspections or a competent plan; no arbitrary schedule.",
    [R("Manufacturer schedule", "other"), R("Statutory inspections", "service"),
     R("Condition-based plan", "practice")]))
mn.node("MNT04", "mnt-defect-inspection", C(
    "Inspect and identify defects",
    "Operator checks, condition monitoring and specialist inspection with acceptance and stop "
    "criteria.",
    [R("Operator checks", "manual"), R("Specialist inspection", "service")]))
mn.node("MNT05", "mnt-spares-services", C(
    "Access spares, consumables and specialist services",
    "Critical spares stocked or available by agreement, with specifications, lead time, "
    "shelf life and compatibility known.",
    [R("Stock critical parts", "purchase"), R("Supplier agreements", "service"),
     R("Regional sharing", "shared")]))
mn.node("MNT06", "mnt-fault-response", C(
    "Respond to faults and execute work safely",
    "Faults repaired by competent people with safe isolation, or referred.",
    [R("Competent local repair", "practice"), R("Approved contractor", "service")],
    risks=["work without isolation", "work outside recorded competence"], sc=True))
mn.node("MNT07", "mnt-restoration-records", C(
    "Verify restoration and keep work history",
    "A functional test or qualified release before reuse, and a work-order record per job.",
    [R("Functional test and work-order record", "manual"),
     R("Qualified inspection and release", "service")]))
mn.node("MNT08", "mnt-reliability-renewal", C(
    "Review reliability and renewal",
    "Failure and cost history reviewed to decide maintenance changes and replacement.",
    [R("Failure review and cost history", "manual"), R("Lifecycle comparison", "manual")]))
mn.link("ws-mechanical-maintenance", note="Canonical technical maintenance (W10).")
mn.link("elec-service-maintenance", note="Canonical technical maintenance (E08).")
mn.link("shel-indoor-climate-control", note="Canonical building maintenance (H08).")
mn.link("store-cold-chain-monitoring", note="Canonical storage monitoring (P10).")
mn.link("san-operation-maintenance", note="Canonical sanitation maintenance (S09).")
mn.dep("MNT02", "MNT01")
mn.dep("MNT03", "MNT01")
mn.dep("MNT03", "MNT02")
mn.dep("MNT04", "MNT03")
mn.dep("MNT05", "MNT02")
mn.dep("MNT05", "MNT03")
mn.dep("MNT06", "MNT04", "benefits-from", note="or a fault report")
mn.dep("MNT06", "MNT05", "benefits-from")
mn.dep("MNT06", "SKL06", cond="tasks that need verified competence")
mn.dep("MNT07", "MNT06")
mn.dep("MNT08", "MNT01")
mn.dep("MNT08", "MNT02")
mn.dep("MNT08", "MNT07")
mn.dep("W10", "MNT07", "benefits-from", note="common maintenance records")
mn.rule("minimum", "critical assets known, defects escalated", A("MNT01", "MNT02", "MNT06"),
        "Plus applicable instructions.")
mn.rule("baseline", "planned maintenance with records",
        A("MNT01", "MNT02", "MNT03", "MNT04", "MNT05", "MNT06", "MNT07"))
mn.rule("improved", "evidence-led renewal",
        A("MNT01", "MNT02", "MNT03", "MNT04", "MNT05", "MNT06", "MNT07", "MNT08"))

# ---------------------------------------------------------------------------
# CM-EXCHANGE
# ---------------------------------------------------------------------------
ex = Map(
    "CM-EXCHANGE", "local-exchange", "Finance and payments", "organisation",
    "Exchange locally produced goods and services",
    "Producers and customers can reliably find, agree, obtain and pay for suitable goods and "
    "services, with transparent prices, traceable fulfilment and fair resolution of problems.",
    levels(("Identified counterparties, goods or services, agreed terms and lawful "
            "settlement; records of delivery and payment.",
            "Trace one actual transaction from agreement to fulfilment, including the dispute "
            "and refund route."),
           ("Repeat orders and aggregated purchases fulfilled with predictable availability, "
            "quality, cost and traceability.",
            "Sample completed orders, reconcile stock and receipts, measure shortages and late "
            "deliveries."),
           ("Shared procurement or coordinated selling improves net value and access without "
            "undue administrative burden or market concentration.",
            "Compare delivered cost and service quality before and after; review actual "
            "margins, losses, time and participant outcomes.")),
    baseline_note=NOTE + " Internal transfers are tracked apart from external sales.",
    primary="Access to affordable goods and productive market participation",
    also_serves=["Economic and livelihood security", "Community and participation"],
    boundary=("Purchasing, orders, aggregation, fulfilment, payment and service recovery. "
              "Livelihood owns viability, governance owns authority, mobility owns transport. "
              "Ordinary money and established payment services are the default; barter and "
              "time exchange are optional, subject to applicable obligations."),
    users="Local producers and customers.",
    geography=PILOT2,
    assumptions=["No currency, token, ledger platform or marketplace software is needed to "
                 "demonstrate this capability.",
                 "Settlement may precede delivery for agreed prepayments: chronology is not a "
                 "hard dependency."],
    metrics=["demand fill rate", "on-time and complete delivery", "order errors",
             "net delivered cost", "handling time", "losses", "refund and dispute rate",
             "receivables and payables", "customer retention", "supplier concentration"],
    bootstrap=["Agree a small actual purchase or order.", "Obtain comparable quotes.",
               "Record terms and responsibilities.", "Deliver and reconcile.",
               "Evaluate one pooled purchase; expand only if delivered cost and access improve."],
    external_dependencies=["banks and established payment services", "carriers"],
    bottlenecks=["no recurring goods or local suppliers identified"],
    validation_plan=["Trace one transaction end to end, with consenting participants."],
    safety_boundary=NOT_RELEASE + " Personal information protected; no unsecured informal "
                    "credit or pooled funds without controls.",
    library=["DEP14", "MOD09", "ENT21", "ORG02"],
)
ex.node("EXC01", "exc-demand-aggregation", C(
    "Discover supply and aggregate demand",
    "Specifications, quantities, timing, counterparties and willingness to pay gathered.",
    [R("Noticeboard and direct contact", "manual"), R("Shopping group", "shared"),
     R("Existing marketplace", "service")]))
ex.node("EXC02", "exc-terms-offers", C(
    "Define terms and verify offers",
    "Quotes, price lists and agreements with availability, tax basis, quality, cancellation "
    "and return terms.",
    [R("Quotes and price lists", "manual"), R("Purchase agreements", "manual")]))
ex.node("EXC03", "exc-procurement-orders", C(
    "Coordinate procurement and orders",
    "Orders placed within authorised commitments, capacity and cash.",
    [R("Individual buying", "purchase"), R("Group purchase", "shared"),
     R("Cooperative purchasing", "shared")]))
ex.node("EXC04", "exc-preparation-tracing", C(
    "Prepare and trace goods and services",
    "Packing, labels, batch records and service acceptance checklists.",
    [R("Packing and labels", "manual"), R("Service acceptance checklist", "manual")]),
    optional=True)
ex.node("EXC05", "exc-delivery-collection", C(
    "Deliver or make available for collection",
    "Goods handed over by pickup, shared delivery, carrier or market, with temperature and "
    "handling where relevant.",
    [R("Pickup", "manual"), R("Shared deliveries", "shared"), R("Regional carriers", "service")]))
ex.node("EXC06", "exc-settlement", C(
    "Settle and reconcile transactions",
    "Payments by cash, bank transfer or established provider, invoiced and reconciled within "
    "accounting, tax, refund, security and privacy rules.",
    [R("Bank transfer and invoice", "service"), R("Established payment provider", "service"),
     R("Cash", "manual")]))
ex.node("EXC07", "exc-dispute-resolution", C(
    "Resolve non-conforming orders and disputes",
    "Returns, replacements, complaints and mediation under consumer rights.",
    [R("Return and replacement", "manual"), R("Complaint process", "manual"),
     R("Mediation or competent referral", "service")]))
ex.node("EXC08", "exc-performance-review", C(
    "Evaluate supply performance and participation",
    "Supplier and demand review of outcomes, costs and fairness.",
    [R("Supplier review and demand logs", "manual")]), optional=True)
ex.link("food-planning-distribution", note="Route for EXC01 for food.")
ex.dep("EXC02", "EXC01")
ex.dep("EXC03", "EXC02")
ex.dep("EXC03", "GOV04", cond="purchases committed on behalf of others")
ex.dep("EXC04", "EXC03")
ex.dep("EXC04", "store-packaging-traceability", cond="food")
ex.dep("EXC05", "EXC03")
ex.dep("EXC05", "MOB05", "benefits-from")
ex.dep("EXC06", "EXC02")
ex.dep("EXC06", "EXC03", "benefits-from", note="prepayment may come first")
ex.dep("EXC07", "EXC02")
ex.dep("EXC08", "EXC03")
for k in ("EXC04", "EXC05", "EXC06", "EXC07"):
    ex.dep("EXC08", k, "benefits-from")
ex.dep("MAT07", "EXC05", "benefits-from")
ex.dep("EXC01", "LIV06", "feedback", note="demand and cash feedback")
ex.rule("minimum", "one traceable transaction",
        A("EXC01", "EXC02", "EXC03", "EXC05", "EXC06", "EXC07"))
ex.rule("baseline", "repeat, traceable orders",
        A("EXC01", "EXC02", "EXC03", "EXC04", "EXC05", "EXC06", "EXC07"))
ex.rule("improved", "verified net benefit",
        A("EXC01", "EXC02", "EXC03", "EXC04", "EXC05", "EXC06", "EXC07", "EXC08"))

# ---------------------------------------------------------------------------
# CM-CARE (non-clinical; under Mobility and independent living)
# ---------------------------------------------------------------------------
ca = Map(
    "CM-CARE", "practical-care-support", "Mobility and independent living", "organisation",
    "Access practical household and care support",
    "People can access suitable practical support and professional services when needed, in a "
    "way that respects autonomy, privacy, safety and the needs of carers as well as recipients.",
    levels(("User-defined needs, consent, safe boundaries, contact and referral routes and "
            "critical access barriers identified; urgent or specialist needs referred.",
            "Review with consenting users; verify local service contacts and accessible routes "
            "without disclosing sensitive details."),
           ("Agreed routine practical support available with appropriate competence, "
            "safeguards, reliable scheduling and backup; unmet needs explicitly referred.",
            "Observe agreed service delivery, review anonymised missed visits and user "
            "feedback, verify qualified service interfaces."),
           ("Sustained user-defined participation and independence improve where possible; "
            "carers have manageable workload and respite, with safe continuity and funding.",
            "User-led review against agreed outcomes, access and workload records, independent "
            "safeguarding or service review as appropriate.")),
    baseline_note=NOTE + " Non-clinical: no inference of clinical outcomes from task counts.",
    primary="Dignity, inclusion, independent living and household support",
    also_serves=["Community and participation", "Communication and relationships"],
    boundary=("Non-clinical practical help, accessible premises, social connection, childcare "
              "and elder support access, and referral to competent services. It does not "
              "replace medical, nursing, therapy, safeguarding, emergency or licensed childcare "
              "services."),
    users="People who choose support, and their carers; designed with them and relevant "
          "professionals.",
    geography=PILOT2,
    assumptions=["Support is never imposed; dependency is not assumed.",
                 "Volunteer support is not a substitute for qualified personal care, diagnosis "
                 "or treatment."],
    metrics=["agreed tasks fulfilled", "missed support", "travel and access barriers",
             "referral availability", "user-defined participation and satisfaction",
             "carer workload", "continuity", "incident reporting"],
    bootstrap=["Identify service gaps with consenting users.",
               "Map existing public and private support first.",
               "Trial a narrowly defined practical service (shopping, meal delivery) only if "
               "needed and lawful.",
               "Verify accessibility and safe referral; expand after professional and "
               "safeguarding review."],
    external_dependencies=["public and private care providers", "safeguarding authority",
                           "licensed childcare"],
    bottlenecks=["activation needs a user-led identified gap and competent partners"],
    validation_plan=["Consent, referral and competent review before any pilot."],
    safety_boundary=NOT_RELEASE + " No childcare premises, hoists, medical devices, treatment "
                    "protocols or clinical training from generic AI outputs. Identifiable "
                    "health, child or care records never enter public records or the research "
                    "pipeline.",
    library=["COM08", "CAP28", "DEP12"],
    sources=["who-cbr-2010"],
)
ca.node("CARE01", "care-needs-preferences", C(
    "Identify user-defined support needs and preferences",
    "Needs and preferences set by the person, with consent, privacy, safeguarding and "
    "boundaries agreed.",
    [R("Consent-based discussion", "manual"), R("Service assessment", "service"),
     R("Professional referral", "service")]))
ca.node("CARE02", "care-accessible-facilities", C(
    "Access safe and accessible household facilities",
    "Facilities usable by the person, with critical modifications assessed and fitted by "
    "competent people.",
    [R("Suitable existing facilities", "other"),
     R("Professionally advised adaptations", "service"),
     R("Accessible service venues", "service")], sc=True), optional=True)
ca.node("CARE03", "care-household-help", C(
    "Provide ordinary household practical help",
    "Shopping, meal delivery, cleaning, companionship and errands within an agreed scope, "
    "with food and hygiene safety and consent.",
    [R("Volunteer or worker help within agreed scope", "practice")]), optional=True)
ca.node("CARE04", "care-childcare-access", C(
    "Access appropriate childcare and family support",
    "Family arrangements, recognised childcare and authorised providers, within local "
    "licensing and safeguarding.",
    [R("Recognised childcare", "service"), R("Parent support groups", "shared")],
    sc=True), optional=True)
ca.node("CARE05", "care-assistive-access", C(
    "Access elder and disability support and assistive services",
    "Recognised providers, professional home support and approved assistive products, with "
    "individual assessment and qualified fitting; no improvised critical aids.",
    [R("Recognised community providers", "service"),
     R("Approved assistive products", "purchase")], sc=True), optional=True)
ca.node("CARE06", "care-service-access-transport", C(
    "Coordinate service access and transport",
    "Confirmed contacts, accessible transport and appointments through appropriate "
    "channels, with confidentiality.",
    [R("Confirmed contacts and accessible transport", "manual")]), optional=True)
ca.node("CARE07", "care-safeguarding", C(
    "Protect users and manage concerns",
    "A safeguarding policy, reporting and referral channels and a competent responsible "
    "person, in place before organised support is delivered.",
    [R("Safeguarding policy and referral channels", "manual"),
     R("Competent responsible person", "practice")], sc=True))
ca.node("CARE08", "care-carer-support", C(
    "Support carers and continuity",
    "Relief through qualified providers, a backup roster, training and a realistic workload.",
    [R("Relief through qualified providers", "service"), R("Backup roster", "manual")]),
    optional=True)
ca.node("CARE09", "care-quality-review", C(
    "Review support quality and user outcomes",
    "Voluntary feedback, service review and professional reassessment under the person's "
    "control.",
    [R("Voluntary feedback", "manual"), R("Professional reassessment", "service")]),
    optional=True)
ca.dep("CARE02", "CARE01")
ca.dep("CARE02", "INF02", "benefits-from")
ca.dep("CARE03", "CARE01")
ca.dep("CARE03", "CARE07", cond="organised support")
ca.dep("CARE04", "CARE01")
ca.dep("CARE04", "CARE07")
ca.dep("CARE05", "CARE01")
ca.dep("CARE05", "CARE07")
ca.dep("CARE06", "CARE01")
ca.dep("CARE06", "MOB06", "benefits-from")
ca.dep("CARE07", "CARE01")
ca.dep("CARE07", "GOV06", cond="organised service")
ca.dep("CARE08", "CARE07")
for k in ("CARE03", "CARE04", "CARE05"):
    ca.dep("CARE08", k, "benefits-from")
ca.dep("CARE08", "CON03", "benefits-from")
ca.dep("CARE09", "CARE01")
ca.rule("minimum", "consented needs, safeguards, referral", A("CARE01", "CARE07"),
        "Plus verified referral routes and appropriate access.")
ca.rule("baseline", "agreed routine support", A("CARE01", "CARE07",
                                                Y("CARE03", "CARE04", "CARE05")),
        "According to actual need; CARE02, CARE06 and CARE08 as applicable.")
ca.rule("improved", "user-defined outcomes", A("CARE01", "CARE07",
                                               Y("CARE03", "CARE04", "CARE05"), "CARE09"))

# ---------------------------------------------------------------------------
# CM-GOVERNANCE
# ---------------------------------------------------------------------------
go = Map(
    "CM-GOVERNANCE", "shared-organisation-governance", "Community and participation",
    "organisation", "Establish and govern shared productive organisations",
    "Participants can establish and operate shared productive activities with clear rights, "
    "responsibilities, decision authority, financial transparency, accountability, dispute "
    "mechanisms and a credible continuity and exit plan.",
    levels(("Purpose, asset ownership, participants, authorised decision-makers, "
            "responsibilities, basic financial rules and exit terms agreed before shared "
            "commitments.",
            "Documented agreement reviewed by participants; verify owners, permissions and "
            "unresolved legal and insurance issues."),
           ("A suitable legal or operating structure, transparent decisions and accounts, "
            "controlled commitments, a complaint process and risk management are functioning.",
            "Sample decisions and transactions, reconcile records, verify legal and insurance "
            "obligations and members' access to information."),
           ("Repeated operating periods demonstrate fair participation, financial continuity, "
            "succession and effective oversight; rules evolve through agreed processes.",
            "Independent or member-authorised review, financial and service outcomes, "
            "resolution and succession tests.")),
    baseline_note=NOTE + " No universal legal entity recommendation.",
    primary="Fair, accountable and durable collective organisation",
    also_serves=["Autonomy and productive capability", "Economic and livelihood security"],
    boundary=("Ownership, membership, control, responsibilities, decisions, finances and "
              "dissolution of shared assets and services. Organisational infrastructure, not a "
              "prescription for a political or monetary system; a new organisation is not "
              "assumed necessary."),
    users="Participants in a real shared asset or service group.",
    geography=PILOT2 + " Entity requirements depend on jurisdiction and activity.",
    assumptions=["Where no pooled assets or commitments exist, proportionate simple agreements "
                 "may suffice after legal checks.",
                 "A cooperative is not required because AC promotes shared capability."],
    metrics=["decisions with documented authority", "financial reconciliation",
             "reserve and liability position", "conflicts disclosed", "complaints resolved",
             "member turnover", "overdue obligations", "succession coverage"],
    bootstrap=["Start with a real service or small group.", "Agree scope and ownership.",
               "Identify legal and insurance constraints.",
               "Define limited authority and records; test one low-risk shared activity.",
               "Review actual benefit and costs; formalise only as necessary."],
    external_dependencies=["legal and tax advice", "insurance", "bank account"],
    bottlenecks=["no shared asset group formed"],
    validation_plan=["Participant and legal review of a pilot charter before commitments."],
    safety_boundary=NOT_RELEASE + " Not legal advice; confidential member finances and personal "
                    "data stay private.",
    library=["ORG01", "ORG02", "ORG03", "ORG04", "ORG05"],
    sources=["ilo-start-coop", "ilo-coop-training", "ilo-my-coop"],
)
go.node("GOV01", "gov-purpose-scope", C(
    "Agree shared purpose and scope",
    "A charter or agreement of purpose, participants, benefits, exclusions and risks.",
    [R("Participant meeting and charter", "manual"), R("Existing entity mandate", "other")]))
go.node("GOV02", "gov-ownership-legal", C(
    "Establish ownership and a suitable legal arrangement",
    "Asset ownership and a lawful arrangement chosen with legal, tax, liability and insurance "
    "advice.",
    [R("Individual ownership with loans", "other"), R("Existing association", "other"),
     R("Cooperative or other lawful form", "service")]))
go.node("GOV03", "gov-membership-rights", C(
    "Define membership, rights and access",
    "Written rules on eligibility, rights, duties, withdrawal and privacy.",
    [R("Written rules", "manual")]))
go.node("GOV04", "gov-roles-authority", C(
    "Allocate roles and decision authority",
    "Delegations with limits, approvals, conflict handling and emergency authority.",
    [R("Named custodians", "manual"), R("Committee or board", "other")]))
go.node("GOV05", "gov-finance-controls", C(
    "Manage money and commitments transparently",
    "Budget, appropriate accounts, bookkeeping, controlled approvals, reconciliation and "
    "reserves.",
    [R("Bookkeeping and separate account", "manual"), R("Accountant", "service")]))
go.node("GOV06", "gov-risk-accountability", C(
    "Manage risk, obligations and accountability",
    "A risk register, insurance, competent review and a compliance calendar for the actual "
    "activity.",
    [R("Risk register and compliance calendar", "manual"), R("Insurance", "purchase")]))
go.node("GOV07", "gov-disputes-protection", C(
    "Resolve disagreements and protect participants",
    "A fair complaint process with recusal, mediation and lawful independent escalation, "
    "without retaliation.",
    [R("Complaint process", "manual"), R("Mediation", "service")]))
go.node("GOV08", "gov-review-reporting", C(
    "Review performance and report",
    "Member meetings, operating reviews, accounts and independent checks as required.",
    [R("Member meetings and accounts", "manual"), R("Independent check", "service")]),
    optional=True)
go.node("GOV09", "gov-succession-closure", C(
    "Plan succession, withdrawal and closure",
    "Role handover, asset disposition and transfer or dissolution rules respecting creditor "
    "and member rights.",
    [R("Handover and dissolution rules", "manual"), R("Legal review", "service")]),
    optional=True)
go.dep("GOV02", "GOV01")
go.dep("GOV03", "GOV01")
go.dep("GOV03", "GOV02")
go.dep("GOV04", "GOV02")
go.dep("GOV04", "GOV03")
go.dep("GOV05", "GOV02")
go.dep("GOV05", "GOV04")
go.dep("GOV06", "GOV02")
go.dep("GOV06", "GOV04")
go.dep("GOV07", "GOV03")
go.dep("GOV07", "GOV04")
go.dep("GOV08", "GOV04")
for k in ("GOV05", "GOV06", "GOV07"):
    go.dep("GOV08", k, "benefits-from")
go.dep("GOV09", "GOV02")
go.dep("GOV09", "GOV03")
go.dep("GOV09", "GOV05", "benefits-from")
go.rule("minimum", "agreed before shared commitments", A("GOV01", "GOV02", "GOV03", "GOV04"),
        "Plus basic GOV05, GOV06, GOV07 and GOV09 rules.")
go.rule("baseline", "functioning controls",
        A("GOV01", "GOV02", "GOV03", "GOV04", "GOV05", "GOV06", "GOV07", "GOV08"))
go.rule("improved", "continuity demonstrated",
        A("GOV01", "GOV02", "GOV03", "GOV04", "GOV05", "GOV06", "GOV07", "GOV08", "GOV09"))
