# SPDX-License-Identifier: GPL-3.0-or-later
"""The cross-pack gate passes the packs as they are and catches each kind of inconsistency.

    python3 packs/tests/test_check_packs.py     (or: python3 -m pytest packs/tests)

Each negative test edits a temporary copy of the packs.
"""
import atexit
import csv
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PACKS = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, PACKS)
import check_packs as G  # noqa: E402

UNIT = "AC-BP-ST/B"


def copy():
    top = tempfile.mkdtemp(prefix="acpacks-")
    atexit.register(shutil.rmtree, top, True)
    d = os.path.join(top, "packs")
    shutil.copytree(PACKS, d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "tests", "check_packs.py"))
    shutil.copytree(os.path.join(PACKS, "..", "calc"), os.path.join(top, "calc"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "tests"))
    return d


def path(d, rel, unit=UNIT):
    return os.path.join(d, unit, rel)


def edit(d, rel, fn, unit=UNIT):
    p = path(d, rel, unit)
    with open(p, encoding="utf-8") as f:
        s = f.read()
    t = fn(s)
    assert t != s, "edit changed nothing in %s" % rel
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)


def edit_json(d, rel, fn, unit=UNIT):
    edit(d, rel, lambda s: json.dumps(fn(json.loads(s)), indent=1), unit)


def failing(d, unit=UNIT):
    r = G.run(d)
    return {x["check"] for x in r.results if x["unit"] == unit and not x["pass"]}


def test_the_packs_pass_apart_from_the_recorded_issues():
    r = G.run(PACKS)
    ok, bad = G.outcome(r)
    assert ok, bad
    assert {(x["unit"], x["check"]) for x in r.results if not x["pass"]} == set(G.OPEN)


def test_results_from_another_revision_fail():
    d = copy()
    edit_json(d, "engineering/calculations/results.json", lambda j: dict(j, revision="A"))
    assert "revision.results" in failing(d)


def test_results_from_other_parameters_fail():
    d = copy()
    edit_json(d, "engineering/calculations/results.json", lambda j: dict(j, parameters_sha256_12="000000000000"))
    assert "revision.results" in failing(d)


def test_a_drawing_of_another_revision_fails():
    d = copy()
    edit(d, "design/drawings/ST-002-parts.svg", lambda s: s.replace("AC-BP-ST revision B", "AC-BP-ST revision A"))
    assert "revision.statements" in failing(d)


def test_instructions_naming_another_revision_fail():
    d = copy()
    edit(d, "construction/instructions.md", lambda s: s + "\nBuild it as AC-BP-ST revision C.\n")
    assert "revision.statements" in failing(d)


def test_the_changelog_may_name_earlier_revisions():
    d = copy()
    edit(d, "CHANGELOG.md", lambda s: s + "\nAC-BP-ST revision A was the first issue.\n")
    assert "revision.statements" not in failing(d)


def test_okh_version_of_another_revision_fails():
    d = copy()
    edit(d, "okh.yml", lambda s: s.replace('version: "B"', 'version: "A"'))
    assert "revision.statements" in failing(d)


def test_a_manifest_in_the_wrong_folder_fails():
    d = copy()
    shutil.copytree(os.path.join(d, UNIT), os.path.join(d, "AC-BP-ST", "C"))
    assert "revision.folder" in failing(d, "AC-BP-ST/C")


def test_a_citation_of_a_missing_revision_fails():
    d = copy()
    edit(d, "sources/sources.md", lambda s: s + "\n- Tray sizes from AC-BP-PB revision Z.\n")
    assert "citations.resolve" in failing(d)
    d = copy()
    edit(d, "sources/sources.md", lambda s: s + "\n- See `packs/AC-BP-DR/Z`.\n")
    assert "citations.resolve" in failing(d)


def test_a_citation_of_a_present_revision_passes():
    d = copy()
    edit(d, "sources/sources.md", lambda s: s + "\n- Bench heights from AC-BP-PB revision B and AC-BP-DR revision B.\n")
    assert "citations.resolve" not in failing(d)


def test_a_recorded_issue_that_is_fixed_must_be_removed():
    d = copy()
    edit_json(d, "manifest.json", lambda m: dict(m, deliverables=dict(m["deliverables"], nameplate="README.md", okh="README.md")),
              "AC-BP-WB/A")
    r = G.run(d)
    assert any(x["check"] == "open.still_fails" and x["unit"] == "AC-BP-WB/A" for x in r.results)
    assert not G.outcome(r)[0]


LIB_UNIT = "AC-BP-WB/B"


