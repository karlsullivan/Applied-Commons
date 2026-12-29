#!/usr/bin/env python3
"""Write accepted pack-draft jobs into a draft revision folder and check it.

    python3 -I export_draft.py --packs DIR --pack AC-BP-HP --revision A \\
        --title "Afridev hand pump" --design afridev-hand-pump --jobs 2401 2405 ... \\
        [--missing KEY=REASON ...] [--not-applicable KEY=RATIONALE ...] [--api URL]
    python3 -I export_draft.py --register --packs DIR --pack AC-BP-HP --revision A \\
        --design afridev-hand-pump --by "maintainer (...)" [--api URL]
    python3 -I export_draft.py --carry --packs DIR --pack AC-BP-CH --revision C \\
        --design ac-bp-ch --carried-from B --carried-stages model materials costs build operation

A new revision of an existing pack redrafts only the stages its review asks
to change; the other stages are carried unchanged from the revision it
follows. --carry copies those stages' files into the new revision's folder,
naming the new revision where a file names its own pack's revision. An export
of that revision passes the same --carried-from and --carried-stages, so the
manifest says which stages were carried, takes the carried deliverables from
the earlier revision's manifest, and lists the stages still to be drafted
(status.stages_pending), which the site reads to keep showing the earlier
revision until this one is complete.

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
import io
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draft_job import STAGES, call, get  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "app"))
import packcalc  # noqa: E402
import packdata  # noqa: E402
import packfill  # noqa: E402
import packmodel  # noqa: E402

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
    "assembly_views": "no assembly views yet: they follow the model and the build stage",
    "cad": "no drawing or CAD model yet: the model stage is not accepted",
    "drawings": "no drawing or CAD model yet: the model stage is not accepted",
    "nameplate": "no nameplate yet: made at release",
    "offline": "pack.html, pack.pdf and okh.yml are made at release",
    "printable_pdf": "pack.html, pack.pdf and okh.yml are made at release",
    "okh": "pack.html, pack.pdf and okh.yml are made at release",
    "schematics": "schematics: applicability not yet decided",
}
STAGE_OF: dict = {}
for _s, _paths in STAGES.items():
    for _p in _paths:
        STAGE_OF.setdefault(_p, _s)  # the stage that first writes it
# What code writes, or an earlier format's stage wrote, goes with the stage it comes from.
STAGE_OF.update({"engineering/calculations/calc.py": "calculations", packcalc.RESULTS: "calculations",
                 packcalc.REPORT: "calculations", packdata.CUT: "materials", packdata.STOCK: "materials"})
# A carried file that no stage names goes with the stage whose folder holds it (an earlier
# revision's drawings, figures or vendored calculation library); the first match decides.
STAGE_DIRS = (("sources/", "basis"), ("engineering/calculations/", "calculations"), ("design/", "model"),
              ("materials/", "materials"), ("economics/", "costs"), ("construction/", "build"),
              ("commissioning/", "build"), ("operation/", "operation"))
# Written by this script or the reviewer, never carried.
NOT_CARRIED = ("manifest.json", "CHANGELOG.md", "LICENSE.md", "engineering/review.md", "evidence/README.md")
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


def carry_stage(path: str) -> str | None:
    """The stage a file of an earlier revision goes with when stages are carried; None for a
    file that is not carried (the manifest and what this script writes, release outputs such as
    pack.html and okh.yml, and an old build's tools/)."""
    if path in NOT_CARRIED:
        return None
    if path in STAGE_OF:
        return STAGE_OF[path]
    return next((stage for prefix, stage in STAGE_DIRS if path.startswith(prefix)), None)


def files_of(folder: str) -> list[str]:
    out = []
    for root, _, names in os.walk(folder):
        for n in names:
            out.append(os.path.relpath(os.path.join(root, n), folder).replace(os.sep, "/"))
    return sorted(out)


def untested_on(text: str, source: str, revision: str) -> str:
    """A carried test record: a test with no result recorded against the earlier revision is now
    one of the new revision's; a recorded pass or fail stays the earlier revision's."""
    rows = list(csv.reader(io.StringIO(text)))
    if not rows or "revision" not in rows[0] or "result" not in rows[0]:
        return text
    rev, res = rows[0].index("revision"), rows[0].index("result")
    for row in rows[1:]:
        if len(row) > max(rev, res) and row[rev] == source and row[res].strip().lower() in ("", "not done"):
            row[rev] = revision
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def carry(packs_dir: str, pack: str, source: str, revision: str, stages: list[str]) -> list[str]:
    """Copy the files of the carried stages from revision ``source`` of a pack into ``revision``.
    A text file that names its own pack's revision ('AC-BP-CH revision B') names the new one; the
    calculations' results.json says the new revision. Returns the paths copied."""
    src = os.path.join(packs_dir, pack, source)
    dst = os.path.join(packs_dir, pack, revision)
    if not os.path.isfile(os.path.join(src, "manifest.json")):
        sys.exit(f"{pack}/{source} is not a pack revision")
    own = re.compile(r"\b(%s,? revision )%s\b" % (re.escape(pack), re.escape(source)))
    copied = []
    for path in files_of(src):
        if carry_stage(path) not in stages:
            continue
        with open(os.path.join(src, path), "rb") as fh:
            data = fh.read()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = None
        if text is not None:
            text = own.sub(r"\g<1>" + revision, text)
            if path == "engineering/calculations/results.json":
                text = re.sub(r'("revision":\s*)"%s"' % re.escape(source), r'\g<1>"%s"' % revision, text)
            if path == "commissioning/test-record.csv":
                text = untested_on(text, source, revision)
            data = text.encode("utf-8")
        target = os.path.join(dst, path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(data)
        copied.append(path)
    return copied


def carried_deliverables(d: dict, earlier: dict, folder: str, stages: list[str]) -> dict:
    """The deliverables still missing that the earlier revision's manifest filled with files of a
    carried stage, now in this folder, take those files (or its not-applicable rationale for one
    no stage drafts, such as schematics)."""
    out = dict(d)
    for key, value in d.items():
        if not (isinstance(value, dict) and "missing" in value):
            continue
        was = earlier.get(key)
        if isinstance(was, dict) and was.get("applicable") is False and DELIVERABLES.get(key) is None:
            out[key] = was
            continue
        paths = [was] if isinstance(was, str) else was if isinstance(was, list) else []
        if paths and all(carry_stage(p) in stages and os.path.exists(os.path.join(folder, p)) for p in paths):
            out[key] = paths if isinstance(was, list) else was
    return out


CALC = '''#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Works out this revision's calculation sheet (checks.json) again: results.json and results.md.

    python3 engineering/calculations/calc.py

The arithmetic is packcalc.py and the Applied Commons calculation library (accalc/), beside this file."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import packcalc  # noqa: E402

sys.exit(packcalc.main(["calc.py", os.path.join(HERE, "..", ".."), "{pack}", "{revision}", "--write"]))
'''


def calculation_tool(folder: str, packs_dir: str, pack: str, revision: str) -> dict | None:
    """With a calculation sheet in the revision: the tool that works it out and the whole library
    beside it, so the pack stands alone. Returns what the manifest says of the library."""
    if not os.path.exists(os.path.join(folder, packcalc.SHEET)):
        return None
    here = os.path.join(folder, "engineering/calculations")
    write(folder, "engineering/calculations/calc.py", CALC.format(pack=pack, revision=revision))
    for tool in (packcalc, packmodel):
        shutil.copyfile(tool.__file__, os.path.join(here, os.path.basename(tool.__file__)))
    library = os.path.join(os.path.dirname(packs_dir), "calc", "accalc")
    copy = os.path.join(here, "accalc")
    shutil.rmtree(copy, ignore_errors=True)
    os.makedirs(copy)
    for name in sorted(os.listdir(library)):
        if name.endswith(".py"):
            shutil.copyfile(os.path.join(library, name), os.path.join(copy, name))
    with open(os.path.join(library, "__init__.py"), encoding="utf-8") as fh:
        version = re.search(r'^VERSION = "([^"]+)"', fh.read(), re.M).group(1)
    return {"name": "accalc", "path": "engineering/calculations/accalc", "version": version}


def model_files(folder: str, pack: str, revision: str, title: str) -> tuple[dict, dict | None]:
    """With a parametric model in the revision (design/model.json): write what the model tool
    derives from it (drawing, CAD model, parts list, report) and a copy of the tool, and return
    the deliverables they fill and the tool's summary. The tool is arithmetic on two JSON
    files: no drafted code runs."""
    model = os.path.join(folder, "design/model.json")
    if not os.path.exists(model):
        return {}, None
    params = os.path.join(folder, "design/parameters.json")
    with open(model, encoding="utf-8") as fh:
        model_text = fh.read()
    parameters_text = "{}"
    if os.path.exists(params):
        with open(params, encoding="utf-8") as fh:
            parameters_text = fh.read()
    res, files = packmodel.derive(parameters_text, model_text, pack, revision, title)
    drawing = packmodel.DRAWING.format(code=packmodel.code_of(pack))
    for path in (drawing, packmodel.SCAD, packmodel.STL, packmodel.PARTS):
        if path not in files and os.path.exists(os.path.join(folder, path)):
            os.remove(os.path.join(folder, path))  # a model that cannot be drawn keeps no old drawing
    for path, text in files.items():
        write(folder, path, text)
    with open(packmodel.__file__, encoding="utf-8") as fh:
        write(folder, "tools/model.py", fh.read())
    derived = {"drawings": [drawing], "cad": [packmodel.SCAD, packmodel.STL]} if drawing in files else {}
    return derived, packmodel.summary(res)


def deliverables(folder: str, missing: dict, not_applicable: dict,
                 derived: dict | None = None) -> tuple[dict, list]:
    out, blockers = {}, []
    for key, paths in DELIVERABLES.items():
        paths = (derived or {}).get(key, paths)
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
    out = {"complete": not unknown, "currency": "EUR", "known_total_eur": round(known, 2) if len(unknown) < len(rows) else None,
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


def require_data(packs_dir, unit, folder, man):
    # The automatic exporter may commit other failed checks once it sees
    # "files; blockers". Reject invalid tables before that hand-off.
    issues = packdata.folder_errors(packs_dir, unit, folder, man)
    if issues:
        sys.exit("engineering.data: " + "; ".join(issues))


def register(args) -> int:
    rel = f"packs/{args.pack}/{args.revision}/manifest.json"
    with open(os.path.join(args.packs, args.pack, args.revision, "manifest.json"), "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    folder = os.path.join(args.packs, args.pack, args.revision)
    with open(os.path.join(folder, "manifest.json"), encoding="utf-8") as fh:
        require_data(args.packs, f"{args.pack}/{args.revision}", folder, json.load(fh))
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
                      (cp.check_contract, ()), (cp.check_model, ()), (cp.check_data, ()), (cp.check_test_record, ())):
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
    ap.add_argument("--carry", action="store_true")
    ap.add_argument("--carried-from")
    ap.add_argument("--carried-stages", nargs="*", default=[])
    args = ap.parse_args()
    if args.register:
        return register(args)
    packs_dir = os.path.abspath(args.packs)
    carried = [s for s in STAGES if s in args.carried_stages]
    if set(args.carried_stages) - set(carried) or (carried and not args.carried_from):
        ap.error("--carried-stages takes stage names, with --carried-from naming the revision")
    if args.carry:
        if not carried:
            ap.error("--carry needs --carried-from and --carried-stages")
        copied = carry(packs_dir, args.pack, args.carried_from, args.revision, carried)
        print(f"{args.pack}/{args.revision}: {len(copied)} files of {', '.join(carried)} carried "
              f"from revision {args.carried_from}")
        return 0
    if not (args.title and args.jobs):
        ap.error("an export needs --title and --jobs")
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
        "| Software: the `.py` files in `engineering/calculations/` and `tools/` | GPL-3.0-or-later |\n\n"
        "Upstream designs and third-party material keep their own licences: see `ATTRIBUTION.md`.\n"))
    write(folder, "CHANGELOG.md", (
        f"# Change log\n\n## Revision {args.revision} (draft {today})\n\n"
        f"- Drafted by AC build-pack jobs {jobs_text}, stage by stage, from the released packs' "
        "format. engineering/review.md says which stages have been reviewed. Not built, not "
        "independently reviewed, not released.\n"
        + (f"- Carried unchanged from revision {args.carried_from}: the {', '.join(carried)} "
           f"stage{'s' if len(carried) > 1 else ''} (only the revision they name is changed).\n"
           if carried else "")))
    if not os.path.exists(os.path.join(folder, "evidence/README.md")):
        write(folder, "evidence/README.md", (
            f"# Evidence: {own}\n\nNo physical test evidence yet. Photographs, measurements and "
            "signed test records from builds go here, named by test id (commissioning/test-record.csv).\n"))
    params = os.path.join(folder, "design/parameters.json")
    derived, model = model_files(folder, args.pack, args.revision, args.title)
    made, unfilled = packfill.fill_folder(packfill.read_folder(folder), args.pack, args.revision)
    for path, text in made.items():
        write(folder, path, text)
    library = calculation_tool(folder, packs_dir, args.pack, args.revision)
    d, blockers = deliverables(folder, pairs(args.missing), pairs(args.not_applicable), derived)
    parent = {}
    if carried:
        try:
            with open(os.path.join(packs_dir, args.pack, args.carried_from, "manifest.json"), encoding="utf-8") as fh:
                parent = json.load(fh)
                earlier = parent.get("deliverables") or {}
        except (OSError, ValueError):
            earlier = {}
        d = carried_deliverables(d, earlier, folder, carried)
        blockers = sorted({v["missing"] for v in d.values() if isinstance(v, dict) and "missing" in v})
    pending = [s for s in STAGES if s not in carried and not any(
        x["stage"] == s or any(STAGE_OF.get(p) == s for p in x["files"]) for x in drafted)]
    model_blockers, model_notes = [], []
    if model:
        if model["errors"]:
            model_blockers.append("model cannot be drawn: " + "; ".join(model["errors"][:3]))
        model_blockers += [f"model check {f}" for f in model["failing"]]
        model_notes = [f"model: {w}" for w in model["warnings"][:12]]
    priced, unpriced = cost(folder)
    graph = {x["code"]: x for x in get(args.api, "/graph/export?candidates=true")["implementations"]}
    design = graph.get(args.design) or {}
    if design.get("kind") != "design":
        sys.exit(f"{args.design} is not a design in the graph")
    man = {
        "schema": SCHEMA, "engineering_data": packdata.VERSION, "id": args.pack, "revision": args.revision, "title": args.title,
        "parameters_sha256_12": sha256(folder, "design/parameters.json")[:12] if os.path.exists(params) else None,
        "graph": {"design": args.design,
                  "capabilities": [c for c in [design.get("primary_capability")] if c]},
        "licences": LICENCES,
        "calculations": {**calculations(folder), **({"library": library} if library else {})},
        **({"cost": priced} if priced else {}),
        **({"variant": {k: int(v) if float(v).is_integer() else v
                        for k, v in zip(("length", "width", "height"), model["size"])}}
           if model and model.get("size") else {}),
        "status": {"release": "draft", "build_ready": False,
                   "blockers": STANDING + blockers + model_blockers + unpriced
                   + [f"not worked out: {x}" for x in unfilled],
                   "limitations": ["a draft: not built, not independently reviewed, not released"]
                   + ([f"the {', '.join(carried)} stage{'s are' if len(carried) > 1 else ' is'} carried unchanged "
                       f"from revision {args.carried_from}"] if carried else [])
                   + gaps + model_notes,
                   "stages_pending": pending,
                   "package_maturity": {"claimed_by_author": None, "granted": None,
                                        "note": "the author may not grant maturity; the release gate "
                                                "and an independent review do"}},
        "drafted_by": drafted,
        **({"carried": {"from": args.carried_from, "stages": carried}} if carried else {}),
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
    if any(f["path"] == packdata.BUILD for f in files):
        version = parent.get("assembly_format") if "build" in carried else packdata.ASSEMBLY
        if version:
            man["assembly_format"] = version
        if version == packdata.ASSEMBLY:
            with open(os.path.join(folder, packdata.BUILD), encoding="utf-8") as fh:
                plan = packdata.planning(fh.read())
            man["build_time"] = plan.get("Time", "")
            man["assistance"] = plan.get("Assistance", "")
    require_data(packs_dir, unit, folder, man)
    write(folder, "manifest.json", json.dumps(man, indent=2) + "\n")
    print(f"{folder}: {len(files)} files; blockers {len(blockers)}")
    results = check(packs_dir, unit, folder, man)
    held = packfill.read_folder(folder)
    must, look = packfill.qc(held, args.pack, args.revision)
    try:
        failing = [f"{c['id']} {c['what']}" for c in json.loads(held.get(packcalc.RESULTS) or "{}").get("checks") or []
                   if not c.get("pass")]
    except (ValueError, AttributeError, KeyError):
        failing = []
    for name, said in (("numbers.filled", unfilled), ("calculations.pass", failing), ("files.agree", must)):
        results += [{"unit": unit, "check": name, "pass": False, "detail": x} for x in said[:6]]
    for x in look:  # for the reader of the whole pack, not a failure
        print("LOOK " + " ".join(x.split())[:400])
    for x in results:
        print("%-4s %-26s %s" % ("ok" if x["pass"] else "FAIL", x["check"], x["detail"][:600]))
    return 0 if all(x["pass"] for x in results) else 1


if __name__ == "__main__":
    sys.exit(main())
