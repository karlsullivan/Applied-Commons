"""Apply the map QA corrections (phase C) and check them before posting.

    apply_qa.py EXPORT.json TASKS.json OUT/ [--post API]

Reads the graph export and the research tasks, applies every Fix, writes
the graph updates, the tasks and the corrected export to OUT/, and runs the
QA checker on the corrected export. It posts only if the corrected maps
have no errors and no private place name is in the payload. Run it first
without --post and validate OUT/payload.json in the API container
(validate_api.py): the API's models check more than the QA checker. Approved needs
are reopened to candidate first and are not re-approved: that is the
maintainer's decision."""
import copy
import hashlib
import importlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "app"))
import qa_common as qc  # noqa: E402
import mapqa  # noqa: E402
from acceptance import leaves, rename  # noqa: E402

MODULES = ("fix_approved", "fix_wave1", "fix_wave2", "fix_text")
NEED_FIELDS = ("code", "name", "desired_state", "minimum_threshold", "baseline_threshold",
               "improved_threshold", "improvements", "baseline_status", "baseline_note")
CAP_FIELDS = ("code", "name", "description", "purpose", "requires", "produces",
              "external_dependencies", "self_reproduction_fraction", "resilience",
              "failure_modes", "confidence", "uncertainties", "safety_critical")


