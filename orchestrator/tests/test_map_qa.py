"""Map QA checks (ops/qa/mapqa.py): the release's ten mandatory cases, each
with a passing and a failing fixture, plus the structural checks."""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ops", "qa"))
import mapqa  # noqa: E402

SAT = "satisfied within a defined operating envelope"

LEVEL = {
    "outcome": "drinking water for the household",
    "demand": "4 people", "conditions": "all seasons",
    "capacity": [{"metric": "litres per person per day", "target": 15, "compare": ">=", "state": "evidenced",
                  "source": "sphere-2018"}],
    "criteria": [{"metric": "E. coli per 100 ml", "target": 0, "compare": "<=", "state": "evidenced",
                  "source": "who-gdwq"}],
    "safety": "treatment verified", "verification": "monthly test", "evidence": "test records",
    "unknowns": [{"question": "winter yield", "research": "map:CM-WATER:W-R1"}],
}
GOOD_MEAS = {"litres per person per day": {"value": 20, "state": "evidenced"},
             "E. coli per 100 ml": {"value": 0, "state": "evidenced"}}
# A level whose criteria and capacity are stated as not applicable.
LV_NA = LEVEL | {"capacity": [{"metric": "c", "state": "n/a"}], "criteria": [{"metric": "x", "state": "n/a"}]}


def op(**kw):
    """An observed capability that operates, with specific evidence."""
    return {"route": "r", "implementation": "i", "operating": True, "evidence": "specific", **kw}


def observed(caps, meas=GOOD_MEAS, envelope="4 people, all seasons, measured 2027"):
    return {"capabilities": caps, "measurements": meas, "envelope": envelope}


def test_baseline_fixture_is_satisfied():
    st, why = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]},
                                   observed({"source": op(), "treat": op()}))
    assert st == SAT, why
    # Without the operating envelope the observations hold for, it is not satisfied.
    st, why = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]},
                                   observed({"source": op(), "treat": op()}, envelope=None))
    assert st == "validation pending" and "no operating envelope stated" in why, why


# 1. An available tool does not automatically satisfy a capability.
def test_available_tool_is_not_the_capability():
    caps = {"source": op(), "treat": {"route": "r", "implementation": "filter-design", "operating": False}}
    st, _ = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]}, observed(caps))
    assert st == "implementation available"


# 2. A capability with insufficient capacity does not satisfy the outcome.
def test_insufficient_capacity_is_not_satisfied():
    meas = dict(GOOD_MEAS, **{"litres per person per day": {"value": 9, "state": "evidenced"}})
    st, why = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]},
                                   observed({"source": op(), "treat": op()}, meas))
    assert st == "not satisfied" and any("target not met" in w for w in why), why


# 3. An optional capability is not universally mandatory.
def test_optional_capability_only_applies_under_its_condition():
    rule = {"all": ["source", {"if": {"condition": "livestock kept", "then": "stock-water"}}]}
    caps = {"source": op()}
    st, _ = mapqa.evaluate_level(LV_NA, rule,
                                 observed(caps, {}), conditions={"livestock kept": False})
    assert st == SAT
    st, _ = mapqa.evaluate_level(LV_NA, rule,
                                 observed(caps, {}), conditions={"livestock kept": True})
    assert st != SAT
    # Whether livestock are kept is not established: unknown, never a pass.
    st, why = mapqa.evaluate_level(LV_NA, rule, observed(caps, {}))
    assert st == "unknown" and any("condition" in w for w in why), why


def test_optional_node_inside_all_is_flagged():
    export = _export()
    export["needs"][0]["map"]["nodes"][1]["optional"] = True
    found = _findings(export, "OPTMAND")
    assert [f["record"] for f in found] == ["CM-T minimum rule: treat", "CM-T baseline rule: treat",
                                            "CM-T improved rule: treat"]


# 4. An alternative route satisfies the outcome without extra equipment.
def test_one_alternative_is_enough():
    rule = {"all": ["source", {"any": ["boil", "uv"]}]}
    st, why = mapqa.evaluate_level(LEVEL, rule, observed({"source": op(), "boil": op()}))
    assert st == SAT, why


