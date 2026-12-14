"""The maintainer's decisions on the map portfolio (directive 2026-12-14,
section 5; approved 2026-12-14), applied to the live maps.

    portfolio_apply.py API OUT/ [--apply]
    portfolio_apply.py --rollback OUT/ API

Section A: each map's own need and the technical domains leave also_serves;
CM-CONTINUITY names the needs whose services it protects; CM-COMMS gets a
need as its primary. The confirmed placements go into the decision notes.

Changes 4-10, as each capability's function decides (maintainer: "subject to
functional relevance; do not force unmapped capabilities onto maps"): a
capability that delivers part of a map's outcome becomes an optional node; one
that supports a node becomes a dependency of it; one whose function another
node already holds stays off the map for the legacy audit. Food processing is
not preservation and stays off CM-PRESERVE (the meal preparation gap).

food-planning-distribution is retired into food-basket-planning (CM-FOOD FD17),
the same function: its implementations, dependency and link move with their
evidence, and the record stays for its history.

An approved map changes only by reopening it: each is reopened, updated and
approved again with its earlier decision carried in the note. Dry run by
default; --apply posts. OUT/pre.json is the export before any change; the
rollback restores maps, decisions, implementations and edges from it."""
import copy
import json
import os
import sys
import urllib.request
from pathlib import Path

DAY = "2026-12-14"
BY = "maintainer (map portfolio approval 2026-12-14, applied by Claude Code)"
WHY = "map portfolio (directive 2026-12-14, section 5), maintainer approval 2026-12-14"
NEED_FIELDS = ("code", "name", "desired_state", "minimum_threshold", "baseline_threshold",
               "improved_threshold", "improvements", "baseline_status", "baseline_note")
IMPL_FIELDS = ("code", "name", "pathway", "role", "description", "licence_class",
               "safety_critical", "project_id", "module_id")
DEP_FIELDS = ("capability", "requires", "kind", "note", "state", "source", "locator",
              "any_group", "condition", "phase")

# Section A, items 2 and 3: (value as it stands, value approved).
ALSO_SERVES = {"CM-CONTINUITY": (
    ["Personal safety and protection", "Economic and livelihood security"],
    ["Water", "Food and nutrition", "Shelter and thermal comfort", "Sanitation and hygiene",
     "Physical and mental health", "Relationships and communication",
     "Economic and livelihood security"])}
PRIMARY = {"CM-COMMS": ("Information, computing and communications",
                        "Relationships and communication; warnings and emergency contact")}
PLACED = {"CM-ELECTRIC": "Shelter and thermal comfort", "CM-COMMS": "Relationships and communication",
          "CM-CARE": "Mobility and independence", "CM-MATERIALS": "Healthy living environment",
          "CM-WORKSHOP": "Autonomy and self-determination",
          "CM-MAINTENANCE": "Autonomy and self-determination",
          "CM-TIMBER": "Autonomy and self-determination",
          "CM-SHARED": "Autonomy and self-determination"}

