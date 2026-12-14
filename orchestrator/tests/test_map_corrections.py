"""Targeted regression cases for the corrections of the nine candidate maps
(maintainer instruction 2026-12-14, section 3.2; ops/graph/2026-12-14-corrections).

The rules, levels and sets are the corrected maps, copied into
map_corrections_cases.json. Each case is one household's situation, chosen
to exercise one correction; its expected state was written from what the
level's outcome says, using the state meanings of acceptance.STATES, before
the case was run. The same assistant wrote the corrections and these
expectations: the maintainer decides whether they are right."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from acceptance import evaluate_level  # noqa: E402

MAPS = json.loads((Path(__file__).parent / "map_corrections_cases.json").read_text())["maps"]

SATISFIED = "satisfied within a defined operating envelope"
NOT_SATISFIED = "not satisfied"
PENDING = "validation pending"
MISSING = {"acceptance criteria defined", "implementation route selected",
           "implementation available"}

GRAVITY = "the source does not deliver water by gravity"
CHLORINATED, UNCHLORINATED = "the supply is chlorinated", "the supply is not chlorinated"
HAZARD = "the source test finds a hazard that source protection does not control"
WINTER = "stored food does not cover winter fruit and vegetable needs"
SEED = "the varieties the crop plan needs cannot be obtained reliably"
SOIL_WATER = "the soil water assessment shows irrigation or drainage is needed"
LIVESTOCK = "small livestock are kept"
RUMINANTS = "goats or sheep are kept"
BEES = "bees are kept"
OFF_PREMISES = "waste is emptied or piped off the premises"
URINE = "urine is diverted"
COOL_STORE = "food is held in chilled, frozen or cool humid storage"
OWN_HARVEST = "the household stores produce it harvests"
COLD = {"chilled storage is used": False, "frozen storage is used": False,
        "low-acid foods are canned": False}
OVERHEAT = "the assessment shows a summer overheating risk"
INSULATE = "the heat-loss assessment shows insulation or airtightness work is needed"
HEAT_STORE = "heat is produced at other times or places than it is used"
COMBUSTION = "combustion appliances are used in the building"
MAKING = "the repair basket shows making simple garments or textiles is worthwhile"
KNIT = "measured labour, cost and durability justify knitting or weaving"
PPE = "a hazard assessment shows an activity needs protective clothing"
SENSORS = "readings from sensors elsewhere on the property must reach the household"
SURFACE = "the assessment finds surface water or erosion affecting the premises or routes"
ZONES = "the assessment finds dangerous areas, or activities or animals to keep apart"
SHELTER = "the declared activities need sheltered or secure space"
FOUNDATIONS = "new or altered foundations are needed"
UTILITIES = "power, water or sanitation services are extended to or connected at the premises"


def codes(expr):
    """The capabilities a rule names (walked here, not by acceptance.leaves)."""
    if isinstance(expr, str):
        return [expr]
    (op, val), = expr.items()
    if op in ("all", "any"):
        return [c for x in val for c in codes(x)]
    return codes(val["then"] if op == "if" else val["each"])


def passing(v):
    """A measured value that meets the value's target."""
    t, cmp = v["target"], v.get("compare", ">=")
    if cmp == "<":
        return t - 1 if abs(t) >= 2 else t / 2
    return t + 1 if cmp == ">" else t


def assess(map_key, level, *, without=(), measured=None, sets=None, conditions=None):
    """The household: every capability of the rule operating with specific
    evidence and its approvals, except those ``without``; every value with a
    target measured at a passing value unless ``measured`` overrides it."""
    m, lv = MAPS[map_key], MAPS[map_key]["levels"][level]
    caps = {c: {"route": "chosen", "implementation": f"{c} in use", "operating": True,
                "evidence": "specific", "covers": m["covers"].get(c, {}),
                "safety_critical": c in m["safety_critical"],
                "approval": "operational authorisation"}
            for c in dict.fromkeys(codes(lv["rule"])) if c not in without}
    meas = {}
    for f in ("capacity", "criteria", "reliability"):
        for v in lv["level"].get(f) or []:
            if v["target"] is not None:
                meas[v["metric"]] = {"value": passing(v), "state": "evidenced"}
    for metric, value in (measured or {}).items():
        meas[metric] = {"value": value, "state": "evidenced"}
    obs = {"capabilities": caps, "measurements": meas, "envelope": "a household of four, all year"}
    state, why = evaluate_level(lv["level"], lv["rule"], obs, sets or {}, conditions or {})
    return state, " | ".join(why)


