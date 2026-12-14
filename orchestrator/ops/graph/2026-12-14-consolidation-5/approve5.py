"""Maintainer decisions after consolidate.py (semantic consolidation piece 5,
2026-12-14). Dry run by default; --apply posts.

    approve5.py API [--apply]

1. Approved capability records, each reopened, changed and approved again
   with its earlier decision carried in the note:
   - food-seed-commons: "Obtain seed suited to the site"; saving seed is one
     route beside buying and exchange (CM-FOOD FD03 already says so).
   - food-farm-tools-self-build: "Obtain and maintain farm tools and
     implements"; self-build is one route; its metalwork edge applies to
     self-built tools only.
   - food-planning-distribution: "Plan household food supply and nutrition";
     Open Food Network moves to exc-demand-aggregation, a candidate there
     (approval does not carry over).
   - food-field-crops-soil-fertility retired: a composite of CM-FOOD and
     CM-SOIL capabilities; its edges are rejected.
2. Approved implementations gain the catalogue project they describe.
3. Library links to retired capabilities move to the records that hold
   their content.
4. 17 duplicate catalogue projects are merged into their survivors.

Writes pre-approve5.json before any change. Rollback: restore the database
dump the deploy takes first (a merge has no inverse in the API)."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-14-demonstration"))
import demonstrate as d  # noqa: E402
from demonstrate import apply_qa, corrections, impl_record, previous  # noqa: E402

BY = "maintainer (via Claude Code, semantic consolidation 2026-12-14)"
DAY = d.DAY
POWER = "mech-machine-power"
call = apply_qa.call

CAPABILITIES = {
    "food-seed-commons": {
        "name": ("Seed saving and open seed varieties", "Obtain seed suited to the site"),
        "description": (
            "Saving, sharing and breeding seed that anyone may save, grow and improve.",
            "Securing seed of the varieties the crop plan needs each season: bought from seed "
            "companies, exchanged with other growers, or saved from open-pollinated varieties that "
            "anyone may save, grow and improve. Saving is needed where those varieties cannot be "
            "obtained reliably (CM-FOOD FD03)."),
        "routes": ([], [{"name": "Bought seed", "access": "purchase"},
                        {"name": "Seed exchanged between growers", "access": "shared"},
                        {"name": "Saved open-pollinated seed", "access": "practice",
                         "implementation": "seed-ossi-pledge"}]),
    },
    "food-farm-tools-self-build": {
        "name": ("Self-built and repaired farm tools", "Obtain and maintain farm tools and implements"),
        "description": (
            "Designing, building and adapting farm tools and implements in a farm workshop.",
            "Getting the hand tools and implements the farm needs and keeping them working: bought "
            "new or used, shared through a cooperative or machinery ring, repaired, or built and "
            "adapted in a farm workshop (L'Atelier Paysan)."),
        "routes": ([], [{"name": "Bought new or used", "access": "purchase"},
                        {"name": "Shared through a cooperative or machinery ring", "access": "shared"},
                        {"name": "Repaired and reconditioned", "access": "restore"},
                        {"name": "Built and adapted in a farm workshop", "access": "fabricate",
                         "implementation": "tools-atelier-paysan"}]),
    },
    "food-planning-distribution": {
        "name": ("Food planning, information and local distribution",
                 "Plan household food supply and nutrition"),
        "description": (
            "Meal planning, food composition data and platforms connecting local producers and "
            "buyers.",
            "Planning what the household eats, grows and buys across the year against its "
            "nutritional needs, using food composition data. Buying and selling between local "
            "producers and households is under exc-demand-aggregation and exc-delivery-collection."),
        "purpose": ("Plan adequate diets and move local food.", "Plan adequate diets across the year."),
    },
}
WHAT = {
    "food-seed-commons": "renamed to its function (obtaining seed); saving open-pollinated seed "
                         "is one route beside buying and exchange, as CM-FOOD FD03 states",
    "food-farm-tools-self-build": "renamed to its function (obtaining and maintaining farm "
                                  "tools); self-build is one route beside buying, sharing and "
                                  "repair",
    "food-planning-distribution": "narrowed to planning and nutrition; local trade is under "
                                  "exc-demand-aggregation and exc-delivery-collection",
}
EDGES = {("food-farm-tools-self-build", "ws-metal-fabrication-welding"):
         {"condition": ("", "tools built or adapted in the farm workshop")}}
RETIRE = {"food-field-crops-soil-fertility": d.SUPERSEDED + (
    "a composite of soil preparation, sowing and transplanting, pest and weed management, "
    "rotation, organic matter and soil water, each a capability of CM-FOOD or CM-SOIL; its "
    "seedling-pot design moved to food-sowing-transplanting and store-storage-planning now draws "
    "on soil-rotation-planning. The record is kept for its history.")}
MOVES = {"info-open-food-network": ("food-planning-distribution", "exc-demand-aggregation")}
PROJECTS = {"afridev-hand-pump": 72, "rope-pump": 457, "tools-atelier-paysan": 385}

# Library links to a retired capability -> the capabilities that hold its
# content ([] where the record already links them).
LIBRARY = {
    ("CAP18", c): ["elec-local-generation"]
    for c in ("elec-solar-pv-generation", "elec-small-wind-generation",
              "elec-micro-hydro-generation", "elec-biomass-power")}
LIBRARY.update({
    ("CAP19", "elec-power-conversion-control"): ["elec-demand-management"],
    ("CAP19", "elec-metering-payment"): ["elec-service-maintenance"],
    ("CAP25", "elec-power-conversion-control"): ["elec-battery-storage"],
    ("MOD08", "elec-power-conversion-control"): ["elec-demand-management"],
    ("CAP14", "food-aquaponics"): ["winter-protected-cultivation"],
    ("CAP30", "food-growing-environment-control"): ["winter-protected-cultivation"],
    ("CAP16", "water-household-treatment"): ["water-treatment-selection"],
    ("CAP16", "water-community-treatment"): ["water-treatment-selection"],
    ("CAP01", "ws-mechanical-maintenance"): ["mnt-fault-response"],
    ("CAP32", "ws-mechanical-maintenance"): ["ws-workshop-handling-storage"],
    ("CAP13", "store-evaporative-cooling"): [],
    ("CAP13", "store-ice-and-passive-cold"): [],
    ("CAP13", "store-refrigeration-design"): [],
    ("CAP23", "trans-road-vehicle"): ["mob-passenger-access", "mob-goods-transport"],
    ("CAP27", "health-offline-reference"): [],
    ("CAP09", "food-field-crops-soil-fertility"): ["food-soil-preparation",
                                                   "food-sowing-transplanting"],
})
TO_POWER = ("mech-electric-motors", "farm-shared-power-modules", "trans-electric-drive-control")

# (duplicate, survivor, why): the certain groups of the 2026-12-14 audit.
MERGES = [
    (435, 454, "Same Canada Plan Service archive: the CSBE holds it; the Internet Archive copy "
               "is a mirror."),
    (485, 434, "Same NDSU agricultural building plan collection."),
    (469, 438, "Same New Alchemy Institute corpus: its bioshelter and food-production designs "
               "are among its publications."),
    (455, 433, "Same organisation and library: Cold Climate Housing Research Center."),
    (356, 103, "Same Libre Solar project."),
    (473, 198, "Same OSoCooL cookstove library (EWB-HK)."),
    (474, 418, "Same rocket mass heater documentation (Evans, Jackson)."),
    (392, 378, "Same Piggott axial-flux wind turbine design."),
    (412, 378, "The recipe book documents the same Piggott turbine design."),
    (482, 202, "Same UMN Deep Winter Greenhouse."),
    (486, 295, "Same open-source straw-bale house design."),
    (470, 136, "Same zeer pot-in-pot cooler."),
    (467, 233, "Same PICS hermetic storage bags."),
    (488, 250, "Same biosand filter."),
    (511, 268, "Same One Community vermiculture eco-toilet."),
    (321, 242, "Same OpenInverter stm32-sine firmware and inverter."),
    (314, 207, "Same OSE compressed earth block press (Liberator)."),
]
# Not merged (probable only, audit 2026-12-14): 468/231 (CoolVeg chamber),
# 148/442 (turbidimeters), 181/461 (461 is part of the GVCS collection 181).


def edge_ids(api, ids, cap, req, status="active"):
    return d._edge_id(api, ids, cap, req, status)


def plan(api):
    g = call(api, "GET", "/graph/export?candidates=true")
    sources = call(api, "GET", "/graph/sources")
    source_keys = {s["id"]: s["key"] for s in sources}
    caps = {c["code"]: c for c in g["capabilities"]}
    allcaps = {c["code"]: c for c in call(api, "GET", "/graph/capabilities")}
    impls = {i["code"]: i for i in g["implementations"]}
    problems, steps = [], []

    for code, changes in CAPABILITIES.items():
        cap = caps.get(code)
        if cap is None or cap["status"] != "approved":
            problems.append(f"{code}: {cap and cap['status']}; expected approved")
            continue
        new = copy.deepcopy(cap)
        for field, (old, value) in changes.items():
            if field == "routes":
                if cap.get("routes"):
                    problems.append(f"{code}: has routes already")
                new["routes"] = copy.deepcopy(value)
            elif cap.get(field) != old:
                problems.append(f"{code} {field} is not as written: {str(cap.get(field))[:60]!r}")
            else:
                new[field] = value
        deps = []
        for (c, r), fields in EDGES.items():
            if c != code:
                continue
            hit = [x for x in g["dependencies"] if x["capability"] == c and x["requires"] == r]
            if len(hit) != 1:
                problems.append(f"edge {c} -> {r}: {len(hit)} found")
                continue
            dep = {k: hit[0].get(k) for k in corrections.DEP_FIELDS}
            for f, (old, value) in fields.items():
                if dep.get(f) != old:
                    problems.append(f"edge {c} -> {r} {f} is not as written")
                dep[f] = value
            deps.append(dep)
        steps.append(("capability", code, cap, corrections._cap_record(new), deps))

    for code, (old, new) in MOVES.items():
        i = impls.get(code)
        if i is None or i["status"] != "approved" or i["capability"] != old:
            problems.append(f"move {code}: not approved on {old}")
            continue
        if caps.get(new, {}).get("status") not in ("candidate", "approved"):
            problems.append(f"move {code}: no capability {new}")
        rec = impl_record(i, source_keys)
        rec["capability"] = new
        steps.append(("move", code, i, rec, None))

    for code, pid in PROJECTS.items():
        i = impls.get(code)
        if i is None or i["status"] != "approved" or i.get("project_id"):
            problems.append(f"project {code}: not an approved implementation without a project")
            continue
        rec = impl_record(i, source_keys)
        rec["project_id"] = pid
        steps.append(("project", code, i, rec, None))

    for code, note in RETIRE.items():
        cap = caps.get(code)
        if cap is None or cap["status"] != "approved":
            problems.append(f"retire {code}: {cap and cap['status']}; expected approved")
            continue
        left = [i["code"] for i in g["implementations"] if i["capability"] == code]
        if left:
            problems.append(f"retire {code}: implementations still on it: {left}")
        for n in g["needs"]:
            if f'"{code}"' in json.dumps(n.get("map") or {}):
                problems.append(f"retire {code}: named in map {n['map']['key']}")
        edges = [(x["capability"], x["requires"]) for x in g["dependencies"] if code in
                 (x["capability"], x["requires"])]
        steps.append(("retire", code, cap, note, edges))

    # Library links to capabilities that are (or will be) rejected.
    lib = call(api, "GET", "/library/export")
    gone = {c for c, x in allcaps.items() if x["status"] == "rejected"} | set(RETIRE)
    live = {c for c, x in allcaps.items() if x["status"] != "rejected"} - set(RETIRE)
    for recs in lib["records"].values():
        for r in recs:
            links = r.get("links") or []
            held = {l["target_code"] for l in links if l["target_type"] == "capability"
                    and l["status"] != "rejected"}
            for l in links:
                if l["target_type"] != "capability" or l["status"] == "rejected" \
                        or l["target_code"] not in gone:
                    continue
                key = (r["id"], l["target_code"])
                to = [POWER] if l["target_code"] in TO_POWER else LIBRARY.get(key)
                if to is None:
                    problems.append(f"library {r['id']} -> {l['target_code']}: no successor given")
                    continue
                bad = [t for t in to if t not in live]
                if bad:
                    problems.append(f"library {r['id']}: successor {bad} is not a live capability")
                steps.append(("library", r["key"], l, [t for t in to if t not in held], None))
                held |= set(to)

    projects = {p["id"]: p for p in call(api, "GET", "/projects")}
    used = {i["project_id"] for i in g["implementations"] if i.get("project_id")}
    for dup, keep, why in MERGES:
        for pid in (dup, keep):
            if projects.get(pid, {}).get("status") in (None, "merged"):
                problems.append(f"merge {dup} -> {keep}: project {pid} missing or merged")
        if dup in used:
            problems.append(f"merge {dup}: an implementation still names it")
        steps.append(("merge", dup, projects.get(dup), keep, why))
    return g, steps, problems


def decide(api, kind, rid, decision, note):
    return call(api, "POST", f"/graph/{kind}/{rid}/decision",
                {"decision": decision, "note": note[:2000], "decided_by": BY})


def apply(api, g, steps):
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    impl_ids = {i["code"]: i["id"] for i in g["implementations"]}
    out = {"origin": "maintainer", "proposed_by": BY}
    for kind, code, old, new, extra in steps:
        if kind == "capability":
            decide(api, "capabilities", ids[code], "candidate",
                   f"Reopened {DAY}: {WHAT[code]} (semantic consolidation piece 5); for approval "
                   "again." + previous(old))
            r = call(api, "POST", "/graph/updates", {**out, "summary": f"{code}: {WHAT[code]}",
                                                     "capabilities": [new], "dependencies": extra})
            print(code, r["counts"], r["skipped"])
            print(code, decide(api, "capabilities", ids[code], "approved",
                               f"Approved again {DAY} (maintainer instruction 2026-12-14, semantic "
                               f"consolidation): {WHAT[code]}." + previous(old))["status"])
        elif kind in ("move", "project"):
            what = (f"moved to {new['capability']} (semantic consolidation piece 5); approval does "
                    "not carry over: it is a candidate there" if kind == "move"
                    else f"linked to catalogue project {new['project_id']}, the design it describes")
            decide(api, "implementations", impl_ids[code], "candidate",
                   f"Reopened {DAY}: {what}." + previous(old))
            r = call(api, "POST", "/graph/updates", {**out, "summary": f"{code}: {what}",
                                                     "implementations": [new]})
            print(code, r["counts"], r["skipped"])
            if kind == "project":
                print(code, decide(api, "implementations", impl_ids[code], "approved",
                                   f"Approved again {DAY}, content unchanged: {what}." +
                                   previous(old))["status"])
        elif kind == "retire":
            for cap, req in extra:
                for i in edge_ids(api, ids, cap, req):
                    decide(api, "dependencies", i, "rejected",
                           f"{code} retired {DAY} (semantic consolidation): retired with it.")
                print("reject edge", cap, "->", req)
            print("retire", code, decide(api, "capabilities", ids[code], "rejected",
                                         new + previous(old))["status"])
        elif kind == "library":
            for t in new:
                print("library", code, "->", t, call(api, "POST", "/library/links", {
                    "record": code, "target_type": "capability", "target": t,
                    "basis": f"holds the content of {old['target_code']}, retired {DAY} "
                             "(semantic consolidation)",
                    "status": old["status"], "note": "", "decided_by": BY})["status"])
            call(api, "POST", f"/library/links/{old['id']}/decision", {
                "status": "rejected", "decided_by": BY,
                "note": f"{old['target_code']} retired {DAY} (semantic consolidation); its content "
                        "is under the record's other capability links."})
            print("library", code, "x", old["target_code"])
        elif kind == "merge":
            r = call(api, "POST", f"/projects/{code}/merge",
                     {"into": new, "note": f"{extra} {BY}"})
            print("merged", code, "into", new, "jobs stopped", r["stopped_jobs"],
                  "questions moved", r["moved_questions"])


def main(argv):
    api = argv[1].rstrip("/")
    g, steps, problems = plan(api)
    for kind, code, _, new, extra in steps:
        if kind == "library":
            print(kind, code, _["target_code"], "->", new or "(already linked)")
        elif kind == "merge":
            print(kind, code, "->", new, "|", (_ or {}).get("name"))
        else:
            print(kind, code)
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(" -", p)
        return 1
    if "--apply" not in argv:
        print(f"{len(steps)} steps; dry run, nothing posted")
        return 0
    json.dump({"export": g}, open("pre-approve5.json", "w"), ensure_ascii=False)
    apply(api, g, steps)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
