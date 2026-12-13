"""Bounded research tasks for the capability maps (handovers 2026-12-13).

First wave: one desk task per map is activated now (the gap that blocks the
map's first decision); field work is listed for a person; the rest wait
for the task they depend on or for activation. Second wave: all 52
candidate work packages are held (active false) by stage; a stage opens
when its trigger in STAGES happens, by re-posting its tasks with active
true."""
from maps_common import T

RECONCILED = ("A reconciliation deliverable for this question is in the map data of "
              "2026-12-13 (nodes, routes and cross-map edges); the reviewer closes the task if it "
              "is sufficient, or narrows it.")

STAGES = {
    1: "Workshop and utility implementation decisions and actual asset access decisions",
    2: "Cultivation plan, material-flow and movement needs known",
    3: "Critical service inventory and recurring textile demand",
    4: "First genuine production or shared-service candidate with actual participants",
    5: "A user-led identified care gap with safeguarding and competent partners",
}

# ---------------------------------------------------------------------------
# First wave
# ---------------------------------------------------------------------------
M = "CM-WORKSHOP"
T("WS-R1", "field-work", M, ["W03", "W05", "W06", "W10"], "Record a representative job basket",
  "Which real jobs (repairs, fixtures, products) will the household and farm need done in the "
  "next year, and what does each need (drawing, tolerance, material, tools, time)?",
  "Which workshop nodes and routes to equip first, and which jobs to refer out.",
  "Job basket table: job, frequency, acceptance criterion, nodes used, current route (buy, hire, "
  "make), unknowns.",
  "The basket covers the expected jobs of the next year; no tool purchase is inferred from it.",
  "Compare routes per node (WS-R3); derive competency needs (CM-SKILLS SKL-R1).",
  priority=2, active=True, stage=1)
T("WS-R2", "capability-gap", M, ["W01"], "Safe small-workshop arrangements from ILO guidance",
  "What do the ILO WISE manual and the ILO wood-workshop safety guide require or recommend for "
  "a small shared workshop's layout, circulation, dust and fume control, fire prevention, "
  "guarding and first aid?",
  "The W01 acceptance checklist for a workshop in an existing barn.",
  "Checklist with the source section for each item; items that need qualified review flagged.",
  "Every item sourced or marked not found, from the two ILO sources and national workplace "
  "rules only.",
  "Walk the workshop against the checklist (field).",
  priority=2, active=True, stage=1, sources=["ilo-wise-manual", "ilo-wood-workshop"])
T("WS-R3", "capability-gap", M, ["W02", "W04", "W05", "W07"],
  "Compare manual, used commodity and build routes for the job basket",
  "For each node the basket uses, how do manual tools, used commodity tools, hire or service "
  "and building compare on cost, duty, maintenance and safety?",
  "Which route to take per node.",
  "Comparison matrix per node with sourced prices and duty; unknown cells stated.",
  "Matrix complete for the basket, or blocked on named basket gaps.",
  "Maintainer selects routes; only then consider purchases.",
  depends=["WS-R1"], stage=1)
T("WS-R4", "capability-gap", M, ["W09", "W08"], "Regional machining and qualified welding services",
  "Which machining and qualified welding services operate regionally in Estonia, with what "
  "lead times, prices and job limits for the basket's parts?",
  "Whether W08 and W09 stay regional.",
  "Service list with contact route, capabilities, lead time and indicative price, sourced.",
  "Three or more services found, or the search exhausted for the region.",
  "Record in the W09 and W08 routes.", depends=["WS-R1"], stage=1)
T("WS-R5", "capability-gap", M, ["W03", "W07", "W10"], "Audit L'Atelier Paysan designs for basket jobs",
  "Which L'Atelier Paysan designs match jobs in the basket, under what licence, with what "
  "build and field evidence?",
  "Whether to reuse an existing open design instead of designing one.",
  "Design list: job matched, licence, revision, plans available, build evidence.",
  "All basket jobs checked against the library index.",
  "Candidate designs go to the maintainer; audits through the catalogue pipeline.",
  depends=["WS-R1"], stage=1, sources=["atelier-paysan-library"],
  reuses=["discovery:LEAD01"])
T("WS-R6", "capability-gap", M, ["W02", "W12"], "Measurement needs of the job basket",
  "Which measuring tools and reference standards does the basket need to verify its "
  "tolerances, and which can be checked by an outside service?",
  "The W02 tool set and any outsourced metrology.",
  "Tolerance table per job with the tool or service that verifies it.",
  "Every basket tolerance has a verification route or an open question.",
  "Buy only the tools the table names.", depends=["WS-R1"], stage=1, priority=4)

