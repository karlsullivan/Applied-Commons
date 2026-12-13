"""Corrections to the wave 1 maps: workshop, electrical, thermal, preservation,
timber, sanitation."""
from qa_common import A, IF, NA, P, PER, Q, U, Y, Fix, T  # noqa: F401

# ---- CM-WORKSHOP ------------------------------------------------------------------
ws = Fix("CM-WORKSHOP")
WSB = "map:CM-WORKSHOP:WS-R1"   # the job basket (field work)
WSM = "map:CM-WORKSHOP:WS-R6"   # measurement needs of the basket
WS1 = T(ws, "QA1", ["W09", "W11", "W12"], "Workshop service targets for the job basket",
        "For the recorded job basket: what share must be done locally, what lead time and "
        "repair success count as an adequate service, and what conformity and rework rates "
        "repeatable production must meet.",
        "The capacity and criteria of CM-WORKSHOP's three levels.",
        "A table of targets per level with sources and states.",
        "Stop when small-workshop or repair-service references give each value, or the sources "
        "reviewed give none.",
        inputs="WS-R1 job basket; WS-R6 measurement needs; ILO WISE.",
        acceptance="Targets tied to basket jobs, each cited or unknown.", depends=[WSB, WSM])
WSAFE = ("Safety-critical repairs (load-bearing, lifting, pressure, electrical) go to competent "
         "specialists; machine guarding, dust, fire and ventilation controls before use.")
ws.level("minimum",
         outcome="Safe hand-tool work, workholding, measurement, sharpening and routine repairs; "
                 "dangerous or out-of-scope work referred out.",
         demand="The households' routine repair jobs, from the job basket.",
         conditions="Hand tools at least; power only for powered routes.",
         capacity=[Q("share of basket repair jobs done locally", None, "%", research=WS1)],
         criteria=[P("each repair measured and documented", "AC-proposed"),
                   Q("repair success rate", None, "%", research=WS1)],
         safety=WSAFE,
         verification="A measured, documented simple repair and a basic timber assembly; "
                      "inspection of the workstation and safe-use arrangements.",
         evidence="Job records with measurements; inspection checklist.",
         unknowns=[U("Which jobs the households actually need", "sets the basket", WSB)])
ws.level("baseline",
         outcome="Common timber fabrication, non-safety-critical metal repairs and repeatable "
                 "assemblies done locally; specialist operations obtained when needed.",
         demand="The recorded job basket, including jobs routed to regional specialists.",
         conditions="A shared workshop with power for the powered routes; regional services for "
                    "machining and qualified welding.",
         capacity=[Q("share of the basket fulfilled (locally or by a specialist)", None, "%",
                     research=WS1),
                   Q("median lead time per job", None, "days", "<=", research=WS1)],
         criteria=[Q("parts within the drawing's tolerance", None, "%", research=WSM),
                   Q("jobs needing rework", None, "%", "<=", research=WS1)],
         safety=WSAFE,
         verification="A representative basket of jobs completed from drawings with acceptance "
                      "criteria; time, cost, fit and rework recorded.",
         evidence="Basket job records.",
         unknowns=[U("Lead time and rework that count as adequate", "sets the targets", WS1)])
ws.level("improved",
         outcome="Interchangeable parts or assemblies produced repeatably within specified "
                 "tolerances, sustaining a repair-to-production service.",
         demand="Repeat parts and assemblies from the basket.",
         conditions="Controlled drawings and revisions; independent checks.",
         capacity=[Q("repeat units per month", None, "units", research=WS1)],
         criteria=[Q("repeat units within tolerance", None, "%", research=WSM),
                   Q("defect rate", None, "%", "<=", research=WS1)],
         safety=WSAFE,
         verification="Repeat builds with independent fit and function checks; lead time, "
                      "defect rate, net value and external dependency measured.",
         evidence="Repeat build records and independent check reports.",
         unknowns=[U("Tolerances each repeat part must hold", "sets the criteria", WSM)])
ws.text(bottlenecks=["no representative job basket recorded yet",
                     "electrical capacity at the workshop not yet verified"])

