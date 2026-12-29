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
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app"))

# As orchestrator/app/packs.py STAGES (a test keeps them the same).
STAGES = {
    "basis": ("design-basis.md", "design/parameters.json", "sources/sources.md", "ATTRIBUTION.md"),
    "model": ("design/model.json",),
    "calculations": ("engineering/calculations/checks.json",),
    "risk": ("engineering/risk-assessment.md",),
    "materials": ("materials/bom.csv", "materials/stock.json"),
    "tools": ("materials/procurement.md", "materials/tools.csv"),
    "costs": ("materials/prices.csv",),
    "economics": ("economics/productive-economics.md",),
    "build": ("construction/instructions.md",),
    "tests": ("commissioning/acceptance-tests.md", "commissioning/test-record.csv"),
    "operation": ("operation/operating-guide.md", "operation/maintenance.md"),
    "readme": ("README.md",),
}
_BASIS = ("design-basis.md", "design/parameters.json")
_RESULTS = "engineering/calculations/results.json"
# The accepted files each stage works from: those its decisions rest on, and those whose values it names.
EARLIER = {
    "basis": (),
    "model": _BASIS,
    "calculations": (*_BASIS, "design/model.json", "design/parts.csv"),
    "risk": (*_BASIS, _RESULTS, "design/parts.csv"),
    "materials": (*_BASIS, "engineering/calculations/results.md", "design/parts.csv"),
    "tools": (*_BASIS, "materials/bom.csv", "design/parts.csv"),
    "costs": ("design/parameters.json", "materials/bom.csv", "materials/procurement.md"),
    "economics": (*_BASIS, _RESULTS, "materials/bom.csv", "materials/prices.csv"),
    "build": (*_BASIS, _RESULTS, "design/model.json", "design/parts.csv", "engineering/risk-assessment.md",
              "materials/bom.csv", "materials/tools.csv", "materials/cut-list.csv", "materials/stock-plan.csv"),
    "tests": (*_BASIS, _RESULTS, "design/parts.csv", "construction/instructions.md"),
    "operation": (*_BASIS, _RESULTS, "engineering/risk-assessment.md", "materials/bom.csv", "design/parts.csv",
                  "construction/instructions.md"),
    "readme": (*_BASIS, _RESULTS, "materials/bom.csv", "materials/prices.csv", "design/parts.csv",
               "commissioning/acceptance-tests.md", "operation/operating-guide.md"),
}
# The project's old-format build sections each stage can use.
OLD_SECTIONS = {"basis": ("design",), "model": ("design",), "calculations": ("design", "test"),
                "materials": ("bom",), "tools": ("bom",), "costs": ("bom",), "build": ("design",), "tests": ("test",),
                "operation": ("test",)}
# What each stage needs from the brief (a worker's context is limited).
BRIEF = {
    "basis": ("design", "design_knowledge", "technology", "technology_knowledge", "capability_knowledge", "related_designs",
              "reference_packs", "project", "assessment_fit", "research", "safety_review", "earlier_build_sections", "sources"),
    "model": ("design", "design_knowledge", "project"),
    "calculations": ("design", "design_knowledge", "technology_knowledge", "safety_review", "earlier_build_sections"),
    "risk": ("design", "design_knowledge", "technology_knowledge", "safety_review"),
    "materials": ("design", "design_knowledge", "earlier_build_sections"),
    "tools": ("design", "design_knowledge", "earlier_build_sections", "sources"),
    "costs": ("design", "design_knowledge", "earlier_build_sections"),
    "economics": ("design", "design_knowledge", "technology", "project"),
    "build": ("design", "design_knowledge", "safety_review", "earlier_build_sections"),
    "tests": ("design", "design_knowledge", "safety_review", "earlier_build_sections"),
    "operation": ("design", "design_knowledge", "research", "safety_review", "earlier_build_sections"),
    "readme": ("design", "project"),
}
LIMIT = 150_000  # packs.MAX_DRAFT_INPUT_CHARS

