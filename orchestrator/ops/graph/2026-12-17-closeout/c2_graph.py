"""Closeout phase 2 (final-redevelopment-closeout.md, item 3; maintainer
decisions 2026-12-17): the catalogue corrections the closeout demonstrates.

  Lathes     ws-lathe with manual and CNC specialisations; the lathe designs move
             to them. Milling gets the same split for the one CNC mill design
             (ws-milling, ws-milling-cnc); manual mills and drills follow later.
             ws-manual-machining and ws-cnc-machining are rejected as superseded,
             keeping their records.
  Motors     induction and permanent-magnet motors specialise mech-electric-motors,
             from the DOE motor sourcebook (2014; read 2026-12-18, pages cited).
  Aquaponics media-bed, NFT and deep-water-culture aquaponics specialise
             food-aquaponics (FAO TP589, cited by chapter; it is non-commercial,
             so nothing is copied). food-aquaponics is composed of a centrifugal
             pump (INFERRED: TP589 specifies a submersible pump), which is enabled
             by electric motors: the two-hop inheritance demonstration.
  Soilless   a candidate capability, Grow crops without soil, on the food map
             (node FD21), holding aquaponics and hydroponics; protected
             cultivation keeps a route to both. A fish capability is the
             maintainer's decision.

New and moved records are candidates. c2_queue.py queues their reviews.

    c2_graph.py API OUT/ [--apply]
    c2_graph.py --rollback OUT/ API"""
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
call, cap_record, impl_record, need_row, previous = (cc.call, cc.cap_record, cc.impl_record,
                                                      cc.need_row, cc.previous)
DAY = "2026-12-18"
PROPOSER = "Claude Code (claude-opus-5-5), closeout phase 2 catalogue, 2026-12-18"
BY = "maintainer (decisions 2026-12-17, closeout phase 2; applied by Claude Code)"
DOE = "doe-amo-motor-sourcebook-2014"
TP589 = "fao-tp589-aquaponics"
SOILLESS = "food-soilless-cultivation"
FOOD_NEED = "food-production-year-round"

SOURCES = [{
    "key": DOE, "family": "us-doe", "source_type": "book_manual",
    "title": "Improving Motor and Drive System Performance: A Sourcebook for Industry",
    "uri": "https://www.energy.gov/sites/prod/files/2014/04/f15/amo_motors_sourcebook_web.pdf",
    "revision": "February 2014",
    "bibliographic": {"year": 2014, "report": "DOE/GO-102014-4356",
                      "authors": "Washington State University Energy Program and the National "
                                 "Renewable Energy Laboratory",
                      "publisher": "U.S. Department of Energy, Advanced Manufacturing Office, with "
                                   "the Copper Development Association"},
    "source_quality": "high", "source_authority": "established-reference",
    "license_original": "unknown", "attribution": "U.S. Department of Energy"}]


def tech(code, name, capability, description, parent=None, failure_modes=(), pathway="purchase",
         safety_critical=False):
    return {"code": code, "kind": "technology", "parent": parent, "name": name,
            "capability": capability, "description": description, "pathway": pathway,
            "role": "candidate_implementation", "licence_class": "unknown",
            "safety_critical": safety_critical, "failure_modes": list(failure_modes)}