# ---- CM-ELECTRIC: backup in the gates; energy apart from peak power (4.4) ----------
el = Fix("CM-ELECTRIC")
ELL = "map:CM-ELECTRIC:EL-R1"   # load inventory and a logged winter month
ELC = "map:CM-ELECTRIC:EL-R5"   # critical-load hierarchy
EL1 = T(el, "QA1", ["E04", "E08"], "Backup duration and restore targets for critical loads",
        "For the agreed critical loads: how many hours of backup the minimum outage plan and the "
        "baseline backup route must cover, and what time to restore service counts as "
        "resilient.",
        "The backup and restore targets of CM-ELECTRIC.",
        "A table of durations and restore times with sources and states.",
        "Stop when grid-operator or national guidance on outage durations gives values, or the "
        "sources reviewed give none.",
        inputs="EL-R1 measured profile; EL-R5 critical-load hierarchy; grid operator outage data.",
        acceptance="Durations tied to named critical loads, cited or unknown.", depends=[ELL, ELC])
ESAFE = ("Electrical design, installation and verification are qualified work under local "
         "rules; no cable, earthing or protection values are given here. No backfeed.")
MTF = "esmap-mtf-2015"
el.level("minimum",
         outcome="Defined essential loads served safely under normal conditions, with an outage "
                 "plan.",
         demand="The essential loads in the load inventory.",
         conditions="Normal supply; an outage plan for the essential loads.",
         capacity=[Q("energy for essential loads", None, "kWh/day", research=ELL,
                     note="Reference only: MTF Tier 1 is at least 12 Wh a day"),
                   Q("peak simultaneous demand of essential loads", None, "kW", research=ELL,
                     note="Reference only: MTF Tier 1 is at least 3 W")],
         criteria=[P("installation verified by a qualified person", "local electrical rules"),
                   P("outage plan exercised", "the need's minimum threshold")],
         safety=ESAFE,
         verification="Load inventory, measured power and operating duration, qualified "
                       "electrical verification, contingency exercise.",
         evidence="Load inventory, measurements, verification record, exercise record.",
         unknowns=[U("The essential loads and their energy and peak demand", "sets capacity",
                     ELL)],
         note="MTF tiers (ESMAP 2015) are references, not targets, and no substitute for local "
              "electrical law.")
el.level("baseline",
         outcome="Normal loads and selected productive tools served without unsafe overloads; a "
                 "documented backup route covers the chosen critical-load duty.",
         demand="Normal household loads, the workshop's selected tools, and the agreed critical "
                "loads.",
         conditions="All seasons, including the winter peak; one documented backup route.",
         capacity=[Q("energy for normal loads", None, "kWh/day", research=ELL,
                     note="Reference only: MTF Tier 3 is at least 1 kWh a day"),
                   Q("peak simultaneous demand including tool starting surges", None, "kVA",
                     research=ELL, note="Reference only: MTF Tier 3 is at least 200 W"),
                   Q("backup duration for the critical loads", None, "h", research=EL1)],
         criteria=[Q("service interruptions per year", None, "", "<=", research=EL1),
                   P("backup route transfer tested without backfeed", "the need's baseline "
                     "threshold")],
         safety=ESAFE,
         verification="Delivered kWh, peak demand, interruptions, power quality, backup test and "
                      "costs recorded.",
         evidence="Metering log, backup test record, verification record.",
         unknowns=[U("Backup duration for the critical-load duty", "sets backup capacity", EL1),
                   U("Which loads are critical", "sets the backup duty", ELC)])
el.level("improved",
         outcome="Critical services survive the specified disruption; lower lifecycle cost or "
                 "dependence shown without reducing safety or service.",
         demand="The agreed critical loads through the specified disruption.",
         conditions="A specified outage, including a winter outage.",
         capacity=[Q("critical-load energy through the specified disruption", None, "kWh",
                     research=EL1, note="Reference only: MTF Tier 5 is at least 8.2 kWh a day")],
         criteria=[Q("lifecycle cost relative to grid-only service", None, "%", "<=",
                     research="map:CM-ELECTRIC:EL-R3")],
         reliability=[Q("time to restore critical loads", None, "min", "<=", research=EL1)],
         safety=ESAFE,
         verification="Controlled outage, transfer and recovery test; seasonal generation and load "
                      "measurements; lifecycle sensitivity analysis.",
         evidence="Outage test record, seasonal logs, lifecycle analysis.",
         unknowns=[U("The disruption to design for", "sets the improved targets", EL1),
                   U("Grid upgrade, generation or shared tools for the profile", "sets the "
                     "route", "map:CM-ELECTRIC:EL-R3")])
