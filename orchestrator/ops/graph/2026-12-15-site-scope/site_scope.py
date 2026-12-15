"""Site-specific implementation out of Applied Commons (maintainer decision
2026-12-15): site resource and demand modelling, pathway selection,
investment planning and operating economics are implementation work, not
AC's. The proving ground is an external implementation that may contribute
evidence.

- Research tasks that need a site's data (job basket, load profile, surveys,
  inventories, local services, national approval routes, pilots, enterprise
  economics) are dismissed; a queued job on one fails with it.
- Five tasks keep their generic question without the site clause.
- Kept tasks stop waiting on dismissed ones.
- The maps lose their site profile reference and the proving ground's
  jurisdiction note; approved maps are reopened, corrected and approved
  again with the earlier decision carried. Capabilities, routes, rules and
  values are unchanged.

    site_scope.py API OUT/ [--apply]
    site_scope.py --rollback OUT/ API"""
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

DAY = "2026-12-15"
BY = "maintainer (scope decision 2026-12-15, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), site scope 2026-12-15"
NOTE = "out of Applied Commons scope: site-specific implementation work (maintainer decision 2026-12-15)"

DISMISS = [
    # field work
    429, 435, 439, 441, 445, 451, 453, 456, 460, 463, 464, 468, 472, 473, 476, 477, 481, 484,
    487, 488, 492, 493, 495, 499, 500, 503, 504, 505, 507, 511, 512, 513, 516,
    # desk tasks that need a site's data, local services or national approval routes
    431, 432, 433, 434, 436, 437, 442, 449, 452, 454, 466, 474, 479, 480, 482, 483, 486,
    489, 490, 491, 494, 496, 497, 498, 506, 508, 509, 510, 514, 515,
    # service targets tied to a site's basket, demand or pilot
    577, 578, 589, 590, 591, 592, 594, 595,
    # enterprise market and cost evidence; labour, market and capital supply; community scope
    *range(78, 100), 75, 76, 107,
]

NARROW = {
    "map:CM-SANITATION:SA-R1": {
        "title": "Sanitation safety planning for a household or small site",
        "question": "Which WHO sanitation safety planning steps apply to one household or small site?",
        "decision": "Which steps a household or small-site sanitation plan covers.",
        "deliverable": "SSP step checklist with sources.",
        "next_action": "An implementation applies the checklist to its own site.",
        "stop_condition": "Steps sourced from WHO guidance or marked not found; no dimensions or setbacks derived."},
    "map:CM-WATER:WA-R1": {
        "question": "Which microbial and chemical parameters should a private well test cover, and "
                    "which treatment classes address each hazard (WHO GDWQ)?",
        "deliverable": "Parameter list with reasons; hazard-to-treatment table with sources.",
        "next_action": "An implementation tests its own source against the list.",
        "stop_condition": "WHO and other official sources only; no doses."},
    "map:CM-FOOD:FD-R3": {
        "question": "What feed, water, space and welfare requirements apply to a small laying flock "
                    "under EU rules and extension guidance?",
        "evidence": "Council Directives 98/58/EC and 1999/74/EC, cited by article; space, feed and "
                    "water figures for small laying flocks from extension guidance, cited with table."},
    "map:CM-SOIL:SOIL-R2": {
        "title": "Soil test interpretation and rotation",
        "question": "What crop-specific soil testing, interpretation and rotation guidance exists for "
                    "cold temperate climates?",
        "decision": "Sampling method and rotation rules.",
        "deliverable": "Decision variables and applicable limits.",
        "evidence": "Nordic-Baltic or other cold-temperate extension guidance on soil sampling "
                    "(depth, interval) and on interpreting pH and nutrients per crop, cited with section.",
        "next_action": "An implementation samples its own plots by the method.",
        "stop_condition": "Extension sources and FAO only."},
    "map:CM-SANITATION:SA-R4": {
        "title": "Safe nutrient recovery",
        "question": "What evidence and guidance (WHO, EU) govern composting clean organics, using "
                    "manure and recovering human-derived nutrients safely?",
        "decision": "Which recovery routes are safe, and under what conditions."},
    "map:CM-PRESERVE:QA1": {
        "question": "For each common stored food group: what storage loss over the intended period is "
                    "achievable by each route, and how usable kg-months, energy and labour per usable "
                    "kg are measured.",
        "inputs": "UMaine #4135; NCHFP; PR-R3 Nordic and Baltic storage measurements."},
    "map:CM-CLOTHING:QA1": {"inputs": "Public-health, extension and household-economics sources."},
    "map:CM-MOBILITY:QA1": {"inputs": "Rural accessibility and transport guidance."},
    "map:CM-CONTINUITY:QA1": {
        "inputs": "Service dependencies (CON-R1); national preparedness guidance where applied."},
}

