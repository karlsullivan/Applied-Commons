"""Section 4 structural corrections of the controlling instruction
(2026-12-15), approved by the maintainer 2026-12-15 with two names
("Amend soil composition"; tools named the same way).

Retired records are rejected with a "Superseded" note saying where their
content went; their dependency edges are rejected and, for the shared-asset
merge, re-pointed. Changed capabilities stay candidates for a new graph
review. Each changed map is reopened, updated and approved again.

    p1_structure.py API OUT/ EDGES.json [--apply]
    p1_structure.py --rollback OUT/ API"""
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
call = cc.call

DAY = "2026-12-15"
BY = "maintainer (section 4 batch approved 2026-12-15; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), section 4 corrections 2026-12-15"
WHY = "controlling instruction 2026-12-15, section 4"

# Capabilities rewritten in place (code kept).
EDIT = {
    "food-seed-commons": {
        "name": "Produce and save seed",
        "description": ("Seed of the varieties the crop plan needs grown, selected, cleaned, dried, "
                        "germination-tested and stored, from open-pollinated varieties that anyone "
                        "may save, grow and improve. Buying or exchanging seed is supply, not this "
                        "function."),
        "purpose": "Planting stock that is local, adapted and free of restrictions.",
        "routes-": ["Bought seed", "Seed exchanged between growers"],
        "external+": ["Seed bought from seed companies or exchanged with other growers, where it is "
                      "not saved."],
    },
    "food-farm-tools-self-build": {
        "name": "Make and adapt farm tools and implements",
        "description": ("Hand tools and implements built or adapted in a farm workshop to open designs "
                        "(L'Atelier Paysan) and fitted to the farm's soils, crops and people. Buying "
                        "and sharing are supply; repair is mnt-fault-response."),
        "routes-": ["Bought new or used", "Shared through a cooperative or machinery ring",
                    "Repaired and reconditioned"],
        "external+": ["Tools and implements bought new or used, or shared through a cooperative or "
                      "machinery ring."],
    },
    "soil-amendments": {
        "name": "Amend soil composition",
        "description": ("Soil composition changed to the soil test with amendments of known source and "
                        "safety: compost, clean organic residues, approved manure, lime and mineral "
                        "amendments."),
        "routes-": ["Purchased tested compost"],
        "routes+": [{"name": "Compost made on site"}],
        "external+": ["Tested compost, lime or manure bought in where not produced."],
    },
    "shr-asset-inventory": {
        "name": "Manage shared assets",
        "description": ("Each shared item registered with its owner, keeper, location, condition and "
                        "limits on use, kept where users can see it; ownership, insurance and "
                        "liability settled; items checked for condition out and back in, carried "
                        "safely, with damage and incidents reported."),
        "routes+": [{"name": "Condition check and custody log"}, {"name": "Staffed handover"},
                    {"name": "Individually owned loan"}, {"name": "Cooperative pool"},
                    {"name": "Donated asset"}, {"name": "Hired fleet"}],
    },
    "water-treatment-selection": {
        "name": "Remove chemical contaminants from water",
        "description": ("Chemical contaminants found by source tests (arsenic, fluoride, nitrate, iron, "
                        "manganese and others) removed by adsorption, ion exchange, oxidation and "
                        "filtration or reverse osmosis, chosen from the test results and shown to "
                        "work by retesting. Clarification and pathogen removal are water-filtration "
                        "and water-disinfection."),
        "purpose": "Water free of the chemical contaminants the source carries.",
        "routes-": ["Validated filtration", "Disinfection"],
    },
    "water-filtration": {"name": "Reduce turbidity and remove pathogens physically"},
    "ws-casting-forging": {"name": "Form metal parts by casting and hot working"},
    # "Join metal components" would overlap ws-hand-tools-fastening (bolting, riveting).
    "ws-metal-fabrication-welding": {"name": "Join metal parts permanently"},
}

# Retired: rejected, with where the content went.
RETIRE = {
    "clo-fabric-supply": "supply: CM-CLOTHING external dependencies",
    "clo-needs-assessment": "requirements analysis: CM-CLOTHING assumptions",
    "clo-protective-clothing": "a safety requirement: CM-CLOTHING safety boundary (certified PPE is bought, never made)",
    "elec-load-assessment": "requirements analysis: CM-ELECTRIC assumptions",
    "mob-trip-load-needs": "requirements analysis: CM-MOBILITY assumptions",
    "shr-checkout-return": "shr-asset-inventory (Manage shared assets)",
    "shr-ownership-custody": "shr-asset-inventory (Manage shared assets)",
    "mob-equipment-maintenance": "mnt-fault-response (CM-MOBILITY MOB07)",
    "elec-service-maintenance": "mnt-fault-response (CM-ELECTRIC E08); metering technologies to elec-demand-management",
    "infra-inspection-maintenance": "mnt-defect-inspection (CM-INFRA INF09)",
    "exc-performance-review": "a review step, not a function: CM-EXCHANGE metrics",
}

