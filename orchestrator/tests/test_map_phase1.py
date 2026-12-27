"""Regression cases for Phase 1 of the AC programme (maintainer decision 2026-12-27):
the corrections of the architecture audit of publication daa77477.

map_phase1_cases.json holds every map's levels, sets and node coverage as the live
graph has them with ops/graph/2026-12-27-phase1/phase1.py applied. Each case is one household,
chosen to exercise one correction, with the outcome its level's text calls for written
before it was run. Coverage is passed as the evaluator's scope, as a map gives it. The
same assistant wrote the corrections and these expectations: the maintainer decides
whether they are right."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from acceptance import evaluate_level  # noqa: E402

MAPS = json.loads((Path(__file__).parent / "map_phase1_cases.json").read_text())["maps"]
NOT_MET = {"acceptance criteria defined", "implementation route selected",
           "implementation available", "partially satisfied"}


def codes(expr):
    if isinstance(expr, str):
        return [expr]
    (op, val), = expr.items()
    if op in ("all", "any"):
        return [c for x in val for c in codes(x)]
    return codes(val["then"] if op == "if" else val["each"])


def conditions_of(expr):
    if isinstance(expr, str):
        return []
    (op, val), = expr.items()
    if op in ("all", "any"):
        return [c for x in val for c in conditions_of(x)]
    if op == "if":
        return [val["condition"], *conditions_of(val["then"])]
    return conditions_of(val["each"])


def cond(map_key, text):
    """The one condition of the map's rules that contains ``text``."""
    found = {c for lv in MAPS[map_key]["levels"].values() for c in conditions_of(lv["rule"])
             if text in c}
    assert len(found) == 1, (map_key, text, found)
    return found.pop()


def assess(map_key, level, *, without=(), claims=None, sets=None, conditions=None, scoped=True):
    """The household: every capability of the rule operating with specific evidence
    and its approvals, except those ``without``; each claims to cover what its node
    covers, or what ``claims`` says. Returns (state, reasons)."""
    m = MAPS[map_key]
    lv = m["levels"][level]
    caps = {c: {"route": "chosen", "implementation": f"{c} in use", "operating": True,
                "evidence": "specific", "covers": (claims or {}).get(c, m["covers"].get(c, {})),
                "safety_critical": c in m["safety_critical"],
                "approval": "operational authorisation"}
            for c in dict.fromkeys(codes(lv["rule"])) if c not in without}
    obs = {"capabilities": caps, "measurements": {}, "envelope": "a household of four, all year"}
    sets = m["sets"] if sets is None else sets
    state, why = evaluate_level(lv["level"], lv["rule"], obs, sets, conditions or {},
                                m["covers"] if scoped else None)
    return state, " | ".join(why)


def met(result):
    """The rule is met: what remains is evidence for the level's values."""
    state, why = result
    return state not in NOT_MET and state != "unknown" and "required capabilities" not in why \
        and "PER set covered only in part" not in why


def unmet(result):
    state, why = result
    return state in NOT_MET and ("required capabilities not all operating" in why
                                 or "PER set covered only in part" in why)


# ------------------------------------------------------------------ the evaluator

def test_scope_limits_what_a_capability_serves_whatever_is_claimed():
    level = MAPS["CM-PRESERVE"]["levels"]["minimum"]["level"]
    rule = {"per": {"set": "food", "each": {"any": ["cellar", "cold"]}}}
    caps = {"cellar": {"route": "r", "implementation": "i", "operating": True, "evidence": "specific",
                       "covers": {"food": ["roots", "meat"]}}}
    obs = {"capabilities": caps, "measurements": {}, "envelope": "e"}
    sets = {"food": ["roots", "meat"]}
    _, why = evaluate_level(level, rule, obs, sets)
    assert "required capabilities" not in why            # without scope, the claim is taken
    state, why = evaluate_level(level, rule, obs, sets, scope={"cellar": {"food": ["roots"]}})
    assert state == "partially satisfied" and "PER set covered only in part: food" in why