JURISDICTION = ("Where it is applied. The proving ground's is Estonia (EU): see its site profile.",
                "Where it is applied.")
TEXT = [("; the site profile names them.", "."),
        ("Survey the existing barn, routes and services.", "Survey existing buildings, routes and services.")]


def _strings(v, fn):
    if isinstance(v, dict):
        return {k: _strings(x, fn) for k, x in v.items()}
    if isinstance(v, list):
        return [_strings(x, fn) for x in v]
    return fn(v) if isinstance(v, str) else v


def corrected_map(m):
    m = copy.deepcopy(m)
    hits = {"site_profile": int(m.pop("site_profile", None) is not None), "jurisdiction": 0, "text": 0}
    for t in (m.get("thresholds") or {}).values():
        if t.get("jurisdiction") == JURISDICTION[0]:
            t["jurisdiction"] = JURISDICTION[1]
            hits["jurisdiction"] += 1

    def fix(s):
        for old, new in TEXT:
            if old in s:
                hits["text"] += 1
                s = s.replace(old, new)
        return s
    m = _strings(m, fix)
    return m, hits


def task_plan(api):
    tasks = {t["key"]: t for s in ("open", "done", "dismissed")
             for t in call(api, "GET", f"/library/tasks?status={s}")}
    by_id = {t["id"]: t for t in tasks.values()}
    problems = [f"no task {i}" for i in DISMISS if i not in by_id]
    problems += [f"task {i} is {by_id[i]['status']}" for i in DISMISS
                 if i in by_id and by_id[i]["status"] != "open"]
    gone = {by_id[i]["key"] for i in DISMISS if i in by_id}
    revise = {}
    for key, change in NARROW.items():
        t = tasks.get(key)
        if not t or t["status"] != "open" or t["id"] in DISMISS:
            problems.append(f"cannot narrow {key}")
            continue
        revise[key] = change
    for t in tasks.values():
        if t["status"] != "open" or t["id"] in DISMISS:
            continue
        deps = (t["detail"] or {}).get("depends_on") or []
        if set(deps) & gone:
            revise.setdefault(t["key"], {})["depends_on"] = [d for d in deps if d not in gone]
    posts = []
    for key, change in revise.items():
        t = tasks[key]
        detail = copy.deepcopy(t["detail"])
        detail.update({k: v for k, v in change.items() if k != "title"})
        posts.append({"key": key, "kind": t["kind"], "subject": t.get("subject") or "",
                      "title": change.get("title", t["title"]), "priority": t["priority"],
                      "detail": detail})
    return tasks, by_id, gone, posts, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    tasks, by_id, gone, posts, problems = task_plan(api)
    g = call(api, "GET", "/graph/export?candidates=true")
    maps = {n["map"]["key"]: n for n in g["needs"] if n.get("map")}
    plan, total = {}, {"site_profile": 0, "jurisdiction": 0, "text": 0}
    for k, n in maps.items():
        m, hits = corrected_map(n["map"])
        if any(hits.values()):
            plan[k] = m
            for h in total:
                total[h] += hits[h]
    print("tasks: dismiss", len(gone), "| revise", len(posts), [p["key"] for p in posts])
    for p in posts:
        print("  ", p["key"], "| deps", p["detail"].get("depends_on"))
    print("maps:", len(plan), "| approved", sum(maps[k]["status"] == "approved" for k in plan),
          "| removed", total, "| graph revision", g["graph_revision"])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    pre = {"tasks": [tasks[p["key"]] for p in posts] + [by_id[i] for i in DISMISS]}
    json.dump(pre, open(os.path.join(out, "tasks-pre.json"), "w"))
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    r = call(api, "POST", "/library/tasks", {"tasks": posts, "decided_by": BY})
    print("revised:", r)
    for i in DISMISS:
        call(api, "POST", f"/library/tasks/{i}", {"status": "dismissed", "note": NOTE, "decided_by": BY})
    print("dismissed", len(DISMISS))
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    base = {"origin": "maintainer", "proposed_by": PROPOSER}
    what = ("site profile reference and the proving ground's jurisdiction note removed (maintainer "
            "scope decision 2026-12-15: site-specific implementation is outside Applied Commons)")
    for k, m in plan.items():
        n = maps[k]
        nid = need_ids[n["code"]]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision",
                 {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY}: {what}."})
        r = call(api, "POST", "/graph/updates", {**base, "summary": f"{k}: {what}",
                                                  "needs": [need_row(n, cats, m)]})
        assert not r["skipped"], (k, r["skipped"])
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY}: {what}. Capabilities, routes, rules and values "
                         f"unchanged." + previous(n))[:2000],
                "independent_check": n.get("independent_check")})
        print(k, n["status"])
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    st = {n["map"]["key"]: n["status"] for n in after["needs"] if n.get("map")}
    changed = [k for k in st if st[k] != maps[k]["status"]]
    left = [k for k, n in ((n["map"]["key"], n) for n in after["needs"] if n.get("map"))
            if n["map"].get("site_profile") or "Estonia" in json.dumps(n["map"])]
    print("revision", after["graph_revision"], "| status changed:", changed, "| still naming the site:",
          left, "| problems", after["problems"])
    return 3 if changed or left or after["problems"] else 0


