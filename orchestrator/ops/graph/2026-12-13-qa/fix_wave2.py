"""Corrections to the wave 2 maps: infrastructure, soil, materials, clothing,
mobility, continuity, shared assets, care, livelihoods, skills, maintenance,
exchange, governance."""
from qa_common import A, IF, NA, P, PER, Q, U, Y, Fix, T  # noqa: F401


def R(fix, suffix):
    """An existing research task of the map."""
    return f"map:{fix.key}:{suffix}"


IMPROVED_ONLY = "Required only at the improved level."

# ---- CM-INFRA: existing provision, conditional works, new construction (4.4) ----------
inf = Fix("CM-INFRA")
INF1 = T(inf, "QA1", ["INF03", "INF04", "INF09"],
         "Access, drainage and serviceability targets for premises and routes",
         "For declared users, traffic and duties in a cold climate: what seasonal route "
         "availability, closure limits, drainage performance and time to restore access count as "
         "adequate service, from rural access and drainage guidance.",
         "The capacity, criteria and reliability of CM-INFRA's three levels.",
         "A table of targets per level with sources and states.",
         "Stop when rural access or drainage guidance gives each value, or the sources reviewed "
         "give none.",
         inputs="ILO rural roads (INF-R3); access alternatives (INF-R2); inspection and cost log "
                "(INF-R4).",
         acceptance="Targets tied to declared traffic and duties, cited or unknown; no structural "
                    "dimensions or load capacities.",
         depends=["INF-R3"])
ISAFE = ("Structural, excavation, electrical and significant drainage works need competent "
         "site-specific design and approvals; no dimensions or load capacities from assumptions. "
         "Existing infrastructure is not assumed sound, accessible or sufficient until inspected.")
inf.level("minimum",
          outcome="Hazards and access rights known; essential areas safely accessible and "
                  "protected against obvious water ingress; dangerous areas isolated.",
          demand="The declared users and activities, including people with limited mobility.",
          conditions="All seasons, including snow, thaw and heavy rain.",
          capacity=[P("every essential area reachable by a safe route", "the need's minimum "
                      "threshold")],
          criteria=[P("hazards and access rights recorded in a condition register",
                      "the need's minimum threshold"),
                    P("no obvious water ingress into essential areas", "the need's minimum "
                      "threshold"),
                    P("dangerous areas isolated", "the need's minimum threshold")],
          safety=ISAFE,
          verification="Walkdown, condition register and access check; unresolved hazards referred "
                       "to the owner or a qualified person.",
          evidence="Condition register, access check record, referrals.",
          unknowns=[U("Which existing assets are serviceable", "decides between existing provision "
                      "and new construction", R(inf, "INF-R4"))])
inf.level("baseline",
          outcome="Premises and routes support the declared users, loads, weather and service "
                  "duties; approved structures and utility interfaces in place where required.",
          demand="The declared users, traffic, loads and service duties of each premises and route.",
          conditions="All seasons, including frost heave, thaw and wet periods.",
          capacity=[Q("route availability through the seasons for the declared traffic", None, "%",
                      research=INF1)],
          criteria=[Q("closures of essential routes per year", None, "", "<=", research=INF1),
                    P("surface water led to a lawful discharge without ingress or erosion",
                      "the need's baseline threshold"),
                    P("new structures and utility interfaces approved where required",
                      "the need's baseline threshold")],
          safety=ISAFE,
          verification="Surveyed or as-built condition compared with approved criteria; drainage "
                       "inspected in relevant weather; intended access and operation demonstrated.",
          evidence="Survey or as-built records, approvals, wet-weather inspection, access record.",
          unknowns=[U("Route availability and closure limits", "sets the criteria", INF1),
                    U("Access route alternatives and their cost", "decides the route",
                      R(inf, "INF-R2"))])
inf.level("improved",
          outcome="Repairable, adaptable infrastructure supports growing production without "
                  "disproportionate cost or repeated closures.",
          demand="Growing production: added users, loads and premises.",
          conditions="Several seasons, including expansion.",
          capacity=[Q("usable area by activity after expansion", None, "m²",
                      research=R(inf, "INF-R4"))],
          criteria=[Q("maintenance cost per year relative to baseline", None, "%", "<=",
                      research=R(inf, "INF-R4")),
                    Q("unplanned closures per year", None, "", "<=", research=INF1)],
          reliability=[Q("time to restore essential access after a failure", None, "days", "<=",
                         research=INF1)],
          safety=ISAFE,
          verification="Seasonal inspection, tracked cost and downtime, documented maintenance and "
                       "expansion decisions.",
          evidence="Seasonal inspection records, cost and downtime log, decisions.",
          unknowns=[U("Lifecycle cost and downtime of each asset", "sets the improved targets",
                      R(inf, "INF-R4"))])
FOUND = IF("new or altered foundations are needed", "INF05")
UTIL = IF("power, water or sanitation services are extended to or connected at the premises",
          "INF08")
inf.rule("minimum", "known hazards, safe access",
         A("INF01", "INF02", "INF03", "INF09",
           IF("the walkdown finds water entering essential areas", "INF04"),
           IF("the walkdown finds dangerous areas", "INF07")),
         note="Verified existing access satisfies INF03.")
inf.rule("baseline", "premises fit for declared duties",
         A("INF01", "INF02", "INF03", "INF04", "INF06", "INF07", "INF09", FOUND, UTIL),
         note="An inspected existing structure, route or service satisfies its node; INF05 applies "
              "only to new or altered foundations and INF08 only where services are extended or "
              "connected.")
inf.rule("improved", "adaptable at proportionate cost",
         A("INF01", "INF02", "INF03", "INF04", "INF06", "INF07", "INF09", FOUND, UTIL),
         note="Differs from baseline in cost, closures and restore time.")
inf.node("INF06", note="Sheltered, secure usable space: an inspected existing structure or new "
                       "construction (new construction needs INF05 and approvals).")
inf.text(users="Users of the premises, including people with limited mobility; contractors for "
               "specialist works.",
         bottlenecks=["no condition register of the premises",
                      "access rights and utility routes unverified"])

# ---- CM-SOIL ----------------------------------------------------------------------------
so = Fix("CM-SOIL")
SO1 = T(so, "QA1", ["SOIL02", "SOIL05", "SOIL09"],
        "Soil indicators, nutrient balance and change over seasons",
        "Which soil indicators (pH, organic matter, available nutrients, cover, infiltration), "
        "sampling intervals and nutrient-balance method apply to temperate garden and field "
        "soils, and what change over several seasons counts as stable or improving, from "
        "extension and soil-survey guidance.",
        "The baseline and improved criteria of CM-SOIL.",
        "A table of indicators with target ranges per crop group, sampling interval, sources and "
        "states.",
        "Stop when extension or soil-survey guidance gives each value, or the sources reviewed "
        "give none.",
        inputs="FAO VGSSM; FAO recarbonizing soils; regional testing and rotation (SOIL-R2); "
               "comparative field plan (SOIL-R4).",
        acceptance="Indicators and ranges per crop group, cited or unknown; no nutrient doses.",
        depends=["SOIL-R2"])
SOSAFE = ("No human-waste fertiliser or unverified nutrient doses; doses only from tests and "
          "qualified advice; contaminated land only with competent oversight.")
