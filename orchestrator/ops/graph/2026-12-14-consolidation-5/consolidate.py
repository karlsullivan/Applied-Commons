"""Semantic consolidation piece 5 (maintainer instruction 2026-12-14,
section 4): the hierarchy applied to the records piece 4 left.

    consolidate.py EXPORT.json SOURCES.json TASKS.json OUT/ [--post API]
    consolidate.py --rollback OUT/rollback.json API

Candidates only; approved records, library links and project merges are
left to approve5.py. Same method as 2026-12-14-demonstration: technologies
recorded as capabilities become technology implementations of the
functional capability (same code), their designs realise them there,
composites and tools are retired into the capabilities that hold their
content, edges carry over or are rejected with a reason, and evidence is
copied with its original assessor named. Implementations gain the catalogue
project they describe. Posts only with --post and no problems."""
import copy
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-14-demonstration"))
import demonstrate as d  # noqa: E402  (its imports set the paths for the rest)
from demonstrate import apply_qa, corrections, mapqa, impl_record, moved, tech  # noqa: E402

PROPOSED_BY = d.PROPOSED_BY
WHY = "semantic consolidation piece 5 (maintainer instruction 2026-12-14, section 4)"
DAY = d.DAY
SUPERSEDED = d.SUPERSEDED
POWER = "mech-machine-power"
MOTORS = "mech-electric-motors"

# ------------------------------------------------------------ new capability
# The functional capability the three drive records were technologies of.
NEW_CAPABILITIES = [{
    "code": POWER,
    "name": "Drive machines with rotary or hydraulic power",
    "description": (
        "Matching a power source to a machine's duty (power, speed, starting load, duty cycle, "
        "mounting and enclosure) and to the supply available, and keeping it running. "
        "Technologies: electric motors (mech-electric-motors), shared engine-driven hydraulic "
        "and rotary power units (farm-shared-power-modules) and electric drive controllers "
        "(trans-electric-drive-control). Each machine that uses a drive names its own duty in "
        "its dependency."),
    "purpose": "One body of drive knowledge for pumps, saws, mills, machine tools, fans, hoists "
               "and small vehicles.",
    "requires": {"tools": [], "energy": [], "materials": [], "infrastructure": [],
                 "skills": ["safe isolation of electrical, hydraulic and mechanical energy"],
                 "knowledge": []},
    "produces": ["shaft or hydraulic power for machines"],
    "external_dependencies": [],
    "failure_modes": [
        "a drive too small for the starting load or duty cycle: it stalls, overheats or trips",
        "unexpected start-up or stored energy released while the machine is worked on",
        "entanglement at an unguarded shaft, coupling or belt"],
    "safety_critical": True, "confidence": "medium", "uncertainties": [], "resilience": {},
    "self_reproduction_fraction": None, "bootstrap_level": None,
    "routes": "from " + MOTORS,   # filled from the motor record's routes, plus the shared unit
}]
SHARED_UNIT_ROUTE = {"name": "Shared hydraulic power unit moved between machines",
                     "access": "fabricate", "implementation": "farm-shared-power-modules"}

# ------------------------------------------------------------ technologies
TECHNOLOGIES = [
    tech(MOTORS, POWER, "Electric motors: selection, protection and upkeep", "purchase", "E0",
         src=MOTORS),
    tech("farm-shared-power-modules", POWER, "Shared hydraulic and rotary power units",
         "fabricate", "E0", src="farm-shared-power-modules"),
    tech("trans-electric-drive-control", POWER, "Electric drive controllers and inverters",
         "purchase", "E0", src="trans-electric-drive-control",
         description="Motor controllers, inverters and their firmware for e-bikes, small "
                     "vehicles and machines: speed and torque control of brushless DC and "
                     "induction motors."),
    tech("store-evaporative-cooling", "store-root-cellar", "Evaporative cooling", "practice", "E0",
         src="store-evaporative-cooling"),
    tech("store-ice-and-passive-cold", "off-grid-cold-storage",
         "Ice houses and passive refrigeration", "practice", "E0",
         src="store-ice-and-passive-cold"),
    tech("trans-road-vehicle", "mob-passenger-access", "Road vehicles (car, van, pickup)",
         "purchase", "E0", src="trans-road-vehicle"),
]


def project(old, new):
    return {"project_id": (old, new)}