# 5. A single alternative cannot satisfy a PER requirement unless it covers the whole set.
def test_per_needs_every_member_covered():
    rule = {"per": {"set": "food basket", "each": {"any": ["root-cellar", "freezer"]}}}
    sets = {"food basket": ["roots", "meat", "milk"]}
    cellar = op(covers={"food basket": ["roots"]})
    lv = LV_NA
    st, why = mapqa.evaluate_level(lv, rule, observed({"root-cellar": cellar}, {}), sets=sets)
    assert st == "partially satisfied", why
    freezer = op(covers={"food basket": ["meat", "milk"]})
    st, why = mapqa.evaluate_level(lv, rule, observed({"root-cellar": cellar, "freezer": freezer}, {}), sets=sets)
    assert st == SAT, why


def test_per_over_an_undefined_set_is_unknown():
    rule = {"per": {"set": "journeys", "each": "vehicle"}}
    lv = LV_NA
    st, _ = mapqa.evaluate_level(lv, rule, observed({"vehicle": op()}, {}), sets={})
    assert st == "unknown"


# 6. A feedback loop does not create a circular bootstrap prerequisite.
def test_feedback_loop_is_not_a_cycle_but_a_requires_loop_is():
    export = _export()
    export["dependencies"] += [
        {"capability": "source", "requires": "treat", "kind": "feedback", "condition": "", "any_group": ""}]
    assert not _findings(export, "CYCLE")
    export["dependencies"][-1]["kind"] = "requires"
    assert _findings(export, "CYCLE")


# 7. A missing safety approval prevents an operational readiness claim.
def test_missing_safety_approval_blocks_satisfaction():
    caps = {"source": op(), "treat": op(safety_critical=True, approval="engineering verification")}
    st, why = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]}, observed(caps))
    assert st == "validation pending" and any("safety approval" in w for w in why)
    caps["treat"]["approval"] = "competent-person review"
    st, _ = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]}, observed(caps))
    assert st == SAT
    caps["treat"]["approval_required"] = "regulatory approval"
    st, _ = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]}, observed(caps))
    assert st == "validation pending"


# 8. An unknown numerical value is never silently a pass.
def test_unknown_value_is_not_a_pass():
    for m in ({"value": None, "state": "unknown"}, {"value": 20, "state": "estimated"},
              {"value": 20, "state": "assumed"}):
        meas = dict(GOOD_MEAS, **{"litres per person per day": m})
        st, _ = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]},
                                     observed({"source": op(), "treat": op()}, meas))
        assert st == "validation pending", m
    lv = copy.deepcopy(LEVEL)
    lv["capacity"][0]["target"] = None
    st, _ = mapqa.evaluate_level(lv, {"all": ["source", "treat"]}, observed({"source": op(), "treat": op()}))
    assert st == "validation pending"


def test_unknown_threshold_without_task_is_a_gap():
    export = _export()
    export["needs"][0]["map"]["thresholds"]["baseline"]["capacity"] = [
        {"metric": "litres", "target": None, "state": "unknown"}]
    assert _findings(export, "UNKNOWN")
    export["needs"][0]["map"]["thresholds"]["baseline"]["capacity"][0]["research"] = "map:CM-T:R1"
    assert not _findings(export, "UNKNOWN")


# 9. General technology evidence does not validate a specific untested implementation.
def test_general_evidence_does_not_validate_an_implementation():
    caps = {"source": op(), "treat": op(evidence="general")}
    st, why = mapqa.evaluate_level(LEVEL, {"all": ["source", "treat"]}, observed(caps))
    assert st == "validation pending" and any("general" in w for w in why)


# 10. Published statistics match canonical records.
def test_published_counts_must_match():
    inv = mapqa.inventory(mapqa.Graph.from_export(_export()))
    assert not mapqa.check_published(inv, {"maps": 1, "capabilities": 3})
    bad = mapqa.check_published(inv, {"maps": 2, "capabilities": 3})
    assert [f.record for f in bad] == ["published maps"]


# ------------------------------------------------------------ structure

def test_clean_fixture_has_no_errors():
    res = mapqa.run(_export())
    assert res["summary"]["errors"] == 0, res["findings"]
    inv = res["inventory"]
    assert (inv["maps"], inv["map_entries"], inv["unique_capabilities_in_maps"], inv["capabilities"]) == (1, 2, 2, 3)
    assert inv["capabilities_in_no_map"] == ["spare"]


def test_incomplete_level_definition_is_an_error_and_state():
    export = _export()
    del export["needs"][0]["map"]["thresholds"]["improved"]["capacity"]
    assert _findings(export, "LEVELDEF")
    st, why = mapqa.evaluate_level({"outcome": "x"}, "source", observed({"source": op()}))
    assert st == "acceptance criteria incomplete"


