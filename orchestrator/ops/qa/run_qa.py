#!/usr/bin/env python3
"""Run the map QA (mapqa.py) and write its outputs.

  run_qa.py --api http://127.0.0.1:8100 --out DIR      read the live AC API
  run_qa.py --export E.json [--tasks T.json] --out DIR  read saved files

DIR gets inventory.json (D1), findings.json (D3, the non-conformance list),
consolidation.json (D6), research.json (D7, the map research tasks), the
inputs as read (export.json, tasks.json) and summary.txt. dispositions.json, if given, adds root cause, status and
residual risk to findings by id; a disposition never removes a finding.
--site URL checks the published site against the records (the map index
on the needs page, each map's JSON and page). --baseline DIR (an earlier DIR) adds ncr.json:
every finding of that run and this one, closed where this run no longer
reports it. Exit status 1 when any error-class finding is open.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mapqa  # noqa: E402

#: SHA-256 of the lower-case place names that stay private (the names are not
#: written here): nothing that contains one is written out.
FORBIDDEN_SHA256 = frozenset({
    "74358ef1a5dbe17bf2974a9442afc9b4f1b65ab3d187249e7d58ef19117eb3fa",
    "f819ca73a64d33cd290b6b2033948f562c672f80cfb3fade231ecf0c5bd343d1",
    "36d2c3997d6b67084312734d8b84f1db57ed93904bf565eda54318951029a0da",
    "9307bc48547715ba4e61d24cfcce0f39f39db1f3149317a08712b4b068837eb0",
    "9edd0f65bb3db1fbf03443452ce793dbe7567aedc74397a63b834c4169690d66",
    "e63813b5bbb333172cb5f3024bd8d1005f8687be6142630ad2246deb21a1ce40",
    "67b559462968f630b0fdf50ebb0938315163e9a45551989cc93b226451ae1bc2",
})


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


def page(site: str, path: str) -> str | None:
    """A published page's text, or None where the site does not serve it."""
    try:
        with urllib.request.urlopen(site.rstrip("/") + "/" + path, timeout=60) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def add(res: dict, extra: list) -> None:
    res["findings"] += [mapqa.asdict(f) for f in extra]
    for f in extra:
        res["summary"][{"error": "errors", "warning": "warnings", "gap": "gaps"}[f.severity]] += 1
        k = f"{f.check}/{f.severity}"
        res["summary"]["by_check"][k] = res["summary"]["by_check"].get(k, 0) + 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--api")
    p.add_argument("--export")
    p.add_argument("--tasks")
    p.add_argument("--published", help="JSON of counts the site shows")
    p.add_argument("--site", help="the published site's address, to check it against the records")
    p.add_argument("--baseline", help="an earlier --out directory: write ncr.json against it")
    p.add_argument("--dispositions")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if a.api:
        export = get(a.api, "/graph/export?candidates=true")
        tasks = get(a.api, "/library/tasks?limit=5000")
        closed = [t for st in ("done", "dismissed")
                  for t in get(a.api, f"/library/tasks?status={st}&limit=5000")]
    else:
        export = json.load(open(a.export))
        tasks = json.load(open(a.tasks)) if a.tasks else []
        closed = []
    if isinstance(tasks, dict):
        tasks = tasks.get("tasks", [])
    res = mapqa.run(export, tasks, closed)
    if a.published:
        add(res, mapqa.check_published(res["inventory"], json.load(open(a.published))))
    if a.site:
        g = mapqa.Graph.from_export(export)
        paths = ["needs.html"] + [f"capabilities-{m['code']}.{x}" for m in g.maps for x in ("json", "html")]
        add(res, mapqa.check_site(g, {x: page(a.site, x) for x in paths}))
    disp = json.load(open(a.dispositions)) if a.dispositions else {}
    for f in res["findings"]:
        d = disp.get(f["id"]) or {}
        f["root_cause"] = d.get("root_cause", "")
        f["verification"] = d.get("verification", f"re-run run_qa.py: {f['check']} no longer reported")
        f["status"] = d.get("status", "open")
        f["residual_risk"] = d.get("residual_risk", "")
    os.makedirs(a.out, exist_ok=True)
    research = mapqa.research_register(mapqa.Graph.from_export(export), tasks)
    outputs = (("export.json", export), ("tasks.json", tasks), ("inventory.json", res["inventory"]),
               ("findings.json", res["findings"]), ("consolidation.json", res["consolidation"]),
               ("research.json", research))
    texts = {n: json.dumps(d, indent=1, ensure_ascii=False, sort_keys=n != "findings.json") for n, d in outputs}
    inv, s = res["inventory"], res["summary"]
    import hashlib
    digest = {n: hashlib.sha256(texts[n].encode()).hexdigest() for n in ("export.json", "tasks.json")}
    ncr = None
    if a.baseline:
        ncr = mapqa.close_out(json.load(open(os.path.join(a.baseline, "findings.json"))), res["findings"],
                              f"not reported by run_qa.py at graph revision {inv['graph_revision']} "
                              f"(export.json sha256 {digest['export.json'][:16]})")
        texts["ncr.json"] = json.dumps(ncr, indent=1, ensure_ascii=False)
    leaks = {n: place_names(t) for n, t in texts.items() if place_names(t)}
    if leaks:
        print(f"refusing to write: private place names in {leaks}", file=sys.stderr)
        return 2
    for name, text in texts.items():
        with open(os.path.join(a.out, name), "w") as fh:
            fh.write(text)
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
             f"research register: {len(research)} map tasks, held {sum(1 for r in research if r['held'])}, "
             f"cited by no map value or unknown {sum(1 for r in research if not r['resolves'])}",
             f"findings: errors {s['errors']}, warnings {s['warnings']}, gaps {s['gaps']}"]
    lines += [f"  {k}: {v}" for k, v in s["by_check"].items()]
    if ncr is not None:
        closed = sum(1 for f in ncr if f["status"] == "closed")
        lines.append(f"non-conformances since the baseline: {len(ncr)}, closed {closed}, "
                     f"open {len(ncr) - closed}")
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    open_errors = [f for f in res["findings"] if f["severity"] == "error" and f["status"] == "open"]
    return 1 if open_errors else 0


if __name__ == "__main__":
    sys.exit(main())
