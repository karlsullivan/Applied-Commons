"""Independent graph reviews returned 2026-12-15 to 2026-12-16 that recommend
revise, corrected under the maintainer's delegation (2026-12-14) and the
controlling instruction (2026-12-15, phase 4).

The findings are applied in plain words: missing hazards added, wrong or
truncated entries replaced, descriptions qualified, two hard dependencies made
soft, a broken citation re-anchored. The records stay candidate and go back
for a graph review at their new revision (queue_reviews.py). Earlier
assessors' figures that the reviews contradicted (radon survey, Weygers dates,
OSHA paragraph numbers) are already recorded as CONFLICTED by the reviews.

    p4_revise.py API OUT/ [--apply] [--show]
    p4_revise.py --rollback OUT/ API

Rollback restores the records; the added assessment stays (it is additive)."""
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
call, cap_record, impl_record = cc.call, cc.cap_record, cc.impl_record

PROPOSER = "Claude Code (claude-opus-5-5), review findings 2026-12-17"

# code: review id, fields set, failure modes replaced (start: new text), failure modes
# added, uncertainties added / dropped (by start), external dependencies added
REVISE = {
    "mat-essential-chemicals": {"review": 171, "set": {
        "description": "Chlorine solutions, soap and food acids bought or made to a known strength, "
                       "labelled and dated, stored away from food, heat and incompatible chemicals, "
                       "and used and disposed of safely. Chlorine solutions lose strength in storage, "
                       "faster when warm: check the strength or make the solution fresh."},
        "add": [
            "Bleach mixed with acids, including vinegar, citric acid and acid cleaners, gives off "
            "toxic chlorine gas.",
            "Bleach mixed with ammonia, including urine, gives off toxic chloramines.",
            "Chlorine solutions lose strength in storage, faster when warm: dosing at the assumed "
            "strength can leave water under-disinfected.",
            "Concentrated hypochlorite is corrosive: it burns skin and damages eyes. Wear gloves and "
            "eye protection.",
            "Hypochlorite in contact with metals can give off flammable hydrogen, and sealed "
            "containers can burst when heated.",
            "Unlabelled or mislabelled containers lead to the wrong strength or a dangerous mix.",
            "Wrong strength or contact time for the use: for example 0.05% for handwashing against "
            "0.5% for body-fluid spills.",
            "Concentrated hypochlorite poured away without dilution or neutralisation (for example "
            "with sodium thiosulfate).",
        ]},
    "mnt-fault-response": {"review": 120, "replace": {
        "Uncontrolled hazardous energy": "Uncontrolled hazardous energy during maintenance, whether "
            "electrical, mechanical, hydraulic, pneumatic, chemical, thermal or gravitational: lock "
            "out and prove isolation first (OSHA 1910.147)."},
        "add": [
            "Electric shock, arc flash and stored electrical energy during repair and testing.",
            "Repairs without eye, face, hand, foot and head protection.",
            "Falls from height, and ladder or scaffold misuse, while repairing machines.",
            "Burns from hot surfaces, steam lines and exhausts still hot after shutdown.",
            "Hand injuries from hand tools and from handling parts and rigging hardware.",
            "Pressure stored in hydraulic and pneumatic accumulators and lines after isolation.",
            "Confined-space entry when repairing inside large equipment or tanks.",
            "Fire and fume from welding and cutting during repairs.",
            "A tag alone protects less than a lock: tagout needs extra measures and training "
            "(OSHA 1910.147(c)(3)).",
            "Hands crushed at pinch points while loads are aligned by hand before jacks and cribbing "
            "are in place.",
        ]},
    "safety-radon": {"review": 131, "set": {
        "description": "Measuring indoor radon over the heating season, and building or retrofitting "
                       "to keep it low: sealed slab, radon barrier, sub-slab ventilation (with a fan "
                       "where soil radon is very high) and balanced ventilation. Soil gas is the main "
                       "source; well water and building materials add to it."},
        "add": [
            "Mitigation not re-measured: leave detectors in the building at least two months after "
            "the work, or a failed or degraded system goes unnoticed (Keskkonnaamet).",
            "Building materials are a smaller radon source that slab and foundation measures do not "
            "address (US EPA).",
        ]},
    "san-emptying-conveyance": {"review": 122, "add": [
        "Pit or vault walls collapsing on workers during or after manual emptying.",
        "Needles, glass and other sharps buried in the sludge.",
        "Entering a pit, vault or tank before it is ventilated and the air tested for gas: no entry "
        "without testing.",
        "Emptying equipment and vehicles not cleaned between sites spread contamination.",
    ]},
    "san-greywater-treatment": {"review": 123, "add": [
        "Greywater or reuse pipes cross-connected to the drinking-water supply, or backflow into "
        "it: a cause of documented disease outbreaks (US EPA).",
        "Greywater carries pathogens from nappies, laundry and washing: handling or reusing it "
        "untreated or partly treated exposes people (WHO).",
        "Hydrogen sulphide builds up in tanks, manholes and pump chambers; it is heavier than air "
        "and can kill (immediately dangerous at 100 ppm, OSHA).",
        "Untreated wastewater overflows in floods or when the system fails (CDC).",
        "Sludge and scum from treatment need safe handling and disposal.",
        "Cleaning products in greywater can make it unfit for reuse and harm soil and groundwater.",
    ]},
    "san-nutrient-recovery": {"review": 124, "set": {
        "description": "Source-separated clean compostables and appropriately managed animal manure "
                       "recovered. Other streams, such as sewage sludge and excreta, only by a "
                       "process validated to reduce pathogens (for example composting held at set "
                       "temperatures for set times) and authorised under the law of the place of use "
                       "(for sewage sludge, for example, EU Directive 86/278/EEC or US 40 CFR 503)."},
        "add": [
            "Flies and rodents drawn to exposed or unstabilised compost and manure (US 40 CFR "
            "503.33, vector attraction reduction).",
            "Heavy metals building up in soil from repeated application, more mobile in acid soil "
            "below pH 6 (US 40 CFR 503.13 loading limits; EU Directive 86/278/EEC).",
            "Veterinary antibiotics in manure selecting for antimicrobial resistance (WHO "
            "sanitation safety planning).",
            "Glass, metal and other sharps in mixed organic waste.",
            "Nitrogen lost as ammonia or by leaching: less nutrient value, and water pollution.",
            "Operators exposed when handling raw or partly treated material, not only end users.",
        ]},
    "farm-traction-earthmoving": {"review": 155, "replace": {
        "Carbon monoxide poisoning": "Carbon monoxide poisoning from engines run in barns or other "
                                     "enclosed spaces."},
        "add": [
            "Attachments that do not match the machine's interface or rating, especially on "
            "self-built or reconditioned machines, can fail or come loose.",
            "Hydraulic systems modified above their components' rated pressure can burst (OSHA "
            "hazard information bulletin, 11 July 1991).",
            "Hydraulics can stay pressurised after the machine is shut down and locked off: release "
            "the pressure before servicing.",
            "Loader work without proper ballast can tip a compact tractor forward.",
        ]},
    "food-basket-planning": {"review": 159, "add": [
        "Least-cost plans assume today's prices hold through the year; seasonal price rises and "
        "inflation can make the basket unaffordable mid-year.",
        "A plan from composition tables says nothing about whether the food is safe: microbial and "
        "chemical contamination are separate (WHO).",
        "Curated composition tables also lag new varieties, growing conditions and fortification "
        "(INFOODS).",
        "A basket optimised to nutrient targets can ignore what people will eat: acceptability, "
        "meal forms and diversity (WHO).",
    ], "unc+": [
        "No listed technology plans a household's year against its needs. Methods to assess: "
        "least-cost diet analysis by linear programming (WFP Fill the Nutrient Gap, Cost of the "
        "Diet, Optifood).",
    ]},
    "food-processing-milling-pressing": {"review": 165, "add": [
        "Hot work (welding, cutting, brazing) during maintenance can ignite grain dust: control "
        "ignition and lock out first (OSHA 1910.272).",
        "Tramp iron in the grain stream: hammer mills and grinders need a means of removing "
        "ferrous metal (OSHA 1910.272).",
        "Grain engulfment: never work under bridged grain or where stored grain can fall on a "
        "person (OSHA 1910.272).",
        "Mycotoxins already in grain survive milling and pressing: drying prevents them, "
        "processing does not remove them (WHO).",
    ]},
    "food-farm-tools-self-build": {"review": 161, "set": {"safety_critical": True}, "add": [
        "Welding and grinding: fume (welding fume is an IARC Group 1 carcinogen), UV, fire, sharp "
        "edges and grinding injuries (INRS).",
        "Unguarded PTO shafts and rotating parts cause entanglement, including deaths; small "
        "tractors without rollover protection overturn.",
        "The builder of a self-built machine is its manufacturer and liable for it; in France it "
        "may be used only by the builder, not sold, given, hired out or used by employees.",
        "An implement built to an unchecked design or size can fail under field load, especially "
        "hydraulic and electrical parts.",
    ]},
    "food-seed-commons": {"review": 162, "set": {
        "purpose": "Planting stock that is local, adapted and free to save, grow and improve.",
        "description": "Seed of the varieties the crop plan needs grown, selected, cleaned, dried, "
                       "germination-tested and stored, from open-pollinated varieties that may be "
                       "saved, grown and improved. Open-pollinated does not mean unrestricted: some "
                       "varieties are protected by plant variety rights. Buying or exchanging seed "
                       "is supply, not this function."},
        "add": [
            "Varieties cross: maize, the squash family and the cabbage family need isolation "
            "distance or bagging, or saved seed drifts from type (USU Extension).",
            "Seed viability falls over time, faster in warm, damp storage: germination-test saved "
            "seed before planting, or a season can be lost (USU Extension).",
            "Seed badly dried or stored above a safe moisture content goes mouldy and loses "
            "viability (USU Extension).",
            "Weevils and other insects eat seed in drying and storage (USU Extension).",
            "Seed-borne diseases pass to the next crop; farm-saved seed skips the seed-health "
            "testing of certified seed.",
            "Saving a narrow set of varieties over generations narrows local diversity.",
            "Sharing or selling saved seed of a protected variety can infringe plant variety "
            "rights.",
        ], "unc+": [
            "The Open Source Seed Initiative pledge is an informal commitment, not a tested legal "
            "licence.",
        ], "ext+": [
            "Land for isolated parent rows, and space and labour to dry and store seed.",
        ]},
    "ws-casting-forging": {"review": 170, "replace": {
        "Zinc/aluminium metal-fume": "Metal fume from melting and casting, zinc especially, causes "
                                     "metal-fume fever.",
        "Chlorinated-solvent": "Chlorinated-solvent exposure from degreasing. CCOHS: 'Quenching "
                               "operations are often followed by degreasing with chlorinated "
                               "solvents or water-soluble compounds.'",
        "Quench-oil": "Quench-oil and molten-salt fire and explosion in heat treatment: any moisture "
                      "reaching hot oil can cause an explosion (CCOHS).",
        "Respirable crystalline silica": "Respirable crystalline silica from green sand causes "
                                         "silicosis, lung cancer and COPD (OSHA)."},
        "add": [
            "Carburising salt baths can contain potassium or sodium cyanide, a deadly poison "
            "(CCOHS).",
            "Carbon monoxide builds up and oxygen runs short where a fuel-fired furnace works in a "
            "pit or enclosed space.",
        ], "unc-": ["Zinc/aluminium metal-fume"]},
    "ws-metal-fabrication-welding": {"review": 168, "replace": {
        "fire": "Fire: combustibles moved at least 35 ft (10.7 m) away or guarded, extinguishers "
                "ready, and a fire watch for half an hour after the work (OSHA 1910.252(a)(2)).",
        "Electric shock": "Electric shock: welding in wet or humid conditions needs special "
                          "protection against shock (OSHA 1910.252(d)(1)(iii)); helmets and hand "
                          "shields insulate (1910.252(b)(2)(i)).",
        "Gas-cylinder storage": "Gas cylinders: in confined spaces, cylinders and welding machines "
                                "stay outside, valves closed when idle (OSHA 1910.252(b)(4)(iii)); "
                                "in storage, valve caps on, fuel-gas cylinders upright, and oxygen "
                                "kept 20 ft from fuel gas or behind a barrier (OSHA 1910.253(b))."},
        "add": [
            "Confined spaces: air short of oxygen or toxic; ventilate before and during welding or "
            "cutting (OSHA 1910.252(b)(4)).",
        ]},
}

