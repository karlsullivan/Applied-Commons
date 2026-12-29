#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks across every pack revision: one revision throughout, citations that resolve,
the deliverables contract (standard ac-build-pack-docs), a copied calculation library that
matches calc/, and test records that hold together.

    python3 packs/check_packs.py [--own | --own-only] [--only=PACK/REV] [--json] [--api=URL] [PACKS_DIR]

--own also runs each revision's own tools/check.py and tools/test_pack.py, where it has them, on a
copy holding only what its download holds: the manifest and the files it lists (independent audit
2026-12-28: a check that reads a file outside the revision fails there, as it would for whoever
downloads it). --own-only runs those alone. --only=PACK/REV checks that revision alone. --api=URL also checks that each revision is
registered against its design (design_revisions) with this manifest's SHA-256, and that each
registered revision is here unless it was superseded or withdrawn. Exit status 0 when every check passes, or fails only as recorded
in OPEN; 1 otherwise. A recorded issue that no longer fails is an error too, so the record
stays true.
"""
import csv
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

# Unresolved issues, recorded rather than hidden: (pack/revision, check) -> what fixes it.
OPEN = {
    ("AC-BP-WB/A", "contract.deliverables"):
        "no nameplate and no okh.yml; AC-BP-WB revision B supersedes it (phase 6)",
}

# Files that are history: they may name other revisions of the same pack.
HISTORY = {"CHANGELOG.md", "pack.html"}
# Files that must state "<id> revision <R>".
STATED = ("README.md", "design-basis.md", "construction/instructions.md", "commissioning/acceptance-tests.md",
          "operation/operating-guide.md", "engineering/calculations/results.md", "pack.html")
STATED_GLOBS = ("design/drawings/*.svg", "construction/figures/*.svg", "design/cad/*.scad")
BINARY = (".stl", ".dxf", ".step", ".stp", ".png", ".jpg", ".jpeg", ".pdf", ".pyc")

sys.path.insert(0, os.path.join(HERE, "..", "orchestrator", "app"))
import packdata  # noqa: E402

TEST_RECORD_COLUMNS = packdata.HEADERS[packdata.TESTS]
RESULTS = {"", "pass", "fail", "not done"}

# The site renders these canonical BOM fields. A different CSV shape may be
# readable as data, but it is not a template-compliant published pack.
BOM_COLUMNS = {"description", "qty_required", "unit_required", "purchase_qty", "purchase_unit",
               "unit_price_eur", "line_total_eur"}
BOM_TEXT_COLUMNS = {"description", "qty_required", "unit_required", "purchase_qty", "purchase_unit"}

# The deliverables contract, by manifest schema. Values: a path or list of paths in the pack,
# {"applicable": false, "rationale": ...}, or (0.2) {"missing": reason} with the same reason in status.blockers.
CONTRACT = {
    "ac-pack-manifest/0.1": ("bom", "cad", "calculations", "commissioning", "cut_list", "design_basis", "drawings",
                             "economics", "instructions", "nameplate", "offline", "okh", "operation", "procurement",
                             "review", "risk_assessment", "schematics", "stock_plan", "tooling"),
}
CONTRACT["ac-pack-manifest/0.2"] = CONTRACT["ac-pack-manifest/0.1"] + (
    "assembly_views", "changelog", "competencies", "costs", "licence", "maintenance", "printable_pdf",
    "quality_control", "validation")
# Instruction section 12: the design basis states each, or says why it does not apply (schema 0.2).
REQUIREMENTS = ("Intended application", "Required performance", "Capacity and working envelope",
                "Operating environment", "Duty cycle", "Accuracy and tolerances",
                "Available materials and components", "Manufacturing constraints", "Maintenance requirements",
                "Safety requirements", "Cost constraints", "Acceptance criteria")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def text_files(pack):
    for root, dirs, files in os.walk(pack):
        dirs[:] = sorted(d for d in dirs if d not in ("__pycache__", ".pytest_cache"))
        for f in sorted(files):
            if not f.lower().endswith(BINARY):
                yield os.path.relpath(os.path.join(root, f), pack).replace(os.sep, "/")


def vendored(man):
    return {f["path"] for f in man.get("files", []) if f.get("role") == "vendored"}


class Report:
    def __init__(self):
        self.results = []

    def add(self, unit, name, ok, detail=""):
        self.results.append({"unit": unit, "check": name, "pass": bool(ok), "detail": detail,
                             "open": OPEN.get((unit, name))})


def revisions(packs_dir):
    for mp in sorted(glob.glob(os.path.join(packs_dir, "AC-BP-*", "*", "manifest.json"))):
        p = os.path.dirname(mp)
        yield "%s/%s" % (os.path.basename(os.path.dirname(p)), os.path.basename(p)), p


def declared_missing(man, *keys):
    """A deliverable the manifest declares missing (schema 0.2): a draft's files may be absent."""
    d = man.get("deliverables", {})
    return any(isinstance(d.get(k), dict) and "missing" in d[k] for k in keys)