def test_a_capability_with_no_scope_for_a_set_serves_none_of_it():
    level = MAPS["CM-PRESERVE"]["levels"]["minimum"]["level"]
    rule = {"per": {"set": "food", "each": "cellar"}}
    caps = {"cellar": {"route": "r", "implementation": "i", "operating": True, "evidence": "specific",
                       "covers": {"food": ["roots"]}}}
    state, _ = evaluate_level(level, rule, {"capabilities": caps, "measurements": {}, "envelope": "e"},
                              {"food": ["roots"]}, scope={})
    assert state in NOT_MET


# ------------------------------------------------------------------------ timber

def test_bought_timber_needs_no_woodland_assessment():
    c = {cond("CM-TIMBER", "own logs"): False, cond("CM-TIMBER", "recovered timber"): False}
    assert met(assess("CM-TIMBER", "minimum", without={"timber-supply", "waste-solid-recovery"},
                      conditions=c))


def test_own_logs_need_the_woodland_assessment():
    c = {cond("CM-TIMBER", "own logs"): True, cond("CM-TIMBER", "recovered timber"): False}
    assert unmet(assess("CM-TIMBER", "minimum", without={"timber-supply"}, conditions=c))


def test_recovered_timber_needs_its_recovery_at_the_baseline():
    c = {x: False for x in conditions_of(MAPS["CM-TIMBER"]["levels"]["baseline"]["rule"])}
    c[cond("CM-TIMBER", "recovered timber")] = True
    assert unmet(assess("CM-TIMBER", "baseline", without={"waste-solid-recovery"}, conditions=c))
    assert met(assess("CM-TIMBER", "baseline", without={"timber-supply", "timber-harvest-extraction",
                                                        "timber-sawmilling", "timber-drying"},
                      conditions=c))


# -------------------------------------------------------------------------- soil

def test_the_soil_baseline_needs_fertility_management():
    c = {cond("CM-SOIL", "soil water"): False}
    assert unmet(assess("CM-SOIL", "baseline", without={"soil-nutrient-acidity"}, conditions=c))
    assert met(assess("CM-SOIL", "baseline", without={"soil-water-management"}, conditions=c))


def test_the_soil_minimum_needs_cover_only_where_erosion_is_found():
    assert met(assess("CM-SOIL", "minimum", without={"soil-nutrient-acidity"},
                      conditions={cond("CM-SOIL", "erosion"): False}))
    assert unmet(assess("CM-SOIL", "minimum", without={"soil-nutrient-acidity"},
                        conditions={cond("CM-SOIL", "erosion"): True}))


# -------------------------------------------------------------------- sanitation

SAN = {"urine is diverted": False}


def test_each_stream_has_a_treatment_that_suits_it():
    assert met(assess("CM-SANITATION", "baseline", conditions=SAN))


def test_composting_clean_organics_does_not_treat_excreta():
    claims = {"mat-organic-processing": {"waste-streams": [
        "faeces and urine", "animal manure", "clean organic waste"]}}
    assert unmet(assess("CM-SANITATION", "baseline", without={"san-excreta-treatment"},
                        claims=claims, conditions=SAN))


def test_greywater_needs_greywater_treatment():
    claims = {"san-excreta-treatment": {"waste-streams": ["faeces and urine", "animal manure",
                                                         "greywater"]}}
    assert unmet(assess("CM-SANITATION", "baseline", without={"san-greywater-treatment"},
                        claims=claims, conditions=SAN))


def test_a_household_without_animals_or_greywater_reuse_has_fewer_streams():
    sets = {"waste-streams": ["faeces and urine", "clean organic waste"],
            "streams-held": ["faeces and urine"]}
    assert met(assess("CM-SANITATION", "baseline", without={"san-greywater-treatment"},
                      sets=sets, conditions=SAN))


# ---------------------------------------------------------------------- preserve

PRES = {"food is held in chilled, frozen or cool humid storage": True,
        "meat or fish from the holding is preserved": False}


