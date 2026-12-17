"""Phase 4 step 2 follow-up (maintainer, 2026-12-17): the catalogue projects
no capability fits (p4_designs.NO_FIT) are held in one bucket: a 'park'
steer whose note names the group. Clinical equipment is not needed for now.
Clearing the steer and restoring the status releases a project.

    p4_park.py API OUT/ [--apply]
    p4_park.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("d", os.path.join(HERE, "p4_designs.py"))
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
call = d.call

CLINICAL = next(k for k in d.NO_FIT if k.startswith("clinical devices"))


def note(group):
    if group == CLINICAL:
        return ("Clinical equipment and health-system software: not needed for now "
                "(maintainer, 2026-12-17).")
    return f"No capability fits yet (phase 4, 2026-12-17): {group}. Held until a capability needs it."


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    pre, problems = {}, []
    for group, pids in d.NO_FIT.items():
        for pid in pids:
            p = call(api, "GET", f"/projects/{pid}/record")["project"]
            pre[pid] = {"status": p["status"], "steer": p.get("steer"), "steer_note": p.get("steer_note"),
                        "group": group}
            if p.get("steer"):
                problems.append(f"{pid} already has steer {p['steer']}: {p.get('steer_note')}")
    json.dump(pre, open(os.path.join(out, "pre.json"), "w"), indent=1)
    counts = {}
    for v in pre.values():
        counts[v["status"]] = counts.get(v["status"], 0) + 1
    print("projects", len(pre), "| by status", counts)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    for pid, v in pre.items():
        call(api, "POST", f"/projects/{pid}/steer", {"steer": "park", "note": note(v["group"])})
    print("steered", len(pre))
    return 0


def rollback(out, api):
    pre = json.load(open(os.path.join(out, "pre.json")))
    for pid, v in pre.items():
        call(api, "POST", f"/projects/{pid}/steer", {"steer": v["steer"], "note": v["steer_note"]})
        call(api, "POST", f"/projects/{pid}/status", {"status": v["status"]})
    print("restored", len(pre))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
