"""Independent graph reviews returned 2026-12-15, applied under the
maintainer's delegation (2026-12-14) and the controlling instruction
(2026-12-15, phase 1).

Approve: the reviewer's missing hazards are added to the record's failure
modes, then the record is approved, naming the review as its independent
check. Approval covers the validity and scope of the function only.
Revise: routine corrections from the findings plus the missing hazards; the
record stays a candidate and queue_reviews.py queues a review of the new
revision. Records that section 4 of the controlling instruction may merge or
reclassify (clo-protective-clothing, elec-service-maintenance) are left for
the maintainer's structural batch.

    p1_reviews.py API OUT/ [--apply]
    p1_reviews.py --rollback OUT/ API"""
import importlib.util
import json
import os
import re
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, cap_record = cc.call, cc.cap_record

PROPOSER = "Claude Code (claude-opus-5-5), review findings 2026-12-15"
BY = "maintainer (delegation 2026-12-14, controlling instruction 2026-12-15; applied by Claude Code)"
SCOPE = ("Covers the validity and scope of the function only, not its technologies, designs, "
         "evidence maturity, performance or safety.")

APPROVE = {  # code: review id
    "air-quality-assessment": 84, "air-respiratory-protection": 85, "care-assistive-access": 86,
    "clo-knit-weave": 89, "comms-emergency-calling": 92, "con-safe-restoration": 94,
    "elec-battery-storage": 93, "elec-demand-management": 110, "elec-local-generation": 97,
    "elec-protection-isolation-transfer": 95, "elec-site-distribution": 98, "food-beekeeping": 104,
    "food-butchery": 103, "food-dairy-processing": 105, "food-pest-weed-management": 101,
    "food-small-ruminants-bees": 106, "health-mental-health-support": 108,
    "health-prevention-screening": 107, "health-primary-care-access": 109,
}
# code: (review id, {field: value}, {list field: items to add}, route names to drop)
REVISE = {
    "care-accessible-facilities": (90, {
        "description": "Bathroom, kitchen, entrances and stairs usable by the person, with adaptations "
                       "such as grab rails, ramps and stair lifts fitted by competent people. Powered "
                       "lifts need power, regular servicing and a way down if they stop."}, {}, ()),
    "care-childcare-access": (87, {
        "description": "Childcare by family, or by childminders or nurseries registered where the law "
                       "requires it. Care by relatives and informal arrangements usually fall outside "
                       "registration and its inspection."}, {}, ("Parent support groups",)),
    "care-safeguarding": (88, {
        "description": "Abuse or neglect recognised, reported to the right authority, investigated and "
                       "acted on; an organised service has a responsible person and a reporting route "
                       "before it starts."}, {}, ()),
    "care-service-access-transport": (91, {"safety_critical": True}, {
        "uncertainties": ["Arranged transport does not reliably raise attendance: a rideshare trial "
                          "found no fall in missed primary care appointments (36.5% against 36.7%)."]},
        ()),
    "farm-traction-earthmoving": (111, {}, {}, ()),
    "food-basket-planning": (99, {}, {}, ()),
    "food-processing-milling-pressing": (102, {}, {}, ()),
    "health-maternal-infant-care": (112, {
        "description": "Pregnancy registered early with a midwife or doctor and antenatal checks "
                       "attended (WHO: at least eight contacts); birth planned in a facility or with a "
                       "skilled attendant who can be reached in every season, with transport arranged; "
                       "postnatal and newborn checks (at least four contacts), feeding support and "
                       "infant immunisations attended. The household arranges access; it does not "
                       "provide clinical care.",
        "uncertainties": ["Travel times that count as reachable for birth and for danger signs."]},
        {}, ()),
}
RESILIENCE = {"health-maternal-infant-care": {"specialist_dependency": "high",
                                              "supply_chain_dependency": "high"}}
DROP_UNC = {"farm-traction-earthmoving": "The 'two Power Cubes' count"}
DEP_NOTE = {("farm-traction-earthmoving", "mech-machine-power"):
            "LifeTrac 6 used three Power Cubes bolted together (75 hp); a Power Cube can move to "
            "other machines."}
REJECT_IMPL = {  # implementation code: note (review 99, food-basket-planning)
    "info-cauldron": "Review 99: a single-maintainer meal planner with calorie tracking, not a "
                     "household food-basket plan against composition tables.",
    "info-open-food-facts": "Review 99: a crowdsourced database of packaged food products, not food "
                            "composition tables for planning a year's household food.",
}


