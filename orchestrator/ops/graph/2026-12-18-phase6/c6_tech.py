"""Closeout phase 6, section 3: technology-level corrections (2026-12-18).

  Manual machining   manual milling machines, drilling machines and grinding
                     machines as candidate technologies of ws-machining, from
                     War Department TM 10-445, The Machinist (1941; a US
                     government work) and OSHA 29 CFR 1910.215.
  CNC control        LinuxCNC is control software, not a machine-tool design:
                     a candidate technology "CNC control systems and
                     retrofits" that CNC lathes and mills are enabled by, and
                     the LinuxCNC record moved to it and described as software.
  Purchase routes    nine records that only say what to buy are acquisition
                     information, not designs: each becomes (or is folded into)
                     a purchase route of its capability, its sourced
                     assessments are copied to its technology, and the record
                     is rejected with the reason. Nothing is deleted.
  Routes             the two ws-machining routes that named retired records
                     name none; the WB and PB pack routes say released.

Capability placements (aquaponics, hydroponics, the chicken house, aeration
and water treatment) are left to the phase 7 disposition register.

    c6_tech.py API OUT/ [--apply]
    c6_tech.py --routes OUT/ API [--apply]   (approved capabilities the update kept)
    c6_tech.py --rollback OUT/ API

Rollback restores the capabilities, the LinuxCNC record and the nine records,
and rejects the new technologies and relations; copied assessments stay
(assessments are additive)."""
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
PROPOSER = "Claude Code (claude-opus-5-5), closeout phase 6 technology corrections, 2026-12-18"
BY = "maintainer (closeout phase 6, section 3, 2026-12-18; applied by Claude Code)"
READ = "Read in the source by Claude Code, 2026-12-18; not an independent check."
CAP = "ws-machining"
TM = "tm-10-445-machinist-1941"
OSHA = "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.215"
LCNC = "https://linuxcnc.org/"
LHIST = "linuxcnc-history"

SOURCES = [
    {"key": TM, "family": "us-army", "source_type": "book_manual",
     "title": "The Machinist (War Department Technical Manual TM 10-445)",
     "uri": "https://www.govinfo.gov/content/pkg/GOVPUB-W-53474847ec8b93e37b1715a293c72c03/html/"
            "GOVPUB-W-53474847ec8b93e37b1715a293c72c03.htm",
     "revision": "November 12, 1941",
     "bibliographic": {"year": 1941, "report": "TM 10-445",
                       "publisher": "War Department (Quartermaster Corps), Washington"},
     "source_quality": "high", "source_authority": "established-reference",
     "license_original": "US government work, public domain",
     "attribution": "War Department, The Machinist, TM 10-445 (1941)"},
]


def tech(code, name, description, failure_modes, parent=None, sc=False, pathway="purchase"):
    return {"code": code, "kind": "technology", "parent": parent, "name": name, "capability": CAP,
            "description": description, "pathway": pathway, "role": "candidate_implementation",
            "licence_class": "unknown", "safety_critical": sc, "failure_modes": list(failure_modes)}


