"""The eight technologies c2_reviews.py held because their reviews dispute the
safety-critical flag (update 463), decided by the maintainer on 2026-12-18:

  SAFETY    marked safety-critical, left candidate; reviewed again at the new
            revision (c2b_queue.py), since a safety-critical approval needs a
            review at the current revision.
  APPROVE   not safety-critical: approved, naming the review whose sourced
            maturity and hazards update 463 applied.

    c2b_safety.py API OUT/ [--apply]
    c2b_safety.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cc = _load("cc", "2026-12-14-capability-approval/capcorrect.py")
call, impl_record = cc.call, cc.impl_record
PROPOSER = "Claude Code (claude-opus-5-5), safety flags decided by the maintainer, 2026-12-18"
BY = "maintainer (decision 2026-12-18 on the held safety flags; applied by Claude Code)"
SCOPE = ("Covers the technology record: what it is, its maturity as the independent review "
         "sourced it, and its failure modes. It approves no design, and maturity is not physical "
         "validation by Applied Commons. Not safety-critical (maintainer decision 2026-12-18).")
# code: (review id, job, maturity applied, hazards added) from update 463 (c2_reviews.py plan)
SAFETY = {"cold-absorption": (202, 1821, "E4", 8), "cold-solar-adsorption": (199, 1822, "E4", 6),
          "cold-vapour-compression": (204, 1824, "E5", 9), "dry-solar-drying": (235, 1841, "E4", 5)}
APPROVE = {"clo-pattern-sewing": (201, 1820, "E4", 5), "exc-prepaid-tokens": (233, 1854, "E4", 6),
           "fa-first-aid-practice": (237, 1855, "E4", 6),
           "food-growing-environment-control": (244, 1860, "E5", 7)}


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = []
    for code, (_, _, m, _) in {**SAFETY, **APPROVE}.items():
        i = impls.get(code)
        if not i or i["status"] != "candidate" or i["safety_critical"]:
            problems.append(f"{code} is {i and (i['status'], i['safety_critical'])}")
        elif (i.get("evidence_maturity") or {}).get("claimed") != m:
            problems.append(f"{code} maturity is not {m}: update 463 not applied?")
    for code in APPROVE:
        if caps[impls[code]["capability"]]["status"] != "approved":
            problems.append(f"{code}: capability {impls[code]['capability']} is not approved")
    print("safety-critical", list(SAFETY), "| approve", list(APPROVE))
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    rows = []
    for code in SAFETY:
        rec = impl_record(impls[code], source_keys)
        rec["kind"], rec["parent"], rec["safety_critical"] = "technology", impls[code].get("parent"), True
        rows.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "safety-critical: absorption, solar adsorption and vapour-compression "
                   "refrigeration, and solar food drying (maintainer decision 2026-12-18)",
        "implementations": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    done = {"update": r["update_id"], "approved": [], "refused": []}
    for code, (review, job, m, n) in APPROVE.items():
        try:
            call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision", {
                "decision": "approved", "note": SCOPE, "decided_by": BY,
                "independent_check": (f"graph-review {review} (job {job}) recommended revise; "
                                      f"applied in update 463: maturity {m} as it sourced, the {n} "
                                      "hazards it listed added to the failure modes")})
            done["approved"].append(code)
        except urllib.error.HTTPError as e:
            done["refused"].append((code, e.code, e.read().decode()[:300]))
    json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("approved", done["approved"], "| refused", done["refused"])
    return 0 if not (r["skipped"] or done["refused"]) else 3


def rollback(out, api):
    pre = {i["code"]: i for i in json.load(open(os.path.join(out, "pre.json")))["implementations"]}
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    for code in APPROVE:
        if now[code]["status"] != "candidate":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "candidate", "decided_by": BY + " (rollback)",
                  "note": "Rollback of c2b_safety.py."})
    rows = []
    for code in SAFETY:
        rec = impl_record(pre[code], source_keys)
        rec["kind"], rec["parent"] = "technology", pre[code].get("parent")
        rows.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: safety flags 2026-12-18", "implementations": rows})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
