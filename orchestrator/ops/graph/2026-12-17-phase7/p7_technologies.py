"""Phase 7 (2026-12-17): the candidate technologies the timber conversion
system (systems/timber-conversion) names that the graph lacked. Sources are the
system's; each gets an independent graph review (p7_techreview.py).

    p7_technologies.py API OUT/ [--apply]
    p7_technologies.py --rollback OUT/ API"""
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

DAY = "2026-12-17"
BY = "maintainer (phase 7 go-ahead 2026-12-17; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), phase 7 timber conversion system 2026-12-17"
WHY = "phase 7 productive systems: technologies of the timber conversion system"

# code: (capability, name, description, pathway, safety_critical)
NEW_TECH = {
    "timber-chainsaw-frame-milling": (
        "timber-sawmilling", "Chainsaw milling with a guide frame",
        "A chainsaw in a milling frame (Alaskan type) or running on a rail cuts boards from a log where it "
        "lies. Little capital and easy to move; the wide kerf turns more of the log into sawdust than a "
        "bandsaw. A frame gives straighter boards, higher recovery and safer work than freehand sawing, the "
        "most dangerous way to mill (HDRA policy brief, DFID project R8510).", "purchase", True),
    "timber-mechanised-sawmilling": (
        "timber-sawmilling", "Mechanised sawmilling",
        "Logs sawn into boards on a band or circular sawmill: static, mobile or portable. Conventional "
        "sawmills recover 42 to 60% of the log as sawn timber, average 50.8%, and less from small logs; the "
        "rest is slabs, edgings, trimmings and sawdust (FAO 1990, Forestry Paper 93, Appendix VI; Enters "
        "2001, FAO RAP 2001/16). Hazardous machinery work for trained operators.", "purchase", True),
    "timber-air-drying": (
        "timber-drying", "Air drying in stickered stacks under a roof",
        "Boards stacked on dry stickers on a raised foundation under a roof dry in the open air, with no "
        "fuel, to about 20% moisture: about 60 days for 25 mm boards stacked in early summer in southern "
        "Wisconsin, 120 or more from autumn, longer for thicker boards and colder climates. It cannot dry "
        "below the moisture the outdoor air allows (Forest Products Laboratory, Air Drying of Lumber, "
        "FPL-GTR-117, 1999).", "fabricate", False),
    "timber-visual-strength-grading": (
        "timber-grading", "Visual strength grading",
        "A trained grader assigns sawn timber to a strength grade by measuring knots, slope of grain, "
        "fissures, wane and distortion against written rules (Nordic species: INSTA 142). Without a grade, "
        "timber has no strength class for structural design.", "practice", True),
}


def main(argv):
    if argv[1:2] == ["--rollback"]:
        return rollback(argv[2], argv[3])
    api, out = argv[1], argv[2]
    os.makedirs(out, exist_ok=True)
    before = call(api, "GET", "/graph/export?candidates=true")
    json.dump(before, open(os.path.join(out, "before.json"), "w"))
    caps = {c["code"]: c for c in before["capabilities"]}
    impls = {i["code"]: i for i in before["implementations"]}
    problems = []
    for code, (cap, name, *_rest) in NEW_TECH.items():
        if code in impls:
            problems.append(f"{code}: already exists ({impls[code]['status']})")
        if caps.get(cap, {}).get("status") != "approved":
            problems.append(f"{code}: capability {cap} is not approved")
    for code, (cap, name, desc, pathway, sc) in NEW_TECH.items():
        print(f"NEW {cap} / {code} | {name} | {pathway}{' | SAFETY' if sc else ''}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    new = [{"code": c, "capability": cap, "name": n, "description": d, "pathway": pw,
            "role": "candidate_implementation", "safety_critical": sc}
           for c, (cap, n, d, pw, sc) in NEW_TECH.items()]
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": WHY, "implementations": new})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"], "| quarantined", r.get("quarantined"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"update": r["update_id"], "technologies": list(NEW_TECH)},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    live = {i["code"]: i["status"] for i in after["implementations"]}
    print("revision", after["graph_revision"], "| problems", after["problems"],
          "|", {c: live.get(c) for c in NEW_TECH})
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    done = json.load(open(os.path.join(out, "done.json")))
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    for code in done["technologies"]:
        if code in now and now[code]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": BY + " (rollback)",
                  "note": f"rollback of phase 7 technologies {DAY}"})
    print("rejected", len(done["technologies"]), "technologies; update", done["update"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
