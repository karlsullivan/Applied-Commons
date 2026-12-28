# SPDX-License-Identifier: GPL-3.0-or-later
"""The system checker passes the systems as they are and catches each kind of fault.

    python3 systems/tests/test_check_systems.py     (or: python3 -m pytest systems/tests)

Each negative test edits a copy of the timber conversion system in memory. The
graph is a minimal stand-in built from the codes the system names.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
import check_systems as C  # noqa: E402

SYSTEMS = dict((p.parent.name, s) for p, s in C.load())
TIMBER = SYSTEMS["timber-conversion"]


def graph_for(system):
    caps, techs = set(), set()
    for p in system["processes"]:
        caps.update(p["capabilities"])
        techs.update(p["technologies"])
    for c in system["connections"]:
        caps.update(C._list(c.get("capability")))
    for st in system.get("stages") or []:
        techs.update(st.get("technologies") or [])
    return {"needs": [{"code": system["map"]}],
            "capabilities": [{"code": c, "status": "approved"} for c in caps],
            "implementations": [{"code": t, "status": "candidate", "technology": None} for t in techs]}


def problems(fn, graph=True):
    s = copy.deepcopy(TIMBER)
    g = graph_for(TIMBER) if graph else None
    fn(s) if fn else None
    return C.check(s, graph=g)


def has(fn, text, graph=True):
    found = problems(fn, graph)
    assert any(text in p for p in found), found


def proc(s, key):
    return next(p for p in s["processes"] if p["key"] == key)


def test_every_system_passes():
    assert SYSTEMS
    for code, s in SYSTEMS.items():
        assert s["code"] == code
        assert C.check(s) == [], (code, C.check(s))


def test_the_stand_in_graph_passes():
    assert problems(None) == []


def test_a_missing_section_10_heading_fails():
    has(lambda s: proc(s, "drying").pop("energy"), "missing section 10 heading energy")


def test_an_unknown_value_state_fails():
    has(lambda s: proc(s, "sawing")["yield"].update(state="likely"), "state 'likely'")


def test_an_evidenced_value_without_a_source_fails():
    has(lambda s: proc(s, "sawing")["yield"].pop("source"), "an evidenced value needs a source")


def test_a_calculated_value_without_its_basis_fails():
    has(lambda s: proc(s, "storage")["capacity"].pop("basis"), "a calculated value needs its basis")


def test_each_quantity_of_a_list_is_checked():
    has(lambda s: proc(s, "drying")["capacity"][1].pop("source"), "capacity [2]: an evidenced value needs a source")


def test_an_unlisted_source_fails():
    has(lambda s: proc(s, "harvest")["sources"].append("nowhere"), "source 'nowhere' is not in sources")



def test_a_monitoring_row_needs_its_range_and_a_listed_source():
    has(lambda s: s.setdefault("monitoring", []).append({"measure": "pH", "keep": "7", "source": "nowhere"}),
        "monitoring 'pH': source 'nowhere' is not in sources")
    has(lambda s: s.setdefault("monitoring", []).append({"measure": "pH"}), "needs a measure and the range to keep")

def test_an_unlisted_material_fails():
    has(lambda s: proc(s, "grading")["outputs"].append("planks"), "material 'planks' is not listed")


def test_a_range_that_no_longer_matches_the_products_fails():
    has(lambda s: proc(s, "manufacturing")["yield"].update(value="85 to 97"), "but the products give '80 to 97'")


def test_a_missing_pack_revision_fails():
    has(lambda s: proc(s, "drying")["packs"][0].update(revision="Z"), "pack AC-BP-DR revision Z not found")


def test_a_product_figure_that_disagrees_with_the_stock_plan_fails():
    has(lambda s: s["products"][0].update(sawn_m3=0.5), "sawn_m3 0.5 but the stock plan gives")


def test_a_log_volume_off_the_balance_fails():
    has(lambda s: s["products"][0].update(log_m3=1.0), "log_m3 1.0 but sawn_m3")


def test_a_connection_without_conditions_fails():
    has(lambda s: s["connections"][0].update(conditions=[]), "needs the conditions it holds under")


def test_a_dependency_outside_section_15_fails():
    has(lambda s: s["dependencies"][0].update(kind="luck"), "kind 'luck'")


def test_an_unknown_route_fails():
    has(lambda s: s["dependencies"][0].update(routes=["borrowed"]), "route 'borrowed'")


def test_an_unknown_capability_fails_against_the_graph():
    has(lambda s: proc(s, "harvest")["capabilities"].append("timber-magic"), "capability 'timber-magic' is not a live record")


def test_a_design_named_as_a_technology_fails():
    def fn(s):
        proc(s, "drying")["technologies"].append("poultry-farmhack-mobile-coop")
    s = copy.deepcopy(TIMBER)
    g = graph_for(TIMBER)
    g["implementations"].append({"code": "poultry-farmhack-mobile-coop", "status": "approved",
                                 "technology": "poultry-mobile-housing"})
    fn(s)
    assert any("poultry-farmhack-mobile-coop" in p for p in C.check(s, graph=g))


WOOD = SYSTEMS["woodworking-workshop"]


def stage_problems(fn):
    s = copy.deepcopy(WOOD)
    fn(s)
    return C.check(s, graph=graph_for(WOOD))


def stage_has(fn, text):
    found = stage_problems(fn)
    assert any(text in p for p in found), found


def test_the_woodshop_sequence_passes_against_its_stand_in_graph():
    assert WOOD["stages"] and stage_problems(lambda s: None) == []


def test_stages_out_of_order_fail():
    stage_has(lambda s: s["stages"].insert(0, s["stages"].pop(1)), "numbered 1, 2, 3")


def test_a_stage_without_cost_or_what_it_enables_fails():
    stage_has(lambda s: s["stages"][0].pop("cost"), "stage 1: needs cost")
    stage_has(lambda s: s["stages"][0].pop("enables"), "stage 1: needs enables")


def test_a_stage_cost_is_checked_as_a_quantity():
    stage_has(lambda s: s["stages"][1]["cost"][0].pop("basis"), "stage 2 cost [1]: a calculated value needs its basis")


def test_a_stage_pack_that_does_not_exist_fails():
    stage_has(lambda s: s["stages"][1]["packs"][0].update(revision="Z"), "stage 2: pack AC-BP-SH revision Z not found")


def test_a_stage_technology_is_checked_against_the_graph():
    stage_has(lambda s: s["stages"][6]["technologies"].append("ws-magic"), "technology 'ws-magic' is not a live")


def test_graph_codes_are_not_checked_without_a_graph():
    assert problems(lambda s: proc(s, "harvest")["capabilities"].append("timber-magic"), graph=False) == []


if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_") and callable(f):
            try:
                f()
                print("ok   ", n)
            except AssertionError as e:
                fails += 1
                print("FAIL ", n, e)
    sys.exit(1 if fails else 0)