TECHS = [
    tech("ws-milling-manual", "Manual milling machines",
         "A milling machine whose table the machinist moves by hand: ball cranks move the table "
         "along, a handwheel moves it in and out, and the knee is raised or lowered on its screw. "
         "Most also have power table feed, with a trip that stops it at a set point. The common "
         "form is the column-and-knee machine, with a horizontal or vertical spindle and a plain "
         "or universal (swivelling) table, for the floor or the bench (TM 10-445, paras. 26b, "
         "27d, 28).",
         ["Hands near the rotating cutter, or chips cleared by hand, cause injuries: keep hands "
          "away and never clear chips by hand (TM 10-445, para. 37b(1)).",
          "Power feed left engaged runs the table to the end of its travel: disengage it before "
          "then, or set the trip (TM 10-445, para. 28)."],
         parent="ws-milling"),
    tech("ws-drilling", "Drilling machines (drill presses)",
         "A machine that holds, rotates and feeds a drill into the work. Sensitive drill presses, "
         "on the bench or the floor, are fed by hand with a lever; power-feed presses are heavier, "
         "with more capacity; radial drills carry the head on an arm, so heavy work can be drilled "
         "anywhere within the arm's reach without moving it. Feed is how far the drill advances "
         "in one revolution (TM 10-445, paras. 5, 6, 8d).",
         ["Work that is not held can be torn round by the drill: fasten it in a vise clamped to "
          "the table, or to a fixture (TM 10-445, para. 10b(3)).",
          "Feeding the spindle beyond its travel (TM 10-445, para. 10b(2))."]),
    tech("ws-grinding", "Grinding machines",
         "An abrasive wheel turning at high surface speed removes small amounts of metal, for "
         "accuracy and finish or to sharpen tools. Named by the surface they grind: cylindrical "
         "(external), internal, surface (flat and horizontal), face (flat and vertical) and "
         "centreless grinders; bench grinders sharpen lathe tools and drills. Wheels commonly run "
         "at 5,000 to 6,000 feet per minute at the rim (TM 10-445, paras. 14b, 43b, 46b(1)).",
         ["A grinding wheel can burst. Inspect and ring-test it immediately before mounting: a "
          "cracked wheel sounds dead and is not used (OSHA 29 CFR 1910.215(d)(1)).",
          "Work jammed between the wheel and the rest can break the wheel: keep the work rest "
          "within 1/8 inch (3 mm) of the wheel, adjusted only with the wheel stopped (OSHA 29 CFR "
          "1910.215(a)(4)).",
          "Every wheel is guarded against the pieces of a broken wheel (TM 10-445, para. 47o); on "
          "bench and floor grinders the guard's adjustable tongue stays within 1/4 inch (6 mm) of "
          "the wheel (OSHA 29 CFR 1910.215(b)(9)).",
          "Forcing a wheel onto its spindle can crack it: flanges at least a third of the wheel's "
          "diameter, compressible washers, and the nut only tight enough to hold (TM 10-445, para. "
          "44e).",
          "Vitrified and silicate wheels are not run faster than the usual 5,000 to 6,000 ft/min, "
          "except on cylindrical grinders (TM 10-445, para. 46b(1))."],
         sc=True),
    tech("ws-cnc-control", "CNC control systems and retrofits",
         "Software and motion-control electronics that drive a machine's axes from a part program "
         "(G-code). Open controllers such as LinuxCNC drive milling machines, lathes, plasma and "
         "laser cutters and other machines, so a machine whose control has failed or is obsolete "
         "can be retrofitted, and a manual machine converted, rather than replaced (linuxcnc.org). "
         "LinuxCNC began as the Enhanced Machine Controller written at the US National Institute "
         "of Standards and Technology (LinuxCNC history).",
         [], pathway="recondition"),
]


def assessment(subject, attribute, value, source, locator, excerpt=""):
    return {"subject_type": "implementation", "subject": subject, "attribute": attribute,
            "value": value, "state": "SUPPORTED", "source": source, "locator": locator,
            "excerpt": excerpt[:300], "basis": READ}