so.level("minimum",
         outcome="Management zones and intended use recorded; representative soil assessment and "
                 "obvious erosion or contamination risks identified; unsafe inputs excluded.",
         demand="The plots in intended use and their planned crops.",
         conditions="Representative sampling of each zone at the time the laboratory advises.",
         capacity=[P("every management zone assessed by a representative sample",
                     "the need's minimum threshold")],
         criteria=[P("obvious erosion and contamination risks recorded", "the need's minimum "
                     "threshold"),
                   P("unsafe inputs excluded", "the map's safety boundary")],
         safety=SOSAFE,
         verification="Sampling plan, laboratory or qualified assessment, field observations and "
                      "documented constraints.",
         evidence="Zone map, sampling plan, laboratory results, constraint record.",
         unknowns=[U("Which indicators and laboratory methods apply regionally", "decides the "
                     "assessment", R(so, "SOIL-R2"))])
so.level("baseline",
         outcome="A crop- and soil-specific plan addresses fertility, cover, water, traffic and "
                 "input balance; performance tracked through a growing season.",
         demand="Each cultivated zone and its crops through a growing season.",
         conditions="A full growing season, including spring wetness and summer dry spells.",
         capacity=[P("every cultivated zone has a crop- and soil-specific plan", "the need's "
                     "baseline threshold"),
                   Q("yield by crop", None, "kg/m²", research=SO1,
                     note="recorded against the plan")],
         criteria=[Q("soil pH within the range for the planned crop", None, "", research=SO1,
                     note="a range per crop group"),
                   Q("soil cover over the year", None, "%", research=SO1),
                   Q("nutrient balance (inputs minus removals)", None, "kg/ha", research=SO1)],
         safety=SOSAFE,
         verification="Field records, input log, repeat comparable observations, crop yield and "
                      "condition; qualified interpretation where needed.",
         evidence="A season of field and input records with a repeat sample.",
         unknowns=[U("Indicator targets and the nutrient-balance method", "sets the criteria", SO1),
                   U("Compost, residues and manure compared", "decides amendments",
                     R(so, "SOIL-R3"))])
so.level("improved",
         outcome="Several seasons show stable or improving soil indicators and less avoidable "
                 "external input or erosion loss.",
         demand="The cultivated zones over several seasons.",
         conditions="Comparable seasons, read against weather and crop differences.",
         capacity=[Q("yield by crop over several seasons relative to baseline", None, "%", ">=",
                     research=R(so, "SOIL-R4"))],
         criteria=[Q("organic matter change over the sampling interval", None, "%", ">=",
                     research=SO1),
                   Q("purchased nutrient input per area relative to baseline", None, "%", "<=",
                     research=SO1),
                   Q("erosion events per season", None, "", "<=", research=SO1)],
         safety=SOSAFE,
         verification="Repeat consistent sampling and records over suitable intervals; weather, "
                      "crop and baseline differences compared.",
         evidence="Multi-season sampling and field records.",
         unknowns=[U("Sampling interval and the change that counts as improving", "sets the "
                     "improved criteria", SO1),
                   U("Comparative field measurement plan", "decides the comparison",
                     R(so, "SOIL-R4"))])
SOILB = ("SOIL01", "SOIL02", "SOIL03", "SOIL04", "SOIL05", "SOIL06", "SOIL07", "SOIL09",
         IF("amendments are applied", "SOIL08"))
so.rule("minimum", "zones known, soil assessed", A("SOIL01", "SOIL02"),
        note="Unsafe inputs are excluded at every level (safety boundary).")
so.rule("baseline", "managed through a season", A(*SOILB))
so.rule("improved", "stable or improving over seasons", A(*SOILB),
        note="Differs from baseline in multi-season indicators and reduced external input.")
so.text(assumptions=["Improvement needs repeat measurement, not a new tool or compost pile.",
                     "Woodland soil is not assumed suitable for annual crops, nor its clearing "
                     "lawful or environmentally appropriate."])

# ---- CM-MATERIALS: material-specific routes (section 14) -------------------------------
ma = Fix("CM-MATERIALS")
MA1 = T(ma, "QA1", ["MAT02", "MAT06", "MAT08"],
        "Acceptance, contamination and yield by material stream",
        "For each material stream: what screening identifies contamination or hazardous "
        "material, what acceptance checks make recovered stock or items fit for their use, and "
        "what recovery yield and rejection rates are typical, from reuse and recycling guidance.",
        "The baseline and improved criteria of CM-MATERIALS.",
        "A table by stream: screening, acceptance check, yield, rejection, source, state.",
        "Stop when reuse and recycling references give each value, or the sources reviewed give "
        "none.",
        inputs="EPA waste hierarchy; reuse and outlets (MAT-R2); timber and metal reuse evidence "
               "(MAT-R3).",
        acceptance="Values per stream, cited or unknown; no processing of hazardous streams.",
        depends=["MAT-R3"])
STREAMS = ("metals", "clean timber and boards", "plastics", "textiles",
           "serviceable items and appliances", "hazardous or suspect materials")
ma.set("material-streams", STREAMS, basis="Non-hazardous streams of the map's boundary, and the "
       "hazardous streams it rejects; the flow audit (MAT-R1) selects those that apply.")
ma.cover("MAT04", "material-streams", ["serviceable items and appliances", "textiles"])
ma.cover("MAT05", "material-streams", ["metals", "clean timber and boards"])
ma.cover("MAT07", "material-streams", ["metals", "plastics", "textiles",
                                       "serviceable items and appliances"])
ma.cover("MAT08", "material-streams", ["hazardous or suspect materials"])
MROUTE = PER("material-streams", Y("MAT04", "MAT05", "MAT07", "MAT08"))
MSAFE = ("No DIY hazardous-waste processing, battery opening, unknown plastic heating, suspect "
         "insulation removal or uncertified safety-critical parts; visual identification is not "
         "proof of chemical safety.")
ma.level("minimum",
         outcome="Known clean recoverable materials segregated, stored safely and assigned an "
                 "intended use or lawful collection; suspect materials quarantined.",
         demand="The material streams the households and workshop produce or receive.",
         conditions="Storage through the year, protected from weather, fire and pests.",
         capacity=[Q("clean recoverable material segregated", None, "kg/month",
                     research=R(ma, "MAT-R1"))],
         criteria=[P("every stored material has an intended use or a lawful collection route",
                     "the need's minimum threshold"),
                   P("suspect materials quarantined", "the need's minimum threshold")],
         safety=MSAFE,
         verification="Inventory and walkdown, destination records and rejected-stream checks.",
         evidence="Inventory, destination records, quarantine log.",
         unknowns=[U("Which streams arise and in what quantity", "sets capacity",
                     R(ma, "MAT-R1"))])
ma.level("baseline",
         outcome="Regular recovery and reuse routes supply verified fit-for-purpose materials or "
                 "repaired items, with traceable residual disposal.",
         demand="Each material stream recorded in the flow audit.",
         conditions="A representative period of regular recovery.",
         capacity=[Q("material reused or recycled, by stream", None, "kg/month",
                     research=R(ma, "MAT-R1"))],
         criteria=[Q("recovered material passing fitness checks", None, "%", research=MA1),
                   Q("rejected or contaminated share, by stream", None, "%", "<=", research=MA1),
                   P("residual disposal traceable to an authorised receiver", "the need's baseline "
                     "threshold")],
         safety=MSAFE,
         verification="Representative batches observed with quality checks and the actual mass and "
                      "cost balance.",
         evidence="Batch records, quality checks, mass and cost balance.",
         unknowns=[U("Acceptance checks and contamination limits per stream", "sets the criteria",
                     MA1),
                   U("Reuse, repair and authorised outlets", "decides routes", R(ma, "MAT-R2"))])