IMPLEMENTATIONS = {
    "pwr-ose-power-cube": moved("farm-shared-power-modules", POWER, "farm-shared-power-modules"),
    "pwr-ose-universal-rotor": moved("farm-shared-power-modules", POWER,
                                     "farm-shared-power-modules"),
    "drive-ebics": moved("trans-electric-drive-control", POWER, "trans-electric-drive-control"),
    "drive-vesc": moved("trans-electric-drive-control", POWER, "trans-electric-drive-control"),
    "elec-openinverter-stm32-sine": {
        **moved("trans-electric-drive-control", POWER, "trans-electric-drive-control"),
        **project(321, 242)},  # 321 merges into 242 (approve5.py)
    **{c: moved("store-evaporative-cooling", "store-root-cellar", "store-evaporative-cooling")
       for c in ("evap-coolveg", "evap-honeywell-cl15ae-controller", "evap-mitdlab-chamber",
                 "evap-smartcool-iot", "evap-zecc-pot-in-pot")},
    **{c: moved("store-ice-and-passive-cold", "off-grid-cold-storage", "store-ice-and-passive-cold")
       for c in ("store-cchrc-passive-fridge", "store-ice-house")},
    **{c: moved("trans-road-vehicle", "mob-passenger-access", "trans-road-vehicle")
       for c in ("veh-openinverter-ev-conversion", "veh-used-4wd", "veh-woodpecker")},
    "design-tespy": {"capability": ("store-refrigeration-design", "off-grid-cold-storage")},
    "ref-wikimed-kiwix": {"capability": ("health-offline-reference", "comms-offline-knowledge")},
    "food-pulp-it-seedling-pots": {"capability": ("food-field-crops-soil-fertility",
                                                  "food-sowing-transplanting")},
    "waste-pulp-it-pressed-pulp": {"capability": ("waste-solid-recovery", "mat-stock-preparation")},
    # The catalogue project each describes (audit 2026-12-14).
    "trac-nortracktor": project(None, 460),
    "mach-salvage-recondition": project(None, 386),
    "forge-weygers-blacksmithing": project(None, 387),
    "mach-gingery-bootstrap": project(None, 388),
    "shel-frost-protected-shallow-foundation": project(None, 389),
    "heat-masonry-heater": project(None, 390),
    "shel-passive-house-envelope": project(None, 391),
    "elec-piggott-axial-flux-turbine": project(None, 378),  # 392 and 412 merge into 378
    "ferm-lactic-fermentation": project(None, 393),
    "can-usda-tested-canning": project(None, 394),
    "elec-libresolar-mppt-2420-hc": project(103, 446),  # the design, not the collection
    "trac-ose-lifetrac": project(181, 461),             # the tractor, not the whole GVCS
}

# ------------------------------------------------------------ capability records
CAPABILITIES = {
    "mat-ceramics": {"name": ("Ceramics: clay preparation, forming and kiln firing",
                              "Make fired clay products")},
    "safety-fire-co-alarms": {"name": ("Smoke and carbon monoxide alarms",
                                       "Detect fire and carbon monoxide at home")},
    "shel-indoor-air-cleaning": {"name": ("Indoor particle filtration",
                                          "Remove smoke and fine particles from indoor air")},
    "trans-light-cargo": {"name": ("Cycling and light cargo transport",
                                   "Make short trips and move light loads locally")},
    "waste-solid-recovery": {
        "name": ("Solid waste segregation, composting and residuals",
                 "Screen and segregate waste and recovered materials"),
        "description": (
            "Separating household and farm waste, composting organic waste, recovering "
            "materials and disposing of residuals safely.",
            "Separating household, farm and workshop waste and recovered material into streams "
            "where it arises: labelled containers, a record of where material came from, and "
            "unknown items quarantined until assessed (CM-MATERIALS MAT02). Compost is under "
            "soil-amendments; hazardous items under mat-hazardous-streams; residual waste goes "
            "to the municipal service.")},
    "mob-passenger-access": {"routes": {"Private or shared car":
                                        {"implementation": "trans-road-vehicle"}}},
    "mob-goods-transport": {"routes": {"Shared vehicle": {"implementation": "trans-road-vehicle"}}},
}