def test_missing_level_and_bad_references():
    export = _export()
    mp = export["needs"][0]["map"]
    mp["rules"] = [r for r in mp["rules"] if r["level"] != "improved"]
    mp["rules"][0]["expr"] = {"all": ["source", "treat", "ghost"]}
    export["dependencies"].append({"capability": "source", "requires": "nowhere", "kind": "requires",
                                   "condition": "", "any_group": ""})
    assert _findings(export, "NOLEVEL")
    assert {f["record"] for f in _findings(export, "REF")} == {"CM-T minimum rule",
                                                               "dependency source -> nowhere"}


def test_bad_operator_and_conditional_without_condition():
    export = _export()
    mp = export["needs"][0]["map"]
    mp["rules"][0]["expr"] = {"most": ["source"]}
    mp["rules"][1]["expr"] = {"if": {"condition": " ", "then": "source"}}
    assert len(_findings(export, "RULEOP")) == 2


def test_duplicates_and_single_member_any_group():
    export = _export()
    export["capabilities"].append(dict(export["capabilities"][0]))
    export["needs"][0]["map"]["nodes"].append(dict(export["needs"][0]["map"]["nodes"][0]))
    export["dependencies"].append({"capability": "treat", "requires": "source", "kind": "requires",
                                   "condition": "", "any_group": "g1"})
    assert _findings(export, "DUPID") and _findings(export, "DUPNODE") and _findings(export, "ANYONE")


def test_site_text_and_agent_commentary_are_flagged():
    export = _export()
    export["needs"][0]["map"]["geography"] = "One test setting is the proving ground in Estonia."
    export["capabilities"][0]["description"] = "I searched for sources but could not find any."
    assert _findings(export, "SITE") and _findings(export, "AGENT")


def test_unreachable_node_and_improved_same_as_baseline():
    export = _export()
    mp = export["needs"][0]["map"]
    mp["nodes"].append({"key": "T03", "capability": "spare", "optional": False})
    assert _findings(export, "UNREACH")
    del mp["thresholds"]["improved"]["criteria"]
    del mp["thresholds"]["improved"]["capacity"]
    mp["rules"][2]["expr"] = mp["rules"][1]["expr"]
    assert _findings(export, "IMPSAME")


def test_evidenced_value_needs_provenance():
    export = _export()
    export["needs"][0]["map"]["thresholds"]["minimum"]["criteria"] = [
        {"metric": "E. coli", "target": 0, "state": "evidenced"}]
    assert _findings(export, "PROV")


def test_map_tasks_are_checked_for_bounds():
    tasks = [{"key": "map:CM-T:R1", "kind": "capability-gap", "detail": {"question": "q", "decision": "d"}}]
    found = [f for f in mapqa.run(_export(), tasks)["findings"] if f["check"] in ("TASK", "TASKEV")]
    assert {f["check"] for f in found} == {"TASK", "TASKEV"}


def _impl(code, claimed, supported, state=None):
    em = {"claimed": claimed, "supported": supported, "level": int(supported[1:]) if supported else 0}
    if state:
        em["state"] = state
    return {"code": code, "name": code, "capability": "source", "status": "candidate",
            "safety_critical": False, "evidence_maturity": em}


def test_maturity_claims_are_kept_but_marked_when_nothing_supports_them():
    export = _export()
    export["implementations"] = [_impl("a", "E3", None), _impl("b", "E4", "E3", "supported"),
                                 _impl("c", "E3", None, "unverified"),
                                 _impl("d", "E2-E4", "E3", "claim exceeds support"),
                                 _impl("e", "E2", "E2", "supported")]
    assert sorted(f["record"] for f in _findings(export, "EVCLAIM")) == [
        "implementation a", "implementation b"]


def test_generic_evidence_requirements_are_not_admissible():
    def task(key, evidence, **kw):
        return {"key": key, "kind": "capability-gap", "status": "open", "detail": {
            "question": "q", "decision": "d", "deliverable": "x", "stop_condition": "s",
            "boundaries": "b", "evidence": evidence, **kw}}
    tasks = [task("map:CM-T:R1", "Published sources."), task("map:CM-T:R2", "Published sources."),
             task("map:CM-T:R3", "Table 2 of the named bulletin"),
             task("map:CM-T:R4", "Its own words", evidence_generic=True)]
    found = [f for f in mapqa.run(_export(), tasks)["findings"] if f["check"] == "TASKEV"]
    assert sorted(f["record"] for f in found) == ["task map:CM-T:R1", "task map:CM-T:R2",
                                                  "task map:CM-T:R4"]
    gaps = mapqa.run(_export(), tasks)["consolidation"]["research_gaps"]
    assert gaps["generic_evidence_requirements"] == 3 and gaps["map_tasks_open"] == 4


