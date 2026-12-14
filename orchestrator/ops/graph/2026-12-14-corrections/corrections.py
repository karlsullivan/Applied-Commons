"""Corrections of the nine candidate capability maps (maintainer instruction
of 2026-12-14, semantic consolidation, section 3.2).

    corrections.py EXPORT.json TASKS.json OUT/ [--post API]
    corrections.py --rollback OUT/rollback.json API

The instruction approved thirteen maps and asked for these nine to be
corrected, checked with targeted regression cases and submitted for
approval. Inside them the corrections also apply the classification of the
read-only audit (../2026-12-14-semantic): technologies, routes and composite
records leave the maps (their records are kept for the consolidation),
candidate capabilities whose names name a technology are renamed with their
scope unchanged. Approved capability records are not changed; the edges
and links that touch them are.

Every edit names what it replaces: text that must occur exactly once, a
rule as written, a value by level and metric, a node by key and capability.
A record changed since revision 2890 is refused, not overwritten. Runs the
QA checker before and after, writes OUT/cases.json (the corrected rules,
levels and sets for tests/map_corrections_cases.json), and posts only with
--post and no problems. Validate OUT/payload.json in the API container
first (../2026-12-13-qa/validate_api.py)."""
import copy
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13-closeout"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13-qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "app"))
import apply_qa  # noqa: E402  (NEED_FIELDS, CAP_FIELDS, private_names, call)
import closeout  # noqa: E402  (edit: need, map, level, metric, valuecond, unknown, cover)
import mapqa  # noqa: E402
from acceptance import leaves  # noqa: E402

PROPOSED_BY = "Claude Code (claude-opus-5-5), map corrections 2026-12-14"
WHY = "map corrections (maintainer instruction 2026-12-14, section 3.2)"
REVISION = 2890


def IF(condition, then):
    return {"if": {"condition": condition, "then": then}}


def PER(name, each):
    return {"per": {"set": name, "each": each}}


def ALL(*parts):
    return {"all": list(parts)}


def ANY(*parts):
    return {"any": list(parts)}


def render(x) -> str:
    """A rule as the map views print it."""
    if isinstance(x, str):
        return x
    (op, v), = x.items()
    if op in ("all", "any"):
        return f"{op.upper()}(" + ", ".join(render(y) for y in v) + ")"
    if op == "if":
        return f"IF[{v['condition']}]({render(v['then'])})"
    return f"PER[{v['set']}]({render(v['each'])})"


# Conditions. Existing ones are reused word for word.
GRAVITY = "the source does not deliver water by gravity"
HAZARD = "the source test finds a hazard that source protection does not control"
WINTER = "stored food does not cover winter fruit and vegetable needs"
LIVESTOCK = "small livestock are kept"
SEED = "the varieties the crop plan needs cannot be obtained reliably"
SOIL_WATER = "the soil water assessment shows irrigation or drainage is needed"
OFF_PREMISES = "waste is emptied or piped off the premises"
URINE = "urine is diverted"
COOL_STORE = "food is held in chilled, frozen or cool humid storage"
OWN_HARVEST = "the household stores produce it harvests"
OVERHEAT = "the assessment shows a summer overheating risk"
INSULATE = "the heat-loss assessment shows insulation or airtightness work is needed"
HEAT_STORE = "heat is produced at other times or places than it is used"
COMBUSTION = "combustion appliances are used in the building"
MAKING = "the repair basket shows making simple garments or textiles is worthwhile"
PPE = "a hazard assessment shows an activity needs protective clothing"
KNIT = "measured labour, cost and durability justify knitting or weaving"
SENSORS = "readings from sensors elsewhere on the property must reach the household"
FOUNDATIONS = "new or altered foundations are needed"
UTILITIES = "power, water or sanitation services are extended to or connected at the premises"
SURFACE = "the assessment finds surface water or erosion affecting the premises or routes"
ZONES = "the assessment finds dangerous areas, or activities or animals to keep apart"
SHELTER = "the declared activities need sheltered or secure space"
PEAK = "measured peak demand exceeds the confirmed supply capacity"


# ------------------------------------------------------------ map edits
# (map, kind, arguments). Kinds below are this script's; the others are
# closeout.edit's (need, map, level, metric, valuecond, unknown, cover).

WATER_BASE = ["water-acquisition", "water-source-protection", IF(GRAVITY, "water-lifting"),
              "water-distribution", "safe-water-storage", "water-quality-testing"]
FOOD_BASE = ["env-soil-weather-monitoring", "soil-rotation-planning", "food-sowing-transplanting",
             "food-soil-preparation", IF(SOIL_WATER, "soil-water-management"),
             "food-pest-weed-management"]
SAN_BASE = ["san-sanitation-safety-planning", "san-toilet-containment", "san-handwashing",
            "san-operation-maintenance"]
SAN_PATHWAY = [PER("waste-streams", ALL("san-stream-separation",
                                        ANY("san-lawful-disposal", "san-nutrient-recovery"))),
               PER("streams-needing-treatment", ANY("san-excreta-treatment",
                                                    "san-greywater-treatment")),
               IF(OFF_PREMISES, "san-emptying-conveyance"), IF(URINE, "san-urine-management")]
PRESERVE_RULE = ALL("store-storage-planning", IF(OWN_HARVEST, "food-harvest-cleaning"),
                    PER("food-basket", ANY("store-hermetic-dry-storage", "store-root-cellar",
                                           "off-grid-cold-storage", "store-drying",
                                           "store-fermentation-canning",
                                           "store-thermal-preservation")),
                    "store-packaging-traceability", IF(COOL_STORE, "store-cold-chain-monitoring"))
PRESERVE_OLD = ("ALL(store-storage-planning, food-harvest-cleaning, PER[food-basket](ANY("
                "store-hermetic-dry-storage, store-root-cellar, off-grid-cold-storage, store-drying, "
                "store-fermentation-canning, store-thermal-preservation)), "
                "store-packaging-traceability, store-cold-chain-monitoring)")
CLO_BASE = ["clo-needs-assessment", "clo-fabric-supply", "san-bathing-laundry",
            "textile-clothing-production"]
INFRA_BASE = ["infra-site-assessment", "infra-layout-access-planning", "infra-site-access-routes",
              IF(SURFACE, "infra-surface-water-drainage"), IF(SHELTER, "shel-structure-envelope"),
              IF(ZONES, "infra-zoning-fencing"), "infra-inspection-maintenance",
              IF(FOUNDATIONS, "shel-frost-safe-foundation"), IF(UTILITIES, "infra-utility-interfaces")]
