"""Capability review 2026-12-20, second step: the four classification
findings that retire a record, and Group C (maintainer, 2026-12-20).

Retired, merged into a capability that stays:
  gov-ownership-legal, gov-risk-accountability, gov-succession-closure
    -> gov-purpose-scope (legal form and ownership, legal duties and the risks
    the group accepts, handover of roles and winding up become decision rights
    the group agrees);
  mnt-asset-register -> mnt-tasks-triggers (maintenance records) and
    shr-asset-inventory (lending); its technology and design move to
    mnt-tasks-triggers.
Group C:
  mat-organic-processing renamed: residues into useful products, with the
    process limits and exclusions of graph-review 308;
  ws-forging split: forging stays, heat treatment is the new ws-heat-treatment
    (no live capability covered it), placed beside it on CM-WORKSHOP;
  food-animal-feed recomposed to the function nothing else holds, conserving
    forage; growing, storage and rations stay with existing capabilities;
  water-treatment-selection bounded: classes, specialist assessment,
    retesting, residuals, its neighbours;
  skl-competence-assessment renamed: assess practical competence;
    qualifications and renewal are requirements of the task.

CM-GOVERNANCE, CM-MAINTENANCE, CM-SHARED and CM-WORKSHOP are reopened, changed
in the one graph update and approved again; gov-purpose-scope and the moved
technology likewise. The Group C records are safety-critical candidates:
review_due queues their graph-reviews and the maintainer decides.

    retire.py API OUT/ [--apply]
    retire.py --rollback OUT/ API
"""
import copy
import importlib.util
import json
import os
import re
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "..")
spec = importlib.util.spec_from_file_location(
    "capcorrect", os.path.join(G, "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
spec = importlib.util.spec_from_file_location(
    "mapops", os.path.join(G, "2026-12-18-phase7", "mapops.py"))
mo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mo)
call, previous = cc.call, cc.previous


def clip(text, n=2000):
    return text if len(text) <= n else text[:n - 1] + "…"

DAY = "2026-12-20"
BY = "maintainer (Karl Sullivan; capability review 2026-12-20, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), capability review 2026-12-20"
WHY = "external capability review 2026-12-20"
MERGED = f"merged here {DAY} ({WHY})"

RETIRE = {
    "gov-ownership-legal": "merged into gov-purpose-scope. Legal form and asset ownership are "
                           "decision rights the group agrees; formation paperwork is procedure.",
    "gov-risk-accountability": "merged into gov-purpose-scope. Legal duties and insurance go with "
                               "the activities that carry them; decisions on the risks the group "
                               "accepts stay with its governance.",
    "gov-succession-closure": "merged into gov-purpose-scope. Handing over roles stays with "
                              "governance; winding up is a procedure under the group's rules.",
    "mnt-asset-register": "merged into mnt-tasks-triggers (maintenance records) and "
                          "shr-asset-inventory (lending). A register is a supporting record of "
                          "those functions.",
}

MOVE_IMPL = {"mnt-maintenance-software": "mnt-tasks-triggers",
             "cmms-ghana-mems": "mnt-tasks-triggers"}

TASKS = {"map:CM-MAINTENANCE:MNT-R1": {"subject": "mnt-tasks-triggers", "node": "MNT03",
                                       "capabilities": ["mnt-tasks-triggers"]}}


def route(name, access):
    return {"name": name, "access": access}


EDIT = {
    "gov-purpose-scope": {
        "description": "Written rules agreed by those taking part: the group's purpose, "
                       "beneficiaries and limits; who may join and leave, and members' rights and "
                       "duties; who may decide and spend what, how conflicts of interest are "
                       "handled and who acts in an emergency. The rules settle the group's legal "
                       "form (association, cooperative, company or written agreement) and who owns "
                       "its assets, chosen with legal, tax and insurance advice; the legal duties, "
                       "permits and insurance its activities need and the risks it accepts; who "
                       "takes over each role when someone leaves; and how the group is wound up "
                       "and its assets passed on.",
        "purpose": "Members know what the group is for, who decides, who owns what, and what "
                   "happens when someone leaves or the group ends.",
        "failure_modes": [
            "Assets bought together with no agreed owner, so a departure or dispute leaves them "
            "contested.",
            "An uninsured liability or a missed legal duty falling on individual members.",
            "A key person leaving with no one able to take over their role."],
        "routes+": ["gov-ownership-legal", "gov-risk-accountability", "gov-succession-closure"],
    },
    "mat-organic-processing": {
        "name": "Convert organic residues into useful products",
        "description": "Suitable organic residues (kitchen and garden waste, crop residues, "
                       "manure, bedding and untreated timber residues) converted into soil "
                       "amendments, recovered nutrients, biogas or other useful materials by hot "
                       "composting, vermicomposting or anaerobic digestion, with contamination, "
                       "emissions and residual waste managed. Hot composting holds the "
                       "temperature and time that kill pathogens and weed seeds (55 °C or more for "
                       "3 days in a vessel or aerated pile, or for 15 days with 5 turnings in a "
                       "windrow), from a carbon to nitrogen ratio of about 25-40:1 at 40-60% "
                       "moisture. Vermicomposting does not sanitise: manure goes through a hot "
                       "stage first. Digesters run mesophilic (35-38 °C) or thermophilic "
                       "(50-55 °C) with 15-20 days' retention or more. Treated or painted timber "
                       "and human excreta (san-excreta-treatment) are excluded. Compost and "
                       "digestate serve soil-cover-organic-matter and soil-nutrient-acidity; "
                       "biogas is a cooking fuel (clean-cooking).",
        "purpose": "Organic residues returned to the land as compost and nutrients, or used as "
                   "energy, without spreading pathogens or contaminants.",
        "failure_modes+": [
            "Vermicompost, or compost from manure that never reached a hot stage, carrying "
            "pathogens onto food crops.",
            "Preservative-treated or painted timber in the feedstock putting arsenic, chromium or "
            "other contaminants into compost.",
            "Biogas leaking into an explosive mixture (5-15% methane in air) near flames or "
            "sparks.",
            "Hydrogen sulphide or oxygen-depleted air killing people who enter digesters, pits or "
            "tanks.",
            "Spontaneous combustion in large compost or wood-chip piles.",
            "Bioaerosols and fungal spores from turning compost harming people with weak lungs "
            "or immunity.",
            "Ammonia and methane released from badly managed manure heaps."],
    },
    "ws-forging": {
        "name": "Forge metal parts",
        "description": "Steel, iron and other metals heated and shaped by hammer, press or rolls "
                       "into tools and parts of the required form and dimensions, by a smith or a "
                       "local forge, with the forge, anvil and work area laid out for hot work. "
                       "Setting hardness and toughness afterwards is ws-heat-treatment.",
        "failure_modes": [
            "Burns from hot stock, tools and the fire.",
            "Eye and face injuries from flying scale.",
            "Hearing damage from repeated hammer and anvil impact noise.",
            "Hands crushed under a power hammer or press.",
            "Fire or explosion from a leaking propane or LPG forge supply.",
            "Carbon monoxide from forge fires indoors.",
            "Zinc fume fever from heating galvanised steel."],
    },
    "food-animal-feed": {
        "name": "Conserve forage as hay and silage",
        "description": "Grass and other forage cut at the right stage and conserved for winter "
                       "feeding: hay dried in the field or barn to a safe moisture before baling "
                       "and stored dry under cover; silage or haylage compacted and sealed in "
                       "clamps, pits or wrapped bales to keep air out; conserved feed checked for "
                       "heating, mould and spoilage before it is fed. Growing the forage is "
                       "food-soil-preparation, food-sowing-transplanting and food-harvesting; "
                       "grain and press cake are stored under store-hermetic-dry-storage; rations "
                       "stay with each livestock capability.",
        "failure_modes": [
            "Hay baled damp heating and catching fire.",
            "Mouldy or soil-contaminated silage causing listeriosis or mycotoxin poisoning, with "
            "mycotoxins passing into milk.",
            "Botulism from wrapped silage contaminated with soil or animal carcasses.",
            "Silage effluent reaching water.",
            "Nitrate poisoning from forage stressed by drought or heavy fertiliser, and prussic "
            "acid poisoning from sorghum-type forage after frost.",
            "Nitrogen dioxide (silo gas) in and around enclosed silos in the weeks after filling, "
            "killing or causing delayed lung injury.",
            "Farmer's lung and other organic dust disease from handling mouldy hay.",
            "Tractors overturning on silage clamps, and clamp faces collapsing onto people."],
        "routes": [route("Field- or barn-dried hay", "practice"),
                   route("Wrapped bale silage or haylage", "practice"),
                   route("Clamp or pit silage", "practice"),
                   route("Bought hay or silage", "purchase")],
    },
    "water-treatment-selection": {
        "name": "Remove dissolved and chemical contaminants from water",
        "description": "Dissolved chemical and radiological contaminants found by source tests "
                       "(arsenic, fluoride, nitrate, iron, manganese, uranium, radon, pesticides "
                       "and others) removed by a treatment matched to each one: adsorption, ion "
                       "exchange, aeration, oxidation and filtration, or reverse osmosis. "
                       "Effectiveness shown by retesting the treated water at commissioning and on "
                       "a schedule set by media life. Spent media, regenerant brine, reverse "
                       "osmosis concentrate and backwash disposed of as their contaminant "
                       "requires. Radionuclides, and concentrations above what a household system "
                       "is certified for, need a specialist's assessment and certified equipment. "
                       "Testing is water-quality-testing; turbidity and pathogen removal are "
                       "water-filtration and water-disinfection; lead from plumbing is controlled "
                       "by water-distribution's materials.",
        "failure_modes+": [
            "Nitrate left above the limit in water given to infants, causing "
            "methaemoglobinaemia.",
            "Radon from well water released indoors; activated carbon used for radon building up "
            "gamma-emitting decay products."],
    },
    "skl-competence-assessment": {
        "name": "Assess practical competence",
        "description": "Whether a person can perform a defined task to the required standard, "
                       "determined by observation, practical demonstration and assessment against "
                       "stated criteria and stop conditions, in proportion to the task's hazard, "
                       "and recorded. Qualifications, legal authorisations and renewal dates are "
                       "requirements of the task where the law or the hazard calls for them. "
                       "Reassessment follows a lapse, a change of equipment or method, or a "
                       "modification to a shared item that can injure.",
        "purpose": "People shown able to do a task to its standard before they do it "
                   "unsupervised.",
        "failure_modes": [
            "Competence assumed from attendance.",
            "Competence lapsing without renewal or reassessment.",
            "No reassessment after the equipment, the method or a shared item is changed.",
            "An assessor not competent in the task, or assessing their own trainees with no "
            "check of the assessment."],
    },
}

NEW = {
    "code": "ws-heat-treatment", "name": "Heat-treat metals",
    "description": "Steel and other metals hardened, tempered, annealed, normalised or "
                   "case-hardened to a specified hardness, toughness or machinability by "
                   "controlled heating, holding and cooling: the steel identified first (by its "
                   "marking, or by spark and trial hardening for scrap), temperatures measured by "
                   "thermocouple or judged by colour and magnet only where the tolerance allows, "
                   "quenched in a medium suited to the steel, and the result checked by file, "
                   "hardness test or a trial piece. Done in a forge, kiln or furnace, or by a "
                   "heat-treatment service.",
    "purpose": "Tools, springs and parts with the hardness and toughness their use needs.",
    "failure_modes": [
        "A tool left too hard and brittle, so it chips or shatters in use, or too soft, so it "
        "bends or wears quickly.",
        "Quench cracking or distortion from too severe a quench for the steel.",
        "Quench oil above its flash point catching fire; water in hot oil flashing to steam.",
        "Burns from hot work and furnaces; carbon monoxide from fuel-fired furnaces indoors.",
        "Scrap steel of unknown composition treated by guesswork, with no test of the result.",
        "Molten nitrate salt baths reacting violently with water or organic matter."],
    "uncertainties": ["Which steels are available locally, and their heat-treatment data."],
    "routes": [route("Forge, kiln or furnace", "fabricate"), route("Heat-treatment service", "service")],
    "links": [("Autonomy and self-determination", "local-make-and-repair"),
              ("Manufacturing and fabrication", None)],
}

# Capability codes the new text names.
NAMED = ("san-excreta-treatment", "soil-cover-organic-matter", "soil-nutrient-acidity",
         "clean-cooking", "ws-heat-treatment", "food-soil-preparation", "food-sowing-transplanting",
         "food-harvesting", "store-hermetic-dry-storage", "water-quality-testing",
         "water-filtration", "water-disinfection", "water-distribution")

# (capability, requires, kind, condition, note)
DEPS_NEW = [
    ("care-safeguarding", "gov-purpose-scope", "requires", "organised service",
     f"CM-CARE CARE07 -> GOV01 (moved {DAY} from care-safeguarding -> gov-risk-accountability, {WHY})"),
    ("shr-asset-inventory", "gov-purpose-scope", "requires", "",
     "controlling instruction 2026-12-15, section 4: shared-asset merge (moved "
     f"{DAY} from shr-asset-inventory -> gov-ownership-legal, {WHY})"),
    ("shr-asset-inventory", "mnt-tasks-triggers", "benefits-from", "",
     f"CM-SHARED SHR03 -> MNT03 (moved {DAY} from shr-asset-inventory -> mnt-asset-register, {WHY})"),
    ("ws-forging", "ws-heat-treatment", "benefits-from",
     "forged tools or parts need a set hardness", f"{WHY}: forging and heat treatment separated"),
    ("clean-cooking", "mat-organic-processing", "benefits-from", "biogas is used for cooking",
     f"{WHY}: energy from organic residues"),
]


# ---------------------------------------------------------------- maps
def node(m, key):
    return next(x for x in m["nodes"] if x["key"] == key)


def strip_node(m, key, code):
    m["nodes"] = [x for x in m["nodes"] if x["key"] != key]
    for r in m["rules"]:
        r["expr"] = mo.strip(r["expr"], code)


def edit_maps(maps):
    out = {k: copy.deepcopy(v) for k, v in maps.items()}
    m = out["CM-GOVERNANCE"]
    for key, code in (("GOV02", "gov-ownership-legal"), ("GOV06", "gov-risk-accountability"),
                      ("GOV09", "gov-succession-closure")):
        strip_node(m, key, code)
    node(m, "GOV01")["note"] = (
        "Includes legal form and asset ownership, legal duties and the risks the group accepts, "
        "handover of roles and winding up (GOV02, GOV06 and GOV09 " + MERGED + "). Exit terms "
        "agreed from the minimum level; succession and closure planned at the improved level.")
    rule = next(r for r in m["rules"] if r["level"] == "minimum")
    rule["note"] = ("At this level GOV05 and the exit terms in GOV01 are agreed rules (basic "
                    "finances, exit terms), not working controls.")
    m = out["CM-MAINTENANCE"]
    strip_node(m, "MNT01", "mnt-asset-register")
    node(m, "MNT03")["note"] = ("Asset records (owner, keeper, location, model, condition, limits "
                                "on use, instructions) kept as part of planned maintenance; MNT01 "
                                + MERGED + ".")
    rule = next(r for r in m["rules"] if r["level"] == "minimum")
    rule["note"] = ("Plus applicable instructions. Every critical asset recorded with a named "
                    "keeper and its safe-use condition when it is checked (MNT04) or repaired "
                    "(MNT06).")
    m = out["CM-SHARED"]
    note = node(m, "SHR09")["note"]
    strip_node(m, "SHR09", "mnt-asset-register")
    node(m, "SHR03")["note"] = note
    m = out["CM-WORKSHOP"]
    m["nodes"].append({"key": "W19", "note": f"Placed {DAY}: separated from ws-forging ({WHY}).",
                       "covers": {}, "optional": True, "capability": "ws-heat-treatment"})
    rule = next(r for r in m["rules"] if r["level"] == "improved")
    rule["expr"] = mo.make_cond(rule["expr"], "ws-forging", "tools or parts are forged locally")
    rule["expr"]["all"].append({"if": {"then": "ws-heat-treatment",
                                       "condition": "tools or parts are hardened, tempered or "
                                                    "annealed locally"}})
    return out


# ---------------------------------------------------------------- plan
def plain(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def try_call(api, method, path, body):
    try:
        return call(api, method, path, body), None
    except urllib.error.HTTPError as e:
        return None, f"{e.code} {e.read().decode()[:300]}"


def plan(g):
    problems = []
    caps = {c["code"]: c for c in g["capabilities"]}
    for code in list(RETIRE) + list(EDIT) + ["mnt-tasks-triggers", "shr-asset-inventory"]:
        if code not in caps:
            problems.append(f"{code}: not live")
    if NEW["code"] in caps:
        problems.append(f"{NEW['code']}: already exists")
    for code in RETIRE:
        if caps.get(code, {}).get("status") != "approved":
            problems.append(f"{code}: {caps.get(code, {}).get('status')}, expected approved")
    rows = []
    for code, e in EDIT.items():
        rec = cc.cap_record(caps[code])
        for k in ("name", "description", "purpose", "failure_modes"):
            if k in e:
                rec[k] = e[k]
        rec["failure_modes"] = rec["failure_modes"] + e.get("failure_modes+", [])
        if "routes" in e:
            rec["routes"] = [dict(r) for r in e["routes"]]
        for old in e.get("routes+", []):
            have = {r["name"] for r in rec["routes"]}
            rec["routes"] += [r for r in cc.cap_record(caps[old])["routes"] if r["name"] not in have]
        if len(rec["routes"]) > 12:
            problems.append(f"{code}: {len(rec['routes'])} routes")
        rows.append(rec)
    new = cc.new_cap(NEW["code"], NEW["name"], NEW["description"], NEW["purpose"],
                     NEW["failure_modes"], True, NEW["uncertainties"])
    new["routes"] = [dict(r) for r in NEW["routes"]]
    rows.append(new)
    # The API's naming rules, and codes named in the new text.
    live = {c: plain(x["name"]) for c, x in caps.items() if c not in RETIRE}
    live.update({r["code"]: plain(r["name"]) for r in rows})
    for rec in rows:
        if re.match(r"(?i)^(obtain|buy|purchase|procure|acquire)\b", rec["name"]) or \
                re.search(r"[A-Z]", rec["name"][1:]):
            problems.append(f"{rec['code']}: name {rec['name']!r}")
        if [c for c, p in live.items() if c != rec["code"] and p == live[rec["code"]]]:
            problems.append(f"{rec['code']}: name {rec['name']!r} taken")
    for code in NAMED:
        if code not in live:
            problems.append(f"the new text names {code}, not a live capability")
    # Maps.
    by_key = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    keys = ["CM-GOVERNANCE", "CM-MAINTENANCE", "CM-SHARED", "CM-WORKSHOP"]
    after = edit_maps({k: by_key[k]["map"] for k in keys})
    for k, n in by_key.items():
        m = after.get(k, n["map"])
        named = {x["capability"] for x in m["nodes"]}
        for r in m["rules"]:
            named |= set(mo.refs(r["expr"]))
        if named & set(RETIRE):
            problems.append(f"{k}: still names {sorted(named & set(RETIRE))}")
        if k in after:
            nodes = {x["capability"] for x in m["nodes"]}
            for r in m["rules"]:
                stray = [c for c in mo.refs(r["expr"]) if c not in nodes and c not in m["sets"]]
                if stray:
                    problems.append(f"{k} {r['level']}: names {stray} with no node")
    cats = {c["id"]: c["name"] for c in g["categories"]}
    needs = [cc.need_row(by_key[k], cats, after[k]) for k in keys]
    # Edges.
    deps_live = {(d["capability"], d["requires"]): d for d in g["dependencies"]}
    deps = []
    for a, b, kind, cond, note in DEPS_NEW:
        if (a, b) in deps_live:
            problems.append(f"dependency {a} -> {b} exists")
        deps.append({"capability": a, "requires": b, "kind": kind, "note": note,
                     "state": "INFERRED", "source": None, "locator": "", "any_group": "",
                     "condition": cond, "phase": ""})
    deps_reject = sorted(k for k in deps_live if k[0] in RETIRE or k[1] in RETIRE)
    links = [{"capability": NEW["code"], "category": cat, "need": need, "relevance": "supporting",
              "state": "INFERRED",
              "note": (f"Map placement ({WHY}, {DAY})." if need else f"Technical domain ({WHY}, {DAY}).")}
             for cat, need in NEW["links"]]
    links_reject = sorted((l["capability"], l["category"], l.get("need")) for l in g["links"]
                          if l["capability"] in RETIRE)
    impls = {i["code"]: i for i in g["implementations"]}
    for code, to in MOVE_IMPL.items():
        if code not in impls:
            problems.append(f"implementation {code}: not live")
    under = sorted(i["code"] for i in g["implementations"]
                   if i["capability"] in RETIRE and i["code"] not in MOVE_IMPL)
    if under:
        problems.append(f"implementations under retiring records not moved: {under}")
    return {"rows": rows, "needs": needs, "maps": keys, "deps": deps, "deps_reject": deps_reject,
            "links": links, "links_reject": links_reject, "problems": problems,
            "by_key": by_key}


def impl_rows(g, source_keys):
    impls = {i["code"]: i for i in g["implementations"]}
    rows = []
    for code in sorted(MOVE_IMPL, key=lambda c: impls[c]["kind"] != "technology"):
        i = impls[code]
        rec = cc.impl_record(i, source_keys)
        rec.update(capability=MOVE_IMPL[code], kind=i["kind"], parent=i.get("parent"))
        rows.append(rec)
    return rows


def details(api, codes):
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    deps, links = {}, {}
    for code in sorted(codes):
        if code not in ids:
            continue
        d = call(api, "GET", f"/graph/capabilities/{ids[code]}")
        for e in d["requires"] + d.get("required_by", []):
            deps[(e["capability"], e["requires"])] = e
        for l in d["serves"]:
            links[(l["capability"], l["category"], l.get("need"))] = l
    return ids, deps, links


def tasks_now(api):
    return {t["key"]: t for t in call(api, "GET", "/library/tasks?limit=5000")}


def show(p):
    for rec in p["rows"]:
        print(f"\n{rec['code']} | {rec['name']}\n  {rec['description']}\n  purpose: {rec['purpose']}")
        for f in rec["failure_modes"]:
            print("  -", f)
        print("  routes:", ", ".join(r["name"] for r in rec["routes"]))
    for row in p["needs"]:
        m = row["map"]
        print(f"\n{m['key']}: nodes {[x['key'] + ' ' + x['capability'] for x in m['nodes']]}")
        for r in m["rules"]:
            print(f"  {r['level']}: {json.dumps(r['expr'])} | {r['note']}")
    print("\ndependencies posted:", *[f"{d['capability']} -> {d['requires']} ({d['kind']})"
                                      for d in p["deps"]], sep="\n  ")
    print("dependencies rejected:", *[f"{a} -> {b}" for a, b in p["deps_reject"]], sep="\n  ")
    print("links rejected:", *p["links_reject"], sep="\n  ")


# ---------------------------------------------------------------- apply
def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    p = plan(g)
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    impls = impl_rows(g, source_keys)
    tasks = tasks_now(api)
    for k in TASKS:
        if tasks.get(k, {}).get("status") != "open":
            p["problems"].append(f"task {k}: not open")
    payload = {"origin": "maintainer", "proposed_by": PROPOSER,
               "summary": f"{WHY}: four records retired, Group C",
               "capabilities": p["rows"], "implementations": impls, "dependencies": p["deps"],
               "links": p["links"], "needs": p["needs"]}
    json.dump(payload, open(os.path.join(out, "payload.json"), "w"), indent=1)
    print(f"graph revision {g['graph_revision']} | capabilities {len(p['rows'])} | retired "
          f"{len(RETIRE)} | implementations moved {len(impls)} | maps {len(p['maps'])} | "
          f"dependencies posted {len(p['deps'])}, rejected {len(p['deps_reject'])} | links posted "
          f"{len(p['links'])}, rejected {len(p['links_reject'])} | tasks {len(TASKS)}")
    if "--show" in argv or "--apply" not in argv:
        show(p)
    if p["problems"]:
        print("PROBLEMS:", *p["problems"], sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump({"graph": g, "tasks": {k: tasks[k] for k in TASKS}},
              open(os.path.join(out, "pre.json"), "w"))
    done = {"reopened": [], "deps": [], "links": [], "tasks": [], "retired": [], "approved": [],
            "refused": [], "problems": []}

    def save():
        json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)

    caps = {c["code"]: c for c in g["capabilities"]}
    imap = {i["code"]: i for i in g["implementations"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    touched = set(RETIRE) | {d["capability"] for d in p["deps"]} | {NEW["code"]}

    # 1. Reopen the approved records the update changes.
    for k in p["maps"]:
        n = p["by_key"][k]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY} for the {WHY}." + previous(n))})
            done["reopened"].append(["needs", n["code"], need_ids[n["code"]]])
            save()
    for code in EDIT:
        c = caps[code]
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY}: changed under the {WHY}." + previous(c))})
            done["reopened"].append(["capabilities", code, c["id"]])
            save()
    for code, to in MOVE_IMPL.items():
        i = imap[code]
        if i["status"] == "approved":
            call(api, "POST", f"/graph/implementations/{i['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY}: moves to {to} under the {WHY}." + previous(i))})
            done["reopened"].append(["implementations", code, i["id"]])
            save()
    save()

    # 2. One graph update.
    r = call(api, "POST", "/graph/updates", payload)
    done["update"], done["counts"], done["skipped"] = r["update_id"], r["counts"], r["skipped"]
    save()
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    if r["skipped"]:
        print("STOPPED: the update skipped records; nothing decided. Roll back with --rollback.")
        return 3

    # 3. Edges.
    ids, deps_now, links_now = details(api, touched)
    for a, b in p["deps_reject"]:
        e = deps_now.get((a, b))
        if e is None or e["status"] != "active":
            done["problems"].append(f"dependency {a} -> {b}: not active before rejection")
            continue
        call(api, "POST", f"/graph/dependencies/{e['id']}/decision",
             {"decision": "rejected", "decided_by": BY,
              "note": f"{WHY} ({DAY}): {a if a in RETIRE else b} retired."})
        done["deps"].append({"id": e["id"], "was": "active", "now": "rejected"})
    for d in p["deps"]:
        e = deps_now.get((d["capability"], d["requires"]))
        if e is None:
            done["problems"].append(f"dependency {d['capability']} -> {d['requires']}: not stored")
            continue
        done["deps"].append({"id": e["id"], "was": None, "now": "active"})
        if e["status"] != "active":
            call(api, "POST", f"/graph/dependencies/{e['id']}/decision",
                 {"decision": "approved", "decided_by": BY, "note": f"Posted by the {WHY} ({DAY})."})
    for key in p["links_reject"]:
        l = links_now.get(key)
        if l is None or l["status"] != "active":
            done["problems"].append(f"link {key}: not active before rejection")
            continue
        call(api, "POST", f"/graph/links/{l['id']}/decision",
             {"decision": "rejected", "decided_by": BY,
              "note": f"{key[0]} retired ({WHY}, {DAY})."})
        done["links"].append({"id": l["id"], "was": "active", "now": "rejected"})
    for row in p["links"]:
        key = (row["capability"], row["category"], row["need"])
        l = links_now.get(key)
        if l is None:
            done["problems"].append(f"link {key}: not stored")
            continue
        done["links"].append({"id": l["id"], "was": None, "now": "active"})
        if l["status"] != "active":
            call(api, "POST", f"/graph/links/{l['id']}/decision",
                 {"decision": "approved", "decided_by": BY, "note": f"Posted by the {WHY} ({DAY})."})
    save()

    # 4. The open research task on a retiring record.
    pre_tasks = json.load(open(os.path.join(out, "pre.json")))["tasks"]
    for key, change in TASKS.items():
        t = copy.deepcopy(pre_tasks[key])
        t["subject"] = change["subject"]
        t["detail"].update(node=change["node"], capabilities=change["capabilities"])
        call(api, "POST", "/library/tasks", {
            "decided_by": BY,
            "tasks": [{k: t[k] for k in ("key", "kind", "subject", "title", "priority", "detail")}]})
        done["tasks"].append(key)
    save()

    # 5. Retire.
    for code, where in RETIRE.items():
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
             {"decision": "rejected", "decided_by": BY,
              "note": clip(f"Superseded {DAY} ({WHY}): {where}" + previous(c))})
        done["retired"].append(code)
    save()

    # 6. Approve again what was approved before.
    for kind, code, rid in done["reopened"]:
        if kind == "needs":
            n = next(n for n in p["by_key"].values() if n["code"] == code)
            body = {"decision": "approved", "decided_by": BY,
                    "note": f"Approved again {DAY} by the maintainer with the {WHY} (update "
                            f"{r['update_id']}). Covers the capability architecture and acceptance "
                            "framework only, not its capabilities, technologies or designs."
                            + previous(n)}
        elif kind == "capabilities":
            body = {"decision": "approved", "decided_by": BY,
                    "note": f"Approved again {DAY} by the maintainer with the {WHY}: "
                            + ", ".join(e for e in EDIT[code].get("routes+", [])) + " merged in."
                            + previous(caps[code])}
        else:
            i = imap[code]
            body = {"decision": "approved", "decided_by": BY,
                    "note": f"Approved again {DAY}: content unchanged, moved to {MOVE_IMPL[code]} "
                            f"with the {WHY}." + previous(i)}
            if i.get("independent_check"):
                body["independent_check"] = i["independent_check"]
        body["note"] = clip(body["note"])
        _, err = try_call(api, "POST", f"/graph/{kind}/{rid}/decision", body)
        (done["refused"] if err else done["approved"]).append([kind, code] + ([err] if err else []))
    save()
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    print("revision", after["graph_revision"], "| export problems", after["problems"])
    print("approved again:", *[x[1] for x in done["approved"]])
    for x in done["refused"]:
        print("NOT APPROVED:", *x)
    for x in done["problems"]:
        print("PROBLEM:", x)
    return 0 if not (done["refused"] or done["problems"]) else 3


