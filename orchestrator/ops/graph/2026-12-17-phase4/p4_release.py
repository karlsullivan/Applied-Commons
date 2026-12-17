"""Phase 4 step 4 (controlling instruction 2026-12-15, section 9): release the
parked projects that have a design, for research and reassessment only. A
'release' steer makes each a candidate again; it is reassessed against its
design's capability and the maps that use it, then admitted, researched and
reviewed afresh like any candidate (software behind physical designs).
Release approves no engineering, safety, licence, performance or suitability.

Glia (26), Baby Buddy (17) and PAROL6 (156) have no capability to research
against and stay in the no-fit bucket (p4_park.py) until the maintainer
decides. The OSE rocket mass heater design on project 256 is rejected: the
OSE page documents a cookstove.

    p4_release.py API OUT/ [--apply]
    p4_release.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("d", os.path.join(HERE, "p4_designs.py"))
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
call = d.call

RELEASE = {
    1: "cooperative purchasing and selling",
    59: "building thermal engineering",
    145: "ceramic drinking-water filtration",
    146: "water filtration",
    158: "intensive crop cultivation",
    159: "environmental monitoring and control",
    177: "poultry housing",
    178: "post-harvest cleaning",
    179: "machine power and hydraulics",
    180: "rotating machinery and mechanical transmission",
    256: "cooking (the OSE page documents a cookstove)",
}
HELD = {17: "infant care and monitoring", 26: "protective equipment",
        156: "manufacturing automation"}
REJECT = {"heat-rocket-mass-heater-ose": (
    "The OSE Rocket Stove page documents a cookstove; its rocket mass heater link "
    "is a page that does not exist (checked 2026-12-17). Phase 4 step 4, maintainer.")}


def note(pid):
    return (f"Released for research and reassessment (controlling instruction section 9, "
            f"2026-12-17): {RELEASE[pid]}. Approves no engineering, safety, licence, "
            f"performance or suitability.")


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    impls = {i["code"]: i for i in g["implementations"]}
    maps = {}
    for n in g["needs"]:
        if n["status"] == "approved" and n.get("map"):
            for node in n["map"].get("nodes") or []:
                maps.setdefault(node.get("capability"), []).append(n["code"])
    pre, problems = {"projects": {}, "rejected": {}}, []
    for pid in RELEASE:
        p = call(api, "GET", f"/projects/{pid}/record")["project"]
        designs = [i for i in impls.values() if i.get("project_id") == pid
                   and i["status"] != "rejected" and i["code"] not in REJECT]
        pre["projects"][pid] = {"status": p["status"], "steer": p.get("steer"),
                                "steer_note": p.get("steer_note")}
        if p["status"] != "parked" or p.get("steer"):
            problems.append(f"{pid} is {p['status']} with steer {p.get('steer')}")
        if not designs:
            problems.append(f"{pid} has no design")
        for i in designs:
            print(f"{pid:>4} {p['name'][:40]:40} {i['code']} > {i.get('technology')} > "
                  f"{i['capability']} [{i['status']}] maps: {','.join(maps.get(i['capability'], [])) or 'none approved'}")
    for code in REJECT:
        if code not in impls or impls[code]["status"] == "rejected":
            problems.append(f"{code} not found or already rejected")
        else:
            pre["rejected"][code] = {"id": impls[code]["id"], "status": impls[code]["status"]}
    for pid, why in HELD.items():
        p = call(api, "GET", f"/projects/{pid}/record")["project"]
        print(f"held {pid} {p['name'][:40]} ({why}): {p['status']}, steer {p.get('steer')}")
    json.dump(pre, open(os.path.join(out, "pre.json"), "w"), indent=1)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    for code, v in pre["rejected"].items():
        call(api, "POST", f"/graph/implementations/{v['id']}/decision",
             {"decision": "rejected", "note": REJECT[code], "decided_by": d.BY})
    for pid in RELEASE:
        call(api, "POST", f"/projects/{pid}/steer", {"steer": "release", "note": note(pid)})
    print("rejected", len(pre["rejected"]), "| release steers", len(RELEASE))
    return 0


def rollback(out, api):
    """Parks the released projects again (the release decisions stay as
    history) and reopens the rejected design."""
    pre = json.load(open(os.path.join(out, "pre.json")))
    for pid, v in pre["projects"].items():
        call(api, "POST", f"/projects/{pid}/steer", {"steer": v["steer"], "note": v["steer_note"] or ""})
        call(api, "POST", f"/projects/{pid}/status", {"status": v["status"]})
    for code, v in pre["rejected"].items():
        call(api, "POST", f"/graph/implementations/{v['id']}/decision",
             {"decision": v["status"], "note": "rollback of phase 4 step 4", "decided_by": d.BY})
    print("restored", len(pre["projects"]), "projects and", len(pre["rejected"]), "designs")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