INFRA_OLD = ("ALL(infra-site-assessment, infra-layout-access-planning, infra-site-access-routes, "
             "infra-surface-water-drainage, shel-structure-envelope, infra-zoning-fencing, "
             "infra-inspection-maintenance, IF[new or altered foundations are needed]"
             "(shel-frost-safe-foundation), IF[power, water or sanitation services are extended to "
             "or connected at the premises](infra-utility-interfaces))")

MAPS = [
    # ---- WATER: treatment wherever the source test finds a hazard source
    # protection does not control, the minimum included; household and
    # community treatment are scales of the one treatment capability.
    ("CM-WATER", "dropnode", "WA10", "water-household-treatment",
     "a composite of treatment selection, filtration, disinfection and storage "
     "(semantic consolidation audit, 2026-12-14); treatment at any scale is WA07"),
    ("CM-WATER", "dropnode", "WA11", "water-community-treatment",
     "a composite of treatment selection, filtration and disinfection (semantic consolidation "
     "audit, 2026-12-14); treatment at any scale is WA07"),
    ("CM-WATER", "rule", "minimum",
     "ALL(water-acquisition, water-source-protection, IF[the source does not deliver water by "
     "gravity](water-lifting), water-distribution, safe-water-storage, water-quality-testing)",
     ALL(*WATER_BASE, IF(HAZARD, "water-treatment-selection"))),
    ("CM-WATER", "rule", "baseline",
     "ALL(water-acquisition, water-source-protection, IF[the source does not deliver water by "
     "gravity](water-lifting), water-distribution, safe-water-storage, water-quality-testing, "
     "water-treatment-selection, water-operation-maintenance, IF[the source test finds a hazard "
     "that source protection does not control](ANY(water-household-treatment, "
     "water-community-treatment)))",
     ALL(*WATER_BASE, IF(HAZARD, "water-treatment-selection"), "water-operation-maintenance")),
    ("CM-WATER", "rule", "improved",
     "ALL(water-acquisition, water-source-protection, IF[the source does not deliver water by "
     "gravity](water-lifting), water-distribution, safe-water-storage, water-quality-testing, "
     "water-treatment-selection, water-operation-maintenance, water-system-monitoring, IF[the "
     "source test finds a hazard that source protection does not control](ANY("
     "water-household-treatment, water-community-treatment)))",
     ALL(*WATER_BASE, IF(HAZARD, "water-treatment-selection"), "water-operation-maintenance",
         "water-system-monitoring")),
    ("CM-WATER", "rulenote", "minimum", "",
     "Treatment at the emergency level too wherever the source test finds a hazard that source "
     "protection does not control."),
    ("CM-WATER", "rulenote", "baseline",
     "Household or community treatment, whichever suits the scale; each draws on filtration and "
     "disinfection as the hazards require.",
     "Treatment matched to the hazards found, at household or community scale, drawing on "
     "filtration (WA08) and disinfection (WA09) as the hazards require."),
    ("CM-WATER", "node", "WA07", "water-treatment-selection", {"optional": True}, "",
     "At every level wherever the source test finds a hazard that source protection does not "
     "control; household or community scale, whichever suits."),
    ("CM-WATER", "node", "WA08", "water-filtration", {}, "",
     "Drawn on by WA07 where turbidity or pathogens call for it."),
    ("CM-WATER", "node", "WA09", "water-disinfection", {}, "",
     "Drawn on by WA07 where microbial hazards call for it."),
    ("CM-WATER", "copyvalue", "baseline", "treatment capacity where treatment is needed", ">=",
     ["minimum"]),

    # ---- FOOD: the nutrition criteria of a level carry to the levels above
    # it; seed saving only where the varieties cannot be obtained; the
    # composite, route and technology records leave the map.
    ("CM-FOOD", "dropnode", "FD06", "food-field-crops-soil-fertility",
     "a composite of FD01-FD09 and the soil capabilities (semantic consolidation audit, "
     "2026-12-14)"),
    ("CM-FOOD", "dropnode", "FD12", "food-planning-distribution",
     "a composite of planning and local distribution (semantic consolidation audit, 2026-12-14); "
     "the map's planning function is food-basket-planning (FD17)"),
    ("CM-FOOD", "dropnode", "FD13", "food-farm-tools-self-build",
     "a route (self-build) of obtaining farm tools (semantic consolidation audit, 2026-12-14)"),
    ("CM-FOOD", "dropnode", "FD14", "food-aquaponics",
     "a technology of winter-protected-cultivation (semantic consolidation audit, 2026-12-14)"),
    ("CM-FOOD", "dropnode", "FD15", "food-hydroponics",
     "a technology of winter-protected-cultivation (semantic consolidation audit, 2026-12-14)"),
    ("CM-FOOD", "dropnode", "FD16", "food-growing-environment-control",
     "a technology of winter-protected-cultivation (semantic consolidation audit, 2026-12-14)"),
    ("CM-FOOD", "addnode", {"key": "FD17", "capability": "food-basket-planning", "optional": False,
                            "covers": {}, "note": "How sufficiency is measured."}),
    ("CM-FOOD", "rule", "minimum",
     "ALL(env-soil-weather-monitoring, soil-rotation-planning, food-sowing-transplanting, "
     "food-soil-preparation, food-field-crops-soil-fertility, food-pest-weed-management, "
     "food-harvest-cleaning, food-planning-distribution)",
     ALL(*FOOD_BASE, "food-harvest-cleaning", "food-basket-planning")),
    ("CM-FOOD", "rule", "baseline",
     "ALL(env-soil-weather-monitoring, soil-rotation-planning, food-sowing-transplanting, "
     "food-soil-preparation, food-field-crops-soil-fertility, food-pest-weed-management, "
     "food-harvest-cleaning, IF[stored food does not cover winter fruit and vegetable needs]"
     "(winter-protected-cultivation), food-planning-distribution)",
     ALL(*FOOD_BASE, "food-harvest-cleaning", IF(WINTER, "winter-protected-cultivation"),
         "food-basket-planning")),
    ("CM-FOOD", "rule", "improved",
     "ALL(env-soil-weather-monitoring, soil-rotation-planning, food-seed-commons, "
     "food-sowing-transplanting, food-soil-preparation, food-field-crops-soil-fertility, "
     "food-pest-weed-management, food-harvest-cleaning, winter-protected-cultivation, "
     "food-planning-distribution, IF[small livestock are kept](food-small-livestock), IF[winter "
     "greens are grown without soil](ANY(food-hydroponics, food-aquaponics)))",
     ALL(*FOOD_BASE, IF(SEED, "food-seed-commons"), "food-harvest-cleaning",
         "winter-protected-cultivation", "food-basket-planning",
         IF(LIVESTOCK, "food-small-livestock"))),
    ("CM-FOOD", "rulenote", "improved",
     "Fertility return is CM-SOIL; soilless routes only with the comparative case F2.",
     "Fertility return is CM-SOIL. Winter greens by unheated cover, a passive-solar greenhouse or "
     "soilless growing indoors, chosen by the comparative case (QA2)."),
    ("CM-FOOD", "node", "FD03", "food-seed-commons", {"optional": True},
     "Required at the improved level: seed saved or obtained on open terms.",
     "Seed may be bought, exchanged or saved; saving is required at the improved level only "
     "where the varieties the crop plan needs cannot be obtained reliably."),
    ("CM-FOOD", "node", "FD07", "soil-water-management", {},
     "Irrigation where needed; CM-SOIL SOIL06.",
     "Irrigation or drainage where the soil water assessment calls for it; CM-SOIL SOIL06."),
    ("CM-FOOD", "node", "FD10", "winter-protected-cultivation", {},
     "required at the improved level for fresh greens through winter.",
     "required at the improved level for fresh greens through winter. Unheated cover, a "
     "passive-solar greenhouse and hydroponic or aquaponic growing are technologies for it."),
    ("CM-FOOD", "need", "improved_threshold", "seed saved or obtained on open terms",
     "seed for the crop plan secured each season (saved where the varieties cannot be obtained "
     "reliably)"),
    ("CM-FOOD", "level", "improved", "conditions", "seed saved or obtained on open terms;",
     "seed secured each season, saved where the varieties cannot be obtained reliably;"),
    ("CM-FOOD", "value", "improved", "seed that is saved, open-pollinated or open-licensed",
     {"compare": ">=", "unit": "%", "state": "unknown"},
     {"metric": "seed for the crop plan secured before each season", "compare": "=",
      "target": 1.0, "unit": "pass", "state": "assumed", "basis": "the need's improved threshold",
      "research": ""}),
    ("CM-FOOD", "copyvalue", "minimum", "food energy per person per day", ">=",
     ["baseline", "improved"]),
    ("CM-FOOD", "copyvalue", "minimum", "energy from protein", ">=", ["baseline", "improved"]),
    *[("CM-FOOD", "value", lv, "energy from protein", {"compare": ">="},
       {"basis": "Sphere food assistance standard 6.1: the 10% lower bound"})
      for lv in ("baseline", "improved")],
    ("CM-FOOD", "copyvalue", "minimum", "energy from fat", ">=", ["baseline", "improved"]),
    # One measured fat share, checked against both bounds above the minimum.
    *[("CM-FOOD", "value", lv, "energy from fat", {"compare": ">="},
       {"metric": "energy from total fat"}) for lv in ("baseline", "improved")],
    ("CM-FOOD", "copyvalue", "minimum", "micronutrient requirements", ">=",
     ["baseline", "improved"]),
    ("CM-FOOD", "copyvalue", "baseline", "energy from total fat", "<=", ["improved"]),
    ("CM-FOOD", "copyvalue", "baseline", "energy from free sugars", "<", ["improved"]),
    ("CM-FOOD", "copyvalue", "baseline", "salt per person per day", "<", ["improved"]),
    ("CM-FOOD", "level", "baseline", "note", "",
     "Energy, protein, fat and micronutrient minimums carry over from the minimum level; Sphere's "
     "12% protein ceiling is a ration-planning range and does not."),
    ("CM-FOOD", "level", "improved", "note", "(CM-SANITATION S08).",
     "(CM-SANITATION S08). Every nutrition criterion of the baseline level applies."),

    # ---- SANITATION: a complete pathway for every stream; emptying and
    # conveyance move waste, they do not treat or dispose of it.
    ("CM-SANITATION", "addset", "streams-needing-treatment",
     {"note": "", "basis": "Streams that carry human pathogens and are treated before lawful "
                           "disposal or authorised reuse.",
      "members": ["faeces and urine", "greywater"]}),
    ("CM-SANITATION", "cover", "S06", "streams-needing-treatment", ["faeces and urine"]),
    ("CM-SANITATION", "addnode", {"key": "S10", "capability": "san-greywater-treatment",
                                  "optional": True,
                                  "covers": {"streams-needing-treatment": ["greywater"]},
                                  "note": "Every greywater stream: sewer to municipal treatment, "
                                          "or an approved system; competent design, approval."}),
    ("CM-SANITATION", "addnode", {"key": "S11", "capability": "san-urine-management",
                                  "optional": True, "covers": {},
                                  "note": "Only where urine is diverted: stored until sanitised, "
                                          "then authorised use or lawful disposal."}),
    ("CM-SANITATION", "rule", "baseline",
     "ALL(san-sanitation-safety-planning, san-toilet-containment, san-handwashing, "
     "san-operation-maintenance, PER[waste-streams](ALL(san-stream-separation, ANY("
     "san-emptying-conveyance, san-excreta-treatment, san-lawful-disposal, "
     "san-nutrient-recovery))))",
     ALL(*SAN_BASE, *SAN_PATHWAY)),
    ("CM-SANITATION", "rule", "improved",
     "ALL(san-sanitation-safety-planning, san-toilet-containment, san-handwashing, "
     "san-nutrient-recovery, san-operation-maintenance, PER[waste-streams](ALL("
     "san-stream-separation, ANY(san-emptying-conveyance, san-excreta-treatment, "
     "san-lawful-disposal, san-nutrient-recovery))))",
     ALL(*SAN_BASE[:3], "san-nutrient-recovery", SAN_BASE[3], *SAN_PATHWAY)),
    ("CM-SANITATION", "rulenote", "baseline",
     "Each stream is contained and then treated, removed, disposed of lawfully or recovered.",
     "Each stream is contained, treated where it carries human pathogens, and ends in lawful "
     "disposal or authorised recovery. Emptying and conveyance move waste between these stages; "
     "they are neither treatment nor disposal."),
    ("CM-SANITATION", "node", "S05", "san-emptying-conveyance", {},
     "Off-site routes; worker protection and traceability.",
     "Moves waste between stages, never its treatment or final disposal; worker protection and "
     "traceability."),
    ("CM-SANITATION", "addvalue", "minimum", "criteria",
     {"metric": "a permitted endpoint identified for every collected stream", "compare": "=",
      "target": 1.0, "unit": "pass", "state": "assumed", "basis": "the need's minimum threshold",
      "source": None, "locator": "", "research": "", "condition": "", "note": ""}),
    ("CM-SANITATION", "addvalue", "baseline", "criteria",
     {"metric": "treatment performance for greywater", "compare": ">=", "target": None,
      "unit": "", "state": "unknown", "basis": "", "source": None, "locator": "",
      "research": "map:CM-SANITATION:QA1", "condition": "greywater is treated on the premises",
      "note": ""}),

    # ---- ELECTRIC: the backup node is technology neutral (the capability
    # record is corrected below); its note says so.
    ("CM-ELECTRIC", "node", "E04", "elec-battery-storage", {},
     "Required for resilient service; hazard controls and duration from the service profile.",
     "Any route that serves the agreed critical loads for the required duration: battery, "
     "permitted or hired generator, shared backup or a non-electrical fallback; hazard controls "
     "by route, duration from the service profile."),
    ("CM-ELECTRIC", "maplist", "external_dependencies",
     "inverters, batteries and protective devices (bought)",
     "inverters, batteries, generators and protective devices (bought)"),

    # ---- PRESERVE: monitoring where food is held in cold or cool humid
    # storage; harvest cleaning where the household stores its own harvest.
    *[("CM-PRESERVE", "rule", lv, PRESERVE_OLD, PRESERVE_RULE) for lv in mapqa.LEVELS],
    ("CM-PRESERVE", "node", "P02", "food-harvest-cleaning", {"optional": True},
     "Avoid spreading contamination; safe water when washing.",
     "Where the household stores produce it harvests; the steps follow the commodity (dry "
     "handling for grain and pulses, washing and grading for roots). Avoid spreading "
     "contamination; safe water when washing."),
    ("CM-PRESERVE", "node", "P10", "store-cold-chain-monitoring", {"optional": True},
     "Calibrated instruments where required; reject and quarantine process.",
     "Where food is held in chilled, frozen or cool humid storage. Calibrated instruments where "
     "required; reject and quarantine process."),

    # ---- THERMAL: the same health and safety criteria at every level;
    # summer heat stated where the assessment finds a risk.
    ("CM-THERMAL", "rule", "minimum",
     "ALL(shel-building-energy-design, shel-moisture-exclusion, shel-ventilation-moisture, "
     "space-heating-cold-climate)",
     ALL("shel-building-energy-design", "shel-moisture-exclusion", "shel-ventilation-moisture",
         "space-heating-cold-climate", IF(OVERHEAT, "shel-overheating-control"))),
    ("CM-THERMAL", "copyvalue", "minimum",
     "no hazard from combustion appliances (CO alarm, flue checked)", "=",
     ["baseline", "improved"]),
    ("CM-THERMAL", "valuecond", "no hazard from combustion appliances (CO alarm, flue checked)",
     COMBUSTION),
    ("CM-THERMAL", "copyvalue", "baseline", "occupied hours within the agreed temperature range",
     ">=", ["improved"]),
    ("CM-THERMAL", "copyvalue", "baseline", "relative humidity in occupied rooms", "<=",
     ["improved"]),
    ("CM-THERMAL", "copyvalue", "baseline", "no persistent dampness or mould", "=", ["improved"]),
    ("CM-THERMAL", "addvalue", "minimum", "criteria",
     {"metric": "no water entering occupied rooms", "compare": "=", "target": 1.0,
      "unit": "pass", "state": "assumed", "basis": "the need's minimum threshold (weatherproof)",
      "source": None, "locator": "", "research": "", "condition": "", "note": ""}),
    *[("CM-THERMAL", "addvalue", lv, "criteria",
       {"metric": "indoor temperature in occupied rooms in the warm season", "compare": "<=",
        "target": None, "unit": "°C", "state": "unknown", "basis": "", "source": None,
        "locator": "", "research": "map:CM-THERMAL:QA1", "condition": OVERHEAT, "note": ""})
      for lv in mapqa.LEVELS],

    # ---- CLOTHING: durable purchase, repair and shared services can meet
    # every level; making things is required only where it is worthwhile.
    ("CM-CLOTHING", "rule", "improved",
     "ALL(clo-needs-assessment, clo-fabric-supply, san-bathing-laundry, "
     "textile-clothing-production, clo-garment-assembly, clo-footwear-care, clo-textile-reuse, "
     "IF[a hazard assessment shows an activity needs protective clothing](clo-protective-"
     "clothing), IF[measured labour, cost and durability justify knitting or weaving]"
     "(clo-knit-weave))",
     ALL(*CLO_BASE, IF(MAKING, "clo-garment-assembly"), "clo-footwear-care", "clo-textile-reuse",
         IF(PPE, "clo-protective-clothing"), IF(KNIT, "clo-knit-weave"))),
    ("CM-CLOTHING", "rulelabel", "improved", "repeatable shared textile production",
     "longer service at predictable cost"),
    ("CM-CLOTHING", "rulenote", "improved", "",
     "The baseline capabilities; the level differs in service life, cost and replacement demand, "
     "met by durable purchase, repair and shared services as well as by making."),
    ("CM-CLOTHING", "node", "CLO05", "clo-garment-assembly", {"optional": True},
     "Where worthwhile at baseline; required at the improved level.",
     "Only where the repair basket shows making is worthwhile, at baseline and improved."),
    ("CM-CLOTHING", "need", "improved_threshold",
     "Shared textile capability delivers repeatable useful products with acceptable durability, "
     "predictable cost and reduced replacement demand.",
     "Clothing and household textiles last longer at predictable cost, with less replacement: "
     "durable purchase, repair and shared services, and making where it is worthwhile."),
    ("CM-CLOTHING", "level", "improved", "outcome",
     "Shared textile capability delivers repeatable useful products with acceptable durability, "
     "predictable cost and reduced replacement demand.",
     "Clothing and household textiles last longer at predictable cost, with less replacement."),
    ("CM-CLOTHING", "level", "improved", "conditions", "Repeat builds in use over seasons.",
     "Several seasons of use."),
    ("CM-CLOTHING", "level", "improved", "demand",
     "Repeat products for the households' recurring needs.",
     "The household's recurring clothing and textile needs."),
    ("CM-CLOTHING", "level", "improved", "acceptance",
     "Repeat builds, wear and use feedback, cost comparison with durable purchased alternatives.",
     "Wear and use records over seasons; cost of durable purchase, repair and making compared."),
    ("CM-CLOTHING", "level", "improved", "verification",
     "Repeat builds, wear and use feedback, cost compared with durable purchased alternatives.",
     "Wear and use records over seasons; cost of durable purchase, repair and making compared."),
    ("CM-CLOTHING", "valuecond", "repeat products per year", MAKING),
    ("CM-CLOTHING", "metric", "improved", "service life relative to durable purchased alternatives",
     "garment service life relative to baseline"),

    # ---- COMMS: the improved requirements rest on the improved outcome;
    # off-grid messaging by any means. (CO06's approved record still names
    # LoRaWAN: a maintainer decision, not changed here.)
    ("CM-COMMS", "node", "CO05", "comms-offgrid-messaging", {}, "Required for the improved level.",
     "Any means that reaches the neighbours without public networks: licence-free radio, a mesh "
     "messenger, or an agreed check-in where they are close. Required at the improved level."),
    ("CM-COMMS", "value", "improved", "independent internet paths", {"state": "assumed"},
     {"basis": "the improved outcome: service through the loss of any one path needs a second "
               "path that does not share its failure (another medium or operator)"}),
    ("CM-COMMS", "value", "improved", "each path fails over to the other", {"state": "assumed"},
     {"basis": "the improved outcome: service through the loss of any one path"}),
    ("CM-COMMS", "level", "improved", "note", "",
     "Both requirements follow from the improved outcome, not from a standard: a second "
     "independent internet path so the loss of one leaves service, and messaging with neighbours "
     "for when public networks fail together, as in a long power cut."),

    # ---- INFRA: drainage, zoning and structures where the site and the
    # declared activities call for them.
    ("CM-INFRA", "rule", "baseline", INFRA_OLD, ALL(*INFRA_BASE)),
    ("CM-INFRA", "rule", "improved", INFRA_OLD, ALL(*INFRA_BASE)),
    ("CM-INFRA", "rulenote", "baseline", "where services are extended or connected.",
     "where services are extended or connected; drainage, zoning and structures where the "
     "assessment or the declared activities call for them."),
    ("CM-INFRA", "node", "INF04", "infra-surface-water-drainage", {"optional": True}, "",
     "Where the assessment finds surface water or erosion affecting the premises or routes."),
    ("CM-INFRA", "node", "INF06", "shel-structure-envelope", {"optional": True},
     "Sheltered, secure usable space:",
     "Where the declared activities need sheltered or secure space:"),
    ("CM-INFRA", "node", "INF07", "infra-zoning-fencing", {"optional": True}, "",
     "Where the assessment finds dangerous areas, or activities or animals to keep apart."),
    ("CM-INFRA", "valuecond", "usable area by activity after expansion",
     "the premises are expanded"),
]