ASSESSMENTS = [
    assessment("ws-milling-manual", "description.mechanism",
               "Column-and-knee milling machines, the most common kind, have horizontal or "
               "vertical spindles and plain or universal tables, for floor or bench mounting.",
               TM, "para. 26b", "Column and knee machines, which are in most common use, are made "
               "with either horizontal or vertical spindles"),
    assessment("ws-milling-manual", "description.feeds",
               "Three table movements, vertical, longitudinal and transverse, by hand or by power.",
               TM, "para. 28a", "Three distinct table movements or feeds, either hand or power, "
               "are available on milling machines"),
    assessment("ws-milling-manual", "hazard.cutter", "Keep hands away from rotating cutters; never "
               "remove chips by hand.", TM, "para. 37b(1)", "Keep hands and fingers away from "
               "rotating cutters. Never use hands to remove chips."),
    assessment("ws-drilling", "description.mechanism",
               "A drilling machine holds, rotates and feeds the cutting tool.", TM, "para. 5",
               "the machine which holds, rotates, and feeds the cutting tool is called a drilling "
               "machine or more commonly a drill press."),
    assessment("ws-drilling", "description.variants",
               "Sensitive presses are fed by hand only; power-feed presses are heavier with more "
               "capacity; radial drills reach any point under the arm without moving the work.",
               TM, "para. 6", "Holes can be drilled in any location within reach of the arm "
               "without moving the work."),
    assessment("ws-drilling", "hazard.work_holding", "Work is fastened firmly in a vise clamped to "
               "the table or to a fixture.", TM, "para. 10b(3)", "Work should be fastened firmly "
               "in a vise clamped to the table or screwed to a suitable fixture."),
    assessment("ws-grinding", "description.variants",
               "Cylindrical, internal, surface, face, centreless and special grinding.", TM,
               "para. 43b", "Surface grinding, in which metal is removed from a flat horizontal "
               "surface."),
    assessment("ws-grinding", "performance.wheel_speed",
               "Wheel surface speeds of 5,000 to 6,000 ft/min are most common.", TM, "para. 46b(1)",
               "Surface speeds of 5,000 to 6,000 feet per minute are most commonly used."),
    assessment("ws-grinding", "hazard.ring_test",
               "Wheels are inspected and ring-tested immediately before mounting; a cracked wheel "
               "sounds dead and is not used.", OSHA, "1910.215(d)(1)",
               "Immediately before mounting, all wheels shall be closely inspected and sounded by "
               "the user (ring test)"),
    assessment("ws-grinding", "hazard.work_rest",
               "Work rests are kept within 1/8 inch of the wheel, adjusted with the wheel stopped.",
               OSHA, "1910.215(a)(4)", "Work rests shall be kept adjusted closely to the wheel with "
               "a maximum opening of one-eighth inch"),
    assessment("ws-grinding", "hazard.tongue_guard",
               "On bench and floor stands the adjustable tongue stays within 1/4 inch of the wheel.",
               OSHA, "1910.215(b)(9)", "the distance between the wheel periphery and the adjustable "
               "tongue or the end of the peripheral member at the top shall never exceed "
               "one-fourth inch."),
    assessment("ws-cnc-control", "description.mechanism",
               "LinuxCNC accepts G-code and drives milling machines, lathes, 3D printers, laser and "
               "plasma cutters, robot arms and more.", LCNC, "home page",
               "LinuxCNC controls CNC machines. It can drive milling machines, lathes, 3D printers, "
               "laser cutters, plasma cutters, robot arms, hexapods, and more."),
    assessment("ws-cnc-control", "description.origin",
               "LinuxCNC began as NIST's Enhanced Machine Controller (EMC).", LHIST, "Origin",
               "EMC (the Enhanced Machine Controller) was created by NIST, the National Institute "
               "of Standards and Technology"),
]
RELATIONS = [
    {"technology": t, "related": "ws-cnc-control", "kind": "enabled-by", "state": "SUPPORTED",
     "source": LCNC, "locator": "home page",
     "note": "A CNC machine's axes are driven by its control; LinuxCNC drives milling machines "
             "and lathes."} for t in ("ws-milling-cnc", "ws-lathe-cnc")]
LINUXCNC = {
    "technology": "ws-cnc-control",
    "description": "LinuxCNC (GPL-2.0): control software that runs under Linux with real-time "
                   "extensions, accepts G-code and drives CNC machines. It is used to retrofit "
                   "machine tools whose controls have failed or are obsolete, and to convert "
                   "manual machines. It began as NIST's Enhanced Machine Controller (linuxcnc.org; "
                   "LinuxCNC history). Control software, not a machine tool."}

# record: (route to add, or the name of the route it is folded into; route note)
PURCHASE = {
    "mach-purchase-new": ("+Buy a new bench lathe, milling machine and drill press",
                          "Commercial machine tools bought new; the quality of low-cost imports "
                          "varies."),
    "snow-used-snowmobile": ("+Buy a used snowmobile or tracked ATV",
                             "Bought locally; needs fuel, spares and servicing."),
    "veh-used-4wd": ("Private or shared car",
                     "For example a used 4WD car, van or pickup, with winter tyres where the law "
                     "requires them."),
    "fa-kit-purchased": ("+Buy a stocked first aid kit",
                         "A commercial kit for home, vehicle and workshop, with additions for "
                         "farm and workshop injuries."),
    "vent-commercial-hrv-erv": ("Balanced ventilation with heat recovery",
                                "A certified commercial HRV or ERV; freeze-up, unbalanced airflow, "
                                "poor installation and missed maintenance are the common "
                                "problems in cold climates."),
    "draught-window-shrink-film": ("+Buy a window shrink-film kit",
                                   "Seals draughty windows for the winter in about 15 minutes."),
    "elec-shs-iec-quality-verified": ("Solar PV",
                                      "Small kits: choose ones tested to IEC TS 62257-9-8."),
    "grain-pics-bags": ("Sealed food-safe containers",
                        "Including triple-layer hermetic grain bags (PICS)."),
    "seed-ossi-pledge": ("+Buy Open Source Seed Initiative pledged varieties",
                         "Seed of pledged varieties may be saved, grown, shared and improved."),
}
STALE_ROUTES = {("ws-machining", "Restored manual machine tools"): "ws-manual-machining",
                ("ws-machining", "CNC where justified by recorded demand"): "ws-cnc-machining"}
