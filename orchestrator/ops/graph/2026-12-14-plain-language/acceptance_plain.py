"""Acceptance criteria as outcomes (maintainer review 2026-12-14, legacy
audit): criteria that prescribed a means, a record, an activity or an
arbitrary count are restated as the outcome they stand for, and made
conditional on the hazard, the household or the scale where they apply only
there; threshold text in plain words; management steps required only where
the activity needs them.

    acceptance_plain.py API OUT/ [--candidates | --all] [--apply]
        --candidates  the three candidate maps (no approval affected)
        --all         also the approved maps: reopened, corrected and approved
                      again only on the maintainer's approval of the review
        --approved-maps  the approved maps only (the candidate maps were done first)
    acceptance_plain.py --review API FILE      before and after, as Markdown
    acceptance_plain.py --rollback OUT/ API"""
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, need_row, previous = cc.call, cc.need_row, cc.previous

DAY = "2026-12-14"
BY = "maintainer (review of AI-generated acceptance criteria 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), acceptance criteria as outcomes 2026-12-14"
B = "the need's acceptance at this level, as an outcome (maintainer review 2026-12-14)"
PASS = {"unit": "pass", "target": 1.0, "compare": "=", "state": "assumed", "basis": B}
CANDIDATES = ("CM-AIR", "CM-HEALTH", "CM-HOMESAFETY")

