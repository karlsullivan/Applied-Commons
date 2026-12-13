"""Build, validate and post the capability maps (handovers 2026-12-13).

    python3 build_maps.py GRAPH_EXPORT.json LIBRARY_EXPORT.json OUT_DIR [--post API]
        [--approve-amended NAME]

GRAPH_EXPORT is /graph/export?candidates=true and LIBRARY_EXPORT is
/library/export, both taken just before. Validation runs first; nothing is
posted if it finds a problem. --post reopens the approved needs the
handover amends, posts the updates and the research tasks, and stops if
the API skips anything. --approve-amended re-approves those needs, as the
maintainer named."""
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maps_common as mc  # noqa: E402
import maps_wave1  # noqa: E402,F401
import maps_amend  # noqa: E402,F401
import maps_wave2  # noqa: E402,F401
import maps_tasks  # noqa: E402

CODE = re.compile(r"^[a-z0-9][a-z0-9-]{1,79}$")
TASK_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9:._-]{2,200}$")
FIRST_WAVE_MAPS = {"CM-WORKSHOP", "CM-ELECTRIC", "CM-THERMAL", "CM-PRESERVE", "CM-TIMBER",
                   "CM-SANITATION", "CM-FOOD", "CM-WATER", "CM-COMMS"}
LIMITS = {"name": 200, "desired_state": 1000, "threshold": 1000, "baseline_note": 1000,
          "primary": 400, "boundary": 1500, "users": 600, "geography": 800,
          "safety_boundary": 1500, "value": 1000, "list_item": 600, "cap_item": 300,
          "description": 2000, "route_note": 600, "acceptance": 1000, "tnote": 600,
          "dep_note": 1000, "cond": 300, "node_note": 600}


class Problems(list):
    def check(self, ok, message):
        if not ok:
            self.append(message)


def requires_cycle(edges):
    graph = {}
    for a, b in edges:
        graph.setdefault(a, []).append(b)
    state, path = {}, []

    def visit(n):
        state[n] = 1
        path.append(n)
        for m in graph.get(n, []):
            if state.get(m) == 1:
                return path[path.index(m):] + [m]
            if m not in state:
                found = visit(m)
                if found:
                    return found
        path.pop()
        state[n] = 2
        return None
    for n in sorted(graph):
        if n not in state:
            found = visit(n)
            if found:
                return found
    return None