# Engineering evidence by relevance (maintainer 2026-12-27): a brief carries the
# findings that bear on the design or its technology, or state a hazard or limit,
# with those the stage uses first; the capability's findings that do neither stay
# in the library, counted. Findings disputed, or found not supported or
# contradicted by a verification, are left out of every block, counted.
STAGE_TERMS = {  # the maintainer's stage table, 2026-12-27
    "basis": "requirement requirements function functional duty load loads capacity condition conditions "
             "operating climate temperature user users height constraint constraints limit limits standard "
             "standards plan plans configuration configurations alternative alternatives comparable "
             "performance published",
    "model": "dimension dimensions length width height thickness diameter angle radius clearance spacing "
             "tolerance tolerances interface interfaces fit",
    "calculations": "strength stress load loads bending shear deflection modulus density factor capacity span "
                    "mpa equation equations stiffness fatigue property properties limit limits",
    "risk": "hazard injury injuries failure failures dust noise guard overload collapse limit limits",
    "tools": "supplier suppliers availability available tool tools grade specification substitute lead",
    "economics": "price prices cost costs euro life lifetime output yield budget",
    "tests": "test tests acceptance criteria deflection tolerance measure measured proof load",
    "readme": "function purpose user users limit limits",
    "materials": "species grade timber steel specification specifications stock section quantity quantities "
                 "availability available supplier moisture cost costs price",
    "costs": "price prices cost costs euro budget supplier",
    "build": "tool tools tooling jig joint joints assembly sequence process drill glue clamp screw screws bolt "
             "bolts finish tolerance fit",
    "operation": "test tests acceptance criteria failure failures maintenance inspect inspection wear adjust "
                 "store clean",
}
HAZARD = re.compile(r"hazard|injur|fatal|death|burn|scald|shock|electrocut|fire|explos|toxic|poison|carcino|"
                    r"crush|pinch|entangl|kickback|amputat|laceration|dust|fume|noise|hearing|eye protection|"
                    r"collapse|overload|tip over|tipping|must not|never |unsafe|guard", re.I)
WORD = re.compile(r"[a-z][a-z0-9-]{3,}")
COMMON = frozenset("""
about above after again against also among another because been before being below between both built
cannot could does doing done down during each either else every from further have having here into itself
just made make makes making many more most much must need needs only other over same should since some such
than that their them then there these they this those through under until upon used uses using very were what
when where whether which while will with within without would your year years
also approx approximately around based common commonly typical typically general generally usually often well
high higher low lower small large larger good best better full part parts type types kind form forms main
work works working worked hand hands home household rural workshop scale level levels range ranges value values
source sources data report reports study studies found finding findings research note notes page pages free
design designs designed technology technologies capability system systems method methods process processes
""".split())
FAILED_VERIFICATION = ("not-supported", "contradicted")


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


KNOWLEDGE_CHARS = 8_000  # each knowledge block (a capability can hold far more)
SOURCES_KEPT = 2  # of the pages a finding's research read, those a brief keeps (the rest are counted)
DESCRIPTION_CHARS = 300  # of a related design's description


def _trimmed(block, limit: int = KNOWLEDGE_CHARS):
    """A knowledge block cut to about ``limit`` characters: list entries are
    kept in order until the limit, and the number left out is stated."""
    if not isinstance(block, dict) or len(json.dumps(block)) <= limit:
        return block
    out, used = {}, 0
    # Failure modes first: they are what the design must answer, and the findings fill the rest.
    for k, v in sorted(block.items(), key=lambda kv: kv[0] != "failure_modes"):
        if not isinstance(v, list):
            out[k] = v
            used += len(json.dumps(v))
            continue
        kept = []
        for item in v:
            size = len(json.dumps(item))
            if used + size > limit:
                break
            kept.append(item)
            used += size
        out[k] = kept
        if len(kept) < len(v):
            out[f"{k}_left_out"] = len(v) - len(kept)
    return out


def _stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[:-len(suffix)]
    return word


def _words(text) -> set:
    return {_stem(w) for w in WORD.findall(str(text or "").lower()) if w not in COMMON}


