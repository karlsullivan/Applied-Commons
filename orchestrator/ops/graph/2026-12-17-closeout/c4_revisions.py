"""Register every live pack revision whose manifest changed in closeout phase 3: the
review records (WB, PB and CH revision B) and the releases of AC-BP-WB B and AC-BP-PB B
(maintainer decision 2026-12-18). The status comes from the manifest itself. A
released pack's design record is approved, naming its review.

    c4_revisions.py API OUT/ REPO [--apply]
    c4_revisions.py --rollback OUT/ API"""
import glob
import hashlib
import importlib.util
import json
import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cc = _load("cc", "2026-12-14-capability-approval/capcorrect.py")
call = cc.call
PROPOSER = "Claude Code (claude-opus-5-5), closeout phase 4, 2026-12-18"
BY = "maintainer (release decision 2026-12-18; applied by Claude Code)"


def manifests(repo):
    for path in sorted(glob.glob(os.path.join(repo, "packs", "AC-BP-*", "*", "manifest.json"))):
        raw = open(path, "rb").read()
        rel = os.path.relpath(path, repo).replace(os.sep, "/")
        _, pack, rev, _ = rel.split("/")
        yield pack, rev, rel, hashlib.sha256(raw).hexdigest(), json.loads(raw)["status"]


def plan(api, repo):
    g = call(api, "GET", "/graph/export?candidates=true")
    known = {(r["pack"], r["revision"]): r for r in g["design_revisions"]}
    rows, approve = [], []
    for pack, rev, rel, sha, st in manifests(repo):
        k = known.get((pack, rev))
        if not k or k["status"] in ("superseded", "withdrawn"):
            continue
        status = "released" if st.get("release") == "released" else "draft"
        if (k["manifest_sha256"], k["status"]) == (sha, status):
            continue
        if status == "released":
            r = st["released"]
            note = (f"Released {r['date']} by the {r['by']}; {r['review']}. Limitations: "
                    + "; ".join(st["limitations"]) + ".")
            approve.append((k["design"], r["review"]))
        else:
            note = (k.get("note") or "") + " Manifest regenerated 2026-12-18 with its pack review record."
        rows.append({"design": k["design"], "pack": pack, "revision": rev, "manifest_path": rel,
                     "manifest_sha256": sha, "status": status, "note": note.strip()})
    return g, rows, approve


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out, repo = argv[1].rstrip("/"), argv[2], argv[3]
    os.makedirs(out, exist_ok=True)
    g, rows, approve = plan(api, repo)
    for r in rows:
        print(f"{r['pack']} {r['revision']} -> {r['status']} {r['manifest_sha256'][:12]}")
    print("approve designs", approve)
    if "--apply" not in argv or not rows:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    u = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": "pack revisions: review records registered; AC-BP-WB B and AC-BP-PB B released "
                   "(maintainer decision 2026-12-18)", "revisions": rows})
    print("update", u["update_id"], u["counts"], "| skipped", u["skipped"])
    impls = {i["code"]: i for i in g["implementations"]}
    done = {"update": u["update_id"], "approved": [], "refused": []}
    for code, review in approve:
        i = impls[code]
        if i["status"] == "approved":
            continue
        try:
            call(api, "POST", f"/graph/implementations/{i['id']}/decision", {
                "decision": "approved", "decided_by": BY, "independent_check": review,
                "note": "Engineering design released by the maintainer 2026-12-18; the release is "
                        "not physical validation: no build has been tested yet."})
            done["approved"].append(code)
        except urllib.error.HTTPError as e:
            done["refused"].append((code, e.code, e.read().decode()[:300]))
    json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("approved", done["approved"], "| refused", done["refused"])
    return 3 if u["skipped"] else 0


def rollback(out, api):
    pre = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    ids = {i["code"]: i["id"] for i in pre["implementations"]}
    for code in done["approved"]:
        call(api, "POST", f"/graph/implementations/{ids[code]}/decision",
             {"decision": "candidate", "decided_by": BY + " (rollback)",
              "note": "Rollback of c4_revisions.py."})
    keys = ("design", "pack", "revision", "manifest_path", "manifest_sha256", "status", "note")
    was = {(r["pack"], r["revision"]): r for r in pre["design_revisions"]}
    # A released revision's sha is fixed: make it a draft first, then restore the old sha.
    unrelease = [dict({k: r[k] for k in keys}, status="draft")
                 for r in call(api, "GET", "/graph/export?candidates=true")["design_revisions"]
                 if r["status"] == "released" and was.get((r["pack"], r["revision"]), {}).get("status") != "released"]
    if unrelease:
        u = call(api, "POST", "/graph/updates", {
            "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
            "summary": "rollback: releases 2026-12-18 withdrawn to draft", "revisions": unrelease})
        print("rollback update", u["update_id"], u["counts"], "| skipped", u["skipped"])
    rows = [{k: r[k] for k in keys} for r in pre["design_revisions"]
            if r["status"] not in ("superseded", "withdrawn")]
    u = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)",
        "summary": "rollback: pack revisions 2026-12-18", "revisions": rows})
    print("rollback update", u["update_id"], u["counts"], "| skipped", u["skipped"])
    return 3 if u["skipped"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