def check_revision(unit, pack, man, r):
    pid, rev = man.get("id"), man.get("revision")
    folder_id, folder_rev = unit.split("/")
    r.add(unit, "revision.folder", pid == folder_id and rev == folder_rev and re.fullmatch(r"[A-Z]", rev or ""),
          "manifest %s revision %s in folder %s" % (pid, rev, unit))
    results = os.path.join(pack, "engineering/calculations/results.json")
    if not os.path.exists(results) and declared_missing(man, "calculations"):
        r.add(unit, "revision.results", True, "no results.json: calculations declared missing")
    else:
        res = json.loads(read(results))
        errs = ["results.json %s %s, manifest %s" % (k, res.get(k), v)
                for k, v in (("pack", pid), ("revision", rev),
                             ("parameters_sha256_12", man.get("parameters_sha256_12")))
                if res.get(k) != v]
        r.add(unit, "revision.results", not errs, "; ".join(errs))
    own = "%s revision %s" % (pid, rev)
    skip = vendored(man)
    stated = [f for f in STATED if os.path.exists(os.path.join(pack, f))]
    for g in STATED_GLOBS:
        stated += sorted(os.path.relpath(f, pack).replace(os.sep, "/") for f in glob.glob(os.path.join(pack, g)))
    errs = ["%s does not state %r" % (f, own) for f in stated if f not in skip and own not in read(os.path.join(pack, f))]
    other = re.compile(r"\b%s,? revision ([A-Z])\b" % re.escape(pid))
    for f in text_files(pack):
        if f in HISTORY or f in skip:
            continue
        for m in other.finditer(read(os.path.join(pack, f))):
            if m.group(1) != rev:
                errs.append("%s names %s revision %s" % (f, pid, m.group(1)))
    okh = os.path.join(pack, "okh.yml")
    if os.path.exists(okh):
        v = re.search(r"^version:\s*\"?([^\"\n]*)\"?\s*$", read(okh), re.M)
        if not v or not re.fullmatch(r"%s(-draft)?" % rev, v.group(1)):
            errs.append("okh.yml version %s" % (v and v.group(1)))
    r.add(unit, "revision.statements", not errs, "; ".join(errs[:6]))


def check_citations(unit, pack, man, packs_dir, r):
    """Every 'AC-BP-XX revision R' and 'packs/AC-BP-XX/R' must name a revision that exists here."""
    pid = man.get("id")
    cite = re.compile(r"\b(AC-BP-[A-Z]{2})((?:,? (?:and )?AC-BP-[A-Z]{2})*),? revision ([A-Z])\b")
    path = re.compile(r"\bpacks/(AC-BP-[A-Z]{2})/([A-Z])\b")
    errs = set()
    for f in text_files(pack):
        if f in vendored(man):
            continue
        t = read(os.path.join(pack, f))
        found = []
        for m in cite.finditer(t):
            ids = [m.group(1)] + re.findall(r"AC-BP-[A-Z]{2}", m.group(2) or "")
            found += [(i, m.group(3)) for i in ids]
        found += path.findall(t)
        for i, rv in found:
            if i != pid and not os.path.isdir(os.path.join(packs_dir, i, rv)):
                errs.add("%s cites %s revision %s, which is not in packs/" % (f, i, rv))
    r.add(unit, "citations.resolve", not errs, "; ".join(sorted(errs)))


def _paths(v):
    return v if isinstance(v, list) else [v]