# key: need text, outcomes, values (level, kind, metric as it stands, change or None to drop),
# improvements, rules ("drop", level, cap) / ("if", level, cap, condition).
EDITS = {
    "CM-AIR": {
        "need": {"improved_threshold": "Indoor fine particles near the long-term health guideline "
                 "all year, with ventilation and controls matched to the sources in the home."},
        "outcome": {"improved": "Indoor fine particles near the long-term health guideline all year."},
        "values": [
            ("minimum", "criteria", "a working carbon monoxide alarm in each room where fuel is burned",
             {"condition": "fuel is burned indoors"}),
            ("minimum", "capacity", "occupied rooms walked through for air hazards",
             {"metric": "the air hazards of the occupied rooms identified"}),
            ("improved", "capacity", "living spaces monitored continuously",
             {"metric": "sources of fine particles controlled at source, by ventilation or by filtration", **PASS}),
        ],
        "improvements": ["lower-emission heating and cooking", "heat-recovery ventilation"],
    },
    "CM-HEALTH": {
        "need": {"improved_threshold": "Care reachable without travel the person cannot manage, by "
                 "remote consultation where suitable; continuity with a known clinician; health "
                 "reviewed as often as each person's health requires."},
        "outcome": {"improved": "Care reachable without travel the person cannot manage; continuity "
                    "with a known clinician; health reviewed as each person's health requires."},
        "values": [
            ("minimum", "criteria", "each person's conditions, medicines and allergies written down at home",
             {"condition": "a household member has a long-term condition, regular medicines or allergies"}),
            ("improved", "criteria", "a teleconsultation completed from home in the last year where offered",
             {"metric": "routine care reachable without travel the person cannot manage", **PASS}),
            ("improved", "criteria", "each person's health needs reviewed in the last year",
             {"metric": "each person's health reviewed at the interval their conditions call for"}),
        ],
    },
    "CM-HOMESAFETY": {
        "need": {"baseline_threshold": "Every adult in the household trained in first aid; fire "
                 "equipment suited to the fire risks; everyone able to get out safely and knowing "
                 "how; alarms working and replaced at the end of their service life; tick-bite "
                 "prevention where ticks are present, with vaccination where a vaccine is "
                 "recommended against the local disease.",
                 "improved_threshold": "Where emergency services take long to arrive: first aid "
                 "skills for a long wait, a way to get help or leave when severe weather cuts "
                 "access, and neighbours able to help."},
        "outcome": {"baseline": "Every adult trained in first aid; fire equipment suited to the "
                    "risks; everyone able to get out safely; alarms working; tick-borne disease "
                    "prevented where ticks are present.",
                    "improved": "Where help takes long to arrive: first aid for a long wait, a way "
                    "to get help or leave in severe weather, and neighbours able to help."},
        "values": [
            ("baseline", "capacity", "adults trained in first aid",
             {"metric": "every adult in the household trained in first aid", **PASS}),
            ("baseline", "criteria", "alarms tested monthly and replaced at the end of their service life",
             {"metric": "alarms working and within their service life"}),
            ("baseline", "criteria", "escape drills practised by the whole household",
             {"metric": "everyone in the home can get out safely and knows how", **PASS, "research": ""}),
            ("baseline", "criteria", "extinguishers by fire class and location",
             {"metric": "fire equipment suited to the fire risks present"}),
            ("improved", "criteria", "a written winter evacuation and contact plan",
             {"metric": "a way to get help or leave when severe weather cuts access",
              "condition": "severe weather can cut access to the home"}),
            ("improved", "criteria", "at least one adult with remote or wilderness first aid training",
             {"condition": "emergency services take long to arrive"}),
        ],
    },
    "CM-CARE": {
        "need": {"minimum_threshold": "The help each person needs is known and agreed with them; "
                 "urgent or specialist needs referred.",
                 "baseline_threshold": "Agreed everyday help arrives reliably from competent "
                 "people, with cover when the usual helper cannot come; needs that cannot be met "
                 "are referred.",
                 "improved_threshold": "People do more for themselves where they want to; carers "
                 "have a manageable workload and breaks; help continues if a carer stops."},
        "outcome": "need",
        "values": [("improved", "criteria", "respite available to every carer",
                    {"metric": "breaks available to every unpaid carer",
                     "condition": "an unpaid carer gives regular help"})],
    },
    "CM-CLOTHING": {
        "values": [("minimum", "criteria", "a representative repair demonstrated",
                    {"metric": "clothing and footwear kept wearable by repair at home or by a service"})],
    },
    "CM-COMMS": {
        "need": {"improved_threshold": "Communications continue through the disruptions likely at "
                 "the location (power cuts, loss of the internet or mobile link) for as long as the "
                 "household needs: by a second path, off-grid messaging or backup energy as "
                 "location and cost allow; sensor readings from across the property where needed."},
        "outcome": {"improved": "Emergency calls, warnings and household contact continue through "
                    "likely disruptions; sensor readings from across the property where needed."},
        "values": [
            ("improved", "criteria", "each path fails over to the other",
             {"metric": "emergency calls, warnings and contact with neighbours continue through the "
                        "loss of power or of any one network"}),
            ("improved", "capacity", "independent internet paths",
             {"metric": "time communications keep working through a credible outage", "target": None,
              "unit": "h", "compare": ">=", "state": "unknown", "basis": "",
              "research": ("baseline", "capacity", "time the devices that matter run on backup energy")}),
        ],
    },
    "CM-CONTINUITY": {
        "need": {"baseline_threshold": "For the disruptions likely in the area, each critical "
                 "service has a fallback shown to work and a way to restore it.",
                 "improved_threshold": "Real events and exercises show services recovering "
                 "faster; failures that would take out several services at once, and the needs of "
                 "vulnerable people, are dealt with."},
        "outcome": "need",
        "values": [("baseline", "criteria", "each fallback tested in a safe planned exercise",
                    {"metric": "each fallback shown to work, in a safe test or a real event"})],
        "rules": [("drop", "baseline", "con-exercises")],
    },
    "CM-ELECTRIC": {
        "need": {"minimum_threshold": "Essential loads served safely; what happens to them in an "
                 "outage is known and workable.",
                 "baseline_threshold": "Normal loads and the tools in use served without unsafe "
                 "overloads; critical loads covered by a backup route for the duration chosen."},
        "outcome": "need",
        "values": [
            ("minimum", "criteria", "outage plan exercised",
             {"metric": "essential loads have a workable fallback in an outage, or can safely do without power"}),
            ("baseline", "criteria", "backup route transfer tested without backfeed",
             {"condition": "a backup supply can feed the installation"}),
        ],
    },
    "CM-EXCHANGE": {
        "need": {"minimum_threshold": "Goods or services exchanged on agreed terms and paid for "
                 "lawfully, with a way to put problems right."},
        "outcome": "need",
        "values": [
            ("minimum", "capacity", "one transaction traced from agreement to fulfilment",
             {"metric": "exchanges completed on the agreed terms"}),
            ("baseline", "criteria", "every order traceable from order to settlement",
             {"metric": "orders traceable from order to payment",
              "condition": "food or other regulated goods are sold"}),
        ],
        "rules": [("drop", "minimum", "exc-demand-aggregation"), ("drop", "minimum", "exc-procurement-orders")],
    },
    "CM-FOOD": {
        "need": {"improved_threshold": "Most of the diet grown locally year-round with low external inputs."},
        "rules": [("if", "improved", "winter-protected-cultivation",
                   "the growing season cannot supply fresh vegetables year-round without protection")],
    },
    "CM-GOVERNANCE": {
        "need": {"baseline_threshold": "A legal or operating structure suited to the group's size "
                 "and risks; decisions and accounts open to members; commitments within agreed "
                 "limits; disagreements have a fair route."},
        "outcome": "need",
        "values": [
            ("baseline", "criteria", "decisions recorded with documented authority",
             {"metric": "decisions and accounts available to members"}),
            ("baseline", "criteria", "a complaint process in use",
             {"metric": "a fair route for complaints and disagreements"}),
            ("improved", "criteria", "reserves cover obligations and planned asset replacement",
             {"condition": "the organisation holds obligations or assets that need replacing"}),
        ],
    },
    "CM-INFRA": {
        "values": [("minimum", "criteria", "hazards and access rights recorded in a condition register",
                    {"metric": "site hazards and access rights known"})],
    },
    "CM-LIVELIHOOD": {
        "need": {"baseline_threshold": "A pilot produces acceptable outputs and real sales or "
                 "household savings; income covers variable costs, or a subsidy or public-benefit "
                 "reason to continue is agreed."},
        "outcome": "need",
        "values": [
            ("minimum", "criteria", "a cost sheet with unresolved constraints visible",
             {"metric": "costs known, including what is still uncertain"}),
            ("baseline", "criteria", "positive contribution after variable costs, or a documented subsidy or mission rationale",
             {"metric": "income covers variable costs, or a subsidy or public-benefit reason to continue is agreed"}),
            ("improved", "criteria", "equipment replacement funded from surplus or a named funding source",
             {"metric": "equipment the activity depends on can be replaced when it wears out",
              "condition": "the activity depends on equipment that wears out"}),
        ],
    },
    "CM-PRESERVE": {
        "need": {"baseline_threshold": "Stored and preserved food covers the household's needs "
                 "between harvests, by validated methods, each food kept at the conditions it needs."},
        "outcome": "need",
        "values": [("improved", "criteria", "every batch traceable",
                    {"condition": "preserved food is sold or given beyond the household"})],
    },
    "CM-SHARED": {
        "need": {"minimum_threshold": "Everyone knows what is shared, who looks after it, who may "
                 "use it and how to use it safely.",
                 "baseline_threshold": "A regular lending or shared-space service with predictable "
                 "access, items kept in working order, users checked as competent where an item is "
                 "hazardous, and fees or funding made clear.",
                 "improved_threshold": "Use and demand justify what is shared; access is fair; the "
                 "service continues and essential items can be replaced."},
        "outcome": "need",
        "values": [
            ("minimum", "capacity", "every shared asset has an owner, custodian, condition record and access rules",
             {"metric": "each shared item has someone responsible for it and rules for safe use"}),
            ("improved", "criteria", "replacement funded for every asset in the portfolio",
             {"metric": "items the service depends on can be replaced when they wear out, unless "
                        "donated, obsolete or easily replaced"}),
        ],
        "rules": [("if", lv, "shr-competence-check", "using the item safely needs training or a competence check")
                  for lv in ("minimum", "baseline", "improved")],
    },
    "CM-SKILLS": {
        "need": {"baseline_threshold": "People can do the tasks they need on their own, shown on "
                 "the job and assessed in proportion to the hazard; regulated work only by people "
                 "holding the required qualification.",
                 "improved_threshold": "Skills pass reliably to new learners, so no essential task "
                 "depends on one person; instructions for hazardous tasks stay current."},
        "outcome": "need",
        "values": [
            ("baseline", "criteria", "competence demonstrated against a reviewed rubric with assessor sign-off",
             {"metric": "competence shown on the task, assessed in proportion to its hazard"}),
            ("improved", "criteria", "procedures reviewed after each change or incident",
             {"metric": "instructions for hazardous tasks kept current", "condition": "the task is hazardous"}),
        ],
        "rules": [("if", "baseline", "skl-skill-records", "the tasks are hazardous or regulated"),
                  ("if", "improved", "skl-skill-records", "the tasks are hazardous or regulated")],
    },
    "CM-SOIL": {
        "need": {"minimum_threshold": "Soil condition and obvious erosion or contamination risks "
                 "known for each growing area; unsafe inputs kept out.",
                 "baseline_threshold": "Fertility, soil cover, water and traffic managed for the "
                 "crops grown; results followed through a season."},
        "outcome": "need",
        "values": [
            ("minimum", "criteria", "obvious erosion and contamination risks recorded",
             {"metric": "obvious erosion and contamination risks known"}),
            ("minimum", "capacity", "every management zone assessed by a representative sample",
             {"metric": "each growing area's soil assessed"}),
            ("baseline", "capacity", "every cultivated zone has a crop- and soil-specific plan", None),
        ],
        "rules": [("drop", "minimum", "env-soil-weather-monitoring"),
                  ("drop", "baseline", "soil-response-monitoring"),
                  ("if", "baseline", "soil-water-management", "the soil water assessment shows irrigation or drainage is needed"),
                  ("if", "improved", "soil-water-management", "the soil water assessment shows irrigation or drainage is needed"),
                  ("if", "baseline", "soil-erosion-compaction", "the land is prone to erosion or compaction"),
                  ("if", "improved", "soil-erosion-compaction", "the land is prone to erosion or compaction")],
    },
    "CM-TIMBER": {
        "values": [
            ("minimum", "criteria", "source, species and condition recorded",
             {"metric": "source, species and condition of the stock known"}),
            ("improved", "criteria", "quality checked independently",
             {"metric": "quality checked against the product's use, independently where it is structural or sold"}),
        ],
    },
    "CM-WORKSHOP": {
        "values": [("minimum", "criteria", "each repair measured and documented",
                    {"metric": "repaired items returned to safe use"})],
    },
}


