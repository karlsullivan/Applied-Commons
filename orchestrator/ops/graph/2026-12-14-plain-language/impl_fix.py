"""Legacy audit corrections to implementation records, approved by the
maintainer on 2026-12-14 (ops/qa/directive-2026-12-14/legacy-audit.md,
"Technology and design relationships" and "Descriptions"): design tools and
machine firmware are recorded as alternatives that say what they design or
control, not as ways of doing the function; two collections say they are
design sources; three one-line descriptions are written from their sources.
All are candidates, so no decision changes. san-bathing-laundry, approved,
gets the purpose it lacks and is approved again with its decision carried.

    impl_fix.py API OUT/ [--apply]
    impl_fix.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, cap_record, impl_record, previous = cc.call, cc.cap_record, cc.impl_record, cc.previous

DAY = "2026-12-14"
BY = "maintainer (legacy audit corrections 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), legacy audit 2026-12-14"

# code: (role or None to keep, description)
IMPLS = {
    "design-tespy": ("alternative",
        "Design tool for cold stores: a Python toolkit (JOSS paper) that simulates refrigeration, heat-pump "
        "and absorption cycles, for sizing the refrigeration plant; active."),
    "san-modelica-wastewater": ("alternative",
        "Design tool for treatment plants: a Modelica library of the IWA activated-sludge models ASM1, ASM2d "
        "and ASM3, with clarifier models; last release 2015 (v2.1.0)."),
    "water-aguaclara-design": ("alternative",
        "Design tool for AguaClara gravity plants: a Python package (v0.4, under rapid development) that sizes "
        "coagulant dosing, flocculator, sedimentor, filter and LFOM; no disinfection module. The field record "
        "(20+ plants since 2005) is of the plants, not of this package. Its test suite passed 474 of 476 tests "
        "when installed on 2026-12-01."),
    "san-redbasica-sewer-design": ("alternative",
        "Design tool for sewer networks: a free QGIS plugin that lays out condominial and conventional "
        "collection networks to Brazilian standard NBR 9649 and exports them to EPA SWMM; developed for IDB, "
        "AECID and LAIF."),
    "dfab-grbl": ("alternative",
        "Firmware for a CNC router or mill: runs G-code on a plain Arduino; original repository inactive since "
        "2021 (successors such as FluidNC)."),
    "dfab-meerk40t": ("alternative",
        "Control software for a laser cutter: K40, GRBL and fibre lasers."),
    "dfab-openbuilds-control": ("alternative",
        "Control software for an OpenBuilds CNC router; last update 2025."),
    "dfab-klipper": ("alternative",
        "Firmware for an FDM 3D printer: pairs the printer's microcontroller with a small computer; active."),
    "drive-ebics": ("alternative",
        "Firmware for Lishui hub-motor controllers (field-oriented control), a component of an electric drive "
        "(catalogue summary)."),
    "shel-open-building-institute": (None,
        "A design source, not one design: the Open Building Institute's CC BY-SA 4.0 library of building "
        "designs, structural modules and parts, meant to be adapted and built by communities (catalogue "
        "summary; site not read)."),
    "cook-aprovecho-rocket-stove": (None,
        "A design source, not one stove: the Aprovecho Research Center's rocket-stove design principles (1982 "
        "guidelines) and the stoves built on them. Institutional stoves in six southern African countries "
        "(ProBEC, 2003-07) saved about 70% of wood against an open fire; brick stoves adapted by GIZ in Kenya "
        "saved 50-60% against a three-stone fire."),
    "snow-used-snowmobile": (None,
        "A second-hand snowmobile, or an ATV fitted with tracks, bought locally: moves people and loads over "
        "snow off cleared roads. Needs fuel, spares and servicing. No source attached."),
    "evap-smartcool-iot": (None,
        "ESP32 controller for an evaporative cooler, with touch control and MQTT telemetry; MIT licence; early "
        "(2025, three files)."),
    "grain-ehgs-app": (None,
        "Mobile app (Expo/React Native) for monitoring hermetic maize storage from sensors; early. Public code "
        "with no licence file, so it may not be reused until one is added."),
}
CAPS = {"san-bathing-laundry": {"purpose": "Personal hygiene and clean clothes."}}


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = [f"{k} is {impls.get(k, {}).get('status')}" for k in IMPLS if impls.get(k, {}).get("status") != "candidate"]
    problems += [f"{k} is {caps.get(k, {}).get('status')}" for k in CAPS if caps.get(k, {}).get("status") != "approved"]
    print("revision", g["graph_revision"], "| implementations", len(IMPLS), "| capabilities", list(CAPS))
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    rows = []
    for code, (role, desc) in IMPLS.items():
        rec = impl_record(impls[code], source_keys)
        rec["description"] = desc
        if role:
            rec["role"] = role
        rows.append(rec)
    crows = []
    for code, fields in CAPS.items():
        call(api, "POST", f"/graph/capabilities/{cap_ids[code]}/decision",
             {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY} for the legacy audit."})
        rec = cap_record(caps[code])
        rec.update(fields)
        crows.append(rec)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": "legacy audit: implementation roles and descriptions",
        "capabilities": crows, "implementations": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for code in CAPS:
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{cap_ids[code]}/decision", {
            "decision": "approved", "decided_by": BY,
            "note": (f"Approved again {DAY} by the maintainer after the legacy audit: purpose added, scope "
                     f"unchanged (graph update {r['update_id']})." + previous(c))[:2000],
            "independent_check": c.get("independent_check")})
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    got = {i["code"]: i for i in after["implementations"]}
    wrong = [k for k, (role, desc) in IMPLS.items()
             if got[k]["description"] != desc or got[k]["role"] != (role or impls[k]["role"])
             or got[k]["status"] != "candidate"]
    ac = {c["code"]: c for c in after["capabilities"]}
    wrong += [k for k, f in CAPS.items() if any(ac[k][x] != v for x, v in f.items()) or ac[k]["status"] != "approved"]
    print("revision", after["graph_revision"], "| not as intended:", wrong, "| problems", after["problems"])
    return 0 if not wrong and not after["problems"] and not r["skipped"] else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    by = f"{BY} (rollback)"
    impls = {i["code"]: i for i in g["implementations"]}
    caps = {c["code"]: c for c in g["capabilities"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    for code in CAPS:
        call(api, "POST", f"/graph/capabilities/{cap_ids[code]}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": "rollback: legacy audit implementations",
        "capabilities": [cap_record(caps[k]) for k in CAPS],
        "implementations": [impl_record(impls[k], source_keys) for k in IMPLS]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    for code in CAPS:
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{cap_ids[code]}/decision", {
            "decision": c["status"], "decided_by": c.get("decided_by") or by, "note": c.get("decision_note") or "",
            "independent_check": c.get("independent_check")})
    return 0 if not r["skipped"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