NEW_EDGES = [("shr-asset-inventory", "gov-ownership-legal", "requires"),
             ("shr-asset-inventory", "shr-competence-check", "requires"),
             ("shr-availability-condition", "shr-asset-inventory", "requires")]
REPOINT_IMPLS = {"elec-emonpi2": "elec-demand-management", "elec-energy-metering": "elec-demand-management",
                 "elec-opensmartmeter": "elec-demand-management"}

# Map nodes pointed at a canonical capability.
REPOINT_NODES = {
    ("CM-MOBILITY", "mob-equipment-maintenance"): ("mnt-fault-response",
        "Transport equipment: basic checks and bicycle repair locally; brakes, steering and structure by qualified service."),
    ("CM-ELECTRIC", "elec-service-maintenance"): ("mnt-fault-response",
        "Electrical faults: inspection and restoring supply are qualified work under local rules."),
    ("CM-INFRA", "infra-inspection-maintenance"): ("mnt-defect-inspection",
        "Infrastructure walkdowns, defects graded by severity and closed against criteria; competent structural reassessment."),
}
# New conditional nodes: (map, capability, condition, levels).
ALL, TOP = ("minimum", "baseline", "improved"), ("improved",)
ADD_NODES = [
    ("CM-FOOD", "food-farm-tools-self-build", "tools or implements are made or adapted on the farm", TOP),
    ("CM-PRESERVE", "food-butchery", "the household's own animals are slaughtered", TOP),
    ("CM-PRESERVE", "food-dairy-processing", "milk animals are kept", TOP),
    ("CM-PRESERVE", "food-processing-milling-pressing", "grain or oil seed is processed locally", TOP),
    ("CM-INFRA", "farm-traction-earthmoving", "earthworks, timber or snow need machines", TOP),
    ("CM-INFRA", "mat-mineral-building-materials", "building materials are made from local earth or stone", TOP),
    ("CM-MATERIALS", "mat-ceramics", "fired clay products are made", TOP),
    ("CM-MATERIALS", "ws-polymer-recycling", "plastic is recycled into stock or products", TOP),
    ("CM-WATER", "mat-essential-chemicals", "chlorine solution is made or stored for disinfection", TOP),
    ("CM-SANITATION", "mat-essential-chemicals", "soap or disinfectant is made or diluted locally", TOP),
    ("CM-WORKSHOP", "mech-machine-power", "machines are driven by a motor or engine", TOP),
    ("CM-WORKSHOP", "mech-power-transmission", "machines are driven by a motor or engine", TOP),
    ("CM-MOBILITY", "trans-snow-travel", "snow lies through the winter", TOP),
    ("CM-MOBILITY", "trans-asset-tracking", "vehicles, machines or shared equipment need locating", TOP),
    ("CM-THERMAL", "shel-domestic-hot-water", "hot water is heated in the building", ALL),
]
CONDITIONS = {("CM-WATER", "water-treatment-selection"):
              "the source test finds a chemical contaminant that source protection does not control"}
MAP_TEXT = {
    "CM-CLOTHING": {
        "assumptions+": ["Garment needs come from a household inventory of seasonal needs, sizes, "
                         "condition and activity requirements (formerly clo-needs-assessment)."],
        "external_dependencies+": ["garments, bought new or used, and reclaimed or shared textiles"],
        "safety_boundary+": (" Protective clothing is certified PPE chosen for the hazards of the work, "
                             "fitted, and replaced as the maker advises; it is bought, never made "
                             "locally (formerly clo-protective-clothing)."),
    },
    "CM-ELECTRIC": {"assumptions+": [
        "Every electrical capability is sized from a load inventory: load classes, simultaneity, "
        "starting surges, seasonal demand and growth, from metering, appliance data and logged duty "
        "cycles (formerly elec-load-assessment)."]},
    "CM-MOBILITY": {"assumptions+": [
        "Transport is planned from the trips and loads to be served: distance, frequency, season, "
        "the user's abilities, load size and urgency (formerly mob-trip-load-needs)."]},
    "CM-EXCHANGE": {"metrics+": ["cost, delivery and fairness of pooled buying or selling against "
                                 "dealing alone (formerly exc-performance-review)"]},
}


def strip(expr, code):
    """expr without code (a bare code or an if-node naming it)."""
    if isinstance(expr, list):
        return [strip(x, code) for x in expr
                if x != code and not (isinstance(x, dict) and (x.get("if") or {}).get("then") == code)]
    if isinstance(expr, dict):
        return {k: strip(v, code) for k, v in expr.items()}
    return expr


