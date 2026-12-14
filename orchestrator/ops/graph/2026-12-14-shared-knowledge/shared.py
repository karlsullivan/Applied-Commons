"""Stage 1 consolidation, shared technical knowledge (programme 5.2), 2026-12-14.

    shared.py API OUT/ [--post]

Electric motors and mechanical power transmission (shafts, bearings,
couplings, belts, chains, gears) had no record of their own: each machine
described its own. They become one candidate capability each, and the
capabilities that use them reference them through dependency edges whose
condition and note carry the application's own requirements. The library's
motor, bearing and drive records link to them as candidates. The other
shared topics already have a capability that holds them (ws-metrology,
ws-tool-sharpening, ws-hand-tools-fastening, elec-site-distribution,
water-lifting, the timber and metalworking capabilities).

Without --post it checks the records and writes OUT/payload.json (validate
it in the API container with ../2026-12-13-qa/validate_api.py)."""
import json
import os
import sys
import urllib.request
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13-qa"))
import apply_qa  # noqa: E402  (private_names)

BY = "Claude Code (claude-opus-5-5), Stage 1 consolidation 2026-12-14"

MOTORS = {
    "code": "mech-electric-motors",
    "name": "Electric motors: selection, protection and upkeep",
    "description": (
        "Choosing an electric motor for a machine's duty (power, speed, starting load, duty "
        "cycle, supply, mounting and enclosure), protecting it against overload, phase loss and "
        "earth faults, and keeping it running: cooling, bearings, insulation testing, rewinding "
        "or replacement. Held once here; each machine that uses a motor names its own duty."),
    "purpose": "One body of motor knowledge for pumps, saws, mills, machine tools, fans and hoists.",
    "requires": {
        "knowledge": ["motor ratings and duty types (IEC 60034-1)",
                      "frame and flange dimensions (IEC 60072; AC standard ac-motor-flange-iec60072)"],
        "tools": ["insulation resistance tester", "clamp meter", "tachometer"],
        "skills": ["safe isolation of an electrical supply"]},
    "produces": ["shaft power for machines"],
    "external_dependencies": ["new motors, electrical steel, magnets and winding wire are "
                              "industrial products (library DEP04)"],
    "failure_modes": ["overheating from overload, blocked cooling or a duty heavier than rated",
                      "bearing wear or lubrication failure",
                      "insulation breakdown from moisture, heat or age",
                      "loss of one phase on a three-phase supply",
                      "an enclosure unsuited to the dust or water where it runs"],
    "uncertainties": ["which motor sizes and supplies the first machines need"],
    "safety_critical": True, "confidence": "unknown",
    "routes": [{"name": "New motor sized to the duty", "access": "purchase"},
               {"name": "Salvaged motor, tested before use", "access": "restore"},
               {"name": "Rewind and qualify an existing motor (library PROC18)",
                "access": "restore"}],
}
TRANSMISSION = {
    "code": "mech-power-transmission",
    "name": "Mechanical power transmission: shafts, bearings, couplings, belts, chains and gears",
    "description": (
        "Getting power from a motor or engine to a machine at the speed and torque it needs: "
        "shafts and keys, bearings and their lubrication, couplings, belt and chain drives, gears "
        "and gearboxes. Selecting and sizing them for the load, aligning and tensioning them, and "
        "guarding moving parts. Held once here; each machine names its own speed, torque and duty."),
    "purpose": "One body of drive knowledge for mills, saws, pumps, machine tools and shared power modules.",
    "requires": {
        "knowledge": ["bearing load and life ratings", "belt and chain drive selection"],
        "tools": ["bearing pullers and heater (library R011, R012)",
                  "pulley alignment tool (library R014)"]},
    "produces": ["shaft power at the speed and torque a machine needs"],
    "external_dependencies": ["precision rolling bearings are industrial products (library DEP01)"],
    "failure_modes": ["misalignment wearing bearings, belts and couplings",
                      "lubrication neglected or contaminated",
                      "belts or chains too slack or too tight",
                      "unguarded moving parts injuring people",
                      "a shaft, key or gear too small for the load"],
    "uncertainties": ["which parts can be made locally and which must be bought"],
    "safety_critical": True, "confidence": "unknown",
    "routes": [{"name": "Standard bearings, belts, chains and couplings", "access": "purchase"},
               {"name": "Parts salvaged from machines and vehicles, inspected", "access": "restore"},
               {"name": "Shafts and gears machined locally (library PROC16, PROC17)",
                "access": "fabricate"}],
}
NEW = [MOTORS, TRANSMISSION]
LINKS = [{"capability": c["code"], "category": cat, "relevance": "supporting",
          "note": "shared technical knowledge"}
         for c in NEW for cat in ("Fabrication and tools", "Autonomy and productive capability")]