M = "CM-ELECTRIC"
T("EL-R1", "field-work", M, ["E01"], "Load inventory and a logged winter month",
  "What loads will the barn, well and workshop run, with what rating, starting current, duty, "
  "season and criticality, and what do they draw over a winter month?",
  "The basis for supply, distribution and backup decisions.",
  "Load table (load, rating, start current, duty, season, critical class) and logged kWh and "
  "peak demand.", "One winter month logged; no installation work done.",
  "EL-R3 lifecycle comparison; EL-R5 critical-load hierarchy.",
  priority=1, active=True, stage=1)
T("EL-R2", "capability-gap", M, ["E02", "E05", "E06"],
  "Connection capacity and the qualified-work boundary in Estonia",
  "How is a rural connection's capacity confirmed and upgraded with the Estonian distribution "
  "network operator (steps, documents, indicative cost structure), and which electrical work "
  "must a licensed designer and installer do under Estonian rules?",
  "The boundary between a grid upgrade, qualified site distribution and owner work.",
  "Process steps and responsible parties, sourced from operator and authority pages; list of "
  "qualified-only work.",
  "Process and boundary sourced, or marked not found; no cable sizes, earthing or protection "
  "values.", "Maintainer requests a capacity statement; licensed designer engaged if needed.",
  priority=2, active=True, stage=1, reviewer="maintainer, with a licensed electrician for the "
  "boundary")
T("EL-R3", "capability-gap", M, ["E02", "E03", "E04"],
  "Grid upgrade, on-site generation or shared tools for the measured profile",
  "For the measured load profile, how do a grid upgrade, on-site generation with storage and "
  "tool sharing or scheduling compare on lifecycle cost, reliability and dependency?",
  "Whether independent generation is justified at all.",
  "Lifecycle comparison with sourced prices, stated assumptions and sensitivity.",
  "Comparison made on measured data, or blocked on named gaps.",
  "Maintainer decision on supply route.", depends=["EL-R1", "EL-R2"], stage=1)
T("EL-R4", "capability-gap", M, ["E04"], "Battery backup in cold buildings",
  "What do manufacturers and standards summaries say about charging and storing backup "
  "batteries below 0 °C (limits, heated enclosures, ventilation, fire separation)?",
  "Whether a battery backup can sit in an unheated barn.",
  "Table by chemistry: charge and storage temperature limits, enclosure and separation "
  "requirements, with sources.", "Three chemistries covered from manufacturer documents.",
  "Feeds EL-R3.", stage=1, priority=4)
T("EL-R5", "field-work", M, ["E01", "E04"], "Agree the critical-load hierarchy",
  "Which loads must run in an outage (water, food storage, communications, heating "
  "auxiliaries), for how long, in what order?",
  "Backup duty and the outage plan.", "Ranked critical-load list with required duration.",
  "Household agrees the list.", "Size backup only for this list.",
  depends=["EL-R1"], stage=1)

M = "CM-THERMAL"
T("TH-R1", "capability-gap", M, ["H02", "H03", "H04"],
  "Moisture-safe retrofit of existing buildings in cold climates",
  "What do established northern-climate retrofit manuals recommend for insulating and "
  "airtightening existing timber and masonry buildings without moisture damage, and what "
  "ventilation must follow sealing?",
  "Which envelope measures to compare for the occupied building.",
  "Table of measures: assembly conditions, moisture risks, ventilation consequences, source "
  "sections; measures needing qualified review flagged.",
  "Five or fewer established sources reviewed; no U-values or thicknesses asserted for the "
  "site.", "Compare against the condition survey (TH-R2).",
  priority=2, active=True, stage=2, sources=["who-housing-health-2018", "cmhc-hrv-north"])
T("TH-R2", "field-work", M, ["H01", "H08"], "Condition survey and a logged cold month",
  "Where does water get in, where is it damp, how is the building ventilated and heated, and "
  "what temperatures and humidity do the occupied rooms reach in a cold month?",
  "The thermal baseline and the first repairs.",
  "Condition notes with photos kept privately; temperature and RH logs.",
  "One cold month logged; no opening-up of structure.",
  "Fix water ingress first; then TH-R3.", priority=2, active=True, stage=2)
T("TH-R3", "capability-gap", M, ["H01", "H05"], "Heat-loss estimate and heat-source comparison",
  "What is a defensible heat-loss estimate for the surveyed building, and how do heat pump, "
  "wood and other approved sources compare on lifecycle cost and dependency?",
  "Heat-source selection.", "Method, inputs and result with uncertainty; cost comparison.",
  "Estimate made from survey data, or blocked on named gaps.",
  "Qualified installer quotes for the preferred route.", depends=["TH-R2"], stage=2)
T("TH-R4", "capability-gap", M, ["H04"], "Ventilation choices in cold climates",
  "How do natural, extract and balanced ventilation with heat recovery compare in cold "
  "climates, including frost protection of heat exchangers and moisture control?",
  "H04 route.", "Comparison table with sources.", "Established guidance only.",
  "Feeds TH-R3.", stage=2, priority=4, sources=["cmhc-hrv-north"])

