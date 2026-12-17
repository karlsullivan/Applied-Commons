"""Correct the Afridev design (phase 4, 2026-12-17). It read "made by licensed
manufacturers" at B4-B5. RWSN: "The Afridev Pump is a public domain pump
defined by RWSN specifications"; "All steel parts of this pump have a
potential for local manufacturing"; the down-hole parts need companies "who
manufacture PVC-U pipes and have the knowledge of processing engineering
plastics", and "Tooling cost are high".
https://www.rural-water-supply.net/en/implementation/public-domain-handpumps/afridev

    p4_afridev.py API OUT/ [--apply]
    p4_afridev.py --rollback OUT/ API"""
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
CODE = "afridev-hand-pump"
BY = "maintainer (phase 4 go-ahead 2026-12-17; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), phase 4 Afridev correction 2026-12-17"
WHY = "RWSN Afridev page: public-domain specification; steel parts made locally, plastic down-hole parts need specialist tooling"
FIX = {
    "description": "A village-level operation and maintenance (VLOM) piston hand pump defined by public-domain "
                   "RWSN specifications. Its galvanised steel parts can be made locally; the plastic down-hole "
                   "parts need specialist tooling, so few manufacturers make them.",
    "bootstrap_level": "B3-B5",
    "licence_class": "open",
    "external_dependencies": ["PVC-U rising main and cylinder pipe",
                              "plastic down-hole parts from specialist manufacturers",
                              "spare parts supply chain"],
    "comparison": {"capital": "medium",
                   "repairability": "designed for village-level repair with spares",
                   "bootstrap_difficulty": "medium for the steel parts; high for the plastic down-hole parts",
                   "external_dependencies": "PVC-U pipe, moulded plastic parts, spare parts supply chain"},
}


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    i = next(x for x in g["implementations"] if x["code"] == CODE)
    json.dump(i, open(os.path.join(out, "pre.json"), "w"), default=str)
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    rec = cc.impl_record(i, source_keys)
    rec.update(FIX)
    print(json.dumps({k: rec[k] for k in FIX}, indent=1))
    if "--apply" not in argv:
        return 0
    was = i["status"]
    if was == "approved":
        call(api, "POST", f"/graph/implementations/{i['id']}/decision",
             {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY} for a correction." + cc.previous(i)})
    r = call(api, "POST", "/graph/updates", {"origin": "maintainer", "proposed_by": PROPOSER,
                                             "summary": f"Afridev design corrected: {WHY}", "implementations": [rec]})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"], "| quarantined", r.get("quarantined"))
    if was == "approved":
        call(api, "POST", f"/graph/implementations/{i['id']}/decision", {
            "decision": "approved", "decided_by": BY, "independent_check": i.get("independent_check") or "",
            "note": (f"Approved again {DAY}, corrected: public-domain specification, B3-B5, plastic down-hole parts "
                     f"from specialist manufacturers ({WHY}; update {r['update_id']})." + cc.previous(i))[:2000]})
    after = next(x for x in call(api, "GET", "/graph/export?candidates=true")["implementations"] if x["code"] == CODE)
    json.dump({"update": r["update_id"], "status": was}, open(os.path.join(out, "done.json"), "w"))
    print(after["status"], after["bootstrap"], after["licence_class"], after["description"][:80])
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    i = json.load(open(os.path.join(out, "pre.json")))
    by = BY + " (rollback)"
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    call(api, "POST", f"/graph/implementations/{i['id']}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {"origin": "maintainer", "proposed_by": by, "summary": "rollback: Afridev correction",
                                             "implementations": [cc.impl_record(i, source_keys)]})
    call(api, "POST", f"/graph/implementations/{i['id']}/decision",
         {"decision": i["status"], "decided_by": i["decided_by"], "note": i.get("decision_note") or "",
          "independent_check": i.get("independent_check") or ""})
    print("rollback update", r["update_id"], r["counts"], r["skipped"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
