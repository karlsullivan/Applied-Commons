"""Closeout corrections of the capability-map QA release (2026-12-13).

    closeout.py EXPORT.json TASKS.json OUT/ [--post API]

The maintainer accepted graph revision 2639 subject to bounded corrective
actions. This applies the data corrections those actions call for, no new
research: rules modelled on each level's outcome, site and technology text
taken out of universal thresholds, the engine-generator route given its
capability and dependencies, and generic evidence requirements on map tasks
marked as such. Every edit names the text it replaces, which must occur
exactly once, so a record that has changed since the review is refused,
not overwritten. It runs the QA checker on the corrected export and posts
only with --post and no problems. Validate OUT/payload.json in the API
container first (../2026-12-13-qa/validate_api.py)."""
import collections
import copy
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13-qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "app"))
import apply_qa  # noqa: E402  (NEED_FIELDS, CAP_FIELDS, private_names, call)
import mapqa  # noqa: E402
from acceptance import leaves  # noqa: E402

PROPOSED_BY = "Claude Code (claude-opus-5-5), map QA release closeout 2026-12-13"
CLOSEOUT = "map QA release closeout (2026-12-13)"


def IF(condition, then):
    return {"if": {"condition": condition, "then": then}}


# ------------------------------------------------------------ map edits
# Each is (map, kind, arguments); kinds are applied by edit() below.