M = "CM-PRESERVE"
T("PR-R1", "capability-gap", M, ["P03", "P04", "P05"], "Commodity storage matrix",
  "For the crops likely grown, what storage temperature, humidity, ventilation and storage "
  "period do extension sources give, and which crops must not be stored together?",
  "Which storage routes the food basket needs.",
  "Matrix with a source for every cell; incompatible pairs listed; cells without a source "
  "left unknown.",
  "Matrix covers the candidate crop list from UMaine #4135 and at most three further extension "
  "sources.", "Compare with the seasonal inventory (PR-R2).",
  priority=2, active=True, stage=2, sources=["umaine-4135-storage"])
T("PR-R2", "field-work", M, ["P01"], "Seasonal inventory and food basket",
  "What does the household eat, how much and when, and what is grown or bought?",
  "The storage plan and its volumes.", "Food basket by month with source (grown or bought).",
  "A year sketched from records; private details kept private.", "P01 plan; PR-R1 matrix.",
  priority=2, active=True, stage=2)
T("PR-R3", "capability-gap", M, ["P04"], "Measured passive storage in Nordic and Baltic climates",
  "What published measurements exist of root cellar and cool-room performance in Nordic or "
  "Baltic climates?", "Whether a passive store is worth building.",
  "Studies with location, design, measured conditions and losses.",
  "Published measurements only; none found is a valid result.", "Feeds the P04 decision.",
  stage=2, priority=4)
T("PR-R4", "capability-gap", M, ["P05", "P06"], "Drying or freezing: lifecycle cost",
  "Per commodity, how do drying and freezing compare on energy, equipment, labour and quality?",
  "Drying versus freezing per commodity.", "Comparison table with sources.",
  "Commodities from the basket only.", "Feeds P05 and P06 route choice.",
  stage=2, reuses=["discovery:LEAD02", "enterprise-evidence:ENT03"])
T("PR-R5", "capability-gap", M, ["P07", "P08"], "Tested procedures for the food basket",
  "Which tested fermentation and canning procedures (NCHFP and USDA) cover the basket's foods, "
  "and how is a pressure canner's gauge checked?",
  "Which preservation methods are allowed for which food.",
  "Food-to-procedure table with source sections; foods with no tested procedure listed.",
  "Tested sources only; no procedure adapted.", "Household follows only listed procedures.",
  stage=2, sources=["nchfp-preservation", "usda-home-canning-2015"])
T("PR-R6", "capability-gap", M, ["P09"], "Food sale requirements in Estonia",
  "What registration, hygiene, labelling and food-contact requirements apply to selling "
  "preserved or stored produce in Estonia?",
  "Whether any sale route is lawful before it is planned.",
  "Requirement list with authority sources.", "Official sources only.",
  "Only if a sale is proposed.", stage=4, priority=5)

M = "CM-TIMBER"
T("TI-R1", "capability-gap", M, ["T05", "T06"], "Air drying of lumber: the practical chapters",
  "What does the USDA Forest Products Laboratory's Air drying of lumber say about yard layout, "
  "stacking, stickers, covers, drying-time factors and moisture measurement, and what limits "
  "its use for Baltic species and climate?",
  "The drying procedure for the first tracked batch.",
  "Procedure points with page references; applicability limits; site inputs needed.",
  "The relevant chapters extracted; no drying times asserted for unidentified species.",
  "Tracked drying batch (TI-R4).", priority=2, active=True, stage=3,
  sources=["usda-fpl-air-drying"])
T("TI-R2", "field-work", M, ["T01", "T03"], "Timber resource inventory",
  "What timber is available (species, sizes, quantity, condition) and under what rights?",
  "Bought timber or a local source.", "Inventory table; rights noted; species uncertain marked.",
  "Woodland walked once; no felling.", "TI-R3 milling comparison if volume warrants.",
  priority=3, active=True, stage=3)
T("TI-R3", "capability-gap", M, ["T04"], "Milling routes compared",
  "How do a regional sawmill, a mobile milling service and owning a small sawmill compare on "
  "cost, yield, safety and access for the inventoried volume?",
  "T04 route.", "Comparison with sourced prices and yields.",
  "Regional services and three or fewer equipment options.", "Maintainer decision.",
  depends=["TI-R2"], stage=3, reuses=["discovery:LEAD06", "enterprise-evidence:ENT07"])
T("TI-R4", "field-work", M, ["T05", "T06"], "One tracked drying batch",
  "How does one stack dry on the draft rack: moisture readings over time, defects, losses?",
  "Whether the draft drying rack and procedure work.",
  "Batch record: species, sizes, moisture over time, defects.",
  "Batch reaches target moisture for its use or is stopped with a reason.",
  "Revise the drying rack pack from the record.", depends=["TI-R1", "TI-R2"], stage=3)
