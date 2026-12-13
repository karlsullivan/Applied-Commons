"""Corrections to the three approved maps: water, food, communications.
Each is reopened to candidate; re-approval is the maintainer's."""
from qa_common import A, IF, NA, P, Q, U, Y, Fix, T  # noqa: F401

# ---- CM-WATER: quantity, quality, availability, storage, treatment (4.4) ----------
w = Fix("CM-WATER", reopen=True)
W1 = T(w, "QA1", ["WA05", "WA07", "WA10", "WA11"],
       "Routine water demand, storage and treatment capacity for a household",
       "For routine (not emergency) supply to a cold-climate rural household: how many litres "
       "per person per day for drinking, cooking and hygiene, how much safe storage bridges an "
       "outage, and what treatment capacity (litres per day) a household or shared plant needs.",
       "The baseline capacity targets of CM-WATER and the treatment scale (household or community).",
       "A table: metric, value, unit, source with locator, state.",
       "Stop when national or WHO guidance gives each value, or when the sources reviewed give "
       "none (then each stays unknown, said so).",
       inputs="WHO GDWQ 4th edition; national drinking-water guidance where applied; household "
              "size from the site profile.",
       acceptance="Each value is cited or marked unknown; no value is derived from the emergency "
                  "minimum.")
W2 = T(w, "QA2", ["WA12", "WA13"],
       "Availability, restore time, labour, energy and cost of an improved water supply",
       "What availability over a year and what time to restore supply after a failure count as "
       "continuous supply for a household, and how labour, energy and cost per cubic metre are "
       "measured and compared between routes (bought, shared, self-built).",
       "The improved targets of CM-WATER and how routes are compared.",
       "A table of targets with sources and states, and a measurement method for each.",
       "Stop when utility or guidance figures are found for each, or the sources reviewed give none.",
       inputs="Utility service standards, WHO and national guidance; W1's demand figures.",
       acceptance="Each target cited or marked unknown; the comparison covers bought, shared and "
                  "self-built routes alike.", depends=["QA1"])
w.level("minimum",
        outcome="Enough water for drinking, cooking and personal hygiene during an emergency, "
                "safe at the point of delivery.",
        demand="Every person in the households served, in an emergency only.",
        conditions="A supply failure or emergency, in any season including freezing weather.",
        capacity=[Q("water per person per day", 15, "l", ">=", "evidenced", "sphere-2018",
                    basis="Sphere 2018 emergency minimum"),
                  Q("distance from any household to the water point", 500, "m", "<=", "evidenced",
                    "sphere-2018", basis="Sphere 2018 emergency minimum"),
                  Q("queuing time at the water point", 30, "min", "<", "evidenced", "sphere-2018",
                    basis="Sphere 2018 emergency minimum")],
        criteria=[Q("thermotolerant coliforms at the point of delivery (unchlorinated)", 10,
                    "CFU/100 ml", "<", "evidenced", "sphere-2018", basis="Sphere 2018"),
                  Q("free residual chlorine at the point of delivery (chlorinated)", 0.2, "mg/l",
                    ">=", "evidenced", "sphere-2018", basis="Sphere 2018: 0.2-0.5 mg/l"),
                  Q("free residual chlorine at the point of delivery (chlorinated)", 0.5, "mg/l",
                    "<=", "evidenced", "sphere-2018", basis="Sphere 2018: 0.2-0.5 mg/l"),
                  Q("turbidity at the point of delivery", 5, "NTU", "<", "evidenced",
                    "sphere-2018", basis="Sphere 2018"),
                  P("storage is clean and covered", "Sphere 2018", source="sphere-2018",
                    state="evidenced")],
        safety="Emergency thresholds are not routine potable requirements. Disinfectants are "
               "used to the product's instructions; no doses are given here.",
        verification="Volume metered over a week; distance and queuing observed; point-of-delivery "
                     "tests for faecal indicators, free residual chlorine and turbidity.",
        evidence="Meter log, observations and dated test results with the method used.",
        unknowns=[U("How many days of emergency reserve a household should hold",
                    "sets emergency storage", W1)])