MAPS = [
    # COMMS: site text out of the universal thresholds; the sensor network
    # required only where the outcome needs remote readings, by any route.
    ("CM-COMMS", "need", "minimum_threshold",
     "A phone that reaches the emergency number (112 in Estonia and the EU) and receives the "
     "national public warnings (EE-ALARM in Estonia) at the property.",
     "A device that reaches the emergency number and receives the national public warnings, at "
     "the property."),
    ("CM-COMMS", "map", "geography",
     "the national ones where applied (112 and EE-ALARM in Estonia).",
     "the national ones where applied; the site profile names them."),
    ("CM-COMMS", "need", "baseline_note",
     "based on Estonian warning channels and rural users' reports. 112 and EE-ALARM are Estonian "
     "specifics: review before reuse elsewhere.",
     "based on national warning channels and rural users' reports. The emergency number and "
     "warning channels of a place come from its site profile."),
    ("CM-COMMS", "level", "minimum", "note",
     "Estonian channels; elsewhere use the national emergency number and warning system.",
     "The emergency number and warning channels are those of the place of use; the site profile "
     "names them."),
    ("CM-COMMS", "need", "baseline_threshold",
     "a network covering the house, barns and workshop",
     "a network covering the buildings and work areas in use"),
    ("CM-COMMS", "metric", "baseline", "the network covers the house, barns and workshop",
     "the network covers the buildings and work areas in use"),
    ("CM-COMMS", "need", "improved_threshold",
     "Two independent internet paths, an off-grid messaging mesh with neighbours, and a "
     "long-range sensor network across the property.",
     "Communications survive the loss of any one path: two independent internet paths, "
     "messaging with neighbours that works without public networks, and remote readings from "
     "sensors across the property where the household needs them."),
    ("CM-COMMS", "level", "improved", "outcome",
     "messaging with neighbours without networks, and sensors across the property.",
     "messaging with neighbours without public networks, and sensor readings from across the "
     "property where needed."),
    ("CM-COMMS", "level", "improved", "acceptance", "mesh reach test", "off-grid messaging reach test"),
    ("CM-COMMS", "level", "improved", "verification", "mesh reach test",
     "off-grid messaging reach test"),
    ("CM-COMMS", "unknown", "improved", "What reach the off-grid mesh needs",
     "What reach off-grid messaging needs"),
    ("CM-COMMS", "node", "CO06", {"optional": True, "note":
     "Any telemetry route that reaches the household; LoRaWAN is one. Required at the improved "
     "level only where readings from sensors elsewhere on the property must reach the "
     "household."}),
    ("CM-COMMS", "cond", "improved", "comms-sensor-network",
     "readings from sensors elsewhere on the property must reach the household"),

    # WATER: the improved outcome does not depend on who builds the system;
    # lifting is needed only where the source does not deliver by gravity.
    ("CM-WATER", "need", "improved_threshold", "with less labour, energy and cost, and built and "
     "repaired locally.", "with less labour, energy and cost; failures restored within a stated "
     "time."),
    ("CM-WATER", "node", "WA03", {"optional": True, "note":
     "Only where the source does not deliver water by gravity."}),
    *[("CM-WATER", "cond", lv, "water-lifting", "the source does not deliver water by gravity")
      for lv in mapqa.LEVELS],

    # SANITATION: authorised removal is a baseline route for manure and
    # clean organic waste, so baseline does not force nutrient recovery;
    # improved requires recovery, not on-site treatment of faeces.
    ("CM-SANITATION", "cover", "S07", "waste-streams", ["animal manure", "clean organic waste"]),
    ("CM-SANITATION", "node", "S07", {"note":
     "Licensed removal is a route for every stream, including manure and clean organic waste."}),
    ("CM-SANITATION", "drop", "improved", "san-excreta-treatment"),
    ("CM-SANITATION", "node", "S06", {"optional": True, "note":
     "One route per stream: treat, or transfer to authorised treatment; competent design, "
     "monitoring, approval."}),

    # FOOD: seed saving is the improved outcome, not sufficiency's; winter
    # cover only where stores do not cover winter needs; the improved
    # threshold states outcomes, not a list of methods.
    ("CM-FOOD", "drop", "minimum", "food-seed-commons"),
    ("CM-FOOD", "drop", "baseline", "food-seed-commons"),
    ("CM-FOOD", "node", "FD03", {"note": "Required at the improved level: seed saved or obtained "
                                         "on open terms."}),
    ("CM-FOOD", "cond", "baseline", "winter-protected-cultivation",
     "stored food does not cover winter fruit and vegetable needs"),
    ("CM-FOOD", "node", "FD10", {"note": "Baseline only where stored food does not cover winter "
                                         "fruit and vegetable needs; required at the improved "
                                         "level for fresh greens through winter."}),
    ("CM-FOOD", "need", "improved_threshold",
     "Most of the diet grown locally year-round with low external inputs: fertility returned from "
     "compost, manure, humus and urine; open-pollinated, saved or open-licensed seed; protected "
     "cultivation for winter greens.",
     "Most of the diet grown locally year-round with low external inputs: fertility returned from "
     "the household's own residues, seed saved or obtained on open terms, and fresh greens "
     "through winter under protected cultivation."),
    ("CM-FOOD", "level", "improved", "conditions",
     "fertility returned from compost, manure and treated residues; open seed;",
     "fertility returned from the household's own residues; seed saved or obtained on open "
     "terms;"),

    # GOVERNANCE: exit terms agreed at minimum stay required at baseline.
    ("CM-GOVERNANCE", "append", "baseline", "gov-succession-closure"),
    ("CM-GOVERNANCE", "node", "GOV09", {"note": "Exit terms agreed from the minimum level; "
                                                "succession and closure planned at the improved "
                                                "level."}),

    # PRESERVE: the minimum asks for a route for each selected food.
    ("CM-PRESERVE", "per", "minimum", "food-basket", "a safe route for each selected food"),

    # WORKSHOP: repeatable production needs machining only for machined parts.
    ("CM-WORKSHOP", "cond", "improved", "ws-machining",
     "the parts need turned, milled or ground features"),
    ("CM-WORKSHOP", "node", "W09", {"optional": True}),

    # SOIL: the condition is the assessment's finding, not the practice.
    ("CM-SOIL", "rename-if", "amendments are applied", "the soil assessment calls for amendments"),

    # Criteria that apply only in some situations say so (found by the
    # independent acceptance cases): a safe unchlorinated supply is not
    # failed on chlorine, nor a household without a freezer on freezing.
    ("CM-WATER", "valuecond", "thermotolerant coliforms at the point of delivery (unchlorinated)",
     "the supply is not chlorinated"),
    ("CM-WATER", "valuecond", "free residual chlorine at the point of delivery (chlorinated)",
     "the supply is chlorinated"),
    ("CM-WATER", "valuecond", "treatment capacity where treatment is needed",
     "the source test finds a hazard that source protection does not control"),
    ("CM-PRESERVE", "valuecond", "refrigerated food temperature", "chilled storage is used"),
    ("CM-PRESERVE", "valuecond", "frozen food temperature", "frozen storage is used"),
    ("CM-PRESERVE", "valuecond", "low-acid foods canned only by tested pressure-canning procedures",
     "low-acid foods are canned"),
    ("CM-SANITATION", "valuecond", "treatment performance for faeces and sludge",
     "faeces or sludge are treated on site"),
]


