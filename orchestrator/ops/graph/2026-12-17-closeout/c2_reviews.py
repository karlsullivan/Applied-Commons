"""Technology reviews returned by 2026-12-18 (graph-review jobs 1813-1947: the
technology maturity reviews queued in phase 4 and the timber reviews of phase
7), applied under the standing rule (p4_techreview.py; closeout phase 2): the
review's sourced maturity becomes the record's maturity, and the hazards it
lists are added to the failure modes.

  APPROVE   the review recommends approve, or recommends revise for the
            maturity, the missing hazards and the small corrections in SET,
            all taken from the review; the record is not safety-critical, or
            its review recommends approve. Approved, naming the review.
  REREVIEW  safety-critical records whose review recommends revise; a record
            whose review gives no sourced maturity; a record whose review
            recommends reject. Corrected, left candidate, and reviewed again
            at the new revision (c2_rereview.py).
  HOLD      the review disputes the safety-critical flag, which is the
            maintainer's decision. Corrected, left candidate.

Validation answers are not copied into the records: each review's sourced
findings are already stored as assessments on the record.

    c2_reviews.py API OUT/ [--apply] [--show]
    c2_reviews.py --rollback OUT/ API"""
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
call, impl_record = cc.call, cc.impl_record

PROPOSER = "Claude Code (claude-opus-5-5), technology review findings 2026-12-18"
BY = ("maintainer (delegation 2026-12-14; technology reviews, phase 4 standing rule; closeout "
      "phase 2; applied by Claude Code)")
SCOPE = ("Covers the technology record: what it is, its maturity as the independent review "
         "sourced it, and its failure modes. It approves no design, and maturity is not physical "
         "validation by Applied Commons.")
JOBS = range(1813, 1948)

REREVIEW = {  # code: why it goes back for review
    "air-reusable-half-mask": "safety-critical", "dry-heated-cabinet": "safety-critical",
    "elec-battery-system": "safety-critical", "farm-shared-power-modules": "safety-critical",
    "timber-chainsaw-frame-milling": "safety-critical",
    "timber-mechanised-sawmilling": "safety-critical",
    "timber-visual-strength-grading": "safety-critical",
    "clo-footwear-making": "the review gives no sourced maturity",
    "comms-offline-content": "the review recommends reject, though its summary says the record "
                             "should be moved up the ladder, not deleted",
}
HOLD = {  # code: the safety-critical question for the maintainer
    "cold-absorption": "ammonia charge, sodium chromate; vaccine freezing (review 202)",
    "cold-solar-adsorption": "methanol or ammonia working pairs (review 199: contradicted)",
    "cold-vapour-compression": "toxic and flammable refrigerants (review 204)",
    "clo-pattern-sewing": "needle and nip-point injuries, lint fire (review 201)",
    "dry-solar-drying": "mycotoxins on the grain path (review 235); the description also needs "
                        "the endpoints and the meat and fish scope",
    "exc-prepaid-tokens": "disconnection when credit runs out (review 233: contradicted)",
    "fa-first-aid-practice": "front of the chain of survival (review 237: contradicted)",
    "food-growing-environment-control": "CO2 dosing asphyxiation (review 244)",
}
MATURITY = {}  # code: maturity when the review's own range is not used