w.level("baseline",
        outcome="Safe drinking water from a protected source, stored safely, available all year.",
        demand="Drinking, cooking and personal hygiene for every person in the household.",
        conditions="All year, including freezing winters and dry periods; the household's own or "
                   "a shared source.",
        capacity=[Q("water per person per day for routine use", None, "l", research=W1),
                  Q("safe storage per household", None, "l", research=W1),
                  Q("treatment capacity where treatment is needed", None, "l/day", research=W1)],
        criteria=[Q("E. coli or thermotolerant coliforms in any 100 ml sample at the point of use",
                    0, "per 100 ml", "=", "evidenced", "who-gdwq-4", locator="Table 7.10",
                    basis="must not be detectable"),
                  Q("chemical contaminants the source test finds", None, "",
                    "<=", research="map:CM-WATER:WA-R1",
                    note="the national limit for each contaminant found")],
        safety="National drinking-water requirements apply. A microbial indicator or turbidity "
               "result is not proof that chemical contaminants are absent. Treatment is matched "
               "to the hazards the source test finds.",
        verification="Source testing and point-of-use testing through the seasons, by an "
                     "accredited laboratory.",
        evidence="Laboratory results for source and point of use, sanitary inspection record, "
                 "storage and maintenance log.",
        unknowns=[U("Which hazards the source has, and so whether treatment is needed",
                    "decides the condition in the baseline rule", "map:CM-WATER:WA-R1"),
                  U("Routine volume per person and storage per household", "sets the baseline "
                    "capacity", W1)])
w.level("improved",
        outcome="Safe water on or near the premises, continuously available, with less labour, "
                "energy and cost.",
        demand="Every person in the household.",
        conditions="All year, including freezing winters.",
        capacity=[Q("labour per day to supply the household", None, "min", "<=", research=W2),
                  Q("energy per cubic metre delivered", None, "kWh/m³", "<=", research=W2)],
        criteria=[Q("E. coli or thermotolerant coliforms in any 100 ml sample at the point of use",
                    0, "per 100 ml", "=", "evidenced", "who-gdwq-4", locator="Table 7.10",
                    basis="must not be detectable"),
                  Q("cost per cubic metre delivered", None, "EUR/m³", "<=", research=W2)],
        reliability=[Q("supply availability over a year", None, "%", research=W2),
                     Q("time to restore supply after a failure", None, "h", "<=", research=W2)],
        safety="As baseline.",
        verification="Measured availability, energy, labour and cost over a year from the "
                     "monitoring record.",
        evidence="A year of monitoring records with test results.",
        unknowns=[U("What availability and restore time count as continuous", "sets the "
                    "improved targets", W2)])
w.rule("baseline", "safe water all year",
       A("WA01", "WA02", "WA03", "WA04", "WA05", "WA06", "WA07", "WA12",
         IF("the source test finds a hazard that source protection does not control",
            Y("WA10", "WA11"))),
       note="Household or community treatment, whichever suits the scale; each draws on "
            "filtration and disinfection as the hazards require.")
w.rule("improved", "continuous, measured supply",
       A("WA01", "WA02", "WA03", "WA04", "WA05", "WA06", "WA07", "WA12", "WA13",
         IF("the source test finds a hazard that source protection does not control",
            Y("WA10", "WA11"))))
w.node("WA13", optional=False, note="Required for the improved level: availability is measured.")
w.text(bottlenecks=["source water quality untested"])

# ---- CM-FOOD: aggregate nutritional sufficiency, seasons, losses (4.4, 4.5) -------
f = Fix("CM-FOOD", reopen=True)
F1 = T(f, "QA1", ["FD12"], "Household food basket: energy, protein, micronutrients, losses, seasons",
       "For a household's food basket: which micronutrients to track and at what reference "
       "intakes, how much is lost between harvest and plate in cold-climate storage, and what "
       "local production can supply in each month.",
       "Completes the minimum and baseline criteria of CM-FOOD and the share that must come from "
       "store or purchase.",
       "A table: nutrient or loss, reference value, unit, source with locator, state; a month by "
       "month supply sheet method.",
       "Stop when a national or WHO/FAO reference gives each intake and a published loss figure "
       "is found per food group, or the sources reviewed give none.",
       inputs="Sphere 2018, WHO and FAO nutrient references, national dietary guidelines where "
              "applied, FD-R1 yield figures.",
       acceptance="Every reference intake cited; losses by food group, or unknown.")
F2 = T(f, "QA2", ["FD10", "FD14", "FD15"], "Improved food targets: local share, inputs, winter greens",
       "What share of the household basket counts as 'most' of the diet grown locally, how external "
       "inputs per area are measured, and how unheated cover compares with soilless growing for "
       "winter greens on cost, energy and labour.",
       "The improved targets of CM-FOOD and the condition for soilless growing in its rule.",
       "A table of targets with sources and states; a route comparison with explicit unknowns.",
       "Stop when the comparison is decidable from published trials, or the sources give none.",
       inputs="F1's basket; extension bulletins on protected cultivation; FD-R1.",
       acceptance="Routes compared on the same terms; no yield is assumed.", depends=["QA1"])