SUPPLY = Y("E02", "E03")
el.rule("minimum", "essential loads served safely, with an outage plan",
        A("E01", SUPPLY, "E05", "E06", "E08"), note="E08 limited to the outage plan.")
el.rule("baseline", "normal service with a backup route",
        A("E01", SUPPLY, "E04", "E05", "E06", "E08",
          IF("measured peak demand exceeds the confirmed supply capacity", "E07")))
el.rule("improved", "resilient service",
        A("E01", SUPPLY, "E04", "E05", "E06", "E08",
          IF("measured peak demand exceeds the confirmed supply capacity", "E07")),
        note="Differs from baseline in the disruption survived and the restore time.")
el.text(bottlenecks=["connection capacity and earthing not yet verified", "no measured load profile"],
        users="Households: domestic, water-supply, workshop and outbuilding loads, and shared "
              "productive machines.")

# ---- CM-THERMAL: ventilation and thermal outcomes, technology-neutral (4.4) --------
th = Fix("CM-THERMAL")
TH1 = T(th, "QA1", ["H04", "H07", "H08"], "Indoor air, humidity and summer temperature targets",
        "What ventilation rate per person (or CO2 proxy), relative humidity range and summer "
        "indoor temperature limit apply to dwellings in temperate and cold climates, from health "
        "or building guidance, independent of the ventilation technology.",
        "The ventilation, moisture and overheating criteria of CM-THERMAL.",
        "A table of targets with sources and states.",
        "Stop when WHO or national building guidance gives each value, or the sources reviewed "
        "give none.",
        inputs="WHO 2018 housing and health; WHO 2009 dampness and mould; national building "
               "guidance where applied; TH-R4.",
        acceptance="Each target cited or unknown; none depends on a particular system.",
        depends=["map:CM-THERMAL:TH-R4"])
WHO18 = "who-housing-health-2018"
TSAFE = ("Structural, combustion, chimney, electrical and pressure work needs qualified review; "
         "a building is not sealed without resolving ventilation and combustion air.")
TEMP = Q("indoor temperature in occupied rooms in the cold season", 18, "°C", ">=", "evidenced",
         WHO18, basis="WHO 2018 general-population reference for temperate and cold climates",
         note="higher may be needed for vulnerable people")
VENT = Q("ventilation in occupied rooms", None, "l/s per person", research=TH1,
         note="CO2 is a proxy only")
th.level("minimum",
         outcome="Weatherproof, safe occupied space with adequate ventilation and protection "
                 "against dangerous cold and heat.",
         demand="The occupants, including vulnerable people who need warmer conditions.",
         conditions="Representative cold and hot weather.",
         capacity=[TEMP],
         criteria=[VENT, P("no hazard from combustion appliances (CO alarm, flue checked)",
                           "the map's safety boundary")],
         safety=TSAFE,
         verification="Envelope and hazards inspected; indoor conditions logged in representative "
                      "weather; applicable health and building requirements checked.",
         evidence="Inspection record, temperature and CO2 logs.",
         unknowns=[U("Ventilation rate and summer limit", "complete the criteria", TH1)])
th.level("baseline",
         outcome="The agreed occupied temperature and ventilation achieved through the seasons; "
                 "moisture sources controlled; no persistent damp or mould.",
         demand="The occupants in each occupied room.",
         conditions="Representative seasons, including the coldest and wettest periods.",
         capacity=[TEMP, Q("occupied hours within the agreed temperature range", None, "%",
                           research=TH1)],
         criteria=[VENT, Q("relative humidity in occupied rooms", None, "%", "<=", research=TH1),
                   P("no persistent dampness or mould", "WHO 2009: persistent dampness and "
                     "microbial growth avoided or minimised", source="who-dampness-mould-2009",
                     state="evidenced")],
         safety=TSAFE,
         verification="Seasonal temperature and RH logs; moisture inspection; ventilation and "
                      "heating performance tests appropriate to the building.",
         evidence="A year of logs and inspection records.",
         unknowns=[U("Humidity range and agreed temperature range", "complete the criteria",
                     TH1)])
