"""Amendments to the three approved maps (handover 2026-12-13, section 8).

The approved needs keep their thresholds and links; each gains a map, new
candidate capabilities and edges. Their texts change only where the handover
asks (dietary caveat, stale water note, Estonia-specific comms channels)."""
from maps_common import A, AC_PROPOSED, C, EXTERNAL, Map, R, V, Y
from maps_wave1 import NOT_RELEASE, PILOT

# ---------------------------------------------------------------------------
# Food production year-round
# ---------------------------------------------------------------------------
fd = Map(
    "CM-FOOD", "food-production-year-round", "Food and nutrition", "first-wave",
    "Enough nutritious food produced locally, year-round",
    "A household or community produces, or can reliably obtain from local production, enough "
    "energy and nutrients for everyone, including fresh vegetables through long winters, with "
    "soil fertility and seed maintained.",
    {"minimum": ("Sphere food assistance standard 6.1: at least 2,100 kcal per person per day, "
                 "10-12% of energy from protein and 17% from fat, with micronutrient "
                 "requirements met.",
                 "Planning reference for a population, not an individual dietary target.",
                 EXTERNAL, ["sphere-fsn-6-1"],
                 "Humanitarian planning figure; age, population needs, seasonality and "
                 "nutritional balance change individual requirements."),
     "baseline": ("WHO healthy diet: at least 400 g of fruit and vegetables per person per day; "
                  "total fat 30% or less of energy; free sugars under 10%; salt under 5 g per "
                  "day - available year-round.",
                  "Dietary reference; local production alone is not claimed to meet it.",
                  EXTERNAL, ["who-healthy-diet-2026"], ""),
     "improved": ("Most of the diet grown locally year-round with low external inputs: "
                  "fertility returned from compost, manure, humus and urine; open-pollinated, "
                  "saved or open-licensed seed; protected cultivation for winter greens.",
                  "Measured seasonal yields and inputs against the household food basket.",
                  AC_PROPOSED, [],
                  "Human-derived nutrients only by validated, authorised recovery "
                  "(CM-SANITATION S08).")},
    baseline_note=("Thresholds from Sphere standard 6.1 and the WHO healthy diet fact sheet: "
                   "population planning references, not universal individual targets. Local "
                   "production alone is not claimed to give dietary sufficiency."),
    improvements=["fresh greens through northern winters",
                  "fertility from local recycling where validated and authorised",
                  "seed saved and shared", "lower energy and labour per kg",
                  "tools built and repaired on the farm"],
    reopen=True,
    primary="Food and nutrition",
    also_serves=["Environmental stability and resource security",
                 "Economic and livelihood security"],
    boundary=("Cultivation and husbandry to harvest. Storage and preservation are CM-PRESERVE; "
              "the shared soil resource is CM-SOIL."),
    users="Households and a small community farm.",
    geography=PILOT,
    assumptions=["The field and garden soil-production gap is prioritised before further "
                 "hydroponics or aquaponics discovery.",
                 "No speculative yields; no hydroponic preference without a comparative case."],
    metrics=["yield and quality by crop", "losses", "labour", "inputs per area",
             "share of the food basket grown"],
    bootstrap=["Small plot with soil test and crop advice.", "Crop calendar and rotation.",
               "Seed and propagation (AC propagation bench, draft).",
               "Hand tools and shared tractor services compared with appropriate-scale "
               "implements.", "Season of yield and input records."],
    external_dependencies=["seed", "soil laboratory", "feed for livestock"],
    bottlenecks=["no designs linked to field and garden crop production"],
    candidate_packs=["AC-BP-PB propagation bench (draft)", "AC-BP-CH chicken house (draft)"],
    validation_plan=["One season of crop records: area, yield, losses, labour and inputs."],
    safety_boundary=NOT_RELEASE,
    library=["COM01", "CAP09", "CAP10", "CAP14", "ENT09", "PROFILE02"],
    sources=["sphere-fsn-6-1", "who-healthy-diet-2026", "atelier-paysan-library"],
)
fd.node("FD01", "env-soil-weather-monitoring", note="Soil assessment; CM-SOIL SOIL02.")
fd.node("FD02", "soil-rotation-planning", note="Crop planning; CM-SOIL SOIL03.")
fd.node("FD03", "food-seed-commons")
fd.node("FD04", "food-sowing-transplanting", C(
    "Sow, propagate and transplant",
    "Seed sown direct or raised as transplants on a propagation bench and planted out at the "
    "right time for the crop calendar.",
    [R("AC propagation bench", "fabricate", "draft, not build-ready", pack="AC-BP-PB"),
     R("Direct sowing by hand or seeder", "manual"), R("Bought transplants", "purchase")],
    gaps=["local crop calendar and transplant timing"]))