T("TI-R5", "capability-gap", M, ["T06"], "Structural grading route",
  "Who can visually strength-grade timber in Estonia and under which standard, if structural "
  "use is ever proposed?",
  "Whether structural use is possible at all.", "Route and standard name, sourced.",
  "Boundary only; no grade assigned.", "Only if structural use is proposed.",
  stage=3, priority=5)

M = "CM-SANITATION"
T("SA-R1", "capability-gap", M, ["S01", "S06", "S07"],
  "Sanitation safety planning and the Estonian approval route",
  "Which WHO sanitation safety planning steps apply to one household or small site, and what "
  "approvals and requirements apply in Estonia to holding tanks, septic systems and dry "
  "toilets?",
  "Which sanitation pathways are lawful options for the site.",
  "SSP step checklist; approval route and permitted options with authority sources.",
  "Approval route sourced or marked not found; no dimensions or setbacks derived.",
  "Field assessment (SA-R2) against the permitted options.",
  priority=2, active=True, stage=3, sources=["who-ssp-2022", "who-gsh-2018"],
  reviewer="maintainer; independent review before any design")
T("SA-R2", "field-work", M, ["S01"], "Site sanitation assessment",
  "What sanitation exists, who uses it, which streams arise, and what do records show of "
  "groundwater and the well's position?",
  "The SSP inputs.", "Assessment notes from records and observation; no excavation.",
  "All streams listed; groundwater evidence from records only.", "Choose the pathway.",
  priority=2, active=True, stage=3)
T("SA-R3", "capability-gap", M, ["S02", "S04", "S05", "S06"], "Cold-climate sanitation options",
  "How do approved sewer, removal service and on-site options compare in a cold climate "
  "(frost, servicing access, cost)?", "Pathway choice.", "Comparison table with sources.",
  "Permitted options from SA-R1 only.", "Maintainer decision with independent review.",
  depends=["SA-R1"], stage=3, reuses=["discovery:LEAD04"])
T("SA-R4", "capability-gap", M, ["S08"], "Lawful nutrient recovery",
  "What evidence and rules govern composting clean organics, using manure, and recovering "
  "human-derived nutrients in Estonia?",
  "Whether any recovery route is lawful.", "Rule and evidence summary with sources.",
  "Official and peer-reviewed sources only.", "Independent review before any trial.",
  stage=3, priority=4, reviewer="independent review")

M = "CM-FOOD"
T("FD-R1", "capability-gap", M, ["FD04", "FD05", "FD08"],
  "Field and garden practice from established manuals",
  "What do established gardening and smallholding manuals (extension bulletins, USDA "
  "bulletins, Practical Action) give for a cold-temperate climate: crop calendar, soil "
  "preparation, sowing and transplanting, rotation, pest and weed management, and the tool "
  "routes (hand, shared tractor, implement)?",
  "Which practices and tool routes to adopt for a first small plot.",
  "Crop calendar table and practice list with sources; tool routes compared.",
  "Calendar for the candidate crop list; no yields asserted.",
  "Plot season (FD-R2).", priority=2, active=True, stage=2,
  reuses=["discovery:LEAD01"])
T("FD-R2", "field-work", M, ["FD01", "FD06"], "One season of plot records",
  "What did a small plot yield, lose and cost in labour and inputs over a season?",
  "Whether to extend the practice.", "Plot record: area, crops, yield, losses, labour, inputs.",
  "One season.", "Extend what worked.", depends=["FD-R1"], stage=2)
T("FD-R3", "capability-gap", M, ["FD11"], "Poultry welfare and feed requirements",
  "What feed, water, space and welfare requirements apply to a small laying flock in Estonia?",
  "Whether the draft chicken house and husbandry plan meet them.",
  "Requirement list with sources.", "Official welfare codes and extension guidance.",
  "Check the draft chicken house pack against it.", stage=2, priority=3,
  reuses=["enterprise-evidence:ENT01"])

M = "CM-WATER"
T("WA-R1", "capability-gap", M, ["WA02", "WA06", "WA07"],
  "Private well testing and treatment classes",
  "Which microbial and chemical parameters must a private well test cover in Estonia, where "
  "are accredited laboratories, and which treatment classes address each hazard (WHO GDWQ)?",
  "What to test for and which treatment classes are candidates.",
  "Parameter list with reasons; laboratory list; hazard-to-treatment table with sources.",
  "Official, laboratory and WHO sources only; no doses.",
  "Sanitary inspection and source test (WA-R2).", priority=2, active=True, stage=1,
  sources=["who-gdwq-4"], reviewer="maintainer; independent review of treatment choice")
T("WA-R2", "field-work", M, ["WA02", "WA06"], "Sanitary inspection and source test",
  "What does a sanitary inspection of the well find, and what do accredited tests show?",
  "Treatment selection (WA07).", "Inspection notes and laboratory results.",
  "Results received.", "Select treatment.", depends=["WA-R1"], stage=1)