# ------------------------------------------------------ capability records
# Candidates only. Each change names the value it replaces; a callable
# derives the new value from the current one.

def _battery_failures(old: list[str]) -> list[str]:
    return [f"battery route: {x}" for x in old] + [
        "generator route: carbon monoxide poisoning when run in or near an enclosed space",
        "generator route: backfeed into the grid or premises wiring without a transfer switch",
        "generator route: fuel storage fire; fuel degraded or used up in a long outage",
        "any route: too small for the critical loads or the outage to be covered",
        "any route: transfer never tested"]


CAPABILITIES = {
    "elec-battery-storage": {
        "name": ("Store energy or access dispatchable backup",
                 "Supply critical loads through an outage"),
        "description": (
            "Batteries with a management system that protects the cells, a permitted generator, "
            "shared backup, or a non-electrical fallback for selected loads, sized to the "
            "required duration.",
            "Supply for the agreed critical loads, for the required duration, when the normal "
            "supply fails: a battery with a management system and inverter, a permitted or hired "
            "generator, a shared backup, or a non-electrical fallback for selected loads. The "
            "route follows from the load profile and the outage to be covered; each route has its "
            "own hazards and controls."),
        "purpose": ("Match supply and demand across day and night.",
                    "Keep the critical loads served through an outage."),
        "failure_modes": (None, _battery_failures),
        "routes": (["Battery and inverter", "Permitted generator", "Shared backup",
                    "Non-electrical fallback for selected loads"],
                   [{"name": "Battery and inverter", "access": "purchase",
                     "note": "With a battery management system that protects the cells."},
                    {"name": "Permitted generator", "access": "purchase",
                     "note": "Portable for selected loads, or fixed with a transfer switch "
                             "(elec-engine-generation)."},
                    {"name": "Hired generator", "access": "hire",
                     "note": "elec-engine-generation"},
                    {"name": "Shared backup", "access": "shared"},
                    {"name": "Non-electrical fallback for selected loads", "access": "manual"}]),
    },
    "water-filtration": {
        "name": ("Turbidity reduction and pathogen removal by settling and filtration",
                 "Reduce turbidity and remove pathogens physically"),
    },
    "shel-insulation-airtightness": {
        "name": ("Thermal insulation and airtightness",
                 "Limit heat loss through the building envelope"),
    },
    "store-hermetic-dry-storage": {
        "name": ("Hermetic and dry grain storage", "Store dry grain and pulses safely"),
        "description": (
            "Storing dried grain and pulses in airtight containers so insects die from low oxygen "
            "and moisture stays stable.",
            "Storing dried grain and pulses so moisture stays low and pests are controlled: sealed "
            "(hermetic) containers, in which low oxygen kills insects, or dry ventilated bins."),
    },
    "store-root-cellar": {
        "name": ("Cool, humid storage (root cellars)", "Keep produce cool and humid"),
        "description": (
            "Underground or earth-sheltered stores holding produce near 0-4 °C at high humidity "
            "with ventilation.",
            "Holding roots, cabbages and apples near 0-4 °C at high humidity with ventilation: a "
            "root cellar, an existing cool room or an insulated store."),
    },
    "clo-fabric-supply": {
        "name": ("Obtain suitable fabrics and supplies", "Obtain garments, fabrics and supplies"),
        "description": (
            "Fabric, thread, fasteners and garments of known fibre and care, safely sourced.",
            "Garments, fabric, thread and fasteners of known fibre and care: bought new or used, "
            "reclaimed or shared."),
        "routes": (["Purchased fabric or garments", "Known clean reclaimed textile",
                    "Shared supplies"],
                   [{"name": "Bought garments, new or used", "access": "purchase"},
                    {"name": "Bought fabric, thread and fasteners", "access": "purchase"},
                    {"name": "Known clean reclaimed textile", "access": "restore"},
                    {"name": "Shared supplies", "access": "shared"}]),
    },
    "san-greywater-treatment": {
        "routes": ([], [{"name": "Sewer to municipal treatment", "access": "service"},
                        {"name": "Approved on-site treatment system", "access": "purchase",
                         "note": "Competent design and approval where the law of the place of "
                                 "use requires them."},
                        {"name": "Licensed collection and treatment", "access": "service"}]),
    },
    "san-urine-management": {
        "routes": ([], [{"name": "Urine-diverting toilet with a storage tank",
                         "access": "purchase"},
                        {"name": "Authorised collection", "access": "service"}]),
    },
}

