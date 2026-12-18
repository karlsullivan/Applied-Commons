"""Graph reviews returned by 2026-12-18 and not applied by an earlier run:
first technology reviews 1865-1876 and second ones 1958-1981, under the rule
of c5_rereviews.py; and capability review 186's correction to
shel-frost-safe-foundation. queue_reviews.py then queues the reviews of the
corrected records and of the candidate capabilities.

    reviews.py API OUT/ [--apply] [--show]
    reviews.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "c5", os.path.join(HERE, "..", "2026-12-17-closeout", "c5_rereviews.py"))
c5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c5)
c2 = c5.c2
cc, call = c2.cc, c2.call

c5.JOBS = (1865, 1866, 1867, 1868, 1869, 1871, 1872, 1873, 1874, 1875, 1876,
           1958, 1959, 1961, 1965, 1966, 1967, 1968, 1969, 1970, 1971, 1972, 1973, 1974,
           1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982)
c5.PROPOSER = "Claude Code (claude-opus-5-5), technology reviews 2026-12-18 (closeout phase 7)"
c5.SUMMARY = ("technology reviews returned by 2026-12-18 (jobs 1865-1876, 1958-1981): sourced "
              "maturity and missing hazards")
# Hazards as the reviews gave them, less the reviewers' notes to the maintainer; an
# empty text drops one (already on the parent record, or the reviewer found no source).
c5.REWORD = {
    ("centrifugal-pump-magnetic", "Low-flow overheating"): (
        "Low-flow overheating, gas entrainment, or running near the liquid's vapour pressure "
        "(Klaus Union)."),
    ("centrifugal-pump-magnetic", "Hydrocarbon/leak service"): (
        "A failed containment shell releases the pumped fluid, often a hazardous one, since "
        "leak-free service is why these pumps are chosen; API 685 protection monitors bearing "
        "temperature, motor power, level and suction pressure."),
    ("cold-vapour-compression", "Ignition-source exposure"): (
        "Ignition of a leaking hydrocarbon refrigerant (R-290, R-600a) by electrical contacts, "
        "thermostats, hot surfaces or open flames during repair: hot work stops during a leak "
        "(OSHA 3836)."),
    ("cold-vapour-compression", "Electrical hazards during repair"): (
        "Electrical hazards during repair and maintenance: energised work and stored energy "
        "(OSHA 3836)."),
    ("food-aquaponics-media-bed", "Economic venture failure"): "",
    ("mech-motor-induction", "VFD-induced bearing currents"): (
        "Bearing currents under a variable-frequency drive: drive harmonics induce a shaft voltage "
        "that discharges through the bearings and pits them; insulated bearings and "
        "shaft-grounding brushes prevent it, and low-speed running needs auxiliary cooling "
        "(DOE AMO 2014, pp. 39-40)."),
    ("pump-seal-replacement", "Mechanical-seal failure mechanisms"): (
        "Mechanical-seal failure: debris wedged into the seal faces, or a spring or bellows "
        "losing tension so the faces separate (DOE/HI pump sourcebook, p. 22)."),
    ("ws-lathe-cnc", "Thrown chuck key"): (
        "Thrown chuck key or unsecured workpiece: at CNC spindle speeds and in automatic cycles "
        "there is no time to react once the cycle starts; interlocked guards and chuck-key "
        "switches are the mitigations."),
    ("ws-lathe-cnc", "Entanglement with rotating"): (
        "Entanglement with the rotating chuck or workpiece (hair, sleeves, gloves, rags), which "
        "persists unattended once an automatic cycle starts."),
    ("ws-lathe-cnc", "Hot, sharp swarf and flying chips ejected"): (
        "Hot, sharp swarf and flying chips ejected at force: dry turning produces very hot chips "
        "that burn on contact and are thrown several metres."),
    ("ws-lathe-cnc", "Electrical hazards: CNC lathes"): (
        "Electrical hazards: CNC lathes carry mains-power drives, servo amplifiers and control "
        "cabinets, with fault exposure and arc flash during maintenance."),
    ("ws-milling", "Broken milling cutters"): "",
}

FOUNDATION = "shel-frost-safe-foundation"
R403 = ("An unheated space (porch, garage, carport, utility room), or a building not kept at a "
        "monthly mean of at least 18 °C (64 °F): frost-protected shallow foundations "
        "are not allowed under it, as the ground beneath can freeze (IRC R403.3).")


def foundation(api, out, apply):
    caps = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    c = caps[FOUNDATION]
    if c["status"] != "candidate" or R403 in c["failure_modes"]:
        print(f"{FOUNDATION}: {c['status']}, correction {'present' if R403 in c['failure_modes'] else 'absent'}; left alone")
        return 0
    rec = cc.cap_record(c)
    rec["failure_modes"] = rec["failure_modes"] + [R403]
    print(f"{FOUNDATION}: add failure mode (review 186) | {R403}")
    if not apply:
        return 0
    json.dump(c, open(os.path.join(out, "foundation-pre.json"), "w"), indent=1)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": c5.PROPOSER,
        "summary": "capability review 186 (job 1787): the IRC R403.3 limit on frost-protected "
                   "shallow foundations", "capabilities": [rec]})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    json.dump({"update": r["update_id"]}, open(os.path.join(out, "foundation-done.json"), "w"))
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    rc = c2.rollback(out, api) if os.path.exists(os.path.join(out, "plan.json")) else 0
    path = os.path.join(out, "foundation-pre.json")
    if os.path.exists(path):
        r = call(api, "POST", "/graph/updates", {
            "origin": "maintainer", "proposed_by": c5.PROPOSER + " (rollback)",
            "summary": "rollback: capability review 186 correction",
            "capabilities": [cc.cap_record(json.load(open(path)))]})
        print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
        rc = rc or (3 if r["skipped"] else 0)
    return rc


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    rc = c5.main(argv)
    if rc:
        return rc
    return foundation(api, out, "--apply" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