th.level("improved",
         outcome="The same or better healthy indoor service with demonstrably lower "
                 "weather-normalised energy use, cost and downtime.",
         demand="The occupants.",
         conditions="Weather-normalised over comparable seasons.",
         capacity=[TEMP],
         criteria=[Q("weather-normalised heating energy per floor area", None, "kWh/m²a", "<=",
                     research="map:CM-THERMAL:TH-R3",
                     note="Reference only: Passive House is 15 kWh/m²a for new building"),
                   VENT],
         reliability=[Q("recovery time to the agreed temperature after an outage", None, "h",
                        "<=", research=TH1)],
         safety=TSAFE,
         verification="Energy before and after with occupancy, weather and service conditions "
                      "documented; checked for unintended moisture or air-quality effects.",
         evidence="Energy, weather and indoor logs for the comparison periods.",
         unknowns=[U("Heat loss and the heat-source comparison", "sets the energy target",
                     "map:CM-THERMAL:TH-R3")])
INSUL = IF("the heat-loss assessment shows insulation or airtightness work is needed", "H03")
HOT = IF("the assessment shows a summer overheating risk", "H07")
th.rule("baseline", "warm and dry through the seasons",
        A("H01", "H02", INSUL, "H04", "H05", HOT, "H08"))
th.rule("improved", "lower energy, same health",
        A("H01", "H02", INSUL, "H04", "H05", HOT, "H08",
          IF("heat is produced at other times or places than it is used", "H06")))
th.text(bottlenecks=["no condition survey of the occupied building", "heat-loss estimate not made"])

# ---- CM-PRESERVE: the food basket, not one method (4.4, 4.5) ----------------------
pr = Fix("CM-PRESERVE")
PRI = "map:CM-PRESERVE:PR-R2"   # seasonal inventory and food basket
PR1 = T(pr, "QA1", ["P01", "P10"], "Storage losses and usable output targets by commodity",
        "For each food group of the basket: what storage loss over the intended period is "
        "achievable by each route, and how usable kg-months, energy and labour per usable kg "
        "are measured.",
        "The baseline and improved targets of CM-PRESERVE.",
        "A table by food group and route: loss, period, energy, labour, source, state.",
        "Stop when extension or research sources give loss figures per group, or the sources "
        "reviewed give none.",
        inputs="UMaine #4135; NCHFP; PR-R3 Nordic and Baltic storage measurements; PR-R2 basket.",
        acceptance="Figures per food group and route, cited or unknown.",
        depends=[PRI, "map:CM-PRESERVE:PR-R3"])
BASKET = ("grains and pulses", "roots and tubers", "cabbages and hardy vegetables",
          "apples and pears", "berries and soft fruit", "leafy and tender vegetables",
          "meat and fish", "milk and dairy", "eggs")
pr.set("food-basket", BASKET, basis="Food groups of a household basket; the household's own "
       "basket (PR-R2) selects the members that apply.")
pr.cover("P03", "food-basket", ["grains and pulses"])
pr.cover("P04", "food-basket", ["roots and tubers", "cabbages and hardy vegetables",
                                "apples and pears"])
pr.cover("P05", "food-basket", ["berries and soft fruit", "leafy and tender vegetables",
                                "meat and fish", "milk and dairy", "eggs"])
pr.cover("P06", "food-basket", ["grains and pulses", "apples and pears", "berries and soft fruit"])
pr.cover("P07", "food-basket", ["cabbages and hardy vegetables"])
pr.cover("P08", "food-basket", ["apples and pears", "berries and soft fruit",
                                "leafy and tender vegetables", "meat and fish"])
ROUTES = Y("P03", "P04", "P05", "P06", "P07", "P08")
PSAFE = ("No canning schedules are invented; low-acid foods only by tested pressure-canning "
         "procedures; unsafe batches identified and discarded. Sale requires food-business "
         "compliance where applied.")
FRIDGE = Q("refrigerated food temperature", 4, "°C", "<=", "evidenced", "fda-storing-food-safely",
           basis="US FDA")
FROZEN = Q("frozen food temperature", -18, "°C", "<=", "evidenced", "fda-storing-food-safely",
           basis="US FDA")