PACK_NOTES = {"AC-BP-WB": "released 2026-12-18, not yet physically tested",
              "AC-BP-PB": "released 2026-12-18, not yet physically tested"}


def plan(g):
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = [f"{t['code']} exists" for t in TECHS if t["code"] in impls]
    changed = {}

    def cap(code):
        if code not in changed:
            changed[code] = cap_record(caps[code])
        return changed[code]
    for code, (route, note) in PURCHASE.items():
        i = impls.get(code)
        if not i or i["kind"] != "design" or i["status"] != "candidate":
            problems.append(f"{code} is {i and (i['kind'], i['status'])}")
            continue
        rec = cap(i["capability"])
        if route.startswith("+"):
            rec["routes"].append({"name": route[1:], "note": note, "access": "purchase",
                                  "implementation": i.get("technology")})
        else:
            hit = [r for r in rec["routes"] if r["name"] == route]
            if len(hit) != 1:
                problems.append(f"{i['capability']}: route {route!r} found {len(hit)} times")
                continue
            hit[0]["note"] = (hit[0].get("note", "") + " " + note).strip()
    for (c, route), stale in STALE_ROUTES.items():
        hit = [r for r in cap(c)["routes"] if r["name"] == route]
        if len(hit) != 1 or hit[0].get("implementation") != stale:
            problems.append(f"{c}: route {route!r} does not name {stale}")
        else:
            hit[0].pop("implementation")
    for c in caps.values():
        for r in c.get("routes") or []:
            if r.get("pack") in PACK_NOTES and r.get("note") != PACK_NOTES[r["pack"]]:
                hit = [x for x in cap(c["code"])["routes"] if x.get("pack") == r["pack"]]
                for x in hit:
                    x["note"] = PACK_NOTES[r["pack"]]
    lin = impls.get("mach-linuxcnc-retrofit")
    if not lin or lin.get("technology") != "ws-milling-cnc":
        problems.append("mach-linuxcnc-retrofit is not on ws-milling-cnc")
    for t in ("ws-milling", "ws-milling-cnc", "ws-lathe-cnc"):
        if t not in impls:
            problems.append(f"no {t}")
    copied = []
    for a in g["assessments"]:
        if a["subject"] in PURCHASE and a.get("source") and a.get("state") == "SUPPORTED":
            t = impls[a["subject"]].get("technology")
            copied.append({"subject_type": "implementation", "subject": t,
                           "attribute": "acquisition." + a["attribute"], "value": a["value"],
                           "state": a["state"], "source": a["source"],
                           "locator": a.get("locator") or "", "excerpt": (a.get("excerpt") or "")[:300],
                           "basis": f"Copied 2026-12-18 from {a['subject']} (an acquisition route, "
                                    f"not a design); first assessed by {a.get('assessor')}."[:500]})
    return changed, copied, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    if argv[1] == "--routes":
        return routes(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    changed, copied, problems = plan(g)
    print("technologies", [t["code"] for t in TECHS], "| relations", len(RELATIONS),
          "| assessments", len(ASSESSMENTS), "+ copied", len(copied))
    print("capabilities changed", sorted(changed), "| records rejected", len(PURCHASE))
    for c, rec in sorted(changed.items()):
        for r in rec["routes"]:
            print(f"   {c} | {r.get('access')} | {r['name']} | {r.get('implementation')} | "
                  f"{r.get('note', '')[:90]}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    if os.path.exists(os.path.join(out, "done.json")):
        print(f"{out} holds an earlier run")
        return 1
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    impls = {i["code"]: i for i in g["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    lin = impl_record(impls["mach-linuxcnc-retrofit"], source_keys)
    lin["kind"] = "design"
    lin.update(LINUXCNC)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "phase 6 technology corrections: manual milling, drilling and grinding; CNC "
                   "control software; purchase records to capability routes",
        "sources": SOURCES, "capabilities": list(changed.values()),
        "implementations": TECHS + [lin], "relations": RELATIONS,
        "assessments": ASSESSMENTS + copied})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    done = {"update": r["update_id"], "rejected": []}
    if not r["skipped"]:
        for code, (route, _) in PURCHASE.items():
            call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision", {
                "decision": "rejected", "decided_by": BY,
                "note": f"Acquisition information, not a design (closeout phase 6, section 3): "
                        f"recorded as the purchase route '{route.lstrip('+')}' of "
                        f"{impls[code]['capability']}; its sourced assessments were copied to "
                        f"{impls[code].get('technology')}."})
            done["rejected"].append(code)
    json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("rejected", done["rejected"])
    return 0 if not r["skipped"] else 3