def build(graph, library):
    p = Problems()
    caps = {c["code"]: c for c in graph["capabilities"]}
    needs = {n["code"]: n for n in graph["needs"]}
    categories = {c["name"].lower(): c["name"] for c in graph["categories"]}
    source_keys = {s["key"] for s in graph["sources"]} | {s["key"] for s in mc.SOURCES}
    library_ids = {r["id"] for rs in library["records"].values() for r in rs}
    library_tasks = {t["key"]: t for t in library["tasks"]}

    # Node keys are global across the maps, so cross-map edges can name them.
    node_code, node_map = {}, {}
    for m in mc.MAPS:
        for n in m.nodes:
            p.check(n["key"] not in node_code, f"node key {n['key']} used twice")
            node_code[n["key"]] = n["code"]
            node_map[n["key"]] = m.key
        p.check(len({n["code"] for n in m.nodes}) == len(m.nodes),
                f"{m.key}: one capability under two node keys")
        p.check(len(m.nodes) <= 20, f"{m.key}: more than 20 nodes")

    # Capabilities: new ones must not exist; revisions only of candidates.
    out_caps, specs = {}, {}
    for m in mc.MAPS:
        for n in m.nodes:
            if n["spec"] is not None:
                p.check(n["code"] not in specs, f"{n['code']} specified twice")
                specs[n["code"]] = n["spec"]
    for m in mc.MAPS:
        for n in m.nodes:
            p.check(n["code"] in caps or n["code"] in specs,
                    f"{m.key} {n['key']}: no capability {n['code']}")
            p.check(n["code"] not in caps or caps[n["code"]]["status"] != "rejected",
                    f"{m.key} {n['key']}: {n['code']} is rejected")
    for code, spec in specs.items():
        p.check(bool(CODE.match(code)), f"bad code {code}")
        if spec["new"]:
            # A re-run finds its own earlier post: a candidate of the same name.
            old = caps.get(code)
            p.check(old is None or (old["status"] == "candidate" and old["name"] == spec["name"]),
                    f"{code} is new but already exists: reuse it")
            rec = {"code": code, "name": spec["name"], "description": spec["description"],
                   "purpose": spec["purpose"], "routes": spec["routes"],
                   "failure_modes": spec["failure_modes"], "uncertainties": spec["uncertainties"],
                   "safety_critical": spec["safety_critical"], "confidence": "unknown"}
        else:
            old = caps.get(code)
            if old is None:
                p.append(f"{code}: revision of a capability that does not exist")
                continue
            p.check(old["status"] == "candidate", f"{code}: {old['status']}, cannot be revised")
            rec = {k: old[k] for k in ("code", "name", "description", "purpose", "requires",
                                       "produces", "external_dependencies",
                                       "self_reproduction_fraction", "resilience",
                                       "failure_modes", "confidence", "uncertainties",
                                       "safety_critical")}
            rec["routes"] = old.get("routes") or []
            rec["bootstrap_level"] = old.get("bootstrap") or None
            for k, v in spec.items():
                if k == "new":
                    continue
                if k in ("failure_modes", "uncertainties"):
                    rec[k] = list(dict.fromkeys([*(old.get(k) or []), *v]))
                else:
                    rec[k] = v
        p.check(len(rec["name"]) <= LIMITS["name"], f"{code}: name too long")
        p.check(len(rec.get("description") or "") <= LIMITS["description"],
                f"{code}: description too long")
        for item in [*(rec.get("failure_modes") or []), *(rec.get("uncertainties") or [])]:
            p.check(len(item) <= LIMITS["cap_item"], f"{code}: list item over 300: {item[:40]}")
        p.check(len(rec.get("routes") or []) <= 12, f"{code}: more than 12 routes")
        for r in rec.get("routes") or []:
            p.check(3 <= len(r["name"]) <= 200, f"{code}: route name length")
            p.check(len(r.get("note", "")) <= LIMITS["route_note"], f"{code}: route note")
            if r.get("pack"):
                p.check(r["pack"] in mc.PACKS, f"{code}: unknown pack {r['pack']}")
            if r.get("implementation"):
                impls = {i["code"] for i in graph["implementations"]}
                p.check(r["implementation"] in impls,
                        f"{code}: no implementation {r['implementation']}")
        out_caps[code] = rec
    known = {c for c, v in caps.items() if v["status"] != "rejected"} | set(out_caps)

    def resolve(token, m):
        code = node_code.get(token, token)
        p.check(code in known, f"{m.key}: unknown reference {token}")
        return code

    links, deps, need_rows, map_deps = [], [], [], {}
    for m in mc.MAPS:
        for n in m.nodes:
            links.append({"capability": n["code"], "need": m.need,
                          "relevance": "supporting" if n["optional"] else "required",
                          "note": f"{m.key} {n['key']}" + (f": {n['note']}" if n["note"] else ""),
                          "state": "INFERRED"})
            p.check(len(n["note"]) <= LIMITS["node_note"], f"{n['key']}: note too long")
        for extra in m.links:
            p.check(extra["code"] in known, f"{m.key}: link to unknown {extra['code']}")
            links.append({"capability": extra["code"], "need": m.need,
                          "relevance": extra["relevance"], "note": f"{m.key}: {extra['note']}"
                          if extra["note"] else m.key, "state": "INFERRED"})
        for d in m.deps:
            a, b = resolve(d["a"], m), resolve(d["b"], m)
            p.check(a != b, f"{m.key}: {d['a']} depends on itself")
            p.check(len(d["cond"]) <= LIMITS["cond"], f"{m.key}: condition too long")
            p.check(len(d["note"]) <= LIMITS["dep_note"], f"{m.key}: dep note too long")
            row = {"capability": a, "requires": b, "kind": d["kind"],
                   "any_group": d["group"], "condition": d["cond"],
                   "note": d["note"] or f"{m.key} {d['a']} -> {d['b']}", "state": "INFERRED"}
            deps.append(row)
            map_deps.setdefault(m.key, []).append(row)
        p.check(m.category.lower() in categories, f"{m.key}: no category {m.category}")
        f = m.fields
        for name in f.get("also_serves", []):
            p.check(name.lower() in categories, f"{m.key}: no category {name}")
        for key in f.get("sources", []):
            p.check(key in source_keys, f"{m.key}: no source {key}")
        for rid in f.get("library", []):
            p.check(rid in library_ids, f"{m.key}: no library record {rid}")
        for k in ("primary", "boundary", "users", "geography", "safety_boundary", "value"):
            p.check(len(f.get(k, "")) <= LIMITS[k], f"{m.key}: {k} too long")
        for k in ("assumptions", "metrics", "bootstrap", "external_dependencies", "bottlenecks",
                  "candidate_packs", "validation_plan"):
            items = f.get(k, [])
            p.check(len(items) <= 20, f"{m.key}: {k} has more than 20 items")
            for item in items:
                p.check(len(item) <= LIMITS["list_item"], f"{m.key}: {k} item too long")
        thresholds, texts = {}, {}
        for level, (cond, acc, basis, srcs, note) in m.levels.items():
            p.check(len(cond) <= LIMITS["threshold"], f"{m.key} {level}: condition too long")
            p.check(len(acc) <= LIMITS["acceptance"], f"{m.key} {level}: acceptance too long")
            p.check(len(note) <= LIMITS["tnote"], f"{m.key} {level}: note too long")
            for s in srcs:
                p.check(s in source_keys, f"{m.key} {level}: no source {s}")
            p.check(basis != mc.EXTERNAL or srcs, f"{m.key} {level}: external with no source")
            thresholds[level] = {"acceptance": acc, "basis": basis, "sources": srcs,
                                 "note": note}
            texts[level] = cond
        keys = {n["key"] for n in m.nodes}
        rules = []
        for r in m.rules:
            def leaves(e):
                if isinstance(e, str):
                    return [e]
                return [x for v in e.values() for i in v for x in leaves(i)]
            for leaf in leaves(r["expr"]):
                p.check(leaf in keys or leaf in known, f"{m.key} rule {r['level']}: {leaf}")
            rules.append(r)
        p.check(len(rules) <= 8, f"{m.key}: more than 8 rules")
        mp = {"key": m.key, "family": m.family, **f, "thresholds": thresholds,
              "nodes": [{"key": n["key"], "capability": n["code"], "optional": n["optional"],
                         "note": n["note"]} for n in m.nodes],
              "rules": rules}
        old = needs.get(m.need)
        if old is not None and old["status"] == "approved":
            p.check(m.reopen, f"{m.key}: {m.need} is approved; mark it reopen")
        p.check(len(m.name) <= LIMITS["name"], f"{m.key}: name too long")
        p.check(len(m.desired) <= LIMITS["desired_state"], f"{m.key}: desired state too long")
        p.check(len(m.baseline_note) <= LIMITS["baseline_note"], f"{m.key}: note too long")
        need_rows.append({
            "code": m.need, "category": categories.get(m.category.lower(), m.category),
            "name": m.name, "desired_state": m.desired,
            "minimum_threshold": texts.get("minimum", ""),
            "baseline_threshold": texts.get("baseline", ""),
            "improved_threshold": texts.get("improved", ""),
            "improvements": m.improvements or (old or {}).get("improvements") or [],
            "baseline_status": (old or {}).get("baseline_status") or "unknown",
            "baseline_note": m.baseline_note, "map": mp})

    # Final hard-dependency graph: existing active edges, replaced by ours.
    final = {(d["capability"], d["requires"]): d["kind"] for d in graph["dependencies"]}
    final.update({(d["capability"], d["requires"]): d["kind"] for d in deps})
    loop = requires_cycle([e for e, k in final.items() if k == "requires"])
    p.check(loop is None, f"cycle of hard dependencies: {loop}")
    seen = set()
    for d in deps:
        pair = (d["capability"], d["requires"])
        p.check(pair not in seen, f"dependency {pair} declared twice")
        seen.add(pair)
    groups = {}
    for d in deps:
        if d["any_group"]:
            groups.setdefault((d["capability"], d["any_group"]), []).append(d["requires"])
    for (cap, g), members in groups.items():
        p.check(len(members) >= 2, f"{cap}: ANY group {g} has one member")

    # Tasks.
    tasks, task_keys = [], {t["key"] for t in mc.TASKS}
    for t in mc.TASKS:
        m = next((x for x in mc.MAPS if x.key == t["map"]), None)
        p.check(m is not None, f"{t['key']}: no map {t['map']}")
        p.check(bool(TASK_KEY.match(t["key"])), f"{t['key']}: bad key")
        codes = []
        for k in t["nodes"]:
            p.check(k in node_code, f"{t['key']}: unknown node {k}")
            codes.append(node_code.get(k, k))
        detail = dict(t["detail"])
        detail["node"] = ", ".join(t["nodes"])
        detail["capabilities"] = codes
        stage = detail.pop("stage")
        if t["map"] in FIRST_WAVE_MAPS:
            detail["stage"] = f"first wave, execution order {stage}"
        else:
            detail["stage"] = (f"second wave, stage {stage}: activate when "
                               f"{maps_tasks.STAGES[stage].lower()}")
        if not detail["active"]:
            detail["held"] = ("waiting for " + ", ".join(detail["depends_on"])
                              if detail["depends_on"] else "held until its stage opens")
        for d in detail["depends_on"]:
            p.check(d in task_keys or d in library_tasks, f"{t['key']}: depends on unknown {d}")
        for r in detail["reuses"]:
            p.check(r in library_tasks, f"{t['key']}: reuses unknown task {r}")
        for s in detail["sources"]:
            p.check(s in source_keys, f"{t['key']}: unknown source {s}")
        for f in ("map", "question", "decision", "boundaries", "deliverable", "stop_condition",
                  "next_action", "reviewer"):
            p.check(bool(detail.get(f)), f"{t['key']}: missing {f}")
        p.check(len(t["title"]) <= 500, f"{t['key']}: title too long")
        tasks.append({"key": t["key"], "kind": t["kind"], "subject": codes[0] if codes else "",
                      "title": t["title"], "priority": t["priority"], "detail": detail})
    loop = requires_cycle([(t["key"], d) for t in tasks for d in t["detail"]["depends_on"]])
    p.check(loop is None, f"tasks wait on each other: {loop}")

    sources = [{**s, "license_original": "unknown", "license_verified": False}
               for s in mc.SOURCES if s["key"] not in {x["key"] for x in graph["sources"]}]
    payload = json.dumps([out_caps, need_rows, links, deps, tasks, sources],
                         ensure_ascii=False).lower()
    words = re.findall(r"\w+", payload)
    for term in {*words, *(f"{a} {b}" for a, b in zip(words, words[1:]))}:
        p.check(hashlib.sha256(term.encode()).hexdigest() not in mc.FORBIDDEN_SHA256,
                "a private place name is in the data (country level only)")

    reopen = [m.need for m in mc.MAPS if m.reopen]
    caps_list = list(out_caps.values())
    updates = [{"origin": "maintainer", "proposed_by": mc.PROPOSED_BY,
                "summary": "Capability maps: sources and capabilities (new and revised)",
                "sources": sources if i == 0 else [], "capabilities": caps_list[i:i + 150]}
               for i in range(0, len(caps_list), 150)]
    for m, row in zip(mc.MAPS, need_rows):
        mine_links = [l for l in links if l["need"] == m.need]
        mine_deps = map_deps.get(m.key, [])
        p.check(len(mine_links) <= 500 and len(mine_deps) <= 500, f"{m.key}: update too big")
        updates.append({"origin": "maintainer", "proposed_by": mc.PROPOSED_BY,
                        "summary": f"Capability map {m.key} ({m.need})",
                        "needs": [row], "links": mine_links, "dependencies": mine_deps})
    stats = {"maps": len(mc.MAPS), "nodes": len(node_code),
             "new_capabilities": sum(1 for s in specs.values() if s["new"]),
             "revised_capabilities": sum(1 for s in specs.values() if not s["new"]),
             "links": len(links), "dependencies": len(deps),
             "requires": sum(1 for d in deps if d["kind"] == "requires"),
             "feedback": sum(1 for d in deps if d["kind"] == "feedback"),
             "any_groups": len(groups), "conditional": sum(1 for d in deps if d["condition"]),
             "tasks": len(tasks), "tasks_active": sum(1 for t in tasks if t["detail"]["active"]),
             "field_work": sum(1 for t in tasks if t["kind"] == "field-work"),
             "new_sources": len(sources), "reopen": reopen}
    return p, updates, tasks, stats


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b"null")