pr.level("minimum",
         outcome="A safe, commodity-appropriate storage route for selected staple and perishable "
                 "foods; unsafe batches identified and discarded.",
         demand="The foods the household selects.",
         conditions="The storage period of each selected food.",
         capacity=[Q("usable kg-months stored", None, "kg-months", research=PRI)],
         criteria=[FRIDGE, FROZEN,
                   P("low-acid foods canned only by tested pressure-canning procedures",
                     "USDA 2015", source="usda-home-canning-2015", state="evidenced")],
         safety=PSAFE,
         verification="Product, conditions, batch, validated procedure where needed, inspection "
                      "and discard rules recorded.",
         evidence="Batch and storage records.",
         unknowns=[U("Which foods the household stores", "selects the foods", PRI)])
pr.level("baseline",
         outcome="A seasonal storage and processing plan meets the household's food basket with "
                 "validated methods and monitored storage.",
         demand="Every food group of the household's basket, for its storage period.",
         conditions="Through the year, including the storage season's temperature swings.",
         capacity=[Q("usable kg-months stored against the basket", None, "kg-months",
                     research=PRI)],
         criteria=[FRIDGE, FROZEN,
                   P("each commodity held at its storage conditions", "UMaine Extension #4135 by "
                     "commodity (for example potatoes 3-4 °C at 90-95% RH)",
                     source="umaine-4135-storage", state="evidenced"),
                   Q("storage loss by food group", None, "%", "<=", research=PR1)],
         safety=PSAFE,
         verification="Harvest input, usable output, spoilage, inventory and storage performance "
                      "measured through the intended period.",
         evidence="Inventory, storage logs and loss records for each food group.",
         unknowns=[U("Losses each route achieves per food group", "sets the targets", PR1),
                   U("Tested procedures for the basket", "decides the canning and "
                     "fermentation routes", "map:CM-PRESERVE:PR-R5")])
pr.level("improved",
         outcome="Lower seasonal losses, cost or energy per usable kg; repeatable, traceable "
                 "batches suitable for their use or for lawful sale.",
         demand="The household's basket, and any products for sale.",
         conditions="Through the year.",
         capacity=[Q("usable kg-months stored against the basket", None, "kg-months",
                     research=PRI)],
         criteria=[Q("loss per usable kg relative to baseline", None, "%", "<", research=PR1),
                   Q("energy per usable kg", None, "kWh/kg", "<=",
                     research="map:CM-PRESERVE:PR-R4"),
                   P("every batch traceable", "the need's improved threshold")],
         safety=PSAFE,
         verification="Matched products and conditions compared; yields, energy, labour and "
                      "quality measured; food-business requirements met where products are sold.",
         evidence="Matched comparison records; batch traceability records.",
         unknowns=[U("Drying or freezing on lifecycle cost", "decides routes",
                     "map:CM-PRESERVE:PR-R4"),
                   U("Requirements for selling food where applied", "decides sale",
                     "map:CM-PRESERVE:PR-R6")])
pr.rule("baseline", "the whole food basket through the year",
        A("P01", "P02", PER("food-basket", ROUTES), "P09", "P10"),
        note="Each food group the household stores needs a route that covers it.")
pr.rule("improved", "lower losses, traceable batches",
        A("P01", "P02", PER("food-basket", ROUTES), "P09", "P10"))
pr.text(bottlenecks=["no seasonal inventory or food basket defined",
                     "no measured passive-storage performance in a cold climate"])

# ---- CM-TIMBER ----------------------------------------------------------------------
ti = Fix("CM-TIMBER")
TI1 = T(ti, "QA1", ["T04", "T05", "T06"], "Yield, moisture and defect targets for timber stock",
        "For defined non-structural uses: what target moisture content, conversion yield from "
        "log to accepted stock, and reject rate are achievable and appropriate, by species group "
        "and drying route.",
        "The baseline and improved criteria of CM-TIMBER.",
        "A table by use and route with sources and states.",
        "Stop when forest-products references give the values, or the sources reviewed give none.",
        inputs="USDA FPL air drying (TI-R1); milling routes (TI-R3); the resource inventory (TI-R2).",
        acceptance="Values per use and route, cited or unknown; no strength grade assigned.",
        depends=["map:CM-TIMBER:TI-R1"])
