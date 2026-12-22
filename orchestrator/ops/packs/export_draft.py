#!/usr/bin/env python3
"""Write accepted pack-draft jobs into a draft revision folder and check it.

    python3 -I export_draft.py --packs DIR --pack AC-BP-HP --revision A \\
        --title "Afridev hand pump" --design afridev-hand-pump --jobs 2401 2405 ... \\
        [--missing KEY=REASON ...] [--not-applicable KEY=RATIONALE ...] [--api URL]
    python3 -I export_draft.py --register --packs DIR --pack AC-BP-HP --revision A \\
        --design afridev-hand-pump --by "maintainer (...)" [--api URL]

DIR is the repository's packs/ folder: a draft is published like any other
revision, so collaborators can take it further before it is released. Each
job's files go to DIR/<pack>/<revision>/ in the order given, so a redraft
listed later replaces its stage's files. The script then writes what no stage
drafts: manifest.json (each deliverable a path, not applicable, or missing
with its reason in status.blockers; the cost and calculation summary the site
shows), LICENSE.md, CHANGELOG.md and evidence/README.md, and runs the pack
checks on this revision. engineering/review.md belongs to the reviewer and is
left as it is. It runs none of the drafted code. --register records the
revision's manifest against its design (a graph update), once the revision
is in the production checkout.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draft_job import STAGES, call, get  # noqa: E402

SCHEMA = "ac-pack-manifest/0.2"
DELIVERABLES = {
    "assembly_views": None, "bom": "materials/bom.csv", "cad": None,
    "calculations": ["engineering/calculations/calc.py", "engineering/calculations/results.md",
                     "engineering/calculations/results.json"],
    "changelog": "CHANGELOG.md",
    "commissioning": ["commissioning/acceptance-tests.md", "commissioning/test-record.csv"],
    "competencies": "construction/instructions.md",
    "costs": ["materials/bom.csv", "materials/prices.csv"], "cut_list": "materials/cut-list.csv",
    "design_basis": "design-basis.md", "drawings": None,
    "economics": "economics/productive-economics.md", "instructions": "construction/instructions.md",
    "licence": "LICENSE.md", "maintenance": "operation/maintenance.md", "nameplate": None,
    "offline": None, "okh": None, "operation": "operation/operating-guide.md", "printable_pdf": None,
    "procurement": "materials/procurement.md", "quality_control": "construction/instructions.md",
    "review": "engineering/review.md", "risk_assessment": "engineering/risk-assessment.md",
    "schematics": None, "stock_plan": "materials/stock-plan.csv", "tooling": "materials/tools.csv",
    "validation": ["commissioning/test-record.csv", "evidence/README.md"],
}
REASONS = {
    "assembly_views": "no assembly views or drawings yet: AC workers do not draw",
    "cad": "no CAD model yet: AC workers do not draw",
    "drawings": "no assembly views or drawings yet: AC workers do not draw",
    "nameplate": "no assembly views or drawings yet: AC workers do not draw",
    "offline": "pack.html, pack.pdf and okh.yml are made at release",
    "printable_pdf": "pack.html, pack.pdf and okh.yml are made at release",
    "okh": "pack.html, pack.pdf and okh.yml are made at release",
    "schematics": "schematics: applicability not yet decided",
}
STAGE_OF: dict = {}
for _s, _paths in STAGES.items():
    for _p in _paths:
        STAGE_OF.setdefault(_p, _s)  # the stage that first writes it
LICENCES = {"documentation": "CC-BY-SA-4.0", "hardware": "CERN-OHL-S-2.0", "software": "GPL-3.0-or-later"}
# Until the release gate: the site reads these to place the revision on its ladder.
STANDING = ["no independent review recorded (engineering/review.md)",
            "no physical test evidence (evidence/README.md)"]


def pairs(values) -> dict:
    out = {}
    for v in values:
        k, _, text = v.partition("=")
        if k not in DELIVERABLES or not text:
            sys.exit(f"{v!r}: give KEY=TEXT with KEY one of the deliverables")
        out[k] = text
    return out


def write(folder: str, path: str, text: str) -> None:
    f = os.path.join(folder, path)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def sha256(folder: str, path: str) -> str:
    with open(os.path.join(folder, path), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def deliverables(folder: str, missing: dict, not_applicable: dict) -> tuple[dict, list]:
    out, blockers = {}, []
    for key, paths in DELIVERABLES.items():
        if key in not_applicable:
            out[key] = {"applicable": False, "rationale": not_applicable[key]}
            continue
        absent = [p for p in ([paths] if isinstance(paths, str) else paths or [])
                  if not os.path.exists(os.path.join(folder, p))]
        if paths and not absent:
            out[key] = paths
            continue
        reason = missing.get(key) or REASONS.get(key) or "; ".join(
            [f"the {s} stage is not accepted yet" for s in dict.fromkeys(STAGE_OF[p] for p in absent if p in STAGE_OF)]
            + [f"{p} is not written yet" for p in absent if p not in STAGE_OF])
        out[key] = {"missing": reason}
        blockers.append(reason)
    return out, sorted(set(blockers))


def calculations(folder: str) -> dict:
    f = os.path.join(folder, "engineering/calculations/results.json")
    if not os.path.exists(f):
        return {}
    with open(f, encoding="utf-8") as fh:
        checks = json.load(fh).get("checks") or []
    return {"checks_pass": all(bool(c.get("pass")) for c in checks)} if checks else {}


def cost(folder: str) -> tuple[dict, list]:
    f = os.path.join(folder, "materials/bom.csv")
    if not os.path.exists(f):
        return {}, []
    with open(f, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or "line_total_eur" not in rows[0]:
        return {}, []
    known, unknown = 0.0, []
    for r in rows:
        try:
            known += float(r["line_total_eur"])
        except (TypeError, ValueError):
            unknown.append(r.get("item") or r.get("line") or "?")
    dates = sorted(r["price_date"] for r in rows if (r.get("price_date") or "").strip())
    out = {"complete": not unknown, "currency": "EUR", "known_total_eur": round(known, 2),
           "unknown_items": unknown}
    # A price for something other than the part specified is said apart (prices.csv 'match').
    prices = os.path.join(folder, "materials/prices.csv")
    if os.path.exists(prices):
        with open(prices, encoding="utf-8") as fh:
            match = {(r.get("item") or "").strip(): (r.get("match") or "").strip().lower()
                     for r in csv.DictReader(fh)}
        for word in ("substitute", "unconfirmed"):
            items = [i for i, m in match.items() if m == word and i not in unknown]
            if items:
                out[f"{word}_items"] = items
    if dates:
        out.update(price_from=dates[0], price_date=dates[-1])
    return out, ([f"prices unknown for: {', '.join(unknown)}"] if unknown else [])


def register(args) -> int:
    rel = f"packs/{args.pack}/{args.revision}/manifest.json"
    with open(os.path.join(args.packs, args.pack, args.revision, "manifest.json"), "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    status, body = call(args.api, "/graph/updates", {
        "origin": "maintainer", "proposed_by": args.by,
        "summary": f"pack {args.pack} revision {args.revision}: draft registered against {args.design}",
        "revisions": [{"design": args.design, "pack": args.pack, "revision": args.revision,
                       "manifest_path": rel, "manifest_sha256": sha, "status": "draft",
                       "note": "drafted by AC build-pack jobs stage by stage; not independently "
                               "reviewed, not released"}]})
    print(status, json.dumps({k: body.get(k) for k in ("update_id", "counts", "skipped", "detail")}))
    return 0 if status == 200 and not body.get("skipped") else 1


def check(packs_dir: str, unit: str, folder: str, man: dict) -> list:
    sys.path.insert(0, packs_dir)
    import check_packs as cp
    r = cp.Report()
    for fn, extra in ((cp.check_revision, ()), (cp.check_citations, (packs_dir,)),
                      (cp.check_contract, ()), (cp.check_test_record, ())):
        args = (unit, folder, man) + extra + (r,)
        try:
            fn(*args)
        except (OSError, KeyError, ValueError, AttributeError) as e:
            r.add(unit, fn.__name__, False, f"{type(e).__name__}: {e}")
    return r.results


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--packs", "--pack", "--revision", "--design"):
        ap.add_argument(a, required=True)
    ap.add_argument("--title")
    ap.add_argument("--jobs", type=int, nargs="+")
    ap.add_argument("--missing", action="append", default=[])
    ap.add_argument("--not-applicable", action="append", default=[])
    ap.add_argument("--register", action="store_true")
    ap.add_argument("--by", default="maintainer (export_draft.py)")
    ap.add_argument("--api", default="http://127.0.0.1:8100")
    args = ap.parse_args()
    if args.register:
        return register(args)
    if not (args.title and args.jobs):
        ap.error("an export needs --title and --jobs")
    packs_dir = os.path.abspath(args.packs)
    folder = os.path.join(packs_dir, args.pack, args.revision)
    unit = f"{args.pack}/{args.revision}"
    own = f"{args.pack} revision {args.revision}"
    drafted, gaps = [], []
    for jid in args.jobs:
        j = get(args.api, f"/jobs/{jid}")
        inp, out = (j or {}).get("input") or {}, (j or {}).get("output") or {}
        if (j is None or j["status"] != "completed" or inp.get("format") != "ac-pack-draft/1"
                or inp.get("pack_id") != args.pack or inp.get("revision") != args.revision):
            sys.exit(f"job {jid} is not a completed draft of {unit}")
        for path, text in out["files"].items():
            write(folder, path, text)
        drafted.append({"job": jid, "stage": inp["stage"], "worker": j["worker"],
                        "completed_at": j["completed_at"], "files": sorted(out["files"])})
        gaps += [f"{inp['stage']} (job {jid}): {g}" for g in out.get("gaps") or []]
        print(f"job {jid} {inp['stage']}: {len(out['files'])} files; gaps {len(out.get('gaps') or [])}")
    today = datetime.date.today().isoformat()
    jobs_text = ", ".join(f"{d['job']} ({d['stage']})" for d in drafted)
    write(folder, "LICENSE.md", (
        "# Licences\n\nThis pack revision follows the Applied Commons licensing policy (repository "
        "root: `Licence-Hardware.md`, `Licence-Docs.md`, `Licence.md`).\n\n| Files | Licence |\n|---|---|\n"
        "| Design files: `design/`, `materials/` | CERN-OHL-S-2.0 |\n"
        "| Documents: all `.md` files | CC-BY-SA-4.0 |\n"
        "| Software: `engineering/calculations/calc.py` | GPL-3.0-or-later |\n\n"
        "Upstream designs and third-party material keep their own licences: see `ATTRIBUTION.md`.\n"))
    write(folder, "CHANGELOG.md", (
        f"# Change log\n\n## Revision {args.revision} (draft {today})\n\n"
        f"- Drafted by AC build-pack jobs {jobs_text}, stage by stage, from the released packs' "
        "format; each stage reviewed by Claude Code against the template and the pack checks "
        "(engineering/review.md). Not built, not independently reviewed, not released.\n"))
    if not os.path.exists(os.path.join(folder, "evidence/README.md")):
        write(folder, "evidence/README.md", (
            f"# Evidence: {own}\n\nNo physical test evidence yet. Photographs, measurements and "
            "signed test records from builds go here, named by test id (commissioning/test-record.csv).\n"))
    params = os.path.join(folder, "design/parameters.json")
    d, blockers = deliverables(folder, pairs(args.missing), pairs(args.not_applicable))
    priced, unpriced = cost(folder)
    graph = {x["code"]: x for x in get(args.api, "/graph/export?candidates=true")["implementations"]}
    design = graph.get(args.design) or {}
    if design.get("kind") != "design":
        sys.exit(f"{args.design} is not a design in the graph")
    man = {
        "schema": SCHEMA, "id": args.pack, "revision": args.revision, "title": args.title,
        "parameters_sha256_12": sha256(folder, "design/parameters.json")[:12] if os.path.exists(params) else None,
        "graph": {"design": args.design,
                  "capabilities": [c for c in [design.get("primary_capability")] if c]},
        "licences": LICENCES,
        "calculations": calculations(folder),
        **({"cost": priced} if priced else {}),
        "status": {"release": "draft", "build_ready": False, "blockers": STANDING + blockers + unpriced,
                   "limitations": ["a draft: not built, not independently reviewed, not released"] + gaps,
                   "package_maturity": {"claimed_by_author": None, "granted": None,
                                        "note": "the author may not grant maturity; the release gate "
                                                "and an independent review do"}},
        "drafted_by": drafted,
        "deliverables": d,
    }
    files = []
    for root, _, names in os.walk(folder):
        for n in sorted(names):
            rel = os.path.relpath(os.path.join(root, n), folder).replace(os.sep, "/")
            if rel != "manifest.json":
                files.append({"path": rel, "sha256": sha256(folder, rel),
                              "bytes": os.path.getsize(os.path.join(folder, rel))})
    man["files"] = sorted(files, key=lambda f: f["path"])
    write(folder, "manifest.json", json.dumps(man, indent=2) + "\n")
    print(f"{folder}: {len(files)} files; blockers {len(blockers)}")
    results = check(packs_dir, unit, folder, man)
    for x in results:
        print("%-4s %-26s %s" % ("ok" if x["pass"] else "FAIL", x["check"], x["detail"][:600]))
    return 0 if all(x["pass"] for x in results) else 1


if __name__ == "__main__":
    sys.exit(main())
