"""Farm fish (aquaculture): a candidate capability on the food map (maintainer
decision 2026-12-18, "as aquaculture or fish farming"), node FD22 with a gate
at the improved level, beside FD21 Grow crops without soil. Two candidate
technologies, from sources read on 2026-12-18 (pages cited):

  food-fish-pond-culture  earthen ponds, natural food, carp polyculture
                          (FAO Fisheries and Aquaculture Technical Paper 554,
                          2010; all rights reserved, non-commercial use on
                          request: cited, nothing copied)
  food-fish-ras           recirculating tank systems (SRAC Publication 451)

Aquaponics is composed of a recirculating fish system (INFERRED), so it
inherits the recirculating system's knowledge. The soilless capability's
open question on fish rearing is closed. Library items for aerators, solids
separators and fish grading are proposed as candidate links. New records are
candidates; c2b_queue.py queues their reviews.

    c2b_aqua.py API OUT/ [--apply]
    c2b_aqua.py --rollback OUT/ API"""
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cc = _load("cc", "2026-12-14-capability-approval/capcorrect.py")
call, cap_record, need_row, previous = cc.call, cc.cap_record, cc.need_row, cc.previous
DAY = "2026-12-18"
PROPOSER = "Claude Code (claude-opus-5-5), aquaculture capability, 2026-12-18"
BY = "maintainer (decision 2026-12-18: aquaculture on the food map; applied by Claude Code)"
AQUA = "food-aquaculture"
SOILLESS = "food-soilless-cultivation"
FOOD_NEED = "food-production-year-round"
SRAC = "srac-451-ras-overview"
TP554 = "fao-tp554-carp-polyculture"
READ = "Read in the source by Claude Code, 2026-12-18; not an independent check."

SOURCES = [
    {"key": SRAC, "family": "srac", "source_type": "book_manual",
     "title": "Recirculating Aquaculture Tank Production Systems: An Overview of Critical "
              "Considerations (SRAC Publication No. 451)",
     "uri": "https://www.srac.msstate.edu/pdfs/Fact%20Sheets/451%20Recirculating%20Aquaculture"
            "%20Tank%20Production%20Systems-%20An%20Overview%20of%20Critical%20Considerations.pdf",
     "revision": "September 1998, revised",
     "bibliographic": {"year": 1998, "report": "SRAC Publication No. 451",
                       "authors": "Thomas M. Losordo, Michael P. Masser and James Rakocy",
                       "publisher": "Southern Regional Aquaculture Center (USDA)"},
     "source_quality": "high", "source_authority": "established-reference",
     "license_original": "unknown", "attribution": "Southern Regional Aquaculture Center"},
    {"key": TP554, "family": "fao", "source_type": "book_manual",
     "title": "Carp polyculture in Central and Eastern Europe, the Caucasus and Central Asia: a "
              "manual (FAO Fisheries and Aquaculture Technical Paper No. 554)",
     "uri": "https://www.fao.org/4/i1794e/i1794e.pdf", "revision": "2010",
     "bibliographic": {"year": 2010, "report": "FAO Fisheries and Aquaculture Technical Paper 554",
                       "authors": "András Woynarovich, Thomas Moth-Poulsen and András Péteri",
                       "publisher": "FAO, Rome", "isbn": "978-92-5-106666-9"},
     "source_quality": "high", "source_authority": "established-reference",
     "license_original": "All rights reserved; non-commercial use authorised free of charge on "
                         "request (FAO 2010)",
     "attribution": "FAO"},
]


def tech(code, name, description, failure_modes, pathway):
    return {"code": code, "kind": "technology", "parent": None, "name": name, "capability": AQUA,
            "description": description, "pathway": pathway, "role": "candidate_implementation",
            "licence_class": "unknown", "safety_critical": False,
            "failure_modes": list(failure_modes)}


