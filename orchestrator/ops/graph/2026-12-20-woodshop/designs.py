"""Woodshop discovery candidates (jobs 2100-2106, 2026-12-19) resolved to
designs, the designs to technologies, the technologies to capabilities, as
phase 4 did for the catalogue (2026-12-17-phase4/p4_designs.py). A project
with a design is assessed; one without is not.

Projects that are knowledge, not designs, are listed for the technical
library and left unlinked. A missing relationship is better than a wrong one.

    designs.py API OUT/ [--apply]
    designs.py --rollback OUT/ API"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "p4", os.path.join(HERE, "..", "2026-12-17-phase4", "p4_designs.py"))
p4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p4)
call, first_sentence = p4.call, p4.first_sentence

DAY = "2026-12-20"
BY = "maintainer (go-ahead 2026-12-20; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), woodshop designs 2026-12-20"
WHY = "woodshop workstream: discovered projects resolve to designs, technologies and capabilities"

# code: (capability, name, description, pathway, safety_critical)
NEW_TECH = {
    "ws-edge-tool-sharpening": ("ws-tool-sharpening", "Grinding and honing edge tools", "Chisels, plane irons, knives and axes ground to their bevel on a wet grindstone or slow wheel, then honed on oil or water stones and stropped. A jig holds the bevel angle.", "practice", False),
    "ws-saw-sharpening": ("ws-tool-sharpening", "Saw jointing, setting and filing", "Hand-saw teeth jointed level, set alternately with a saw set or setting block, and filed to rip or crosscut shape with the saw held in a saw vice.", "practice", False),
    "ws-dust-extraction": ("ws-safe-workspace", "Workshop dust extraction", "Hoods at each machine and ducting carry dust and chips to a cyclone separator and fine filter, with the fan after the separator. Cuts exposure to fine wood dust, a carcinogen, and the fire and explosion risk from settled dust.", "fabricate", True),
    "ws-farm-shop-buildings": ("ws-safe-workspace", "Farm shop buildings from plan services", "Farm workshop and machine-shed buildings from extension plan services: clear span, wide doors, heating, lighting and a tool-wall layout, drawn for regional snow and wind loads. Each plan needs a structural check against local loads.", "fabricate", True),
    "ws-timber-workbenches": ("ws-work-holding", "Timber workbenches, vices and sawhorses", "Heavy timber benches (Roubo, Scandinavian, trestle, torsion-box) with leg, tail or Moxon vices, holdfasts and dogs, and sawhorses, that hold work at working height for sawing, planing, chopping and assembly.", "fabricate", False),
    "ws-digital-readouts": ("ws-metrology", "Digital readouts and measurement logging", "Capacitive or optical linear scales and digital dial indicators read by a microcontroller, to show position on a machine or log measurements to a computer.", "fabricate", False),
    "ws-fixed-gauges": ("ws-metrology", "Fixed limit gauges", "Gauges that check a feature against its limit without reading a scale: thread, gap, radius and go/no-go plug gauges, bought hardened or printed and cut for non-critical checks.", "fabricate", False),
    "ws-green-woodworking": ("ws-woodworking", "Green woodworking (riving and shaving)", "Freshly felled wood split along the grain with a froe and riving brake, then shaped with a drawknife on a shaving horse before it dries. Makes shingles, handles, chair parts and pegs from local logs with hand tools.", "practice", False),
}

F, O, P = "fabricate", "other", "practice"
OP, SA, UN = "open", "share-alike", "unknown"

# project id: (technology, design code, design name, pathway, licence class)
DESIGNS = {
    537: ("ws-green-woodworking", "wood-riven-shingles-men", "Hand-split wooden shingles (Mother Earth News)", P, UN),
    539: ("timber-mechanised-sawmilling", "saw-ibuildit-band-mill", "Quick and dirty band saw mill (ibuildit.ca)", F, UN),
    540: ("timber-chainsaw-frame-milling", "saw-wooden-chainsaw-mill", "Wooden chainsaw mill (Instructables)", F, UN),
    545: ("ws-saw-sharpening", "sharp-zerbe-saw-setting-block", "Saw-setting block and saw clamps (Zerbe, Carpentry for Boys)", F, OP),
    549: ("ws-edge-tool-sharpening", "sharp-unimap-knife-jig", "Jig-based knife sharpener (UniMAP 2025)", F, UN),
    559: ("ws-dust-extraction", "dust-pentz-cyclone", "Two-stage cyclone dust collector (Pentz)", F, UN),
    560: ("ws-farm-shop-buildings", "shop-cps-9912-machinery-storage", "Machinery storage building (Canada Plan Service 99.12)", F, UN),
    564: ("ws-farm-shop-buildings", "shop-ndsu-741-repair-shop", "Farm repair shop 32x64 with floor heat (NDSU ND 741-1-5)", F, UN),
    565: ("ws-farm-shop-buildings", "shop-lsu-agcenter-plans", "Farm shop and bench plans (LSU AgCenter)", F, UN),
    593: ("ws-farm-shop-buildings", "shop-ndsu-farm-shop-plans", "Farm shop and machine storage plans (NDSU)", F, UN),
    563: ("ws-timber-workbenches", "bench-kreg-workbench-plans", "Kreg workbench plans", F, UN),
    574: ("ws-timber-workbenches", "bench-swingley-roubo", "Cheap, sturdy Roubo-style workbench (Swingley)", F, UN),
    576: ("ws-timber-workbenches", "bench-craigin-sawhorse-workbench", "Sawhorse and workbench (Craigin, A Boy's Workshop, 1884)", F, OP),
    577: ("ws-timber-workbenches", "bench-jcc-sliding-moxon-vise", "Sliding Moxon vise (JaysCustomCreations)", F, UN),
    578: ("ws-timber-workbenches", "bench-cht-moxon-vise", "Moxon vise (Classic Hand Tools)", F, UN),
    579: ("ws-timber-workbenches", "bench-scandinavian-rainford", "Scandinavian workbench (Rainford, Popular Woodworking)", F, UN),
    581: ("ws-timber-workbenches", "bench-benchcrafted-split-top-roubo", "Split-top Roubo bench (Benchcrafted)", F, UN),
    582: ("ws-digital-readouts", "meas-open-linear-scale", "open-linear-scale capacitive encoder", F, OP),
    584: ("ws-digital-readouts", "meas-digi-spherometer", "digi-spherometer", F, SA),
    585: ("ws-digital-readouts", "meas-dialindicator-reader", "DialIndicator reader (dave-herbert)", F, SA),
    586: ("ws-digital-readouts", "meas-dial-indicator-to-serial", "dialIndicatorToSerial logger firmware", O, OP),
    583: ("ws-fixed-gauges", "gauge-acme-thread-set", "Acme thread gauge set (jeffthompson)", F, SA),
}

# Descriptions written here where the project summary is cut off or carries
# personal details.
DESC = {
    545: "Chapter II of J. S. Zerbe's Carpentry for Boys (public domain, Gutenberg #20763): a "
         "buildable saw-setting block, homemade saw clamps for filing in a vice, and rip and "
         "crosscut filing angles.",
    574: "A free, documented Roubo-style trestle workbench by Christopher Swingley (2001), with a "
         "cut list and mortise-and-tenon construction notes.",
}

# Knowledge and guidance, not designs: listed for the technical library.
LIBRARY = [538, 543, 544, 546, 547, 548, 550, 561, 562, 566, 575, 587, 588, 589, 590, 592, 594,
           595, 596, 597]
# Linked by the discovery scan itself.
ALREADY = [535, 536, 541, 542]


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    live = {k: v for k, v in impls.items() if v["status"] != "rejected"}
    linked = {i["project_id"] for i in live.values() if i.get("project_id")}
    projects = {p["id"]: p for p in call(api, "GET", "/projects?limit=2000")}
    problems = []

    listed = list(DESIGNS) + LIBRARY + ALREADY
    dupes = sorted({p for p in listed if listed.count(p) > 1})
    if dupes:
        problems.append(f"projects listed twice: {dupes}")
    stored = {pid for pid, d in DESIGNS.items()  # by an earlier run
              if live.get(d[1], {}).get("project_id") == pid and live[d[1]]["technology"] == d[0]}
    for pid in list(DESIGNS) + LIBRARY:
        if pid not in projects:
            problems.append(f"project {pid} not found")
        elif pid in stored:
            continue
        elif pid in linked:
            problems.append(f"project {pid} already has an implementation")
        elif projects[pid]["status"] != "candidate":
            problems.append(f"project {pid} is {projects[pid]['status']}")
    for pid in ALREADY:
        if pid not in linked:
            problems.append(f"project {pid} has no implementation")
    new_tech = {c: v for c, v in NEW_TECH.items() if c not in live or live[c]["kind"] != "technology"}
    for code, (cap, *_r) in new_tech.items():
        if code in impls:
            problems.append(f"new technology {code} already exists")
        if caps.get(cap, {}).get("status") != "approved":
            problems.append(f"{code}: capability {cap} is {caps.get(cap, {}).get('status')}")
    techs = {c: i for c, i in live.items() if not i.get("technology")}
    codes = set()
    for pid, (tech, code, name, pathway, lic) in DESIGNS.items():
        if pid in stored:
            continue
        if tech not in NEW_TECH and tech not in techs:
            problems.append(f"{pid}: {tech} is not a live technology")
        if code in impls or code in NEW_TECH or code in codes:
            problems.append(f"{pid}: code {code} already used")
        codes.add(code)
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,79}$", code):
            problems.append(f"{pid}: bad code {code}")

    def tech_cap(tech):
        return NEW_TECH[tech][0] if tech in NEW_TECH else techs[tech]["capability"]

    def tech_safety(tech):
        return NEW_TECH[tech][4] if tech in NEW_TECH else bool(techs[tech].get("safety_critical"))

    records = []
    for pid, (tech, code, name, pathway, lic) in sorted(DESIGNS.items()):
        if problems:
            break
        if pid in stored:
            continue
        p = call(api, "GET", f"/projects/{pid}/record")["project"]
        cap = tech_cap(tech)
        desc = f"{DESC.get(pid) or first_sentence(p.get('summary'))} (discovered project {pid})"
        records.append({"code": code, "kind": "design", "capability": cap, "technology": tech, "name": name,
                        "description": desc, "pathway": pathway, "role": "candidate_implementation",
                        "project_id": pid, "licence_class": lic,
                        "safety_critical": tech_safety(tech) or bool(caps[cap].get("safety_critical"))})

    lines = [f"new technologies {len(new_tech)} of {len(NEW_TECH)} | designs {len(records)} of "
             f"{len(DESIGNS)} (stored earlier {sorted(stored)}) | library {len(LIBRARY)} | "
             f"already linked {len(ALREADY)}"]
    by_tech = {}
    for r in records:
        by_tech.setdefault(r["technology"], []).append(r)
    for tech in sorted(by_tech, key=lambda t: (tech_cap(t), t)):
        mark = "NEW" if tech in NEW_TECH else "   "
        lines.append(f"{mark} {tech_cap(tech)} / {tech}")
        for r in by_tech[tech]:
            sc = " SAFETY" if r["safety_critical"] else ""
            lines.append(f"      {r['project_id']:>4} {r['code']} | {r['name']} | {r['pathway']} | "
                         f"{r['licence_class']}{sc}")
            lines.append(f"           {r['description']}")
    lines.append("")
    lines.append("LIBRARY: " + "; ".join(f"{p} {projects[p]['name']}" for p in LIBRARY if p in projects))
    open(os.path.join(out, "plan.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines) if "--show" in argv else lines[0])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0

    new = [{"code": c, "kind": "technology", "capability": cap, "name": n, "description": d,
            "pathway": pw, "role": "candidate_implementation", "safety_critical": sc}
           for c, (cap, n, d, pw, sc) in new_tech.items()]
    r1 = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: new candidate technologies",
        "implementations": new})
    print("update", r1["update_id"], r1["counts"], "| skipped", r1["skipped"], "| quarantined", r1.get("quarantined"))
    if r1["skipped"]:
        return 3
    r2 = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: designs for discovered projects",
        "implementations": records})
    print("update", r2["update_id"], r2["counts"], "| skipped", r2["skipped"], "| quarantined", r2.get("quarantined"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"updates": [r1["update_id"], r2["update_id"]], "technologies": list(new_tech),
               "designs": [r["code"] for r in records]}, open(os.path.join(out, "done.json"), "w"), indent=1)
    alive = [i for i in after["implementations"] if i["status"] != "rejected"]
    now_linked = {i["project_id"] for i in alive if i.get("project_id")}
    print("revision", after["graph_revision"], "| problems", after["problems"],
          "| designs linked", len(set(DESIGNS) & now_linked), "of", len(DESIGNS))
    return 0 if not (r1["skipped"] or r2["skipped"]) else 3


def rollback(out, api):
    done = json.load(open(os.path.join(out, "done.json")))
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    by = BY + " (rollback)"
    for code in done["designs"] + done["technologies"]:
        if code in now and now[code]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": f"rollback of woodshop designs {DAY}"})
    print("rejected", len(done["designs"]), "designs and", len(done["technologies"]), "technologies; updates", done["updates"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