NEW_CAPABILITIES = [{
    "code": "food-basket-planning", "name": "Plan a sufficient household food basket",
    "description": "The household's food planned as a basket of foods by month, checked against "
                   "energy and nutrient references with food composition data, and compared each "
                   "season with what is grown, stored and bought.",
    "purpose": "Shows whether the food supply is sufficient, and where the gaps are.",
    "failure_modes": ["composition data for another region or variety",
                      "a population reference used where individual needs differ (age, "
                      "pregnancy, illness)"],
    "confidence": "unknown", "safety_critical": False,
    "routes": [{"name": "Basket plan with food composition tables", "access": "manual"},
               {"name": "Nutrition advice service", "access": "service"},
               {"name": "Diet-planning software with composition data", "access": "other"}],
}]

LINKS = [
    {"capability": "food-basket-planning", "category": "Food and nutrition",
     "need": "food-production-year-round", "relevance": "required", "note": "CM-FOOD FD17",
     "state": "INFERRED"},
    {"capability": "san-greywater-treatment", "category": "Sanitation and hygiene",
     "need": "safe-excreta-management", "relevance": "required",
     "note": "CM-SANITATION S10: every greywater stream is treated.", "state": "INFERRED"},
    {"capability": "san-urine-management", "category": "Sanitation and hygiene",
     "need": "safe-excreta-management", "relevance": "supporting",
     "note": "CM-SANITATION S11: only where urine is diverted.", "state": "INFERRED"},
]