M, T = MOTORS["code"], TRANSMISSION["code"]
# (capability, requires, kind, condition, note): the application's own requirements.
EDGES = [
    (M, "elec-site-distribution", "requires", "mains-powered motor", "supply, protection and isolation"),
    (M, T, "benefits-from", "", "motor bearings and the coupling to the load"),
    (M, "ws-electronics-repair", "benefits-from", "variable-speed drive or soft starter", ""),
    (T, "ws-metrology", "benefits-from", "", "fits, alignment and wear measurement"),
    (T, "ws-machining", "benefits-from", "", "shafts, keys and gears made locally"),
    ("water-lifting", M, "requires", "where the pump is electric",
     "continuous duty; enclosure for a wet location"),
    ("timber-sawmilling", T, "requires", "", "blade or band drive, guarded"),
    ("timber-sawmilling", M, "requires", "where the mill is driven electrically",
     "high starting load; dust-protected enclosure"),
    ("timber-sawmilling", "ws-tool-sharpening", "benefits-from", "", "saw teeth"),
    ("ws-machining", T, "requires", "", "spindle and feed drives"),
    ("ws-machining", M, "requires", "powered machine tools", ""),
    ("food-processing-milling-pressing", M, "requires", "where the mill or press is powered", ""),
    ("food-processing-milling-pressing", T, "requires", "where the mill or press is powered", ""),
    ("shel-ventilation-moisture", M, "benefits-from", "mechanical ventilation",
     "continuous-duty fan motors"),
    ("farm-shared-power-modules", T, "requires", "", "shafts, couplings and drives shared between machines"),
    ("farm-shared-power-modules", M, "benefits-from", "electric rotary drive", ""),
    ("ws-mechanical-maintenance", T, "benefits-from", "",
     "bearing, belt, chain and gearbox replacement"),
    ("trans-electric-drive-control", M, "requires", "", "the motor the controller drives"),
]
LIB = "ac-tool-library"
LIBRARY_LINKS = [(f"{LIB}:{k}:{r}", M, why) for k, r, why in [
    ("items", "X112", "an electric motor drive"), ("items", "X234", "motor rewinding"),
    ("items", "X235", "motor insulation testing"), ("items", "X236", "motor testing"),
    ("items", "E030", "motor controller testing"),
    ("material_product_nodes", "MAT28", "a purchased motor"),
    ("material_product_nodes", "MAT29", "a rebuilt motor"),
    ("material_product_nodes", "MAT93", "motor core and rotor"),
    ("resources", "RES15", "a purchased motor"), ("external_dependencies", "DEP04", "motor materials"),
    ("process_routes", "PROC18", "motor rewinding"), ("shared_modules", "MOD01", "a rotary drive")]] + [
    (f"{LIB}:{k}:{r}", T, why) for k, r, why in [
    ("items", "M034", "gears"), ("items", "R011", "bearing fitting"),
    ("items", "R012", "bearing removal"), ("items", "R014", "pulley alignment"),
    ("items", "X227", "gear cutting"), ("items", "X228", "gear cutting"),
    ("items", "X237", "gearbox assembly"), ("items", "X238", "bearing races"),
    ("material_product_nodes", "MAT25", "shafts"), ("material_product_nodes", "MAT26", "gears"),
    ("material_product_nodes", "MAT27", "rolling bearings"),
    ("material_product_nodes", "MAT33", "bearing bronze"),
    ("resources", "RES10", "bearing bronze"), ("resources", "RES16", "bearings"),
    ("external_dependencies", "DEP01", "precision bearings"),
    ("process_routes", "PROC16", "shafts"), ("process_routes", "PROC17", "gears"),
    ("shared_modules", "MOD01", "a rotary drive")]]


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b"null")


def main(argv):
    api, out, post = argv[1].rstrip("/"), Path(argv[2]), "--post" in argv
    g = call(api, "GET", "/graph/export?candidates=true")
    caps = {c["code"]: c for c in (g.get("capabilities") or []) + (g.get("pending") or [])}
    problems = [f"{c['code']} already exists" for c in NEW if c["code"] in caps]
    new = {c["code"] for c in NEW}
    have = {(d["capability"], d["requires"]) for d in g.get("dependencies") or []}
    for a, b, *_ in EDGES:
        for code in (a, b):
            if code not in new and code not in caps:
                problems.append(f"no capability {code}")
        if (a, b) in have:
            problems.append(f"{a} -> {b} already exists")
    lib = call(api, "GET", "/library/export").get("records") or {}
    keys = {f"{LIB}:{k}:{r['id']}" for k, rows in lib.items() for r in rows}
    problems += [f"no library record {k}" for k, _, _ in LIBRARY_LINKS if k not in keys]
    update = {"origin": "applied-commons", "proposed_by": BY,
              "summary": "Stage 1 consolidation: electric motors and power transmission held once, "
                         "referenced by the capabilities that use them",
              "capabilities": NEW, "links": LINKS,
              "dependencies": [{"capability": a, "requires": b, "kind": k, "condition": c,
                                "note": n, "state": "INFERRED"} for a, b, k, c, n in EDGES]}
    if apply_qa.private_names(json.dumps(update, ensure_ascii=False)):
        problems.append("a private place name is in the payload (country level only)")
    out.mkdir(parents=True, exist_ok=True)
    (out / "payload.json").write_text(json.dumps(
        {"updates": [update], "tasks": [], "decided_by": BY}, ensure_ascii=False))
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    print(f"checked: {len(NEW)} capabilities, {len(EDGES)} dependencies, "
          f"{len(LIBRARY_LINKS)} library links")
    if not post:
        return 0
    r = call(api, "POST", "/graph/updates", update)
    print("graph update", r["update_id"], r["counts"])
    for s in r["skipped"]:
        print(" SKIPPED", s)
    n = 0
    for record, cap, why in LIBRARY_LINKS:
        call(api, "POST", "/library/links", {
            "record": record, "target_type": "capability", "target": cap,
            "basis": f"Uses the shared knowledge of {why}.", "status": "candidate",
            "decided_by": BY})
        n += 1
    print("library links proposed", n)
    return 2 if r["skipped"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