ma.level("improved",
         outcome="Measured avoided purchases or waste and reliable outlets justify expanded "
                 "recovery without moving risks or costs to users.",
         demand="Expanded recovery from existing and new sources.",
         conditions="Several comparable periods.",
         capacity=[Q("verified avoided purchases and waste costs", None, "per year",
                     research=R(ma, "MAT-R4"))],
         criteria=[Q("net value after labour and handling", None, "per year",
                     research=R(ma, "MAT-R4")),
                   Q("safety incidents per year", None, "", "<=", research=MA1)],
         reliability=[Q("periods in which every recovered stream had an accepting outlet", None,
                        "%", research=R(ma, "MAT-R2"))],
         safety=MSAFE,
         verification="Multi-period net-value and mass-balance review with acceptance, rejection "
                      "and safety records.",
         evidence="Mass and value ledger over several periods; safety records.",
         unknowns=[U("Net value of each route", "decides expansion", R(ma, "MAT-R4"))])
MBASE = ("MAT01", "MAT02", "MAT03", "MAT08", MROUTE, "MAT06", "MAT09")
ma.rule("baseline", "regular recovery and reuse", A(*MBASE),
        note="Each stream the audit finds has a route: reuse, stock, authorised recycling or "
             "hazardous handling.")
ma.rule("improved", "justified expansion", A(*MBASE),
        note="Differs from baseline in measured net value, outlets and incidents.")

# ---- CM-CLOTHING: optional versus mandatory (4.4) --------------------------------------
cl = Fix("CM-CLOTHING")
CL1 = T(cl, "QA1", ["CLO01", "CLO04", "CLO05"],
        "Seasonal clothing, repair durability and cost targets",
        "What seasonal clothing and footwear a person needs in a cold climate with freezing "
        "winters, what service life makes a repair serviceable, and at what cost a repair or a "
        "made item is worthwhile against replacement, from public-health, extension and "
        "household-economics sources.",
        "The capacity and criteria of CM-CLOTHING's three levels.",
        "A table of needs and targets with sources and states.",
        "Stop when the sources give each value, or the sources reviewed give none.",
        inputs="Repair basket and seasonal needs (CLO-R1); repair, replacement and sewing costs "
               "(CLO-R3).",
        acceptance="Values cited or unknown; certified PPE excluded.",
        depends=["CLO-R1"])
CLSAFE = ("No DIY substitutes for certified PPE; no repairs that compromise certified footwear; "
          "protective clothing selected from a hazard assessment.")
cl.level("minimum",
         outcome="Essential seasonal clothing and suitable footwear accessible, with safe washing "
                 "and drying and basic repair access.",
         demand="Each household member's essential seasonal clothing and footwear.",
         conditions="Every season, including freezing winters and wet periods.",
         capacity=[P("every member has essential clothing and footwear for each season",
                     "the need's minimum threshold"),
                   Q("washing and drying available", None, "loads/week", research=CL1)],
         criteria=[P("a representative repair demonstrated", "the need's minimum acceptance")],
         safety=CLSAFE,
         verification="Household-defined needs and condition inventory; a representative repair.",
         evidence="Needs and condition inventory; repair record.",
         unknowns=[U("Seasonal clothing needs of the household", "sets demand",
                     R(cl, "CLO-R1"))])
cl.level("baseline",
         outcome="Recurring common garment failures repaired or replaced affordably; simple "
                 "garments and household textiles made or altered when worthwhile.",
         demand="The recurring garment and footwear failures in the repair basket.",
         conditions="Through the year.",
         capacity=[Q("repair basket repaired or replaced", None, "%", research=CL1)],
         criteria=[Q("repairs still serviceable after use", None, "%", research=CL1),
                   Q("cost per successful repair relative to replacement", None, "%", "<=",
                     research=R(cl, "CLO-R3"))],
         safety=CLSAFE,
         verification="Representative repair and alteration basket with fit and use checks, actual "
                      "cost and time.",
         evidence="Repair basket records: time, cost, fit and serviceability.",
         unknowns=[U("Repair durability and cost that count as worthwhile", "sets the criteria",
                     CL1),
                   U("Repair, replacement and sewing costs", "decides making versus buying",
                     R(cl, "CLO-R3"))])
cl.level("improved",
         outcome="Shared textile capability delivers repeatable useful products with acceptable "
                 "durability, predictable cost and reduced replacement demand.",
         demand="Repeat products for the households' recurring needs.",
         conditions="Repeat builds in use over seasons.",
         capacity=[Q("repeat products per year", None, "items", research=CL1)],
         criteria=[Q("service life relative to durable purchased alternatives", None, "%", ">=",
                     research=R(cl, "CLO-R3")),
                   Q("replacement purchases relative to baseline", None, "%", "<", research=CL1)],
         safety=CLSAFE,
         verification="Repeat builds, wear and use feedback, cost compared with durable purchased "
                      "alternatives.",
         evidence="Repeat build, wear and cost comparison records.",
         unknowns=[U("Durability that counts as acceptable", "sets the criteria", CL1)])
PPE = IF("a hazard assessment shows an activity needs protective clothing", "CLO08")
cl.rule("minimum", "seasonal clothing kept wearable",
        A("CLO01", "CLO02", "CLO03", "CLO04", "CLO07", PPE))
cl.rule("baseline", "repair, alter and make when worthwhile",
        A("CLO01", "CLO02", "CLO03", "CLO04", "CLO07", "CLO09", PPE,
          IF("the repair basket shows making simple garments or textiles is worthwhile", "CLO05")),
        note="Mending and altering may be done at home or by a tailor, cobbler or repair service.")
cl.rule("improved", "repeatable shared textile production",
        A("CLO01", "CLO02", "CLO03", "CLO04", "CLO05", "CLO07", "CLO09", PPE,
          IF("measured labour, cost and durability justify knitting or weaving", "CLO06")))
cl.node("CLO05", optional=False, note="Where worthwhile at baseline; required at the improved "
                                      "level.")
cl.node("CLO09", optional=False, note="Every household retires textiles: by exchange, repair or "
                                      "authorised collection.")
cl.node("CLO04", note="Met by household mending or by a tailor or repair service.")

# ---- CM-MOBILITY: every essential journey class (4.4) ----------------------------------
mo = Fix("CM-MOBILITY")
MO1 = T(mo, "QA1", ["MOB01", "MOB08"], "Journey service targets by journey class",
        "For each journey class: what door-to-door time, cost per trip or delivery, missed-journey "
        "rate and seasonal availability count as adequate for rural households, from rural "
        "accessibility and transport guidance.",
        "The capacity, criteria and reliability of CM-MOBILITY's three levels.",
        "A table by journey class with sources and states.",
        "Stop when accessibility or transport guidance gives each value, or the sources reviewed "
        "give none.",
        inputs="Trip and payload matrix (MOB-R1); routes compared (MOB-R2); vehicle, traffic and "
               "access rules (MOB-R3).",
        acceptance="Targets per journey class, cited or unknown; no vehicle ratings.",
        depends=["MOB-R1"])
JOURNEYS = ("daily trips (work, school, shopping)", "healthcare and emergency trips",
            "trips by people with limited mobility", "regional and longer-distance trips",
            "goods deliveries and collections", "bulk and heavy loads", "loads within the premises")
mo.set("journey-classes", JOURNEYS, basis="Journey and load classes of the map's boundary; the "
       "trip and payload matrix (MOB-R1) selects those that apply.")
