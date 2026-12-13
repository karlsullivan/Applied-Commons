"""Acceptance cases with expected results written by hand (closeout of the
map QA release, 2026-12-13, action 6).

The rules, levels and sets are the real corrected maps, copied into
acceptance_cases.json. Each case is one household's situation; its expected
state and reasons were written from what the level's outcome says, using the
state meanings of the release (acceptance.STATES), before the case was run.
Nothing here is computed by app/acceptance.py except the result under test.
The expectations are independent of the evaluator's code, not of its author:
the same assistant wrote both, and the maintainer decides whether they are
right."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from acceptance import evaluate_level  # noqa: E402

MAPS = json.loads((Path(__file__).parent / "acceptance_cases.json").read_text())["maps"]

SATISFIED = "satisfied within a defined operating envelope"
NOT_SATISFIED = "not satisfied"      # a measured value misses its target
PARTIAL = "partially satisfied"      # some members of a PER set covered, none failed
PENDING = "validation pending"       # everything in place; values or approvals outstanding
UNKNOWN = "unknown"                  # a condition or set the rule needs is not established
MISSING = {"acceptance criteria defined", "implementation route selected",
           "implementation available"}  # required capabilities not all there

GRAVITY = "the source does not deliver water by gravity"
CHLORINATED, UNCHLORINATED = "the supply is chlorinated", "the supply is not chlorinated"
HAZARD = "the source test finds a hazard that source protection does not control"
SENSORS = "readings from sensors elsewhere on the property must reach the household"
WINTER = "stored food does not cover winter fruit and vegetable needs"
COLD = {"chilled storage is used": False, "frozen storage is used": False,
        "low-acid foods are canned": False}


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


def assess(map_key, level, *, without=(), covers=None, measured=None, unmeasured=(),
           sets=None, conditions=None, approval="operational authorisation"):
    """The household: every capability of the rule operating with evidence
    specific to it, except those ``without``; every value with a target
    measured at a passing value unless overridden or ``unmeasured``."""
    m, lv = MAPS[map_key], MAPS[map_key]["levels"][level]
    caps = {c: {"route": "chosen", "implementation": f"{c} in use", "operating": True,
                "evidence": "specific", "covers": (covers or m["covers"]).get(c, {}),
                "safety_critical": c in m["safety_critical"], "approval": approval}
            for c in dict.fromkeys(codes(lv["rule"])) if c not in without}
    meas = {}
    for f in ("capacity", "criteria", "reliability"):
        for v in lv["level"][f]:
            if v["target"] is not None and v["metric"] not in unmeasured:
                meas[v["metric"]] = {"value": passing(v), "state": "evidenced"}
    for metric, value in (measured or {}).items():
        meas[metric] = {"value": value, "state": "evidenced"}
    obs = {"capabilities": caps, "measurements": meas, "envelope": "a household of four, all year"}
    state, why = evaluate_level(lv["level"], lv["rule"], obs, sets or {}, conditions or {})
    return state, " | ".join(why)


# ------------------------------------------------------------------- water

WATER_MIN = {GRAVITY: False, UNCHLORINATED: True, CHLORINATED: False}


def test_a_safe_unchlorinated_gravity_supply_meets_the_water_minimum():
    # Sphere minimum: quantity, access, faecal indicator and turbidity; chlorine
    # applies to chlorinated supplies; nothing in the outcome needs a pump.
    state, why = assess("CM-WATER", "minimum", without={"water-lifting"},
                        conditions=WATER_MIN,
                        unmeasured={"free residual chlorine at the point of delivery (chlorinated)"},
                        measured={"thermotolerant coliforms at the point of delivery (unchlorinated)": 0})
    assert state == SATISFIED, why


def test_a_pumped_source_without_lifting_does_not_meet_the_water_minimum():
    state, why = assess("CM-WATER", "minimum", without={"water-lifting"},
                        conditions={**WATER_MIN, GRAVITY: True})
    assert state in MISSING and "required capabilities not all operating" in why


def test_too_little_free_chlorine_in_a_chlorinated_supply_is_not_satisfied():
    state, why = assess("CM-WATER", "minimum",
                        conditions={GRAVITY: True, CHLORINATED: True, UNCHLORINATED: False},
                        measured={"free residual chlorine at the point of delivery (chlorinated)": 0.1})
    assert state == NOT_SATISFIED
    assert "free residual chlorine at the point of delivery (chlorinated)" in why


def test_less_water_than_the_emergency_minimum_is_not_satisfied():
    state, why = assess("CM-WATER", "minimum", conditions={**WATER_MIN, GRAVITY: True},
                        unmeasured={"free residual chlorine at the point of delivery (chlorinated)"},
                        measured={"water per person per day": 12})
    assert state == NOT_SATISFIED and "water per person per day" in why


def test_an_unestablished_source_type_leaves_the_water_minimum_unknown():
    state, _ = assess("CM-WATER", "minimum", conditions={UNCHLORINATED: True, CHLORINATED: False},
                      unmeasured={"free residual chlorine at the point of delivery (chlorinated)"})
    assert state == UNKNOWN


def test_safety_critical_water_capabilities_without_approval_wait_on_it():
    state, why = assess("CM-WATER", "minimum", conditions={**WATER_MIN, GRAVITY: True},
                        unmeasured={"free residual chlorine at the point of delivery (chlorinated)"},
                        approval="research evidence")
    assert state == PENDING and "safety approval missing for" in why
    assert "water-source-protection" in why


def test_e_coli_at_the_point_of_use_fails_safe_drinking_water():
    state, why = assess("CM-WATER", "baseline", conditions={GRAVITY: True, HAZARD: False},
                        measured={"E. coli or thermotolerant coliforms in any 100 ml sample at "
                                  "the point of use": 3})
    assert state == NOT_SATISFIED
    assert "E. coli or thermotolerant coliforms in any 100 ml sample" in why


def test_continuous_supply_is_not_accepted_without_its_reliability():
    # The improved outcome is continuity: availability and restore time count.
    state, why = assess("CM-WATER", "improved", conditions={GRAVITY: True, HAZARD: False})
    assert state == PENDING
    assert "supply availability over a year" in why and "time to restore supply" in why


# ------------------------------------------------------------ communications

def test_a_household_that_receives_no_warnings_fails_the_comms_minimum():
    state, why = assess("CM-COMMS", "minimum",
                        measured={"national public warnings are received at the property": 0})
    assert state == NOT_SATISFIED and "national public warnings" in why


def test_no_sensor_network_is_needed_where_no_remote_readings_are():
    state, why = assess("CM-COMMS", "improved", without={"comms-sensor-network"},
                        conditions={SENSORS: False})
    assert state == PENDING and "required capabilities" not in why


def test_remote_readings_without_a_sensor_network_fail_the_comms_improved_level():
    state, why = assess("CM-COMMS", "improved", without={"comms-sensor-network"},
                        conditions={SENSORS: True})
    assert state in MISSING and "required capabilities not all operating" in why


# --------------------------------------------------------------- sanitation

STREAMS = ["faeces and urine", "greywater", "animal manure", "clean organic waste"]


def test_licensed_removal_of_manure_and_organic_waste_meets_sanitation_baseline():
    # Baseline: approved containment, treatment or authorised removal for each
    # selected stream; recovery is the improved level's, on-site treatment optional.
    covers = {"san-stream-separation": {"waste-streams": STREAMS},
              "san-emptying-conveyance": {"waste-streams": ["faeces and urine", "greywater"]},
              "san-lawful-disposal": {"waste-streams": STREAMS}}
    state, why = assess("CM-SANITATION", "baseline", covers=covers,
                        without={"san-excreta-treatment", "san-nutrient-recovery"},
                        sets={"waste-streams": STREAMS},
                        conditions={"faeces or sludge are treated on site": False})
    assert state == PENDING, why
    assert "covered only in part" not in why and "required capabilities" not in why
    assert "treatment performance" not in why


# --------------------------------------------------------------- governance

def test_exit_terms_agreed_at_minimum_are_still_required_at_baseline():
    state, why = assess("CM-GOVERNANCE", "baseline", without={"gov-succession-closure"})
    assert state in MISSING and "required capabilities not all operating" in why


# ------------------------------------------------------------- preservation

ROUTES = ("store-hermetic-dry-storage", "store-root-cellar", "off-grid-cold-storage",
          "store-drying", "store-fermentation-canning", "store-thermal-preservation")


def test_eggs_selected_without_a_route_for_them_partly_meet_the_preserve_minimum():
    state, why = assess("CM-PRESERVE", "minimum",
                        without=set(ROUTES) - {"store-drying"},
                        sets={"food-basket": ["grains and pulses", "eggs"]}, conditions=COLD)
    assert state == PARTIAL and "covered only in part: food-basket" in why


def test_no_cold_chain_criteria_apply_to_a_household_without_cold_storage():
    state, why = assess("CM-PRESERVE", "minimum",
                        without=set(ROUTES) - {"store-drying", "store-root-cellar"},
                        sets={"food-basket": ["grains and pulses", "roots and tubers"]},
                        conditions=COLD,
                        unmeasured={"refrigerated food temperature", "frozen food temperature",
                                    "low-acid foods canned only by tested pressure-canning "
                                    "procedures"})
    assert state == PENDING, why
    assert "refrigerated" not in why and "frozen" not in why and "canning" not in why


# --------------------------------------------------------------------- food

def test_winter_stores_that_cover_the_basket_need_no_protected_cultivation():
    state, why = assess("CM-FOOD", "baseline", without={"winter-protected-cultivation"},
                        conditions={WINTER: False})
    assert state == PENDING and "required capabilities" not in why


def test_too_much_fat_in_the_diet_fails_the_healthy_diet_level():
    state, why = assess("CM-FOOD", "baseline", conditions={WINTER: True},
                        measured={"energy from total fat": 35})
    assert state == NOT_SATISFIED and "energy from total fat" in why
    assert "below target: energy from total fat" not in why   # 35% is above a 30% limit