# Corrections the reviews ask for, in the review's terms.
SET = {
    "carry-in-containers": {"requires.tools": ["Water containers with lids, such as jerrycans"]},
    "comms-phone-mesh": {"description": (
        "Phones relay text messages and small files to each other over Bluetooth or Wi-Fi without "
        "network infrastructure; tens to a few hundred metres per hop. Voice calls exist in some "
        "apps but depend on the route.")},
    "comms-lorawan": {"description": (
        "Battery sensors send small readings by LoRa radio to a gateway, which forwards them to a "
        "network server. Kilometres of range and years of battery life are best-case figures: "
        "real performance is bounded by the link budget, collisions and the band's duty-cycle "
        "rules.")},
    "cook-rocket-stove": {"description": (
        "Natural-draught stove with an insulated L- or J-shaped combustion chamber: burns sticks "
        "hot and clean along a short insulated flame path. It saves fuel and smoke against an open "
        "fire, but counts as clean cooking only if it meets the WHO emission-rate targets; "
        "unvented, it is unlikely to bring much health benefit.")},
    "timber-air-drying": {"description": (
        "Boards stacked on dry stickers on a raised foundation under a roof dry in the open air, "
        "with no fuel, to about 20% moisture. Time depends on species, thickness, season and "
        "climate: for example about 60 days for 25 mm northern red oak stacked in early summer in "
        "southern Wisconsin, 120 or more from autumn (Forest Products Laboratory, Air Drying of "
        "Lumber, FPL-GTR-117, 1999; Table 7 gives other species). It cannot dry below the moisture "
        "the outdoor air allows.")},
    "food-seed-saving": {"description": (
        "Growing open-pollinated varieties with enough plants and isolation to keep them true, "
        "selecting parents, then harvesting, drying, cleaning and storing the seed. Open-"
        "pollinated does not mean free to save: seed of a variety protected under UPOV 1991 may be "
        "saved only under a national farm-saved-seed exception, and saving or selling it for "
        "commercial purposes needs the breeder's authorisation.")},
    "env-soil-moisture-sensing": {"pathway": "purchase"},
    "dry-heated-cabinet": {"description": (
        "Trays in an insulated cabinet dried by fan-driven warm air from an electric heater, or "
        "from a burner through a heat exchanger so combustion gases stay out of the food (indirect "
        "firing is sourced for grain dryers, not yet for food cabinets). Dries in any weather. Air "
        "temperature suits the product: food dehydrators run about 29 to 71 °C, grain dryers below "
        "about 82 °C. Dried to a measured endpoint: water activity at or below about 0.80 for "
        "fruit and vegetables (no microbial growth below 0.60), 13 to 14% moisture (wet basis) "
        "for grain in storage.")},
    "timber-mechanised-sawmilling": {"description": (
        "Logs sawn into boards on a band or circular sawmill: static, mobile or portable. "
        "Conventional sawmills recover 42 to 60% of the log as sawn timber, 50.8% on average "
        "(Enters 2001, FAO RAP 2001/16), less from small logs and often less in developing "
        "countries; recovery depends on species. The rest is slabs, edgings and trimmings (about "
        "34%) and sawdust (about 12%) (FAO Forestry Paper 93, 1990, Appendix VI). Hazardous "
        "machinery work for trained operators.")},
    "timber-visual-strength-grading": {"description": (
        "A trained, certified grader assigns sawn timber to a strength grade by measuring knots, "
        "slope of grain, fissures, wane and distortion against written rules (Nordic species: "
        "INSTA 142; EN 14081-1, with EN 1912 giving the EN 338 strength class of each grade and "
        "species). Established practice in sawmills under certification schemes; machine strength "
        "grading to EN 14081 is the alternative. Without a grade, timber has no strength class for "
        "structural design.")},
}
# Failure modes replaced (code, start of the current text): new text
REPLACE_FM = {
    ("farm-shared-power-modules", "High-pressure hydraulic injection injury"): (
        "High-pressure hydraulic injection injury: a pinhole leak can inject fluid through the "
        "skin at pressures as low as about 100 psi (7 bar). It is a medical emergency: delayed "
        "surgery often leads to amputation. Frequent coupling and uncoupling adds leak points."),
    ("elec-battery-system", "Shoot-through"): (
        "Shoot-through or uncontrolled power-stage failure in inverters and motor drives "
        "(OpenInverter wiki, 'Schematics and Instructions')"),
}
# Hazards reworded (code, start of the reviewer's text): plain words, or None to leave out
REWORD = {
    ("comms-offline-content", "Kenyan outcome figures"): None,
    ("comms-offline-content", "No systematic study"): (
        "Offline copies go stale: an error in an offline page cannot be corrected as fast as "
        "online, which matters most for health content."),
    ("food-seed-saving", "Varroa"): (
        "Off-type plants and genetic drift from too little isolation distance or too small a "
        "population (cross-pollination in wind- and insect-pollinated crops)."),
    ("food-seed-saving", "Food-safety framing"): None,
    ("food-aquaponics", "Food safety / pathogen"): (
        "Pathogens on edible produce: an operating commercial aquaponic farm found Salmonella in 8 "
        "of 94 analyses and E. coli in 21% of samples, mainly from the substrate and irrigation "
        "water (Vermeersch et al. 2025, Int J Food Microbiol 442:111393)."),
    ("elec-energy-management", "Communication failure"): (
        "Communication loss between the utility and the controllers: what the controllers do then "
        "(hold the last state, fail safe or a default) has to be designed in."),
    ("clo-footwear-making", "Inadequate for diabetic"): "Not for diabetic or neuropathic feet.",
    ("fa-first-aid-practice", "Delayed or omitted call"): (
        "Delayed or omitted call to the emergency services."),
    ("elec-engine-generation", "Noise and vibration"): (
        "Noise and vibration exposure from the running engine (OSHA 3286)."),
    ("elec-engine-generation", "Hot exhaust"): (
        "Hot exhaust and muffler surfaces can ignite nearby combustibles, structures or "
        "vegetation when the set runs close to them."),
    ("carry-in-containers", "Recontamination between source"): (
        "Recontamination between source and point of use: WHO household water guidance identifies "
        "household storage as a principal contamination point for faecal-oral disease."),
    ("con-inventory-software", "Power/connectivity dependence"): (
        "Power or connectivity loss makes the software unavailable: keep a paper or offline "
        "fallback (WHO 13.1 allows paper records)."),
    ("timber-chainsaw-frame-milling", "Improvised depth-gauge"): (
        "Removing the chain's depth gauges to cut faster, documented in the field (DFID R8510), "
        "raises the injury risk: never remove them."),
    ("timber-chainsaw-frame-milling", "Log movement"): (
        "A moving or rolling log is a kickback and crush hazard: the log must be secured."),
    ("timber-mechanised-sawmilling", "Blind spots"): (
        "Blind spots and kickback at the saw head, and in-running nip points at log handling and "
        "the carriage."),
    ("timber-mechanised-sawmilling", "No listed failure modes"): (
        "Blade or band breakage, misalignment, dull or damaged teeth, guards removed or bypassed, "
        "and wet or slippery decks."),
    ("clo-pattern-sewing", "Repetitive strain"): (
        "Repetitive strain from long sewing sessions (a known ergonomic hazard of repetitive hand "
        "work; no source retrieved)."),
}
USED = set()
TAIL = re.compile(r"[;,]?\s*not listed\.?$|\s*Not addressed\.?$", re.I)