def swap(expr, old, new):
    if isinstance(expr, list):
        return [swap(x, old, new) for x in expr]
    if isinstance(expr, dict):
        return {k: swap(v, old, new) for k, v in expr.items()}
    return new if expr == old else expr


def set_condition(expr, code, text):
    if isinstance(expr, list):
        return [set_condition(x, code, text) for x in expr]
    if isinstance(expr, dict):
        if (expr.get("if") or {}).get("then") == code:
            return {**expr, "if": {**expr["if"], "condition": text}}
        return {k: set_condition(v, code, text) for k, v in expr.items()}
    return expr


def codes_in(obj):
    out = set()
    if isinstance(obj, list):
        for x in obj:
            out |= codes_in(x)
    elif isinstance(obj, dict):
        for v in obj.values():
            out |= codes_in(v)
    elif isinstance(obj, str):
        out.add(obj)
    return out


def edit_maps(g, problems):
    maps = {n["map"]["key"]: copy.deepcopy(n["map"]) for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    changed = set()
    for key, m in maps.items():
        for code in RETIRE:
            if any(n["capability"] == code for n in m["nodes"]) and (key, code) not in REPOINT_NODES:
                m["nodes"] = [n for n in m["nodes"] if n["capability"] != code]
                for r in m["rules"]:
                    r["expr"] = strip(r["expr"], code)
                changed.add(key)
    for (key, old), (new, note) in REPOINT_NODES.items():
        m = maps[key]
        if any(n["capability"] == new for n in m["nodes"]):
            problems.append(f"{key} already has {new}")
        for n in m["nodes"]:
            if n["capability"] == old:
                n["capability"], n["note"] = new, note
        for r in m["rules"]:
            r["expr"] = swap(r["expr"], old, new)
        changed.add(key)
    for (key, code), text in CONDITIONS.items():
        for r in maps[key]["rules"]:
            r["expr"] = set_condition(r["expr"], code, text)
        changed.add(key)
    for key, code, cond, levels in ADD_NODES:
        m = maps[key]
        if any(n["capability"] == code for n in m["nodes"]):
            problems.append(f"{key} already has {code}")
            continue
        prefix = m["nodes"][0]["key"].rstrip("0123456789")
        num = max(int(n["key"][len(prefix):]) for n in m["nodes"]) + 1
        m["nodes"].append({"key": f"{prefix}{num:02d}", "capability": code, "optional": True,
                           "note": f"Placed {DAY} ({WHY}).", "covers": {}})
        found = set()
        for r in m["rules"]:
            if r["level"] in levels:
                r["expr"]["all"].append({"if": {"then": code, "condition": cond}})
                found.add(r["level"])
        if found != set(levels):
            problems.append(f"{key}: levels {sorted(found)} not {levels}")
        changed.add(key)
    for key, fields in MAP_TEXT.items():
        m = maps[key]
        for f, v in fields.items():
            name = f.rstrip("+")
            m[name] = (m.get(name) or "") + v if isinstance(v, str) else (m.get(name) or []) + v
        changed.add(key)
    for key in changed:
        m = maps[key]
        nodes = {n["capability"] for n in m["nodes"]}
        used = {c for r in m["rules"] for c in codes_in(r["expr"]) if c in nodes or c in RETIRE}
        bad = used & set(RETIRE)
        if bad:
            problems.append(f"{key}: rules still name {sorted(bad)}")
        if any(n["capability"] in RETIRE for n in m["nodes"]):
            problems.append(f"{key}: a node still names a retired record")
    return maps, sorted(changed)


def cap_edit(c, e):
    rec = cc.cap_record(c)
    for k in ("name", "description", "purpose"):
        if k in e:
            rec[k] = e[k]
    if "routes-" in e:
        rec["routes"] = [r for r in rec["routes"] if r["name"] not in e["routes-"]]
    for r in e.get("routes+", []):
        if r["name"] not in [x["name"] for x in rec["routes"]]:
            rec["routes"].append(r)
    if "external+" in e:
        rec["external_dependencies"] = (rec.get("external_dependencies") or []) + e["external+"]
    return rec


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out, edges_file = argv[1].rstrip("/"), argv[2], argv[3]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    edges = json.load(open(edges_file))
    problems = []
    for code in list(EDIT) + list(RETIRE):
        if code not in caps:
            problems.append(f"{code} not found")
    for code, route_list in ((k, e.get("routes-", [])) for k, e in EDIT.items()):
        names = [r["name"] for r in caps.get(code, {}).get("routes") or []]
        problems += [f"{code}: no route {n!r}" for n in route_list if n not in names]
    for i, target in REPOINT_IMPLS.items():
        if impls.get(i, {}).get("capability") != "elec-service-maintenance":
            problems.append(f"{i} is not under elec-service-maintenance")
    left = [i["code"] for i in g["implementations"] if i["capability"] in RETIRE and i["code"] not in REPOINT_IMPLS]
    problems += [f"implementation {x} under a retired record" for x in left]
    stale = [e for e in edges if e["from"] not in RETIRE and e["to"] not in RETIRE]
    problems += [f"edge {e} touches no retired record" for e in stale]
    maps, changed = edit_maps(g, problems)
    rows = [cap_edit(caps[k], e) for k, e in EDIT.items() if k in caps]
    deps = [{"capability": a, "requires": b, "kind": k, "note": f"{WHY}: shared-asset merge",
             "state": "INFERRED", "source": None, "locator": "", "any_group": "", "condition": "",
             "phase": ""} for a, b, k in NEW_EDGES]
    print("edit", len(rows), "| retire", len(RETIRE), "| edges rejected", len(edges), "| new edges",
          len(deps), "| maps", changed)
    for key in changed:
        m = maps[key]
        print(f"  {key}: nodes {len(m['nodes'])}; " + " | ".join(
            f"{r['level']} {len(r['expr']['all'])}" for r in m["rules"]))
    json.dump({"maps": {k: maps[k] for k in changed}, "caps": rows, "deps": deps},
              open(os.path.join(out, "plan.json"), "w"), indent=1)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    reopened = []
    for key in changed:
        n = needs[key]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
                 {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY} for the {WHY} corrections."})
            reopened.append(key)
    for k in EDIT:
        if caps[k]["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{caps[k]['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": f"Reopened {DAY}: rewritten under the {WHY}; awaiting a new graph review." + cc.previous(caps[k])})
    irecs = []
    for code, target in REPOINT_IMPLS.items():
        rec = cc.impl_record(impls[code], source_keys)
        rec["capability"] = target
        irecs.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: structural corrections",
        "capabilities": rows, "dependencies": deps, "implementations": irecs,
        "needs": [cc.need_row(needs[k], cats, maps[k]) for k in changed]})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for e in edges:
        call(api, "POST", f"/graph/dependencies/{e['id']}/decision",
             {"decision": "rejected", "decided_by": BY, "note": f"{WHY}: an end was retired"})
    for code, where in RETIRE.items():
        call(api, "POST", f"/graph/capabilities/{caps[code]['id']}/decision",
             {"decision": "rejected", "decided_by": BY,
              "note": (f"Superseded {DAY} ({WHY}): {where}." + cc.previous(caps[code]))[:2000]})
    refused = []
    for key in reopened:
        n = needs[key]
        try:
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY} by the maintainer after the {WHY} corrections "
                         f"(update {r['update_id']}). Covers the capability architecture and acceptance "
                         "framework only, not its capabilities, technologies or designs." + cc.previous(n))[:2000]})
        except Exception as exc:  # noqa: BLE001
            refused.append((key, str(exc)))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"update": r["update_id"], "reopened": reopened, "refused": refused},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    print("revision", after["graph_revision"], "| problems", after["problems"], "| refused", refused)
    return 0 if not (r["skipped"] or refused) else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    by = BY + " (rollback)"
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    plan = json.load(open(os.path.join(out, "plan.json")))
    for key in plan["maps"]:
        call(api, "POST", f"/graph/needs/{need_ids[needs[key]['code']]}/decision",
             {"decision": "candidate", "decided_by": by, "note": "rollback"})
    for code in RETIRE:
        call(api, "POST", f"/graph/capabilities/{caps[code]['id']}/decision",
             {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": f"rollback: {WHY}",
        "capabilities": [cc.cap_record(caps[k]) for k in EDIT],
        "implementations": [cc.impl_record(impls[k], source_keys) for k in REPOINT_IMPLS],
        "needs": [cc.need_row(needs[k], cats, needs[k]["map"]) for k in plan["maps"]]})
    print("rollback update", r["update_id"], r["counts"], r["skipped"])
    for code in list(RETIRE) + [k for k in EDIT if caps[k]["status"] == "approved"]:
        c = caps[code]
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
                 {"decision": "approved", "decided_by": c["decided_by"], "note": c.get("decision_note") or "",
                  "independent_check": c.get("independent_check") or ""})
    for key in plan["maps"]:
        n = needs[key]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
                 {"decision": "approved", "decided_by": n["decided_by"], "note": n.get("decision_note") or ""})
    print("rejected edges and new shared-asset edges are not restored: re-activate by id from the edges file")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
