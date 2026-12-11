#!/usr/bin/env python3
"""Post the prepared capability-graph updates to an Applied Commons orchestrator.

    python3 import_graph.py http://<orchestrator>:<port> sanitation.json energy.json water.json
    python3 import_graph.py --dry-run http://... water.json     # resolve and print, post nothing

Before posting, each update is resolved against the running orchestrator:
- "@cap:<name>" capability references (to capabilities already on the
  safe-water map) become that capability's code, matched by name, any case;
- each implementation's "project" (a catalogue project name) becomes its
  project_id from GET /catalogue, and the helper field is removed.
Anything that cannot be resolved is reported and left out of the update
rather than guessed. Everything arrives as candidates for the maintainer.
Standard library only."""
import json, sys, urllib.request

def get(base, path):
    with urllib.request.urlopen(base.rstrip("/") + path, timeout=60) as r:
        return json.load(r)

def post(base, path, body):
    req = urllib.request.Request(base.rstrip("/") + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def main(argv):
    dry = "--dry-run" in argv
    argv = [a for a in argv if a != "--dry-run"]
    base, files = argv[0], argv[1:]
    caps = {c["name"].strip().lower(): c["code"] for c in get(base, "/graph/capabilities")}
    cat = get(base, "/catalogue")
    cat = cat["projects"] if isinstance(cat, dict) else cat  # AC returns {"projects": [...]}
    projects = {p["name"].strip().lower(): p["id"] for p in cat}
    for f in files:
        u = json.load(open(f))["update"]
        problems = []
        def cap(ref, where):
            if not str(ref).startswith("@cap:"):
                return ref
            code = caps.get(ref[5:].strip().lower())
            if code is None:
                problems.append(f"{where}: no capability named {ref[5:]!r}")
            return code
        deps = []
        for d in u["dependencies"]:
            d["capability"] = cap(d["capability"], f"dependency {d['capability']}")
            d["requires"] = cap(d["requires"], f"dependency {d['capability']}")
            if d["capability"] and d["requires"]:
                deps.append(d)
        u["dependencies"] = deps
        impls = []
        for i in u["implementations"]:
            i["capability"] = cap(i["capability"], f"implementation {i['code']}")
            name = i.pop("project", None)
            if name:
                pid = projects.get(name.strip().lower())
                if pid is None:
                    problems.append(f"implementation {i['code']}: no catalogue project named {name!r} (kept without project_id)")
                else:
                    i["project_id"] = pid
            if i["capability"]:
                impls.append(i)
        kept = {i["code"] for i in impls}
        u["implementations"] = impls
        u["assessments"] = [a for a in u["assessments"] if a["subject_type"] != "implementation" or a["subject"] in kept]
        print(f"== {f}: {len(impls)} implementations, {len(deps)} dependencies")
        for p in problems:
            print("   unresolved:", p)
        if dry:
            continue
        result = post(base, "/graph/updates", u)
        print("   update", result.get("update_id"), result.get("counts"))
        for s in result.get("skipped", []):
            print("   skipped by orchestrator:", s)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1:])