#: Changes to existing edges: (capability, requires) -> (old fields, new fields).
EDGE_CHANGES = {
    ("food-field-crops-soil-fertility", "food-seed-commons"): (
        {"kind": "requires", "note": ""},
        {"kind": "benefits-from", "note": "seed saved, bought or exchanged"}),
    ("elec-battery-storage", "elec-engine-generation"): (
        {"condition": "permitted generator route"},
        {"condition": "generator route, bought or hired",
         "note": "CM-ELECTRIC E04: the generator routes"}),
    ("san-lawful-disposal", "san-excreta-treatment"): (
        {"condition": "", "any_group": ""},
        {"condition": "the stream carries human pathogens", "any_group": "treatment"}),
    **{(c, "food-harvest-cleaning"): ({"condition": ""}, {"condition": OWN_HARVEST})
       for c in ("off-grid-cold-storage", "store-drying", "store-fermentation-canning",
                 "store-hermetic-dry-storage", "store-root-cellar",
                 "store-thermal-preservation")},
}
NEW_EDGES = [
    {"capability": "san-lawful-disposal", "requires": "san-greywater-treatment",
     "kind": "requires", "condition": "the stream carries human pathogens",
     "any_group": "treatment", "note": "CM-SANITATION S07 -> S10", "state": "INFERRED"},
    {"capability": "san-greywater-treatment", "requires": "san-stream-separation",
     "kind": "requires", "note": "CM-SANITATION S10 -> S04", "state": "INFERRED"},
    {"capability": "san-urine-management", "requires": "san-stream-separation",
     "kind": "requires", "note": "CM-SANITATION S11 -> S04", "state": "INFERRED"},
]
#: Edges the renamed backup capability makes wrong: rejected through the
#: decision endpoint (an approved decision restores one).
REJECT_EDGES = {
    ("trans-electric-drive-control", "elec-battery-storage"):
        "elec-battery-storage is now the backup supply for critical loads (map corrections "
        "2026-12-14); a vehicle's traction battery is part of the electric-assist route, not "
        "this capability.",
}
DEP_FIELDS = closeout.DEP_FIELDS