def corrected(export: dict, tasks: list[dict]) -> tuple[dict, list, list, list[str]]:
    """The export with every Fix applied, the graph updates, the tasks to
    post, and the problems found while applying."""
    g = copy.deepcopy(export)
    problems: list[str] = []
    NEW = list(getattr(importlib.import_module("fix_text"), "NEW_CAPABILITIES", []))
    for c in NEW:
        if c["code"] in {x["code"] for x in g["capabilities"]}:
            problems.append(f"{c['code']} is new but already exists")
        g["capabilities"].append({**c, "status": "candidate"})
    cats = {c["id"]: c["name"] for c in g["categories"]}
    needs = {(n.get("map") or {}).get("key"): n for n in g["needs"] if (n.get("map") or {}).get("key")}
    updates = []
    for key, fix in qc.FIXES.items():
        need = needs.get(key)
        if need is None:
            problems.append(f"{key}: no such map")
            continue
        m = need["map"]
        new_caps = {c["code"] for c in NEW}
        links = []
        for n in fix.added:
            if n["key"] in {x["key"] for x in m["nodes"]}:
                problems.append(f"{key}: node {n['key']} already exists")
            if n["capability"] not in {c["code"] for c in g["capabilities"]} | new_caps:
                problems.append(f"{key}: no capability {n['capability']}")
            m["nodes"].append(dict(n))
            links.append({"capability": n["capability"], "need": need["code"],
                          "relevance": "supporting" if n["optional"] else "required",
                          "note": f"{key} {n['key']}" + (f": {n['note']}" if n["note"] else ""),
                          "state": "INFERRED"})
        keys = {n["key"]: n["capability"] for n in m["nodes"]}
        for nk, change in fix.nodes.items():
            node = next((n for n in m["nodes"] if n["key"] == nk), None)
            if node is None:
                problems.append(f"{key}: no node {nk}")
                continue
            node.update(change)
        for nk, cov in fix.covers.items():
            node = next((n for n in m["nodes"] if n["key"] == nk), None)
            if node is None:
                problems.append(f"{key}: covers on no node {nk}")
                continue
            node["covers"] = {**(node.get("covers") or {}), **cov}
        if fix.sets:
            m["sets"] = {**(m.get("sets") or {}), **fix.sets}
        for lv, d in fix.levels.items():
            m.setdefault("thresholds", {})[lv] = {**((m.get("thresholds") or {}).get(lv) or {}), **d}
        rules = {r["level"]: r for r in m.get("rules") or []}
        for lv, r in fix.rules.items():
            try:
                for leaf in leaves(r["expr"]):
                    if leaf not in keys and leaf not in keys.values():
                        problems.append(f"{key} {lv}: {leaf} is not a node of the map")
            except ValueError as exc:
                problems.append(f"{key} {lv}: {exc}")
                continue
            rules[lv] = {**r, "expr": rename(r["expr"], lambda x: keys.get(x, x))}
        m["rules"] = [rules[lv] for lv in mapqa.LEVELS if lv in rules] + [
            r for lv, r in rules.items() if lv not in mapqa.LEVELS]
        m["geography"] = fix.geography
        if fix.site:
            m["site_profile"] = fix.site
        m.update(fix.fields)
        if need["status"] == "approved" and not fix.reopen:
            problems.append(f"{key}: {need['code']} is approved; mark the Fix reopen")
        row = {k: need.get(k) for k in NEED_FIELDS if need.get(k) is not None}
        row["category"] = cats[need["category_id"]]
        row["map"] = m
        updates.append({"origin": "maintainer", "proposed_by": qc.PROPOSED_BY,
                        "summary": f"Map QA release: {key} corrected ({need['code']})",
                        "needs": [row], "links": links})
    # Capability text revisions (fix_text): candidates only, every field kept.
    caps = {c["code"]: c for c in g["capabilities"]}
    revs = []
    text = importlib.import_module("fix_text")
    for code in dict.fromkeys([*text.REWRITE, *getattr(text, "CHANGES", {})]):
        old = caps.get(code)
        if old is None or old["status"] != "candidate":
            problems.append(f"{code}: {old and old['status']}, cannot be revised")
            continue
        change = dict(getattr(text, "CHANGES", {}).get(code, {}))
        if code in text.REWRITE:
            try:
                change["uncertainties"] = text.rewrite(code, old.get("uncertainties") or [])
            except ValueError as exc:
                problems.append(str(exc))
                continue
        rec = {k: old.get(k) for k in CAP_FIELDS}
        rec["routes"] = old.get("routes") or []
        rec["bootstrap_level"] = old.get("bootstrap") or None
        rec.update(change)
        old.update(change)
        revs.append(rec)
    impls = {i["code"]: i for i in g["implementations"]}
    for code, before, after in text.IMPLEMENTATION_SQL:
        i = impls.get(code)
        if i is None or i["status"] != "candidate" or (i.get("description") or "").count(before) != 1:
            problems.append(f"implementation {code}: text to replace not found once")
            continue
        i["description"] = i["description"].replace(before, after)
    if revs:
        updates.append({"origin": "maintainer", "proposed_by": qc.PROPOSED_BY,
                        "summary": "Map QA release: research-process notes rewritten as open "
                                   "questions", "capabilities": revs})
    # Existing map tasks: state the evidence that answers them (section 13).
    revised = []
    for t in tasks:
        d = t.get("detail") or {}
        if (str(t.get("key", "")).startswith("map:") and t.get("status", "open") == "open"
                and t.get("kind") == "capability-gap" and not d.get("evidence")):
            revised.append({"key": t["key"], "kind": t["kind"], "subject": t.get("subject") or "",
                            "title": t["title"], "priority": t.get("priority") or 3,
                            "detail": {**d, "evidence": qc.EVIDENCE}})
    new_keys = {t["key"] for t in qc.TASKS}
    clash = new_keys & {t["key"] for t in tasks}
    if clash:
        problems.append(f"new task keys already in use: {sorted(clash)}")
    post_tasks = revised + list(qc.TASKS)
    if NEW:
        updates.insert(0, {"origin": "maintainer", "proposed_by": qc.PROPOSED_BY,
                           "summary": "Map QA release: capabilities the maps lacked", "capabilities": NEW})
    return g, updates, post_tasks, problems


def private_names(payload: str) -> list[str]:
    words = re.findall(r"\w+", payload.lower())
    terms = {*words, *(f"{a} {b}" for a, b in zip(words, words[1:]))}
    return sorted(t for t in terms if hashlib.sha256(t.encode()).hexdigest() in qc.mc.FORBIDDEN_SHA256)


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b"null")


