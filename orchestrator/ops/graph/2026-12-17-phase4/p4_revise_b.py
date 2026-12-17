"""Second batch for p4_revise.py: graph reviews returned on 2026-12-14 and
2026-12-15, after the phase 1 run, that recommend revise. Same treatment: the
findings are applied in plain words and the records go back for review.

    p4_revise_b.py API OUT/ [--apply] [--show]
    p4_revise_b.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

spec = importlib.util.spec_from_file_location(
    "pr", os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4_revise.py"))
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)
call, cap_record, impl_record = pr.call, pr.cap_record, pr.impl_record

pr.REVISE = {
    "water-disinfection": {"review": 83, "set": {
        "description": "Inactivating pathogens in drinking water: boiling, solar disinfection "
                       "(SODIS), chlorination and on-site hypochlorite generation. Chlorine does "
                       "not kill Cryptosporidium."},
        "replace": {
            "Concentrated chlorine": "Concentrated chlorine is caustic and corrosive to skin and "
                "eyes, and gives off toxic chlorine gas if mixed with acids or ammonia: wear "
                "rubber gloves, dilute carefully and avoid splashes (Oxfam).",
            "Boiling and SODIS": "Boiling and SODIS do not remove chemical contaminants such as "
                "arsenic, fluoride, heavy metals or farm and industrial chemicals.",
            "Over-chlorination": "Over-chlorination: bad taste and smell, wasted chemical, and "
                "by-products such as trihalomethanes. Test the residual and keep 0.2-0.5 mg/l "
                "free chlorine at the point of delivery (Oxfam; Sphere).",
            "Hypochlorite electrolysis": "Chlorine made by brine electrolysis varies in strength "
                "and keeps only a short time, and the process adds electrical and brine-handling "
                "hazards."},
        "add": [
            "Chlorine does not kill Cryptosporidium, a common cause of diarrhoea: boil the water, "
            "or use a filter fine enough to remove it, where it is a risk (WHO/WEDC 2013).",
        ],
        "unc-": ["Sphere 2018 'p. 110'", "The exact canonical URL"],
        "unc+": [
            "The Sphere 2018 page number (p. 110) for the free-chlorine standard is unchecked "
            "against the printed handbook; the standard itself is confirmed.",
            "The WHO EMRO technical note on emergency drinking water (section 5.1, July 2013) was "
            "read from a mirror; its canonical address is unconfirmed.",
            "Ultraviolet disinfection belongs here, but no technology is recorded for it yet.",
        ]},
    "infra-utility-interfaces": {"review": 115, "set": {
        "purpose": "Services connected without strikes, shocks or contaminated water.",
        "description": "Power, water and sanitation routed and connected by qualified installers, "
                       "with approved conduits, backflow prevention where drinking water meets "
                       "other systems, as-built records, and inspection and testing before first "
                       "use where the law of the place of use requires them."},
        "add": [
            "Striking buried services when digging: locate and mark them first and dig by hand "
            "near them; not notifying the owners is the top cause of damage (CGA).",
            "Work at the interface by people not qualified for it: wrong connections, poor "
            "earthing or bonding, live parts left exposed (OSHA 1910.332).",
            "Cross-connection or backflow contaminating the drinking-water supply: survey at "
            "commissioning, and fit and test backflow preventers (US EPA).",
            "An electrical installation left unsafe at the interface: inspect and test it at "
            "handover and at intervals (BS 7671).",
            "Energy not isolated during work at the interface; utility-side equipment follows "
            "the utility's isolation and earthing rules, not ordinary lockout (OSHA 1910.147, "
            "1910.269).",
            "As-built drawings, permits and test certificates not kept with the interface, so "
            "later digging and repairs work blind.",
        ]},
    "san-sanitation-safety-planning": {"review": 125, "set": {
        "purpose": "Know where waste goes and whom it can harm before choosing controls."},
        "add": [
            "Workers and pit emptiers left out of the exposure groups, and so unprotected (WHO).",
            "A plan never reviewed goes stale: monitor, verify and review it on a set cycle and "
            "after changes (WHO).",
            "Informal flows (hand emptying, open drains, informal settlements) left off the "
            "system map.",
            "Drought increasing wastewater reuse, and floods changing pathways: the plan covers "
            "both (WHO sanitation safety planning, 2023).",
            "Leachate from unlined pits or leaking septic tanks contaminating groundwater.",
        ]},
    "shel-frost-safe-foundation": {"review": 128, "set": {"safety_critical": True}, "add": [
        "Differential frost heave where the insulation of a frost-protected shallow foundation "
        "is too thin, displaced or degraded, or its perimeter is broken by cold bridges.",
        "Ground that cannot carry the load where no site investigation was made: settlement "
        "(FHWA).",
        "Shrinkable clay heaving when wet and settling when dry: found deeper, 0.75-1.0 m on "
        "shrinkable clay (UK Approved Document A).",
        "Water collecting at the foundation from poor grading, blocked drains or surface water "
        "directed at the building: less bearing capacity and more frost heave.",
        "Sliding or land-slip on or next to sloping or made-up ground.",
        "Permafrost, or a mean annual temperature below 0 °C: frost-protected shallow "
        "foundations are excluded (NAHB).",
        "Foam insulation below ground attacked by termites where termite pressure is very heavy "
        "(NAHB).",
    ]},
    "store-fermentation-canning": {"review": 139, "set": {
        "purpose": "Vegetables and fruit preserved by fermentation or acid; fermented food keeps "
                   "for months refrigerated, or longer once heat-processed."},
        "replace": {"spoilage from warm fermentation": "Soft, spoiled ferments above about "
                                                      "24 °C (NCHFP)."},
        "add": [
            "Cutting the salt, or changing the vinegar, food or water proportions of a tested "
            "recipe: the acid level is what stops botulism (NCHFP).",
            "Eating from jars that bulge, leak, spurt, are mouldy or smell off: throw them out "
            "untasted. Botulinum toxin has no smell or taste, so no sign is no proof (CDC; "
            "Purdue).",
            "Preserves stored above 35 °C; keep them at 10-21 °C (CDC).",
            "Some botulinum strains (non-proteolytic types B, E and F) make toxin at fridge "
            "temperatures: refrigeration does not keep acidified or fermented low-acid food "
            "safe indefinitely (FDA BAM chapter 17).",
        ]},
    "trans-snow-travel": {"review": 146, "set": {"safety_critical": True}, "add": [
        "Avalanche terrain in the backcountry: choose routes and train for it (AIARE).",
        "Frostbite and hypothermia from cold, wet and wind.",
        "Falling through thin ice on frozen lakes and rivers.",
        "Snowmobile crashes kill about 200 people and injure about 14,000 a year in North "
        "America; speed and inattention are the main causes.",
        "A tracked ATV is still an ATV in law and may be barred from snowmobile trails (for "
        "example New York).",
        "Cleared routes need clearing and grading all winter; mobility depends on that work.",
    ], "ext+": ["Fuel and servicing for snowmobiles and tracked vehicles."]},
}
pr.DEP_SOFT, pr.LINK_FIX = {}, {}
ROUTES = {"san-sanitation-safety-planning": {
    "drop": ["Site survey"],  # no such manual; site mapping is WHO SSP steps 2.1 and 2.4
    "note": {"Licensed wastewater assessment": "Where the law of the place of use licenses such "
                                               "assessments; not checked as a defined service."}}}
IMPL_APPEND = {
    "shel-frost-protected-shallow-foundation":
        " The IRC prescriptive method (R403.3) covers only buildings heated to a monthly mean of "
        "at least 18 °C, not unheated spaces (porches, garages, carports) or attachment to "
        "basements or crawl spaces kept colder; unheated buildings need a full design (ASCE 32). "
        "Not on permafrost or where the mean annual temperature is below 0 °C; needs a drainage "
        "path (NAHB).",
    "snow-used-snowmobile":
        " A tracked ATV is still classed as an ATV and may be barred from snowmobile trails (for "
        "example New York and Minnesota).",
}


def build(api, out):
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    reviews = {r["id"]: r for r in call(api, "GET", "/graph/reviews?limit=1000")}
    rows, _, _, problems, summary = pr.plan(g, reviews)
    for rec in rows:
        r = ROUTES.get(rec["code"])
        if not r:
            continue
        names = [x["name"] for x in rec["routes"]]
        problems += [f"{rec['code']}: no route {n!r}" for n in list(r["drop"]) + list(r["note"])
                     if n not in names]
        rec["routes"] = [x for x in rec["routes"] if x["name"] not in r["drop"]]
        for x in rec["routes"]:
            if x["name"] in r["note"]:
                x["note"] = r["note"][x["name"]]
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    impls = {i["code"]: i for i in g["implementations"]}
    impl_rows = []
    for code, text in IMPL_APPEND.items():
        i = impls.get(code)
        if not i or i["status"] != "candidate":
            problems.append(f"implementation {code} is {i and i['status']}")
            continue
        rec = impl_record(i, source_keys)
        if text.strip() not in (rec.get("description") or ""):
            rec["description"] = (rec.get("description") or "").rstrip() + text
        impl_rows.append(rec)
    return g, rows, impl_rows, problems, summary


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g, rows, impl_rows, problems, summary = build(api, out)
    for code, s in summary.items():
        print(code, "| review", s["review"], "| set", s["set"], "| replaced", s["replaced"],
              "| added", s["added"])
    if "--show" in argv:
        for rec in rows:
            print("\n##", rec["code"])
            for k in ("purpose", "description"):
                print(" ", k + ":", rec.get(k))
            for x in rec["failure_modes"]:
                print("   -", x)
            for x in rec.get("uncertainties") or []:
                print("   ?", x)
            for x in rec["routes"]:
                print("   >", x)
        for x in impl_rows:
            print("\n## implementation", x["code"], "|", x["description"])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": pr.PROPOSER,
        "summary": "independent reviews returned 2026-12-14/15 that recommend revise: findings "
                   "applied; records go back for review at the new revision",
        "capabilities": rows, "implementations": impl_rows})
    json.dump(r, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": pr.PROPOSER + " (rollback)",
        "summary": "rollback: review revisions 2026-12-17, second batch",
        "capabilities": [cap_record(caps[k]) for k in pr.REVISE],
        "implementations": [impl_record(impls[k], source_keys) for k in IMPL_APPEND]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