def corrected(n):
    """(need row fields, map) after the edits, and the problems found."""
    key = n["map"]["key"]
    e = EDITS[key]
    m = copy.deepcopy(n["map"])
    fields = dict(e.get("need") or {})
    problems = []
    outcome = e.get("outcome") or {}
    if outcome == "need":
        outcome = {lv: fields[f"{lv}_threshold"] for lv in ("minimum", "baseline", "improved")
                   if f"{lv}_threshold" in fields}
    for lv, text in outcome.items():
        m["thresholds"][lv]["outcome"] = text
    for lv, kind, metric, change in e.get("values") or []:
        vals = m["thresholds"][lv][kind]
        hit = [i for i, v in enumerate(vals) if v["metric"] == metric]
        if len(hit) != 1:
            problems.append(f"{key} {lv} {kind}: {metric!r} found {len(hit)} times")
            continue
        if change is None:
            vals.pop(hit[0])
            continue
        v = vals[hit[0]]
        change = dict(change)
        if isinstance(change.get("research"), tuple):
            rl, rk, rm = change["research"]
            change["research"] = next(x["research"] for x in m["thresholds"][rl][rk] if x["metric"] == rm)
        v.update(change)
        if v.get("state") == "assumed" and not v.get("basis"):
            v["basis"] = B
    if "improvements" in e:
        fields["improvements"] = e["improvements"]
    for op in e.get("rules") or []:
        lv = op[1]
        rule = next(r for r in m["rules"] if r["level"] == lv)
        expr = rule["expr"]["all"]
        if op[2] not in expr:
            problems.append(f"{key} {lv}: {op[2]} not a plain entry")
            continue
        i = expr.index(op[2])
        if op[0] == "drop":
            expr.pop(i)
        else:
            expr[i] = {"if": {"then": op[2], "condition": op[3]}}
    plain = set()
    for r in m["rules"]:
        plain |= {x for x in r["expr"]["all"] if isinstance(x, str)}
    for node in m["nodes"]:
        if any(op[0] == "if" and op[2] == node["capability"] for op in e.get("rules") or []) \
                and node["capability"] not in plain:
            node["optional"] = True
    for lv in ("minimum", "baseline", "improved"):
        for kind in ("criteria", "capacity"):
            if not m["thresholds"][lv][kind]:
                problems.append(f"{key} {lv} {kind} empty")
    return fields, m, problems