def test_a_root_cellar_does_not_keep_meat():
    claims = {"store-root-cellar": {"food-basket": ["roots and tubers", "meat and fish"]}}
    sets = {"food-basket": ["roots and tubers", "meat and fish"]}
    r = assess("CM-PRESERVE", "minimum", claims=claims, sets=sets, conditions=PRES,
               without={"off-grid-cold-storage", "store-drying", "store-fermentation-canning",
                        "store-hermetic-dry-storage", "food-dairy-processing"})
    assert unmet(r)
    assert met(assess("CM-PRESERVE", "minimum", claims=claims, sets=sets, conditions=PRES,
                      scoped=False,
                      without={"off-grid-cold-storage", "store-drying", "store-fermentation-canning",
                               "store-hermetic-dry-storage", "food-dairy-processing"}))


def test_a_basket_kept_by_suitable_methods_is_met():
    sets = {"food-basket": ["grains and pulses", "roots and tubers", "meat and fish",
                            "milk and dairy"]}
    assert met(assess("CM-PRESERVE", "minimum", sets=sets, conditions=PRES,
                      without={"store-drying", "store-fermentation-canning"}))


def test_meat_from_the_holding_is_slaughtered_before_it_is_stored():
    c = {**PRES, "meat or fish from the holding is preserved": True}
    assert unmet(assess("CM-PRESERVE", "minimum", without={"food-butchery"}, conditions=c))


# ---------------------------------------------------------------------- mobility

def test_a_handling_trolley_is_no_daily_trip():
    claims = {"mob-onsite-handling": {"journey-classes": [
        "loads within the premises", "daily trips (work, school, shopping)"]}}
    sets = {"journey-classes": ["daily trips (work, school, shopping)", "loads within the premises"]}
    assert unmet(assess("CM-MOBILITY", "minimum", claims=claims, sets=sets,
                        without={"infra-site-access-routes", "trans-light-cargo"}))


def test_health_care_journeys_are_demand_at_the_mobility_minimum():
    level = MAPS["CM-MOBILITY"]["levels"]["minimum"]["level"]
    assert any("health care and emergency journeys" in v["metric"] for v in level["criteria"])
    assert not any("recorded gap" in v["metric"] for v in level["capacity"])


# -------------------------------------------------------------------- continuity

def test_food_needs_its_own_fallback_in_an_outage():
    c = {x: True for x in conditions_of(MAPS["CM-CONTINUITY"]["levels"]["baseline"]["rule"])}
    assert unmet(assess("CM-CONTINUITY", "baseline", without={"store-hermetic-dry-storage"},
                        conditions=c))
    assert met(assess("CM-CONTINUITY", "baseline", conditions=c))


def test_a_working_battery_alone_is_no_continuity():
    sets = {"essential-services": ["power for critical loads", "drinking water", "food"]}
    c = {x: True for x in conditions_of(MAPS["CM-CONTINUITY"]["levels"]["baseline"]["rule"])}
    claims = {"elec-battery-storage": {"essential-services": ["power for critical loads",
                                                             "drinking water", "food"]}}
    assert unmet(assess("CM-CONTINUITY", "baseline", sets=sets, claims=claims, conditions=c,
                        without={"safe-water-storage", "store-hermetic-dry-storage"}))


# ----------------------------------------------------------------------- thermal

def test_overheating_is_judged_by_its_temperature_not_by_insulation():
    c = {x: False for x in conditions_of(MAPS["CM-THERMAL"]["levels"]["minimum"]["rule"])}
    r = assess("CM-THERMAL", "minimum", without={"shel-insulation-airtightness"},
               conditions={**c, "the assessment shows a summer overheating risk": True})
    assert met(r) and "indoor temperature in occupied rooms in the warm season" in r[1]


def test_own_fuel_needs_fuel_production():
    c = {x: False for x in conditions_of(MAPS["CM-THERMAL"]["levels"]["baseline"]["rule"])}
    c[cond("CM-THERMAL", "heating fuel is prepared")] = True
    assert unmet(assess("CM-THERMAL", "baseline", without={"fuel-production"}, conditions=c))