def fit(text, size=300):
    """Shorten to the item limit at a sentence or clause end, never mid-word."""
    text = " ".join(text.split())
    if len(text) <= size:
        return text
    cut = max(text.rfind(m, 0, size - 1) for m in (". ", "; ", " - ", ": "))
    if cut < size // 2:
        cut = text.rfind(" ", 0, size - 1)
    text = text[:cut].rstrip(" ;:-,")
    if text.count("(") > text.count(")"):
        text = text[:text.rfind("(")].rstrip(" ;:-,")
    return text + "."


META = re.compile(
    r"\b(the record|record's|this record|records? (omits|lists|names|says|covers|does|gives|assumes)"
    r"|omitted|omits|not stated|not mentioned|is silent|this round|no (dedicated )?source"
    r"|maintainer|related record|the review|the task|not requiring revise|most lethal)\b", re.I)


def clean(text):
    """Keep the hazard; drop clauses that talk about the record or the review."""
    parts = re.split(r"(\.\s+|;\s+|\s[—–]\s|\s-\s)", " ".join(text.split()))
    keep, seps = parts[0::2], parts[1::2] + [""]
    out = ""
    for i, clause in enumerate(keep):
        if clause and not META.search(clause):
            out += clause + seps[i]
    return out.strip().rstrip(" ;—–-,:") + ("" if out.strip().endswith((".", ")")) else ".")