def main(argv):
    export = json.loads(Path(argv[1]).read_text())
    tasks = json.loads(Path(argv[2]).read_text())
    tasks = tasks if isinstance(tasks, list) else tasks.get("tasks", [])
    out = Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for name in MODULES:
        importlib.import_module(name)
    g, updates, post_tasks, problems = corrected(export, tasks)
    after_tasks = [t for t in tasks if t["key"] not in {x["key"] for x in post_tasks}] + post_tasks
    res = mapqa.run(g, after_tasks)
    fixed = set(qc.FIXES)
    errors = [f for f in res["findings"] if f["severity"] == "error"
              and (f["record"].split()[0] in fixed or f["check"] in ("CYCLE", "REF", "DUPID"))]
    (out / "updates.json").write_text(json.dumps(updates, indent=1, ensure_ascii=False))
    (out / "tasks.json").write_text(json.dumps(post_tasks, indent=1, ensure_ascii=False))
    (out / "payload.json").write_text(json.dumps(
        {"updates": updates, "tasks": post_tasks, "decided_by": qc.PROPOSED_BY}, ensure_ascii=False))
    (out / "corrected-export.json").write_text(json.dumps(g, ensure_ascii=False))
    (out / "text.sql").write_text("".join(
        "UPDATE implementations SET description = replace(description, '" + b.replace("'", "''")
        + "', '" + a.replace("'", "''") + "'), revision = nextval('graph_revision'), "
        "updated_at = NOW() WHERE code = '" + c + "' AND status = 'candidate' AND "
        "position('" + b.replace("'", "''") + "' in description) > 0 RETURNING code;\n"
        for c, b, a in importlib.import_module("fix_text").IMPLEMENTATION_SQL))
    (out / "findings.json").write_text(json.dumps(res["findings"], indent=1, ensure_ascii=False))
    counts: dict[str, int] = {}
    for f in res["findings"]:
        counts[f"{f['check']}/{f['severity']}"] = counts.get(f"{f['check']}/{f['severity']}", 0) + 1
    print(json.dumps({"maps_fixed": len(fixed), "updates": len(updates),
                      "tasks_new": len(qc.TASKS), "tasks_revised": len(post_tasks) - len(qc.TASKS),
                      "findings": dict(sorted(counts.items()))}))
    names = private_names(json.dumps([updates, post_tasks], ensure_ascii=False))
    if names:
        problems.append("a private place name is in the payload (country level only)")
    for f in errors:
        problems.append(f"{f['check']}: {f['record']}: {f['observed']}")
    if problems:
        print("PROBLEMS:")
        for x in problems:
            print(" -", x)
        return 1
    if "--post" in argv:
        api = argv[argv.index("--post") + 1].rstrip("/")
        ids = {n["code"]: n for n in call(api, "GET", "/graph/needs")}
        for fix in qc.FIXES.values():
            code = next(n["code"] for n in export["needs"]
                        if (n.get("map") or {}).get("key") == fix.key)
            if fix.reopen and ids[code]["status"] == "approved":
                print(code, call(api, "POST", f"/graph/needs/{ids[code]['id']}/decision",
                                 {"decision": "candidate", "decided_by": "maintainer",
                                  "note": "Reopened for the map QA release corrections "
                                          "(2026-12-13); re-approval is the maintainer's."})["status"])
        skipped = []
        for u in updates:
            result = call(api, "POST", "/graph/updates", u)
            skipped += [f"{u['summary']}: {s}" for s in result["skipped"]]
            print(u["summary"], result["counts"])
        print("tasks", call(api, "POST", "/library/tasks",
                            {"tasks": post_tasks, "decided_by": qc.PROPOSED_BY}))
        if skipped:
            print("SKIPPED:")
            for s in skipped:
                print(" -", s)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