# ---------------------------------------------------------------- rollback
def rollback(out, api):
    pre = json.load(open(os.path.join(out, "pre.json")))
    g, tasks = pre["graph"], pre["tasks"]
    done = json.load(open(os.path.join(out, "done.json")))
    by = BY + " (rollback)"
    p = plan(g)
    caps = {c["code"]: c for c in g["capabilities"]}
    imap = {i["code"]: i for i in g["implementations"]}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}

    def set_status(kind, rid, decision):
        call(api, "POST", f"/graph/{kind}/{rid}/decision",
             {"decision": decision, "decided_by": by, "note": "rollback"})

    now = call(api, "GET", "/graph/export?candidates=true")
    cnow = {c["code"]: c for c in now["capabilities"]}
    inow = {i["code"]: i for i in now["implementations"]}
    for k in p["maps"]:
        set_status("needs", need_ids[p["by_key"][k]["code"]], "candidate")
    for code in list(EDIT) + list(RETIRE):
        if cnow.get(code, {}).get("status") != "candidate":
            set_status("capabilities", ids.get(code) or caps[code]["id"], "candidate")
    for code in MOVE_IMPL:
        if inow.get(code, {}).get("status") not in (None, "candidate"):
            set_status("implementations", imap[code]["id"], "candidate")
    irecs = [cc.impl_record(imap[c], source_keys) | {"kind": imap[c]["kind"],
                                                     "parent": imap[c].get("parent")}
             for c in sorted(MOVE_IMPL, key=lambda c: imap[c]["kind"] != "technology")]
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": f"rollback: {WHY}, retirements and Group C",
        "capabilities": [cc.cap_record(caps[c]) for c in EDIT], "implementations": irecs,
        "needs": [cc.need_row(p["by_key"][k], cats, p["by_key"][k]["map"]) for k in p["maps"]]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for x in done["deps"]:
        set_status("dependencies", x["id"], "rejected" if x["was"] is None else "approved")
    for x in done["links"]:
        set_status("links", x["id"], "rejected" if x["was"] is None else "approved")
    for key in done["tasks"]:
        t = tasks[key]
        call(api, "POST", "/library/tasks", {"decided_by": by, "tasks": [
            {k: t[k] for k in ("key", "kind", "subject", "title", "priority", "detail")}]})
    if NEW["code"] in ids:
        set_status("capabilities", ids[NEW["code"]], "rejected")
    failed = []

    def restore(kind, rid, rec):
        _, err = try_call(api, "POST", f"/graph/{kind}/{rid}/decision", {
            "decision": rec["status"] if rec["status"] != "approved" else "approved",
            "decided_by": rec.get("decided_by") or by, "note": rec.get("decision_note") or "",
            **({"independent_check": rec["independent_check"]}
               if rec["status"] == "approved" and rec.get("independent_check") else {})})
        if err:
            failed.append((kind, rec["code"], err))

    for code in list(EDIT) + list(RETIRE):
        restore("capabilities", caps[code]["id"], caps[code])
    for code in MOVE_IMPL:
        restore("implementations", imap[code]["id"], imap[code])
    for k in p["maps"]:
        n = p["by_key"][k]
        restore("needs", need_ids[n["code"]], n)
    for x in failed:
        print("NOT RESTORED:", *x)
    print("rolled back" if not failed else f"rolled back except {len(failed)}")
    return 0 if not failed else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