M = "CM-COMMS"
T("CO-R1", "field-work", M, ["CO07"], "Communications outage test",
  "Do warnings, messaging and offline references keep working on backup energy, and is "
  "emergency access verified by a safe non-emergency method?",
  "Backup energy for communications.", "Test record: device, autonomy, result.",
  "One planned test; emergency services never called to test.", "Fix the weakest device.",
  stage=3)

# ---------------------------------------------------------------------------
# Second wave: 52 candidate work packages, all held until their stage opens
# ---------------------------------------------------------------------------


def W2(key, kind, mp, nodes, title, question, decision, deliverable, stop, next_action,
       stage, **kw):
    kw.setdefault("priority", 4 if stage >= 5 else 3)
    T(key, kind, mp, nodes, title, question, decision, deliverable, stop, next_action,
      stage=stage, **kw)


M = "CM-INFRA"
W2("INF-R1", "capability-gap", M, ["INF01"], "Crosswalk of reusable first-wave nodes and packs",
   "Which first-wave nodes and existing packs already cover infrastructure needs, and which "
   "capabilities are missing?", "Which INF nodes need new work.",
   "Crosswalk and missing-capability list.", "Every INF node checked.", RECONCILED, 1)
W2("INF-R2", "capability-gap", M, ["INF03"], "Access route alternatives",
   "For a declared seasonal and load envelope, how do maintaining the existing route, gravel "
   "repair and a contractor compare?", "INF03 route.", "Decision matrix.",
   "Matrix made, or stopped on missing site evidence.", "Maintainer decision.", 1,
   depends=["INF-R1", "INF-R4"], sources=["ilo-rural-roads-7-8"])
W2("INF-R3", "capability-gap", M, ["INF04"], "Rural drainage and access guidance",
   "What do ILO Building Rural Roads chapters 7-8 and local approval requirements say about "
   "drainage and access maintenance?", "INF04 practice and approvals.",
   "Applicable clauses and unresolved jurisdiction questions, not a transcription.",
   "Chapters 7-8 and local official sources only.", "Feeds INF-R2.", 1,
   sources=["ilo-rural-roads-7-8"])
W2("INF-R4", "field-work", M, ["INF01", "INF09"], "Inspection and cost log",
   "What is the condition of the barn, routes and services through the seasons, and what do "
   "repairs cost?", "Repair priorities.", "Inspection and cost log.",
   "Closed only with actual field observations.", "Feeds INF-R2.", 1)

M = "CM-SOIL"
W2("SOIL-R1", "capability-gap", M, ["SOIL03"], "Overlap of soil and food nodes",
   "Which existing field and garden nodes and designs overlap the soil map?",
   "Remove overlap.", "Overlap list.", "All food and soil nodes checked.", RECONCILED, 2)
W2("SOIL-R2", "capability-gap", M, ["SOIL02", "SOIL03"], "Regional soil testing and rotation",
   "What regional crop-specific soil testing, interpretation and rotation guidance exists, and "
   "where are laboratories?", "Sampling plan and rotation.",
   "Decision variables, applicable limits and laboratory access.",
   "Regional extension sources and FAO only.", "Sample one plot.", 2,
   sources=["fao-vgssm", "fao-recarbonizing-soils"])
W2("SOIL-R3", "capability-gap", M, ["SOIL04", "SOIL08"], "Compost, residues and manure compared",
   "How do bought compost, clean local residues and manure compare on contamination and "
   "nutrient evidence?", "SOIL08 sources.", "Comparison with evidence.",
   "Published evidence only.", "Choose amendments.", 2, reuses=["enterprise-evidence:ENT20"])
W2("SOIL-R4", "field-work", M, ["SOIL09"], "Comparative field measurement plan",
   "What small comparative trial and baseline record would show a soil change?",
   "Whether practices improve soil.", "Measurement plan and baseline record.",
   "Performance claims closed only after a season of evidence.", "Run the season.", 2,
   depends=["SOIL-R2"])

M = "CM-MATERIALS"
W2("MAT-R1", "field-work", M, ["MAT01"], "Material-flow audit",
   "What material flows (workshop rejects, timber residues, surplus) arise, in what volumes, and "
   "who needs them?", "Which recovery routes to set up.", "Flow table with volumes and demand.",
   "One representative period.", "MAT-R4 balance.", 2)
W2("MAT-R2", "capability-gap", M, ["MAT04", "MAT07"], "Reuse, repair and authorised outlets",
   "How do reuse, repair and authorised regional outlets compare under the waste hierarchy and "
   "Estonian rules?", "Routes per stream.", "Comparison per stream with sources.",
   "Official sources and the EPA hierarchy only.", "Choose routes.", 2,
   sources=["epa-waste-hierarchy"])
W2("MAT-R3", "capability-gap", M, ["MAT06"], "Evidence for reusing known timber and metal",
   "What evidence is required to reuse known timber and metal in non-critical applications, and "
   "which substitutions are prohibited?", "MAT06 acceptance.",
   "Evidence requirements and prohibited list.", "Established sources only.",
   "MAT06 checklist.", 2)