# ------------------------------------------------------------ retired records
RETIRE = {
    MOTORS: SUPERSEDED + "a technology, now implementation mech-electric-motors of "
        "mech-machine-power (Drive machines with rotary or hydraulic power), which holds its "
        "routes and the duties other capabilities named. The record is kept for its history.",
    "farm-shared-power-modules": SUPERSEDED + "a technology, now implementation "
        "farm-shared-power-modules of mech-machine-power; the OSE Power Cube and Universal Rotor "
        "realise it there and its evidence was copied to them. The record is kept for its "
        "history and evidence.",
    "trans-electric-drive-control": SUPERSEDED + "a technology, now implementation "
        "trans-electric-drive-control of mech-machine-power; its designs realise it there. The "
        "record is kept for its history.",
    "store-evaporative-cooling": SUPERSEDED + "a technology, now implementation "
        "store-evaporative-cooling of store-root-cellar (Keep produce cool and humid); its "
        "designs realise it there. The record is kept for its history.",
    "store-ice-and-passive-cold": SUPERSEDED + "a technology, now implementation "
        "store-ice-and-passive-cold of off-grid-cold-storage; its designs realise it there. The "
        "record is kept for its history.",
    "trans-road-vehicle": SUPERSEDED + "a technology, now implementation trans-road-vehicle of "
        "mob-passenger-access, named by its car route and by the shared-vehicle route of "
        "mob-goods-transport; its designs realise it. The record is kept for its history.",
    "health-offline-reference": SUPERSEDED + "a composite of offline knowledge and learning "
        "materials; the offline medical encyclopedia moved to comms-offline-knowledge with its "
        "evidence. The record is kept for its history and evidence.",
    "store-refrigeration-design": SUPERSEDED + "a design tool, not a capability; TESPy moved to "
        "off-grid-cold-storage. The record is kept for its history.",
}

# Edges touching a retired record that carry over; every other one is
# rejected with the reason given in REJECT_WHY, or "retired with it".
REPOINT = {
    ("farm-traction-earthmoving", "farm-shared-power-modules"):
        ("farm-traction-earthmoving", POWER, {}),
    ("farm-shared-power-modules", "mech-power-transmission"):
        (POWER, "mech-power-transmission",
         {"note": "couplings, shafts and drives between the power source and the machine"}),
    ("mech-electric-motors", "elec-site-distribution"): (POWER, "elec-site-distribution", {}),
    ("mech-electric-motors", "ws-electronics-repair"):
        (POWER, "ws-electronics-repair",
         {"condition": "variable-speed drive, soft starter or electric drive controller"}),
    **{(c, MOTORS): (c, POWER, {})
       for c in ("food-processing-milling-pressing", "shel-ventilation-moisture",
                 "timber-sawmilling", "water-lifting", "ws-machining")},
}
REJECT_WHY = {
    ("mech-electric-motors", "mech-power-transmission"):
        "carried over as mech-machine-power -> mech-power-transmission",
    ("farm-shared-power-modules", "mech-electric-motors"): "both are technologies of "
        "mech-machine-power now",
    ("trans-electric-drive-control", "mech-electric-motors"): "both are technologies of "
        "mech-machine-power now",
    ("trans-electric-drive-control", "ws-electronics-repair"):
        "carried over as mech-machine-power -> ws-electronics-repair",
    ("mob-goods-transport", "trans-road-vehicle"): "the shared-vehicle route of "
        "mob-goods-transport names technology trans-road-vehicle",
    ("mob-passenger-access", "trans-road-vehicle"): "trans-road-vehicle is a technology of "
        "mob-passenger-access",
    ("off-grid-cold-storage", "store-refrigeration-design"): "TESPy is an implementation of "
        "off-grid-cold-storage",
    ("health-offline-reference", "comms-offline-knowledge"): "its content is under "
        "comms-offline-knowledge",
}
NEW_EDGES = [
    # Replaces store-storage-planning -> food-field-crops-soil-fertility (approve5.py).
    {"capability": "store-storage-planning", "requires": "soil-rotation-planning",
     "kind": "benefits-from", "condition": "", "any_group": "", "phase": "",
     "note": "the crop plan says what is harvested, how much and when", "state": "INFERRED",
     "source": None, "locator": ""},
]

LINKS = [
    {"capability": POWER, "category": c, "need": None, "relevance": "supporting",
     "note": "carried from mech-electric-motors and farm-shared-power-modules",
     "state": "INFERRED"}
    for c in ("Fabrication and tools", "Autonomy and productive capability", "Energy")
]

