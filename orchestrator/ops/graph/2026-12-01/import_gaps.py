#!/usr/bin/env python3
"""Send the catalogue gaps in gaps.json to an Applied Commons orchestrator.

    python3 import_gaps.py --dry-run http://<orchestrator>:<port>         # resolve and print only
    python3 import_gaps.py http://<orchestrator>:<port>                   # suggestions only
    python3 import_gaps.py --discover http://<orchestrator>:<port>        # also queue focused discoveries
    python3 import_gaps.py --only high http://...                         # just the high-ranked rows
    python3 import_gaps.py --priority http://...                          # suggestions as priorities

Category names are resolved to ids from GET /categories. Suggestions go to
POST /projects/suggest (as candidates; priority only with --priority).
Focused discoveries go to POST /categories/{id}/discover with pick=false,
and are opt-in because each is claimed ahead of the queue.
Standard library only."""
import json, sys, urllib.request

def call(base, path, body=None):
    req = urllib.request.Request(base.rstrip("/") + path, method="POST" if body is not None else "GET",
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def main(argv):
    flags = {a for a in argv if a.startswith("--")}
    args = [a for a in argv if not a.startswith("--")]
    only = None
    if "--only" in flags:
        only = argv[argv.index("--only") + 1]
        args.remove(only)
    base = args[0]
    gaps = json.load(open("gaps.json"))
    cats = {c["name"].lower(): c["id"] for c in call(base, "/categories")}
    keep = lambda g: only is None or g["rank"] == only
    for s in filter(keep, gaps["suggest"]):
        cid = cats.get(s["category"].lower())
        if cid is None:
            print("  skip (no category):", s["category"], s["name"]); continue
        body = {k: s[k] for k in ("name", "summary", "source_uris", "note")}
        body.update(category_id=cid, priority="--priority" in flags)
        print(f"suggest [{s['rank']}] {s['name']} -> category {cid}")
        if "--dry-run" not in flags:
            print("   ", call(base, "/projects/suggest", body))
    if "--discover" in flags or "--dry-run" in flags:
        for d in filter(keep, gaps["discover"]):
            cid = cats.get(d["category"].lower())
            if cid is None:
                print("  skip (no category):", d["category"]); continue
            print(f"discover [{d['rank']}] {d['category']} ({cid}): {d['focus'][:80]}...")
            if "--dry-run" not in flags and "--discover" in flags:
                print("   ", call(base, f"/categories/{cid}/discover",
                                  {"focus": d["focus"], "note": d["note"], "pick": d["pick"]}))

if __name__ == "__main__":
    main(sys.argv[1:])