DIET = "Sphere food assistance standard 6.1"
f.level("minimum",
        outcome="Enough food energy and nutrients for every person in the household, all year.",
        demand="Every person in the households served. Sphere is a population planning figure: "
               "age, activity, pregnancy and illness change individual needs.",
        conditions="All year, from local production with whatever is stored, bought or shared.",
        capacity=[Q("food energy per person per day", 2100, "kcal", ">=", "evidenced",
                    "sphere-fsn-6-1", basis=DIET),
                  Q("energy from protein", 10, "%", ">=", "evidenced", "sphere-fsn-6-1",
                    basis=DIET + ": 10-12%"),
                  Q("energy from protein", 12, "%", "<=", "evidenced", "sphere-fsn-6-1",
                    basis=DIET + ": 10-12%"),
                  Q("energy from fat", 17, "%", ">=", "evidenced", "sphere-fsn-6-1", basis=DIET),
                  Q("food energy produced locally per person per day, after losses", None, "kcal",
                    research=F1, note="the map's own share; the rest is stored, bought or shared")],
        criteria=[Q("micronutrient requirements", None, "", research=F1,
                    note="which micronutrients, at what reference intakes"),
                  Q("losses between harvest and plate", None, "%", "<=", research=F1)],
        safety="Food safety of produce: pesticides to label, manure handled for pathogen control; "
               "human-derived nutrients only by validated, authorised recovery (CM-SANITATION).",
        verification="A food basket plan with composition data compared with the reference; a "
                     "season of production and loss records.",
        evidence="Basket plan, composition source, crop and storage records.",
        unknowns=[U("Micronutrients to track and their reference intakes", "completes the "
                    "criteria", F1),
                  U("Losses in cold-climate storage by food group", "sets losses", F1)],
        acceptance="Planning reference for a population, not an individual dietary target.")
f.level("baseline",
        outcome="A healthy diet available year-round.",
        demand="Every person in the household.",
        conditions="All year, including winter: fresh food from cover and field, the rest from "
                   "store (CM-PRESERVE) or purchase.",
        capacity=[Q("fruit and vegetables per person per day", 400, "g", ">=", "evidenced",
                    "who-healthy-diet-2026", basis="WHO healthy diet")],
        criteria=[Q("energy from total fat", 30, "%", "<=", "evidenced", "who-healthy-diet-2026",
                    basis="WHO healthy diet"),
                  Q("energy from free sugars", 10, "%", "<", "evidenced", "who-healthy-diet-2026",
                    basis="WHO healthy diet"),
                  Q("salt per person per day", 5, "g", "<", "evidenced", "who-healthy-diet-2026",
                    basis="WHO healthy diet"),
                  Q("share of the basket local production supplies, by month", None, "%",
                    research=F1)],
        safety="As minimum.",
        verification="A year of household records of food from local production, store and "
                     "purchase against the WHO targets.",
        evidence="Basket plan and a year of household records.",
        unknowns=[U("What local production can supply in each month", "sets what must be "
                    "stored or bought", F1),
                  U("Field and garden yields in a cold climate", "sets areas", "map:CM-FOOD:FD-R1")])
f.level("improved",
        outcome="Most of the diet grown locally all year with low external inputs.",
        demand="Every person in the household.",
        conditions="All year; fertility returned from compost, manure and treated residues; open "
                   "seed; protected cultivation for winter greens.",
        capacity=[Q("share of the household basket grown locally", None, "%", research=F2,
                    note="'most' in the need's improved threshold is not yet a number"),
                  Q("fruit and vegetables per person per day", 400, "g", ">=", "evidenced",
                    "who-healthy-diet-2026", basis="WHO healthy diet")],
        criteria=[Q("external inputs per area", None, "", "<=", research=F2),
                  Q("seed that is saved, open-pollinated or open-licensed", None, "%", research=F2)],
        safety="As minimum; recovered human-derived nutrients only through CM-SANITATION S08.",
        verification="Measured seasonal yields and inputs against the household food basket.",
        evidence="Two seasons of crop, input and basket records.",
        unknowns=[U("What share counts as most of the diet", "sets the improved target", F2),
                  U("Whether soilless winter growing beats unheated cover", "decides the "
                    "condition in the improved rule", F2)])
f.node("FD12", optional=False, note="Food basket planning with composition data: how "
       "sufficiency is measured.")
f.rule("minimum", "a planned, sufficient basket",
       A("FD01", "FD02", "FD03", "FD04", "FD05", "FD06", "FD08", "FD09", "FD12"))
f.rule("baseline", "fresh food through winter",
       A("FD01", "FD02", "FD03", "FD04", "FD05", "FD06", "FD08", "FD09", "FD10", "FD12"),
       note="Year-round availability also needs CM-PRESERVE.")