def what(key):
    e = EDITS[key]
    parts = []
    if e.get("values"):
        parts.append(f"{len(e['values'])} acceptance values restated as outcomes or made conditional")
    if e.get("need"):
        parts.append("threshold text in plain words")
    if e.get("rules"):
        parts.append("; ".join(f"{op[2]} {'no longer required at ' + op[1] if op[0] == 'drop' else 'required at ' + op[1] + ' only if ' + op[3]}"
                               for op in e["rules"]))
    return "; ".join(parts)


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    if argv[1] == "--review":
        return review(argv[2].rstrip("/"), argv[3])
    api, out = argv[1].rstrip("/"), argv[2]
    keys = list(EDITS) if "--all" in argv else list(CANDIDATES)
    if "--approved-maps" in argv:
        keys = [k for k in EDITS if k not in CANDIDATES]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    needs = {n["map"]["key"]: n for n in g["needs"] if n.get("map")}
    problems = []
    plan = {}
    for k in keys:
        fields, m, p = corrected(needs[k])
        problems += p
        plan[k] = (fields, m)
    print("revision", g["graph_revision"], "| maps", len(keys), "| approved among them",
          [k for k in keys if needs[k]["status"] == "approved"])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    base = {"origin": "maintainer", "proposed_by": PROPOSER}
    for k in keys:
        n = needs[k]
        nid = need_ids[n["code"]]
        fields, m = plan[k]
        w = what(k)
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision",
                 {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY}: {w}."})
        row = need_row(n, cats, m)
        row.update(fields)
        r = call(api, "POST", "/graph/updates", {**base, "summary": f"{k}: {w}", "needs": [row]})
        assert not r["skipped"], (k, r["skipped"])
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY} by the maintainer after review of the corrected "
                         f"acceptance criteria: {w}. Covers the capability architecture and "
                         f"acceptance framework only, not its capabilities, technologies or designs."
                         + previous(n))[:2000],
                "independent_check": n.get("independent_check")})
        print(k, "|", w)
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    st = {n["map"]["key"]: n["status"] for n in after["needs"] if n.get("map")}
    changed = [k for k in st if st[k] != needs[k]["status"]]
    print("revision", after["graph_revision"], "| status changed:", changed, "| problems", after["problems"])
    return 3 if changed or after["problems"] else 0