# ------------------------------------------------------------------ apply

def _level_value(t: dict, metric: str, compare: str | None = None):
    hit = [(f, v) for f in ("capacity", "criteria", "reliability") for v in t.get(f) or []
           if v["metric"] == metric and (compare is None or v.get("compare") == compare)]
    return hit


def edit(need: dict, e: tuple, problems: list[str]) -> None:
    key, kind, *a = e
    m = need["map"]
    rules = {r["level"]: r for r in m.get("rules") or []}
    where = f"{key} {kind} {a[0] if a and isinstance(a[0], str) else ''}"
    if kind == "rule":
        r = rules.get(a[0])
        if r is None or render(r["expr"]) != a[1]:
            problems.append(f"{where}: the rule is not as written: "
                            f"{render(r['expr']) if r else None!r}")
            return
        r["expr"] = copy.deepcopy(a[2])
    elif kind in ("rulenote", "rulelabel"):
        r = rules.get(a[0])
        field = "note" if kind == "rulenote" else "label"
        if r is None:
            problems.append(f"{where}: no rule")
        elif kind == "rulelabel" and r.get(field) != a[1]:
            problems.append(f"{where}: label is {r.get(field)!r}")
        else:
            r[field] = closeout._once(r.get(field) or "", a[1], a[2], where, problems)
    elif kind == "dropnode":
        hit = [n for n in m["nodes"] if n["key"] == a[0] and n["capability"] == a[1]]
        if len(hit) != 1:
            problems.append(f"{where}: no node {a[0]} {a[1]}")
        else:
            m["nodes"].remove(hit[0])
    elif kind == "addnode":
        node = a[0]
        if any(n["key"] == node["key"] or n["capability"] == node["capability"]
               for n in m["nodes"]):
            problems.append(f"{key} addnode {node['key']}: key or capability already in the map")
        else:
            m["nodes"].append(copy.deepcopy(node))
    elif kind == "node":
        node = next((n for n in m["nodes"] if n["key"] == a[0] and n["capability"] == a[1]), None)
        if node is None:
            problems.append(f"{where}: no node {a[0]} {a[1]}")
            return
        node.update(a[2])
        node["note"] = closeout._once(node.get("note") or "", a[3], a[4], where, problems)
    elif kind == "maplist":
        items = m.get(a[0]) or []
        if items.count(a[1]) != 1:
            problems.append(f"{where}: {a[1]!r} not in the list once")
        else:
            items[items.index(a[1])] = a[2]
    elif kind == "addset":
        sets = m.setdefault("sets", {})
        if a[0] in sets:
            problems.append(f"{where}: set exists")
        else:
            sets[a[0]] = copy.deepcopy(a[1])
    elif kind == "copyvalue":
        hit = _level_value(m["thresholds"][a[0]], a[1], a[2])
        if len(hit) != 1:
            problems.append(f"{where}: {a[1]} {a[2]} not found once at {a[0]}")
            return
        group, value = hit[0]
        for lv in a[3]:
            t = m["thresholds"][lv]
            if _level_value(t, a[1], a[2]):
                problems.append(f"{where}: {a[1]} already at {lv}")
                continue
            t.setdefault(group, []).append(copy.deepcopy(value))
    elif kind == "addvalue":
        t = m["thresholds"][a[0]]
        if _level_value(t, a[2]["metric"]):
            problems.append(f"{where}: {a[2]['metric']} already at {a[0]}")
        else:
            t.setdefault(a[1], []).append(copy.deepcopy(a[2]))
    elif kind == "value":
        hit = _level_value(m["thresholds"][a[0]], a[1])
        if len(hit) != 1 or any(hit[0][1].get(k) != v for k, v in a[2].items()):
            problems.append(f"{where}: {a[1]} not found once as {a[2]}")
            return
        hit[0][1].update(a[3])
    else:
        closeout.edit(need, e, problems)


