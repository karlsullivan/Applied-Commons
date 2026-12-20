"""Capability closeout, publication c7ceb951 (re-review of all 169 published
capabilities, pasted by the maintainer 2026-12-20).

  Required outcomes: food-animal-feed, ws-forging, water-treatment-selection
    (no absolute removal claim) and san-urine-management (recovery or
    disposal).
  CM-CONTINUITY: each essential service covered by the node that provides it;
    safe-water-storage covers drinking water only. Sanitation gets a node
    (san-toilet-containment, conditional) because no node provided it.
  CM-SANITATION: san-nutrient-recovery covers the human-derived stream;
    mat-organic-processing covers manure and clean organic waste.
  The two candidates outside the 35-record review batch, corrected from
    their graph-reviews: trans-snow-travel (311 -> 323: crash causes as the
    source gives them) and mob-passenger-access (review 311: purpose, failure
    modes; the Woodpecker load platform and the OpenEV scooter project are
    rejected as passenger vehicles).

The two maps are reopened, changed in one graph update and approved again.
Changed capabilities are candidates; queue_reviews.py releases their reviews.
Acceptance scenarios for both maps run against the old and new maps
(acceptance.evaluate_level); --apply stops if the new maps fail one.

    closeout2.py API OUT/ [--apply]
    closeout2.py --rollback OUT/ API
"""
import copy
import importlib.util
import json
import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "..")
spec = importlib.util.spec_from_file_location(
    "capcorrect", os.path.join(G, "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "app"))
import acceptance  # noqa: E402

call, previous = cc.call, cc.previous
DAY = "2026-12-20"
BY = "maintainer (Karl Sullivan; capability closeout, publication c7ceb951, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), capability closeout 2026-12-20"
WHY = "capability closeout, publication c7ceb951"


def clip(text, n=2000):
    return text if len(text) <= n else text[:n - 1] + "…"


EDIT = {
    "food-animal-feed": {
        "purpose": "Forage conserved to a specified nutritional and hygienic quality, in sufficient "
                   "quantity and condition for the intended storage period."},
    "ws-forging": {
        "purpose": "Metal components formed by plastic deformation to the specified geometry, "
                   "dimensions and applicable material acceptance requirements."},
    "water-treatment-selection": {
        "purpose": "Specified chemical contaminants reduced to or below the applicable limits for "
                   "the intended water use, demonstrated by appropriate verification testing.",
        "replace": [("and others) removed by a treatment matched to each one",
                     "and others) reduced to or below the applicable limits by a treatment matched "
                     "to each one")]},
    "san-urine-management": {
        "purpose": "Separately collected urine contained and managed to meet the verified "
                   "requirements of its authorised recovery or disposal route."},
    "trans-snow-travel": {
        "fm": {"Snowmobile crashes kill": "Snowmobile crashes kill about 200 people and injure "
               "about 14,000 a year in North America; excess speed, alcohol, rider inexperience "
               "and poor judgement are the leading causes."}},
    "mob-passenger-access": {
        "description_add": " Help boarding, transferring and alighting is "
                           "mob-safe-handling-transfer.",
        "purpose": "People reach work, services and appointments beyond walking and cycling "
                   "distance in every season, including those who cannot travel by their own "
                   "means.",
        "failure_modes": [
            "Road crashes, the main risk of any vehicle journey, higher on winter roads.",
            "Volunteer or ride-share drivers not screened, licensed or insured to carry "
            "passengers.",
            "Journeys cut off by snow, spring mud or flooding, or by the rules on unregistered or "
            "converted vehicles.",
            "Electric vehicles losing much of their range in cold weather.",
            "People who cannot drive or use public transport left with no way to reach care."]},
}
IMPL_REJECT = {
    "veh-woodpecker": "a low-speed load platform for closed sites, not a passenger vehicle; road "
                      "use needs registration (graph-review 311)",
    "ev-openev": "its published configurations are a skateboard and a scooter, not a passenger "
                 "vehicle (graph-review 311)",
}
CONT, SAN = "CM-CONTINUITY", "CM-SANITATION"
TOILET_IF = {"if": {"then": "san-toilet-containment",
                    "condition": "the household's toilet depends on power or piped water the "
                                 "outage can cut"}}
COVERS = {CONT: {"CON04": ["drinking water"], "CON05": ["food", "drinking water"],
                 "CON06": ["communications and warnings"],
                 "CON09": ["communications and warnings"], "CON10": ["heating and shelter"],
                 "CON11": ["power for critical loads"], "CON12": ["sanitation"]},
          SAN: {"S08": ["faeces and urine"], "S14": ["animal manure", "clean organic waste"]}}
LINK = {"capability": "san-toilet-containment", "category": "Personal safety and protection",
        "need": "essential-service-continuity", "relevance": "supporting", "state": "INFERRED",
        "note": f"Map placement ({WHY}, {DAY})."}


def edit_maps(maps):
    out = {k: copy.deepcopy(v) for k, v in maps.items()}
    m = out[CONT]
    m["nodes"].append({"key": "CON12", "covers": {}, "optional": True,
                       "capability": "san-toilet-containment",
                       "note": "A toilet that works without power or piped water through the "
                               "outage (a dry or bagged toilet), its waste stored safely until "
                               "normal service returns."})
    for r in m["rules"]:
        r["expr"]["all"].append(copy.deepcopy(TOILET_IF))
    for x in m["nodes"]:
        x["covers"] = ({"essential-services": COVERS[CONT][x["key"]]}
                       if x["key"] in COVERS[CONT] else {})
    m = out[SAN]
    for x in m["nodes"]:
        if x["key"] in COVERS[SAN]:
            x["covers"] = {**x["covers"], "waste-streams": COVERS[SAN][x["key"]]}
        if x["key"] == "S08":
            x["note"] = ("Treated faeces, faecal sludge and other human-derived products used on "
                         "land: an alternative to lawful disposal at the baseline; one recovery "
                         "route is required at the improved level.")
    return out


# ---------------------------------------------------------------- scenarios
def evaluate(m, level, have, conditions, covers=None):
    """True when the level's rule is met by the capabilities in have, each
    covering what its node covers (or covers[code], when given)."""
    nodes = {x["capability"]: x for x in m["nodes"]}
    covers = covers or {}
    obs = {c: {"route": "r", "implementation": "i", "operating": True, "evidence": "specific",
               "covers": covers.get(c, nodes[c]["covers"])} for c in have}
    rule = next(r["expr"] for r in m["rules"] if r["level"] == level)
    sets = {k: v["members"] for k, v in m["sets"].items()}
    _, why = acceptance.evaluate_level(m["thresholds"][level], rule, {"capabilities": obs},
                                       sets, conditions)
    if "a condition or set is not established" in why:
        return None
    return "required capabilities not all operating" not in why


def scenarios(old, new):
    rows = []
    c_on = {TOILET_IF["if"]["condition"]: True, "the outage can fall in the cold season": True,
            "a critical load needs power through the outage (medical device, water pump, heating "
            "controls, sump pump)": True}
    c_off = {k: False for k in c_on}
    core = ["safe-water-storage", "con-essential-inventories", "comms-emergency-calling",
            "con-warning-coordination", "mnt-fault-response"]
    extra = ["space-heating-cold-climate", "elec-battery-storage", "san-toilet-containment"]
    rows += [
        (CONT, "baseline", "every service provided, conditions apply", core + extra, c_on, True),
        (CONT, "baseline", "conditions do not apply: no heating, battery or dry toilet", core,
         c_off, True),
        (CONT, "baseline", "critical load needs power, no battery", core + extra[:1] + extra[2:],
         c_on, False),
        (CONT, "baseline", "toilet needs power or water, no fallback toilet", core + extra[:2],
         c_on, False),
    ]
    s_off = {"waste is emptied or piped off the premises": False, "urine is diverted": False}
    base = ["san-toilet-containment", "san-handwashing", "san-bathing", "mnt-tasks-triggers",
            "san-stream-separation", "san-excreta-treatment", "san-greywater-treatment"]
    disp = "san-lawful-disposal"
    rows += [
        (SAN, "baseline", "lawful disposal for every stream", base + [disp], s_off, True, {}),
        (SAN, "baseline", "faeces to treated-excreta use, manure and organic waste composted, "
                          "greywater disposed", base + [disp, "san-nutrient-recovery",
                                                       "mat-organic-processing"], s_off, True,
         {disp: {"waste-streams": ["greywater"]}}),
        (SAN, "baseline", "manure and organic waste only through treated-excreta land use",
         base + [disp, "san-nutrient-recovery"], s_off, False,
         {disp: {"waste-streams": ["faeces and urine", "greywater"]}}),
        (SAN, "baseline", "faeces only through composting of organic residues",
         base + [disp, "mat-organic-processing"], s_off, False,
         {disp: {"waste-streams": ["greywater", "animal manure", "clean organic waste"]}}),
        (SAN, "improved", "no recovery route", base + [disp], s_off, False, {}),
    ]
    out, failed = [], []
    for row in rows:
        key, level, label, have, cond, want = row[:6]
        cov = row[6] if len(row) > 6 else {}
        before = evaluate(old[key], level, [c for c in have if c in {x["capability"] for x in old[key]["nodes"]}], cond, cov)
        after = evaluate(new[key], level, have, cond, cov)
        ok = after is want
        out.append(f"  {'ok  ' if ok else 'FAIL'} {key} {level}: {label} -> old {before}, new {after} "
                   f"(expected {want})")
        if not ok:
            failed.append(label)
    return out, failed


# ---------------------------------------------------------------- plan
def plan(g):
    problems = []
    caps = {c["code"]: c for c in g["capabilities"]}
    rows = []
    for code, e in EDIT.items():
        c = caps[code]
        if c["status"] != "candidate":
            problems.append(f"{code}: {c['status']}, expected candidate")
        rec = cc.cap_record(c)
        if "purpose" in e:
            rec["purpose"] = e["purpose"]
        for a, b in e.get("replace", []):
            if rec["description"].count(a) != 1:
                problems.append(f"{code}: {a!r} not found once")
            rec["description"] = rec["description"].replace(a, b)
        if "description_add" in e:
            rec["description"] = rec["description"].rstrip() + e["description_add"]
        if "failure_modes" in e:
            rec["failure_modes"] = list(e["failure_modes"])
        for start, text in e.get("fm", {}).items():
            hit = [i for i, f in enumerate(rec["failure_modes"]) if f.startswith(start)]
            if len(hit) != 1:
                problems.append(f"{code}: failure mode {start!r} found {len(hit)} times")
            for i in hit:
                rec["failure_modes"][i] = text
        rows.append(rec)
    impls = {i["code"]: i for i in g["implementations"]}
    for code in IMPL_REJECT:
        if impls.get(code, {}).get("capability") != "mob-passenger-access":
            problems.append(f"{code}: not under mob-passenger-access")
    by_key = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    old = {k: by_key[k]["map"] for k in (CONT, SAN)}
    new = edit_maps(old)
    for k, m in new.items():
        keys = {x["key"] for x in m["nodes"]}
        for x in m["nodes"]:
            for s, members in x["covers"].items():
                problems += [f"{k} {x['key']}: {y!r} not in {s}" for y in members
                             if y not in m["sets"][s]["members"]]
        for s, v in m["sets"].items():
            for y in v["members"]:
                if not any(y in x["covers"].get(s, []) for x in m["nodes"]):
                    problems.append(f"{k}: no node covers {s} {y!r}")
        if k == CONT and "CON12" not in keys:
            problems.append("CON12 missing")
    lines, failed = scenarios(old, new)
    problems += [f"scenario failed: {x}" for x in failed]
    cats = {c["id"]: c["name"] for c in g["categories"]}
    if cats[by_key[CONT]["category_id"]] != LINK["category"]:
        problems.append("continuity need category changed")
    needs = [cc.need_row(by_key[k], cats, new[k]) for k in (CONT, SAN)]
    return {"rows": rows, "needs": needs, "by_key": by_key, "problems": problems,
            "scenarios": lines, "old": old, "new": new}


def try_call(api, method, path, body):
    try:
        return call(api, method, path, body), None
    except urllib.error.HTTPError as e:
        return None, f"{e.code} {e.read().decode()[:300]}"


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    p = plan(g)
    payload = {"origin": "maintainer", "proposed_by": PROPOSER, "summary": WHY,
               "capabilities": p["rows"], "links": [LINK], "needs": p["needs"]}
    json.dump(payload, open(os.path.join(out, "payload.json"), "w"), indent=1)
    print(f"graph revision {g['graph_revision']} | capabilities {len(p['rows'])} | maps 2 | "
          f"designs rejected {len(IMPL_REJECT)}")
    print("acceptance scenarios:", *p["scenarios"], sep="\n")
    for k in (CONT, SAN):
        print(k, {x["key"]: x["covers"] for x in p["new"][k]["nodes"] if x["covers"]})
    if p["problems"]:
        print("PROBLEMS:", *p["problems"], sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    done = {"reopened": [], "links": [], "rejected": [], "approved": [], "refused": []}

    def save():
        json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)

    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    for k in (CONT, SAN):
        n = p["by_key"][k]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY} for the {WHY}." + previous(n))})
            done["reopened"].append(n["code"])
            save()
    r = call(api, "POST", "/graph/updates", payload)
    done["update"], done["counts"], done["skipped"] = r["update_id"], r["counts"], r["skipped"]
    save()
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    if r["skipped"]:
        print("STOPPED: the update skipped records. Roll back with --rollback.")
        return 3
    cid = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    d = call(api, "GET", f"/graph/capabilities/{cid['san-toilet-containment']}")
    for l in d["serves"]:
        if l.get("need") == LINK["need"]:
            done["links"].append(l["id"])
            if l["status"] != "active":
                call(api, "POST", f"/graph/links/{l['id']}/decision",
                     {"decision": "approved", "decided_by": BY, "note": f"Posted by the {WHY}."})
    impls = {i["code"]: i for i in g["implementations"]}
    for code, why in IMPL_REJECT.items():
        i = impls[code]
        call(api, "POST", f"/graph/implementations/{i['id']}/decision",
             {"decision": "rejected", "decided_by": BY,
              "note": clip(f"Rejected {DAY} for mob-passenger-access: {why}." + previous(i))})
        done["rejected"].append(code)
    save()
    for code in done["reopened"]:
        n = next(n for n in p["by_key"].values() if n["code"] == code)
        _, err = try_call(api, "POST", f"/graph/needs/{need_ids[code]}/decision", {
            "decision": "approved", "decided_by": BY,
            "note": clip(f"Approved again {DAY} by the maintainer with the {WHY} (update "
                         f"{r['update_id']}). Covers the capability architecture and acceptance "
                         "framework only, not its capabilities, technologies or designs."
                         + previous(n))})
        (done["refused"] if err else done["approved"]).append([code] + ([err] if err else []))
    save()
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    by_key = {n["map"]["key"]: n for n in after["needs"] if (n.get("map") or {}).get("nodes")}
    lines, failed = scenarios(p["old"], {k: by_key[k]["map"] for k in (CONT, SAN)})
    print("scenarios on the stored maps:", *lines, sep="\n")
    print("revision", after["graph_revision"], "| approved again", done["approved"],
          "| not approved", done["refused"])
    return 0 if not (done["refused"] or failed) else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    by = BY + " (rollback)"
    p = plan(g)
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    for k in (CONT, SAN):
        call(api, "POST", f"/graph/needs/{need_ids[p['by_key'][k]['code']]}/decision",
             {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": f"rollback: {WHY}",
        "capabilities": [cc.cap_record(caps[c]) for c in EDIT],
        "needs": [cc.need_row(p["by_key"][k], cats, p["by_key"][k]["map"]) for k in (CONT, SAN)]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for lid in done["links"]:
        call(api, "POST", f"/graph/links/{lid}/decision",
             {"decision": "rejected", "decided_by": by, "note": "rollback"})
    for code in done["rejected"]:
        i = impls[code]
        call(api, "POST", f"/graph/implementations/{i['id']}/decision",
             {"decision": i["status"], "decided_by": i.get("decided_by") or by,
              "note": i.get("decision_note") or "rollback"})
    for k in (CONT, SAN):
        n = p["by_key"][k]
        call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
             {"decision": n["status"], "decided_by": n.get("decided_by") or by,
              "note": n.get("decision_note") or "rollback"})
    print("rolled back")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