def hazards(code, review):
    out = []
    for h in review.get("missing_hazards") or []:
        h = (h or "").strip()
        if not h:
            continue
        key = next((k for k in REWORD if k[0] == code and h.startswith(k[1])), None)
        if key:
            USED.add(key)
            if REWORD[key]:
                out.append(REWORD[key])
            continue
        text = p1.clean(h)
        if not text or len(text) <= 20:
            continue
        text = TAIL.sub("", text).rstrip(" ;,") + ("" if text.endswith((".", ")")) else "")
        text = p1.fit(text[0].upper() + text[1:])
        out.append(text if text.endswith((".", ")")) else text + ".")
    return out


def maturity(code, review):
    if code in MATURITY:
        return MATURITY[code]
    lo, hi = review.get("supported_maturity_min"), review.get("supported_maturity_max")
    if lo is None:
        return None
    return f"E{lo}" if lo == hi else f"E{lo}-E{hi}"


def plan(g, reviews, source_keys):
    impls = {i["code"]: i for i in g["implementations"]}
    latest = {}
    for r in reviews:
        if r.get("subject_type") == "implementation" and r.get("job_id") in JOBS:
            if r["code"] not in latest or r["id"] > latest[r["code"]]["id"]:
                latest[r["code"]] = r
    rows, problems, summary = [], [], {}
    for code, r in sorted(latest.items()):
        i = impls.get(code)
        if not i or i["kind"] != "technology" or i["status"] == "rejected":
            problems.append(f"{code} is {i and (i['kind'], i['status'])}")
            continue
        if r["subject_id"] != i["id"]:
            problems.append(f"review {r['id']} is not of {code}")
            continue
        rec = impl_record(i, source_keys)
        rec["kind"], rec["parent"] = i["kind"], i.get("parent")
        fm = list(rec.get("failure_modes") or [])
        for (c, start), new in REPLACE_FM.items():
            if c == code:
                hit = [k for k, x in enumerate(fm) if x.startswith(start)]
                if len(hit) != 1:
                    problems.append(f"{code}: failure mode {start!r} found {len(hit)} times")
                else:
                    fm[hit[0]] = new
        added = [h for h in hazards(code, r) if h not in fm]
        rec["failure_modes"] = fm + added
        m = maturity(code, r)
        if m:
            rec["evidence_maturity"] = m
        for field, value in SET.get(code, {}).items():
            if field.startswith("requires."):
                part = field.split(".", 1)[1]
                rec["requires"] = {**(rec.get("requires") or {}),
                                   part: list(dict.fromkeys(((rec.get("requires") or {})
                                                             .get(part) or []) + value))}
            else:
                rec[field] = value
        if code in HOLD:
            action = "hold"
        elif code in REREVIEW:
            action = "re-review"
        elif r["recommendation"] == "approve" or not i["safety_critical"]:
            action = "approve"
        else:
            action = "re-review"
            problems.append(f"{code}: safety-critical with a {r['recommendation']} review is in "
                            "neither REREVIEW nor HOLD")
        rows.append(rec)
        summary[code] = {"review": r["id"], "job": r["job_id"], "recommendation":
                         r["recommendation"], "was": i["status"], "safety_critical":
                         i["safety_critical"], "maturity": (i.get("evidence_maturity") or {})
                         .get("claimed"), "to": m, "hazards_added": len(added),
                         "set": sorted(SET.get(code, {})), "action": action}
    problems += [f"REWORD {k} matched nothing" for k in REWORD if k not in USED]
    problems += [f"{c} has no returned review" for c in list(REREVIEW) + list(HOLD) + list(SET)
                 if c not in summary]
    return rows, problems, summary