mo.cover("MOB02", "journey-classes", ["daily trips (work, school, shopping)"])
mo.cover("MOB03", "journey-classes", ["daily trips (work, school, shopping)",
                                      "goods deliveries and collections"])
mo.cover("MOB06", "journey-classes", ["daily trips (work, school, shopping)",
                                      "healthcare and emergency trips",
                                      "trips by people with limited mobility",
                                      "regional and longer-distance trips"])
mo.cover("MOB05", "journey-classes", ["goods deliveries and collections", "bulk and heavy loads"])
mo.cover("MOB04", "journey-classes", ["loads within the premises"])
JROUTE = PER("journey-classes", Y("MOB02", "MOB03", "MOB04", "MOB05", "MOB06"))
TRANSFER = IF("people or loads need assisted transfer", "MOB09")
MOSAFE = ("Lifting systems, child transport, road trailers, braking and structural vehicle repairs "
          "need competent design or approval; no ratings inferred from generic designs.")
mo.level("minimum",
         outcome="Essential journeys and deliveries identified; a safe feasible route for each, or "
                 "a recorded access gap with a contingency.",
         demand="Every essential journey class and load in the trip and payload matrix.",
         conditions="All seasons, including snow, ice, thaw and darkness.",
         capacity=[P("each essential journey class has a safe feasible route or a recorded gap "
                     "with a contingency", "the need's minimum threshold")],
         criteria=[P("routes usable by the people who make the trip, including people with "
                     "limited mobility", "the map's users"),
                   Q("missed essential journeys", None, "per month", "<=", research=MO1)],
         safety=MOSAFE,
         verification="Trip and delivery diary, route and service verification, user and load "
                      "accessibility checked.",
         evidence="Trip and delivery diary; route and service checks.",
         unknowns=[U("Which journeys and loads are essential", "selects the journey classes that "
                     "apply", R(mo, "MOB-R1"))])
mo.level("baseline",
         outcome="Routine trips and goods movements served within agreed cost, time and "
                 "availability; maintenance and seasonal alternatives defined.",
         demand="Routine trips and goods movements from the matrix.",
         conditions="Representative seasons.",
         capacity=[Q("largest routine load moved", None, "kg", research=R(mo, "MOB-R1"))],
         criteria=[Q("door-to-door time per routine trip", None, "min", "<=", research=MO1),
                   Q("cost per trip or delivery", None, "", "<=", research=MO1)],
         reliability=[Q("seasonal availability of each route", None, "%", research=MO1)],
         safety=MOSAFE,
         verification="Representative journeys in applicable conditions; costs, missed trips, "
                      "payload and handling recorded.",
         evidence="Journey records with cost, missed trips and handling.",
         unknowns=[U("Agreed cost, time and availability", "sets the criteria", MO1),
                   U("Vehicle, traffic and access rules", "bounds the routes", R(mo, "MOB-R3"))])
mo.level("improved",
         outcome="Shared or active transport and consolidated logistics measurably reduce "
                 "avoidable cost and dependence without excluding users.",
         demand="The same journeys and loads.",
         conditions="Comparable trip periods.",
         capacity=[Q("journeys and deliveries pooled or consolidated", None, "%",
                     research=R(mo, "MOB-R4"))],
         criteria=[Q("total transport cost relative to baseline", None, "%", "<",
                     research=R(mo, "MOB-R4")),
                   P("no user loses access to an essential journey", "the need's improved "
                     "threshold")],
         reliability=[Q("missed journeys relative to baseline", None, "%", "<=", research=MO1)],
         safety=MOSAFE,
         verification="Comparable trip periods compared: total cost, reliability, access and user "
                      "feedback.",
         evidence="Comparable-period trip records and user feedback.",
         unknowns=[U("Savings consolidation achieves", "sets the improved target",
                     R(mo, "MOB-R4"))])
mo.rule("minimum", "a safe route for each essential journey class",
        A("MOB01", JROUTE, "MOB08"),
        note="A class without a route is recorded as an access gap with a contingency (MOB08).")
MOB = ("MOB01", JROUTE, IF("transport equipment is owned or shared", "MOB07"), "MOB08", TRANSFER)
mo.rule("baseline", "routine trips served and maintained", A(*MOB))
mo.rule("improved", "lower cost and dependence, no one excluded", A(*MOB),
        note="Differs from baseline in measured cost, pooling and missed journeys.")

# ---- CM-CONTINUITY: per essential service (section 14) ---------------------------------
co = Fix("CM-CONTINUITY")
CO1 = T(co, "QA1", ["CON03", "CON04", "CON05"],
        "Tolerable interruption and restoration targets by essential service",
        "For each essential service: what interruption households can tolerate, what restoration "
        "time and fallback duration apply, and what stock household preparedness guidance "
        "advises, from civil-protection and public-health sources.",
        "The capacity, criteria and reliability of CM-CONTINUITY's three levels.",
        "A table by service with sources and states.",
        "Stop when civil-protection or public-health guidance gives each value, or the sources "
        "reviewed give none.",
        inputs="Service dependencies (CON-R1); outage scenarios (CON-R2); CM-ELECTRIC backup "
               "targets (map:CM-ELECTRIC:QA1); national preparedness guidance where applied.",
        acceptance="Targets per service, cited or unknown.",
        depends=["CON-R2"], reuses=["map:CM-ELECTRIC:QA1"])
SERVICES = ("heating and shelter", "drinking water", "power for critical loads", "food",
            "sanitation", "communications and warnings")
co.set("essential-services", SERVICES, basis="Services the map's other needs provide; the "
       "criticality list (CON01) selects those that apply.")
co.cover("CON04", "essential-services", ["heating and shelter", "drinking water",
                                         "power for critical loads", "sanitation"])
co.cover("CON05", "essential-services", ["food", "drinking water"])
co.cover("CON06", "essential-services", ["communications and warnings"])
FALLBACK = PER("essential-services", Y("CON04", "CON05", "CON06"))
COSAFE = ("Protection is never bypassed for a fallback; no exercise or simulated disruption may "
          "create an actual hazard; fallback power, fuel and heat follow their own maps' safety "
          "boundaries.")
co.level("minimum",
         outcome="Critical services, users, emergency contacts and immediate safe fallbacks "
                 "identified; unsafe operation stops when service is lost.",
         demand="Every household member's critical services, including vulnerable members.",
         conditions="Any credible disruption, including winter outages.",
         capacity=[P("every critical service has an immediate safe fallback or a safe stop",
                     "the need's minimum threshold")],
         criteria=[P("emergency contacts confirmed and reachable offline", "the need's minimum "
                     "threshold"),
                   P("unsafe operation stops when its service is lost", "the need's minimum "
                     "threshold")],
         safety=COSAFE,
         verification="Scenarios and responsibilities reviewed; tabletop check of outage and "
                      "referral procedures.",
         evidence="Criticality list, contact list, tabletop record.",
         unknowns=[U("Tolerable interruption per service", "sets the restoration targets", CO1)])