def rollback(out, api):
    pre = json.load(open(os.path.join(out, "tasks-pre.json")))
    by = f"{BY} (rollback)"
    for t in pre["tasks"]:
        if t["id"] in DISMISS:
            call(api, "POST", f"/library/tasks/{t['id']}", {"status": "open", "note": "rollback", "decided_by": by})
    revised = [{"key": t["key"], "kind": t["kind"], "subject": t.get("subject") or "", "title": t["title"],
                "priority": t["priority"], "detail": t["detail"]} for t in pre["tasks"] if t["id"] not in DISMISS]
    if revised:
        print("tasks:", call(api, "POST", "/library/tasks", {"tasks": revised, "decided_by": by}))
    g = json.load(open(os.path.join(out, "pre.json")))
    base = {"origin": "maintainer", "proposed_by": by}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    now = {n["map"]["key"]: n for n in call(api, "GET", "/graph/export?candidates=true")["needs"] if n.get("map")}
    for n in g["needs"]:
        k = (n.get("map") or {}).get("key")
        if not k or json.dumps(now[k]["map"], sort_keys=True) == json.dumps(n["map"], sort_keys=True):
            continue
        nid = need_ids[n["code"]]
        if now[k]["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
        call(api, "POST", "/graph/updates", {**base, "summary": f"rollback {k}", "needs": [need_row(n, cats, n["map"])]})
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {"decision": "approved", "decided_by": n.get("decided_by") or by,
                 "note": n.get("decision_note") or "", "independent_check": n.get("independent_check")})
        print("rolled back", k)
    print("a queued job failed with a dismissed task stays failed: requeue it by hand")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
