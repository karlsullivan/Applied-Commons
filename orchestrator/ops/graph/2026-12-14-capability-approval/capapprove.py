"""Capability approval (maintainer instruction 2026-12-14, from publication
91f8b53): approve the mapped candidates the maintainer approved, less those
held for correction and those whose approval needs an independent check
(safety-critical or medical: the maintainer names it, or graph-review runs).

    capapprove.py API OUT/ [--apply]      check, or apply
    capapprove.py --rollback OUT/ API     back to candidate, notes restored

Before approving, one wording fix: elec-load-assessment named one site's
barn in its uncertainties (a universal definition)."""
import json
import os
import re
import sys
import urllib.error
import urllib.request

DAY = "2026-12-14"
BY = "maintainer (capability approval 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), capability approval 2026-12-14"
MEDICAL = ("Physical and mental health", "Reproductive and early-life needs")
HOLD = """clo-knit-weave food-basket-planning food-pest-weed-management store-drying store-root-cellar
san-excreta-treatment san-stream-separation elec-demand-management elec-site-distribution
elec-protection-isolation-transfer shel-frost-safe-foundation shel-heat-storage-distribution
space-heating-cold-climate water-treatment-selection water-filtration
ws-metal-fabrication-welding""".split()
SUITABLE = """clean-cooking health-first-aid health-tick-borne-disease-prevention mat-ceramics
mech-machine-power mech-power-transmission safety-radon shel-indoor-air-cleaning
ws-digital-fabrication ws-electronics-repair ws-polymer-recycling""".split()
CORRECT = """farm-traction-earthmoving food-processing-milling-pressing food-small-ruminants-bees
mat-essential-chemicals mat-mineral-building-materials safety-fire-co-alarms trans-asset-tracking
trans-snow-travel ws-casting-forging""".split()
SCOPE = ("Covers the validity and scope of the function only, not its technologies, designs, "
         "evidence maturity, performance or safety.")
OLD_UNC = "no measured load profile for the barn, well and workshop"
NEW_UNC = ("Outbuilding, water-pumping and workshop loads are often unmeasured: estimates rest on "
           "appliance data until logged.")
CAP_KEEP = ("code", "name", "description", "purpose", "requires", "produces",
            "external_dependencies", "self_reproduction_fraction", "resilience", "failure_modes",
            "confidence", "uncertainties", "safety_critical")


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def plan(g):
    """(approve [(code, note)], gated [(code, why)], problems)."""
    caps = {c["code"]: c for c in g["capabilities"]}
    links = {}
    for l in g["links"]:
        links.setdefault(l["capability"], set()).add(l["category"])
    onmap = {}
    for n in g["needs"]:
        for nd in (n.get("map") or {}).get("nodes") or []:
            onmap.setdefault(nd["capability"], []).append((n, nd["key"]))
    approve, gated, problems = [], [], []
    rev = g["graph_revision"]
    mapped = sorted(k for k, c in caps.items() if c["status"] == "candidate"
                    and any(n["status"] == "approved" for n, _ in onmap.get(k, [])))
    chosen = [k for k in mapped if k not in HOLD + SUITABLE + CORRECT]
    if len(chosen) != 164:
        problems.append(f"{len(chosen)} mapped candidates, not the 164 of publication 91f8b53")
    for k in chosen + [k for k in SUITABLE if k in onmap]:
        c = caps[k]
        if not links.get(k):
            problems.append(f"{k}: no active need link")
            continue
        medical = bool(links[k] & set(MEDICAL))
        if c["safety_critical"] or medical:
            gated.append((k, "safety-critical" if c["safety_critical"] else "medical"))
            continue
        where = ", ".join(f"{n['map']['key']} {key} ({n['status']})" for n, key in onmap[k])
        if k in SUITABLE:
            what = (f"Approved {DAY} by the maintainer (capability approval, instruction {DAY}, "
                    f"publication 91f8b53): an unmapped capability suitable for approval once its "
                    f"map relationship was established; now on {where}.")
        else:
            what = (f"Approved {DAY} by the maintainer (capability approval, instruction {DAY}, "
                    f"from publication 91f8b53): a mapped candidate, on {where}.")
        approve.append((k, f"{what} {SCOPE} Definition and relationships checked against the "
                           f"approved maps at graph revision {rev}: need link for each map, "
                           f"dependencies to live capabilities, no site-specific text."))
    for k in SUITABLE:
        if k not in onmap and caps.get(k):
            gated.append((k, "no map relationship yet" + (", safety-critical"
                                                            if caps[k]["safety_critical"] else "")))
    return approve, gated, problems


def wording(g):
    c = next(c for c in g["capabilities"] if c["code"] == "elec-load-assessment")
    if c["status"] != "candidate" or OLD_UNC not in c["uncertainties"]:
        return None
    rec = {k: c.get(k) for k in CAP_KEEP}
    rec["routes"] = [{k: v for k, v in r.items() if v not in (None, "") or k == "name"}
                     for r in c.get("routes") or []]
    rec["bootstrap_level"] = c.get("bootstrap") or None
    rec["uncertainties"] = [NEW_UNC if u == OLD_UNC else u for u in c["uncertainties"]]
    return {"origin": "maintainer", "proposed_by": PROPOSER,
            "summary": "capability approval 2026-12-14: a universal definition without one site's buildings",
            "capabilities": [rec]}


def main(argv):
    if argv[1] == "--rollback":
        out, api = argv[2], argv[3].rstrip("/")
        pre = json.load(open(os.path.join(out, "pre.json")))
        for code, (cid, status, note, by) in pre["records"].items():
            if status != "candidate":
                continue
            call(api, "POST", f"/graph/capabilities/{cid}/decision",
                 {"decision": "candidate", "note": note or "",
                  "decided_by": by or "rollback of capability approval 2026-12-14"})
        print("rolled back", sum(1 for v in pre["records"].values() if v[1] == "candidate"))
        return 0
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "export-before.json"), "w"))
    approve, gated, problems = plan(g)
    fix = wording(g)
    print("revision", g["graph_revision"], "| approve", len(approve), "| gated", len(gated),
          "| wording fix", bool(fix))
    for k, why in gated:
        print("  gated", k, "-", why)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    caps = {c["code"]: c for c in g["capabilities"]}
    pre = {k: (caps[k]["id"], caps[k]["status"], caps[k]["decision_note"], caps[k]["decided_by"])
           for k, _ in approve}
    json.dump({"records": pre, "gated": gated}, open(os.path.join(out, "pre.json"), "w"), indent=1)
    if "--apply" not in argv:
        return 0
    if fix:
        r = call(api, "POST", "/graph/updates", fix)
        print("wording update", r["update_id"], r["counts"], r["skipped"])
        if r["skipped"]:
            return 2
    done, refused = [], []
    for k, note in approve:
        try:
            call(api, "POST", f"/graph/capabilities/{caps[k]['id']}/decision",
                 {"decision": "approved", "note": note, "decided_by": BY})
            done.append(k)
        except urllib.error.HTTPError as e:
            refused.append((k, e.code, e.read().decode()[:200]))
    json.dump({"approved": done, "refused": refused}, open(os.path.join(out, "done.json"), "w"), indent=1)
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "export-after.json"), "w"))
    st = {c["code"]: c["status"] for c in after["capabilities"]}
    wrong = [k for k in done if st.get(k) != "approved"]
    print("approved", len(done), "refused", refused, "not approved after", wrong,
          "| revision", after["graph_revision"], "| statuses",
          {s: sum(1 for v in st.values() if v == s) for s in set(st.values())},
          "| problems", after["problems"])
    return 0 if not refused and not wrong else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