def test_a_higher_level_keeps_what_a_lower_one_requires():
    export = _export()
    rules = export["needs"][0]["map"]["rules"]
    rules[1]["expr"] = {"all": ["source", {"if": {"condition": "treated", "then": "treat"}}]}
    assert not _findings(export, "LEVELORDER")     # kept, under a condition
    rules[1]["expr"] = {"all": ["source"]}
    [f] = _findings(export, "LEVELORDER")
    assert f["record"] == "CM-T baseline" and "treat" in f["observed"]


def test_a_need_without_a_map_is_a_recorded_deferral():
    export = _export()
    export["needs"].append({"code": "household-health-and-home-safety", "name": "Health",
                            "status": "candidate"})
    assert not _findings(export, "NOMAP")
    [d] = mapqa.run(export)["consolidation"]["deferred_scope"]
    assert d["need"] == "household-health-and-home-safety" and "Deferred" in d["decision"]
    export["needs"].append({"code": "other-need", "name": "Other", "status": "candidate"})
    assert [f["record"] for f in _findings(export, "NOMAP")] == ["need other-need"]


def test_site_words_in_a_need_threshold_are_flagged():
    export = _export()
    export["needs"][0]["baseline_threshold"] = "A network covering the house and barns."
    assert _findings(export, "SITE")
    export["needs"][0]["baseline_threshold"] = "112 in Estonia and the EU."
    assert _findings(export, "SITE")


def test_handover_lists_designs_no_route_points_to():
    export = _export()
    export["implementations"] = [_impl("lathe", "E2", "E2", "supported"),
                                 _impl("mill", "E2", "E2", "supported")]
    export["capabilities"][0]["routes"] = [{"name": "made", "access": "fabricate",
                                            "implementation": "lathe"}, {"name": "manual"}]
    h = mapqa.run(export)["consolidation"]["route_implementation_integration"]
    assert h["routes_to_a_design"] == 1
    assert h["capabilities_with_designs_on_no_route"] == [
        {"capability": "source", "routes": ["made", "manual"], "designs_on_no_route": ["mill"]}]


def test_runner_refuses_to_write_private_place_names(tmp_path, monkeypatch):
    import hashlib
    import json
    import run_qa
    monkeypatch.setattr(run_qa, "FORBIDDEN_SHA256", {hashlib.sha256(b"testplace").hexdigest()})
    export = _export()
    src = tmp_path / "e.json"
    src.write_text(json.dumps(export))
    assert run_qa.main(["--export", str(src), "--out", str(tmp_path / "ok")]) == 0
    export["needs"][0]["map"]["geography"] = "near Testplace"
    src.write_text(json.dumps(export))
    assert run_qa.main(["--export", str(src), "--out", str(tmp_path / "bad")]) == 2
    assert not (tmp_path / "bad").exists() or not list((tmp_path / "bad").iterdir())


def test_finding_ids_are_stable():
    a = mapqa.run(_export(sabotage=True))["findings"]
    b = mapqa.run(_export(sabotage=True))["findings"]
    assert [f["id"] for f in a] == [f["id"] for f in b] and a


# ------------------------------------------------------------- fixtures

def _level(**kw):
    d = copy.deepcopy(LEVEL)
    d.update(kw)
    return d


def _export(sabotage=False):
    caps = [{"code": c, "name": c.title(), "status": "candidate", "description": f"{c} capability",
             "routes": [{"name": "manual", "access": "manual"}], "safety_critical": False}
            for c in ("source", "treat", "spare")]
    export = {
        "graph_revision": 1,
        "capabilities": caps,
        "implementations": [],
        "dependencies": [{"capability": "treat", "requires": "source", "kind": "requires",
                          "condition": "", "any_group": ""}],
        "needs": [{"code": "t-need", "name": "Test need", "status": "candidate", "map": {
            "key": "CM-T", "geography": "", "boundary": "",
            "nodes": [{"key": "T01", "capability": "source", "optional": False},
                      {"key": "T02", "capability": "treat", "optional": False}],
            "rules": [{"level": lv, "expr": {"all": ["source", "treat"]}} for lv in mapqa.LEVELS],
            "thresholds": {lv: _level() for lv in mapqa.LEVELS},
        }}],
    }
    if sabotage:
        export["needs"][0]["map"]["rules"].pop()
    return export