LATHE_HAZARDS = [
    "Hair, sleeves, gloves or rags caught by the rotating chuck or workpiece.",
    "A chuck key left in the chuck is thrown when the spindle starts.",
    "A workpiece not held securely is thrown from the chuck.",
    "Hot, sharp swarf and flying chips: eye protection, and swarf cleared with a brush or hook, "
    "never by hand.",
]
TECHS = [
    tech("ws-lathe", "Metalworking lathes", "ws-machining",
         "The workpiece turns against a cutting tool that is fed along and across it: turning, "
         "facing, boring, drilling on the axis and cutting threads, for round parts such as shafts, "
         "bushes and pulleys. Specialised by how the tool is moved: by hand, or by a computer.",
         failure_modes=LATHE_HAZARDS),
    tech("ws-lathe-manual", "Manual metalworking lathes", "ws-machining",
         "A centre (engine) or bench lathe whose carriage and cross-slide are moved by handwheels "
         "and a leadscrew; change gears or a gearbox set the feed and the thread pitch. The "
         "machinist reads the drawing and sets every cut.", parent="ws-lathe"),
    tech("ws-lathe-cnc", "CNC lathes", "ws-machining",
         "A lathe whose tool axes are driven by motors under a computer running a part program: "
         "repeat and complex profiles, threads and tapers without hand feeding.",
         parent="ws-lathe"),
    tech("ws-milling", "Milling machines", "ws-machining",
         "A rotating multi-tooth cutter removes metal from a workpiece clamped to a table that "
         "moves in two or three axes: flat faces, slots, pockets and drilled hole patterns. "
         "Specialised by how the table and head are moved: by hand, or by a computer.",
         failure_modes=["Hands near the rotating cutter, and loose clothing caught by it.",
                        "A workpiece not clamped securely is pulled from the vice or table.",
                        "Hot, sharp swarf and flying chips: eye protection."]),
    tech("ws-milling-cnc", "CNC milling machines", "ws-machining",
         "A milling machine whose axes are driven by motors under a computer running a part "
         "program, from desktop machines to production machining centres.", parent="ws-milling"),
    tech("mech-motor-induction", "AC induction motors", "mech-machine-power",
         "The stator's rotating magnetic field induces currents in the rotor, whose own field "
         "follows it slightly slower (slip). The squirrel-cage rotor, bars cast or welded to two end "
         "rings, makes the most common industrial motor; wound rotors vary torque and speed through "
         "external resistance. Simple, rugged, low in cost and long-lived; speed is set by the "
         "poles and supply frequency, and varied with a variable-frequency drive (DOE AMO 2014, "
         "pp. 6-7).", parent="mech-electric-motors",
         failure_modes=["Single-phase induction motors draw large starting currents for their size "
                        "and run less efficiently than three-phase motors (DOE AMO 2014, p. 5)."]),
    tech("mech-motor-pm", "Permanent-magnet motors", "mech-machine-power",
         "Magnets on the rotor make the field, so there are no brushes and no rotor current. Most "
         "industrial permanent-magnet motors are brushless, electronically commutated: a drive "
         "senses the rotor position and switches the windings, and can run from single-phase "
         "supply. They keep a relatively high efficiency at low load and give high torque at low "
         "speed, competing with an induction motor on a variable-frequency drive (DOE AMO 2014, "
         "p. 6).", parent="mech-electric-motors",
         failure_modes=["Collects magnetic contaminants, even when idle (DOE AMO 2014, p. 6)."]),
    tech("food-aquaponics-media-bed", "Media-bed aquaponics", SOILLESS,
         "Plants grow in beds of gravel or expanded clay that also filter the water mechanically "
         "and biologically; beds are often flooded and drained in cycles. The simplest of the "
         "three unit designs FAO TP589 describes (chapter 4), and suited to small units.",
         parent="food-aquaponics", pathway="fabricate"),
    tech("food-aquaponics-nft", "Nutrient-film aquaponics (NFT)", SOILLESS,
         "Plants stand in narrow channels along which a thin film of fish water flows past their "
         "roots. The channels do not filter the water, so the unit needs separate mechanical and "
         "biological filters; suited to leafy greens (FAO TP589, chapter 4).",
         parent="food-aquaponics", pathway="fabricate"),
    tech("food-aquaponics-dwc", "Deep-water-culture aquaponics (DWC)", SOILLESS,
         "Plants float on rafts over deep, aerated troughs of fish water; the troughs need "
         "separate mechanical and biological filters and their own aeration. The large water "
         "volume buffers temperature and water quality (FAO TP589, chapter 4).",
         parent="food-aquaponics", pathway="fabricate"),
]
MOTOR_FM = [
    "Running hot shortens winding insulation life sharply (DOE AMO 2014, p. 19).",
    "Moisture or contaminated lubricant on the windings wears the insulation, and energising a "
    "motor with weak or wet insulation can destroy it: test insulation resistance after idle "
    "periods (DOE AMO 2014, p. 28).",
]
MOVE = {  # design: (new technology, note)
    "mach-modulathe": ("ws-lathe-cnc", "a lathe with ball screws and linear rails, CNC-ready"),
    "mach-gingery-bootstrap": ("ws-lathe-manual", "the series centres on a manual lathe that helps "
                                                  "build the shaper, mill and drill press"),
    "mach-purchase-new": ("ws-lathe-manual", "the bench lathe; the mill and drill press follow "
                                             "when mills and drills are split"),
    "mach-salvage-recondition": ("ws-lathe-manual", "reconditioned lathes; the mills follow when "
                                                    "mills are split"),
    "mach-milo-v2": ("ws-milling-cnc", "a desktop CNC mill"),
    "mach-linuxcnc-retrofit": ("ws-milling-cnc", "CNC controls retrofitted to mills"),
}
SUPERSEDED = {"ws-manual-machining": "ws-lathe-manual (and the manual mill and drill split to "
                                     "come)",
              "ws-cnc-machining": "ws-lathe-cnc and ws-milling-cnc"}
