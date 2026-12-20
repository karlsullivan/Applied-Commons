"""Second candidate technologies for capabilities that had only one
(maintainer, 2026-12-20: "Are there other technologies that you can work on
for half an hour or so?"): timber drying and grading, metal cutting, digital
fabrication and stock storage first (woodshop share), then first aid,
ventilation, grain storage, soil preparation and poultry.

As in gaps19.py and gaps28.py: generic technologies with sources; SUPPORTED
claims repeat a passage quoted from the source, INFERRED ones rest on a
source located but not read in full. Not an independent check: the
capability ranking step queues a graph review of each. A new source whose
address is already in the graph reuses that source's key.

    second14.py API OUT/ [--apply] [--show]
    second14.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "p4", os.path.join(HERE, "..", "2026-12-17-phase4", "p4_designs.py"))
p4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p4)
call = p4.call

DAY = "2026-12-20"
BY = "maintainer (go-ahead 2026-12-20; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), second technologies 2026-12-20"
WHY = ("second technologies for capabilities with one (timber, metal, fabrication, storage, first aid, "
       "ventilation, grain storage, soil preparation, poultry); sources located and read in summary by "
       "Claude Code, not an independent check")


def S(key, title, uri=None, family="web", source_type="web", q="medium", auth="unknown",
      lic="unknown", rev=None, bib=None):
    d = {"key": key, "family": family, "source_type": source_type, "title": title, "uri": uri,
         "source_quality": q, "source_authority": auth, "license_original": lic,
         "bibliographic": bib or {}}
    if rev:
        d["revision"] = rev
    return d


US = "US government work, public domain"
EXT = "established-reference"
SOURCES = [
    S("vt-420-030-solar-kiln", "Virginia Cooperative Extension 420-030: Design and operation of a "
      "solar-heated dry kiln (Bond)", "https://pubs.ext.vt.edu/420/420-030/420-030.html", "vt-extension",
      "web", "high", EXT),
    S("fpl-ah188-dry-kiln-manual", "Dry kiln operator's manual (USDA Agriculture Handbook 188, revised "
      "1991, ed. Simpson)", "https://research.fs.usda.gov/treesearch/7164", "usda-fpl", "book_manual",
      "high", EXT, US, "1991"),
    S("fs-wood-id-hand-lens", "Wiedenhoeft, Identification of Central American Woods, chapter 3: Correct "
      "use of a hand lens", "https://research.fs.usda.gov/treesearch/42219", "usda-fpl", "book_manual",
      "high", EXT, rev="2011"),
    S("fpl-wood-handbook-ch13", "Wood Handbook (FPL-GTR-282), chapter 13: Drying and control of moisture "
      "content and dimensional changes", "https://research.fs.usda.gov/treesearch/62261", "usda-fpl",
      "book_manual", "high", EXT, US, "2021"),
    S("osha-1910-253-oxy-fuel", "OSHA 29 CFR 1910.253: Oxygen-fuel gas welding and cutting",
      "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.253", "osha", "standard",
      "high", "standards-body", US),
    S("osha-1910-215-abrasive-wheels", "OSHA 29 CFR 1910.215: Abrasive wheel machinery",
      "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.215", "osha", "standard",
      "high", "standards-body", US),
    S("niosh-2024-103-3d-printing", "NIOSH 2024-103: Approaches to safe 3D printing",
      "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf", "niosh", "technical_collection",
      "high", EXT, US, "2024"),
    S("mit-ehs-0240-3d-printers", "MIT EHS 0240: 3D printer safety guidance",
      "https://ehs.mit.edu/wp-content/uploads/EHS_0240.pdf", "mit-ehs", "web", "medium", EXT),
    S("hse-hsg76-warehousing", "HSE HSG76: Warehousing and storage: a guide to health and safety",
      "https://www.hse.gov.uk/pubns/books/hsg76.htm", "hse", "book_manual", "high", "standards-body",
      "Open Government Licence", bib={"isbn": "9780717662258"}),
    S("nhlbi-defibrillators", "NHLBI: Defibrillators", "https://www.nhlbi.nih.gov/health/defibrillators",
      "nhlbi", "web", "high", EXT, US),
    S("fda-aeds-public-places", "US FDA consumer update: How AEDs in public places can restart hearts",
      "https://www.fda.gov/consumers/consumer-updates/how-aeds-public-places-can-restart-hearts", "us-fda",
      "web", "high", EXT, US),
    S("basc-bathroom-exhaust-fans", "Building America Solution Center: Bathroom exhaust fans",
      "https://basc.pnnl.gov/resource-guides/bathroom-exhaust-fans", "pnnl-basc", "web", "high", EXT, US),
    S("fao-t1838e-farm-storage", "FAO: Alternative storage technology at farm/village level (T1838E)",
      "https://www.fao.org/4/T1838E/T1838E14.HTM", "fao", "book_manual", "medium", EXT),
    S("fao-news-postharvest-silos", "FAO newsroom: Post-harvest losses aggravate hunger (household metal "
      "silos)", "https://www.fao.org/newsroom/detail/Post-harvest-losses-aggravate-hunger/en", "fao",
      "web", "medium", EXT),
    S("agrability-walk-behind-tractor", "AgrAbility toolbox: Walk-behind tractor",
      "https://www.agrability.org/new-toolbox/2078/", "agrability", "web", "low", "practitioner"),
    S("umn-reducing-tillage-garden", "University of Minnesota Extension: Reducing tillage in your garden",
      "https://extension.umn.edu/gardening-minnesota/reducing-tillage-your-garden", "umn-extension",
      "web", "medium", EXT),
    S("cornell-permanent-beds", "Cornell Small Farms Program: Why permanent beds? (reduced tillage trial)",
      "https://smallfarms.cornell.edu/2019/07/permanent-beds/", "cornell-small-farms", "web", "medium",
      "practitioner"),
    S("psu-small-scale-poultry-housing", "Penn State Extension: Small-scale poultry housing",
      "https://extension.psu.edu/small-scale-poultry-housing", "penn-state-extension", "web", "medium", EXT),
    S("fao-y5169e-poultry-housing", "FAO, Small-scale poultry production (Y5169E): housing and runs",
      "https://www.fao.org/4/y5169e/y5169e05.htm", "fao", "book_manual", "medium", EXT, rev="2004"),
]

EXISTING = {}
E = EXISTING


def A(answer, source=None, state="INFERRED", locator=""):
    return {"answer": answer, "state": state, "source": source, "locator": locator}


def T(code, cap, name, desc, pathway, boot, mat, sc, fails, ext=(), val=None, comp=None, req=None):
    return {"code": code, "kind": "technology", "capability": cap, "name": name, "description": desc,
            "pathway": pathway, "role": "candidate_implementation", "bootstrap_level": boot,
            "evidence_maturity": mat, "safety_critical": sc, "failure_modes": list(fails),
            "external_dependencies": list(ext), "validation": val or {}, "comparison": comp or {},
            "requires": req or {}, "licence_class": "unknown"}


TECHS = [
    # --- Timber drying ------------------------------------------------------------
    T("timber-solar-kiln", "timber-drying", "Solar-heated lumber kiln", "An insulated chamber with a "
      "sloped clear roof as the solar collector, fans circulating heated air through stickered lumber, and "
      "vents that release humid air. The Virginia Tech design holds about 1,000 board feet of 25 mm "
      "lumber, with about one square foot of collector for each ten board feet, and dries a charge in "
      "about a month of moderately sunny weather; cool, dark winters slow it (Virginia Tech 420-030).",
      "fabricate", "B2-B4", "E5", False,
      ["Too little collector area for the load, so drying stalls.",
       "Drying too fast in strong sun, causing checks in thick or refractory species.",
       "Empty kiln overheating and damaging fans if left shut."],
      ["fans and electricity"],
      {"measured_performance": A("About 1,000 board feet of 1-inch lumber per charge, one square foot of "
                                 "collector per ten board feet, about one month per charge in moderately "
                                 "sunny weather.", "vt-420-030-solar-kiln", "SUPPORTED"),
       "conventional_alternative": A("Air drying in stickered stacks.", "fpl-ah188-dry-kiln-manual")}),
    T("timber-dehumidification-kiln", "timber-drying", "Dehumidification kiln", "A closed, insulated "
      "chamber in which a heat-pump dehumidifier condenses water from the circulating air and returns the "
      "heat, drying lumber at lower temperatures than steam kilns to a schedule set by species and "
      "thickness, with sample boards weighed to follow moisture content (FPL Dry Kiln Operator's Manual).", "purchase", "B5-B6",
      "E5", False,
      ["Schedules too severe for the species, causing checking, honeycomb or collapse.",
       "Slow drying from green, so air drying first is often cheaper.",
       "Moisture judged from the schedule instead of sample boards."],
      ["electricity", "dehumidifier"],
      {"real_world_operation": A("Kiln types, schedules and sample-board practice in the operator's manual.",
                                 "fpl-ah188-dry-kiln-manual", "INFERRED", "chapters 2, 6, 7")}),
    # --- Timber identification and grading -------------------------------------------
    T("timber-wood-identification", "timber-grading", "Wood identification with a hand lens", "A clean "
      "cut across the end grain examined with a 10x to 14x hand lens: vessels present or absent separates "
      "hardwoods from softwoods, then pore arrangement, rays, parenchyma and resin canals narrow the "
      "species, checked against a key; done before grading and allocation because strength and "
      "durability depend on species (Forest Service, Identification of Central American Woods).",
      "practice", "B0-B1", "E5", False,
      ["A rough or crushed surface hiding the anatomy.", "Similar species told apart without a key or "
       "reference samples.", "Sapwood and heartwood durability confused."],
      ["hand lens", "sharp knife or blade"],
      {"real_world_operation": A("Hand-lens use and the minimal terms needed for wood identification.",
                                 "fs-wood-id-hand-lens", "INFERRED", "chapter 3")}),
    T("timber-moisture-measurement", "timber-grading", "Timber moisture content measurement", "Moisture "
      "content checked with a pin or pinless meter corrected for species and temperature, which reads "
      "reliably below fibre saturation (about 30 %), and calibrated by the oven-dry method: a sample cut, "
      "weighed, dried at 103 °C to constant weight and weighed again (Wood Handbook, chapter 13; ASTM "
      "D4442, D4444).", "purchase", "B1-B5", "E5", False,
      ["Meter readings not corrected for species or temperature.", "Readings taken only at the surface.",
       "Readings above fibre saturation trusted."],
      ["moisture meter", "balance and oven for calibration"],
      {"real_world_operation": A("Determination of moisture content: oven-drying and electrical methods.",
                                 "fpl-wood-handbook-ch13", "INFERRED", "chapter 13")}),
    # --- Metal cutting --------------------------------------------------------------
    T("ws-oxyfuel-cutting-welding", "ws-metal-cutting-forming", "Manual oxy-fuel cutting, heating and "
      "gas welding", "A hand torch burning acetylene or propane with oxygen cuts steel plate, heats metal "
      "for bending and welds or brazes; cylinders secured upright with oxygen stored apart from fuel gas, "
      "regulators and flashback arrestors fitted, and oil and grease kept away from oxygen (OSHA "
      "1910.253).", "purchase", "B5", "E5", True,
      ["Flashback and hose fires without arrestors.", "Oxygen meeting oil or grease and igniting.",
       "Fires from sparks and hot slag.", "Fumes from coated or galvanised steel."],
      ["oxygen and fuel-gas supply"],
      {"real_world_operation": A("Requirements for oxygen-fuel gas welding and cutting, cylinders and "
                                 "equipment.", "osha-1910-253-oxy-fuel")}),
    T("ws-abrasive-cutting-grinding", "ws-metal-cutting-forming", "Abrasive cut-off saws and grinders",
      "Bench and angle grinders and abrasive cut-off saws cut and shape metal; wheels rated for the "
      "machine's speed, ring-tested before mounting, mounted between proper flanges and run with the "
      "guard in place (OSHA 1910.215).", "purchase", "B6", "E5", True,
      ["Wheel bursting when cracked or overspeed.", "Kickback of angle grinders.",
       "Sparks igniting nearby material.", "Eye injury without protection."],
      ["electricity", "abrasive wheels"],
      {"real_world_operation": A("Guarding, flanges and inspection of abrasive wheels.",
                                 "osha-1910-215-abrasive-wheels")}),
    # --- Digital fabrication ----------------------------------------------------------
    T("ws-resin-printing", "ws-digital-fabrication", "Resin (vat photopolymer) 3D printing", "Liquid "
      "photopolymer resin cured layer by layer by light from a projector or masked screen, giving finer "
      "detail than filament printing; parts washed in solvent and post-cured. Liquid resin can sensitise "
      "skin, so it is handled with nitrile gloves, and the printer is run with exhaust to outside "
      "(MIT EHS; NIOSH 2024-103).", "purchase", "B6", "E5", True,
      ["Skin sensitisation from resin contact.", "Solvent and resin vapour in small unventilated rooms.",
       "Uncured resin waste poured away."],
      ["resin", "electricity"],
      {"real_world_operation": A("Nitrile gloves for resins; exhaust ducted outside, not recirculated.",
                                 "mit-ehs-0240-3d-printers", "SUPPORTED"),
       "failures_documented": A("Emissions from 3D printers in chamber studies and workplaces.",
                                "niosh-2024-103-3d-printing")}),
    # --- Stock storage ---------------------------------------------------------------
    T("store-rated-racking", "mat-collection-storage", "Rated racking for timber, sheet and pallet "
      "stock", "Pallet, cantilever and shelf racking with a load notice giving the safe load, anchored and "
      "installed to the maker's instructions, checked visually for damage by a responsible person and "
      "inspected by a competent person at intervals; damaged parts offloaded and replaced (HSE HSG76).",
      "purchase", "B5", "E5", True,
      ["Collapse from overloading or impact damage.", "Unanchored racking toppling.",
       "Long stock falling when unloaded by hand."],
      [], {"real_world_operation": A("HSE guidance on racking: load notices, inspection, damage.",
                                     "hse-hsg76-warehousing")}),
    # --- First aid (candidate capability) -------------------------------------------
    T("fa-aed", "health-first-aid", "Automated external defibrillators (AED)", "A portable device "
      "whose pads read the heart rhythm and, if a shockable rhythm is found, tell the rescuer by voice to "
      "press a button to deliver a shock; usable by untrained people following the prompts, alongside "
      "CPR, never instead of it. Placed where it can be reached within minutes, with batteries and pads "
      "checked (NHLBI; FDA).", "purchase", "B6", "E5", True,
      ["Pads or battery expired.", "AED not found in time.", "CPR delayed while fetching the AED."],
      [], {"real_world_operation": A("The AED analyses the rhythm and voice prompts tell the rescuer when "
                                     "to press the button to shock.", "nhlbi-defibrillators"),
           "failures_documented": A("Public-access AEDs and their maintenance.", "fda-aeds-public-places")}),
    # --- Ventilation ------------------------------------------------------------------
    T("vent-local-extract-fans", "shel-ventilation-moisture", "Kitchen and bathroom extract fans",
      "Fans that remove moisture and pollutants where they are produced, ducted to outside: bathroom "
      "fans of at least 50 cfm (about 24 l/s) used intermittently or 20 cfm (about 10 l/s) running "
      "continuously, and a kitchen hood of about 100 cfm (47 l/s) or more, all quiet enough that people "
      "use them (Building America Solution Center, ASHRAE 62.2).", "purchase", "B5-B6", "E5", False,
      ["Ducts ending in the loft or crawl space.", "Long or crushed ducts cutting the airflow below the "
       "rating.", "Noisy fans left off."],
      ["electricity"],
      {"measured_performance": A("At least 20 cfm continuous or 50 cfm intermittent for bathroom spot "
                                 "exhaust.", "basc-bathroom-exhaust-fans", "SUPPORTED")}),
    # --- Grain storage ----------------------------------------------------------------
    T("store-metal-silo", "store-hermetic-dry-storage", "Household metal silos", "Cylindrical silos "
      "made by tinsmiths from galvanised sheet with soldered seams, holding a household's grain; dried "
      "grain is sealed in so insects die from lack of oxygen, and rodents are kept out. Built by local "
      "artisans in FAO and Swiss-funded programmes (FAO).", "fabricate", "B3-B4", "E5", False,
      ["Grain stored too damp, so it moulds.", "Seals not airtight.",
       "Silo set where it heats in sun, causing condensation."],
      ["galvanised sheet and solder"],
      {"real_world_operation": A("Household metal silos supplied to about 18,000 households in Afghanistan; "
                                 "sealed against pests.", "fao-news-postharvest-silos", "SUPPORTED"),
       "conventional_alternative": A("Alternative storage technology at farm and village level.",
                                     "fao-t1838e-farm-storage")}),
    # --- Soil preparation -----------------------------------------------------------
    T("soil-walk-behind-tractor", "food-soil-preparation", "Walk-behind (two-wheel) tractors", "A "
      "single-axle tractor steered by handles, driving rotary tillers, power harrows, rotary ploughs, "
      "flail mowers and seeders from its power take-off; suited to intensive beds of up to a few hectares "
      "(AgrAbility).", "purchase", "B5-B6", "E4", True,
      ["Tiller tines injuring the operator when reversing.", "Repeated tilling breaking down soil "
       "structure.", "Hand-arm vibration."],
      ["fuel or battery"],
      {"real_world_operation": A("Walk-behind tractors perform many tasks in small areas.",
                                 "agrability-walk-behind-tractor")}),
    T("soil-broadfork-permanent-beds", "food-soil-preparation", "Broadfork and permanent beds",
      "Beds kept in place with paths between, so feet and wheels never compact the growing area, and "
      "loosened with a broadfork that lifts the soil without turning or pulverising it; residues and "
      "cover crops mown and left or lightly worked in (University of Minnesota Extension; Cornell Small "
      "Farms).", "practice", "B1-B3", "E4-E5", False,
      ["Weeds without cultivation unless mulched.", "Broadforking wet soil, which smears it."],
      ["broadfork"],
      {"real_world_operation": A("Broadforks loosen soil without turning it or breaking aggregates.",
                                 "umn-reducing-tillage-garden"),
       "built_repeatedly": A("Long-term permanent-bed trial comparing tillage intensities.",
                             "cornell-permanent-beds")}),
    # --- Poultry ---------------------------------------------------------------------
    T("poultry-fixed-house-deep-litter", "food-small-livestock", "Fixed poultry house with deep litter "
      "and run", "An insulated or sheltered house with perches, nest boxes, ventilation without "
      "draughts, and a deep litter of shavings or straw managed to stay dry, about 0.2-0.4 m² (2-4 ft²) "
      "per laying hen inside plus an outdoor run (Penn State; FAO).", "fabricate", "B1-B3", "E5", False,
      ["Wet litter giving ammonia and disease.", "Predators getting in at night.",
       "Overcrowding causing pecking."],
      ["bedding"],
      {"real_world_operation": A("Housing for small flocks: space, ventilation and litter.",
                                 "psu-small-scale-poultry-housing"),
       "conventional_alternative": A("Housing and runs for small-scale poultry.",
                                     "fao-y5169e-poultry-housing")}),
]


def resolve(g):
    """Map EXISTING entries given as addresses, and new sources whose address the graph
    already holds, to the graph's source keys; rewrite TECHS to use them."""
    by_uri = {}
    for s in g["sources"]:
        if s.get("uri"):
            by_uri.setdefault(s["uri"].rstrip("/"), s["key"])
    have = {s["key"] for s in g["sources"]}
    remap, problems = {}, []
    for name, ref in EXISTING.items():
        if ref.startswith("http"):
            key = by_uri.get(ref.rstrip("/"))
            if key:
                remap[ref] = key
            else:
                problems.append(f"existing source {name}: no source with address {ref}")
        elif ref not in have:
            problems.append(f"existing source missing: {ref}")
    for s in SOURCES:
        key = by_uri.get((s["uri"] or "").rstrip("/")) if s["uri"] else None
        if s["key"] not in have and key:
            remap[s["key"]] = key
    for t in TECHS:
        for a in t["validation"].values():
            if a["source"] in remap:
                a["source"] = remap[a["source"]]
    return remap, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    have = {s["key"] for s in g["sources"]}
    remap, problems = resolve(g)
    new_src = [s for s in SOURCES if s["key"] not in have and s["key"] not in remap]
    keys = have | {s["key"] for s in new_src}
    codes = [t["code"] for t in TECHS]
    for c in sorted({c for c in codes if codes.count(c) > 1}):
        problems.append(f"code twice: {c}")
    used = {a["source"] for t in TECHS for a in t["validation"].values()}
    for s in new_src:
        if s["key"] not in used:
            problems.append(f"source not used: {s['key']}")
    todo = []
    for t in TECHS:
        live = impls.get(t["code"])
        if live and live["status"] != "rejected":
            if live["kind"] == "technology" and live["capability"] == t["capability"]:
                continue  # stored by an earlier run
            problems.append(f"{t['code']} already used")
        cap = caps.get(t["capability"])
        if not cap or cap["status"] == "rejected":
            problems.append(f"{t['code']}: capability {t['capability']} not usable")
        for k, a in t["validation"].items():
            if a["source"] and a["source"] not in keys:
                problems.append(f"{t['code']} {k}: unknown source {a['source']}")
        if len(t["description"]) > 2000:
            problems.append(f"{t['code']}: description too long")
        todo.append(t)
    lines = [f"technologies {len(todo)} of {len(TECHS)} | new sources {len(new_src)} | "
             f"reused by address {remap} | capabilities {len({t['capability'] for t in TECHS})}"]
    for cap in dict.fromkeys(t["capability"] for t in TECHS):
        c = caps.get(cap, {})
        lines.append(f"{cap} [{c.get('status')}]")
        for t in TECHS:
            if t["capability"] == cap:
                sc = " SAFETY" if t["safety_critical"] else ""
                lines.append(f"    {t['code']} | {t['name']} | {t['pathway']} | {t['bootstrap_level']} | "
                             f"claimed {t['evidence_maturity']}{sc}")
    open(os.path.join(out, "plan.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines) if "--show" in argv else lines[0])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv or not todo:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": WHY,
        "sources": new_src, "implementations": todo})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"update": r["update_id"], "technologies": [t["code"] for t in todo]},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    stored = {i["code"] for i in after["implementations"]
              if i["kind"] == "technology" and i["status"] == "candidate"}
    print("revision", after["graph_revision"], "| problems", after["problems"],
          "| stored", len(set(codes) & stored), "of", len(codes))
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    done = json.load(open(os.path.join(out, "done.json")))
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    n = 0
    for code in done["technologies"]:
        if code in now and now[code]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": BY + " (rollback)",
                  "note": f"rollback of second technologies {DAY}"})
            n += 1
    print("rejected", n, "technologies; update", done["update"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
