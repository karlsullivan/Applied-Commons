#!/usr/bin/env python3
"""Design records for three Applied Commons workshop packs that AC workers
draft (maintainer directive 2026-12-22: prove the drafting workflow on three
straightforward workshop designs first): a Moxon vise, a shaving horse and a
wall-hung tool cabinet. Applied Commons designs, so no catalogue project;
candidates until a pack revision is released. Published plans for these
exist, but their licences are unknown or restrictive, so nothing is copied.

    python3 -I designs.py API OUT [--apply]
    python3 -I designs.py --rollback OUT API      (rejects the records it made)
"""
import json
import os
import sys
import urllib.request

PROPOSER = "maintainer (directive 2026-12-22; applied by Claude Code)"
WHY = ("Three Applied Commons workshop designs for AC workers to draft as engineering packs, stage by "
       "stage, to prove the drafting workflow (maintainer directive 2026-12-22, item 10)")
DESIGNS = {
    "ac-bp-mv": ("ws-work-holding", "ws-timber-workbenches", "Moxon vise, twin-screw, clamped to a bench top",
                 "A twin-screw vise clamped to the front edge of a bench that holds boards upright at a raised "
                 "working height for sawing joints and planing end grain.", "AC-BP-MV"),
    "ac-bp-hs": ("ws-woodworking", "ws-green-woodworking", "Shaving horse with a foot-operated pivoting clamp",
                 "A sit-astride bench whose foot-operated pivoting head clamps green wood while it is shaped "
                 "with a drawknife or spokeshave.", "AC-BP-HS"),
    "ac-bp-tc": ("mat-collection-storage", "ws-modular-storage", "Wall-hung tool cabinet on a French cleat",
                 "A lockable timber cabinet hung on a French cleat that keeps hand tools in view and in reach "
                 "and their edges protected.", "AC-BP-TC"),
}


def headers():
    with open(os.environ.get("AC_MAINTAINER_TOKEN_FILE", "/etc/ac-maintainer/token")) as f:
        return {"Content-Type": "application/json", "X-AC-Maintainer": f.read().strip()}


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, data=None if body is None else json.dumps(body).encode(),
                                 headers=headers(), method=method)
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.load(resp)


def update():
    return {"origin": "maintainer", "proposed_by": PROPOSER, "summary": WHY,
            "implementations": [
                {"code": code, "capability": cap, "name": name,
                 "description": f"{what} Engineering pack {pack}; its revisions are in the AC repository at "
                                f"packs/{pack}/.",
                 "pathway": "fabricate", "kind": "design", "technology": tech,
                 "licence_class": "share-alike", "safety_critical": False,
                 "role": "candidate_implementation"}
                for code, (cap, tech, name, what, pack) in DESIGNS.items()]}


def main(argv):
    if argv[1] == "--rollback":
        out, api = argv[2], argv[3].rstrip("/")
        made = json.load(open(os.path.join(out, "made.json")))
        for code, iid in made.items():
            call(api, "POST", f"/graph/implementations/{iid}/decision",
                 {"decision": "rejected", "decided_by": PROPOSER + " (rollback)",
                  "note": "Rollback of designs.py (2026-12-22)."})
            print("rejected", code)
        return 0
    api, out = argv[1].rstrip("/"), argv[2]
    known = {x["code"]: x for x in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    for code, (cap, tech, *_rest) in DESIGNS.items():
        state = "EXISTS" if code in known else "new"
        print(code, state, "| technology", tech, known.get(tech, {}).get("status"))
    if "--apply" not in argv:
        return 0
    os.makedirs(out, exist_ok=True)
    u = call(api, "POST", "/graph/updates", update())
    print("update", u["update_id"], u["counts"], "| skipped", u["skipped"])
    after = {x["code"]: x for x in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    made = {c: after[c]["id"] for c in DESIGNS if c in after and c not in known}
    json.dump(made, open(os.path.join(out, "made.json"), "w"), indent=1)
    print("made", made)
    return 3 if u["skipped"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