co.level("baseline",
         outcome="Selected credible disruption scenarios have documented resource requirements "
                 "and functioning fallback and restoration routes.",
         demand="The essential services in each selected scenario.",
         conditions="Each selected scenario, including a winter outage.",
         capacity=[Q("verified fallback duration at stated load, per service", None, "h",
                     research=CO1)],
         criteria=[Q("restoration time per service", None, "h", "<=", research=CO1),
                   P("each fallback tested in a safe planned exercise", "the need's baseline "
                     "threshold")],
         safety=COSAFE,
         verification="Safe planned exercises, inventories, contact confirmation, measured fallback "
                      "duration and recovery records.",
         evidence="Exercise, inventory and recovery records.",
         unknowns=[U("Fallback resources for one service", "sizes fallbacks",
                     R(co, "CON-R3")),
                   U("Which scenarios are credible", "selects the scenarios", R(co, "CON-R2"))])
co.level("improved",
         outcome="Repeat exercises and real events demonstrate improved resilience; common-cause "
                 "failures and vulnerable users explicitly addressed.",
         demand="The same services through repeated exercises and real events.",
         conditions="Repeat exercises and real events over time.",
         capacity=[Q("verified fallback duration at stated load, per service", None, "h",
                     research=CO1)],
         criteria=[P("common-cause failures identified and addressed", "the need's improved "
                     "threshold"),
                   P("vulnerable users' needs addressed in the recovery priorities", "the need's "
                     "improved threshold")],
         reliability=[Q("recovery time against the agreed target", None, "%", "<=", research=CO1),
                      Q("unmet service hours per event", None, "h", "<=",
                        research=R(co, "CON-R4"))],
         safety=COSAFE,
         verification="Recovery time and unmet service compared with agreed targets; independent "
                      "post-event review.",
         evidence="Exercise and event reviews.",
         unknowns=[U("Improvement the exercises show", "confirms the improved level",
                     R(co, "CON-R4"))])
COB = ("CON01", "CON02", "CON03", FALLBACK, "CON06", "CON07", "CON08")
co.rule("baseline", "tested fallbacks for each essential service", A(*COB),
        note="Each essential service on the criticality list has a fallback supply, inventory or "
             "warning route.")
co.rule("improved", "resilience demonstrated", A(*COB),
        note="Differs from baseline in repeated exercises, recovery times and common-cause "
             "failures.")

# ---- CM-SHARED --------------------------------------------------------------------------
sh = Fix("CM-SHARED")
SH1 = T(sh, "QA1", ["SHR04", "SHR07", "SHR08"], "Shared asset service and reserve targets",
        "For the recorded demand: what fill rate, wait time, utilisation and downtime count as an "
        "adequate lending or shared-space service, and how replacement reserves are sized, from "
        "tool-library and equipment-sharing references.",
        "The capacity, criteria and reliability of CM-SHARED's three levels.",
        "A table of targets with sources and states.",
        "Stop when tool-library or equipment-sharing references give each value, or the sources "
        "reviewed give none.",
        inputs="Inventory of shareable assets (SHR-R1); own, share or hire (SHR-R2); costs and "
               "obligations (SHR-R4).",
        acceptance="Targets cited or unknown.", depends=["SHR-R1"])
SHSAFE = ("High-risk tools only for competent users on suitable premises; lending a machine is not "
          "providing a safe work environment; insurance and liability settled before lending.")
sh.level("minimum",
         outcome="Shared inventory, owner or custodian, eligible users, condition and safe access "
                 "rules documented.",
         demand="Eligible users' requests for the shared assets.",
         conditions="Supervised access to documented assets.",
         capacity=[P("every shared asset has an owner, custodian, condition record and access "
                     "rules", "the need's minimum threshold")],
         criteria=[P("unsuitable assets isolated", "the need's minimum acceptance"),
                   P("no access without the competency the task needs", "the map's safety "
                     "boundary")],
         safety=SHSAFE,
         verification="Inventory verified; a supervised booking and return trialled; unsuitable "
                      "assets isolated.",
         evidence="Inventory, booking and return trial record.",
         unknowns=[U("Which shareable assets exist and who needs them", "sets the inventory",
                     R(sh, "SHR-R1"))])
sh.level("baseline",
         outcome="A recurring lending or shared-space service has predictable access, condition "
                 "tracking, competency checks and transparent fees or funding.",
         demand="Recurring requests from eligible users.",
         conditions="A recurring service over a representative period.",
         capacity=[Q("eligible requests fulfilled", None, "%", research=SH1)],
         criteria=[Q("wait time per request", None, "days", "<=", research=SH1),
                   Q("downtime of shared assets", None, "%", "<=", research=SH1),
                   P("fees or funding published", "the need's baseline threshold")],
         safety=SHSAFE,
         verification="Representative loans or sessions, returns, incidents, actual costs and "
                      "maintenance observed.",
         evidence="Loan and session records, incidents, costs, maintenance.",
         unknowns=[U("Fill rate and wait time that count as predictable", "sets the criteria",
                     SH1),
                   U("Own, share or hire for actual requests", "decides the asset mix",
                     R(sh, "SHR-R2"))])
sh.level("improved",
         outcome="Measured utilisation and fulfilled demand justify the asset mix; fair "
                 "allocation, service continuity and replacement funding demonstrated.",
         demand="Recorded demand across all eligible users.",
         conditions="Periodic review over several periods.",
         capacity=[Q("utilisation in available hours", None, "%", research=SH1)],
         criteria=[Q("access disparity between user groups", None, "%", "<=",
                     research=R(sh, "SHR-R4")),
                   P("replacement funded for every asset in the portfolio", "the need's improved "
                     "threshold")],
         reliability=[Q("days per year without a usable asset for a recurring need", None, "days",
                        "<=", research=SH1)],
         safety=SHSAFE,
         verification="Periodic access and financial review, wait times, downtime, user feedback "
                      "and an asset replacement plan.",
         evidence="Access and financial reviews; replacement plan.",
         unknowns=[U("Costs, equity and obligations of each option", "decides the portfolio",
                     R(sh, "SHR-R4"))])
sh.node("SHR07", optional=False, note="Availability may be met by a regional rental provider.")
sh.node("SHR08", optional=False)
sh.node("SHR09", optional=False, note=IMPROVED_ONLY)

# ---- CM-CARE: every applicable individual need (4.4) -----------------------------------
ca = Fix("CM-CARE")
CA1 = T(ca, "QA1", ["CARE03", "CARE08", "CARE09"], "Care support reliability and carer workload",
        "For agreed routine support: what scheduling reliability, backup arrangement, referral "
        "response and carer workload count as adequate and safe, from community-based "
        "rehabilitation and care-quality guidance.",
        "The capacity, criteria and reliability of CM-CARE's three levels.",
        "A table of targets with sources and states; no personal data.",
        "Stop when WHO or national care guidance gives each value, or the sources reviewed give "
        "none.",
        inputs="WHO CBR 2010; existing services (CARE-R1); safeguarding and professional scope "
               "(CARE-R2).",
        acceptance="Targets cited or unknown; nothing clinical.", depends=["CARE-R1"])
NEEDS = ("household tasks", "childcare", "elder and disability support", "accessible facilities",
         "access to services and transport")
ca.set("care-needs", NEEDS, basis="Support needs within the map's boundary; each person's own "
       "needs, set with consent, select those that apply.")
ca.cover("CARE02", "care-needs", ["accessible facilities"])
ca.cover("CARE03", "care-needs", ["household tasks"])
ca.cover("CARE04", "care-needs", ["childcare"])
ca.cover("CARE05", "care-needs", ["elder and disability support"])
ca.cover("CARE06", "care-needs", ["access to services and transport"])
SUPPORT = PER("care-needs", Y("CARE02", "CARE03", "CARE04", "CARE05", "CARE06"))
CARER = IF("someone in the household gives unpaid care", "CARE08")
CASAFE = ("Non-clinical help only: no personal care, diagnosis, treatment, childcare premises, "
          "hoists or medical devices from generic AI outputs. Identifiable health, child or care "
          "records never enter public records or the research pipeline.")