def _selected(block, about: set, stage: str, strict: bool):
    """A knowledge block's findings for this design and stage, those using more of
    the stage's terms first. In a strict block (the capability's, which holds
    findings about every use of it), those that share a word with the design or
    its technology come first, and one that shares none and states no hazard or
    limit is left out and counted."""
    if not isinstance(block, dict) or not isinstance(block.get("findings"), list):
        return block
    terms = {_stem(t) for t in STAGE_TERMS[stage].split()}
    kept, unrelated, failed = [], 0, 0
    for n, f in enumerate(block["findings"]):
        if not isinstance(f, dict):
            continue
        if not admissible(f):
            failed += 1
            continue
        words = _words(f.get("finding"))
        bears = bool(words & about)
        if strict and not bears and not HAZARD.search(str(f.get("finding") or "")):
            unrelated += 1
            continue
        kept.append((strict and not bears, -len(words & terms), n, _lean(f)))
    out = {**block, "findings": [f for *_, f in sorted(kept, key=lambda k: k[:3])]}
    if unrelated:
        out["findings_not_about_this_design"] = (
            f"{unrelated} findings about the capability neither bear on this design nor state a hazard or "
            "limit; they stay in the library")
    if failed:
        out["findings_disputed_or_unsupported"] = (
            f"{failed} findings disputed, or found not supported or contradicted, are left out")
    return out


def _lean(f: dict) -> dict:
    """A finding as a brief carries it: without its research job's id, and with the first
    SOURCES_KEPT of the pages that research read (a draft cites the source it uses)."""
    out = {k: v for k, v in f.items() if k != "job_id"}
    read = f.get("sources_read")
    if isinstance(read, list) and len(read) > SOURCES_KEPT:
        out["sources_read"] = read[:SOURCES_KEPT] + [f"and {len(read) - SOURCES_KEPT} more"]
    return out


def admissible(f: dict) -> bool:
    """A finding engineering may use: not disputed, and not found not supported or
    contradicted by a verification. The one rule for every knowledge block and the
    project's research (independent audit 2026-12-28)."""
    return not (f.get("status") == "disputed"
                or (f.get("verification") or {}).get("status") in FAILED_VERIFICATION)


def _research(questions: list) -> list:
    """The project's research questions with their admissible findings, each
    with its id and verification; those left out are counted."""
    out = []
    for q in questions:
        found = [f for f in q.get("findings") or [] if isinstance(f, dict)]
        kept = [{"id": f.get("id"), "finding": f.get("finding"), "confidence": f.get("confidence"),
                 **({"verification": f["verification"]} if f.get("verification") else {})}
                for f in found if admissible(f)]
        entry = {"question": q.get("question"), "status": q.get("status"), "findings": kept}
        if len(kept) < len(found):
            entry["findings_disputed_or_unsupported"] = (
                f"{len(found) - len(kept)} findings disputed, or found not supported or contradicted, "
                "are left out")
        out.append(entry)
    return out


def reference_packs(packs_dir: str, about: set, most: int = 3) -> list:
    """Applied Commons packs a design may start from: the newest revision whose every stage is written,
    with its overall size and its parts, those that share most words with the design first."""
    out = []
    for pack in sorted(os.listdir(packs_dir)) if os.path.isdir(packs_dir) else []:
        folder = os.path.join(packs_dir, pack)
        for revision in sorted(os.listdir(folder), reverse=True) if re.fullmatch(r"AC-BP-[A-Z]{2}", pack) else []:
            try:
                with open(os.path.join(folder, revision, "manifest.json"), encoding="utf-8") as fh:
                    man = json.load(fh)
            except (OSError, ValueError):
                continue
            status = man.get("status") or {}
            if status.get("stages_pending") or not (man.get("calculations") or {}).get("checks_pass"):
                continue
            held = read_files(os.path.join(folder, revision), ("design/parts.csv", "materials/cut-list.csv"))
            parts = held.get("design/parts.csv") or held.get("materials/cut-list.csv") or ""
            shared = len(_words(str(man.get("title")) + " " + parts) & about)
            if parts and shared:
                out.append((shared, {"pack": f"{pack} revision {revision}", "title": man.get("title"),
                                     "size_mm": man.get("variant"), "licence": (man.get("licences") or {}).get("hardware"),
                                     "standing": status.get("release"), "parts": parts[:3000]}))
            break
    return [x for _, x in sorted(out, key=lambda x: -x[0])[:most]]