# ---------------------------------------------------------------------- electric

def test_a_grid_only_household_needs_no_local_generation():
    c = {x: False for x in conditions_of(MAPS["CM-ELECTRIC"]["levels"]["baseline"]["rule"])}
    assert met(assess("CM-ELECTRIC", "baseline", conditions=c,
                      without={"elec-local-generation", "elec-demand-management",
                               "ws-electrical-machines"}))


def test_an_islanded_household_needs_local_generation():
    c = {x: False for x in conditions_of(MAPS["CM-ELECTRIC"]["levels"]["baseline"]["rule"])}
    c[cond("CM-ELECTRIC", "no grid supply")] = True
    assert unmet(assess("CM-ELECTRIC", "baseline", conditions=c, without={"elec-local-generation"}))


# ------------------------------------------------------------------------- water

def test_a_gravity_supply_needs_no_pump_or_pressure_work():
    c = {x: False for x in conditions_of(MAPS["CM-WATER"]["levels"]["minimum"]["rule"])}
    assert met(assess("CM-WATER", "minimum", conditions=c,
                      without={"water-lifting", "proc-fluid-handling"}))


def test_a_pumped_supply_needs_its_fluid_handling():
    c = {x: False for x in conditions_of(MAPS["CM-WATER"]["levels"]["minimum"]["rule"])}
    c[cond("CM-WATER", "gravity")] = True
    c[cond("CM-WATER", "under pressure")] = True
    assert unmet(assess("CM-WATER", "minimum", conditions=c, without={"proc-fluid-handling"}))


# -------------------------------------------------------------------------- food

def test_a_soilless_basket_needs_no_soil_work():
    c = {x: False for x in conditions_of(MAPS["CM-FOOD"]["levels"]["minimum"]["rule"])}
    assert met(assess("CM-FOOD", "minimum", conditions=c,
                      without={"soil-zone-assessment", "food-soil-preparation",
                               "soil-water-management"}))


def test_a_soil_grown_basket_keeps_its_soil_obligations():
    c = {x: False for x in conditions_of(MAPS["CM-FOOD"]["levels"]["minimum"]["rule"])}
    c[cond("CM-FOOD", "grown in soil")] = True
    assert unmet(assess("CM-FOOD", "minimum", conditions=c, without={"food-soil-preparation"}))


# ------------------------------------------------------- clothing and the rest

def test_clothing_repair_does_not_require_waste_recovery():
    c = {x: False for x in conditions_of(MAPS["CM-CLOTHING"]["levels"]["baseline"]["rule"])}
    assert met(assess("CM-CLOTHING", "baseline", conditions=c, without={"waste-solid-recovery"}))


def test_an_asset_register_alone_is_not_planned_maintenance():
    state, why = assess("CM-MAINTENANCE", "baseline")
    assert state != "satisfied within a defined operating envelope"
    assert "critical assets with defined tasks, intervals and spares" in why


def test_recovery_alone_cannot_stand_in_for_stock_preparation():
    claims = {"waste-solid-recovery": {"material-streams": ["metals", "clean timber and boards"]}}
    sets = {"material-streams": ["metals", "clean timber and boards"]}
    assert unmet(assess("CM-MATERIALS", "baseline", claims=claims, sets=sets,
                        without={"mat-stock-preparation"}))


def test_every_map_names_only_capabilities_in_its_nodes():
    for key, m in MAPS.items():
        named = {c for lv in m["levels"].values() for c in codes(lv["rule"])}
        assert named <= set(m["covers"]), (key, named - set(m["covers"]))


def test_the_six_capabilities_no_map_named_are_in_a_map():
    nodes = {c for m in MAPS.values() for c in m["covers"]}
    assert {"soil-nutrient-acidity", "food-butchery", "fuel-production", "proc-fluid-handling",
            "ws-electrical-machines", "mat-process-chemicals"} <= nodes