fd.node("FD05", "food-soil-preparation", C(
    "Prepare soil for crops",
    "Beds and fields prepared for sowing by hand tools, appropriate-scale implements or a "
    "shared tractor service, matched to soil and crop.",
    [R("Hand tools", "manual"), R("Shared tractor service", "service"),
     R("Appropriate-scale implements", "purchase")],
    gaps=["compare hand, shared-service and implement routes on cost and labour"]))
fd.node("FD06", "food-field-crops-soil-fertility",
        note="The integrating crop production node; decomposed into FD01-FD09.")
fd.node("FD07", "soil-water-management", optional=True, note="Irrigation where needed; "
        "CM-SOIL SOIL06.")
fd.node("FD08", "food-pest-weed-management", C(
    "Manage pests and weeds",
    "Pests, diseases and weeds kept below damaging levels by rotation, cultivation, barriers "
    "and approved products where needed.",
    [R("Rotation and cultivation", "practice"), R("Mulch and barriers", "manual"),
     R("Approved crop protection products", "purchase")],
    gaps=["local pest and disease history"]))
fd.node("FD09", "food-harvest-cleaning", note="Shared with CM-PRESERVE P02.")
fd.node("FD10", "winter-protected-cultivation")
fd.node("FD11", "food-small-livestock", optional=True)
fd.node("FD12", "food-planning-distribution", optional=True)
fd.node("FD13", "food-farm-tools-self-build", optional=True)
fd.node("FD14", "food-aquaponics", optional=True, note="Lower priority until the soil gap is "
        "closed and a comparative case exists.")
fd.node("FD15", "food-hydroponics", optional=True)
fd.node("FD16", "food-growing-environment-control", optional=True)
fd.link("food-small-ruminants-bees")
fd.dep("FD06", "FD05")
fd.dep("FD06", "FD04")
fd.dep("FD06", "FD01", "benefits-from")
fd.dep("FD06", "FD02", "benefits-from")
fd.dep("FD06", "FD08", "benefits-from")
fd.dep("FD06", "FD07", "benefits-from")
fd.dep("FD06", "san-nutrient-recovery", "benefits-from",
       cond="eligible nutrients with an approved end use only")
fd.dep("FD04", "FD03", "benefits-from", note="or bought seed")
fd.dep("FD05", "FD01", "benefits-from")
fd.dep("FD08", "FD02", "benefits-from")
fd.dep("FD13", "ws-tool-sharpening", "benefits-from")
fd.dep("FD13", "ws-mechanical-maintenance", "benefits-from")
fd.dep("FD10", "elec-site-distribution", "benefits-from", cond="heated or lit protected "
       "cultivation")
fd.rule("minimum", "field and garden production",
        A("FD01", "FD02", "FD03", "FD04", "FD05", "FD06", "FD08", "FD09"))
fd.rule("baseline", "fresh food through winter",
        A("FD01", "FD02", "FD03", "FD04", "FD05", "FD06", "FD08", "FD09", "FD10"),
        "Year-round availability also needs CM-PRESERVE.")