ASSESSMENTS = {
    ("farm-shared-power-modules", "purpose", None): "farm-shared-power-modules",
    ("farm-shared-power-modules", "description", None): "farm-shared-power-modules",
    ("farm-shared-power-modules", "implementation.pwr-ose-power-cube", None): "pwr-ose-power-cube",
    ("farm-shared-power-modules", "implementation.pwr-ose-universal-rotor", None):
        "pwr-ose-universal-rotor",
    ("health-offline-reference", "implementation.ref-wikimed-kiwix", None): "ref-wikimed-kiwix",
}
# Not copied: evidence-maturity assessments (they would set supported levels
# on other records) and UNKNOWN findings about the retired records' own fields.


# ------------------------------------------------------------------ build

def consolidated(export: dict, sources: list[dict]) -> tuple[dict, list, dict, list[str]]:
    g = copy.deepcopy(export)
    problems: list[str] = []
    source_keys = {s["id"]: s["key"] for s in sources}
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}

    # New capability, from the motor record's routes.
    cap_rows = []
    for n in NEW_CAPABILITIES:
        n = copy.deepcopy(n)
        if n["code"] in caps:
            problems.append(f"capability {n['code']} already exists")
            continue
        motors = caps.get(MOTORS)
        if motors is None or motors["status"] != "candidate":
            problems.append(f"{MOTORS}: missing or decided")
            continue
        n["routes"] = [{**{k: v for k, v in r.items() if v not in (None, "")}, "implementation": MOTORS}
                       for r in motors["routes"] or []] + [SHARED_UNIT_ROUTE]
        cap_rows.append(n)
        row = copy.deepcopy(motors)
        row.update({k: v for k, v in n.items() if k != "bootstrap_level"})
        row.update({"id": None, "status": "candidate", "bootstrap": "unknown", "decided_by": None,
                    "decided_at": None, "decision_note": None})
        g["capabilities"].append(row)
        caps[n["code"]] = row

    # Technologies.
    impl_rows = []
    for t in TECHNOLOGIES:
        t = dict(t)
        src = t.pop("from")
        if t["code"] in impls:
            problems.append(f"implementation {t['code']} already exists")
            continue
        if caps.get(t["capability"], {}).get("status") not in ("candidate", "approved"):
            problems.append(f"{t['code']}: no usable capability {t['capability']}")
            continue
        c = caps.get(src)
        if c is None or c["status"] != "candidate":
            problems.append(f"{t['code']}: source record {src} missing or decided")
            continue
        t.setdefault("description", c["description"])
        t.setdefault("requires", copy.deepcopy(c["requires"] or {}))
        t.setdefault("external_dependencies", list(c["external_dependencies"] or []))
        t.setdefault("failure_modes", list(c["failure_modes"] or []))
        t.setdefault("bootstrap_level", None if c.get("bootstrap") in (None, "unknown")
                     else c["bootstrap"])
        t.setdefault("safety_critical", c["safety_critical"])
        rec = {"comparison": {}, "requires": {}, "external_dependencies": [],
               "failure_modes": [], "safety_critical": False, "licence_class": "unknown",
               "project_id": None, "technology": None, "validation": {}, **t}
        impl_rows.append(rec)
        g["implementations"].append({
            **rec, "status": "candidate", "bootstrap": rec.get("bootstrap_level") or "unknown",
            "evidence_maturity": {"claimed": rec["evidence_maturity"], "supported": None, "state": "unverified",
                                  "level": 0}})
        impls[rec["code"]] = g["implementations"][-1]
    new_codes = {t["code"] for t in TECHNOLOGIES}

    # Realisations, moves and projects.
    for code, changes in IMPLEMENTATIONS.items():
        i = impls.get(code)
        if i is None or i["status"] != "candidate":
            problems.append(f"implementation {code}: {'missing' if i is None else i['status']}; "
                            "only candidates change here")
            continue
        rec = impl_record(i, source_keys)
        for field, (old, new) in changes.items():
            if rec.get(field) != old:
                problems.append(f"implementation {code} {field} is not as written: "
                                f"{str(rec.get(field))[:60]!r}")
                continue
            rec[field] = copy.deepcopy(new)
            i[field] = copy.deepcopy(new)
        tc = rec.get("technology")
        if tc and not (tc in new_codes or (impls.get(tc) and not impls[tc].get("technology"))):
            problems.append(f"implementation {code}: technology {tc} is not a technology")
        impl_rows.append(rec)

    # Capability records.
    for code, changes in CAPABILITIES.items():
        cap = caps.get(code)
        if cap is None or cap["status"] != "candidate":
            problems.append(f"{code}: {'missing' if cap is None else cap['status']}; "
                            "only candidates change here")
            continue
        for field, change in changes.items():
            if field == "routes":
                routes = {r["name"]: r for r in cap.get("routes") or []}
                for name, new in change.items():
                    if name not in routes:
                        problems.append(f"{code}: no route {name!r}")
                    elif routes[name].get("implementation"):
                        problems.append(f"{code} route {name!r} already names "
                                        f"{routes[name]['implementation']}")
                    else:
                        routes[name].update(new)
                continue
            old, new = change
            if cap.get(field) != old:
                problems.append(f"{code} {field} is not as written: {str(cap.get(field))[:60]!r}")
                continue
            cap[field] = copy.deepcopy(new)
        cap_rows.append(corrections._cap_record(cap))

    # Retired records: nothing usable may stay on them, and no map names them.
    for code in RETIRE:
        c = caps.get(code)
        if c is None or c["status"] != "candidate":
            problems.append(f"retire {code}: {'missing' if c is None else c['status']}")
            continue
        left = [i["code"] for i in g["implementations"] if i["capability"] == code
                and i["status"] != "rejected"]
        if left:
            problems.append(f"retire {code}: implementations still on it: {left}")
        for n in g["needs"]:
            if f'"{code}"' in json.dumps(n.get("map") or {}):
                problems.append(f"retire {code}: named in map {n['map'].get('key')}")

    # Edges.
    reject_edges, deps = [], []
    existing = {(x["capability"], x["requires"]) for x in g["dependencies"]}
    for x in list(g["dependencies"]):
        key = (x["capability"], x["requires"])
        if not (set(key) & set(RETIRE)):
            continue
        if key in REPOINT:
            cap_, req, over = REPOINT[key]
            if (cap_, req) in existing:
                problems.append(f"repoint {key}: {cap_} -> {req} already exists")
            else:
                new = {k: x.get(k) for k in corrections.DEP_FIELDS}
                new.update({"capability": cap_, "requires": req, **over})
                deps.append(new)
                g["dependencies"].append(new)
                existing.add((cap_, req))
            why = f"carried over to {cap_} -> {req}"
        else:
            why = REJECT_WHY.get(key, "retired with it")
        gone = sorted(set(key) & set(RETIRE))[0]
        reject_edges.append({"capability": key[0], "requires": key[1],
                             "note": f"{gone} retired {DAY} (semantic consolidation): {why}."})
        g["dependencies"].remove(x)
    for key in list(REPOINT) + list(REJECT_WHY):
        if not any(e["capability"] == key[0] and e["requires"] == key[1] for e in reject_edges):
            problems.append(f"edge {key}: no such active edge")
    for x in NEW_EDGES:
        if (x["capability"], x["requires"]) in existing:
            problems.append(f"edge {x['capability']} -> {x['requires']} already exists")
        deps.append(dict(x))
        g["dependencies"].append(dict(x))

    # Links.
    for x in LINKS:
        if any(y["capability"] == x["capability"] and y["need"] == x["need"]
               and y["category"] == x["category"] for y in g["links"]):
            problems.append(f"link {x['capability']} -> {x['category']} already exists")
        g["links"].append({**x, "source": None, "locator": ""})
    g["links"] = [x for x in g["links"] if x["capability"] not in RETIRE]

    # Assessments.
    assessments = []
    for (subject, attribute, source), target in ASSESSMENTS.items():
        hit = [a for a in g["assessments"] if a["subject"] == subject
               and a["attribute"] == attribute and (source is None or a["source"] == source)]
        if len(hit) != 1:
            problems.append(f"assessment {subject} {attribute}: {len(hit)} found")
            continue
        a = hit[0]
        basis = (f"Carried from the assessment of capability {subject} by {a['assessor']} "
                 f"({DAY}, semantic consolidation). {a.get('basis') or ''}").strip()
        new = {"subject_type": "implementation", "subject": target, "attribute": attribute,
               "value": a["value"], "state": a["state"], "source": a["source"],
               "locator": a.get("locator") or "", "excerpt": (a.get("excerpt") or "")[:300],
               "basis": basis[:1000]}
        assessments.append(new)
        g["assessments"].append({**new, "assessor": PROPOSED_BY})

    for code in RETIRE:
        if code in caps:
            caps[code]["status"] = "rejected"
    g["capabilities"] = [c for c in g["capabilities"] if c["status"] != "rejected"]

    updates = [{"origin": "maintainer", "proposed_by": PROPOSED_BY,
                "summary": f"{WHY}: technologies, realisations, capability records, links, "
                           "dependencies and evidence",
                "capabilities": cap_rows, "links": [dict(x) for x in LINKS],
                "dependencies": deps, "implementations": impl_rows,
                "assessments": assessments}]
    decisions = {"reject_edges": reject_edges,
                 "retire": [{"capability": c, "note": n} for c, n in RETIRE.items()],
                 "new_capabilities": [n["code"] for n in NEW_CAPABILITIES]}
    return g, updates, decisions, problems