REWORD = {  # (review id, start of the reviewer's text): the hazard in plain words
    (84, "Backdrafting"): "Backdrafting and blocked or failed venting of combustion appliances (boiler, "
        "water heater, fireplace, attached garage): a carbon monoxide source controlled by servicing and "
        "correct venting, not by measurement.",
    (84, "No smoke-alarm"): "Smoke is detected by smoke alarms, not by particle, CO2 or humidity "
        "monitors; most smoke alarms do not detect carbon monoxide (CDC).",
    (94, "Re-energisation"): "Service restored without functional testing: isolation removed, function "
        "verified and guards and interlocks refitted before handover. A repair that restores service but "
        "not safety is a failure.",
    (93, "Inverter-side"): "DC arc faults and shock on the DC side of inverters, especially "
        "non-isolated ones.",
    (93, "Hydrogen off-gassing"): "Hydrogen from flooded or vented lead-acid batteries during charge: an "
        "explosion hazard in enclosed spaces.",
    (93, "Inrush and transient"): "Inrush and transients when grid power returns: recharging and loads "
        "switching back on can exceed design margins, trip protection or damage contacts.",
    (95, "Inadvertent re-energisation"): "Re-energisation by someone else during work: lockout and "
        "tagging are part of safe isolation.",
    (97, "Carbon monoxide"): "Carbon monoxide from engine-generators and gasifier gas indoors or in "
        "enclosed spaces: engine exhaust can hold about 20% CO, fatal within minutes (Power Pallet manual, "
        "CDC/NIOSH).",
    (98, "Overcurrent/overload"): "Overcurrent and overload heating conductors until they start a fire.",
    (103, "Unlawful sale"): "Selling home- or custom-slaughtered meat outside the legal exemptions.",
    (103, "Worker injury"): "Worker injury from knives, restraint and slippery floors during slaughter "
        "and cutting.",
    (103, "Cold-chain break"): "Cold chain broken where there is no refrigeration: chilling meat needs a "
        "cooling route, a hard dependency off-grid.",
    (105, "Immunocompromised"): "Immunocompromised people are at higher risk from milk-borne pathogens, "
        "with pregnant women, newborns and adults over 65 (CDC).",
    (101, "Threshold dependence"): "Treatment thresholds are specific to crop and region; wrong "
        "thresholds cause over-treatment or crop loss.",
    (87, "Unregistered care"): "Care by family, friends, babysitters and crèches is usually exempt from "
        "registration, and so from safeguarding inspection.",
    (87, "Safeguarding risk at informal"): None,
    (88, "Failure to investigate"): "Failure to investigate an allegation or evidence of abuse as soon as "
        "the service becomes aware of it.",
    (88, "Informal/unpaid care"): "Abuse in informal or unpaid caring, where the duties on organised "
        "services do not apply.",
    (99, "Seasonality"): "Seasonal availability and nutrient losses in stored food over the year.",
    (99, "Currency of nutrition"): "Nutrition values in software and crowdsourced databases can be stale "
        "or wrong.",
    (90, "Power outage"): "A power cut can stop a stair lift mid-use and leave the person on the stairs; "
        "getting down without it can cause a fall.",
    (111, "Overhead power-line"): "Contact with overhead power lines: electrocution (OSHA 3706).",
    (86, "Electronics/grid dependency"): "Powered mobility aids and digital assistive products depend "
        "on electricity and electronics.",
    (109, "The purpose statement"): None,
    (88, "Institutional cover-up"): "Institutional cover-up: an organisation fails to act on concerns "
        "it knows about.",
    (99, "Crowdsourced composition-data"): "Crowdsourced food data can be unverified and mislead an "
        "adequacy calculation; curated composition tables are the reference.",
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
    impls = {i["code"]: i for i in g["implementations"]}
    rows, problems, plan = [], [], {}
    for code, rid in list(APPROVE.items()) + [(k, v[0]) for k, v in REVISE.items()]:
        c, r = caps.get(code), reviews.get(rid)
        if not c or c["status"] != "candidate":
            problems.append(f"{code} is {c and c['status']}")
            continue
        if not r or r.get("subject_id") != c["id"]:
            problems.append(f"review {rid} is not of {code}")
            continue
        rec = cap_record(c)
        added = [h for h in hazards(r) if h not in (rec.get("failure_modes") or [])]
        rec["failure_modes"] = (rec.get("failure_modes") or []) + added
        sets, adds, drop_routes = ({}, {}, ()) if code in APPROVE else REVISE[code][1:]
        rec.update({k: v for k, v in sets.items()})
        for f, items in adds.items():
            rec[f] = (rec.get(f) or []) + [x for x in items if x not in (rec.get(f) or [])]
        if code in RESILIENCE:
            rec["resilience"] = {**(rec.get("resilience") or {}), **RESILIENCE[code]}
        if code in DROP_UNC:
            rec["uncertainties"] = [u for u in rec.get("uncertainties") or []
                                    if not u.startswith(DROP_UNC[code])]
        if drop_routes:
            missing = [n for n in drop_routes if n not in [x["name"] for x in rec["routes"]]]
            problems += [f"{code} has no route {n!r}" for n in missing]
            rec["routes"] = [x for x in rec["routes"] if x["name"] not in drop_routes]
        rows.append(rec)
        plan[code] = {"review": rid, "job": r.get("job_id"), "hazards_added": len(added),
                      "set": list(sets), "approve": code in APPROVE}
        print(code, "| review", rid, "| hazards +", len(added), "| set", list(sets),
              "| approve" if code in APPROVE else "| re-review")
    deps = []
    problems += [f"REWORD {k} matched nothing" for k in REWORD if k not in USED]
    for (cap, req), note in DEP_NOTE.items():
        d = [x for x in g["dependencies"] if x["capability"] == cap and x["requires"] == req]
        if len(d) != 1:
            problems.append(f"dependency {cap} -> {req}: {len(d)} found")
            continue
        rec = {k: d[0].get(k) for k in cc.DEP_FIELDS}
        rec["note"] = note
        deps.append(rec)
    for code in REJECT_IMPL:
        if code not in impls or impls[code]["status"] != "candidate":
            problems.append(f"implementation {code} is {impls.get(code, {}).get('status')}")
    json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "independent review findings returned 2026-12-15 (missing hazards, corrections)",
        "capabilities": rows, "dependencies": deps})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    if r["skipped"]:
        return 3
    after = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    done, refused = [], []
    for code, rid in APPROVE.items():
        check = (f"graph-review {rid} (job {plan[code]['job']}) recommended approve; the "
                 f"{plan[code]['hazards_added']} hazards it listed were added to the failure modes")
        try:
            call(api, "POST", f"/graph/capabilities/{after[code]['id']}/decision",
                 {"decision": "approved", "note": SCOPE, "decided_by": BY, "independent_check": check})
            done.append(code)
        except urllib.error.HTTPError as e:
            refused.append((code, e.code, e.read().decode()[:300]))
    for code, note in REJECT_IMPL.items():
        try:
            call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision",
                 {"decision": "rejected", "note": note, "decided_by": BY})
            done.append(code)
        except urllib.error.HTTPError as e:
            refused.append((code, e.code, e.read().decode()[:300]))
    json.dump({"update": r["update_id"], "done": done, "refused": refused},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    print("decided", len(done), "| refused", refused)
    return 0 if not refused else 4


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    for code in list(APPROVE) + list(REJECT_IMPL):
        kind, rec = (("capabilities", caps[code]) if code in caps else ("implementations", impls[code]))
        try:
            call(api, "POST", f"/graph/{kind}/{rec['id']}/decision",
                 {"decision": "candidate", "note": "rollback of 2026-12-15 review findings",
                  "decided_by": BY})
        except urllib.error.HTTPError as e:
            print("decision rollback", code, e.code)
    deps = [{k: d.get(k) for k in cc.DEP_FIELDS} for d in g["dependencies"]
            if (d["capability"], d["requires"]) in DEP_NOTE]
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: review findings 2026-12-15",
        "capabilities": [cap_record(caps[k]) for k in list(APPROVE) + list(REVISE)],
        "dependencies": deps})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
