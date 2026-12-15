"""Country-neutral purpose for health-tick-borne-disease-prevention, with the
two hazards carried from 2026-12-14 (alpha-gal, range expansion), under the
controlling instruction (2026-12-15, phase 1). The record is reopened,
updated and re-approved on the independent review it already had.

    p1_tick.py API OUT/ [--apply]
    p1_tick.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

CODE = "health-tick-borne-disease-prevention"
PURPOSE = "Prevent tick-borne infection where ticks carry Lyme disease or tick-borne encephalitis."
HAZARDS = [
    "Alpha-gal syndrome: a delayed allergy to red meat after tick bites.",
    "Tick range and season are expanding with warmer winters, so risk areas and months change.",
]
BY = "maintainer (controlling instruction 2026-12-15; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), phase 1 2026-12-15"
NOTE = ("Purpose made country-neutral (controlling instruction 2026-12-15); alpha-gal and "
        "range-expansion hazards added. Covers the validity and scope of the function only.")


def main(argv):
    if argv[1] == "--rollback":
        out, api = argv[2], argv[3].rstrip("/")
        pre = json.load(open(os.path.join(out, "tick-pre.json")))
        cc.call(api, "POST", f"/graph/capabilities/{pre['id']}/decision",
                {"decision": "candidate", "note": "rollback of 2026-12-15 purpose edit", "decided_by": BY})
        cc.call(api, "POST", "/graph/updates", {
            "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
            "summary": "rollback: tick-borne purpose 2026-12-15", "capabilities": [cc.cap_record(pre)]})
        cc.call(api, "POST", f"/graph/capabilities/{pre['id']}/decision",
                {"decision": "approved", "note": pre.get("decision_note") or "", "decided_by": pre["decided_by"],
                 "independent_check": pre["independent_check"]})
        return 0
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    caps = {c["code"]: c for c in cc.call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    c = caps[CODE]
    assert c["status"] == "approved" and c.get("independent_check"), c["status"]
    json.dump(c, open(os.path.join(out, "tick-pre.json"), "w"))
    rec = cc.cap_record(c)
    rec["purpose"] = PURPOSE
    rec["failure_modes"] = (rec.get("failure_modes") or []) + [
        h for h in HAZARDS if h not in (rec.get("failure_modes") or [])]
    print("purpose:", c["purpose"], "->", PURPOSE)
    print("failure modes:", len(c.get("failure_modes") or []), "->", len(rec["failure_modes"]))
    print("check kept:", c["independent_check"][:120])
    if "--apply" not in argv:
        return 0
    cc.call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
            {"decision": "candidate", "note": "reopened to make the purpose country-neutral",
             "decided_by": BY})
    r = cc.call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "tick-borne prevention: country-neutral purpose, two hazards",
        "capabilities": [rec]})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    if r["skipped"]:
        return 3
    cc.call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
            {"decision": "approved", "note": NOTE + cc.previous(c), "decided_by": BY,
             "independent_check": c["independent_check"]})
    print("re-approved")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