# --------------------------------------------------------------- rollback

def rollback(export: dict, updates: list[dict], decisions: dict, sources: list[dict]) -> dict:
    new = set(decisions["new_capabilities"])
    known = [{**u, "capabilities": [c for c in u.get("capabilities", []) if c["code"] not in new]}
             for u in updates]
    rb = d.rollback(export, known, {**decisions, "reopen": []}, sources)
    rb["reject"]["capabilities"] = sorted(new)
    rb["note"] = "Copied assessments stay (claims on the records, with their basis)."
    return rb


def post_rollback(api: str, rb: dict) -> None:
    by, note = f"{PROPOSED_BY} (rollback)", f"rollback of {WHY}"
    d.post_rollback(api, rb)
    ids = {c["code"]: c["id"] for c in apply_qa.call(api, "GET", "/graph/capabilities")}
    for code in rb["reject"].get("capabilities", []):
        print("reject", code, apply_qa.call(api, "POST", f"/graph/capabilities/{ids[code]}/decision",
                                            {"decision": "rejected", "note": note,
                                             "decided_by": by})["status"])


# ------------------------------------------------------------------- post

def post(api: str, export: dict, updates: list[dict], decisions: dict) -> list[str]:
    return d.post(api, export, updates, {**decisions, "reopen": []})


