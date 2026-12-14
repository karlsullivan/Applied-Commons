"""Merges of template steps that have no function of their own (maintainer
decision 2026-12-14: merges only where unique knowledge, evidence,
identifiers and recoverability are kept). The absorbed record is rejected,
not deleted: its code, findings, assessments, links and history stay with
it, and its note names the record that took over its function. The kept
record's definition is widened to cover the absorbed function. The absorbed
node leaves its map; in each rule it is replaced by the kept record, or
dropped where the rule already requires it. Run rel_audit.py first: it
rejects the absorbed records' edges and carries their real ones over.

    merges.py API OUT/ [--apply]
    merges.py --rollback OUT/ API"""
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, cap_record, need_row, previous = cc.call, cc.cap_record, cc.need_row, cc.previous

DAY = "2026-12-14"
BY = "maintainer (merges of template steps 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), merges 2026-12-14"

# absorbed, kept, kept's widened definition, why
MERGES = [
    ("shr-portfolio-review", "shr-demand-eligibility",
     "Which equipment people need, how often and who may use it, given what can already be "
     "borrowed or hired, revisited as use and demand become known.",
     "deciding what to share includes revisiting it as use becomes known"),
    ("liv-capacity-costing", "liv-economics",
     "Capacity, labour, materials, equipment and overheads worked out from trial batches and "
     "quotes, prices set, and the break-even volume known.",
     "capacity and costs come from the same trial batches and quotes"),
    ("skl-performance-criteria", "skl-competence-assessment",
     "The learner does the task to a stated standard, with clear stop conditions, observed in "
     "proportion to its hazard, or holds the qualification the law requires.",
     "the standard is set where the task is assessed"),
    ("con-recovery-priorities", "con-service-criticality",
     "The services the household or community cannot do without, who depends on them, how long "
     "each can be lost and which comes back first, vulnerable people first.",
     "how long each service can be lost sets the order of restoration"),
    ("mnt-criticality", "mnt-tasks-triggers",
     "Tasks and intervals from the manufacturer, statutory inspections or the asset's condition, "
     "with most attention where a failure would be unsafe or costly; no arbitrary schedule.",
     "how much a failure matters decides how much maintenance an asset gets"),
]


def swap(expr, gone, kept):
    """A rule expression with ``gone`` replaced by ``kept``, or dropped where
    the same list already holds ``kept``."""
    if isinstance(expr, list):
        has = kept in expr
        out = []
        for x in expr:
            if x == gone:
                if not has:
                    out.append(kept)
                    has = True
                continue
            out.append(swap(x, gone, kept))
        return out
    if isinstance(expr, dict):
        return {k: (kept if v == gone else swap(v, gone, kept)) for k, v in expr.items()}
    return expr