# requires -> benefits-from: hand and animal power also mill and press (review 165)
DEP_SOFT = {("food-processing-milling-pressing", r): "Powered mills and presses; hand and animal "
            "power also work (FAO: ghani oil mills, hand querns)."
            for r in ("mech-machine-power", "mech-power-transmission")}
# the serves link re-anchored on the WHO guideline that resolves (review 122)
LINK_FIX = {("san-emptying-conveyance", "safe-excreta-management"): (
    "who-gsh-2018", "Box 1.4; section 3.4 (Conveyance)")}
IMPL_SET = {"radon-measure-and-protect": {
    "name": "Radon measurement and radon-safe construction (EVS 840:2023)"}}
ATELIER_URI = ("https://www.alpesolidaires.org/latelier-paysan-change-de-forme-pour-poursuivre-"
               "son-combat-de-fond/")


def plan(g, reviews):
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    rows, problems, out = [], [], {}
    for code, r in REVISE.items():
        c, rev = caps.get(code), reviews.get(r["review"])
        if not c or c["status"] != "candidate":
            problems.append(f"{code} is {c and c['status']}")
            continue
        if not rev or rev.get("subject_id") != c["id"] or rev.get("recommendation") != "revise":
            problems.append(f"review {r['review']} is not a revise review of {code}")
            continue
        rec = cap_record(c)
        rec.update(copy.deepcopy(r.get("set", {})))
        fm = list(rec.get("failure_modes") or [])
        for start, new in r.get("replace", {}).items():
            hit = [i for i, x in enumerate(fm) if x.startswith(start)]
            if len(hit) != 1:
                problems.append(f"{code}: failure mode {start!r} matched {len(hit)}")
                continue
            fm[hit[0]] = new
        fm += [x for x in r.get("add", []) if x not in fm]
        rec["failure_modes"] = fm
        unc = [u for u in rec.get("uncertainties") or []
               if not any(u.startswith(s) for s in r.get("unc-", []))]
        if len(unc) != len(rec.get("uncertainties") or []) - len(r.get("unc-", [])):
            problems.append(f"{code}: uncertainties to drop did not all match")
        rec["uncertainties"] = unc + [u for u in r.get("unc+", []) if u not in unc]
        rec["external_dependencies"] = (rec.get("external_dependencies") or []) + r.get("ext+", [])
        # items are clipped at 300 characters: one at the limit was cut off
        long = [x for x in fm + rec["uncertainties"] + rec["external_dependencies"] if len(x) >= 300]
        problems += [f"{code}: item at the 300-character limit: {x[:60]}" for x in long]
        rows.append(rec)
        out[code] = {"review": r["review"], "job": rev.get("job_id"), "set": list(r.get("set", {})),
                     "replaced": len(r.get("replace", {})), "added": len(r.get("add", []))}
    deps = []
    for (cap, req), note in DEP_SOFT.items():
        d = [x for x in g["dependencies"] if x["capability"] == cap and x["requires"] == req]
        if len(d) != 1 or d[0]["kind"] != "requires":
            problems.append(f"dependency {cap} -> {req}: {[x['kind'] for x in d]}")
            continue
        rec = {k: d[0].get(k) for k in cc.DEP_FIELDS}
        rec.update(kind="benefits-from", note=note, condition="")
        deps.append(rec)
    links = []
    for (cap, need), (src, loc) in LINK_FIX.items():
        lk = [x for x in g["links"] if x["capability"] == cap and x.get("need") == need]
        if len(lk) != 1 or not any(s["key"] == src for s in g["sources"]):
            problems.append(f"link {cap} -> {need}: {len(lk)} found, or no source {src}")
            continue
        rec = {k: lk[0].get(k) for k in ("capability", "category", "need", "relevance", "note")}
        rec.update(state="SUPPORTED", source=src, locator=loc)
        links.append(rec)
    return rows, deps, links, problems, out


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    reviews = {r["id"]: r for r in call(api, "GET", "/graph/reviews?limit=1000")}
    rows, deps, links, problems, summary = plan(g, reviews)
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    impls = {i["code"]: i for i in g["implementations"]}
    impl_rows = []
    for code, sets in IMPL_SET.items():
        i = impls.get(code)
        if not i or i["status"] != "candidate":
            problems.append(f"implementation {code} is {i and i['status']}")
            continue
        rec = impl_record(i, source_keys)
        rec.update(sets)
        impl_rows.append(rec)
    atelier = impls.get("tools-atelier-paysan")
    if not atelier:
        problems.append("no implementation tools-atelier-paysan")
    sources = [] if any(s["key"] == ATELIER_URI for s in g["sources"]) else [{
        "key": ATELIER_URI, "family": "alpesolidaires", "source_type": "web",
        "title": "L'Atelier Paysan change de forme pour poursuivre son combat de fond "
                 "(Alpes Solidaires)", "uri": ATELIER_URI}]
    assessments = [{
        "subject_type": "implementation", "subject": "tools-atelier-paysan",
        "attribute": "organisation", "state": "INFERRED", "source": ATELIER_URI,
        "value": "The cooperative (SCIC) L'Atelier Paysan was liquidated on 21 April 2026; its work "
                 "continues through two successor associations.",
        "locator": "paragraphs on the liquidation and the two successor associations",
        "basis": f"Reported by independent graph-review {REVISE['food-farm-tools-self-build']['review']}"
                 " of food-farm-tools-self-build; not checked by the maintainer."}]
    for code, s in summary.items():
        print(code, "| review", s["review"], "| set", s["set"], "| replaced", s["replaced"],
              "| added", s["added"])
    if "--show" in argv:
        for rec in rows:
            print("\n##", rec["code"])
            for k in ("purpose", "description"):
                if k in REVISE[rec["code"]].get("set", {}):
                    print(" ", k + ":", rec[k])
            for x in rec["failure_modes"]:
                print("   -", x)
    print("dependencies", [(d["capability"], d["requires"], d["kind"]) for d in deps])
    print("links", [(x["capability"], x["need"], x["source"]) for x in links])
    print("implementations", [(x["code"], x["name"]) for x in impl_rows], "| new sources",
          len(sources))
    json.dump({"caps": summary, "deps": deps, "links": links}, open(os.path.join(out, "plan.json"),
              "w"), indent=1)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "independent reviews returned 2026-12-15/16 that recommend revise: findings "
                   "applied; records go back for review at the new revision",
        "sources": sources, "capabilities": rows, "dependencies": deps, "links": links,
        "implementations": impl_rows, "assessments": assessments})
    json.dump(r, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    deps = [{k: d.get(k) for k in cc.DEP_FIELDS} for d in g["dependencies"]
            if (d["capability"], d["requires"]) in DEP_SOFT]
    links = [{k: x.get(k) for k in ("capability", "category", "need", "relevance", "note", "state",
                                    "source", "locator")}
             for x in g["links"] if (x["capability"], x.get("need")) in LINK_FIX]
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: review revisions 2026-12-17",
        "capabilities": [cap_record(caps[k]) for k in REVISE], "dependencies": deps,
        "links": links, "implementations": [impl_record(impls[k], source_keys) for k in IMPL_SET]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