def current_library_copy():
    """A copy in which the pack's library is the library's current version (the comparison
    only runs then): the library beside packs/ replaced by the pack's own copy."""
    d = copy()
    lib = os.path.join(os.path.dirname(d), "calc", "accalc")
    shutil.rmtree(lib)
    shutil.copytree(path(d, "engineering/calculations/accalc", LIB_UNIT), lib)
    return d


def test_a_copied_library_must_match_the_library():
    d = current_library_copy()
    assert "calculations.library" not in failing(d, LIB_UNIT)
    edit(d, "engineering/calculations/accalc/timber.py", lambda s: s.replace("0.9", "0.95", 1), LIB_UNIT)
    assert "calculations.library" in failing(d, LIB_UNIT)
    d = current_library_copy()
    os.remove(path(d, "engineering/calculations/accalc/wind.py", LIB_UNIT))
    assert "calculations.library" in failing(d, LIB_UNIT)


def test_a_copy_of_an_earlier_library_version_is_kept():
    assert "calculations.library" not in failing(copy(), LIB_UNIT)


def test_a_copied_library_must_be_the_version_the_manifest_names():
    d = copy()
    edit_json(d, "manifest.json", lambda m: dict(m, calculations=dict(
        m["calculations"], library=dict(m["calculations"]["library"], version="0"))), LIB_UNIT)
    assert "calculations.library" in failing(d, LIB_UNIT)


def test_an_undeclared_deliverable_fails():
    d = copy()
    edit_json(d, "manifest.json", lambda m: dict(m, deliverables={k: v for k, v in m["deliverables"].items() if k != "bom"}))
    assert "contract.deliverables" in failing(d)


def test_a_deliverable_that_is_not_in_the_pack_fails():
    d = copy()
    os.remove(path(d, "materials/procurement.md"))
    assert "contract.deliverables" in failing(d)


def test_not_applicable_needs_a_rationale():
    d = copy()
    edit_json(d, "manifest.json", lambda m: dict(m, deliverables=dict(m["deliverables"], schematics={"applicable": False})))
    assert "contract.deliverables" in failing(d)


def contract_02(m):
    d = dict(m["deliverables"], assembly_views="construction/figures/step-1.svg", changelog="CHANGELOG.md",
             competencies="construction/instructions.md", costs="materials/prices.csv", licence="LICENSE.md",
             maintenance="operation/maintenance.md", quality_control="commissioning/acceptance-tests.md",
             validation=["commissioning/test-record.csv", "evidence/README.md"],
             printable_pdf={"missing": "printable PDF: produced at release; none for a draft"})
    st = dict(m["status"], blockers=m["status"]["blockers"] + ["printable PDF: produced at release; none for a draft"])
    return dict(m, schema="ac-pack-manifest/0.2", deliverables=d, status=st)


REQ_TABLE = "\n## Requirements\n\n| Requirement | Value |\n|---|---|\n" + "".join(
    "| %s | stated for the test |\n" % q for q in G.REQUIREMENTS) + "\n"


def test_schema_0_2_needs_the_full_contract_and_the_requirements():
    d = copy()
    edit_json(d, "manifest.json", lambda m: dict(m, schema="ac-pack-manifest/0.2"))
    assert {"contract.deliverables", "contract.requirements"} <= failing(d)
    d = copy()
    edit_json(d, "manifest.json", contract_02)
    edit(d, "design-basis.md", lambda s: s + REQ_TABLE)
    assert not {"contract.deliverables", "contract.requirements"} & failing(d)


def test_schema_0_2_missing_deliverable_must_be_a_blocker():
    d = copy()
    edit_json(d, "manifest.json", lambda m: dict(contract_02(m), status=m["status"]))
    edit(d, "design-basis.md", lambda s: s + REQ_TABLE)
    assert "contract.deliverables" in failing(d)


def test_schema_0_2_blank_requirement_fails():
    d = copy()
    edit_json(d, "manifest.json", contract_02)
    edit(d, "design-basis.md", lambda s: s + REQ_TABLE.replace("| Duty cycle | stated for the test |", "| Duty cycle |  |"))
    assert "contract.requirements" in failing(d)


def test_a_numbered_requirements_heading_is_read():
    """A drafting run may number its headings: the Moxon vise draft (job 2370) was
    refused, and so not displayed, for "## 3. Requirements" alone (2026-12-22)."""
    d = copy()
    edit_json(d, "manifest.json", contract_02)
    edit(d, "design-basis.md", lambda s: s + REQ_TABLE.replace("## Requirements", "## 3. Requirements"))
    assert "contract.requirements" not in failing(d)
    d = copy()
    edit_json(d, "manifest.json", contract_02)
    edit(d, "design-basis.md", lambda s: s + REQ_TABLE.replace("## Requirements", "## Requirements met elsewhere"))
    assert "contract.requirements" in failing(d)