RELATIONS = [
    {"technology": "mech-motor-pm", "related": "mech-motor-induction", "kind": "alternative-to",
     "state": "SUPPORTED", "source": DOE, "locator": "p. 6, Direct-Current Motors",
     "note": "Advances in PM motor technology have made it competitive with the induction "
             "motor and variable-frequency drive combination in many applications."},
    {"technology": "mech-motor-pm", "related": "trans-electric-drive-control", "kind": "enabled-by",
     "state": "SUPPORTED", "source": DOE, "locator": "p. 6, Permanent Magnet",
     "note": "Electronically commutated PM motors use a drive that senses the rotor position and "
             "performs the commutation."},
    {"technology": "food-aquaponics", "related": "centrifugal-pump", "kind": "composed-of",
     "state": "INFERRED",
     "note": "FAO TP589's standard 1,000 L media-bed unit circulates its water with a submersible "
             "pump (AC finding 1039). That small submersible pumps are centrifugal is inferred, "
             "not stated by TP589."},
]


def assessment(subject, attribute, value, locator, excerpt=""):
    return {"subject_type": "implementation", "subject": subject, "attribute": attribute,
            "value": value, "state": "SUPPORTED", "source": DOE, "locator": locator,
            "excerpt": excerpt[:300],
            "basis": "Read in the sourcebook by Claude Code, 2026-12-18; not an independent check."}


ASSESSMENTS = [
    assessment("mech-motor-induction", "description.mechanism",
               "Induced rotor currents create a field that interacts with the stator field; the "
               "rotor turns slightly slower than the stator field (slip).",
               "p. 7, Induction Motors",
               "The induced currents in the rotor create a magnetic field that interacts with the "
               "stator field."),
    assessment("mech-motor-induction", "comparison.prevalence",
               "The squirrel-cage induction motor is the most common type of industrial motor.",
               "p. 7, Squirrel-Cage Motors",
               "The most common type of industrial motor is the squirrel-cage induction motor."),
    assessment("mech-motor-induction", "comparison.advantages",
               "Low cost, low maintenance, high reliability, and a fairly wide range of torque and "
               "slip characteristics.", "p. 7"),
    assessment("mech-motor-pm", "comparison.induction",
               "PM motors keep relatively high efficiencies at low loads and give high torque at "
               "low speeds; advances have made them competitive with the induction motor and "
               "variable-frequency drive combination in many applications.",
               "p. 6, Direct-Current Motors"),
    assessment("mech-motor-pm", "hazard.magnetic_contaminants",
               "PM motors tend to accumulate magnetic contaminants, even when idle.", "p. 6",
               "A drawback of PM motors is their tendency to accumulate magnetic contaminants, "
               "even when the motor is idle."),
    assessment("mech-electric-motors", "maintenance.insulation_temperature",
               "As a rule of thumb, every 10 °C rise in winding temperature halves insulation life.",
               "p. 19",
               "As a rule of thumb, every 10ºC rise in winding temperature reduces insulation life "
               "by half."),
    assessment("mech-electric-motors", "maintenance.insulation_moisture",
               "Energising motors with weak or wet insulation can lead to catastrophic failure; "
               "insulation resistance is tested (IEEE 43) on in-service, idle and possibly wet "
               "motors.", "p. 28, Preventative Maintenance"),
    assessment("mech-electric-motors", "use.loads",
               "About 60% of the energy used by industrial motor-driven applications drives pumps, "
               "fans and compressors.", "p. 13"),
]
CAPABILITY = cc.new_cap(
    SOILLESS, "Grow crops without soil",
    "Crops grown with their roots in a nutrient solution or an inert medium instead of soil, with "
    "the solution's nutrients, pH and oxygen kept in range: hydroponics, fed with mineral "
    "nutrients, or aquaponics, fed by fish waste that bacteria nitrify. Used under cover or "
    "indoors where soil or season does not allow growing, including fresh greens through winter.",
    "Fresh crops where soil or season does not allow them.",
    ["Pathogens in recirculating water reaching edible leaves.",
     "Pump, aeration or power failure: with no soil to buffer them, plants, and fish in "
     "aquaponics, can be lost quickly."], False,
    ["Whether fish rearing is a capability on the food map is the maintainer's decision."])