# Changes 4, 6 and 8: capabilities that deliver part of the map's outcome
# (key, capability, optional, note). An optional node is reached as the maps'
# optional nodes are: by an "if" in a gate (FD11) or by a dependency from a
# gated capability (W09 from W10, W15 from ws-machining).
NODES = {
    "CM-WORKSHOP": [
        ("W13", "ws-digital-fabrication", True,
         "Small plastic parts, jigs and spares made to a drawing, or bought (change 4)."),
        ("W14", "ws-electronics-repair", True,
         "Diagnosis and repair of controllers, chargers, pumps and appliances (change 4)."),
        ("W15", "ws-casting-forging", True,
         "Metal parts and tools by casting and hot working; safety-critical (change 4)."),
    ],
    "CM-FOOD": [
        ("FD18", "food-small-ruminants-bees", True,
         "Goats, sheep and bees beside the poultry of FD11 (change 6)."),
    ],
    "CM-SANITATION": [
        ("S12", "san-bathing-laundry", False,
         "Bathing for personal hygiene; shared with CM-CLOTHING CLO03 for laundry. Its greywater "
         "goes to S10 (change 8)."),
    ],
}
# Gate entries: (map, level, inserted after this entry of the level's "all", entry).
GATES = [
    ("CM-FOOD", "improved", {"if": {"then": "food-small-livestock", "condition": "small livestock are kept"}},
     {"if": {"then": "food-small-ruminants-bees", "condition": "goats, sheep or bees are kept"}}),
    ("CM-SANITATION", "baseline", "san-handwashing", "san-bathing-laundry"),
    ("CM-SANITATION", "improved", "san-handwashing", "san-bathing-laundry"),
]
# Changes 4, 6, 9 and 10: capabilities that support map capabilities.
# mech-machine-power and mech-power-transmission are already required by
# ws-machining, timber-sawmilling and water-lifting, and farm-traction-earthmoving
# is already a dependency of mob-onsite-handling: nothing to add there.
EDGES = [
    ("mnt-fault-response", "ws-digital-fabrication",
     "printed, moulded or machined spares and jigs (change 4)"),
    ("mnt-fault-response", "ws-electronics-repair",
     "failed controllers, chargers and drives (change 4)"),
    ("food-soil-preparation", "food-farm-tools-self-build",
     "implements for bed and field preparation (change 6)"),
    ("food-pest-weed-management", "food-farm-tools-self-build",
     "hoes and mechanical weeders (change 6)"),
    ("mob-onsite-handling", "trans-snow-travel",
     "loads and people across the land when snow stops wheeled travel (change 9)"),
    ("infra-site-access-routes", "farm-traction-earthmoving",
     "civil works and snow clearing (change 9)"),
    ("timber-harvest-extraction", "farm-traction-earthmoving",
     "hauling and loading logs (change 9)"),
    ("shel-structure-envelope", "mat-mineral-building-materials",
     "lime, earth blocks, aggregate and concrete made locally (change 10)"),
    ("shel-frost-safe-foundation", "mat-mineral-building-materials",
     "aggregate and concrete made locally (change 10)"),
]
# Not added (recorded in the portfolio): ws-polymer-recycling (its stock is
# MAT05 for plastics, its moulded parts fabrication: legacy audit),
# food-processing-milling-pressing (processing is not preservation: the meal
# preparation gap).

# Change 6: the duplicate.
OLD, NEW = "food-planning-distribution", "food-basket-planning"
RETIRED_NOTE = (
    f"Superseded {DAY} ({WHY}): retired into {NEW} (CM-FOOD FD17), which holds the same "
    "function: planning the "
    "household's food across the year against its nutritional needs with food composition data "
    f"({WHY}, change 6). Its implementations info-cauldron and info-open-food-facts, its "
    "dependency from store-storage-planning and its Economic and livelihood security link moved "
    "there; their evidence stays with them. The record is kept for its history.")


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def previous(rec: dict) -> str:
    if not rec.get("decided_by"):
        return ""
    return (f" Previous decision ({rec.get('status')}, {rec['decided_by']}, "
            f"{str(rec.get('decided_at') or '')[:10]}): {rec.get('decision_note') or ''}")


def impl_record(i: dict, source_keys: dict) -> dict:
    rec = {k: copy.deepcopy(i.get(k)) for k in IMPL_FIELDS}
    rec["capability"] = i["capability"]
    rec["technology"] = i.get("technology")
    rec["bootstrap_level"] = None if i.get("bootstrap") in (None, "unknown") else i["bootstrap"]
    rec["evidence_maturity"] = (i.get("evidence_maturity") or {}).get("claimed")
    validation = {}
    for k, v in (i.get("validation") or {}).items():
        if not (v.get("answer") or v.get("source_id") or v.get("locator")
                or v.get("state") not in (None, "UNKNOWN")):
            continue
        validation[k] = {"answer": v.get("answer") or "", "state": v.get("state") or "UNKNOWN",
                         "source": source_keys.get(v.get("source_id")),
                         "locator": v.get("locator") or ""}
    rec["validation"] = validation
    return rec


def need_row(need: dict, cats: dict, m: dict) -> dict:
    row = {k: need.get(k) for k in NEED_FIELDS if need.get(k) is not None}
    row["category"] = cats[need["category_id"]]
    row["map"] = m
    return row