def update_caps(api, rows, summary, why, by):
    """An update leaves approved capabilities as they are: those among rows are
    reopened, updated and approved again with their previous decision."""
    caps = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    approved = [r["code"] for r in rows if caps[r["code"]]["status"] == "approved"]
    for code in approved:
        call(api, "POST", f"/graph/capabilities/{caps[code]['id']}/decision",
             {"decision": "candidate", "decided_by": by, "note": f"Reopened 2026-12-18 for {why}."})
    r = call(api, "POST", "/graph/updates", {"origin": "maintainer", "proposed_by": PROPOSER,
                                             "summary": summary, "capabilities": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for code in approved:
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{c['id']}/decision", {
            "decision": "approved", "decided_by": by,
            "note": (f"Approved again 2026-12-18, content unchanged but for {why}."
                     + cc.previous(c))[:2000], "independent_check": c.get("independent_check")})
    return r, approved


def routes(out, api):
    """The approved capabilities update 482 kept unchanged get their routes."""
    pre = json.load(open(os.path.join(out, "pre.json")))
    changed, _, _ = plan(pre)
    caps = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    def key(rs):
        return [tuple(r.get(k) or None for k in ("name", "note", "access", "implementation", "pack"))
                for r in rs]
    rows = [rec for code, rec in changed.items() if key(caps[code]["routes"]) != key(rec["routes"])]
    print("capabilities still without their routes:", [r["code"] for r in rows])
    if "--apply" not in sys.argv or not rows:
        return 0
    r, approved = update_caps(api, rows, "phase 6: acquisition records as purchase routes; stale "
                              "route links and pack notes corrected",
                              "its routes (closeout phase 6: acquisition records recorded as "
                              "purchase routes, stale route links and pack notes corrected)", BY)
    json.dump({"update": r["update_id"], "reapproved": approved},
              open(os.path.join(out, "routes.json"), "w"), indent=1)
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    pre = json.load(open(os.path.join(out, "pre.json")))
    caps = {c["code"]: c for c in pre["capabilities"]}
    impls = {i["code"]: i for i in pre["implementations"]}
    changed, _, _ = plan(pre)
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    g = call(api, "GET", "/graph/export?candidates=true")
    now = {i["code"]: i for i in g["implementations"]}
    by = BY + " (rollback)"
    lin = impl_record(impls["mach-linuxcnc-retrofit"], source_keys)
    lin["kind"] = "design"
    update_caps(api, [cap_record(caps[c]) for c in changed], "rollback: phase 6 routes",
                "the rollback of c6_tech.py", by)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: phase 6 technology corrections", "implementations": [lin]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for code in PURCHASE:
        call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
             {"decision": "candidate", "decided_by": by, "note": "Rollback of c6_tech.py."})
    for t in TECHS:
        if t["code"] in now and now[t["code"]]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[t['code']]['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "Rollback of c6_tech.py."})
    for rel in g["relations"]:
        if any(rel["technology"] == x["technology"] and rel["related"] == x["related"]
               and rel["kind"] == x["kind"] for x in RELATIONS):
            call(api, "POST", f"/graph/relations/{rel['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "Rollback of c6_tech.py."})
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