def plan(g):
    caps = {c["code"]: c for c in g["capabilities"]}
    maps, problems = {}, []
    for gone, kept, _, _ in MERGES:
        for code in (gone, kept):
            if caps.get(code, {}).get("status") != "approved":
                problems.append(f"{code} is {caps.get(code, {}).get('status')}")
        for n in g["needs"]:
            m = (n.get("map") or {})
            if not any(x["capability"] == gone for x in m.get("nodes", [])):
                continue
            k = m["key"]
            cur = maps.get(k, (n, copy.deepcopy(m)))[1]
            if not any(x["capability"] == kept for x in cur["nodes"]):
                problems.append(f"{k}: {kept} is not on the map")
            cur["nodes"] = [x for x in cur["nodes"] if x["capability"] != gone]
            for r in cur["rules"]:
                r["expr"] = swap(r["expr"], gone, kept)
            if gone in json.dumps(cur):
                problems.append(f"{k}: {gone} still referenced")
            maps[k] = (n, cur)
    return caps, maps, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps, maps, problems = plan(g)
    live = {(d["capability"], d["requires"]) for d in g["dependencies"]}
    for gone, *_ in MERGES:
        problems += [f"{gone} still has edge {e}" for e in live if gone in e]
    print("revision", g["graph_revision"], "| merges", len(MERGES), "| maps", sorted(maps))
    for k, (n, m) in maps.items():
        for r0, r1 in zip(n["map"]["rules"], m["rules"]):
            print(" ", k, r1["level"], "now", json.dumps(r1["expr"]["all"])[:220])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    names = {gone: caps[gone]["name"] for gone, *_ in MERGES}
    for k, (n, _) in maps.items():
        call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
             {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY} for a merge."})
    rows = []
    for gone, kept, desc, _ in MERGES:
        call(api, "POST", f"/graph/capabilities/{cap_ids[kept]}/decision",
             {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY} to absorb {gone}."})
        rec = cap_record(caps[kept])
        rec["description"] = desc
        # the absorbed record's routes, failure modes and uncertainties come across
        gone_rec = cap_record(caps[gone])
        have = {r["name"].lower() for r in rec["routes"]}
        rec["routes"] += [r for r in gone_rec["routes"] if r["name"].lower() not in have]
        for f in ("failure_modes", "uncertainties"):
            rec[f] = (rec.get(f) or []) + [x for x in gone_rec.get(f) or [] if x not in (rec.get(f) or [])]
        rows.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": "merges of template steps",
        "capabilities": rows, "needs": [need_row(n, cats, m) for n, m in maps.values()]})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for gone, kept, _, why in MERGES:
        c = caps[kept]
        call(api, "POST", f"/graph/capabilities/{cap_ids[kept]}/decision", {
            "decision": "approved", "decided_by": BY,
            "note": (f"Approved again {DAY} by the maintainer: absorbs {gone} ({names[gone]}): {why} "
                     f"(graph update {r['update_id']})." + previous(c))[:2000],
            "independent_check": c.get("independent_check")})
        a = caps[gone]
        call(api, "POST", f"/graph/capabilities/{cap_ids[gone]}/decision", {
            "decision": "rejected", "decided_by": BY,
            "note": (f"Merged into {kept} ({c['name']}) on {DAY} by the maintainer's decision: a template "
                     f"step with no function of its own; {why}. Record, code, evidence and links kept; "
                     f"restore by approving it again and putting its node back on its map." + previous(a))[:2000]})
    for k, (n, _) in maps.items():
        call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision", {
            "decision": "approved", "decided_by": BY,
            "note": (f"Approved again {DAY} by the maintainer after merging template steps into the "
                     f"capabilities that perform them (graph update {r['update_id']})." + previous(n))[:2000],
            "independent_check": n.get("independent_check")})
    json.dump({"update_id": r["update_id"]}, open(os.path.join(out, "done.json"), "w"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    st = {c["code"]: c["status"] for c in after["capabilities"]}
    ms = {n["map"]["key"]: n["status"] for n in after["needs"] if n.get("map")}
    print("revision", after["graph_revision"], "| absorbed", {g_: st.get(g_) for g_, *_ in MERGES},
          "| kept", {k: st.get(k) for _, k, *_ in MERGES}, "| maps", {k: ms[k] for k in maps},
          "| problems", after["problems"])
    return 0 if not after["problems"] and not r["skipped"] else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    by = f"{BY} (rollback)"
    caps, maps, _ = plan(g)
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    for k, (n, _) in maps.items():
        call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    def restore(code):
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{cap_ids[code]}/decision", {
            "decision": c["status"], "decided_by": c.get("decided_by") or by, "note": c.get("decision_note") or "",
            "independent_check": c.get("independent_check")})
    for gone, kept, *_ in MERGES:
        restore(gone)  # the old maps name it: approve it before they are posted
        call(api, "POST", f"/graph/capabilities/{cap_ids[kept]}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": "rollback: merges",
        "capabilities": [cap_record(caps[k]) for _, k, *_ in MERGES],
        "needs": [need_row(n, cats, n["map"]) for n, _ in maps.values()]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for _, kept, *_ in MERGES:
        restore(kept)
    for k, (n, _) in maps.items():
        call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision", {
            "decision": n["status"], "decided_by": n.get("decided_by") or by, "note": n.get("decision_note") or "",
            "independent_check": n.get("independent_check")})
    print("rolled back", len(MERGES), "merges on", sorted(maps))
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