# --------------------------------------------- electrical generation routes

ENGINE = {
    "code": "elec-engine-generation", "name": "Engine-generator power",
    "description": "Electricity from a petrol, diesel or gas engine driving a generator: a portable "
                   "set feeding selected loads through its own outlets, or a fixed standby set "
                   "connected to the premises wiring through a transfer switch that prevents "
                   "backfeed into the grid.",
    "purpose": "Dispatchable supply where there is no grid, or backup through an outage.",
    "external_dependencies": ["fuel supply (petrol, diesel or gas)",
                              "engine generators are industrial products"],
    "failure_modes": ["carbon monoxide poisoning when run in or near an enclosed space",
                      "backfeed into the grid or premises wiring without a transfer switch",
                      "fuel storage fire", "fuel degraded or used up in a long outage"],
    "safety_critical": True, "confidence": "unknown",
    "routes": [{"name": "Portable generator for selected loads", "access": "purchase"},
               {"name": "Fixed standby generator with transfer switch", "access": "purchase",
                "note": "Connected by a qualified electrician where the law of the place of use "
                        "requires it."},
               {"name": "Hired generator", "access": "hire"}],
}

#: elec-local-generation's routes, one per generation capability.
GENERATION_ROUTES = [
    {"name": "Solar PV", "access": "purchase", "note": "elec-solar-pv-generation"},
    {"name": "Engine generator", "access": "purchase", "note": "elec-engine-generation"},
    {"name": "Small wind where the wind resource exists", "access": "purchase",
     "note": "elec-small-wind-generation"},
    {"name": "Micro-hydro where a water resource exists", "access": "purchase",
     "note": "elec-micro-hydro-generation"},
    {"name": "Biomass gasification", "access": "purchase", "note": "elec-biomass-power"},
]
LOCAL_GENERATION_DESCRIPTION = (
    "On-site generation sized against measured demand and compared with purchased grid service: "
    "solar PV, an engine generator, small wind, micro-hydro or biomass gasification, each its own "
    "capability (any one of the generation group). Not mandatory with a grid supply.")

#: New edges, and the conditions set on existing ones (kept otherwise).
DEPENDENCIES = [
    {"capability": "elec-local-generation", "requires": "elec-engine-generation",
     "kind": "requires", "any_group": "generation", "note": "one generation route",
     "state": "INFERRED"},
    {"capability": "elec-battery-storage", "requires": "elec-engine-generation",
     "kind": "requires", "condition": "permitted generator route",
     "note": "CM-ELECTRIC E04: the permitted generator route", "state": "INFERRED"},
]
DEP_CONDITIONS = {("elec-battery-storage", "elec-local-generation"): "battery and inverter route",
                  ("elec-battery-storage", "elec-supply-access"): "battery and inverter route"}
DEP_FIELDS = ("capability", "requires", "kind", "note", "state", "source", "locator",
              "any_group", "condition", "phase")


# ------------------------------------------------------------------ apply

def _once(text: str, old: str, new: str, where: str, problems: list[str]) -> str:
    if (text or "").count(old) != 1:
        problems.append(f"{where}: text to replace not found once: {old[:60]!r}")
        return text
    return text.replace(old, new)


def _top(expr, where, problems):
    if not (isinstance(expr, dict) and "all" in expr):
        problems.append(f"{where}: the rule is not a top-level ALL")
        return None
    return expr["all"]


