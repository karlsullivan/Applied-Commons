"""Stage 1 consolidation, change set 1 (2026-12-14): project merges and
shared-module links, through the API.

    apply.py API [--post]

Without --post it checks every record is as expected and prints what it
would do. The module links are candidates for the maintainer to confirm
(POST /library/links/{id}/decision); decided_by keeps them through later
library imports."""
import json
import sys
import urllib.request

BY = "Claude Code (claude-opus-5-5), Stage 1 consolidation 2026-12-14"

# (duplicate id, its code, survivor id, its code, why)
MERGES = [
    (326, "c121-open-source-ecology-rocket-stove-rocket-",
     256, "c1-ose-rocket-stove-open-source-ecology",
     "Same design from the same source (OSE wiki, Rocket_Stove)."),
    (325, "c121-opensmartmeter-enaccess",
     133, "c154-enaccess-opensmartmeter-openpaygo-suite",
     "OpenSmartMeter is part of the EnAccess OpenSmartMeter + OpenPAYGO suite."),
]

# (library shared module, AC capability, basis)
MODULE_LINKS = [
    ("MOD01", "farm-shared-power-modules", "A rotary drive shared between machines."),
    ("MOD02", "farm-shared-power-modules", "Hydraulic power shared between machines."),
    ("MOD03", "ws-digital-fabrication",
     "CNC routers, laser cutters and printers move on linear positioning axes."),
    ("MOD04", "ws-digital-fabrication", "Houses the controllers of CNC machines."),
    ("MOD04", "trans-electric-drive-control", "Houses electric drive controllers."),
    ("MOD05", "ws-workshop-handling-storage", "A common base for mounting and moving machines."),
    ("MOD06", "farm-traction-earthmoving", "Interchangeable implements on traction and loading machines."),
    ("MOD07", "water-lifting", "Pumps and fluid connections."),
    ("MOD07", "water-distribution", "Pipe and hose connections between pump, store and use."),
    ("MOD08", "elec-power-conversion-control", "Energy management needs metered loads and sources."),
    ("MOD09", "trans-light-cargo", "Standard returnable containers for light cargo."),
    ("MOD10", "comms-offline-knowledge", "An offline store of maps, manuals and records."),
]


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b"null")


def main(argv):
    api, post = argv[1].rstrip("/"), "--post" in argv
    problems = []
    projects = {p["id"]: p for p in call(api, "GET", "/projects")}
    for dup, dup_code, keep, keep_code, _ in MERGES:
        for pid, code in ((dup, dup_code), (keep, keep_code)):
            p = projects.get(pid)
            if p is None or p["code"] != code:
                problems.append(f"project {pid} is not {code}")
            elif p["status"] == "merged":
                problems.append(f"project {pid} {code} is already merged")
    caps = {c["code"]: c for c in call(api, "GET", "/graph/capabilities")}
    mods = {r["id"] for r in (call(api, "GET", "/library/export").get("records") or {})
            .get("shared_modules") or []}
    for mod, cap, _ in MODULE_LINKS:
        if mod not in mods:
            problems.append(f"no library shared module {mod}")
        if (caps.get(cap) or {}).get("status") not in ("candidate", "approved"):
            problems.append(f"no live capability {cap}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if not post:
        print(f"checked: {len(MERGES)} merges, {len(MODULE_LINKS)} module links; nothing posted")
        return 0
    for dup, dup_code, keep, keep_code, why in MERGES:
        r = call(api, "POST", f"/projects/{dup}/merge", {"into": keep, "note": f"{why} {BY}"})
        print(f"merged {dup} {dup_code} into {keep} {keep_code}; jobs stopped: {r['stopped_jobs']}")
    for mod, cap, basis in MODULE_LINKS:
        r = call(api, "POST", "/library/links", {
            "record": f"ac-tool-library:shared_modules:{mod}", "target_type": "capability",
            "target": cap, "basis": basis, "status": "candidate", "decided_by": BY})
        print(f"link {r['id']}: {mod} -> {cap} ({r['status']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