f.rule("improved", "most of the diet, low inputs",
       A("FD01", "FD02", "FD03", "FD04", "FD05", "FD06", "FD08", "FD09", "FD10", "FD12",
         IF("small livestock are kept", "FD11"),
         IF("winter greens are grown without soil", Y("FD15", "FD14"))),
       note="Fertility return is CM-SOIL; soilless routes only with the comparative case F2.")

# ---- CM-COMMS: emergency outbound calls alongside warnings (4.4) -----------------
c = Fix("CM-COMMS", reopen=True,
        geography="Any rural household. The emergency number and the public warning system are "
                  "the national ones where applied (112 and EE-ALARM in Estonia).")
C1 = T(c, "QA1", ["CO02", "CO07", "CO08"], "Coverage and outage endurance for emergency calls",
       "What mobile signal level makes emergency calls dependable indoors and in work areas, how "
       "long the call path and warning reception must run on backup energy, and how both are "
       "verified without calling the emergency number.",
       "The minimum targets of CM-COMMS.",
       "A table of targets with sources and states, and a safe verification method.",
       "Stop when operator, regulator or emergency-service guidance gives the values, or the "
       "sources reviewed give none.",
       inputs="Regulator and operator coverage guidance; emergency-service guidance on testing.",
       acceptance="Each target cited or unknown; the method never calls the emergency number.")
c.add("CO08", "comms-emergency-calling", note="Outbound emergency calls: the other half of the "
      "minimum level.")
c.level("minimum",
        outcome="Anyone at the property can reach emergency services and receives public "
                "warnings.",
        demand="Every person at the property, including visitors.",
        conditions="At any time, including power and network outages, in the house and the work "
                   "areas where people spend time.",
        capacity=[Q("time the emergency call path and warning reception run on backup energy",
                    None, "h", research=C1)],
        criteria=[P("an emergency call can be placed from the house and each work area",
                    "the need's minimum threshold"),
                  P("national public warnings are received at the property",
                    "the need's minimum threshold", source="kriis-threat-alert"),
                  Q("mobile signal level for dependable calls indoors", None, "dBm", research=C1)],
        safety="Emergency access is verified by safe non-emergency methods, never by calling the "
               "emergency number to test.",
        verification="Coverage walk with the operator's test methods; warning reception confirmed "
                     "at the property; outage test on backup energy.",
        evidence="Coverage walk record, warning reception log, outage test record.",
        unknowns=[U("Signal level and backup endurance targets", "complete the minimum", C1)])
c.level("baseline",
        outcome="Connected and informed: internet at the house, a network across the buildings, "
                "offline references, and communications that survive an outage.",
        demand="The household and the buildings and work areas it uses.",
        conditions="All year, including outages of power or the network.",
        capacity=[Q("internet download speed at the house", 30, "Mbps", ">=", "evidenced",
                    "err-rural-internet-2026", basis="the level rural users describe as adequate "
                    "for home use"),
                  Q("time the devices that matter run on backup energy", None, "h", research=C1)],
        criteria=[P("the network covers the house, barns and workshop", "the need's baseline "
                    "threshold"),
                  P("offline maps and references work without the internet",
                    "the need's baseline threshold")],
        safety="As minimum.",
        verification="Speed tests; coverage walk; outage test of backup energy and offline "
                     "operation.",
        evidence="Speed test log, coverage map, outage test record.",
        unknowns=[U("Backup endurance for the devices that matter", "sets backup capacity", C1)])
c.level("improved",
        outcome="Redundant and off-grid: two independent internet paths, messaging with "
                "neighbours without networks, and sensors across the property.",
        demand="The household and its neighbours.",
        conditions="All year, including the loss of one internet path or of the mobile network.",
        capacity=[Q("independent internet paths", 2, "paths", ">=", "assumed",
                    basis="AC-proposed in the need's improved threshold")],
        criteria=[P("each path fails over to the other", "AC-proposed"),
                  Q("off-grid messaging reach to neighbours", None, "km", research=C1)],
        safety="As minimum; radio use within licence-free rules where applied.",
        verification="Failover test of each path; mesh reach test.",
        evidence="Failover and reach test records.",
        unknowns=[U("What reach the off-grid mesh needs", "sets the improved criterion", C1)])
c.rule("minimum", "reach help and receive warnings", A("CO01", "CO08"))
c.rule("baseline", "connected and informed", A("CO01", "CO08", "CO02", "CO03", "CO04", "CO07"))
c.rule("improved", "redundant and off-grid",
       A("CO01", "CO08", "CO02", "CO03", "CO04", "CO05", "CO06", "CO07"))
c.node("CO05", optional=False, note="Required for the improved level.")
c.node("CO06", optional=False, note="Required for the improved level.")