# ---------------------------------------------------------------------------
# Safe drinking water
# ---------------------------------------------------------------------------
wa = Map(
    "CM-WATER", "safe-drinking-water", "Water", "first-wave",
    "Reliable access to safe drinking water",
    "Every household has enough safe water for drinking, cooking and personal hygiene, close to "
    "home, all year round, including dry seasons and freezing winters.",
    {"minimum": ("Emergency minimum (Sphere 2018): at least 15 l per person per day for "
                 "drinking and domestic hygiene; water point under 500 m from any household; "
                 "queuing under 30 minutes; at point of delivery under 10 CFU/100 ml "
                 "(unchlorinated) or 0.2-0.5 mg/l free residual chlorine (chlorinated); "
                 "turbidity under 5 NTU; clean, covered storage.",
                 "Emergency threshold: measured volume, distance and point-of-delivery tests.",
                 EXTERNAL, ["sphere-2018"], "Emergency context, not routine potable supply."),
     "baseline": ("E. coli (or thermotolerant coliforms) not detectable in any 100 ml sample at "
                  "the point of use (WHO GDWQ Table 7.10), from a protected source, stored "
                  "safely, reliably all year.",
                  "Source testing and point-of-use testing; national drinking-water "
                  "requirements apply. A microbial indicator or turbidity result is not proof "
                  "that chemical contaminants are absent.", EXTERNAL, ["who-gdwq-4"],
                  "WHO GDWQ Table 7.10."),
     "improved": ("Safe water on or near the premises, continuously available, with less "
                  "labour, energy and cost, and built and repaired locally.",
                  "Measured availability, energy and cost over a year.", AC_PROPOSED, [], "")},
    baseline_note=("Judged per setting. On 2026-10-21 the Applied Commons catalogue held no open "
                   "implementation of any of the capabilities linked here: seven, of which five "
                   "are approved and published (disinfection and filtration are candidates). "
                   "Thresholds from Sphere 2018 and WHO GDWQ; national requirements apply."),
    improvements=["less collection time and labour", "lower energy or fuel per litre treated",
                  "lower lifetime cost", "greater local manufacturability and repair",
                  "year-round operation in freezing climates",
                  "residual protection against recontamination in storage"],
    reopen=True,
    primary="Water",
    also_serves=["Food and nutrition", "Sanitation and hygiene", "Physical and mental health"],
    boundary=("Source to point of use for drinking, cooking and hygiene. Pumping power is "
              "CM-ELECTRIC; source protection from sanitation is shared with CM-SANITATION."),
    users="Households and shared water points.",
    geography=PILOT + " National drinking-water requirements apply; emergency thresholds are "
              "kept apart from routine potable requirements.",
    assumptions=["Source testing and local legal requirements determine treatment.",
                 "Not every treatment method addresses every hazard; no treatment doses or "
                 "guarantees are invented."],
    metrics=["litres per person per day", "test results against thresholds",
             "downtime", "energy per litre", "labour"],
    bootstrap=["Sanitary inspection and source test.", "Protect the source.",
               "Treatment matched to the hazards found.", "Safe storage and routine testing."],
    external_dependencies=["accredited water laboratory", "treatment media and disinfectant"],
    bottlenecks=["well water quality untested"],
    validation_plan=["Source and point-of-use tests through the seasons."],
    safety_boundary=NOT_RELEASE + " Emergency thresholds are not routine potable requirements.",
    library=["COM02", "CAP15", "CAP16", "R12"],
    sources=["who-gdwq-4", "sphere-2018"],
)
wa.node("WA01", "water-acquisition")
wa.node("WA02", "water-source-protection", C(
    "Assess and protect the water source",
    "Hazards at the source identified by sanitary inspection and testing, and the source "
    "protected: wellhead, drainage and separation from sanitation and other contamination "
    "under local rules.",
    [R("Sanitary inspection", "practice"), R("Wellhead protection", "fabricate"),
     R("Accredited source testing", "service")],
    risks=["contamination from nearby sanitation or surface water"],
    gaps=["local separation and protection rules"], sc=True))
wa.node("WA03", "water-lifting")
wa.node("WA04", "water-distribution")
wa.node("WA05", "safe-water-storage")
wa.node("WA06", "water-quality-testing")
wa.node("WA07", "water-treatment-selection", C(
    "Treat water for the hazards found",
    "Treatment chosen from source test results: validated filtration, disinfection, "
    "contaminant-specific removal or an authorised safe supply. Some hazards need more than "
    "one method.",
    [R("Validated filtration", "purchase"), R("Disinfection", "practice"),
     R("Contaminant-specific removal", "purchase"), R("Authorised safe supply", "service")],
    risks=["treatment that misses the hazard present", "chemical contaminants assumed absent"],
    gaps=["source test results"], sc=True))
wa.node("WA08", "water-filtration", optional=True)
wa.node("WA09", "water-disinfection", optional=True)
wa.node("WA10", "water-household-treatment", optional=True)
wa.node("WA11", "water-community-treatment", optional=True)
wa.node("WA12", "water-operation-maintenance", C(
    "Operate, maintain and prevent recontamination",
    "Routine operation, cleaning, testing, recontamination prevention and a failure response "
    "for the whole supply.",
    [R("Operation and testing schedule", "manual"), R("Service contract", "service")],
    risks=["recontamination in storage or distribution"], sc=True))
wa.node("WA13", "water-system-monitoring", optional=True)
wa.dep("WA02", "WA01")
wa.dep("WA02", "san-sanitation-safety-planning", "benefits-from")
wa.dep("WA07", "WA06")
for k in ("WA08", "WA09", "WA10", "WA11"):
    wa.dep("WA07", k, "benefits-from", note="selected by hazard; several may be needed")
