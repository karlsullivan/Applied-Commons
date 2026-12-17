"""Independent graph reviews returned 2026-12-15 to 2026-12-16 that recommend
approve, applied under the maintainer's delegation (2026-12-14) and the
controlling instruction (2026-12-15, phase 4).

The reviewer's missing hazards are added to the record's failure modes in
plain words, then the record is approved, naming the review as its
independent check. Approval covers the validity and scope of the function
only. The reviews that recommend revise are handled separately.

    p4_approve.py API OUT/ [--apply] [--show]
    p4_approve.py --rollback OUT/ API"""
import importlib.util
import json
import os
import re
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cc = _load("cc", "2026-12-14-capability-approval/capcorrect.py")
p1 = _load("p1", "2026-12-15-phase1/p1_reviews.py")
call, cap_record, clean, fit = cc.call, cc.cap_record, p1.clean, p1.fit

PROPOSER = "Claude Code (claude-opus-5-5), review findings 2026-12-17"
BY = "maintainer (delegation 2026-12-14, controlling instruction 2026-12-15; applied by Claude Code)"
SCOPE = p1.SCOPE

APPROVE = {  # code: graph review id
    "mat-hazardous-streams": 113, "mat-mineral-building-materials": 114,
    "mech-machine-power": 138, "mech-power-transmission": 136,
    "mob-safe-handling-transfer": 172, "safety-fire-co-alarms": 117,
    "safety-fire-response": 118, "safety-home-hazard-control": 119,
    "san-excreta-treatment": 126, "san-lawful-disposal": 129,
    "san-operation-maintenance": 173, "care-accessible-facilities": 157,
    "care-childcare-access": 152, "care-safeguarding": 158,
    "care-service-access-transport": 156, "health-maternal-infant-care": 166,
    "shr-asset-inventory": 163, "soil-amendments": 164, "water-filtration": 167,
    "water-treatment-selection": 169,
}