ca.level("minimum",
         outcome="User-defined needs, consent, safe boundaries, contact and referral routes and "
                 "critical access barriers identified; urgent or specialist needs referred.",
         demand="The needs each person defines, with consent.",
         conditions="Under the person's control, with privacy kept.",
         capacity=[P("each person's urgent or specialist needs have a verified referral route",
                     "the need's minimum threshold")],
         criteria=[P("consent and boundaries agreed", "the need's minimum threshold"),
                   P("a safeguarding contact and reporting channel in place", "CARE07")],
         safety=CASAFE,
         verification="Review with consenting users; local service contacts and accessible routes "
                      "verified without disclosing sensitive details.",
         evidence="Consent and referral records, kept private.",
         unknowns=[U("Which local services and contacts exist", "sets the referral routes",
                     R(ca, "CARE-R1")),
                   U("Safeguarding and professional scope", "bounds the support",
                     R(ca, "CARE-R2"))])
ca.level("baseline",
         outcome="Agreed routine practical support available with appropriate competence, "
                 "safeguards, reliable scheduling and backup; unmet needs explicitly referred.",
         demand="Each person's agreed routine support needs.",
         conditions="Routine schedules, with backup for absence.",
         capacity=[Q("agreed tasks fulfilled", None, "%", research=CA1)],
         criteria=[Q("missed support visits", None, "per month", "<=", research=CA1),
                   P("every unmet need referred", "the need's baseline threshold")],
         reliability=[P("backup arranged for each routine support task", "the need's baseline "
                        "threshold")],
         safety=CASAFE,
         verification="Agreed service delivery observed; anonymised missed visits and user "
                      "feedback reviewed; qualified service interfaces verified.",
         evidence="Anonymised service, missed-visit and feedback records.",
         unknowns=[U("Scheduling reliability that counts as adequate", "sets the criteria", CA1)])
ca.level("improved",
         outcome="User-defined participation and independence improve where possible; carers have "
                 "manageable workload and respite, with safe continuity and funding.",
         demand="The people supported and their carers over time.",
         conditions="Sustained over several review periods.",
         capacity=[Q("user-defined participation outcomes met", None, "%",
                     research=R(ca, "CARE-R4"))],
         criteria=[Q("carer workload", None, "h/week", "<=", research=CA1),
                   P("respite available to every carer", "the need's improved threshold")],
         reliability=[Q("support continued through staff or volunteer absence", None, "%",
                        research=R(ca, "CARE-R4"))],
         safety=CASAFE,
         verification="User-led review against agreed outcomes; access and workload records; "
                      "independent safeguarding or service review as appropriate.",
         evidence="User-led review, workload records, independent review.",
         unknowns=[U("Workload and respite that count as manageable", "sets the criteria", CA1)])
ca.rule("baseline", "agreed routine support for each applicable need",
        A("CARE01", "CARE07", SUPPORT, CARER),
        note="Each need the person defines has support or a referral.")
ca.rule("improved", "user-defined outcomes", A("CARE01", "CARE07", SUPPORT, CARER, "CARE09"))
ca.node("CARE09", optional=False, note=IMPROVED_ONLY)

# ---- CM-LIVELIHOOD ----------------------------------------------------------------------
lv = Fix("CM-LIVELIHOOD")
LV1 = T(lv, "QA1", ["LIV04", "LIV07"], "Viability tests for a livelihood pilot",
        "What contribution, return on owner labour, cash reserve and replacement provision count "
        "as sustainable for a small rural producer or service, and how avoided purchases are "
        "valued, from small-enterprise and cooperative guidance.",
        "The baseline and improved criteria of CM-LIVELIHOOD.",
        "A table of tests with sources and states.",
        "Stop when small-enterprise guidance gives each test, or the sources reviewed give none.",
        inputs="Prices and costs for one candidate (LIV-R2); costing and cashflow worksheet "
               "(LIV-R3); ILO small-enterprise and cooperative guidance.",
        acceptance="Tests cited or unknown; no investment advice.", depends=["LIV-R3"])
LSAFE = ("No opportunity is a recommendation to buy machinery or evidence of revenue; no business "
         "structure or investment advice; private financial data stays out of public records.")
lv.level("minimum",
         outcome="A specific customer or household need, a feasible production route and initial "
                 "actual cost and demand evidence identified.",
         demand="A specific customer or household need and the substitute it uses.",
         conditions="Before any commitment.",
         capacity=[Q("credible demand per season", None, "units", research=R(lv, "LIV-R1"))],
         criteria=[P("demand evidenced by interviews or observed purchases", "the need's minimum "
                     "acceptance"),
                   P("a cost sheet with unresolved constraints visible", "the need's minimum "
                     "acceptance")],
         safety=LSAFE,
         verification="Demand interviews or observed purchases; prototype or service quote and "
                      "cost sheet.",
         evidence="Demand records, quote and cost sheet.",
         unknowns=[U("Which production candidates have real demand", "selects the candidate",
                     R(lv, "LIV-R1"))])
lv.level("baseline",
         outcome="A pilot produces acceptable outputs and actual sales or verified household "
                 "savings, with positive contribution after variable costs or a documented "
                 "subsidy or mission rationale.",
         demand="The pilot's customers, or the household's verified savings.",
         conditions="One pilot period with actual sales or savings.",
         capacity=[Q("delivered units per pilot period", None, "units",
                     research=R(lv, "LIV-R2"))],
         criteria=[P("positive contribution after variable costs, or a documented subsidy or "
                     "mission rationale", "the need's baseline threshold"),
                   P("outputs accepted by customers", "the need's baseline threshold"),
                   Q("return on owner labour", None, "per hour", research=LV1)],
         safety=LSAFE,
         verification="Delivered units, invoices and receipts, labour, waste, variable costs, "
                      "overhead and working capital reconciled; compliance verified.",
         evidence="Reconciled pilot records.",
         unknowns=[U("Prices and costs for the candidate", "sets the economics",
                     R(lv, "LIV-R2")),
                   U("Return on labour that counts as viable", "sets the criteria", LV1)])
lv.level("improved",
         outcome="Repeated periods show sustainable cashflow and labour economics, replacement "
                 "funding and manageable risk, or a funded public-benefit service model.",
         demand="Repeat customers over several trading or service periods.",
         conditions="Repeated periods, including seasonal gaps.",
         capacity=[Q("operating cash reserve relative to peak working capital", None, "%",
                     research=LV1)],
         criteria=[P("equipment replacement funded from surplus or a named funding source",
                     "the need's improved threshold"),
                   Q("share of sales from the largest customer", None, "%", "<=", research=LV1)],
         reliability=[Q("periods with positive operating cash", None, "%",
                        research=R(lv, "LIV-R4"))],
         safety=LSAFE,
         verification="Accounts, cash forecast, return and rework rates, owner labour, equipment "
                      "condition and demand concentration reviewed.",
         evidence="Accounts and cash forecast over repeated periods.",
         unknowns=[U("Measured pilot results", "confirm sustainability", R(lv, "LIV-R4"))])