def brief(api: str, project: int | None, design: str, stage: str, packs_dir: str | None = None) -> dict:
    """What AC knows about the design. An Applied Commons design has no
    catalogue project: its brief is the graph's (technology, capability,
    related designs) without a project's research."""
    record = get(api, f"/projects/{project}/record") if project is not None else {}
    export = get(api, "/graph/export?candidates=true")
    by_code = {x["code"]: x for x in export["implementations"]}
    if design not in by_code:
        sys.exit(f"no design {design} in the graph")
    d = by_code[design]
    tech = by_code.get(d.get("technology") or "")
    knowledge = get(api, f"/graph/implementations/{d['technology']}/knowledge") if tech else None
    own = get(api, f"/graph/implementations/{design}/knowledge")
    cap = d.get("primary_capability")
    cap_knowledge = get(api, f"/graph/capabilities/{cap}/knowledge") if cap else None
    p = record.get("project") or {}
    about = (_words(" ".join(str((x or {}).get(k) or "") for x in (d, tech) for k in ("code", "name", "description")))
             - _words(" ".join(str(((cap_knowledge or {}).get("subject") or {}).get(k) or "") for k in ("code", "name"))
                      + " " + str(cap or "").replace("-", " ")))
    out = {
        "design": _record(d),
        "design_knowledge": _trimmed(_selected((own or {}).get("own"), about, stage, False)),
        "technology": _record(tech),
        "technology_knowledge": _trimmed(_selected((knowledge or {}).get("own"), about, stage, False)),
        "capability_knowledge": _trimmed(_selected((cap_knowledge or {}).get("own"), about, stage, True)),
        "related_designs": [{**{k: x.get(k) for k in ("code", "name", "status", "licence_class")},
                             "description": str(x.get("description") or "")[:DESCRIPTION_CHARS]}
                            for x in export["implementations"]
                            if x.get("kind") == "design" and x["code"] != design and tech
                            and x.get("technology") == d.get("technology")],
        "reference_packs": reference_packs(packs_dir, about) if packs_dir and stage == "basis" else None,
        "project": {k: p.get(k) for k in ("id", "code", "name", "summary", "source_uris")} if p else None,
        "assessment_fit": (record.get("reviews") or [{}])[-1].get("fit"),
        "research": _research(record.get("questions") or []),
        "safety_review": record.get("safety"),
        "earlier_build_sections": {k: (record.get("build") or {}).get(k)
                                   for k in OLD_SECTIONS.get(stage, ()) if (record.get("build") or {}).get(k)},
        "sources": ([{"uri": e["source_uri"], "title": e.get("title")} for e in record.get("evidence") or []]
                    + [{"uri": a["source_uri"], "licence": a.get("licence"), "archived": a.get("kind")}
                       for a in record.get("archives") or []
                       if a["source_uri"] not in {e["source_uri"] for e in record.get("evidence") or []}
                       and not a["source_uri"].startswith("https://raw.githubusercontent.com/")]),
    }
    out = {k: v for k, v in out.items() if k in BRIEF[stage] and v}
    if out.get("related_designs"):
        out["related_designs_note"] = (
            "Other designs of the same technology, to learn from: copy from one only what its "
            "licence allows (open or share-alike, with attribution); an unknown or restricted "
            "licence means nothing is copied.")
    if out.get("earlier_build_sections"):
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
    ap.add_argument("--project", type=int, help="the catalogue project; none for an AC design")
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
    if not template:  # no pack holds this file yet: the tool's own worked example stands in
        import packcalc
        import packdata
        import packfill
        import packmodel
        template = {"model": {"design/model.json": packmodel.example()},
                    "calculations": {packcalc.SHEET: packcalc.example()},
                    "materials": {packdata.BOM: ",".join(packdata.HEADERS[packdata.BOM]) + "\n"},
                    }.get(args.stage) or {STAGES[args.stage][0]: "(no example: the instructions say what it holds)\n"}
        if args.stage == "materials":
            template[packfill.STOCK_SHEET] = json.dumps({"format": packfill.STOCK_FORMAT, "kerf_mm": 3, "stocks": [], "not_cut": {}})
    earlier = read_files(os.path.join(args.packs, args.pack, args.revision), EARLIER[args.stage])
    previous = {}
    if args.redraft:
        job = get(args.api, f"/jobs/{args.redraft}")
        if not (job.get("output") or {}).get("files"):
            sys.exit(f"job {args.redraft} has no draft files")
        derived = set(job["output"].get("derived") or [])  # code writes these again
        previous = {p: t for p, t in job["output"]["files"].items() if p not in derived
                    and next((s for s, own in STAGES.items() if p in own), args.stage) == args.stage}
    req = {"project_id": args.project, "pack_id": args.pack, "revision": args.revision,
           "stage": args.stage, "title": args.title, "requested_by": args.by, "hazard": args.hazard,
           "brief": brief(args.api, args.project, args.design, args.stage, args.packs), "template": template,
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