def review(api, path):
    g = call(api, "GET", "/graph/export?candidates=true")
    needs = {n["map"]["key"]: n for n in g["needs"] if n.get("map")}
    lines = [f"# Acceptance criteria as outcomes: review, graph revision {g['graph_revision']}", ""]
    for k in EDITS:
        n = needs[k]
        fields, m, _ = corrected(n)
        lines += [f"## {k} ({n['status']}): {n['name']}", ""]
        for f, v in fields.items():
            if f == "improvements":
                lines += [f"- improvements: {n.get(f)} -> {v}"]
            else:
                lines += [f"- {f.replace('_threshold', '')} threshold", f"  - was: {n.get(f)}", f"  - now: {v}"]
        for lv, kind, metric, change in EDITS[k].get("values") or []:
            new = next((x for x in m["thresholds"][lv][kind] if change and x["metric"] == (change.get("metric") or metric)), None)
            show = "removed" if new is None else new["metric"] + (f" (only if {new['condition']})" if new.get("condition") else "") \
                + ("" if new.get("state") != "unknown" else " [unknown, researched]")
            lines += [f"- {lv} {kind}: {metric}", f"  - now: {show}"]
        for op in EDITS[k].get("rules") or []:
            lines += [f"- rule {op[1]}: {op[2]} " + ("no longer required" if op[0] == "drop" else f"required only if {op[3]}")]
        lines.append("")
    open(path, "w").write("\n".join(lines))
    print("wrote", path, len(lines), "lines")
    return 0


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    by = f"{BY} (rollback)"
    base = {"origin": "maintainer", "proposed_by": by}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    now = {n["map"]["key"]: n for n in call(api, "GET", "/graph/export?candidates=true")["needs"] if n.get("map")}
    for n in g["needs"]:
        k = (n.get("map") or {}).get("key")
        same = all(json.dumps(now[k].get(f), sort_keys=True) == json.dumps(n.get(f), sort_keys=True)
                   for f in ("map", *cc.NEED_FIELDS)) if k in EDITS else True
        if same:
            continue
        nid = need_ids[n["code"]]
        if now[k]["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
        call(api, "POST", "/graph/updates", {**base, "summary": f"rollback {k}", "needs": [need_row(n, cats, n["map"])]})
        if n["status"] == "candidate" and not n.get("decided_by"):
            print("rolled back", k)
            continue
        call(api, "POST", f"/graph/needs/{nid}/decision", {"decision": n["status"], "decided_by": n.get("decided_by") or by,
             "note": n.get("decision_note") or "", "independent_check": n.get("independent_check")})
        print("rolled back", k)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