# ---- CM-SKILLS ----------------------------------------------------------------------------
sk = Fix("CM-SKILLS")
SK1 = T(sk, "QA1", ["SKL03", "SKL06", "SKL07"], "Competence criteria for priority tasks",
        "For the priority tasks in the competency matrix: what observable performance, "
        "reassessment interval and supervision count as competent, and which tasks need an "
        "external credential where applied.",
        "The capacity and criteria of CM-SKILLS's three levels.",
        "A table by task with sources and states.",
        "Stop when manuals, vocational standards or licensing rules give each value, or the "
        "sources reviewed give none.",
        inputs="Competency needs (SKL-R1); task references and licensing (SKL-R2); manufacturer "
               "manuals.",
        acceptance="Criteria per task, cited or unknown.", depends=["SKL-R2"])
SKSAFE = ("Regulated work requires the external credential; AI-written training material is not an "
          "authoritative procedure without competent review; AC's library is not proof of "
          "competence.")
sk.level("minimum",
         outcome="Critical tasks have accessible procedures, prerequisites, hazards and named "
                 "sources of help; trainees know when to stop.",
         demand="The critical tasks in the competency matrix.",
         conditions="Before anyone does a critical task unsupervised.",
         capacity=[P("every critical task has an accessible procedure with prerequisites, hazards "
                     "and a source of help", "the need's minimum threshold")],
         criteria=[P("trainees demonstrate when to stop and refer", "the need's minimum "
                     "acceptance")],
         safety=SKSAFE,
         verification="Procedure walk-through, comprehension and safe referral demonstrated.",
         evidence="Walk-through and referral records.",
         unknowns=[U("Which tasks are critical and which need a credential", "sets the matrix",
                     R(sk, "SKL-R2"))])
sk.level("baseline",
         outcome="Selected users independently demonstrate defined non-regulated tasks under "
                 "suitable assessment, or hold the credentials regulated work requires.",
         demand="The selected users and their defined tasks.",
         conditions="Assessment with defect and safety checks.",
         capacity=[Q("priority tasks with at least one competent person", None, "%",
                     research=SK1)],
         criteria=[P("competence demonstrated against a reviewed rubric with assessor sign-off",
                     "the need's baseline acceptance"),
                   P("regulated tasks done only by holders of the required credential",
                     "the map's safety boundary")],
         safety=SKSAFE,
         verification="Practical task observed against a rubric with defect and safety checks and "
                      "assessor sign-off.",
         evidence="Rubric assessments and register entries.",
         unknowns=[U("Performance criteria per task", "sets the rubric", SK1),
                   U("A reviewed practical rubric", "tests the method", R(sk, "SKL-R3"))])
sk.level("improved",
         outcome="Skills transfer is repeatable across learners and maintainers; competence and "
                 "procedures stay current and succession gaps reduce.",
         demand="Learners and maintainers across successive cohorts.",
         conditions="Repeated cohorts and periodic reassessment.",
         capacity=[Q("priority tasks with a trained successor", None, "%", research=SK1)],
         criteria=[Q("reassessments passed", None, "%", research=SK1),
                   P("procedures reviewed after each change or incident", "the need's improved "
                     "threshold")],
         reliability=[Q("time to competence for a new learner", None, "h", "<=",
                        research=R(sk, "SKL-R4"))],
         safety=SKSAFE,
         verification="Independent reproduction, periodic reassessment, training outcomes and "
                      "succession review.",
         evidence="Reassessment and succession review records.",
         unknowns=[U("Whether teach-back reproduces competence", "confirms repeatability",
                     R(sk, "SKL-R4"))])
sk.text(users="Learners, mentors and maintainers.")

# ---- CM-MAINTENANCE -------------------------------------------------------------------------
mn = Fix("CM-MAINTENANCE")
MN1 = T(mn, "QA1", ["MNT03", "MNT06", "MNT08"],
        "Maintenance coverage, availability and renewal for critical assets",
        "For the critical asset classes: which tasks and intervals manufacturers or statutory "
        "inspections set, what availability and time to restore count as adequate, and how "
        "renewal is planned over the asset's life.",
        "The capacity, criteria and reliability of CM-MAINTENANCE's three levels.",
        "A table by asset class with sources and states.",
        "Stop when manuals, statutory rules or maintenance references give each value, or the "
        "sources reviewed give none.",
        inputs="Maintenance nodes across the maps (MNT-R1); manuals and intervals (MNT-R2); "
               "statutory inspection rules where applied.",
        acceptance="Values per asset class, cited or unknown.", depends=["MNT-R2"])
MNSAFE = ("No release with an unresolved critical defect; statutory work is mandatory regardless of "
          "cost; safe isolation before work; competent people for safety-critical repairs.")
mn.level("minimum",
         outcome="Critical assets identified, owner assigned, safe-use condition known and "
                 "defects escalated; essential instructions accessible.",
         demand="The critical assets of the households' services.",
         conditions="In use, with defects found by operators or inspection.",
         capacity=[P("every critical asset registered with an owner and safe-use condition",
                     "the need's minimum threshold")],
         criteria=[P("defective assets quarantined and escalated", "the need's minimum "
                     "acceptance"),
                   P("essential instructions accessible for every critical asset", "the need's "
                     "minimum threshold")],
         safety=MNSAFE,
         verification="Walkdown and register sample; quarantine and fault referral demonstrated.",
         evidence="Register sample, quarantine and referral records.",
         unknowns=[U("Which assets are critical", "sets coverage", R(mn, "MNT-R1"))])
mn.level("baseline",
         outcome="Tasks, intervals or triggers, competence, spares and fault response defined and "
                 "executed with records for selected critical assets.",
         demand="Selected critical assets and their maintenance tasks.",
         conditions="A season of operation.",
         capacity=[Q("critical assets with defined tasks, intervals and spares", None, "%",
                     research=MN1)],
         criteria=[Q("overdue critical maintenance tasks", None, "tasks", "<=", research=MN1),
                   P("restoration verified by a functional test or qualified release before "
                     "reuse", "MNT07")],
         reliability=[Q("time to restore a critical asset", None, "h", "<=", research=MN1)],
         safety=MNSAFE,
         verification="Completed work sampled against manufacturer or competent requirements; safe "
                      "restoration tested; overdue work recorded.",
         evidence="Work orders, task samples, restoration tests.",
         unknowns=[U("Manufacturer intervals for each asset class", "sets the tasks",
                     R(mn, "MNT-R2"))])
mn.level("improved",
         outcome="Failure and cost history drives maintenance and renewal decisions; critical "
                 "service availability improves without excessive maintenance.",
         demand="The critical assets over their service lives.",
         conditions="Several seasons of failure and cost history.",
         capacity=[Q("verified availability of critical services", None, "%", research=MN1)],
         criteria=[Q("maintenance cost relative to baseline at equal or better availability",
                     None, "%", "<=", research=R(mn, "MNT-R4")),
                   P("a renewal plan for every critical asset", "the need's improved threshold")],
         reliability=[Q("repeat faults per asset per year", None, "", "<=",
                        research=R(mn, "MNT-R4"))],
         safety=MNSAFE,
         verification="Failures, downtime and cost trended against baseline and service targets; "
                      "independent review of critical maintenance changes.",
         evidence="Failure, downtime and cost trends; review record.",
         unknowns=[U("Failure and downtime history", "drives renewal decisions",
                     R(mn, "MNT-R4"))])