MOVE_TECH = ("food-aquaponics", "food-hydroponics")
ROUTES = [{"name": "Hydroponic growing under cover", "access": "fabricate",
           "implementation": "food-hydroponics", "note": f"Grow crops without soil ({SOILLESS})."},
          {"name": "Aquaponics under cover", "access": "fabricate",
           "implementation": "food-aquaponics", "note": f"Grow crops without soil ({SOILLESS})."}]
LINK = {"capability": SOILLESS, "category": "Food and nutrition", "need": FOOD_NEED,
        "relevance": "supporting", "note": "CM-FOOD FD21", "state": "INFERRED"}
NODE = {"key": "FD21", "capability": SOILLESS, "optional": True, "covers": {},
        "note": f"Soilless growing, hydroponic or aquaponic, under cover or indoors ({DAY})."}
GATE = {"if": {"then": SOILLESS, "condition": "crops are grown without soil"}}
IMPROVED = "most of the diet, low inputs"


def plan(g):
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = []
    for t in TECHS:
        if t["code"] in impls:
            problems.append(f"{t['code']} exists")
        if t["parent"] and t["parent"] not in impls and t["parent"] not in [x["code"] for x in TECHS]:
            problems.append(f"{t['code']}: no parent {t['parent']}")
    for code, (to, _) in MOVE.items():
        i = impls.get(code)
        if not i or i["kind"] != "design" or i["status"] != "candidate":
            problems.append(f"design {code} is {i and (i['kind'], i['status'])}")
    for code in SUPERSEDED:
        if impls.get(code, {}).get("status") != "candidate":
            problems.append(f"{code} is {impls.get(code, {}).get('status')}")
        left = [i["code"] for i in g["implementations"] if i.get("technology") == code
                and i["status"] != "rejected" and i["code"] not in MOVE]
        if left:
            problems.append(f"{code} still realised by {left}")
    for code in MOVE_TECH + ("mech-electric-motors", "centrifugal-pump",
                             "trans-electric-drive-control"):
        if code not in impls:
            problems.append(f"no {code}")
    if SOILLESS in caps:
        problems.append(f"{SOILLESS} exists")
    if caps["winter-protected-cultivation"].get("routes"):
        problems.append("winter-protected-cultivation has routes; merge them by hand")
    food = next(n for n in g["needs"] if n["code"] == FOOD_NEED)
    m = copy.deepcopy(food["map"])
    if any(x["key"] == NODE["key"] or x["capability"] == SOILLESS for x in m["nodes"]):
        problems.append("FD21 exists")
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
    print("technologies", [t["code"] for t in TECHS], "| designs moved", MOVE,
          "| superseded", list(SUPERSEDED), "| relations", len(RELATIONS), "| assessments",
          len(ASSESSMENTS), "| capability", SOILLESS, "| FD21 and gate on", FOOD_NEED)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    wpc = caps["winter-protected-cultivation"]
    why = "closeout phase 2 (maintainer decision 2026-12-17: Grow crops without soil)"
    # Reopen what the update changes: the food map, protected cultivation, and the two
    # technologies moving to the new capability.
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision", {
        "decision": "candidate", "decided_by": BY,
        "note": f"Reopened {DAY} for the {why}: node FD21 and its gate at the improved level."})
    call(api, "POST", f"/graph/capabilities/{wpc['id']}/decision", {
        "decision": "candidate", "decided_by": BY,
        "note": f"Reopened {DAY} for the {why}: routes to hydroponics and aquaponics."})
    for code in MOVE_TECH:
        call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision", {
            "decision": "candidate", "decided_by": BY,
            "note": f"Reopened {DAY} for the {why}: moves to {SOILLESS}."})
    moved = []
    for code, (to, note) in MOVE.items():
        rec = impl_record(impls[code], source_keys)
        rec["kind"], rec["technology"] = "design", to
        moved.append(rec)
    for code in MOVE_TECH:
        rec = impl_record(impls[code], source_keys)
        rec["kind"], rec["parent"], rec["capability"] = "technology", None, SOILLESS
        moved.append(rec)
    motors = impl_record(impls["mech-electric-motors"], source_keys)
    motors["kind"], motors["parent"] = "technology", impls["mech-electric-motors"].get("parent")
    motors["failure_modes"] = motors["failure_modes"] + [x for x in MOTOR_FM
                                                         if x not in motors["failure_modes"]]
    wrec = cap_record(wpc)
    wrec["routes"] = ROUTES
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "closeout phase 2: lathe and mill split, induction and PM motors, aquaponics "
                   "unit types, Grow crops without soil, aquaponics composed of a pump",
        "sources": SOURCES, "capabilities": [CAPABILITY, wrec], "links": [LINK],
        "needs": [need_row(food, cats, fmap)], "implementations": TECHS + [motors] + moved,
        "relations": RELATIONS, "assessments": ASSESSMENTS})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    done = {"update": r["update_id"], "decided": [], "refused": []}
    if r["skipped"]:
        json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
        return 3
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision", {
        "decision": "approved", "decided_by": BY,
        "note": (f"Approved again {DAY}: node FD21 ({SOILLESS}, optional, candidate) and its "
                 "gate at the improved level added; thresholds unchanged. Covers the capability "
                 "architecture and acceptance framework only." + previous(food))[:2000]})
    call(api, "POST", f"/graph/capabilities/{wpc['id']}/decision", {
        "decision": "approved", "decided_by": BY,
        "note": (f"Approved again {DAY}, content unchanged but for two routes to the soilless "
                 "technologies." + previous(wpc))[:2000]})
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    for code, to in SUPERSEDED.items():
        call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision", {
            "decision": "rejected", "decided_by": BY,
            "note": f"Superseded {DAY} by {to} (maintainer decision 2026-12-17: lathes split by "
                    "machine type). The record is kept."})
        done["decided"].append(code)
    json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("rejected as superseded", done["decided"])
    return 0