def test_the_maps_name_no_composite_route_or_technology_record():
    gone = {"water-household-treatment", "water-community-treatment",
            "food-field-crops-soil-fertility", "food-planning-distribution",
            "food-farm-tools-self-build", "food-aquaponics", "food-hydroponics",
            "food-growing-environment-control"}
    named = {c for m in MAPS.values() for lv in m["levels"].values() for c in codes(lv["rule"])}
    assert not gone & named


# ------------------------------------------------------------------- water

WATER = {GRAVITY: False, UNCHLORINATED: True, CHLORINATED: False}


def test_a_hazard_found_needs_treatment_at_the_water_minimum():
    state, why = assess("CM-WATER", "minimum", without={"water-lifting",
                                                         "water-treatment-selection"},
                        conditions={**WATER, HAZARD: True})
    assert state in MISSING and "required capabilities not all operating" in why


def test_a_source_with_no_hazard_needs_no_treatment_at_the_water_minimum():
    state, why = assess("CM-WATER", "minimum", without={"water-lifting",
                                                         "water-treatment-selection"},
                        conditions={**WATER, HAZARD: False},
                        measured={"thermotolerant coliforms at the point of delivery "
                                  "(unchlorinated)": 0})
    assert state == SATISFIED, why


def test_emergency_treatment_waits_on_its_capacity_target():
    state, why = assess("CM-WATER", "minimum", without={"water-lifting"},
                        conditions={**WATER, HAZARD: True})
    assert state == PENDING and "treatment capacity where treatment is needed" in why


def test_one_treatment_capability_serves_any_scale_at_the_water_baseline():
    state, why = assess("CM-WATER", "baseline", without={"water-lifting"},
                        conditions={**WATER, HAZARD: True})
    assert state == PENDING and "required capabilities" not in why


# --------------------------------------------------------------------- food

FOOD = {WINTER: True, SOIL_WATER: False, SEED: False, LIVESTOCK: False,
        RUMINANTS: False, BEES: False}


def test_a_household_that_buys_its_seed_meets_the_improved_food_rule():
    state, why = assess("CM-FOOD", "improved", conditions=FOOD,
                        without={"food-seed-commons", "food-small-livestock",
                                 "soil-water-management"})
    assert state == PENDING and "required capabilities" not in why