# ---- CM-EXCHANGE ---------------------------------------------------------------------------
ex = Fix("CM-EXCHANGE")
EX1 = T(ex, "QA1", ["EXC03", "EXC05", "EXC08"], "Exchange service levels",
        "For recurring goods: what fill rate, on-time delivery, order-error and dispute rates "
        "count as predictable service, and what administrative time per order is proportionate, "
        "from retail, cooperative and procurement guidance.",
        "The capacity and criteria of CM-EXCHANGE's three levels.",
        "A table of service levels with sources and states.",
        "Stop when the sources give each value, or the sources reviewed give none.",
        inputs="Recurring goods and suppliers (EXC-R1); individual, regional or group purchase "
               "(EXC-R2).",
        acceptance="Values cited or unknown.", depends=["EXC-R1"])
EXSAFE = ("Personal information protected; no unsecured informal credit or pooled funds without "
          "controls; consumer, tax and food rules apply where applied.")
ex.level("minimum",
         outcome="Identified counterparties, goods or services, agreed terms and lawful "
                 "settlement; records of delivery and payment.",
         demand="The goods or services agreed between identified counterparties.",
         conditions="One transaction from agreement to fulfilment.",
         capacity=[P("one transaction traced from agreement to fulfilment", "the need's minimum "
                     "acceptance")],
         criteria=[P("settlement lawful and recorded", "the need's minimum threshold"),
                   P("a dispute and refund route available", "the need's minimum acceptance")],
         safety=EXSAFE,
         verification="One actual transaction traced from agreement to fulfilment, including the "
                      "dispute and refund route.",
         evidence="Agreement, delivery and payment records.",
         unknowns=[U("Which recurring goods and suppliers exist", "sets demand",
                     R(ex, "EXC-R1"))])
ex.level("baseline",
         outcome="Repeat orders and aggregated purchases fulfilled with predictable availability, "
                 "quality, cost and traceability.",
         demand="Repeat orders and aggregated purchases.",
         conditions="A representative period of orders.",
         capacity=[Q("demand fill rate", None, "%", research=EX1)],
         criteria=[Q("on-time and complete deliveries", None, "%", research=EX1),
                   Q("order errors", None, "%", "<=", research=EX1),
                   P("every order traceable from order to settlement", "the need's baseline "
                     "threshold")],
         safety=EXSAFE,
         verification="Completed orders sampled; stock and receipts reconciled; shortages and late "
                      "deliveries measured.",
         evidence="Order sample and reconciliation.",
         unknowns=[U("Service levels that count as predictable", "sets the criteria", EX1),
                   U("Applicable sales, consumer, tax and food rules", "bounds the exchange",
                     R(ex, "EXC-R4"))])
ex.level("improved",
         outcome="Shared procurement or coordinated selling improves net value and access without "
                 "undue administrative burden or market concentration.",
         demand="Shared procurement or coordinated selling among participants.",
         conditions="Comparable periods before and after.",
         capacity=[Q("net delivered cost relative to individual purchase", None, "%", "<",
                     research=R(ex, "EXC-R2"))],
         criteria=[Q("administrative time per order", None, "min", "<=", research=EX1),
                   Q("share of supply from the largest supplier", None, "%", "<=", research=EX1)],
         safety=EXSAFE,
         verification="Delivered cost and service quality compared before and after; margins, "
                      "losses, time and participant outcomes reviewed.",
         evidence="Before-and-after cost and service records.",
         unknowns=[U("Individual, regional or group purchase", "decides the route",
                     R(ex, "EXC-R2"))])
ex.node("EXC04", optional=False, note="Traceability is part of the baseline.")
ex.node("EXC08", optional=False, note=IMPROVED_ONLY)

# ---- CM-GOVERNANCE -------------------------------------------------------------------------
gv = Fix("CM-GOVERNANCE")
GV1 = T(gv, "QA1", ["GOV05", "GOV08", "GOV09"], "Proportionate controls for a small shared group",
        "What decision records, financial controls (approval limits, reconciliation interval, "
        "reserves), reporting and succession arrangements are proportionate for a small shared "
        "asset or service group, from cooperative guidance and applicable law where applied.",
        "The criteria of CM-GOVERNANCE's baseline and improved levels.",
        "A table of controls with sources and states.",
        "Stop when cooperative guidance or the applicable law gives each control, or the sources "
        "reviewed give none.",
        inputs="ILO Start.Coop, My.Coop and cooperative training; lawful organisational options "
               "(GOV-R2).",
        acceptance="Controls cited or unknown; not legal advice.", depends=["GOV-R2"])
GVSAFE = ("Not legal advice: legal, tax, liability and insurance advice from competent advisers; "
          "confidential member finances and personal data stay private.")
gv.level("minimum",
         outcome="Purpose, asset ownership, participants, decision-makers, responsibilities, basic "
                 "financial rules and exit terms agreed before shared commitments.",
         demand="The participants of a real shared asset or service group.",
         conditions="Before any shared commitment.",
         capacity=[P("purpose, ownership, participants, authority, financial rules and exit terms "
                     "agreed in writing", "the need's minimum threshold")],
         criteria=[P("legal and insurance issues verified or listed as unresolved", "the need's "
                     "minimum acceptance")],
         safety=GVSAFE,
         verification="Agreement reviewed by participants; owners, permissions and unresolved "
                      "legal and insurance issues verified.",
         evidence="Reviewed agreement; ownership and permissions record.",
         unknowns=[U("Lawful organisational options where applied", "decides the structure",
                     R(gv, "GOV-R2"))])
gv.level("baseline",
         outcome="A suitable legal or operating structure, transparent decisions and accounts, "
                 "controlled commitments, a complaint process and risk management are working.",
         demand="The group's decisions, money and commitments.",
         conditions="Regular operation.",
         capacity=[P("a suitable legal or operating structure in place", "the need's baseline "
                     "threshold")],
         criteria=[P("decisions recorded with documented authority", "the need's baseline "
                     "threshold"),
                   Q("interval between account reconciliations", None, "days", "<=",
                     research=GV1),
                   P("a complaint process in use", "the need's baseline threshold")],
         safety=GVSAFE,
         verification="Decisions and transactions sampled; records reconciled; legal and insurance "
                      "obligations and members' access to information verified.",
         evidence="Sampled decisions, reconciled accounts, obligations record.",
         unknowns=[U("Controls proportionate to the group", "sets the criteria", GV1)])
gv.level("improved",
         outcome="Repeated periods show fair participation, financial continuity, succession and "
                 "effective oversight; rules change through agreed processes.",
         demand="The group over repeated operating periods.",
         conditions="Several periods, including role changes.",
         capacity=[Q("roles with a named successor", None, "%", research=GV1)],
         criteria=[P("reserves cover obligations and planned asset replacement", "the need's "
                     "improved threshold"),
                   P("rules changed only through the agreed process", "the need's improved "
                     "threshold")],
         reliability=[Q("overdue obligations", None, "", "<=", research=GV1)],
         safety=GVSAFE,
         verification="Independent or member-authorised review; financial and service outcomes; "
                      "dispute resolution and succession tested.",
         evidence="Review report; succession and resolution test records.",
         unknowns=[U("Whether decisions and accounts hold up in a test", "confirms the controls",
                     R(gv, "GOV-R4"))])
gv.rule("minimum", "agreed before shared commitments",
        A("GOV01", "GOV02", "GOV03", "GOV04", "GOV05", "GOV09"),
        note="At this level GOV05 and GOV09 are agreed rules (basic finances, exit terms), not "
             "working controls.")
gv.node("GOV08", optional=False)
gv.node("GOV09", optional=False, note="Exit terms agreed at the minimum level; succession and "
                                      "closure planned at the improved level.")