def edit(need: dict, e: tuple, problems: list[str]) -> None:
    key, kind, *a = e
    m = need["map"]
    codes = {n["key"]: n["capability"] for n in m["nodes"]}
    rules = {r["level"]: r for r in m.get("rules") or []}
    where = f"{key} {kind} {a[0]}"
    if kind == "need":
        need[a[0]] = _once(need.get(a[0]) or "", a[1], a[2], where, problems)
    elif kind == "map":
        m[a[0]] = _once(m.get(a[0]) or "", a[1], a[2], where, problems)
    elif kind == "level":
        t = m["thresholds"][a[0]]
        t[a[1]] = _once(t.get(a[1]) or "", a[2], a[3], where, problems)
    elif kind == "metric":
        hit = [v for f in ("capacity", "criteria", "reliability")
               for v in m["thresholds"][a[0]].get(f) or [] if v["metric"] == a[1]]
        if len(hit) != 1:
            problems.append(f"{where}: metric not found once")
        for v in hit:
            v["metric"] = a[2]
    elif kind == "valuecond":
        hit = [v for t in m["thresholds"].values() for f in ("capacity", "criteria", "reliability")
               for v in t.get(f) or [] if v["metric"] == a[0]]
        if not hit or any(v.get("condition") for v in hit):
            problems.append(f"{where}: metric not found, or already conditional")
        for v in hit:
            v["condition"] = a[1]
    elif kind == "unknown":
        hit = [u for u in m["thresholds"][a[0]].get("unknowns") or [] if u["question"] == a[1]]
        if len(hit) != 1:
            problems.append(f"{where}: unknown not found once")
        for u in hit:
            u["question"] = a[2]
    elif kind == "node":
        node = next((n for n in m["nodes"] if n["key"] == a[0]), None)
        if node is None:
            problems.append(f"{where}: no such node")
        else:
            node.update(a[1])
    elif kind == "cover":
        node = next((n for n in m["nodes"] if n["key"] == a[0]), None)
        if node is None or a[1] not in (m.get("sets") or {}):
            problems.append(f"{where}: no such node or set")
        else:
            have = (node.setdefault("covers", {})).setdefault(a[1], [])
            have += [x for x in a[2] if x not in have]
    elif kind in ("drop", "cond", "append", "per"):
        r = rules.get(a[0])
        parts = _top(r["expr"], where, problems) if r else None
        if parts is None:
            if r is None:
                problems.append(f"{where}: no rule")
            return
        names = [codes.get(p, p) if isinstance(p, str) else None for p in parts]
        if kind == "append":
            if a[1] in names:
                problems.append(f"{where}: {a[1]} already required")
            parts.append(a[1])
        elif kind == "per":
            anys = [i for i, p in enumerate(parts) if isinstance(p, dict) and "any" in p]
            if len(anys) != 1:
                problems.append(f"{where}: not one top-level ANY")
                return
            parts[anys[0]] = {"per": {"set": a[1], "each": parts[anys[0]]}}
            r["label"] = a[2]
        elif a[1] not in names:
            problems.append(f"{where}: {a[1]} is not a top-level requirement")
        else:
            i = names.index(a[1])
            if kind == "drop":
                del parts[i]
            else:
                parts[i] = IF(a[2], parts[i])
    elif kind == "rename-if":
        hits = 0

        def walk(x):
            nonlocal hits
            if isinstance(x, dict):
                (op, val), = x.items()
                if op == "if" and val["condition"] == a[0]:
                    val["condition"] = a[1]
                    hits += 1
                for v in (val if op in ("all", "any") else [val.get("then") or val.get("each")]):
                    walk(v)
        for r in rules.values():
            walk(r["expr"])
        if not hits:
            problems.append(f"{where}: condition not found")
    else:
        problems.append(f"{where}: unknown edit")