TISAFE = ("Felling, extraction and sawmilling are hazardous qualified work; no strength grade "
          "is assigned by AI; structural use only with recognised grading and approvals.")
ti.level("minimum",
         outcome="Identified, suitable timber stock for simple non-structural products, handled "
                 "and stored safely.",
         demand="The non-structural products the households need.",
         conditions="Bought or available dry stock.",
         capacity=[Q("usable stock available", None, "m³", research="map:CM-TIMBER:TI-R2")],
         criteria=[P("source, species and condition recorded", "the need's minimum threshold"),
                   Q("moisture content for indoor use", None, "%", "<=", research=TI1)],
         safety=TISAFE,
         verification="Source, condition, dimensions and suitability verified; a simple item "
                      "built and inspected.",
         evidence="Stock record and inspection of the item.",
         unknowns=[U("Moisture targets per use", "completes the criteria", TI1)])
ti.level("baseline",
         outcome="Selected logs or bought rough timber converted, dried and graded for defined "
                 "non-structural uses, with measured yield and moisture.",
         demand="The defined non-structural uses.",
         conditions="Own logs, bought logs or rough stock; drying through the seasons.",
         capacity=[Q("accepted stock per batch", None, "m³", research=TI1)],
         criteria=[Q("conversion yield, log to accepted stock", None, "%", research=TI1),
                   Q("moisture content at use", None, "%", "<=", research=TI1),
                   Q("rejects and defects", None, "%", "<=", research=TI1)],
         safety=TISAFE,
         verification="Log or rough stock tracked to accepted product: moisture measurements, "
                      "defects and cost.",
         evidence="Batch records with moisture readings.",
         unknowns=[U("Yield and moisture targets", "sets the criteria", TI1),
                   U("Milling route: own, mobile or regional", "decides the condition on T04",
                     "map:CM-TIMBER:TI-R3")])
ti.level("improved",
         outcome="A repeatable timber-to-product route with lower waste or external dependency "
                 "and validated quality.",
         demand="Repeat products from local timber.",
         conditions="Multiple batches across seasons.",
         capacity=[Q("accepted stock per year", None, "m³", research=TI1)],
         criteria=[Q("waste relative to baseline", None, "%", "<", research=TI1),
                   P("quality checked independently", "the need's improved threshold")],
         safety=TISAFE,
         verification="Multiple batches across seasons, independent quality checks, measured "
                      "yield, cost and accepted service.",
         evidence="Batch records and independent check reports.",
         unknowns=[U("Structural grading route", "decides structural use",
                     "map:CM-TIMBER:TI-R5")])
OWN = [IF("own logs are harvested", "T02"),
       IF("logs are sawn locally rather than bought as rough stock", "T04"),
       IF("own or rough stock is dried locally", "T05")]
ti.rule("baseline", "own logs or rough stock", A("T01", "T03", *OWN, "T06", "T07", "T08", "T09"),
        note="Outsourcing milling or drying is valid; the conditions name when each applies.")
ti.rule("improved", "repeatable, lower waste", A("T01", "T03", *OWN, "T06", "T07", "T08", "T09"))
ti.text(bottlenecks=["species, volume and rights of the woodland not yet verified",
                     "no measured drying batch"])

# ---- CM-SANITATION: complete pathways per waste stream (section 14) ----------------
sa = Fix("CM-SANITATION")
SA1 = T(sa, "QA1", ["S02", "S06"], "Sanitation service and treatment targets",
        "How many users per toilet, which treatment performance (pathogen reduction, storage "
        "time) and which testing apply to the household's streams under the applicable rules.",
        "The capacity and criteria of CM-SANITATION.",
        "A table of targets with sources and states.",
        "Stop when WHO and the applicable rules give each value, or the sources reviewed give "
        "none.",
        inputs="WHO 2018 sanitation and health guidelines; WHO sanitation safety planning; "
               "SA-R1 approval route.",
        acceptance="Each target cited or unknown; local rules take precedence.",
        depends=["map:CM-SANITATION:SA-R1"])