wa.dep("WA12", "WA06")
wa.dep("WA12", "WA05", "benefits-from")
wa.dep("WA12", "WA13", "benefits-from")
wa.dep("WA03", "elec-site-distribution", "benefits-from", cond="powered pumping")
wa.rule("minimum", "emergency supply", A("WA01", "WA02", "WA03", "WA04", "WA05", "WA06"))
wa.rule("baseline", "safe water all year",
        A("WA01", "WA02", "WA03", "WA04", "WA05", "WA06", "WA07", "WA12"))

# ---------------------------------------------------------------------------
# Rural communication and information
# ---------------------------------------------------------------------------
co = Map(
    "CM-COMMS", "rural-communication-and-information", "Communications and information",
    "first-wave", "Stay connected, warned and informed in a rural home",
    "A rural household can reach emergency services and family, receive public warnings, "
    "work online, keep in touch across the property and with neighbours when networks fail, "
    "and keep essential information offline.",
    {"minimum": ("A phone that reaches the emergency number (112 in Estonia and the EU) and "
                 "receives the national public warnings (EE-ALARM in Estonia) at the property.",
                 "Verify emergency access by safe non-emergency methods; confirm warning "
                 "reception at the property.", AC_PROPOSED, ["kriis-threat-alert"],
                 "Estonian channels; elsewhere use the national emergency number and warning "
                 "system."),
     "baseline": ("Broadband of roughly 30 Mbps or better at the house (the level rural users "
                  "describe as adequate for home use), a network covering the house, barns and "
                  "workshop, offline maps and references, and backup energy for the devices "
                  "that matter.",
                  "Speed tests; coverage walk; outage test of backup energy and offline "
                  "operation.", AC_PROPOSED, ["err-rural-internet-2026"], ""),
     "improved": ("Two independent internet paths, an off-grid messaging mesh with neighbours, "
                  "and a long-range sensor network across the property.",
                  "Failover test of each path; mesh reach test.", AC_PROPOSED, [], "")},
    baseline_note=("No formal standard used; thresholds are an assistant proposal based on "
                   "Estonian warning channels and rural users' reports. 112 and EE-ALARM are "
                   "Estonian specifics: review before reuse elsewhere."),
    improvements=["redundant backhaul", "off-grid mesh messaging", "LoRaWAN sensors",
                  "backup energy and offline operation tested"],
    reopen=True,
    primary="Communications and information (enabling)",
    also_serves=["Personal safety and protection", "Continuity of essential services",
                 "Communication and relationships"],
    boundary=("Household and property communications; used by other maps for warnings, "
              "procedures, coordinating shared equipment and monitoring. No new software "
              "platform is created to link maps."),
    users="Households and neighbours.",
    geography="Thresholds name Estonian channels (112, EE-ALARM, kriis.ee); elsewhere "
              "substitute the national emergency number and public warning system.",
    assumptions=["Emergency access is verified by safe non-emergency test methods, never by "
                 "calling emergency services to test."],
    metrics=["warning reception", "uptime by path", "coverage", "outage autonomy"],
    bootstrap=["Confirm emergency access and warning reception.", "Backhaul and site network.",
               "Offline references.", "Backup energy and outage test."],
    external_dependencies=["mobile and fixed network operators", "national warning system"],
    bottlenecks=["backup energy for communications untested"],
    validation_plan=["Planned outage test: warnings, messaging and offline references on "
                     "backup energy."],
    safety_boundary=NOT_RELEASE,
    library=["COM08", "CAP26", "MOD10", "ENT12"],
    sources=["kriis-threat-alert"],
)
co.node("CO01", "comms-public-warning")
co.node("CO02", "comms-internet-backhaul")
co.node("CO03", "comms-site-network")
co.node("CO04", "comms-offline-knowledge")
co.node("CO05", "comms-offgrid-messaging", optional=True)
co.node("CO06", "comms-sensor-network", optional=True)
co.node("CO07", "comms-resilience-check", C(
    "Keep communications working through outages",
    "Backup energy for the devices that matter, offline operation, and emergency access "
    "verified by safe non-emergency methods.",
    [R("Power bank or UPS for router and phones", "purchase"),
     R("Outage test and checklist", "manual")],
    gaps=["autonomy of each device at its actual load"]))
co.dep("CO07", "elec-battery-storage", "benefits-from")
co.rule("minimum", "reach help and receive warnings", A("CO01"))
co.rule("baseline", "connected and informed", A("CO01", "CO02", "CO03", "CO04", "CO07"))
co.rule("improved", "redundant and off-grid", A("CO01", "CO02", "CO03", "CO04", "CO05", "CO06",
                                                "CO07"))