def corrected(export: dict, tasks: list[dict]) -> tuple[dict, list, list, list[str]]:
    g = copy.deepcopy(export)
    problems: list[str] = []
    cats = {c["id"]: c["name"] for c in g["categories"]}
    needs = {(n.get("map") or {}).get("key"): n for n in g["needs"] if n.get("map")}
    touched: list[str] = []
    for e in MAPS:
        need = needs.get(e[0])
        if need is None:
            problems.append(f"{e[0]}: no such map")
            continue
        if need["status"] != "candidate":
            problems.append(f"{e[0]}: {need['status']}; only candidate maps are corrected here")
            continue
        edit(need, e, problems)
        if e[0] not in touched:
            touched.append(e[0])
    updates = []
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
                        "summary": f"{CLOSEOUT}: {key} rules and thresholds ({need['code']})",
                        "needs": [row]})
    # Electrical generation: the engine-generator route gets its capability.
    caps = {c["code"]: c for c in g["capabilities"]}
    if ENGINE["code"] in caps:
        problems.append(f"{ENGINE['code']} already exists")
    g["capabilities"].append({**ENGINE, "status": "candidate", "bootstrap": None})
    local = caps["elec-local-generation"]
    if local["status"] != "candidate":
        problems.append("elec-local-generation is not a candidate")
    rec = {k: local.get(k) for k in apply_qa.CAP_FIELDS}
    rec["bootstrap_level"] = local.get("bootstrap") or None
    rec["routes"] = GENERATION_ROUTES
    rec["description"] = LOCAL_GENERATION_DESCRIPTION
    local.update(routes=GENERATION_ROUTES, description=LOCAL_GENERATION_DESCRIPTION)
    deps = []
    for d in DEPENDENCIES:
        if any(x["capability"] == d["capability"] and x["requires"] == d["requires"]
               for x in g["dependencies"]):
            problems.append(f"{d['capability']} -> {d['requires']} already exists")
        full = {k: d.get(k, "" if k not in ("source",) else None) for k in DEP_FIELDS}
        g["dependencies"].append(full)
        deps.append(full)
    for (cap, req), cond in DEP_CONDITIONS.items():
        hit = [x for x in g["dependencies"] if x["capability"] == cap and x["requires"] == req]
        if len(hit) != 1 or hit[0]["condition"]:
            problems.append(f"{cap} -> {req}: not one unconditional edge")
            continue
        hit[0]["condition"] = cond
        deps.append({k: hit[0].get(k) for k in DEP_FIELDS})
    updates.append({"origin": "maintainer", "proposed_by": PROPOSED_BY,
                    "summary": f"{CLOSEOUT}: engine-generator route reconciled with the "
                               "generation and backup dependencies",
                    "capabilities": [ENGINE, rec], "dependencies": deps})
    # Map tasks whose evidence requirements are the release's generic text.
    text = collections.Counter(((t.get("detail") or {}).get("evidence") or "").strip()
                               for t in tasks if t.get("kind") == "capability-gap")
    post = []
    for t in tasks:
        d = t.get("detail") or {}
        ev = (d.get("evidence") or "").strip()
        if (t.get("kind") == "capability-gap" and t.get("status", "open") == "open" and ev
                and text[ev] > 1 and not d.get("evidence_generic")):
            post.append({"key": t["key"], "kind": t["kind"], "subject": t.get("subject") or "",
                         "title": t["title"], "priority": t.get("priority") or 3,
                         "detail": {**d, "evidence_generic": True}})
    return g, updates, post, problems


def main(argv):
    export = json.loads(Path(argv[1]).read_text())
    tasks = json.loads(Path(argv[2]).read_text())
    tasks = tasks if isinstance(tasks, list) else tasks.get("tasks", [])
    out = Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    g, updates, post, problems = corrected(export, tasks)
    after = [t for t in tasks if t["key"] not in {x["key"] for x in post}] + [
        {**t, "status": "open"} for t in post]
    before = mapqa.run(export, tasks)
    res = mapqa.run(g, after)
    (out / "updates.json").write_text(json.dumps(updates, indent=1, ensure_ascii=False))
    (out / "tasks.json").write_text(json.dumps(post, indent=1, ensure_ascii=False))
    (out / "payload.json").write_text(json.dumps(
        {"updates": updates, "tasks": post, "decided_by": PROPOSED_BY}, ensure_ascii=False))
    (out / "corrected-export.json").write_text(json.dumps(g, ensure_ascii=False))
    (out / "findings.json").write_text(json.dumps(res["findings"], indent=1, ensure_ascii=False))
    (out / "consolidation.json").write_text(json.dumps(res["consolidation"], indent=1,
                                                       ensure_ascii=False))
    print(json.dumps({"updates": len(updates), "tasks_flagged_generic": len(post),
                      "before": before["summary"]["by_check"],
                      "after": res["summary"]["by_check"]}, indent=1))
    if apply_qa.private_names(json.dumps([updates, post], ensure_ascii=False)):
        problems.append("a private place name is in the payload (country level only)")
    problems += [f"{f['check']}: {f['record']}: {f['observed']}" for f in res["findings"]
                 if f["severity"] == "error"]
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
        print("tasks", apply_qa.call(api, "POST", "/library/tasks",
                                     {"tasks": post, "decided_by": PROPOSED_BY}))
        if skipped:
            print("SKIPPED:")
            for s in skipped:
                print(" -", s)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
