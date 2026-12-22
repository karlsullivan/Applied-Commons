#!/usr/bin/env python3
"""Queue one stage of drafting an engineering pack revision (Rev 2 format).

The request carries the stage's files from a released pack (the template),
what AC knows about the design (its graph record and technology, the
project's research, safety review, old-format build sections and sources),
this revision's files from accepted earlier stages (read from the draft
revision folder export_draft.py writes), and, for a redraft, the previous
draft and the review findings.

    python3 -I draft_job.py --packs DIR --project 72 --pack AC-BP-HP --revision A \\
        --stage basis --title "Afridev hand pump" --design afridev-hand-pump \\
        --template AC-BP-PB/B --by "maintainer (...)" \\
        [--redraft JOB --findings FILE] [--focus TEXT ...] [--hazard low|moderate|high] \\
        [--dry-run] [--api URL]

DIR is a packs folder (a copy of the repository's packs/, holding the
template and the draft). FILE holds one finding per paragraph.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

# As orchestrator/app/packs.py STAGES (a test keeps them the same).
STAGES = {
    "basis": ("design-basis.md", "design/parameters.json", "sources/sources.md", "ATTRIBUTION.md"),
    "calculations": ("engineering/calculations/calc.py", "engineering/calculations/results.md",
                     "engineering/calculations/results.json", "engineering/risk-assessment.md"),
    "materials": ("materials/bom.csv", "materials/procurement.md", "materials/tools.csv",
                  "materials/cut-list.csv", "materials/stock-plan.csv"),
    "costs": ("materials/prices.csv", "materials/bom.csv", "economics/productive-economics.md"),
    "build": ("construction/instructions.md", "commissioning/acceptance-tests.md",
              "commissioning/test-record.csv"),
    "operation": ("operation/operating-guide.md", "operation/maintenance.md", "README.md"),
}
# The accepted files each stage works from (the whole revision does not fit one request).
EARLIER = {
    "basis": (),
    "calculations": ("design-basis.md", "design/parameters.json", "sources/sources.md"),
    "materials": ("design-basis.md", "design/parameters.json", "sources/sources.md",
                  "engineering/calculations/results.md"),
    "costs": ("design-basis.md", "materials/bom.csv", "materials/procurement.md"),
    "build": ("design-basis.md", "design/parameters.json", "engineering/calculations/results.md",
              "engineering/risk-assessment.md", "materials/bom.csv", "materials/tools.csv"),
    "operation": ("design-basis.md", "engineering/calculations/results.md",
                  "engineering/risk-assessment.md", "materials/bom.csv",
                  "construction/instructions.md", "commissioning/acceptance-tests.md"),
}
# The project's old-format build sections each stage can use.
OLD_SECTIONS = {"basis": ("design",), "calculations": ("design", "test"),
                "materials": ("bom",), "costs": ("bom",), "build": ("design", "test"), "operation": ("test",)}
# What each stage needs from the brief (a worker's context is limited).
BRIEF = {
    "basis": ("design", "technology", "technology_knowledge", "project", "assessment_fit", "research",
              "safety_review", "earlier_build_sections", "sources"),
    "calculations": ("design", "technology", "technology_knowledge", "project", "safety_review",
                     "earlier_build_sections"),
    "materials": ("design", "technology", "project", "earlier_build_sections", "sources"),
    "costs": ("design", "project", "earlier_build_sections"),
    "build": ("design", "technology", "project", "safety_review", "earlier_build_sections"),
    "operation": ("design", "project", "research", "safety_review", "earlier_build_sections"),
}
LIMIT = 150_000  # packs.MAX_DRAFT_INPUT_CHARS


def maintainer_headers() -> dict:
    path = os.environ.get("AC_MAINTAINER_TOKEN_FILE", "/etc/ac-maintainer/token")
    try:
        with open(path) as f:
            return {"X-AC-Maintainer": f.read().strip()}
    except OSError:
        return {}


def call(api: str, path: str, body: dict | None = None):
    req = urllib.request.Request(f"{api}{path}", headers={"Content-Type": "application/json",
                                                          **maintainer_headers()},
                                 data=None if body is None else json.dumps(body).encode(),
                                 method="GET" if body is None else "POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.load(exc)
        except ValueError:
            return exc.code, {"detail": exc.reason}


def get(api: str, path: str):
    status, body = call(api, path)
    if status != 200:
        sys.exit(f"GET {path}: {status} {body}")
    return body


def read_files(folder: str, paths) -> dict:
    out = {}
    for p in paths:
        f = os.path.join(folder, p)
        if os.path.isfile(f):
            with open(f, encoding="utf-8") as fh:
                out[p] = fh.read()
    return out


def _record(x: dict | None) -> dict | None:
    """A graph record without its validation questions when none is answered."""
    if x and all(v.get("state") == "UNKNOWN" for v in (x.get("validation") or {}).values()):
        x = {k: v for k, v in x.items() if k != "validation"}
    return x


def brief(api: str, project: int, design: str, stage: str) -> dict:
    record = get(api, f"/projects/{project}/record")
    export = get(api, "/graph/export?candidates=true")
    by_code = {x["code"]: x for x in export["implementations"]}
    if design not in by_code:
        sys.exit(f"no design {design} in the graph")
    d = by_code[design]
    tech = by_code.get(d.get("technology") or "")
    knowledge = get(api, f"/graph/implementations/{d['technology']}/knowledge") if tech else None
    p = record["project"]
    out = {
        "design": _record(d),
        "technology": _record(tech),
        "technology_knowledge": (knowledge or {}).get("own"),
        "project": {k: p.get(k) for k in ("id", "code", "name", "summary", "source_uris")},
        "assessment_fit": (record.get("reviews") or [{}])[-1].get("fit"),
        "research": [{"question": q["question"], "status": q["status"],
                      "findings": [{"finding": f["finding"], "confidence": f["confidence"]}
                                   for f in q.get("findings") or []]}
                     for q in record.get("questions") or []],
        "safety_review": record.get("safety"),
        "earlier_build_sections": {k: (record.get("build") or {}).get(k)
                                   for k in OLD_SECTIONS[stage] if (record.get("build") or {}).get(k)},
        "sources": ([{"uri": e["source_uri"], "title": e.get("title")} for e in record.get("evidence") or []]
                    + [{"uri": a["source_uri"], "licence": a.get("licence"), "archived": a.get("kind")}
                       for a in record.get("archives") or []
                       if a["source_uri"] not in {e["source_uri"] for e in record.get("evidence") or []}
                       and not a["source_uri"].startswith("https://raw.githubusercontent.com/")]),
    }
    out = {k: v for k, v in out.items() if k in BRIEF[stage]}
    if out["earlier_build_sections"]:
        out["earlier_build_sections_note"] = (
            "Sections an earlier, pre-Rev 2 build-pack job wrote for this project: research to "
            "check against the primary sources, not accepted design.")
    return out


def findings_from(path: str | None) -> list:
    if not path:
        return []
    with open(path, encoding="utf-8") as fh:
        return [p.strip() for p in fh.read().split("\n\n") if p.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--packs", "--pack", "--revision", "--stage", "--title", "--design", "--template", "--by"):
        ap.add_argument(a, required=True)
    ap.add_argument("--project", type=int, required=True)
    ap.add_argument("--redraft", type=int)
    ap.add_argument("--findings")
    ap.add_argument("--focus", action="append", default=[])
    ap.add_argument("--hazard", default="low")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--api", default="http://127.0.0.1:8100")
    args = ap.parse_args()
    if args.stage not in STAGES:
        sys.exit(f"stage must be one of {list(STAGES)}")
    template = read_files(os.path.join(args.packs, args.template), STAGES[args.stage])
    earlier = read_files(os.path.join(args.packs, args.pack, args.revision), EARLIER[args.stage])
    previous = {}
    if args.redraft:
        jobs = get(args.api, f"/jobs?project_id={args.project}")
        job = next((j for j in jobs if j["id"] == args.redraft), None)
        if job is None or not (job.get("output") or {}).get("files"):
            sys.exit(f"job {args.redraft} has no draft files")
        previous = job["output"]["files"]
    req = {"project_id": args.project, "pack_id": args.pack, "revision": args.revision,
           "stage": args.stage, "title": args.title, "requested_by": args.by, "hazard": args.hazard,
           "brief": brief(args.api, args.project, args.design, args.stage), "template": template,
           "earlier": earlier, "previous": previous, "findings": findings_from(args.findings),
           "focus": args.focus}
    sizes = {"brief": len(json.dumps(req["brief"]))}
    sizes.update({k: sum(len(v) for v in req[k].values()) for k in ("template", "earlier", "previous")})
    print("template:", ", ".join(template) or "none", "| earlier:", ", ".join(earlier) or "none")
    print("sizes:", sizes, "total", sum(sizes.values()), "limit", LIMIT)
    if sum(sizes.values()) > LIMIT:
        return 1
    if args.dry_run:
        return 0
    status, body = call(args.api, "/packs/drafts/requests", req)
    print(status, json.dumps(body))
    return 0 if status == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