def _cap_record(cap: dict) -> dict:
    rec = {k: cap.get(k) for k in apply_qa.CAP_FIELDS}
    rec["routes"] = [{k: v for k, v in r.items() if v not in (None, "") or k == "name"}
                     for r in cap.get("routes") or []]
    rec["bootstrap_level"] = cap.get("bootstrap") or None
    return rec


def corrected(export: dict) -> tuple[dict, list, list[str]]:
    g = copy.deepcopy(export)
    problems: list[str] = []
    if g.get("graph_revision") not in (REVISION, None):
        print(f"note: export at revision {g.get('graph_revision')}, written against {REVISION}")
    cats = {c["id"]: c["name"] for c in g["categories"]}
    needs = {(n.get("map") or {}).get("key"): n for n in g["needs"] if n.get("map")}
    caps = {c["code"]: c for c in g["capabilities"]}

    # Capability records first: map nodes and links name them.
    cap_rows = []
    for code, changes in CAPABILITIES.items():
        cap = caps.get(code)
        if cap is None or cap["status"] != "candidate":
            problems.append(f"{code}: {'missing' if cap is None else cap['status']}; "
                            "only candidates are corrected")
            continue
        for field, (old, new) in changes.items():
            current = cap.get(field)
            if field == "routes":
                if [r["name"] for r in current or []] != old:
                    problems.append(f"{code} routes are not {old}")
                    continue
            elif old is not None and current != old:
                problems.append(f"{code} {field} is not as written: {str(current)[:60]!r}")
                continue
            cap[field] = new(current or []) if callable(new) else copy.deepcopy(new)
        cap_rows.append(_cap_record(cap))
    for new in NEW_CAPABILITIES:
        if new["code"] in caps:
            problems.append(f"{new['code']} already exists")
            continue
        g["capabilities"].append({**new, "status": "candidate", "bootstrap": None})
        caps[new["code"]] = g["capabilities"][-1]
        cap_rows.append(copy.deepcopy(new))

    # Map edits.
    touched: list[str] = []
    dropped: dict[str, list[tuple[str, str]]] = {}
    for e in MAPS:
        need = needs.get(e[0])
        if need is None:
            problems.append(f"{e[0]}: no such map")
            continue
        if need["status"] != "candidate":
            problems.append(f"{e[0]}: {need['status']}; only candidate maps are corrected here")
            continue
        edit(need, e, problems)
        if e[1] == "dropnode":
            dropped.setdefault(e[0], []).append((e[3], e[4]))
        if e[0] not in touched:
            touched.append(e[0])

    # Links: new ones, and the notes of links from dropped nodes.
    links = [dict(x) for x in LINKS]
    for key, gone in dropped.items():
        code = needs[key]["code"]
        for cap_code, reason in gone:
            hit = [x for x in g["links"] if x["capability"] == cap_code and x["need"] == code]
            if len(hit) != 1:
                problems.append(f"{key}: link {cap_code} -> {code} not found once")
                continue
            hit[0]["note"] = f"Not a node of {key} since 2026-12-14: {reason}."
            hit[0]["relevance"] = "supporting"
            links.append({k: hit[0].get(k) for k in ("capability", "category", "need",
                                                       "relevance", "note", "state", "source",
                                                       "locator")})
    for x in LINKS:
        hit = [y for y in g["links"] if y["capability"] == x["capability"]
               and y["need"] == x["need"]]
        if hit:
            hit[0].update(x)
        else:
            g["links"].append({**x, "source": None, "locator": ""})

    # Dependencies.
    deps = []
    for (cap, req), (old, new) in EDGE_CHANGES.items():
        hit = [x for x in g["dependencies"] if x["capability"] == cap and x["requires"] == req]
        if len(hit) != 1 or any(hit[0].get(k) != v for k, v in old.items()):
            problems.append(f"{cap} -> {req}: not one edge with {old}")
            continue
        hit[0].update(new)
        deps.append({k: hit[0].get(k) for k in DEP_FIELDS})
    for d in NEW_EDGES:
        if any(x["capability"] == d["capability"] and x["requires"] == d["requires"]
               for x in g["dependencies"]):
            problems.append(f"{d['capability']} -> {d['requires']} already exists")
        full = {k: d.get(k, None if k == "source" else "") for k in DEP_FIELDS}
        g["dependencies"].append(full)
        deps.append(full)
    for (cap, req) in REJECT_EDGES:
        hit = [x for x in g["dependencies"] if x["capability"] == cap and x["requires"] == req]
        if len(hit) != 1:
            problems.append(f"{cap} -> {req}: not one edge to reject")
        for x in hit:
            g["dependencies"].remove(x)

    updates = [{"origin": "maintainer", "proposed_by": PROPOSED_BY,
                "summary": f"{WHY}: capability records, links and dependencies",
                "capabilities": cap_rows, "links": links, "dependencies": deps}]
    for key in touched:
        need = needs[key]
        keys = {n["key"] for n in need["map"]["nodes"]}
        codes = {n["capability"] for n in need["map"]["nodes"]}
        for r in need["map"]["rules"]:
            for leaf in leaves(r["expr"]):
                if leaf not in keys | codes:
                    problems.append(f"{key} {r['level']}: {leaf} is not a node of the map")
        row = {k: need.get(k) for k in apply_qa.NEED_FIELDS if need.get(k) is not None}
        row["category"] = cats[need["category_id"]]
        row["map"] = need["map"]
        updates.append({"origin": "maintainer", "proposed_by": PROPOSED_BY,
                        "summary": f"{WHY}: {key} ({need['code']})", "needs": [row]})
    return g, updates, problems


def cases(g: dict, keys: list[str]) -> dict:
    """The corrected rules, levels, sets, covers and safety-critical codes of
    each map, as tests/map_corrections_cases.json holds them."""
    caps = {c["code"]: c for c in g["capabilities"]}
    out = {}
    for n in g["needs"]:
        m = n.get("map") or {}
        if m.get("key") not in keys:
            continue
        rules = {r["level"]: r["expr"] for r in m["rules"]}
        out[m["key"]] = {
            "levels": {lv: {"rule": rules[lv], "level": m["thresholds"][lv]}
                       for lv in mapqa.LEVELS},
            "sets": {s: v["members"] for s, v in (m.get("sets") or {}).items()},
            "covers": {x["capability"]: x["covers"] for x in m["nodes"] if x.get("covers")},
            "safety_critical": sorted(x["capability"] for x in m["nodes"]
                                      if caps.get(x["capability"], {}).get("safety_critical"))}
    return out