W2("MAT-R4", "field-work", M, ["MAT09"], "Mass and value balance",
   "What is the measured mass and value balance of recovery?", "Which opportunities to rank.",
   "Balance and ranked measured opportunities.", "Only measured opportunities ranked.",
   "Maintainer decision.", 2, depends=["MAT-R1"])

M = "CM-CLOTHING"
W2("CLO-R1", "field-work", M, ["CLO01"], "Repair basket and seasonal needs",
   "Which garment repairs and seasonal needs recur?", "Whether to set up repair capability.",
   "Repair basket and seasonal needs list.", "One season surveyed; no personal data published.",
   "CLO-R3 costs.", 3)
W2("CLO-R2", "capability-gap", M, ["CLO04", "CLO05"], "Mending, tailoring and machine manuals",
   "Which established tailoring, mending and sewing-machine maintenance manuals exist, under what "
   "rights, and are they still safe?", "Learning materials.", "Manual list with rights.",
   "Established manuals only.", "Skills materials.", 3, reuses=["enterprise-evidence:ENT10"])
W2("CLO-R3", "capability-gap", M, ["CLO04", "CLO05"], "Repair, replacement and sewing costs",
   "How do repair, replacement and simple sewing compare in cost for the basket?",
   "Make, repair or buy.", "Cost comparison.", "Basket items only.", "Maintainer decision.", 3,
   depends=["CLO-R1"])
W2("CLO-R4", "capability-gap", M, ["CLO08"], "Protective clothing supply and repair limits",
   "Where is certified protective clothing supplied locally, and what repair restrictions apply?",
   "CLO08 route.", "Supplier list and restrictions.", "Manufacturer and official sources.",
   "Procurement, never substitutes.", 3)

M = "CM-MOBILITY"
W2("MOB-R1", "field-work", M, ["MOB01"], "Trip and payload matrix",
   "Which trips and loads occur, how often, in which season, and where is there no service?",
   "Which transport routes to secure.", "Trip and payload matrix with gaps.",
   "One representative period of records.", "MOB-R2 comparison.", 2)
W2("MOB-R2", "capability-gap", M, ["MOB03", "MOB05", "MOB06"], "Transport routes compared",
   "How do a used bicycle, public transport, a shared vehicle, hired delivery and a site cart "
   "compare on actual cost and reliability?", "Routes per trip type.",
   "Comparison with actual costs.", "Trip types from the matrix only.", "Maintainer decision.",
   2, depends=["MOB-R1"])
W2("MOB-R3", "capability-gap", M, ["MOB05", "MOB07", "MOB09"], "Vehicle, traffic and access rules",
   "Which traffic, vehicle and accessibility requirements apply, and which repair sources are "
   "established?", "Lawful routes.", "Requirement list with sources.", "Official sources.",
   "Constrain MOB routes.", 2)
W2("MOB-R4", "field-work", M, ["MOB08"], "Delivery consolidation trial",
   "Does pooling non-urgent deliveries cut cost and time without reducing access?",
   "Whether to pool.", "Trial record.", "One trial period.", "Keep or drop pooling.", 2,
   depends=["MOB-R1"])

M = "CM-CONTINUITY"
W2("CON-R1", "capability-gap", M, ["CON01"], "Service dependencies from the first-wave maps",
   "Which services depend on which nodes, and where are single points of failure?",
   "Criticality list.", "Dependency and single-point list.",
   "Derived from the published map data.", RECONCILED, 3)
W2("CON-R2", "capability-gap", M, ["CON02"], "Outage scenario register",
   "Which disruption scenarios are credible locally, from Estonian emergency guidance and "
   "service records?", "Scenarios to plan for.", "Scenario register with sources.",
   "Official guidance and records.", "CON-R4 exercise.", 3, sources=["kriis-threat-alert"])
W2("CON-R3", "field-work", M, ["CON04"], "Fallback resource budget for one service",
   "What does one critical service need to run on fallback, measured?",
   "Fallback sizing.", "Measured resource budget.", "Measured capacity, not inferred.",
   "CON-R4.", 3, depends=["CON-R1"])
W2("CON-R4", "field-work", M, ["CON08"], "Pilot exercise",
   "What gaps does a safe exercise reveal?", "Restoration improvements.",
   "Exercise record and gaps.", "No real hazard created; qualified work routed externally.",
   "Fix gaps.", 3, depends=["CON-R2", "CON-R3"])

M = "CM-LIVELIHOOD"
W2("LIV-R1", "capability-gap", M, ["LIV01", "LIV02"], "Real production candidates",
   "Which production candidates in AC's systems and enterprise records have real evidence, and "
   "which revenue assumptions are unsupported?", "Which candidate to pilot.",
   "Candidate list with evidence state.", "Existing AC records only.",
   "Choose one candidate.", 4, reuses=["enterprise-evidence:ENT06",
                                       "enterprise-evidence:ENT19"])