def plan(g: dict) -> tuple[dict, list, list[str]]:
    """{map key: (need, new map, what changed)}, the merge steps, problems."""
    problems: list[str] = []
    cats = {c["id"]: c["name"] for c in g["categories"]}
    domains = {c["name"] for c in g["categories"] if c.get("track") == "domain"}
    caps = {c["code"]: c for c in g["capabilities"]}
    maps = {}
    for n in g["needs"]:
        m = n.get("map")
        if not m:
            continue
        key, new, what = m["key"], copy.deepcopy(m), []
        if n["status"] != "approved":
            problems.append(f"{key}: {n['status']}, expected approved")
        own = cats[n["category_id"]]
        if PLACED.get(key, own) != own:
            problems.append(f"{key}: under {own}, not {PLACED[key]}")
        if key in ALSO_SERVES:
            old, value = ALSO_SERVES[key]
            if m.get("also_serves") != old:
                problems.append(f"{key} also_serves is not as written: {m.get('also_serves')}")
            new["also_serves"] = list(value)
        else:
            new["also_serves"] = [x for x in m.get("also_serves") or []
                                  if x != own and x not in domains]
        if new["also_serves"] != (m.get("also_serves") or []):
            what.append("also_serves " + json.dumps(m.get("also_serves"), ensure_ascii=False)
                        + " -> " + json.dumps(new["also_serves"], ensure_ascii=False))
        if key in PRIMARY:
            old, value = PRIMARY[key]
            if m.get("primary") != old:
                problems.append(f"{key} primary is not as written: {m.get('primary')!r}")
            new["primary"] = value
            what.append(f"primary {old!r} -> {value!r}")
        for nk, code, optional, note in NODES.get(key, []):
            if nk in {x["key"] for x in m["nodes"]}:
                problems.append(f"{key}: node key {nk} is taken")
            if code in {x["capability"] for x in m["nodes"]}:
                problems.append(f"{key}: {code} is a node already")
            if caps.get(code, {}).get("status") not in ("candidate", "approved"):
                problems.append(f"{key}: no live capability {code}")
            new["nodes"].append({"key": nk, "capability": code, "optional": optional,
                                 "note": note, "covers": {}})
            what.append(f"{'optional ' if optional else ''}node {nk} {code}")
        for mk, level, after, entry in GATES:
            if mk != key:
                continue
            rule = [r for r in new["rules"] if r["level"] == level]
            top = rule[0]["expr"].get("all") if len(rule) == 1 else None
            if top is None or top.count(after) != 1 or entry in top:
                problems.append(f"{key} {level}: cannot place {entry} after {after}")
                continue
            top.insert(top.index(after) + 1, entry)
            what.append(f"{level} gate: + {json.dumps(entry, ensure_ascii=False)}")
        if len(new["nodes"]) > 20:
            problems.append(f"{key}: {len(new['nodes'])} nodes, over 20")
        if what or key in PLACED:
            maps[key] = (n, new, what)

    deps = {(d["capability"], d["requires"]): d for d in g["dependencies"]}
    for cap, req, _ in EDGES:
        for c in (cap, req):
            if caps.get(c, {}).get("status") not in ("candidate", "approved"):
                problems.append(f"edge {cap} -> {req}: {c} is not live")
        if (cap, req) in deps:
            problems.append(f"edge {cap} -> {req} exists")
    old = caps.get(OLD)
    if old is None or old["status"] != "approved" or caps.get(NEW, {}).get("status") != "candidate":
        problems.append(f"merge: {OLD} or {NEW} not as expected")
    for n in g["needs"]:
        if f'"{OLD}"' in json.dumps(n.get("map") or {}):
            problems.append(f"merge: {OLD} is in map {n['map']['key']}")
    moving = [i for i in g["implementations"] if i["capability"] == OLD]
    if sorted(i["code"] for i in moving) != ["info-cauldron", "info-open-food-facts"]:
        problems.append(f"merge: implementations on {OLD}: {[i['code'] for i in moving]}")
    into = [d for k, d in deps.items() if OLD in k]
    if [(d["capability"], d["requires"]) for d in into] != [("store-storage-planning", OLD)]:
        problems.append(f"merge: edges on {OLD}: {list(k for k in deps if OLD in k)}")
    links = [l for l in g["links"] if l["capability"] == OLD]
    carry = [l for l in links if l["category"] == "Economic and livelihood security"]
    if len(carry) != 1 or any(l["capability"] == NEW and l["category"] == carry[0]["category"]
                              for l in g["links"]):
        problems.append("merge: the Economic and livelihood security link is not as expected")
    merge = {"implementations": moving, "edges": into, "links": carry, "capability": old}
    return maps, merge, problems


