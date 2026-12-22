#!/usr/bin/env python3
"""Write accepted pack-draft jobs into a draft revision folder and check it.

    python3 -I export_draft.py --packs DIR --project 72 --pack AC-BP-HP --revision A \\
        --title "Afridev hand pump" --jobs 2401 2405 ... \\
        [--missing KEY=REASON ...] [--not-applicable KEY=RATIONALE ...] [--api URL]

DIR is a packs folder (a copy of the repository's packs/). Each job's files go
to DIR/<pack>/<revision>/ in the order given, so a redraft listed later
replaces its stage's files. The script then writes what no stage drafts:
manifest.json (each deliverable a path, not applicable, or missing with its
reason in status.blockers), LICENSE.md, CHANGELOG.md and evidence/README.md,
and runs the pack checks on this revision. engineering/review.md belongs to
the reviewer and is left as it is. It runs none of the drafted code.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draft_job import STAGES, get  # noqa: E402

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
STAGE_OF = {p: s for s, paths in STAGES.items() for p in paths}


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
    for a in ("--packs", "--pack", "--revision", "--title"):
        ap.add_argument(a, required=True)
    ap.add_argument("--project", type=int, required=True)
    ap.add_argument("--jobs", type=int, nargs="+", required=True)
    ap.add_argument("--missing", action="append", default=[])
    ap.add_argument("--not-applicable", action="append", default=[])
    ap.add_argument("--api", default="http://127.0.0.1:8100")
    args = ap.parse_args()
    packs_dir = os.path.abspath(args.packs)
    folder = os.path.join(packs_dir, args.pack, args.revision)
    unit = f"{args.pack}/{args.revision}"
    own = f"{args.pack} revision {args.revision}"
    jobs = {j["id"]: j for j in get(args.api, f"/jobs?project_id={args.project}")}
    drafted, gaps = [], []
    for jid in args.jobs:
        j = jobs.get(jid)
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
    man = {
        "schema": SCHEMA, "id": args.pack, "revision": args.revision, "title": args.title,
        "parameters_sha256_12": sha256(folder, "design/parameters.json")[:12] if os.path.exists(params) else None,
        "status": {"release": "draft", "build_ready": False, "blockers": blockers,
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