W2("LIV-R2", "capability-gap", M, ["LIV03"], "Prices and costs for one candidate",
   "What comparable actual prices and resource costs exist for the chosen candidate?",
   "Pilot design.", "Sourced price and cost table.", "One candidate; no business plan.",
   "LIV-R3 worksheet.", 4, depends=["LIV-R1"])
W2("LIV-R3", "capability-gap", M, ["LIV04", "LIV07"], "Pilot costing and cashflow worksheet",
   "What costing and cashflow worksheet, with explicit unknowns, does the pilot need?",
   "Pilot go or no-go.", "Worksheet with unknowns marked.", "Definitions as in the map.",
   "Run the pilot.", 4, depends=["LIV-R2"])
W2("LIV-R4", "field-work", M, ["LIV08"], "Evaluate measured pilot results",
   "What did the pilot achieve, including downside and labour?",
   "Stop, refine or scale.", "Review against agreed criteria.",
   "Recommendation only against agreed criteria.", "Maintainer decision.", 4,
   depends=["LIV-R3"])

M = "CM-SHARED"
W2("SHR-R1", "field-work", M, ["SHR01", "SHR02", "SHR03"], "Inventory shareable assets",
   "Which existing and regional assets could be shared, who owns them and who would use them?",
   "Pilot inventory.", "Asset list with owners and intended users.", "Existing assets only.",
   "SHR-R2 and SHR-R3.", 1)
W2("SHR-R2", "capability-gap", M, ["SHR09"], "Own, share or hire for actual requests",
   "For ten or fewer actual requests, how do owning, sharing and hiring compare locally?",
   "Asset mix.", "Comparison with local costs and conditions.", "Actual requests only.",
   "Maintainer decision.", 1, depends=["SHR-R1"], reuses=["enterprise-evidence:ENT19"])
W2("SHR-R3", "field-work", M, ["SHR06"], "Checkout and return pilot",
   "Does a paper checkout and return work for a small agreed group?", "Lending rules.",
   "Pilot log and issues.", "Small agreed group; low-risk tools.", "SHR-R4 review.", 1,
   depends=["SHR-R1"])
W2("SHR-R4", "capability-gap", M, ["SHR08", "SHR02"], "Costs, equity and obligations",
   "What did the pilot cost, was access fair, and which insurance and legal obligations are "
   "unresolved?", "Whether to continue.", "Reconciliation and obligation list.",
   "Competent insurance and legal review of open obligations.", "Maintainer decision.", 1,
   depends=["SHR-R3"], reviewer="maintainer, with competent insurance and legal review")

M = "CM-SKILLS"
W2("SKL-R1", "capability-gap", M, ["SKL01"], "Competency needs from the job basket",
   "Which competencies do the selected first-wave nodes and the job basket need?",
   "Training priorities.", "Competency matrix.", "Basket tasks only.", "SKL-R3 rubric.", 1,
   depends=["map:CM-WORKSHOP:WS-R1"])
W2("SKL-R2", "capability-gap", M, ["SKL02"], "Task references and licensing requirements",
   "Which credible references and training or licensing requirements apply to the tasks, and "
   "where do historical texts differ from current safety practice?", "Learning materials.",
   "Reference list with flags.", "Short relevant sections only.", "SKL-R3.", 1,
   reuses=["enterprise-evidence:ENT22"])
W2("SKL-R3", "field-work", M, ["SKL03"], "One reviewed practical rubric",
   "What rubric, reviewed by a competent person, assesses one task?", "Assessment method.",
   "Reviewed rubric.", "One task.", "SKL-R4 pilot.", 1, depends=["SKL-R1"])
W2("SKL-R4", "field-work", M, ["SKL06", "SKL08"], "Teach-back and demonstration pilot",
   "Does teach-back and demonstration transfer the task, and what errors occur?",
   "Procedure updates.", "Pilot record and revised procedure.", "One task, one cohort.",
   "Repeat for the next task.", 1, depends=["SKL-R3"])

M = "CM-MAINTENANCE"
W2("MNT-R1", "capability-gap", M, ["MNT01"], "Maintenance nodes across the maps",
   "Which maintenance nodes exist across the maps, and which asset fields are common?",
   "Common register fields.", "Node and field list.", "All maps checked.", RECONCILED, 1)
W2("MNT-R2", "capability-gap", M, ["MNT03"], "Manuals and intervals for one asset class",
   "For one real asset class, what do its manuals give for tasks, intervals and competent-work "
   "restrictions?", "Maintenance plan for that class.", "Task and interval list with sources.",
   "Manufacturer documents for actual assets only.", "MNT-R3 pilot.", 1)
W2("MNT-R3", "field-work", M, ["MNT04", "MNT06", "MNT07"], "Defect-to-release pilot",
   "Does a paper defect-to-release record work on representative assets?", "Workflow.",
   "Pilot records.", "Representative assets; one season.", "MNT-R4.", 1, depends=["MNT-R1"])