def rollback(export: dict, updates: list[dict]) -> dict:
    """The records the updates touch as EXPORT holds them, to post back;
    what did not exist before is rejected, the rejected edges restored."""
    cats = {c["id"]: c["name"] for c in export["categories"]}
    needs = {n["code"]: n for n in export["needs"]}
    caps = {c["code"]: c for c in export["capabilities"]}
    deps = {(d["capability"], d["requires"]): d for d in export["dependencies"]}
    links = {(x["capability"], x["need"], x["category"]): x for x in export["links"]}
    old = {"origin": "maintainer", "proposed_by": f"{PROPOSED_BY} (rollback)",
           "summary": f"{WHY}: rollback to revision {export.get('graph_revision')}",
           "needs": [], "capabilities": [], "links": [], "dependencies": []}
    reject = {"capabilities": [], "dependencies": [], "links": []}
    for u in updates:
        for n in u.get("needs", []):
            row = {k: needs[n["code"]].get(k) for k in apply_qa.NEED_FIELDS
                   if needs[n["code"]].get(k) is not None}
            old["needs"].append({**row, "category": cats[needs[n["code"]]["category_id"]],
                                 "map": needs[n["code"]]["map"]})
        for c in u.get("capabilities", []):
            if c["code"] in caps:
                old["capabilities"].append(_cap_record(caps[c["code"]]))
            else:
                reject["capabilities"].append(c["code"])
        for x in u.get("links", []):
            k = (x["capability"], x["need"], x["category"])
            if k in links:
                old["links"].append(dict(links[k]))
            else:
                reject["links"].append(list(k))
        for d in u.get("dependencies", []):
            k = (d["capability"], d["requires"])
            if k in deps:
                old["dependencies"].append({f: deps[k].get(f) for f in DEP_FIELDS})
            else:
                reject["dependencies"].append(list(k))
    return {"updates": [old], "reject": reject, "restore": [list(k) for k in REJECT_EDGES]}


def post_rollback(api: str, rb: dict) -> None:
    """Post a rollback written by rollback(): records back, new ones rejected."""
    for u in rb["updates"]:
        print(u["summary"], apply_qa.call(api, "POST", "/graph/updates", u)["counts"])
    ids = {c["code"]: c["id"] for c in apply_qa.call(
        api, "GET", "/graph/export?candidates=true")["capabilities"]}
    note, by = "rollback of the map corrections of 2026-12-14", f"{PROPOSED_BY} (rollback)"
    for code in rb["reject"]["capabilities"]:
        print("reject", code, apply_qa.call(api, "POST", f"/graph/capabilities/{ids[code]}/decision",
                                            {"decision": "rejected", "note": note,
                                             "decided_by": by}))
    for cap, req in rb["reject"]["dependencies"] + rb["restore"]:
        rec = apply_qa.call(api, "GET", f"/graph/capabilities/{ids[req]}")
        for x in rec["required_by"]:
            if x["capability"] == cap:
                decision = "approved" if [cap, req] in rb["restore"] else "rejected"
                print(decision, cap, "->", req, apply_qa.call(
                    api, "POST", f"/graph/dependencies/{x['id']}/decision",
                    {"decision": decision, "note": note, "decided_by": by}))
    for cap, need, category in rb["reject"]["links"]:
        rec = apply_qa.call(api, "GET", f"/graph/capabilities/{ids[cap]}")
        for x in rec["serves"]:
            if x["need"] == need and x["category"] == category:
                print("reject link", cap, "->", need, apply_qa.call(
                    api, "POST", f"/graph/links/{x['id']}/decision",
                    {"decision": "rejected", "note": note, "decided_by": by}))


def main(argv):
    if argv[1] == "--rollback":
        post_rollback(argv[3].rstrip("/"), json.loads(Path(argv[2]).read_text()))
        return 0
    export = json.loads(Path(argv[1]).read_text())
    tasks = json.loads(Path(argv[2]).read_text())
    tasks = tasks if isinstance(tasks, list) else tasks.get("tasks", [])
    out = Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    g, updates, problems = corrected(export)
    before = mapqa.run(export, tasks)
    res = mapqa.run(g, tasks)
    keys = sorted({e[0] for e in MAPS})
    (out / "updates.json").write_text(json.dumps(updates, indent=1, ensure_ascii=False))
    (out / "payload.json").write_text(json.dumps(
        {"updates": updates, "tasks": [], "decided_by": PROPOSED_BY}, ensure_ascii=False))
    (out / "corrected-export.json").write_text(json.dumps(g, ensure_ascii=False))
    (out / "rollback.json").write_text(json.dumps(rollback(export, updates), ensure_ascii=False))
    (out / "findings.json").write_text(json.dumps(res["findings"], indent=1, ensure_ascii=False))
    (out / "cases.json").write_text(json.dumps(
        {"source": f"graph export at revision {export.get('graph_revision')} with "
                   "ops/graph/2026-12-14-corrections applied; rules, levels and sets copied, "
                   "not computed",
         "maps": cases(g, keys)}, indent=1, ensure_ascii=False))

    def mine(r):
        return [f for f in r["findings"] if any(k in f["record"] for k in keys)]
    print(json.dumps({"updates": len(updates),
                      "before": before["summary"]["by_check"],
                      "after": res["summary"]["by_check"],
                      "nine maps before": sorted({f["check"] for f in mine(before)}),
                      "nine maps after": sorted({f["check"] for f in mine(res)})}, indent=1))
    for f in mine(res):
        if f["severity"] != "gap":
            print(" after:", f["severity"], f["check"], f["record"], "|", f["observed"])
    if apply_qa.private_names(json.dumps(updates, ensure_ascii=False)):
        problems.append("a private place name is in the payload (country level only)")
    problems += [f"{f['check']}: {f['record']}: {f['observed']}" for f in res["findings"]
                 if f["severity"] in ("error", "warning")]
    if problems:
        print("PROBLEMS:")
        for x in problems:
            print(" -", x)
        return 1
    if "--post" in argv:
        api = argv[argv.index("--post") + 1].rstrip("/")
        skipped = []
        for u in updates:
            result = apply_qa.call(api, "POST", "/graph/updates", u)
            skipped += [f"{u['summary']}: {s}" for s in result["skipped"]]
            print(u["summary"], result["counts"])
        for (cap, req), note in REJECT_EDGES.items():
            cid = next(c["id"] for c in export["capabilities"] if c["code"] == req)
            rec = apply_qa.call(api, "GET", f"/graph/capabilities/{cid}")
            hit = [x for x in rec["required_by"] if x["capability"] == cap
                   and x["status"] == "active"]
            for x in hit:
                print("reject", cap, "->", req, apply_qa.call(
                    api, "POST", f"/graph/dependencies/{x['id']}/decision",
                    {"decision": "rejected", "note": note, "decided_by": PROPOSED_BY}))
            if len(hit) != 1:
                skipped.append(f"reject {cap} -> {req}: {len(hit)} active edges")
        if skipped:
            print("SKIPPED:")
            for s in skipped:
                print(" -", s)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