MODEL = {"format": "ac-pack-model/1", "parts": [
    {"id": "base", "name": "Base", "shape": "box", "size": [400, 300, 45], "at": [0, 0, 0]},
    {"id": "post", "name": "Post", "shape": "box", "size": [45, 45, 500], "at": [0, 0, 45]}],
    "checks": [{"id": "C1", "what": "the post stands on the base", "expr": "=zmin('post') == zmax('base')"}]}


def add_model(d, model):
    """Put a parametric model into the test revision as the export does: the model, what the
    model tool derives from it, and a copy of the tool."""
    tool = G._model_tool()
    man = json.loads(G.read(path(d, "manifest.json")))
    _, files = tool.derive(G.read(path(d, "design/parameters.json")), json.dumps(model),
                           man["id"], man["revision"], man.get("title") or "")
    files = dict(files, **{"design/model.json": json.dumps(model), "tools/model.py": G.read(tool.__file__)})
    for rel, text in files.items():
        os.makedirs(os.path.dirname(path(d, rel)), exist_ok=True)
        with open(path(d, rel), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def test_a_model_and_what_is_derived_from_it_must_agree():
    d = copy()
    add_model(d, MODEL)
    assert not {"model.derived", "model.checks"} & failing(d)
    edit(d, "design/parts.csv", lambda s: s.replace(",500,", ",480,"))
    assert "model.derived" in failing(d)


def test_a_failing_model_check_stops_a_released_pack_and_may_stand_in_a_draft():
    d = copy()
    bad = dict(MODEL, checks=[{"id": "C1", "what": "the post floats", "expr": "=zmin('post') > 100"}])
    add_model(d, bad)
    assert "model.checks" in failing(d)
    edit_json(d, "manifest.json", lambda m: dict(m, status=dict(
        m["status"], build_ready=False, blockers=["model check C1: the post floats"])))
    assert "model.checks" not in failing(d)


def set_record(d, fn):
    p = path(d, "commissioning/test-record.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    fn(rows)
    out = io.StringIO()
    w = csv.DictWriter(out, G.TEST_RECORD_COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    open(p, "w", encoding="utf-8", newline="").write(out.getvalue())


def test_a_test_recorded_against_another_revision_fails():
    d = copy()
    set_record(d, lambda rows: rows[0].update(revision="A"))
    assert "validation.test_record" in failing(d)


def test_a_pass_without_evidence_or_measurement_fails():
    d = copy()
    set_record(d, lambda rows: rows[0].update(result="pass", date="2026-12-20", tester="X", measured="3 mm"))
    assert "validation.test_record" in failing(d)
    d = copy()
    os.makedirs(path(d, "evidence/T1"))
    open(path(d, "evidence/T1/photo.jpg"), "wb").write(b"\xff\xd8")
    set_record(d, lambda rows: rows[0].update(result="pass", date="2026-12-20", tester="X"))
    assert "validation.test_record" in failing(d)        # no measurement
    set_record(d, lambda rows: rows[0].update(measured="3 mm"))
    assert "validation.test_record" not in failing(d)


def test_test_ids_must_match_the_acceptance_tests():
    d = copy()
    set_record(d, lambda rows: rows.pop())
    assert "validation.test_record" in failing(d)


def test_an_unknown_result_fails():
    d = copy()
    set_record(d, lambda rows: rows[0].update(result="ok"))
    assert "validation.test_record" in failing(d)


def registered_rows(d, design="d"):
    return [{"design": design, "pack": u.split("/")[0], "revision": u.split("/")[1],
             "manifest_path": "packs/%s/manifest.json" % u, "manifest_sha256": G.manifest_sha256(p)}
            for u, p in G.revisions(d)]


def registration_failures(d, rows):
    r = G.run(d, registered=rows)
    return {x["unit"] for x in r.results if x["check"] == "design.registered" and not x["pass"]}


def test_registered_revisions_match_the_manifests():
    d = copy()
    assert registration_failures(d, registered_rows(d)) == set()


def test_an_edited_manifest_no_longer_matches_its_registration():
    d = copy()
    rows = registered_rows(d)
    edit_json(d, "manifest.json", lambda m: dict(m, title=m["title"] + " (edited)"))
    assert registration_failures(d, rows) == {UNIT}


def test_an_unregistered_or_missing_revision_fails():
    d = copy()
    rows = [x for x in registered_rows(d) if "%s/%s" % (x["pack"], x["revision"]) != UNIT]
    rows.append(dict(rows[0], revision="Z", manifest_path="packs/%s/Z/manifest.json" % rows[0]["pack"]))
    assert registration_failures(d, rows) == {UNIT, "%s/Z" % rows[0]["pack"]}


def test_a_superseded_revision_need_not_be_in_the_repository():
    d = copy()
    rows = registered_rows(d)
    rows.append(dict(rows[0], revision="Z", status="superseded",
                     manifest_path="packs/%s/Z/manifest.json" % rows[0]["pack"]))
    assert registration_failures(d, rows) == set()



DRAFT_02 = "AC-BP-CH/B"  # a draft on manifest schema 0.2, which has missing deliverables


def declare_missing(d, files, keys, reason="the calculations stage is not accepted yet", unit=DRAFT_02):
    for f in files:
        os.remove(path(d, f, unit))

    def fn(m):
        for k in keys:
            m["deliverables"][k] = {"missing": reason}
        m["status"]["blockers"] = m["status"].get("blockers", []) + [reason]
        return m
    edit_json(d, "manifest.json", fn, unit)


def test_a_draft_may_declare_its_calculations_and_tests_missing():
    d = copy()
    declare_missing(d, ["engineering/calculations/results.json", "commissioning/test-record.csv"],
                    ["calculations", "commissioning", "validation"])
    assert failing(d, DRAFT_02) == set()


def test_a_missing_results_file_that_is_not_declared_fails():
    d = copy()
    os.remove(path(d, "engineering/calculations/results.json", DRAFT_02))
    assert "files.readable" in failing(d, DRAFT_02)


def test_a_missing_test_record_that_is_not_declared_fails():
    d = copy()
    os.remove(path(d, "commissioning/test-record.csv", DRAFT_02))
    assert "files.readable" in failing(d, DRAFT_02)

def test_own_checks_run_on_what_the_download_holds():
    """Independent audit 2026-12-28: a revision's own check and tests run on a copy of
    its download. A check that reads a file outside the revision passes in the repository
    and fails there."""
    import hashlib
    d = copy()
    left = lambda: {x for x in os.listdir(tempfile.gettempdir()) if x.startswith(("acdr-test-", "ac-own-"))}
    before = left()
    r = G.run(d, only={"AC-BP-DR/B"}, own_only=True)
    assert left() == before, "the pack's tests leave their copies behind"
    assert {x["check"]: x["pass"] for x in r.results} == {"own.download": True, "own.check": True,
                                                          "own.tests": True}
    unit = "AC-BP-DR/B"
    edit(d, "tools/check.py", lambda s: s.replace('os.path.join(pack, "research", "G-01-adopt-screen.md")',
                                                  'os.path.join(pack, "..", "research", "G-01-adopt-screen.md")'),
         unit)
    with open(path(d, "tools/check.py", unit), "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    edit_json(d, "manifest.json", lambda m: {**m, "files": [
        {**f, "sha256": sha} if f["path"] == "tools/check.py" else f for f in m["files"]]}, unit)
    assert os.path.isfile(os.path.join(d, "AC-BP-DR", "research", "G-01-adopt-screen.md"))
    got = {x["check"]: x for x in G.run(d, only={unit}, own_only=True).results}
    assert got["own.download"]["pass"] and not got["own.check"]["pass"]
    assert "research.ac_holdings_first" in got["own.check"]["detail"]


def test_canonical_bom_and_price_summary_pass():
    d = copy()
    assert not {"contract.bom", "contract.pricing"} & failing(d)


def test_crosscut_sled_bom_shape_and_price_count_are_caught():
    d = copy()
    unit = "AC-BP-CS/A"
    assert not {"contract.bom", "contract.pricing"} & failing(d, unit)
    edit(d, "materials/bom.csv", lambda text: text.replace("description", "old_description", 1), unit)
    edit_json(d, "manifest.json", lambda m: {**m, "cost": {**m["cost"], "unknown_items": ["all"]}}, unit)
    failed = failing(d, unit)
    assert {"contract.bom", "contract.pricing"} <= failed


if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_") and callable(f):
            try:
                f()
                print("ok   ", n)
            except AssertionError as e:
                fails += 1
                print("FAIL ", n, e)
    sys.exit(1 if fails else 0)