def apply(api: str, g: dict, maps: dict, merge: dict, out: Path) -> None:
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    impl_ids = {i["code"]: i["id"] for i in g["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    done = {"edges": [], "links": []}
    base = {"origin": "maintainer", "proposed_by": BY}

    # Edges: new dependencies and the merged record's dependency and link.
    deps = [{"capability": c, "requires": r, "kind": "benefits-from", "note": note,
             "state": "INFERRED", "source": None, "locator": "", "any_group": "",
             "condition": "", "phase": ""} for c, r, note in EDGES]
    for d in merge["edges"]:
        x = {k: d.get(k) for k in DEP_FIELDS}
        x["requires"] = NEW
        x["note"] = f"{d.get('note') or ''}; carried from {OLD}, retired {DAY}".lstrip("; ")
        deps.append(x)
    links = []
    for l in merge["links"]:
        links.append({"capability": NEW, "need": l.get("need"), "category": l["category"],
                      "relevance": l["relevance"], "state": l.get("state") or "INFERRED",
                      "source": l.get("source"), "locator": l.get("locator") or "",
                      "note": f"Carried from {OLD}, retired {DAY}. {l.get('note') or ''}".strip()})
    r = call(api, "POST", "/graph/updates", {**base, "summary": f"{WHY}: dependencies and the "
                                             f"{OLD} merge", "dependencies": deps, "links": links})
    print("edges", r["counts"], r["skipped"])
    done["edges"] = [(d["capability"], d["requires"]) for d in deps]
    done["links"] = [(l["capability"], l["category"]) for l in links]

    # The merged record's implementations.
    for i in merge["implementations"]:
        what = (f"moved {DAY} from {OLD}, retired into {NEW} (CM-FOOD FD17), the same household "
                f"food planning ({WHY}, change 6); approval does not carry over to a candidate "
                "capability")
        call(api, "POST", f"/graph/implementations/{impl_ids[i['code']]}/decision",
             {"decision": "candidate", "decided_by": BY, "note": (what + "." + previous(i))[:2000]})
        rec = impl_record(i, source_keys)
        rec["capability"] = NEW
        r = call(api, "POST", "/graph/updates", {**base, "summary": f"{i['code']}: {what}",
                                                 "implementations": [rec]})
        print(i["code"], r["counts"], r["skipped"])
    for d in merge["edges"]:
        hit = [x["id"] for x in call(api, "GET", f"/graph/capabilities/{cap_ids[OLD]}")["required_by"]
               if x["capability"] == d["capability"] and x["status"] == "active"]
        for eid in hit:
            call(api, "POST", f"/graph/dependencies/{eid}/decision",
                 {"decision": "rejected", "decided_by": BY,
                  "note": f"{OLD} retired {DAY} into {NEW}; this dependency moved there."})
        print("edge", d["capability"], "->", OLD, "rejected", hit)

    # Maps.
    for key, (need, new, what) in maps.items():
        nid = need_ids[need["code"]]
        placed = (f" Placement under {cats[need['category_id']]} confirmed by the maintainer "
                  f"{DAY}." if key in PLACED else "")
        if not what:
            r = call(api, "POST", f"/graph/needs/{nid}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Map unchanged.{placed}" + previous(need))[:2000]})
            print(key, "note only:", r["status"])
            continue
        call(api, "POST", f"/graph/needs/{nid}/decision", {
            "decision": "candidate", "decided_by": BY,
            "note": f"Reopened {DAY} for the {WHY}: " + "; ".join(what) + "."})
        r = call(api, "POST", "/graph/updates", {
            **base, "summary": f"{WHY}: {key} ({need['code']})",
            "needs": [need_row(need, cats, new)]})
        print(key, r["counts"], r["skipped"])
        note = (f"Approved again {DAY} by the maintainer ({WHY}): " + "; ".join(what)
                + (". Thresholds unchanged. " if any("gate:" in w for w in what)
                   else ". Rules and thresholds unchanged. ")
                + "Covers the capability architecture and acceptance framework only, not "
                "its capabilities, technologies or designs." + placed + previous(need))
        r = call(api, "POST", f"/graph/needs/{nid}/decision",
                 {"decision": "approved", "decided_by": BY, "note": note[:2000]})
        print(key, "->", r["status"])

    # Retire the duplicate last: nothing points at it any more.
    r = call(api, "POST", f"/graph/capabilities/{cap_ids[OLD]}/decision", {
        "decision": "rejected", "decided_by": BY,
        "note": (RETIRED_NOTE + previous(merge["capability"]))[:2000]})
    print("retired", OLD, r["status"])
    (out / "done.json").write_text(json.dumps(done))