W2("MNT-R4", "field-work", M, ["MNT08"], "Failure and downtime review",
   "What do real failure and downtime records show for spares and renewal?",
   "Spares and renewal decisions.", "Review from records.", "No fabricated MTBF.",
   "Maintainer decision.", 1, depends=["MNT-R3"])

M = "CM-EXCHANGE"
W2("EXC-R1", "field-work", M, ["EXC01"], "Recurring goods and local suppliers",
   "Which goods and services recur, and who supplies them locally?", "Exchange pilot.",
   "List of actual recurring items and suppliers.", "No hypothetical inventory.",
   "EXC-R2 and EXC-R3.", 4)
W2("EXC-R2", "capability-gap", M, ["EXC03"], "Individual, regional or group purchase",
   "For one known item, how do individual, regional and group purchase compare on delivered "
   "cost?", "Whether to pool.", "Delivered-cost comparison.", "One item.",
   "Maintainer decision.", 4, depends=["EXC-R1"])
W2("EXC-R3", "field-work", M, ["EXC04", "EXC06", "EXC07"], "Transaction trace pilot",
   "Can one transaction be traced from agreement to settlement, with a refund route?",
   "Records needed.", "Trace record.", "Consenting participants; personal data private.",
   "Repeat or stop.", 4, depends=["EXC-R1"])
W2("EXC-R4", "capability-gap", M, ["EXC06", "EXC07"], "Sales, consumer, tax and food rules",
   "Which sales, consumer, tax and food rules apply in Estonia, and what do they cost to "
   "administer?", "Whether to expand.", "Rule list with authority sources and admin cost.",
   "Official sources only.", "Maintainer decision.", 4)

M = "CM-CARE"
W2("CARE-R1", "capability-gap", M, ["CARE01", "CARE06"], "Existing services and contacts",
   "Which public and private support services exist locally, how are they contacted and how "
   "accessible are they?", "Referral routes.", "Service map without sensitive data.",
   "Public information only; no personal data collected.", "CARE-R3.", 5,
   reviewer="maintainer, with a care professional")
W2("CARE-R2", "capability-gap", M, ["CARE07", "CARE04"], "Safeguarding and professional scope",
   "Which safeguarding, childcare, professional-scope and accessibility obligations apply?",
   "Lawful scope of any pilot.", "Obligation list confirmed with competent providers.",
   "Official sources and competent providers.", "CARE-R3.", 5,
   reviewer="competent safeguarding reviewer")
W2("CARE-R3", "field-work", M, ["CARE03"], "Co-design a small non-clinical pilot",
   "What narrowly defined practical support do consenting users want?", "Pilot scope.",
   "Pilot design reviewed with users.", "Stop if consent, safeguarding or competence cannot be "
   "assured.", "CARE-R4.", 5, depends=["CARE-R1", "CARE-R2"])
W2("CARE-R4", "field-work", M, ["CARE08", "CARE09"], "Outcomes, workload and continuity",
   "Did the pilot meet agreed outcomes, with manageable carer workload, affordability and "
   "continuity?", "Continue or stop.", "Anonymised review.",
   "Stop if consent, safeguarding or competence cannot be assured.", "Maintainer decision.", 5,
   depends=["CARE-R3"])

M = "CM-GOVERNANCE"
W2("GOV-R1", "field-work", M, ["GOV01", "GOV02"], "Owners, participants and authority gaps",
   "Who owns which assets, who would participate, in which activities, and where is authority "
   "unclear?", "Governance needs.", "Inventory and gap list kept private where personal.",
   "Actual participants only.", "GOV-R3.", 4)
W2("GOV-R2", "capability-gap", M, ["GOV02"], "Lawful organisational options",
   "Which lawful organisational options apply, from official guidance and competent advice?",
   "Structure choice.", "Obligations and trade-offs, not a legal opinion.",
   "Official guidance and ILO cooperative materials.", "GOV-R3.", 4,
   sources=["ilo-start-coop", "ilo-coop-training", "ilo-my-coop"],
   reviewer="maintainer, with competent legal advice")
W2("GOV-R3", "capability-gap", M, ["GOV03", "GOV04", "GOV05"], "Pilot charter template",
   "What charter, delegation, asset ownership and financial control template suits the pilot?",
   "Pilot agreement.", "Template for participant and legal review.",
   "Template only; not legal advice.", "Participant and legal review.", 4,
   depends=["GOV-R1", "GOV-R2"])
W2("GOV-R4", "field-work", M, ["GOV05", "GOV07", "GOV09"], "Test decisions and accounts",
   "Do actual decisions and account reconciliation work, and are exit and dispute "
   "arrangements sound?", "Formalise or not.", "Review record.",
   "Before any irreversible commitment.", "Maintainer decision.", 4, depends=["GOV-R3"])