REWORD = {  # (review id, start of the reviewer's text): plain words, or None to leave out
    (119, "Emergency response access"): "No emergency or poison-information number posted where "
        "everyone in the home can see it.",
    (157, "No stated weight capacity"): "Grab bars, ramps or lifts with no stated load rating, or grab "
        "bars fixed to walls not reinforced for them, can give way under a person's weight.",
    (157, "No slip-resistance"): "Slippery ramp and path surfaces, outdoors especially in freeze and "
        "thaw.",
    (157, "No inspection frequency"): "Powered lifts without regular inspection, battery upkeep or user "
        "training; manual descent varies by model and is not guaranteed.",
    (157, "No guidance for the case"): "Where a powered lift is the only way between floors, a long "
        "power cut can leave the person upstairs, away from medication, equipment and exits.",
    (117, "Soot, creosote"): "Soot, creosote and dust near solid-fuel appliances can clog an alarm's "
        "sensing chamber and silence it.",
    (117, "Power-outage blindness"): "Mains-only alarms without battery backup stop in a power cut, "
        "just when generators and fuel heaters make carbon monoxide most likely.",
    (117, "Sealed 10-year battery"): "Alarms fail before their replacement date, and a sealed-battery "
        "unit fails silently at end of life: test them regularly (CPSC).",
    (117, "CO alarms have their own"): "Carbon monoxide alarms have their own end of life, often 5 to "
        "10 years by sensor type, separate from the 10-year smoke-alarm rule.",
    (117, "Vulnerable-occupant"): "People asleep, intoxicated, very young, old or with heart or lung "
        "disease can die of carbon monoxide before symptoms; alarms that only sound miss deaf "
        "occupants.",
    (118, "Smoke and heat"): "Most fire deaths come from smoke and heat, not flames: working smoke "
        "alarms on every level and outside sleeping areas are the main defence.",
    (118, "No mention of staying low"): "Escaping without the basic technique: stay low under smoke, "
        "feel doors for heat before opening them, close doors behind you.",
    (119, "Pool/spa barriers"): "Pools and spas without a four-sided fence: supervision alone is not "
        "enough (CDC: such fences cut child drowning risk by 83%).",
    (126, "Ammonia exposure"): "Ammonia exposure when storing or emptying nitrogen-rich faecal sludge.",
    (126, "Schistosomiasis"): "Where schistosomiasis is endemic, stored urine must not be used in "
        "water-based farming such as rice paddies (WHO).",
    (126, "Protozoan"): "Dried material can still hold protozoan cysts and other pathogens; this is "
        "one reason for the 6 to 24 month storage.",
    (126, "Lime quality"): "Hydrated lime keeps about six months; clumped or caked lime may need more "
        "dosing or fail to raise the pH at all.",
    (129, "Local environmental limits"): "Local environmental limits stricter than assumed.",
    (136, "Ingoing nip points"): "Ingoing nip points of belt, chain and sprocket drives (OSHA "
        "1910.212).",
    (136, "VFD-driven"): "Variable-frequency drives can pass currents through motor bearings and erode "
        "them (fluting).",
    (138, "High-pressure hydraulic"): "Hydraulic injection: a pinhole leak or burst hose can inject "
        "fluid through the skin at pressures as low as 7 bar (100 psi), causing deep injury that is "
        "often not apparent at first.",
    (138, "Electrical shock"): "Electric shock and arc flash when installing or servicing drive "
        "equipment: isolate and prove dead first.",
    (138, "Ingress and enclosure"): "A motor or drive enclosure not rated for the dust and moisture "
        "where it runs lets them in.",
    (152, "Fit-person"): "Carers unsuitable to work with children despite checks: suitability goes "
        "beyond a criminal-record check.",
    (152, "Special educational needs"): "Few registered places for disabled children or children with "
        "special needs, especially under-threes.",
    (152, "Rural/coastal"): "In rural and coastal areas, travel time and cost can make a registered "
        "place unusable for working parents.",
    (156, "Geographic availability"): "Services out of reach: arranging transport assumes there are "
        "providers within reach, which is often untrue in rural areas.",
    (156, "Transport-provider mistakes"): "Transport-provider mistakes: in one dialysis study they "
        "caused 39% of missed treatments.",
    (156, "Financial cost"): "Cost: money is the barrier people with disabilities report most often.",
    (158, "Self-neglect"): "Self-neglect: an adult harmed by their own behaviour, with no other person "
        "responsible.",
    (158, "Digital/financial"): "Financial and digital abuse, including online exploitation.",
    (158, "Discriminatory"): "Discriminatory abuse and hate crime.",
    (158, "Deprivation of liberty"): "Depriving a person of liberty without lawful authority.",
    (164, "Recontamination"): "Treated compost recontaminated by contact with untreated manure.",
    (164, "Human waste"): "Sewage sludge and human waste are not ordinary compost: biosolids rules "
        "apply to them.",
    (164, "Runoff"): "Runoff carrying nutrients and contaminants from amended soil into water.",
    (167, "Ceramic filter crack"): "Cracks from transport and handling defeat ceramic filters: check "
        "each one by soaking and tapping before use.",
    (167, "Biosand biolayer"): "Scraping or disturbing a biosand filter's biological layer to restore "
        "flow lets pathogens through until it re-forms.",
    (167, "Seasonal/turbidity"): "Turbidity spikes in wet seasons clog biosand filters; above about "
        "50 NTU, settle the water first (CAWST).",
    (169, "Post-treatment"): "Treated water recontaminated in storage or distribution.",
    (169, "pH/corrosivity"): "pH and corrosivity changes after ion exchange or reverse osmosis can "
        "leach lead and copper from plumbing.",
    (173, "Confined-space"): "Gas and engulfment in pits, vaults and tanks: entry is confined-space "
        "work with gas testing, isolation and rescue; manual emptying can rarely be called safe.",
    (173, "Pit, slab"): "A pit, slab or superstructure collapsing during inspection or emptying.",
    (173, "Spills of faecal"): "Faecal sludge or wastewater spilled during emptying and transport.",
    (173, "Blockage"): "Blockage, equipment breakdown and operator error along the chain.",
    (173, "Extreme-weather"): "Floods and droughts disrupting the system: review the plan after any "
        "incident or extreme event (WHO sanitation safety planning).",
    (114, "Respirable crystalline silica"): "Respirable crystalline silica from crushing stone and "
        "cutting, grinding or drilling concrete and block: it causes silicosis (incurable), lung "
        "cancer, COPD and kidney disease.",
    (166, "Postpartum haemorrhage"): "Heavy bleeding after birth and severe high blood pressure in "
        "pregnancy (pre-eclampsia, eclampsia) are the leading direct causes of maternal death (WHO): "
        "their danger signs need urgent skilled care.",
    (166, "Equity gaps"): None,
    (166, "The 'reachable in every season'"): None,
}