def check_text(s):
    extra = f"; {', '.join(s['set'])} corrected as it asked" if s["set"] else ""
    to = f"maturity {s['to']} as it sourced" if s["to"] else "maturity unchanged"
    return (f"graph-review {s['review']} (job {s['job']}) recommended {s['recommendation']}; "
            f"applied: {to}, the {s['hazards_added']} hazards it listed added to the failure "
            f"modes{extra}")[:500]


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    reviews = call(api, "GET", "/graph/reviews?limit=500")
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    rows, problems, summary = plan(g, reviews, source_keys)
    for code, s in summary.items():
        print(f"{s['action']:9} {code} | review {s['review']} {s['recommendation']} | {s['was']}"
              f"{' sc' if s['safety_critical'] else ''} | {s['maturity']} -> {s['to']} | hazards "
              f"+{s['hazards_added']} | set {s['set']}")
    counts = {a: sum(1 for s in summary.values() if s["action"] == a)
              for a in ("approve", "re-review", "hold")}
    print("reviews", len(summary), counts)
    if "--show" in argv:
        for rec in rows:
            print("\n##", rec["code"], rec.get("evidence_maturity"))
            if "description" in SET.get(rec["code"], {}):
                print("  description:", rec["description"])
            for x in rec["failure_modes"]:
                print("   -", x)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    json.dump(summary, open(os.path.join(out, "plan.json"), "w"), indent=1)
    impls = {i["code"]: i for i in g["implementations"]}
    reopened = []
    for code, s in summary.items():
        if s["was"] == "approved":
            call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": f"Reopened to apply graph-review {s['review']}."})
            reopened.append(code)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "technology reviews returned by 2026-12-18 (jobs 1813-1947): sourced maturity, "
                   "missing hazards and the corrections the reviews asked for",
        "implementations": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    done = {"update": r["update_id"], "reopened": reopened, "approved": [], "refused": []}
    if not r["skipped"]:
        for code, s in summary.items():
            if s["action"] != "approve":
                continue
            try:
                call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision",
                     {"decision": "approved", "note": SCOPE, "decided_by": BY,
                      "independent_check": check_text(s)})
                done["approved"].append(code)
            except urllib.error.HTTPError as e:
                done["refused"].append((code, e.code, e.read().decode()[:300]))
    json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("approved", len(done["approved"]), "| refused", done["refused"])
    return 0 if not (r["skipped"] or done["refused"]) else 3


def rollback(out, api):
    """Records back to their state before the update; the two that were
    approved before are approved again with their earlier decision."""
    pre = json.load(open(os.path.join(out, "pre.json")))
    summary = json.load(open(os.path.join(out, "plan.json")))
    impls = {i["code"]: i for i in pre["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    for code in summary:
        if now[code]["status"] != "candidate":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "candidate", "decided_by": BY, "note": "Rollback of c2_reviews.py."})
    rows = []
    for code in summary:
        rec = impl_record(impls[code], source_keys)
        rec["kind"], rec["parent"] = impls[code]["kind"], impls[code].get("parent")
        rows.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: technology review findings 2026-12-18", "implementations": rows})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for code, s in summary.items():
        if s["was"] == "approved":
            i = impls[code]
            call(api, "POST", f"/graph/implementations/{i['id']}/decision",
                 {"decision": "approved", "note": i.get("decision_note") or "",
                  "decided_by": i.get("decided_by") or BY,
                  "independent_check": i.get("independent_check")})
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
