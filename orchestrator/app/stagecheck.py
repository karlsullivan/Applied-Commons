# SPDX-License-Identifier: GPL-3.0-or-later
"""The checks one stage of an engineering pack draft runs before it is returned.

The pipeline runs the same checks when the draft returns and on the exported revision; a
draft that fails one there costs a review round. Standard library only, and it runs no code
from the pack. packcalc.py, packdata.py, packfill.py, packmodel.py and accalc/ stand beside it.

    python3 stagecheck.py FOLDER PACK REVISION STAGE

FOLDER holds this stage's files and the 'earlier' files, at the paths the job gives them.
It prints one line a check: 'ok   <check>', 'FAIL <check>: <what is wrong>' (fix the files,
never the check) or 'NOTE <check>: <what to say in gaps>'. Exit status 1 on a FAIL."""
import csv
import io
import json
import os
import re
import sys

import packcalc
import packdata
import packfill
import packmodel
from packdata import HEADERS, TESTS, validate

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
# Markdown files that state their revision.
STATED = tuple(p for paths in STAGES.values() for p in paths if p.endswith(".md"))
REQUIREMENTS = ("Intended application", "Required performance", "Capacity and working envelope",
                "Operating environment", "Duty cycle", "Accuracy and tolerances",
                "Available materials and components", "Manufacturing constraints", "Maintenance requirements",
                "Safety requirements", "Cost constraints", "Acceptance criteria")
TEST_RECORD_COLUMNS = HEADERS[TESTS]
MATCH = {"", "specified", "substitute", "unconfirmed"}


class Report:
    def __init__(self):
        self.lines, self.failed = [], False

    def check(self, name, errors):
        errors = [e for e in errors if e]
        if errors:
            self.failed = True
            self.lines.append(f"FAIL {name}: " + "; ".join(errors[:8]))
        else:
            self.lines.append(f"ok   {name}")

    def note(self, name, text):
        self.lines.append(f"NOTE {name}: {text}")


def read(folder, path):
    with open(os.path.join(folder, path), encoding="utf-8", errors="replace") as f:
        return f.read()


def has(folder, path):
    return os.path.isfile(os.path.join(folder, path))


def rows_of(folder, path):
    return list(csv.reader(io.StringIO(read(folder, path))))


def files_of(folder, stage):
    """The stage's files; a revision without a model writes its cut list and stock plan itself."""
    if stage == "materials" and not has(folder, packfill.PARTS):
        return ("materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv")
    return STAGES[stage]


def check_files(folder, stage, r):
    wanted = files_of(folder, stage)
    gone = [p for p in wanted if not has(folder, p)]
    if gone:
        r.note("files", "not written: " + ", ".join(gone) + " (say why in 'gaps')")
    errs = []
    for p in wanted:
        if not has(folder, p):
            continue
        if not read(folder, p).strip():
            errs.append(f"{p} is empty")
        elif p.endswith(".json"):
            try:
                json.loads(read(folder, p))
            except ValueError as e:
                errs.append(f"{p} is not JSON: {e}")
        elif p.endswith(".csv"):
            rows = rows_of(folder, p)
            if not rows or len(rows[0]) < 2:
                errs.append(f"{p} has no header row")
            elif any(len(x) != len(rows[0]) for x in rows[1:] if any(x)):
                errs.append(f"{p} has rows with a different number of columns from its header")
    r.check("files.parse", errs)


def check_statements(folder, pack, revision, stage, r):
    """Each Markdown file that must, states '<pack> revision <R>'; none names another revision of the pack."""
    own = f"{pack} revision {revision}"
    other = re.compile(r"\b%s,? revision ([A-Z])\b" % re.escape(pack))
    errs = []
    for p in STAGES[stage]:
        if not has(folder, p) or p.endswith((".json", ".csv", ".py")):
            continue
        text = read(folder, p)
        if p in STATED and own not in text:
            errs.append(f"{p} does not state {own!r}")
        for m in other.finditer(text):
            if m.group(1) != revision:
                errs.append(f"{p} names {pack} revision {m.group(1)}")
    r.check("revision.statements", errs)