def main(argv):
    if argv[1] == "--rollback":
        post_rollback(argv[3].rstrip("/"), json.loads(Path(argv[2]).read_text()))
        return 0
    export = json.loads(Path(argv[1]).read_text())
    sources = json.loads(Path(argv[2]).read_text())
    tasks = json.loads(Path(argv[3]).read_text())
    tasks = tasks if isinstance(tasks, list) else tasks.get("tasks", [])
    out = Path(argv[4])
    out.mkdir(parents=True, exist_ok=True)
    g, updates, decisions, problems = consolidated(export, sources)
    before = mapqa.run(export, tasks)
    res = mapqa.run(g, tasks)
    (out / "updates.json").write_text(json.dumps(updates, indent=1, ensure_ascii=False))
    (out / "decisions.json").write_text(json.dumps(decisions, indent=1, ensure_ascii=False))
    (out / "payload.json").write_text(json.dumps(
        {"updates": updates, "tasks": [], "decided_by": PROPOSED_BY}, ensure_ascii=False))
    (out / "consolidated-export.json").write_text(json.dumps(g, ensure_ascii=False))
    (out / "rollback.json").write_text(json.dumps(rollback(export, updates, decisions, sources),
                                                  ensure_ascii=False))
    u = updates[0]
    print(json.dumps({"new capabilities": len(NEW_CAPABILITIES), "technologies": len(TECHNOLOGIES),
                      "implementations": len(u["implementations"]),
                      "capabilities": len(u["capabilities"]), "new edges": len(u["dependencies"]),
                      "edges rejected": len(decisions["reject_edges"]),
                      "retired": len(decisions["retire"]), "assessments": len(u["assessments"]),
                      "before": before["summary"]["by_check"],
                      "after": res["summary"]["by_check"]}, indent=1))
    old = {(f["check"], f["record"], f["observed"]) for f in before["findings"]}
    for f in res["findings"]:
        if (f["check"], f["record"], f["observed"]) not in old:
            print(" new:", f["severity"], f["check"], f["record"], "|", f["observed"])
    if apply_qa.private_names(json.dumps(updates, ensure_ascii=False)):
        problems.append("a private place name is in the payload (country level only)")
    problems += [f"{f['check']}: {f['record']}: {f['observed']}" for f in res["findings"]
                 if f["severity"] in ("error", "warning")]
    if g.get("problems"):
        problems += [f"export problem: {p}" for p in g["problems"]]
    if problems:
        print("PROBLEMS:")
        for x in problems:
            print(" -", x)
        return 1
    if "--post" in argv:
        skipped = post(argv[argv.index("--post") + 1].rstrip("/"), export, updates, decisions)
        if skipped:
            print("SKIPPED:")
            for s in skipped:
                print(" -", s)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