def rollback(out, api):
    """The moved records back, the new ones and the soilless capability
    rejected, the superseded technologies restored to candidate, the food
    map and protected cultivation as they were and approved again."""
    pre = json.load(open(os.path.join(out, "pre.json")))
    impls = {i["code"]: i for i in pre["implementations"]}
    caps = {c["code"]: c for c in pre["capabilities"]}
    cats = {c["id"]: c["name"] for c in pre["categories"]}
    food = next(n for n in pre["needs"] if n["code"] == FOOD_NEED)
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    g = call(api, "GET", "/graph/export?candidates=true")
    now = {i["code"]: i for i in g["implementations"]}
    cnow = {c["code"]: c for c in g["capabilities"]}
    by = BY + " (rollback)"
    for code in SUPERSEDED:
        call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
             {"decision": "candidate", "decided_by": by, "note": "Rollback of c2_graph.py."})
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision",
         {"decision": "candidate", "decided_by": by, "note": "Rollback of c2_graph.py."})
    call(api, "POST", f"/graph/capabilities/{cnow['winter-protected-cultivation']['id']}/decision",
         {"decision": "candidate", "decided_by": by, "note": "Rollback of c2_graph.py."})
    for code in MOVE_TECH:
        if now[code]["status"] != "candidate":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "candidate", "decided_by": by, "note": "Rollback of c2_graph.py."})
    rows = []
    for code in list(MOVE) + list(MOVE_TECH) + ["mech-electric-motors"]:
        rec = impl_record(impls[code], source_keys)
        rec["kind"], rec["parent"] = impls[code]["kind"], impls[code].get("parent")
        rows.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: closeout phase 2 catalogue", "implementations": rows,
        "capabilities": [cap_record(caps["winter-protected-cultivation"])],
        "needs": [need_row(food, cats, food["map"])]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for t in TECHS:
        if t["code"] in now and now[t["code"]]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[t['code']]['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "Rollback of c2_graph.py."})
    for rel in g["relations"]:
        if any(rel["technology"] == x["technology"] and rel["related"] == x["related"]
               and rel["kind"] == x["kind"] for x in RELATIONS):
            call(api, "POST", f"/graph/relations/{rel['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "Rollback of c2_graph.py."})
    if SOILLESS in cnow:
        call(api, "POST", f"/graph/capabilities/{cnow[SOILLESS]['id']}/decision",
             {"decision": "rejected", "decided_by": by, "note": "Rollback of c2_graph.py."})
    call(api, "POST", f"/graph/needs/{need_ids[FOOD_NEED]}/decision",
         {"decision": "approved", "decided_by": food.get("decided_by") or by,
          "note": food.get("decision_note") or ""})
    w = caps["winter-protected-cultivation"]
    call(api, "POST", f"/graph/capabilities/{cnow['winter-protected-cultivation']['id']}/decision",
         {"decision": "approved", "decided_by": w.get("decided_by") or by,
          "note": w.get("decision_note") or ""})
    for code in MOVE_TECH:
        i = impls[code]
        if i["status"] == "approved":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "approved", "decided_by": i.get("decided_by") or by,
                  "note": i.get("decision_note") or "",
                  "independent_check": i.get("independent_check")})
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