def check_basis(folder, r):
    if not has(folder, "design-basis.md"):
        return
    basis = read(folder, "design-basis.md")
    sec = re.search(r"^## (?:\d+[.)]?\s+)?Requirements\s*$(.*?)(?=^## |\Z)", basis, re.M | re.S)
    rows = dict(re.findall(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|", sec.group(1), re.M)) if sec else {}
    errs = ["no '## Requirements' section in design-basis.md"] if not sec else []
    errs += [f"requirement row {q!r} missing or empty" for q in REQUIREMENTS if not rows.get(q)]
    r.check("contract.requirements", errs)
    if has(folder, "design/parameters.json"):
        try:
            params = json.loads(read(folder, "design/parameters.json"))
        except ValueError:
            return
        r.check("parameters.object", [] if isinstance(params, dict) else
                ["design/parameters.json must be one JSON object"])


def check_reference(folder, r):
    """The design starts from one that exists (as packs.reference_errors, which decides)."""
    try:
        ref = json.loads(read(folder, "design/parameters.json")).get("reference")
    except (OSError, ValueError, AttributeError):
        ref = None
    if not isinstance(ref, dict):
        r.check("basis.reference", ["design/parameters.json has no 'reference': name the existing design this one adapts"])
        return
    held = {k: v.get("value") for k, v in ref.items() if isinstance(v, dict)}
    errs = [f"reference.{k} is missing" for k in ("design", "source", "licence") if not str(held.get(k) or "").strip()]
    dims = [1 for _, v, unit in packfill._leaves(ref) if isinstance(v, (int, float)) and not isinstance(v, bool)
            and unit.strip() in ("mm", "cm", "m", "in", "deg")]
    if len(dims) < 3:
        errs.append(f"'reference' holds {len(dims)} published dimensions; it needs three or more, with units")
    r.check("basis.reference", errs)


def check_model(folder, r):
    try:
        res = packmodel.resolve(json.loads(read(folder, "design/parameters.json")), json.loads(read(folder, "design/model.json")))
    except (OSError, ValueError) as e:
        r.check("model.draws", [str(e)])
        return
    r.check("model.draws", res["errors"])
    if not res["errors"]:
        r.check("model.checks", packmodel.summary(res)["failing"])
        r.check("model.found", res["warnings"])


def check_numbers(folder, pack, revision, stage, r):
    """What code writes from these files, and the value marks in their texts."""
    held = packfill.read_folder(folder)
    mine = {p: held[p] for p in files_of(folder, stage) if p in held}
    earlier = {p: t for p, t in held.items() if p not in mine}
    derived, errs = packfill.derive(mine, earlier, pack, revision)
    r.check("numbers.derived", errs)
    if errs:
        return
    now = {**earlier, **mine, **derived}
    if stage == "costs":
        r.check("costs.bom", validate({**mine, **derived}, stage="costs", earlier=earlier, revision=revision))
    texts = {p: t for p, t in mine.items() if p.endswith(".md")}
    if texts:
        r.check("numbers.marks", packfill.missing_marks(mine, {**earlier, **derived}))
        marks = packfill.marks(now)
        r.check("numbers.typed", [x for p, t in texts.items() for x in packfill.typed_values(p, t, marks)])
    if packcalc.RESULTS in derived:
        failing = [f"{c['id']} ({c['what']})" for c in json.loads(derived[packcalc.RESULTS])["checks"] if not c["pass"]]
        if failing:
            r.note("calculations.failing", "checks that do not pass: " + ", ".join(failing)
                   + " (say in 'gaps' what in the design or the basis must change)")


def check_steps(folder, r):
    if not has(folder, packfill.PARTS) or not has(folder, "construction/instructions.md"):
        return
    must, _ = packfill.qc({p: read(folder, p) for p in ("construction/instructions.md", packfill.PARTS)}, "", "")
    r.check("build.parts", must)


def check_costs(folder, r):
    if not has(folder, "materials/prices.csv"):
        return
    rows = rows_of(folder, "materials/prices.csv")
    if not rows:
        return
    head = [h.strip().lower() for h in rows[0]]
    if "match" not in head:
        r.check("costs.match", ["materials/prices.csv has no 'match' column"])
        return
    i = head.index("match")
    bad = sorted({x[i].strip() for x in rows[1:] if len(x) > i and x[i].strip().lower() not in MATCH})
    r.check("costs.match", [f"match values {bad} (allowed: specified, substitute, unconfirmed)"] if bad else [])


def check_build(folder, revision, r):
    if not has(folder, "commissioning/test-record.csv"):
        return
    rows = rows_of(folder, "commissioning/test-record.csv")
    errs = []
    if not rows or rows[0] != TEST_RECORD_COLUMNS:
        r.check("validation.test_record", ["test-record.csv columns must be " + ",".join(TEST_RECORD_COLUMNS)])
        return
    recs = [dict(zip(rows[0], x)) for x in rows[1:] if any(x)]
    tests = []
    if has(folder, "commissioning/acceptance-tests.md"):
        tests = re.findall(r"^\|\s*\**(T\d+[a-z]?)\b", read(folder, "commissioning/acceptance-tests.md"), re.M)
    ids = [x["test"] for x in recs]
    if sorted(set(ids)) != sorted(set(tests)):
        errs.append(f"tests in acceptance-tests.md {sorted(set(tests))}, in test-record.csv {sorted(set(ids))}")
    for x in recs:
        if x["revision"] != revision:
            errs.append(f"{x['test']} recorded against revision {x['revision']!r}")
        if x["result"].strip():
            errs.append(f"{x['test']} has a result ({x['result']!r}): nobody has tested it, leave it blank")
    r.check("validation.test_record", errs)


def run(folder, pack, revision, stage):
    r = Report()
    check_files(folder, stage, r)
    files = files_of(folder, stage)
    data = {p: read(folder, p) for p in files if has(folder, p)}
    if stage == "costs":  # compared with the BOM once code has put the prices in it
        r.check("engineering.data", packdata.table(packdata.PRICES, data[packdata.PRICES])[1] if packdata.PRICES in data else [])
    else:
        r.check("engineering.data", validate(data, stage="build" if stage == "tests" else None, revision=revision))
    check_statements(folder, pack, revision, stage, r)
    if stage == "basis":
        check_basis(folder, r)
        check_reference(folder, r)
    elif stage == "model":
        check_model(folder, r)
    elif stage == "costs":
        check_costs(folder, r)
    elif stage == "build":
        check_steps(folder, r)
        r.check("build.assembly", packdata.assembly_steps(data.get(packdata.BUILD, ""))[1])
    elif stage == "tests":
        check_build(folder, revision, r)
    if not r.failed:
        check_numbers(folder, pack, revision, stage, r)
    return r


def main(argv):
    if len(argv) != 5 or argv[4] not in STAGES:
        print(__doc__)
        return 2
    r = run(*argv[1:])
    print("\n".join(r.lines))
    return 1 if r.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
