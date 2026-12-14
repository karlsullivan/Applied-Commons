"""Routine corrections from independent graph reviews of candidate
capabilities (maintainer's delegation, 2026-12-14): a review that recommends
"revise" for missing hazards or small wording is fixed here, and
queue_reviews.py then queues a review of the new revision. Material findings
go to the maintainer instead. Candidates only: no decision changes.

    review_fix.py API OUT/ [--apply]
    review_fix.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, cap_record = cc.call, cc.cap_record

PROPOSER = "Claude Code (claude-opus-5-5), review findings 2026-12-14"

# code: (review id, {field: new value}, {list field: items to add}, {list field: items to drop})
FIXES = {
    "health-first-aid": (81, {
        "description": "Recognising and treating injuries and sudden illness until professional care arrives, "
                       "including CPR, choking, bleeding control, burns, hypothermia and heat illness. Calling "
                       "emergency services early is part of first aid, not an alternative to it."},
        {"failure_modes": [
            "Burns treated with ice, butter or other home remedies, or blisters broken, worsening the injury.",
            "Choking not recognised, or back blows and abdominal thrusts not given in time.",
            "Adult technique or doses used on infants and children (CPR, choking, medication).",
            "Heat stroke not recognised, or cooling delayed."]},
        {"uncertainties": [
            "IFRC training figures differ between its 2022 and 2026 pages (23 million a year against 12.4 million in 2022)."]}),
}


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    rows, problems = [], []
    for code, (review, sets, adds, drops) in FIXES.items():
        c = caps.get(code)
        if not c or c["status"] != "candidate":
            problems.append(f"{code} is {c and c['status']}")
            continue
        rec = cap_record(c)
        rec.update(sets)
        for f, items in adds.items():
            rec[f] = (rec.get(f) or []) + [x for x in items if x not in (rec.get(f) or [])]
        for f, items in drops.items():
            missing = [x for x in items if x not in (rec.get(f) or [])]
            problems += [f"{code}.{f} has no {x[:60]!r}" for x in missing]
            rec[f] = [x for x in rec.get(f) or [] if x not in items]
        rows.append(rec)
        print(code, "review", review, "| revision", c["revision"], "| set", list(sets),
              "| add", {f: len(v) for f, v in adds.items()}, "| drop", {f: len(v) for f, v in drops.items()})
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "review findings: " + ", ".join(f"{k} (review {v[0]})" for k, v in FIXES.items()),
        "capabilities": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    after = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    print("revisions now", {k: after[k]["revision"] for k in FIXES}, "| statuses", {k: after[k]["status"] for k in FIXES})
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    caps = {c["code"]: c for c in g["capabilities"]}
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)", "summary": "rollback: review findings",
        "capabilities": [cap_record(caps[k]) for k in FIXES]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