def test_seed_saving_is_required_where_the_varieties_cannot_be_obtained():
    state, why = assess("CM-FOOD", "improved", conditions={**FOOD, SEED: True},
                        without={"food-seed-commons", "food-small-livestock",
                                 "soil-water-management"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_the_energy_minimum_still_applies_at_the_healthy_diet_level():
    state, why = assess("CM-FOOD", "baseline", conditions=FOOD,
                        measured={"food energy per person per day": 1800})
    assert state == NOT_SATISFIED and "food energy per person per day" in why


def test_protein_above_the_ration_ceiling_does_not_fail_the_healthy_diet_level():
    state, why = assess("CM-FOOD", "baseline", conditions=FOOD,
                        measured={"energy from protein": 18})
    assert state == PENDING and "energy from protein" not in why


def test_too_little_fat_fails_the_improved_food_level():
    state, why = assess("CM-FOOD", "improved", conditions=FOOD,
                        measured={"energy from total fat": 12})
    assert state == NOT_SATISFIED and "energy from total fat" in why


def test_irrigation_or_drainage_is_required_where_the_assessment_calls_for_it():
    state, why = assess("CM-FOOD", "minimum", conditions={**FOOD, SOIL_WATER: True},
                        without={"soil-water-management"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_kept_goats_or_sheep_need_their_husbandry_at_the_improved_level():
    state, why = assess("CM-FOOD", "improved", conditions={**FOOD, RUMINANTS: True},
                        without={"food-seed-commons", "food-small-livestock",
                                 "soil-water-management", "food-small-ruminants-bees",
                                 "food-beekeeping"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_kept_bees_need_beekeeping_but_not_ruminant_husbandry():
    without = {"food-seed-commons", "food-small-livestock", "soil-water-management",
               "food-small-ruminants-bees"}
    state, why = assess("CM-FOOD", "improved", conditions={**FOOD, BEES: True},
                        without=without | {"food-beekeeping"})
    assert state in MISSING and "required capabilities not all operating" in why
    state, _ = assess("CM-FOOD", "improved", conditions={**FOOD, BEES: True}, without=without)
    assert state not in MISSING


# --------------------------------------------------------------- sanitation

SAN = {OFF_PREMISES: True, URINE: False, "faeces or sludge are treated on site": False,
       "greywater is treated on the premises": False}


def streams(*members):
    return {"waste-streams": list(members),
            "streams-needing-treatment": [x for x in members
                                          if x in ("faeces and urine", "greywater")]}


def test_emptying_alone_is_no_pathway_for_faeces():
    state, why = assess("CM-SANITATION", "baseline", conditions=SAN,
                        sets=streams("faeces and urine"),
                        without={"san-excreta-treatment", "san-lawful-disposal",
                                 "san-urine-management"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_removal_to_treatment_and_lawful_disposal_completes_the_faeces_pathway():
    state, why = assess("CM-SANITATION", "baseline", conditions=SAN,
                        sets=streams("faeces and urine"),
                        without={"san-nutrient-recovery", "san-greywater-treatment",
                                 "san-urine-management"})
    assert state == PENDING and "required capabilities" not in why


def test_untreated_greywater_fails_the_sanitation_baseline():
    state, why = assess("CM-SANITATION", "baseline", conditions=SAN,
                        sets=streams("greywater"),
                        without={"san-greywater-treatment", "san-urine-management"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_diverted_urine_needs_its_own_management():
    state, why = assess("CM-SANITATION", "baseline", conditions={**SAN, URINE: True},
                        sets=streams("faeces and urine"),
                        without={"san-urine-management"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_no_bathing_facility_fails_the_sanitation_baseline():
    state, why = assess("CM-SANITATION", "baseline", conditions=SAN,
                        sets=streams("faeces and urine"),
                        without={"san-nutrient-recovery", "san-greywater-treatment",
                                 "san-urine-management", "san-bathing-laundry"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_no_permitted_endpoint_fails_the_sanitation_minimum():
    state, why = assess("CM-SANITATION", "minimum",
                        measured={"a permitted endpoint identified for every collected "
                                  "stream": 0})
    assert state == NOT_SATISFIED and "permitted endpoint" in why


# ------------------------------------------------------------- preservation

ROUTES = ("store-hermetic-dry-storage", "store-root-cellar", "off-grid-cold-storage",
          "store-drying", "store-fermentation-canning", "store-thermal-preservation")


def test_bought_dry_goods_need_no_harvest_cleaning_or_cold_monitoring():
    state, why = assess("CM-PRESERVE", "minimum",
                        conditions={**COLD, OWN_HARVEST: False, COOL_STORE: False},
                        sets={"food-basket": ["grains and pulses"]},
                        without={"food-harvest-cleaning", "store-cold-chain-monitoring",
                                 *(set(ROUTES) - {"store-hermetic-dry-storage"})})
    assert state == PENDING and "required capabilities" not in why


def test_a_root_cellar_without_monitoring_fails_the_preserve_baseline():
    state, why = assess("CM-PRESERVE", "baseline",
                        conditions={**COLD, OWN_HARVEST: False, COOL_STORE: True},
                        sets={"food-basket": ["roots and tubers"]},
                        without={"store-cold-chain-monitoring"})
    assert state in MISSING and "required capabilities not all operating" in why


def test_stored_own_harvest_needs_harvest_cleaning():
    state, why = assess("CM-PRESERVE", "minimum",
                        conditions={**COLD, OWN_HARVEST: True, COOL_STORE: False},
                        sets={"food-basket": ["grains and pulses"]},
                        without={"food-harvest-cleaning"})
    assert state in MISSING and "required capabilities not all operating" in why


# ------------------------------------------------------------------ thermal

THERMAL = {INSULATE: False, OVERHEAT: False, HEAT_STORE: False, COMBUSTION: False}


def test_a_home_without_combustion_appliances_is_not_held_to_combustion_checks():
    state, why = assess("CM-THERMAL", "baseline", conditions=THERMAL)
    assert state == PENDING and "combustion" not in why


def test_a_combustion_hazard_fails_the_improved_thermal_level():
    state, why = assess("CM-THERMAL", "improved", conditions={**THERMAL, COMBUSTION: True},
                        measured={"no hazard from combustion appliances (CO alarm, flue "
                                  "checked)": 0})
    assert state == NOT_SATISFIED and "combustion" in why


def test_persistent_damp_fails_the_improved_thermal_level():
    state, why = assess("CM-THERMAL", "improved", conditions=THERMAL,
                        measured={"no persistent dampness or mould": 0})
    assert state == NOT_SATISFIED and "no persistent dampness or mould" in why


def test_a_summer_overheating_risk_needs_control_at_the_thermal_minimum():
    state, why = assess("CM-THERMAL", "minimum", conditions={**THERMAL, OVERHEAT: True},
                        without={"shel-overheating-control"})
    assert state in MISSING and "required capabilities not all operating" in why


# ----------------------------------------------------------------- clothing

CLOTHING = {MAKING: False, KNIT: False, PPE: False}


def test_purchase_and_repair_meet_the_improved_clothing_rule_without_making():
    state, why = assess("CM-CLOTHING", "improved", conditions=CLOTHING,
                        without={"clo-garment-assembly", "clo-knit-weave",
                                 "clo-protective-clothing"})
    assert state == PENDING and "required capabilities" not in why
    assert "repeat products per year" not in why


def test_making_is_required_where_the_repair_basket_shows_it_is_worthwhile():
    state, why = assess("CM-CLOTHING", "improved", conditions={**CLOTHING, MAKING: True},
                        without={"clo-garment-assembly", "clo-knit-weave",
                                 "clo-protective-clothing"})
    assert state in MISSING and "required capabilities not all operating" in why


# ------------------------------------------------------------ communications

def test_one_internet_path_fails_the_improved_comms_level():
    state, why = assess("CM-COMMS", "improved", conditions={SENSORS: False},
                        without={"comms-sensor-network"},
                        measured={"independent internet paths": 1})
    assert state == NOT_SATISFIED and "independent internet paths" in why


# ------------------------------------------------------------ infrastructure

INFRA = {SURFACE: False, ZONES: False, SHELTER: False, FOUNDATIONS: False, UTILITIES: False}
CONDITIONAL = {"infra-surface-water-drainage", "infra-zoning-fencing", "shel-structure-envelope",
               "shel-frost-safe-foundation", "infra-utility-interfaces"}


def test_a_site_that_needs_no_drainage_zoning_or_structure_meets_the_infra_rule():
    state, why = assess("CM-INFRA", "baseline", conditions=INFRA, without=CONDITIONAL)
    assert state == PENDING and "required capabilities" not in why


def test_activities_that_need_shelter_need_a_structure():
    state, why = assess("CM-INFRA", "baseline", conditions={**INFRA, SHELTER: True},
                        without=CONDITIONAL)
    assert state in MISSING and "required capabilities not all operating" in why