MOVE_CANNING = (
    "UPDATE implementations SET capability_id = (SELECT id FROM capabilities WHERE code = "
    "'store-thermal-preservation'), revision = nextval('graph_revision'), updated_at = NOW() "
    "WHERE code = 'can-usda-tested-canning' AND status = 'candidate' AND capability_id = "
    "(SELECT id FROM capabilities WHERE code = 'store-fermentation-canning') RETURNING code;")


def main(argv):
    graph = json.loads(Path(argv[1]).read_text())
    library = json.loads(Path(argv[2]).read_text())
    out = Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    problems, updates, tasks, stats = build(graph, library)
    (out / "updates.json").write_text(json.dumps(updates, indent=1, ensure_ascii=False))
    (out / "tasks.json").write_text(json.dumps(tasks, indent=1, ensure_ascii=False))
    (out / "move-canning.sql").write_text(MOVE_CANNING + "\n")
    print(json.dumps(stats))
    if problems:
        print("PROBLEMS:")
        for x in problems:
            print(" -", x)
        return 1
    if "--post" in argv:
        api = argv[argv.index("--post") + 1].rstrip("/")
        ids = {n["code"]: n for n in call(api, "GET", "/graph/needs")}
        for code in stats["reopen"]:
            if ids[code]["status"] == "approved":
                call(api, "POST", f"/graph/needs/{ids[code]['id']}/decision",
                     {"decision": "candidate", "decided_by": "maintainer",
                      "note": "Reopened to add its capability map (handover 2026-12-13)."})
        skipped = []
        for u in updates:
            result = call(api, "POST", "/graph/updates", u)
            skipped += [f"{u['summary']}: {s}" for s in result["skipped"]]
            print(u["summary"], result["counts"])
        result = call(api, "POST", "/library/tasks",
                      {"tasks": tasks, "decided_by": mc.PROPOSED_BY})
        print("tasks", result)
        if skipped:
            print("SKIPPED:")
            for s in skipped:
                print(" -", s)
            return 2
    if "--approve-amended" in argv:
        api = argv[argv.index("--post") + 1].rstrip("/") if "--post" in argv else argv[
            argv.index("--api") + 1].rstrip("/")
        name = argv[argv.index("--approve-amended") + 1]
        ids = {n["code"]: n for n in call(api, "GET", "/graph/needs")}
        for code in stats["reopen"]:
            print(code, call(api, "POST", f"/graph/needs/{ids[code]['id']}/decision",
                             {"decision": "approved", "decided_by": name,
                              "note": "Approved with its capability map amendments "
                                      "(handover 2026-12-13)."}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