USED = set()


def hazards(review):
    out = []
    for h in review.get("missing_hazards") or []:
        if not (h and h.strip()):
            continue
        key = next((k for k in REWORD if k[0] == review["id"] and h.strip().startswith(k[1])), None)
        USED.add(key)
        text = REWORD[key] if key else clean(h)
        if text and len(text) > 20:
            text = fit(text[0].upper() + text[1:])
            text = re.sub(r"(?<=\.) \w+\.$", "", text)
            out.append(text)
    return out


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    reviews = {r["id"]: r for r in call(api, "GET", "/graph/reviews?limit=1000")}
    caps = {c["code"]: c for c in g["capabilities"]}
    rows, problems, plan = [], [], {}
    for code, rid in APPROVE.items():
        c, r = caps.get(code), reviews.get(rid)
        if not c or c["status"] != "candidate":
            problems.append(f"{code} is {c and c['status']}")
            continue
        if not r or r.get("subject_id") != c["id"] or r.get("recommendation") != "approve":
            problems.append(f"review {rid} is not an approve review of {code}")
            continue
        rec = cap_record(c)
        added = [h for h in hazards(r) if h not in (rec.get("failure_modes") or [])]
        rec["failure_modes"] = (rec.get("failure_modes") or []) + added
        rows.append(rec)
        plan[code] = {"review": rid, "job": r.get("job_id"), "hazards_added": added}
        print(code, "| review", rid, "| hazards +", len(added))
        if "--show" in argv:
            for h in added:
                print("   -", h)
    problems += [f"REWORD {k} matched nothing" for k in REWORD if k not in USED]
    json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "independent reviews returned 2026-12-15/16 that recommend approve: missing "
                   "hazards added before approval", "capabilities": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    if r["skipped"]:
        return 3
    after = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    done, refused = [], []
    for code, rid in APPROVE.items():
        check = (f"graph-review {rid} (job {plan[code]['job']}) recommended approve; the "
                 f"{len(plan[code]['hazards_added'])} hazards it listed were added to the failure modes")
        try:
            call(api, "POST", f"/graph/capabilities/{after[code]['id']}/decision",
                 {"decision": "approved", "note": SCOPE, "decided_by": BY, "independent_check": check})
            done.append(code)
        except urllib.error.HTTPError as e:
            refused.append((code, e.code, e.read().decode()[:300]))
    json.dump({"update": r["update_id"], "done": done, "refused": refused},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    print("approved", len(done), "| refused", refused)
    return 0 if not refused else 4


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    caps = {c["code"]: c for c in g["capabilities"]}
    for code in APPROVE:
        try:
            call(api, "POST", f"/graph/capabilities/{caps[code]['id']}/decision",
                 {"decision": "candidate", "note": "rollback of 2026-12-17 review approvals",
                  "decided_by": BY})
        except urllib.error.HTTPError as e:
            print("decision rollback", code, e.code)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: review approvals 2026-12-17",
        "capabilities": [cap_record(caps[k]) for k in APPROVE]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