TECHS = [
    tech("food-fish-pond-culture", "Pond fish culture (carp polyculture)",
         "Fish grown in shallow earthen ponds, usually about a metre deep, that produce the fish's "
         "natural food: plankton, bottom animals and plants, increased with manure or fertiliser. "
         "The fish meet their protein needs from it and get cheap, energy-rich supplementary feed "
         "such as grain. Species with different feeding habits are stocked together (common carp "
         "with Chinese carps, tench or predators) to use the natural food more fully. Fish are "
         "raised in stages from fry to table fish over two or three seasons; ponds are drained to "
         "harvest, and in cold climates the fish overwinter in the pond or in wintering ponds "
         "(FAO TP 554, pp. 3-4, 32).",
         ["Plants and plankton use oxygen at night; as stocking and feeding intensify, ponds need "
          "supplementary or emergency aeration (FAO TP 554, p. 8; SRAC 451, p. 2).",
          "Pond water below about pH 5.5 or above 10 can harm fish (FAO TP 554, p. 8).",
          "Fish diseases spread with uncontrolled movements of fish between ponds and waters "
          "(FAO TP 554, p. 34)."],
         "practice"),
    tech("food-fish-ras", "Recirculating aquaculture systems (RAS)",
         "Fish grown at high density in tanks whose water is treated and reused: waste solids "
         "removed, ammonia and nitrite oxidised to nitrate by nitrifying bacteria on a biofilter, "
         "carbon dioxide stripped, and the water aerated or oxygenated before it returns to the "
         "tank. The fish eat complete pelleted feed. It uses a fraction of the water and land of "
         "ponds and can produce year-round, but costs more to build and draws power all year "
         "(SRAC 451, pp. 1-2, 6).",
         ["Aeration or oxygenation failure in an intensively stocked system can lose the whole "
          "crop in half an hour or less (SRAC 451, p. 5).",
          "Un-ionised ammonia and nitrite are toxic: ammonia's toxic share rises with pH and "
          "temperature, and nitrite stops the blood carrying oxygen (SRAC 451, p. 4).",
          "Nitrification consumes alkalinity and lowers the pH; below pH 7 the biofilter slows, "
          "so alkalinity is topped up with lime or sodium bicarbonate (SRAC 451, p. 4).",
          "Pressurised aeration can supersaturate the water with nitrogen and kill fish by gas "
          "bubble disease (SRAC 451, p. 5).",
          "High capital cost; there have been notable large-scale business failures (SRAC 451, "
          "pp. 1, 6)."],
         "fabricate"),
]


def assessment(subject, attribute, value, source, locator, excerpt=""):
    return {"subject_type": "implementation", "subject": subject, "attribute": attribute,
            "value": value, "state": "SUPPORTED", "source": source, "locator": locator,
            "excerpt": excerpt[:300], "basis": READ}