def _findings(export, check):
    return [f for f in mapqa.run(export)["findings"] if f["check"] == check]


def test_strict_targets_compare_strictly():
    lv = copy.deepcopy(LEVEL)
    lv["criteria"] = [{"metric": "turbidity", "target": 5, "unit": "NTU", "compare": "<",
                       "state": "evidenced", "source": "s"}]
    caps = {"source": op(), "treat": op()}
    meas = dict(GOOD_MEAS, turbidity={"value": 5, "state": "evidenced"})
    st, why = mapqa.evaluate_level(lv, {"all": ["source", "treat"]}, observed(caps, meas))
    assert st == "not satisfied" and any("target not met" in w for w in why), why
    meas["turbidity"] = {"value": 4.9, "state": "evidenced"}
    st, why = mapqa.evaluate_level(lv, {"all": ["source", "treat"]}, observed(caps, meas))
    assert st == SAT, why


# ------------------------------------------- research references, site, register

def test_research_reference_must_name_a_task():
    ok = [{"key": "map:CM-WATER:W-R1"}]
    assert not [f for f in mapqa.run(_export(), ok)["findings"] if f["check"] == "RESREF"]
    bad = [f for f in mapqa.run(_export(), [{"key": "map:CM-T:other"}])["findings"]
           if f["check"] == "RESREF"]
    assert len(bad) == 3 and all(f["severity"] == "error" for f in bad)
    closed = [{"key": "map:CM-WATER:W-R1", "status": "dismissed"}]
    assert not [f for f in mapqa.run(_export(), [{"key": "map:CM-T:other"}], closed)["findings"]
                if f["check"] == "RESREF"]


def test_research_register_lists_map_tasks_and_what_they_resolve():
    lv = _level(capacity=[{"metric": "yield", "state": "unknown", "research": "map:CM-T:R1"}],
                unknowns=[{"question": "winter yield", "significance": "sets storage",
                           "research": "map:CM-T:R1"}])
    export = _export()
    export["needs"][0]["map"]["thresholds"]["minimum"] = lv
    tasks = [{"key": "map:CM-T:R2", "status": "open", "title": "Orphan", "detail": {}},
             {"key": "map:CM-T:R1", "status": "open", "detail": {
                 "map": "CM-T", "node": "T01", "held": "held until targeted research",
                 "question": "How much water in winter?", "decision": "storage size",
                 "deliverable": "a sourced table", "depends_on": ["map:CM-T:R2"]}},
             {"key": "lib:other", "status": "open"}]
    reg = mapqa.research_register(mapqa.Graph.from_export(export), tasks)
    assert [r["key"] for r in reg] == ["map:CM-T:R1", "map:CM-T:R2"]
    r1, r2 = reg
    assert r1["resolves"] == ["CM-T minimum capacity: yield",
                              "CM-T minimum unknowns: winter yield (sets storage)"]
    assert r1["held"] and r1["depends_on"] == ["map:CM-T:R2"] and r1["deliverable"]
    assert r2["resolves"] == [] and r2["question"] == "Orphan"


def _site(export):
    """The pages a faithful build publishes for the fixture."""
    pages = {"needs.html": "".join(f'<a href="capabilities-{n["code"]}.html">x</a>'
                                   for n in export["needs"])}
    for n in export["needs"]:
        m = n["map"]
        pages[f"capabilities-{n['code']}.json"] = json.dumps({
            "format": "applied-commons capability map 2", "map": m["key"], "need": n["code"],
            "status": n["status"], "acceptance": n.get("acceptance"), "site_profile": "",
            "nodes": [{**x, "name": x["capability"].title(), "covers": {}} for x in m["nodes"]],
            "rules": [{**r, "label": "", "note": ""} for r in m["rules"]],
            "sets": {}, "thresholds": m["thresholds"]})
        req = sum(1 for x in m["nodes"] if not x.get("optional"))
        pages[f"capabilities-{n['code']}.html"] = (
            f"<td>{req} required, {len(m['nodes']) - req} optional</td>"
            + ("<b>Candidate map.</b>" if n["status"] == "candidate" else "")
            + "".join(f'<h3 id="level-{lv}">{lv.title()} <span class="astate a-x">{s}</span></h3>'
                      for lv, s in (n.get("acceptance") or {}).items()))
    return pages