STREAMS = ("faeces and urine", "greywater", "animal manure", "clean organic waste")
sa.set("waste-streams", STREAMS, basis="The streams the map's boundary distinguishes.")
sa.cover("S04", "waste-streams", STREAMS)
sa.cover("S05", "waste-streams", ["faeces and urine", "greywater"])
sa.cover("S06", "waste-streams", ["faeces and urine"])
sa.cover("S07", "waste-streams", ["faeces and urine", "greywater"])
sa.cover("S08", "waste-streams", ["animal manure", "clean organic waste"])
STREAM = PER("waste-streams", A("S04", Y("S05", "S06", "S07", "S08")))
SSAFE = ("No dimensioning, setbacks or effluent targets from assumptions; local rules govern. "
         "Recovery of human-derived nutrients needs validated treatment, testing, independent "
         "review and authorisation.")
sa.level("minimum",
         outcome="An accessible hygienic toilet and handwashing; no uncontrolled exposure or "
                 "discharge; a safe management route identified for collected waste.",
         demand="Every user, including people with limited mobility.",
         conditions="All year, including frost.",
         capacity=[Q("users per toilet", None, "users", "<=", research=SA1)],
         criteria=[P("handwashing with soap and water at the toilet", "WHO 2018",
                     source="who-gsh-2018", state="evidenced"),
                   Q("distance from toilet containment to water sources", None, "m", ">=",
                     research="map:CM-SANITATION:SA-R1",
                     note="Emergency-context reference: 30 m unless lined (FSM TWiG 2021); local "
                          "rules govern")],
         safety=SSAFE,
         verification="Sanitation chain, hygiene, accessibility and failure modes inspected; the "
                      "responsible service provider and permitted endpoint identified.",
         evidence="Inspection record naming the provider and endpoint.",
         unknowns=[U("The applicable approval route and setbacks", "sets the criteria",
                     "map:CM-SANITATION:SA-R1")])
sa.level("baseline",
         outcome="Every selected waste stream managed through approved containment, treatment "
                 "or authorised removal; drinking water protected; maintenance demonstrated.",
         demand="Each waste stream the household produces.",
         conditions="All year, including frost and high groundwater.",
         capacity=[Q("volume by stream", None, "l/day", research="map:CM-SANITATION:SA-R2")],
         criteria=[P("safely managed as defined by JMP SDG 6.2.1", "the reference definition",
                     source="jmp-sdg621-metadata-2021", state="evidenced"),
                   Q("treatment performance for faeces and sludge", None, "", research=SA1)],
         safety=SSAFE,
         verification="Sanitation safety plan, site-specific approval and operational checks; "
                      "records of collection, treatment and disposal through a winter.",
         evidence="Safety plan, approval, collection and disposal records.",
         unknowns=[U("Treatment performance and testing required", "completes the criteria",
                     SA1),
                   U("Cold-climate options", "decides routes", "map:CM-SANITATION:SA-R3")])
sa.level("improved",
         outcome="Safe, lawful reuse of eligible nutrients and materials reduces external inputs "
                 "or waste handling without increasing exposure, pollution or disease risk.",
         demand="The eligible streams.",
         conditions="Validated treatment and authorised end use.",
         capacity=[Q("nutrients recovered and lawfully reused", None, "kg/year",
                     research="map:CM-SANITATION:SA-R4")],
         criteria=[P("end use authorised", "the need's improved threshold"),
                   Q("pathogen reduction before reuse", None, "", research=SA1)],
         safety=SSAFE,
         verification="Validated treatment and end-use risk controls, testing, nutrient balance, "
                      "independent review and authorisation.",
         evidence="Test results, nutrient balance, review and authorisation.",
         unknowns=[U("Which recovery is lawful where applied", "decides reuse",
                     "map:CM-SANITATION:SA-R4")])
sa.rule("baseline", "every stream managed safely", A("S01", "S02", "S03", "S09", STREAM),
        note="Each stream is contained and then treated, removed, disposed of lawfully or "
             "recovered.")
sa.rule("improved", "safe, lawful nutrient recovery",
        A("S01", "S02", "S03", "S06", "S08", "S09", STREAM),
        note="S08 is never a prerequisite for safe sanitation: only the improved level needs it.")
sa.node("S08", optional=False, note="Required only at the improved level.")
sa.text(bottlenecks=["groundwater level and the local approval route unknown"])