def check_contract(unit, pack, man, r):
    schema = man.get("schema")
    keys = CONTRACT.get(schema)
    if keys is None:
        r.add(unit, "contract.deliverables", False, "unknown manifest schema %r" % schema)
        return
    d = man.get("deliverables", {})
    blockers = man.get("status", {}).get("blockers", [])
    errs = []
    for k in keys:
        v = d.get(k)
        if v is None:
            errs.append("%s not declared" % k)
        elif isinstance(v, dict):
            if v.get("applicable") is False:
                if not v.get("rationale"):
                    errs.append("%s not applicable without a rationale" % k)
            elif "missing" in v and schema != "ac-pack-manifest/0.1":
                if not v["missing"] or v["missing"] not in blockers:
                    errs.append("%s missing, and its reason is not one of status.blockers" % k)
            else:
                errs.append("%s: %r" % (k, v))
        elif isinstance(v, str) and "/" not in v and "." not in v:
            errs.append("%s: %r is not a path" % (k, v))
        else:
            gone = [x for x in _paths(v) if not os.path.exists(os.path.join(pack, x))]
            if gone:
                errs.append("%s: %s not in the pack" % (k, ", ".join(gone)))
    r.add(unit, "contract.deliverables", not errs, "; ".join(errs))
    if schema != "ac-pack-manifest/0.1":
        if not os.path.exists(os.path.join(pack, "design-basis.md")) and declared_missing(man, "design_basis"):
            r.add(unit, "contract.requirements", True, "no design-basis.md: declared missing")
            return
        basis = read(os.path.join(pack, "design-basis.md"))
        # A drafting run may number its headings ("## 3. Requirements").
        sec = re.search(r"^## (?:\d+[.)]?\s+)?Requirements\s*$(.*?)(?=^## |\Z)", basis, re.M | re.S)
        rows = dict(re.findall(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|", sec.group(1), re.M)) if sec else {}
        errs = ["no '## Requirements' section in design-basis.md"] if not sec else []
        errs += ["requirement %r not stated" % q for q in REQUIREMENTS if not rows.get(q)]
        r.add(unit, "contract.requirements", not errs, "; ".join(errs))


def _csv_data(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or [], list(reader)


def _numeric(value):
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _unpriced_rows(rows, price_rows):
    by_item = {}
    for row in price_rows:
        for key in ("item", "parts", "line"):
            if row.get(key):
                by_item[str(row[key])] = row
    unknown = 0
    for row in rows:
        item = next((str(row[k]) for k in ("item", "parts", "line") if row.get(k)), "")
        price = by_item.get(item, {})
        if not (_numeric(row.get("unit_price_eur")) or _numeric(price.get("unit_price_eur"))
                or _numeric(price.get("price"))):
            unknown += 1
    return unknown


def check_bom(unit, pack, man, r):
    """The published BOM must have the fields the site renders, and its price
    summary must describe the rows rather than a prose count."""
    rel = (man.get("deliverables") or {}).get("bom")
    if not isinstance(rel, str) or not os.path.isfile(os.path.join(pack, rel)):
        return
    fields, rows = _csv_data(os.path.join(pack, rel))
    errs = []
    missing = sorted(BOM_COLUMNS - set(fields))
    if missing:
        errs.append("BOM columns missing: %s" % ", ".join(missing))
    if not rows:
        errs.append("BOM has no material rows")
    for number, row in enumerate(rows, 2):
        if None in row:
            errs.append("BOM row %d has fields beyond the header" % number)
        blank = sorted(c for c in BOM_TEXT_COLUMNS if c in fields and not (row.get(c) or "").strip())
        if blank:
            errs.append("BOM row %d has blank %s" % (number, ", ".join(blank)))
    r.add(unit, "contract.bom", not errs, "; ".join(errs[:8]))

    price_path = os.path.join(pack, "materials/prices.csv")
    price_fields, price_rows = _csv_data(price_path) if os.path.isfile(price_path) else ([], [])
    price_errs = []
    if os.path.isfile(price_path):
        missing_price = sorted({"item", "unit_price_eur"} - set(price_fields))
        if missing_price:
            price_errs.append("prices.csv columns missing: %s" % ", ".join(missing_price))
    actual = _unpriced_rows(rows, price_rows)
    cost = man.get("cost") or {}
    declared = len(cost.get("unknown_items") or [])
    if cost and (actual != declared or (cost.get("complete") and actual)):
        price_errs.append("cost.unknown_items has %d entries; BOM/prices have %d unpriced lines"
                          % (declared, actual))
    r.add(unit, "contract.pricing", not price_errs, "; ".join(price_errs))


def _model_tool():
    """The pack model tool (orchestrator/app/packmodel.py), or None away from the repository."""
    app = os.path.abspath(os.path.join(HERE, "..", "orchestrator", "app"))
    if not os.path.isfile(os.path.join(app, "packmodel.py")):
        return None
    if app not in sys.path:
        sys.path.insert(0, app)
    import packmodel
    return packmodel


def check_model(unit, pack, man, r):
    """A revision with a parametric model (design/model.json): its drawing, CAD model, parts
    list and report are what the model tool derives from the model, and every model check
    passes. In a draft a failing check may stand if the manifest names it as a blocker."""
    if not os.path.exists(os.path.join(pack, "design/model.json")):
        return
    tool = _model_tool()
    if tool is None:
        r.add(unit, "model.derived", True, "model tool not found beside the packs: not re-derived")
        return
    params = os.path.join(pack, "design/parameters.json")
    res, files = tool.derive(read(params) if os.path.exists(params) else "{}",
                             read(os.path.join(pack, "design/model.json")),
                             str(man.get("id")), str(man.get("revision")), str(man.get("title") or ""))
    own = os.path.join(pack, "tools/model.py")
    if os.path.exists(own) and read(own) == read(tool.__file__):
        differ = [p for p, text in sorted(files.items())
                  if not os.path.exists(os.path.join(pack, p)) or read(os.path.join(pack, p)) != text]
        r.add(unit, "model.derived", not differ,
              "not what design/model.json gives: " + ", ".join(differ) if differ else "")
    else:
        r.add(unit, "model.derived", True, "made with another version of the model tool: not re-derived")
    s = tool.summary(res)
    bad = s["errors"] + s["failing"]
    status = man.get("status") or {}
    blockers = " ".join(status.get("blockers") or [])
    named = (all("model check " + f.split(":")[0] in blockers for f in s["failing"])
             and (not s["errors"] or "model cannot be drawn" in blockers))
    stands = bool(bad) and named and not status.get("build_ready")
    r.add(unit, "model.checks", not bad or stands,
          "%d failing, each named as a blocker" % len(bad) if stands else "; ".join(bad)[:600])


def _lib_version(folder):
    v = re.search(r"^VERSION = \"([^\"]+)\"", read(os.path.join(folder, "__init__.py")), re.M)
    return v and v.group(1)


def check_library(unit, pack, man, packs_dir, r):
    """A copied calculation library states the version the manifest names and, while that is the
    library's current version, matches calc/<name>/ file for file."""
    lib = man.get("calculations", {}).get("library")
    if not lib:
        return
    copy = os.path.join(pack, lib["path"])
    src = os.path.join(os.path.dirname(packs_dir), "calc", lib["name"])
    errs = []
    if _lib_version(copy) != lib["version"]:
        errs.append("copy is version %s, manifest names %s" % (_lib_version(copy), lib["version"]))
    if not os.path.isdir(src):
        errs.append("library %s not found beside packs/" % lib["name"])
    elif _lib_version(src) == lib["version"]:
        names = sorted(f for f in os.listdir(src) if f.endswith(".py"))
        have = sorted(f for f in os.listdir(copy) if f.endswith(".py"))
        if names != have:
            errs.append("files %s, library has %s" % (have, names))
        errs += ["%s differs from calc/%s/%s" % (f, lib["name"], f) for f in names
                 if f in have and read(os.path.join(copy, f)) != read(os.path.join(src, f))]
    r.add(unit, "calculations.library", not errs, "; ".join(errs))


def check_data(unit, pack, man, r):
    issues = packdata.folder_errors(HERE, unit, pack, man)
    r.add(unit, "engineering.data", not issues, "; ".join(issues))


def check_test_record(unit, pack, man, r):
    rev = man.get("revision")
    record = os.path.join(pack, "commissioning/test-record.csv")
    if not os.path.exists(record) and declared_missing(man, "commissioning", "validation"):
        r.add(unit, "validation.test_record", True, "no test-record.csv: commissioning declared missing")
        return
    rows = list(csv.reader(io.StringIO(read(record))))
    errs = []
    if not rows or rows[0] != TEST_RECORD_COLUMNS:
        errs.append("test-record.csv columns %s" % (rows[0] if rows else None))
        r.add(unit, "validation.test_record", False, "; ".join(errs))
        return
    recs = [dict(zip(rows[0], x)) for x in rows[1:] if any(x)]
    tests = re.findall(r"^\|\s*\**(T\d+[a-z]?)\b", read(os.path.join(pack, "commissioning/acceptance-tests.md")), re.M)
    ids = [x["test"] for x in recs]
    if sorted(set(ids)) != sorted(set(tests)):
        errs.append("tests in acceptance-tests.md %s, in test-record.csv %s" % (sorted(set(tests)), sorted(set(ids))))
    has_evidence = any(os.path.isfile(f) and os.path.basename(f) != "README.md"
                       for f in glob.glob(os.path.join(pack, "evidence", "**", "*"), recursive=True))
    for x in recs:
        if x["revision"] != rev:
            errs.append("%s recorded against revision %s" % (x["test"], x["revision"]))
        res = x["result"].strip().lower()
        if res not in RESULTS:
            errs.append("%s result %r (allowed: pass, fail, not done, blank)" % (x["test"], x["result"]))
        if res in ("pass", "fail"):
            missing = [c for c in ("date", "tester", "measured") if not x[c].strip()]
            if missing:
                errs.append("%s %s without %s" % (x["test"], res, ", ".join(missing)))
            if not has_evidence:
                errs.append("%s %s with no evidence files" % (x["test"], res))
    r.add(unit, "validation.test_record", not errs, "; ".join(errs))


def download_copy(pack, dst):
    """What the revision's download holds, copied to dst: the manifest and every file it
    lists. Returns the listed files that are missing or do not match their hashes."""
    man = json.loads(read(os.path.join(pack, "manifest.json")))
    os.makedirs(dst)
    shutil.copyfile(os.path.join(pack, "manifest.json"), os.path.join(dst, "manifest.json"))
    bad = []
    for f in man.get("files") or []:
        rel = str(f.get("path") or "")
        src = os.path.join(pack, rel)
        if not rel or not os.path.isfile(src):
            bad.append(rel or "(no path)")
            continue
        with open(src, "rb") as fh:
            data = fh.read()
        if hashlib.sha256(data).hexdigest() != f.get("sha256"):
            bad.append(rel)
        os.makedirs(os.path.dirname(os.path.join(dst, rel)) or dst, exist_ok=True)
        with open(os.path.join(dst, rel), "wb") as fh:
            fh.write(data)
    return bad


def check_own(unit, pack, r):
    """The revision's own check and tests, where it has them, run on a copy of what its
    download holds."""
    if not os.path.isfile(os.path.join(pack, "tools", "check.py")):
        return
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory(prefix="ac-own-") as d:
        # A pack's tests leave their copies behind: they go in here, removed with it.
        env.update(dict.fromkeys(("TMPDIR", "TEMP", "TMP"), os.path.join(d, "tmp")))
        os.mkdir(env["TMPDIR"])
        copy = os.path.join(d, os.path.basename(os.path.dirname(pack)), os.path.basename(pack))
        bad = download_copy(pack, copy)
        r.add(unit, "own.download", not bad, "missing or changed: %s" % ", ".join(bad[:5]) if bad else "")
        proc = subprocess.run([sys.executable, os.path.join(copy, "tools", "check.py"), copy, "--json"],
                              capture_output=True, text=True, env=env, cwd=copy)
        try:
            out = json.loads(proc.stdout)
            failed = [x["check"] for x in out["results"] if not x["pass"]]
        except ValueError:
            failed = ["(no JSON) " + (proc.stdout + proc.stderr)[-200:]]
        r.add(unit, "own.check", proc.returncode == 0 and not failed, ", ".join(failed))
        if os.path.isfile(os.path.join(copy, "tools", "test_pack.py")):
            try:
                proc = subprocess.run([sys.executable, "-I", os.path.join(copy, "tools", "test_pack.py")],
                                      capture_output=True, text=True, env=env, cwd=copy, timeout=1200)
                fails = [x[5:].split(":")[0] for x in proc.stdout.splitlines() if x.startswith("FAIL ")]
                ok = proc.returncode == 0 and not fails
                detail = ", ".join(fails) if fails else ("" if ok else (proc.stdout + proc.stderr)[-200:])
            except subprocess.TimeoutExpired:
                ok, detail = False, "tests did not finish in 20 minutes"
            r.add(unit, "own.tests", ok, detail)


def manifest_sha256(pack):
    with open(os.path.join(pack, "manifest.json"), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def check_registered(packs_dir, registered, r):
    """registered: the graph export's design_revisions rows."""
    here = dict(revisions(packs_dir))
    rows = {"%s/%s" % (x["pack"], x["revision"]): x for x in registered}
    for unit, pack in here.items():
        x = rows.get(unit)
        if x is None:
            r.add(unit, "design.registered", False, "not registered against a design")
            continue
        sha, where = manifest_sha256(pack), "packs/%s/manifest.json" % unit
        r.add(unit, "design.registered", x["manifest_sha256"] == sha and x["manifest_path"] == where,
              "design %s registered %s %s; here %s %s" % (x["design"], x["manifest_path"],
                                                         x["manifest_sha256"][:12], where, sha[:12]))
    for unit in sorted(rows.keys() - here.keys()):
        if rows[unit].get("status") in ("superseded", "withdrawn"):
            continue  # a replaced revision may be in the git history only
        r.add(unit, "design.registered", False,
              "registered against design %s, not in the repository" % rows[unit]["design"])


def run(packs_dir, own=False, registered=None, only=None, own_only=False):
    r = Report()
    for unit, pack in revisions(packs_dir):
        if only and unit not in only:
            continue
        if own_only:
            check_own(unit, pack, r)
            continue
        try:
            man = json.loads(read(os.path.join(pack, "manifest.json")))
            check_revision(unit, pack, man, r)
            check_citations(unit, pack, man, packs_dir, r)
            check_contract(unit, pack, man, r)
            check_bom(unit, pack, man, r)
            check_model(unit, pack, man, r)
            check_library(unit, pack, man, packs_dir, r)
            check_data(unit, pack, man, r)
            check_test_record(unit, pack, man, r)
        except (OSError, KeyError, ValueError, AttributeError) as e:
            r.add(unit, "files.readable", False, "%s: %s" % (type(e).__name__, e))
        if own:
            check_own(unit, pack, r)
    if registered is not None and not only and not own_only:
        check_registered(packs_dir, registered, r)
    seen = {(x["unit"], x["check"]) for x in r.results}
    for key, why in OPEN.items():
        if key in seen and all(x["pass"] for x in r.results if (x["unit"], x["check"]) == key):
            r.add(key[0], "open.still_fails", False, "%s now passes: remove it from OPEN (%s)" % (key[1], why))
    return r


def outcome(r):
    bad = [x for x in r.results if not x["pass"] and not x["open"]]
    return not bad, bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    packs_dir = os.path.abspath(args[0]) if args else HERE
    api = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--api=")), None)
    registered = None
    if api:
        with urllib.request.urlopen(api.rstrip("/") + "/graph/export?candidates=true", timeout=120) as f:
            registered = json.load(f)["design_revisions"]
    only = {u for a in sys.argv[1:] if a.startswith("--only=") for u in a.split("=", 1)[1].split(",") if u}
    if only - {u for u, _ in revisions(packs_dir)}:
        sys.exit("no such revision: %s" % ", ".join(sorted(only - {u for u, _ in revisions(packs_dir)})))
    r = run(packs_dir, own="--own" in sys.argv, registered=registered, only=only or None,
            own_only="--own-only" in sys.argv)
    ok, bad = outcome(r)
    if "--json" in sys.argv:
        print(json.dumps({"pass": ok, "results": r.results}, indent=2))
    else:
        for x in r.results:
            state = "ok" if x["pass"] else ("open" if x["open"] else "FAIL")
            if state != "ok":
                print("%-5s %-12s %-24s %s%s" % (state, x["unit"], x["check"], x["detail"],
                                                 "  [recorded: %s]" % x["open"] if x["open"] else ""))
        units = len({x["unit"] for x in r.results})
        print("\n%s: %d pack revisions, %d checks, %d recorded open, %d failing" % (
            "PASS" if ok else "FAIL", units, len(r.results), sum(1 for x in r.results if x["open"] and not x["pass"]),
            len(bad)))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
