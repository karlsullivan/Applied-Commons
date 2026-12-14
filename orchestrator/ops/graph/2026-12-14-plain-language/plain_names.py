"""Plain names (maintainer review 2026-12-14, legacy audit): map titles and
capability names in plain, functional wording; scope unchanged, codes kept.
An approved record is reopened, renamed and approved again with its earlier
decision carried; a candidate is renamed in place.

    plain_names.py API OUT/ [--apply]      check, or apply
    plain_names.py --rollback OUT/ API     names and notes back"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, need_row, previous, cap_record = cc.call, cc.need_row, cc.previous, cc.cap_record

DAY = "2026-12-14"
BY = "maintainer (review of AI-generated wording 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), plain names 2026-12-14"
WHY = "maintainer review 2026-12-14: plain, functional wording; scope unchanged"
MAPS = {  # map key: (title as it stands, new title)
    "CM-SHARED": ("Provide equitable access to shared productive assets",
                  "Share tools, equipment and facilities"),
    "CM-GOVERNANCE": ("Establish and govern shared productive organisations",
                      "Establish and run cooperatives and shared enterprises"),
    "CM-LIVELIHOOD": ("Generate sustainable local livelihoods", "Earn a sustainable local livelihood"),
    "CM-SKILLS": ("Transfer practical skills and knowledge", "Learn and pass on practical skills"),
    "CM-CARE": ("Access practical household and care support", "Obtain help with daily living"),
    "CM-HEALTH": ("Reach essential health care for body and mind", "Access essential healthcare"),
    "CM-HOMESAFETY": ("Stay healthy and safe at home far from services",
                      "Maintain a safe home and respond to emergencies"),
}
CAPS = {  # code: (name as it stands, new name)
    "care-needs-preferences": ("Identify user-defined support needs and preferences",
                               "Determine what help a person needs"),
    "care-quality-review": ("Review support quality and user outcomes",
                            "Check that support meets people's needs"),
    "con-disruption-scenarios": ("Characterise credible disruptions", "Identify likely disruptions"),
    "gov-ownership-legal": ("Establish ownership and a suitable legal arrangement",
                            "Establish ownership and legal structure"),
    "shr-portfolio-review": ("Review access and the asset portfolio", "Review demand and equipment use"),
    "mob-trip-load-needs": ("Determine trip and payload requirements", "Determine transport requirements"),
    "trans-asset-tracking": ("Know where vehicles, machines and shared assets are",
                             "Locate and track mobile assets"),
    "shel-frost-safe-foundation": ("Build foundations suited to the ground and climate",
                                   "Support structures safely under local ground conditions"),
    "trans-snow-travel": ("Move people and loads over snow", "Maintain mobility in snow"),
    "mech-power-transmission": ("Mechanical power transmission: shafts, bearings, couplings, belts, "
                                "chains and gears", "Transmit mechanical power"),
    "clo-knit-weave": ("Make textile items from yarn or fibre where justified",
                       "Produce suitable textiles"),
}


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    needs = {n["map"]["key"]: n for n in g["needs"] if n.get("map")}
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = [f"{k}: title is {needs[k]['name']!r}" for k, (old, _) in MAPS.items() if needs[k]["name"] != old]
    problems += [f"{k}: name is {caps[k]['name']!r}" for k, (old, _) in CAPS.items() if caps[k]["name"] != old]
    print("revision", g["graph_revision"], "| maps", len(MAPS), "| capabilities", len(CAPS),
          "| approved:", [k for k in MAPS if needs[k]["status"] == "approved"] +
          [k for k in CAPS if caps[k]["status"] == "approved"])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    base = {"origin": "maintainer", "proposed_by": PROPOSER}
    for key, (old, new) in MAPS.items():
        n = needs[key]
        nid = need_ids[n["code"]]
        what = f"renamed {DAY} from {old!r} to {new!r} ({WHY})"
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision",
                 {"decision": "candidate", "decided_by": BY, "note": f"Reopened: {what}."})
        row = need_row(n, cats, n["map"])
        row["name"] = new
        r = call(api, "POST", "/graph/updates", {**base, "summary": f"{key}: {what}", "needs": [row]})
        assert not r["skipped"], (key, r["skipped"])
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY}: {what}. Map unchanged." + previous(n))[:2000],
                "independent_check": n.get("independent_check")})
        print(key, "->", new)
    rows, approved = [], []
    for code, (old, new) in CAPS.items():
        c = caps[code]
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
                 {"decision": "candidate", "decided_by": BY, "note": f"Reopened to rename ({WHY})."})
            approved.append(c)
        rec = cap_record(c)
        rec["name"] = new
        rows.append(rec)
    r = call(api, "POST", "/graph/updates", {**base, "summary": f"capability names ({WHY})",
                                             "capabilities": rows})
    print("capabilities", r["counts"], r["skipped"])
    for c in approved:
        old, new = CAPS[c["code"]]
        call(api, "POST", f"/graph/capabilities/{c['id']}/decision", {
            "decision": "approved", "decided_by": BY,
            "note": (f"Approved again {DAY}: renamed from {old!r} to {new!r} ({WHY})." + previous(c))[:2000],
            "independent_check": c.get("independent_check")})
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    a_needs = {n["map"]["key"]: n for n in after["needs"] if n.get("map")}
    a_caps = {c["code"]: c for c in after["capabilities"]}
    bad = [k for k, (_, new) in MAPS.items() if a_needs[k]["name"] != new or a_needs[k]["status"] != needs[k]["status"]]
    bad += [k for k, (_, new) in CAPS.items() if a_caps[k]["name"] != new or a_caps[k]["status"] != caps[k]["status"]]
    print("revision", after["graph_revision"], "| not as intended:", bad, "| problems", after["problems"])
    return 3 if bad or r["skipped"] else 0


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    by = f"{BY} (rollback)"
    base = {"origin": "maintainer", "proposed_by": by}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    needs = {n["map"]["key"]: n for n in g["needs"] if n.get("map")}
    caps = {c["code"]: c for c in g["capabilities"]}
    for key in MAPS:
        n = needs[key]
        nid = need_ids[n["code"]]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{nid}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
        call(api, "POST", "/graph/updates", {**base, "summary": f"rollback {key}", "needs": [need_row(n, cats, n["map"])]})
        call(api, "POST", f"/graph/needs/{nid}/decision", {"decision": n["status"], "decided_by": n.get("decided_by") or by,
             "note": n.get("decision_note") or "", "independent_check": n.get("independent_check")})
    for code in CAPS:
        c = caps[code]
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{c['id']}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    call(api, "POST", "/graph/updates", {**base, "summary": "rollback: capability names",
                                         "capabilities": [cap_record(caps[k]) for k in CAPS]})
    for code in CAPS:
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{c['id']}/decision", {"decision": c["status"],
             "decided_by": c.get("decided_by") or by, "note": c.get("decision_note") or "",
             "independent_check": c.get("independent_check")})
    print("rolled back")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