def rollback(out: Path, api: str) -> None:
    g = json.loads((out / "pre.json").read_text())
    done = json.loads((out / "done.json").read_text())
    maps, merge, _ = plan(g)
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    impl_ids = {i["code"]: i["id"] for i in call(api, "GET", "/graph/export?candidates=true")
                ["implementations"]}
    by = f"{BY} (rollback)"
    base = {"origin": "maintainer", "proposed_by": by}
    old = merge["capability"]
    print(OLD, call(api, "POST", f"/graph/capabilities/{cap_ids[OLD]}/decision", {
        "decision": "approved", "decided_by": old["decided_by"],
        "note": old["decision_note"] or ""})["status"])
    for d in merge["edges"]:
        for x in call(api, "GET", f"/graph/capabilities/{cap_ids[OLD]}")["required_by"]:
            if x["capability"] == d["capability"] and x["status"] == "rejected":
                call(api, "POST", f"/graph/dependencies/{x['id']}/decision",
                     {"decision": "approved", "decided_by": by, "note": "rollback"})
                print("edge restored", x["id"])
    for i in merge["implementations"]:
        r = call(api, "POST", "/graph/updates", {**base, "summary": f"rollback: {i['code']}",
                                                 "implementations": [impl_record(i, source_keys)]})
        print(i["code"], r["counts"], r["skipped"])
        print(i["code"], call(api, "POST", f"/graph/implementations/{impl_ids[i['code']]}/decision",
                              {"decision": "approved", "decided_by": i["decided_by"],
                               "note": i["decision_note"] or "",
                               "independent_check": i.get("independent_check")})["status"])
    for cap, req in done["edges"]:
        for x in call(api, "GET", f"/graph/capabilities/{cap_ids[req]}")["required_by"]:
            if x["capability"] == cap and x["status"] == "active":
                call(api, "POST", f"/graph/dependencies/{x['id']}/decision",
                     {"decision": "rejected", "decided_by": by, "note": "rollback"})
                print("edge removed", cap, "->", req)
    for cap, category in done["links"]:
        for x in call(api, "GET", f"/graph/capabilities/{cap_ids[cap]}")["serves"]:
            if x["category"] == category and x["status"] == "active":
                call(api, "POST", f"/graph/links/{x['id']}/decision",
                     {"decision": "rejected", "decided_by": by, "note": "rollback"})
                print("link removed", cap, category)
    for key, (need, _, what) in maps.items():
        nid = need_ids[need["code"]]
        if what:
            call(api, "POST", f"/graph/needs/{nid}/decision",
                 {"decision": "candidate", "decided_by": by, "note": "rollback"})
            r = call(api, "POST", "/graph/updates", {
                **base, "summary": f"rollback: {key}", "needs": [need_row(need, cats, need["map"])]})
            print(key, r["counts"], r["skipped"])
        print(key, call(api, "POST", f"/graph/needs/{nid}/decision", {
            "decision": "approved", "decided_by": need["decided_by"],
            "note": need["decision_note"] or "",
            "independent_check": need.get("independent_check")})["status"])


def main(argv):
    if argv[1] == "--rollback":
        rollback(Path(argv[2]), argv[3].rstrip("/"))
        return 0
    api, out = argv[1].rstrip("/"), Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    maps, merge, problems = plan(g)
    print("revision", g["graph_revision"])
    for key, (need, new, what) in maps.items():
        print(key, "|", "; ".join(what) or "placement note only")
    for cap, req, note in EDGES:
        print("edge", cap, "benefits-from", req, "|", note)
    print("merge", OLD, "->", NEW, [i["code"] for i in merge["implementations"]],
          [(d["capability"], d["requires"]) for d in merge["edges"]],
          [l["category"] for l in merge["links"]])
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(" -", p)
        return 1
    if "--apply" in argv:
        if (out / "pre.json").exists():
            print("OUT/pre.json exists: applied already?")
            return 1
        (out / "pre.json").write_text(json.dumps(g, ensure_ascii=False))
        apply(api, g, maps, merge, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