def test_a_published_map_page_shows_its_record_state():
    export = _export()
    export["needs"][0]["acceptance"] = {lv: "acceptance criteria defined" for lv in mapqa.LEVELS}
    g = mapqa.Graph.from_export(export)
    pages = _site(export)
    assert mapqa.check_site(g, pages) == []
    page = pages["capabilities-t-need.html"].replace("<b>Candidate map.</b>", "").replace(
        'id="level-baseline">Baseline <span class="astate a-x">acceptance criteria defined',
        'id="level-baseline">Baseline <span class="astate a-x">satisfied within a defined operating envelope')
    [f] = mapqa.check_site(g, pages | {"capabilities-t-need.html": page})
    assert f.check == "PUBHTML" and f.observed == (
        "differs in status (record candidate), baseline acceptance (record "
        "'acceptance criteria defined')")


def test_a_defined_level_may_show_its_outcome_instead_of_the_state():
    """Editorial redevelopment, section 6: "acceptance criteria defined" is replaced by
    the outcome; any other state is still shown."""
    export = _export()
    export["needs"][0]["acceptance"] = {lv: "acceptance criteria defined" for lv in mapqa.LEVELS}
    g = mapqa.Graph.from_export(export)
    pages = _site(export)
    page = pages["capabilities-t-need.html"].replace(
        ' <span class="astate a-x">acceptance criteria defined</span>', "")
    assert mapqa.check_site(g, pages | {"capabilities-t-need.html": page}) == []
    export["needs"][0]["acceptance"]["baseline"] = "acceptance criteria incomplete"
    g = mapqa.Graph.from_export(export)
    [f] = [f for f in mapqa.check_site(g, pages | {"capabilities-t-need.html": page})
           if f.check == "PUBHTML"]  # the stale JSON is reported too, as PUBMAP
    assert "baseline acceptance" in f.observed


def test_published_site_must_match_the_records():
    export = _export()
    g = mapqa.Graph.from_export(export)
    pages = _site(export)
    assert mapqa.check_site(g, pages) == []
    # a number stored as a float, or an absent field stored empty, is the same record
    pub = json.loads(pages["capabilities-t-need.json"])
    pub["thresholds"]["minimum"]["capacity"][0]["target"] = 15.0
    pub["thresholds"]["minimum"]["reliability"] = []
    pages["capabilities-t-need.json"] = json.dumps(pub)
    assert mapqa.check_site(g, pages) == []
    pub["rules"][0]["expr"] = {"all": ["source"]}
    pub["nodes"][1]["optional"] = True
    pages["capabilities-t-need.json"] = json.dumps(pub)
    assert [(f.check, f.observed) for f in mapqa.check_site(g, pages)] == [
        ("PUBMAP", "differs in nodes, rules")]


def test_published_site_missing_map_index_or_json():
    export = _export()
    g = mapqa.Graph.from_export(export)
    pages = _site(export) | {"capabilities-t-need.json": None, "needs.html": ""}
    assert sorted(f.check for f in mapqa.check_site(g, pages)) == ["PUBINDEX", "PUBMISSING"]
    pages["capabilities-t-need.json"] = "{"
    assert any(f.check == "PUBMAP" and "unreadable" in f.observed for f in mapqa.check_site(g, pages))


def test_register_closes_only_what_is_no_longer_found():
    a, b, c = ({"id": f"NCR-{x}", "check": x} for x in "ABC")
    reg = mapqa.close_out([a, b], [b, c], "run 2")
    assert [(f["id"], f["status"], f["verification"]) for f in reg] == [
        ("NCR-A", "closed", "run 2"), ("NCR-B", "open", ""), ("NCR-C", "open", "")]


def test_runner_writes_the_register_against_a_baseline(tmp_path):
    import run_qa
    src = tmp_path / "e.json"
    src.write_text(json.dumps(_export(sabotage=True)))
    assert run_qa.main(["--export", str(src), "--out", str(tmp_path / "base")]) == 1
    src.write_text(json.dumps(_export()))
    assert run_qa.main(["--export", str(src), "--out", str(tmp_path / "now"),
                        "--baseline", str(tmp_path / "base")]) == 0
    ncr = json.loads((tmp_path / "now" / "ncr.json").read_text())
    assert ncr and {f["status"] for f in ncr} == {"closed"}
    assert ncr[0]["verification"].startswith("not reported by run_qa.py at graph revision 1")
    assert "closed 1, open 0" in (tmp_path / "now" / "summary.txt").read_text()
    assert json.loads((tmp_path / "now" / "research.json").read_text()) == []
