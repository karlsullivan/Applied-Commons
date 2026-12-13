#!/usr/bin/env python3
"""Run the map QA (mapqa.py) and write its outputs.

  run_qa.py --api http://127.0.0.1:8100 --out DIR      read the live AC API
  run_qa.py --export E.json [--tasks T.json] --out DIR  read saved files

DIR gets inventory.json (D1), findings.json (D3, the non-conformance list),
consolidation.json (D6), the inputs as read (export.json, tasks.json) and
summary.txt. dispositions.json, if given, adds root cause, status and
residual risk to findings by id; a disposition never removes a finding.
Exit status 1 when any error-class finding is open.
"""
import argparse
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "graph", "2026-12-13"))
import mapqa  # noqa: E402
from maps_common import FORBIDDEN_SHA256  # noqa: E402


def place_names(text: str) -> int:
    """How many words or word pairs match a place name that stays private."""
    import hashlib
    import re
    words = re.findall(r"[^\W\d_]+", text.lower())
    grams = words + [f"{a} {b}" for a, b in zip(words, words[1:])]
    return sum(1 for w in grams if hashlib.sha256(w.encode()).hexdigest() in FORBIDDEN_SHA256)


def get(api: str, path: str):
    with urllib.request.urlopen(api.rstrip("/") + path, timeout=120) as r:
        return json.load(r)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--api")
    p.add_argument("--export")
    p.add_argument("--tasks")
    p.add_argument("--published", help="JSON of counts the site shows")
    p.add_argument("--dispositions")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if a.api:
        export = get(a.api, "/graph/export?candidates=true")
        tasks = get(a.api, "/library/tasks?limit=5000")
    else:
        export = json.load(open(a.export))
        tasks = json.load(open(a.tasks)) if a.tasks else []
    if isinstance(tasks, dict):
        tasks = tasks.get("tasks", [])
    res = mapqa.run(export, tasks)
    if a.published:
        extra = mapqa.check_published(res["inventory"], json.load(open(a.published)))
        res["findings"] += [mapqa.asdict(f) for f in extra]
        res["summary"]["errors"] += sum(1 for f in extra if f.severity == "error")
        for f in extra:
            k = f"{f.check}/{f.severity}"
            res["summary"]["by_check"][k] = res["summary"]["by_check"].get(k, 0) + 1
    disp = json.load(open(a.dispositions)) if a.dispositions else {}
    for f in res["findings"]:
        d = disp.get(f["id"]) or {}
        f["root_cause"] = d.get("root_cause", "")
        f["verification"] = d.get("verification", f"re-run run_qa.py: {f['check']} no longer reported")
        f["status"] = d.get("status", "open")
        f["residual_risk"] = d.get("residual_risk", "")
    os.makedirs(a.out, exist_ok=True)
    outputs = (("export.json", export), ("tasks.json", tasks), ("inventory.json", res["inventory"]),
               ("findings.json", res["findings"]), ("consolidation.json", res["consolidation"]))
    texts = {n: json.dumps(d, indent=1, ensure_ascii=False, sort_keys=n != "findings.json") for n, d in outputs}
    leaks = {n: place_names(t) for n, t in texts.items() if place_names(t)}
    if leaks:
        print(f"refusing to write: private place names in {leaks}", file=sys.stderr)
        return 2
    for name, text in texts.items():
        with open(os.path.join(a.out, name), "w") as fh:
            fh.write(text)
    inv, s = res["inventory"], res["summary"]
    import hashlib
    digest = {n: hashlib.sha256(texts[n].encode()).hexdigest() for n in ("export.json", "tasks.json")}
    lines = [f"graph revision {inv['graph_revision']}",
             f"inputs: export.json sha256 {digest['export.json']}, tasks.json sha256 {digest['tasks.json']}",
             f"needs {inv['needs']} (without map: {', '.join(inv['needs_without_map']) or 'none'})",
             f"maps {inv['maps']} {inv['maps_by_status']}",
             f"map entries {inv['map_entries']}, unique capabilities in maps {inv['unique_capabilities_in_maps']}, "
             f"capabilities {inv['capabilities']} {inv['capabilities_by_status']}, in no map "
             f"{len(inv['capabilities_in_no_map'])}, in several maps {len(inv['capabilities_in_several_maps'])}",
             f"routes {inv['routes']} (to an implementation: {inv['routes_with_implementation']}), "
             f"implementations {inv['implementations']}, dependencies {inv['dependencies']}",
             f"engineering packs referenced {len(inv['packs_referenced'])} {inv['packs_referenced']}, "
             f"pack ideas {len(inv['pack_ideas'])}, research tasks {inv['research_tasks']} "
             f"(map tasks {inv['map_research_tasks']})",
             f"findings: errors {s['errors']}, warnings {s['warnings']}, gaps {s['gaps']}"]
    lines += [f"  {k}: {v}" for k, v in s["by_check"].items()]
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    open_errors = [f for f in res["findings"] if f["severity"] == "error" and f["status"] == "open"]
    return 1 if open_errors else 0


if __name__ == "__main__":
    sys.exit(main())
