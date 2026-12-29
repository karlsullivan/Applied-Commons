# SPDX-License-Identifier: GPL-3.0-or-later
"""The checks one stage of an engineering pack draft runs before it is returned.

The pipeline runs the same checks on the exported revision (packs/check_packs.py); a draft
that fails one there costs a review round. Standard library only. At the calculations stage
it runs the stage's own calc.py, as the stage instructions ask the drafter to.

    python3 stagecheck.py FOLDER PACK REVISION STAGE

FOLDER holds this stage's files and the 'earlier' files, at the paths the job gives them.
It prints one line a check: 'ok   <check>', 'FAIL <check>: <what is wrong>' (fix the files,
never the check) or 'NOTE <check>: <what to say in gaps>'. Exit status 1 on a FAIL."""
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys

from packdata import HEADERS, TESTS, validate

# As orchestrator/app/packs.py STAGES (a test keeps them the same).
STAGES = {
    "basis": ("design-basis.md", "design/parameters.json", "sources/sources.md", "ATTRIBUTION.md"),
    "model": ("design/model.json",),
    "calculations": ("engineering/calculations/calc.py", "engineering/calculations/results.md",
                     "engineering/calculations/results.json", "engineering/risk-assessment.md"),
    "materials": ("materials/bom.csv", "materials/procurement.md", "materials/tools.csv",
                  "materials/cut-list.csv", "materials/stock-plan.csv"),
    "costs": ("materials/prices.csv", "materials/bom.csv", "economics/productive-economics.md"),
    "build": ("construction/instructions.md", "commissioning/acceptance-tests.md",
              "commissioning/test-record.csv"),
    "operation": ("operation/operating-guide.md", "operation/maintenance.md", "README.md"),
}
# As packs/check_packs.py (a test keeps them the same).
STATED = ("README.md", "design-basis.md", "construction/instructions.md", "commissioning/acceptance-tests.md",
          "operation/operating-guide.md", "engineering/calculations/results.md")
REQUIREMENTS = ("Intended application", "Required performance", "Capacity and working envelope",
                "Operating environment", "Duty cycle", "Accuracy and tolerances",
                "Available materials and components", "Manufacturing constraints", "Maintenance requirements",
                "Safety requirements", "Cost constraints", "Acceptance criteria")
TEST_RECORD_COLUMNS = HEADERS[TESTS]
MATCH = {"", "specified", "substitute", "unconfirmed"}
CALC_SECONDS = 120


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


def check_files(folder, stage, r):
    gone = [p for p in STAGES[stage] if not has(folder, p)]
    if gone:
        r.note("files", "not written: " + ", ".join(gone) + " (say why in 'gaps')")
    errs = []
    for p in STAGES[stage]:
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


def check_calculations(folder, pack, revision, r):
    if not has(folder, "engineering/calculations/results.json"):
        return
    errs = []
    if has(folder, "engineering/calculations/calc.py"):
        try:
            run = subprocess.run([sys.executable, "engineering/calculations/calc.py"], cwd=folder,
                                 capture_output=True, text=True, timeout=CALC_SECONDS)
            if run.returncode != 0:
                errs.append("calc.py ends with exit status %d: %s" % (run.returncode, " ".join(run.stderr.split())[-300:]))
        except subprocess.TimeoutExpired:
            errs.append(f"calc.py runs for more than {CALC_SECONDS} s")
    try:
        res = json.loads(read(folder, "engineering/calculations/results.json"))
    except ValueError:
        r.check("calculations.results", errs)
        return
    if not isinstance(res, dict):
        r.check("calculations.results", errs + ["results.json must be one JSON object"])
        return
    for k, v in (("pack", pack), ("revision", revision)):
        if res.get(k) != v:
            errs.append(f"results.json {k} is {res.get(k)!r}, not {v!r}")
    if has(folder, "design/parameters.json"):
        with open(os.path.join(folder, "design/parameters.json"), "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()[:12]
        if res.get("parameters_sha256_12") != sha:
            errs.append(f"results.json parameters_sha256_12 is {res.get('parameters_sha256_12')!r}; "
                        f"design/parameters.json's is {sha!r}")
    checks = res.get("checks")
    if not isinstance(checks, list) or not checks:
        errs.append("results.json holds no 'checks' list")
        checks = []
    failing = []
    for n, c in enumerate(checks):
        miss = [k for k in ("id", "what", "value", "limit", "unit", "pass") if not isinstance(c, dict) or k not in c]
        if miss:
            errs.append(f"check {n + 1} lacks {', '.join(miss)}")
        elif c["pass"] is not True:
            failing.append(str(c["id"]))
    r.check("calculations.results", errs)
    if failing:
        r.note("calculations.failing", "checks that do not pass: " + ", ".join(failing)
               + " (say in 'gaps' what in the design or the basis must change)")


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
    data = {p: read(folder, p) for p in STAGES[stage] if has(folder, p)}
    r.check("engineering.data", validate(data, stage=stage, revision=revision))
    check_statements(folder, pack, revision, stage, r)
    if stage == "basis":
        check_basis(folder, r)
    elif stage == "calculations":
        check_calculations(folder, pack, revision, r)
    elif stage == "costs":
        check_costs(folder, r)
    elif stage == "build":
        check_build(folder, revision, r)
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