ASSESSMENTS = [
    assessment("food-fish-pond-culture", "comparison.prevalence",
               "Pond fish culture is the most widely practised fish production system; carp pond "
               "polyculture is the most widely practised in Central and Eastern Europe.", TP554,
               "p. 3; p. iii", "Pond fish culture is the most widely practiced fish production "
               "system."),
    assessment("food-fish-pond-culture", "description.mechanism",
               "The fish's natural food is produced in the pond itself, increased with manure or "
               "fertiliser; supplementary feeds need supply only energy.", TP554, "p. 4",
               "The main feature and advantage of pond fish culture is that the natural food of "
               "fish can be produced in the same waterbody, i.e. in the pond where the fish are "
               "reared."),
    assessment("food-fish-pond-culture", "description.polyculture",
               "More fish are produced in the same water when species with different feeding "
               "habits are stocked together.", TP554, "p. 4",
               "It is a general rule that more fish can be produced in the same waterbody if many "
               "fish species, different in their feeding habit and other biological features, "
               "are cultured together."),
    assessment("food-fish-pond-culture", "performance.yield",
               "Expected net table-fish production about 500-800 kg/ha in extensive and about "
               "1,500-2,000 kg/ha in semi-intensive ponds, over a 22-24 week season.", TP554,
               "p. 24, section 5.5.4 and Figure 21"),
    assessment("food-fish-pond-culture", "operation.wintering",
               "Where ponds are cold in winter the fish hibernate: left in the rearing pond, kept "
               "in wintering ponds, or stocked in autumn into next season's pond.", TP554,
               "p. 32, section 6.9"),
    assessment("food-fish-pond-culture", "hazard.disease_spread",
               "Uncontrolled movements of fish increase the risk of spreading fish diseases.",
               TP554, "p. 34, Box 2",
               "Uncontrolled, unregulated and illegal movements of fish unnecessarily increase "
               "the risk of spreading fish diseases"),
    assessment("food-fish-ras", "description.mechanism",
               "Every recirculating system removes waste solids, oxidises ammonia and nitrite, "
               "removes carbon dioxide, and aerates or oxygenates the water before it returns to "
               "the tank.", SRAC, "p. 2",
               "All recirculating production systems remove waste solids, oxidize ammonia and "
               "nitrite-nitrogen, remove carbon dioxide, and aerate or oxygenate the water before "
               "returning it to the fish tank"),
    assessment("food-fish-ras", "comparison.water",
               "Uses a fraction of the water ponds need for similar yields, and less land.",
               SRAC, "p. 1",
               "Through water treatment and reuse, recirculating systems use a fraction of the "
               "water required by ponds to produce similar yields."),
    assessment("food-fish-ras", "hazard.aeration_failure",
               "In an intensively loaded system, aeration or oxygenation failure can lose the "
               "whole fish crop in half an hour or less.", SRAC, "p. 5",
               "In a typical intensively loaded recirculating system, aeration or oxygenation "
               "system failure can lead to a total loss of the fish crop in 1/2 hour or less."),
    assessment("food-fish-ras", "water_quality.unionised_ammonia",
               "Un-ionised ammonia-nitrogen in tanks should not exceed 0.05 mg/l.", SRAC, "p. 4",
               "In general, the concentration of un-ionized ammonia-nitrogen in tanks should not "
               "exceed 0.05 mg/l."),
    assessment("food-fish-ras", "comparison.commercial_record",
               "Results have been mixed: notable large-scale business failures, while numerous "
               "small- to medium-scale efforts continue production (1998).", SRAC, "p. 1",
               "While there have been some notable large-scale business failures in this sector, "
               "numerous small- to medium-scale efforts continue production."),
    assessment("food-fish-ras", "cost.capital",
               "Recirculating systems cost $1-4 per pound of annual production to build, against "
               "about 90 cents for ponds in the US Southeast (1998).", SRAC, "p. 6"),
]
RELATIONS = [
    {"technology": "food-fish-ras", "related": "food-fish-pond-culture", "kind": "alternative-to",
     "state": "SUPPORTED", "source": SRAC, "locator": "p. 1",
     "note": "Recirculating systems may offer an alternative to pond aquaculture where water or "
             "land for ponds is lacking."},
    {"technology": "food-aquaponics", "related": "food-fish-ras", "kind": "composed-of",
     "state": "INFERRED",
     "note": "Aquaponics circulates fish-tank water through solids removal and a biofilter and "
             "back, the unit processes SRAC 451 (p. 2) gives for every recirculating system; its "
             "plant beds take part of the treatment. Inferred, not stated by the source."},
]
CAPABILITY = cc.new_cap(
    AQUA, "Farm fish (aquaculture)",
    "Fish raised for food in ponds, tanks or aquaponic systems: stocked, fed, kept in water with "
    "enough oxygen and safe ammonia, nitrite and pH, protected from disease, harvested, and in "
    "cold climates overwintered. Ponds grow much of the fish's food themselves; tank systems "
    "feed complete diets and treat and reuse the water.",
    "Fish for food from ponds, tanks or aquaponics.",
    ["Oxygen loss kills fish quickly: in an intensively stocked tank, within half an hour of "
     "aeration failing.",
     "Fish diseases spread with fish moved between farms and waters."], False,
    ["Which species may be farmed, and where, depends on national rules on water use and "
     "non-native species."])
LINK = {"capability": AQUA, "category": "Food and nutrition", "need": FOOD_NEED,
        "relevance": "supporting", "note": "CM-FOOD FD22", "state": "INFERRED"}
NODE = {"key": "FD22", "capability": AQUA, "optional": True, "covers": {},
        "note": f"Fish farming in ponds, tanks or aquaponics (maintainer decision {DAY})."}
GATE = {"if": {"then": AQUA, "condition": "fish are farmed"}}
IMPROVED = "most of the diet, low inputs"
FISH_QUESTION = "Whether fish rearing is a capability on the food map is the maintainer's decision."
LIBRARY = [("ac-tool-library:items:X218", "capability", AQUA,
            "Aerators keep fish ponds and tanks in oxygen."),
           ("ac-tool-library:items:X219", "implementation", "food-fish-ras",
            "Solids removal is a unit process of every recirculating system (SRAC 451, p. 2)."),
           ("ac-tool-library:items:X220", "capability", AQUA,
            "Grading sorts farmed fish by size.")]


def plan(g):
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = [f"{t['code']} exists" for t in TECHS if t["code"] in impls]
    if AQUA in caps:
        problems.append(f"{AQUA} exists")
    soil = caps.get(SOILLESS)
    if not soil or soil["status"] != "candidate" or FISH_QUESTION not in soil["uncertainties"]:
        problems.append(f"{SOILLESS} is not the candidate with the fish question")
    if "food-aquaponics" not in impls:
        problems.append("no food-aquaponics")
    food = next(n for n in g["needs"] if n["code"] == FOOD_NEED)
    m = copy.deepcopy(food["map"])
    if any(x["key"] == NODE["key"] or x["capability"] == AQUA for x in m["nodes"]):
        problems.append("FD22 exists")
    m["nodes"].append(NODE)
    rules = [r for r in m["rules"] if r.get("label") == IMPROVED]
    if len(rules) != 1:
        problems.append(f"improved rule found {len(rules)} times")
    else:
        rules[0]["expr"]["all"].append(GATE)
    return food, m, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    food, fmap, problems = plan(g)
    print("capability", AQUA, "| technologies", [t["code"] for t in TECHS], "| relations",
          len(RELATIONS), "| assessments", len(ASSESSMENTS), "| FD22 and gate on", FOOD_NEED)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    soil = cap_record(caps[SOILLESS])
    soil["uncertainties"] = [u for u in soil["uncertainties"] if u != FISH_QUESTION]
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision", {
        "decision": "candidate", "decided_by": BY,
        "note": f"Reopened {DAY} for node FD22 ({AQUA}) and its gate at the improved level."})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "Farm fish (aquaculture) on the food map, with pond culture and recirculating "
                   "systems; aquaponics composed of a recirculating fish system",
        "sources": SOURCES, "capabilities": [CAPABILITY, soil], "links": [LINK],
        "needs": [need_row(food, cats, fmap)], "implementations": TECHS,
        "relations": RELATIONS, "assessments": ASSESSMENTS})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    if r["skipped"]:
        return 3
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision", {
        "decision": "approved", "decided_by": BY,
        "note": (f"Approved again {DAY}: node FD22 ({AQUA}, optional, candidate) and its gate at "
                 "the improved level added; thresholds unchanged. Covers the capability "
                 "architecture and acceptance framework only." + previous(food))[:2000]})
    links = []
    for record, kind, target, basis in LIBRARY:
        links.append(call(api, "POST", "/library/links", {
            "record": record, "target_type": kind, "target": target, "basis": basis,
            "status": "candidate", "decided_by": PROPOSER}))
    json.dump({"update": r["update_id"], "library_links": links},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    print("library links", links)
    return 0


def rollback(out, api):
    """The food map and the soilless capability as they were, the new records
    and relations rejected, the candidate library links rejected."""
    pre = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    caps = {c["code"]: c for c in pre["capabilities"]}
    cats = {c["id"]: c["name"] for c in pre["categories"]}
    food = next(n for n in pre["needs"] if n["code"] == FOOD_NEED)
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    g = call(api, "GET", "/graph/export?candidates=true")
    now = {i["code"]: i for i in g["implementations"]}
    cnow = {c["code"]: c for c in g["capabilities"]}
    by = BY + " (rollback)"
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision",
         {"decision": "candidate", "decided_by": by, "note": "Rollback of c2b_aqua.py."})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: aquaculture capability", "capabilities": [cap_record(caps[SOILLESS])],
        "needs": [need_row(food, cats, food["map"])]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for t in TECHS:
        if t["code"] in now and now[t["code"]]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[t['code']]['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "Rollback of c2b_aqua.py."})
    for rel in g["relations"]:
        if any(rel["technology"] == x["technology"] and rel["related"] == x["related"]
               and rel["kind"] == x["kind"] for x in RELATIONS):
            call(api, "POST", f"/graph/relations/{rel['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "Rollback of c2b_aqua.py."})
    if AQUA in cnow:
        call(api, "POST", f"/graph/capabilities/{cnow[AQUA]['id']}/decision",
             {"decision": "rejected", "decided_by": by, "note": "Rollback of c2b_aqua.py."})
    for link in done.get("library_links") or []:
        call(api, "POST", f"/library/links/{link['id']}/decision",
             {"status": "rejected", "decided_by": by, "note": "Rollback of c2b_aqua.py."})
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision",
         {"decision": "approved", "decided_by": food.get("decided_by") or by,
          "note": food.get("decision_note") or ""})
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
