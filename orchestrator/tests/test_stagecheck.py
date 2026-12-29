"""The stage checks a pack draft's worker runs before returning (app/stagecheck.py), and the draft
instructions that ask for them (maintainer 2026-12-28)."""
import base64
import io
import json
import os
import pathlib
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "app"))
import packs  # noqa: E402
import stagecheck as S  # noqa: E402

PACK, REV = "AC-BP-XX", "A"
ROWS = "\n".join(f"| {q} | stated |" for q in S.REQUIREMENTS)
BASIS = f"# Thing: design basis\n\n{PACK} revision {REV}\n\n## Requirements\n\n| Requirement | Value |\n|---|---|\n{ROWS}\n\n## Parameters\n"


def _v(value, unit="mm"):
    return {"value": value, "unit": unit, "source": "the plan, sheet 1"}


PARAMS = {"height": _v(900), "reference": {
    "design": _v("Farm shelf, plan 5", "-"), "source": _v("https://example.org/plan5", "-"), "licence": _v("public domain", "-"),
    "height": _v(914), "width": _v(1220), "depth": _v(305)}}


def put(folder, files):
    for path, text in files.items():
        f = folder / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return str(folder)


def lines(r, kind):
    return [x for x in r.lines if x.startswith(kind)]


def test_the_checks_are_the_pipelines():
    assert S.STAGES == packs.STAGES
    assert S.REQUIREMENTS == packs.REQUIREMENT_ROWS
    assert ",".join(S.TEST_RECORD_COLUMNS) == packs.TEST_RECORD_HEADER


def test_a_basis_passes_with_every_requirement_and_its_revision_stated(tmp_path):
    folder = put(tmp_path, {"design-basis.md": BASIS, "design/parameters.json": json.dumps(PARAMS),
                            "sources/sources.md": f"# Sources\n\n{PACK} revision {REV}\n",
                            "ATTRIBUTION.md": f"# Attribution\n\n{PACK} revision {REV}\n"})
    r = S.run(folder, PACK, REV, "basis")
    assert not r.failed, r.lines


def test_a_basis_starts_from_an_existing_design_with_its_dimensions(tmp_path):
    files = {"design-basis.md": BASIS, "sources/sources.md": f"# Sources\n\n{PACK} revision {REV}\n",
             "ATTRIBUTION.md": f"# Attribution\n\n{PACK} revision {REV}\n"}
    none = S.run(put(tmp_path / "none", {**files, "design/parameters.json": json.dumps({"height": PARAMS["height"]})}),
                 PACK, REV, "basis")
    assert none.failed and "name the existing design" in "\n".join(none.lines)
    two = {**PARAMS, "reference": {k: v for k, v in PARAMS["reference"].items() if k != "depth"}}
    few = S.run(put(tmp_path / "few", {**files, "design/parameters.json": json.dumps(two)}), PACK, REV, "basis")
    assert few.failed and "holds 2 published dimensions" in "\n".join(few.lines)


def test_a_basis_fails_on_a_missing_row_another_revision_and_bad_json(tmp_path):
    folder = put(tmp_path, {
        "design-basis.md": BASIS.replace("| Duty cycle | stated |\n", "").replace(f"{PACK} revision {REV}",
                                                                                 f"as {PACK} revision B"),
        "design/parameters.json": "{", "sources/sources.md": "# Sources\n"})
    r = S.run(folder, PACK, REV, "basis")
    assert r.failed
    text = "\n".join(r.lines)
    assert "'Duty cycle' missing" in text
    assert f"does not state '{PACK} revision {REV}'" in text and f"names {PACK} revision B" in text
    assert "parameters.json is not JSON" in text
    assert lines(r, "NOTE files") and "ATTRIBUTION.md" in lines(r, "NOTE files")[0]


SHEET = {"format": "ac-pack-calc/1", "constants": {"most": {"value": 500, "unit": "N", "source": "the basis"}}, "values": [
    {"id": "load", "what": "load on the shelf", "expr": "=span * 0.5", "unit": "N", "basis": "0.5 N for each mm of span"}],
    "checks": [{"id": "C1", "what": "shelf load", "covers": "shelf overload", "value": "=load", "limit": "=most", "sense": "max",
                "unit": "N"}], "assumptions": []}


def test_calculations_are_worked_out_by_code(tmp_path):
    def sheet(folder, change=lambda s: None):
        s = json.loads(json.dumps(SHEET))
        change(s)
        return S.run(put(tmp_path / folder, {
            "design/parameters.json": '{"span": {"value": 900, "unit": "mm", "source": "plan"}}\n',
            "engineering/calculations/checks.json": json.dumps(s)}), PACK, REV, "calculations")
    ok = sheet("ok")
    assert not ok.failed, ok.lines
    unknown = sheet("unknown", lambda s: s["values"][0].update(expr="=width * 0.5"))
    assert unknown.failed and "width" in "\n".join(unknown.lines)
    # A check that does not pass is the design's problem, said in 'gaps', not the files'.
    failing = sheet("failing", lambda s: s["constants"]["most"].update(value=400))
    assert not failing.failed and "C1" in lines(failing, "NOTE calculations.failing")[0]


def test_costs_name_how_each_price_matches(tmp_path):
    bad = S.run(put(tmp_path, {"materials/prices.csv": "line,price,match\nT1,4.5,specified\nS1,2,close enough\n"}),
                PACK, REV, "costs")
    assert bad.failed and "close enough" in "\n".join(bad.lines)


def test_build_tests_agree_and_none_is_marked_done(tmp_path):
    head = packs.TEST_RECORD_HEADER
    files = {"commissioning/acceptance-tests.md": f"# Tests\n\n{PACK} revision {REV}\n\n| Test | Method |\n|---|---|\n"
                                                  "| T1 | load |\n| T2 | level |\n",
             "construction/instructions.md": f"# Build\n\n{PACK} revision {REV}\n"}
    ok = S.run(put(tmp_path / "ok", {**files, "commissioning/test-record.csv": f"{head}\nT1,,,A,,,,,\nT2,,,A,,,,,\n"}),
               PACK, REV, "tests")
    assert not ok.failed, ok.lines
    bad = S.run(put(tmp_path / "bad", {**files, "commissioning/test-record.csv": f"{head}\nT1,,,A,,,,pass,\n"}),
                PACK, REV, "tests")
    text = "\n".join(bad.lines)
    assert bad.failed and "T2" in text and "nobody has tested it" in text


def test_every_stage_carries_the_checks_and_the_basis_leaves_strength_to_the_calculations():
    def names(payload):
        return set(zipfile.ZipFile(io.BytesIO(base64.b64decode(payload["toolbox"]))).namelist())

    def request(stage, **kw):
        return packs.DraftRequest(project_id=None, pack_id="AC-BP-HP", revision="A", stage=stage,
                                  title="Afridev hand pump", requested_by="maintainer (test)",
                                  brief={"design": {"code": "afridev-hand-pump"}},
                                  template={packs.STAGES[stage][0]: "x"}, **kw)
    basis = packs.draft_input(request("basis"))
    assert "tools" not in basis and names(basis) >= {"tools/stagecheck.py", "tools/packdata.py"}
    assert "python3 tools/stagecheck.py pack AC-BP-HP A basis" in basis["instructions"]
    assert "does not check strength, stiffness or stability" in basis["instructions"]
    assert "never do arithmetic by hand" in basis["instructions"]
    calc = packs.draft_input(request("calculations"))
    assert "does not check strength" not in calc["instructions"]
    assert "python3 tools/stagecheck.py pack AC-BP-HP A calculations" in calc["instructions"]
    assert "tools/MODEL-GUIDE.md" in names(packs.draft_input(request("model")))


def test_the_script_runs_from_the_command_line(tmp_path, capsys):
    folder = put(tmp_path, {"design-basis.md": BASIS, "design/parameters.json": json.dumps(PARAMS)})
    assert S.main(["stagecheck.py", folder, PACK, REV, "basis"]) == 0
    assert "ok   contract.requirements" in capsys.readouterr().out
    assert S.main(["stagecheck.py", folder, PACK, REV, "nonsense"]) == 2
    assert os.path.basename(S.__file__) == "stagecheck.py"


def test_a_brief_keeps_the_failure_modes_before_the_findings():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "draft_job", pathlib.Path(__file__).resolve().parents[1] / "ops" / "packs" / "draft_job.py")
    dj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dj)
    block = {"findings": [{"id": n, "finding": "x" * 1000} for n in range(20)],
             "failure_modes": ["The stand tips when the roller is set high."]}
    got = dj._trimmed(block)
    assert got["failure_modes"] == block["failure_modes"]
    assert 0 < len(got["findings"]) < 20 and got["findings_left_out"] == 20 - len(got["findings"])
    lean = dj._lean({"id": 1, "job_id": 9, "finding": "f", "sources_read": ["a", "b", "c", "d"]})
    assert lean == {"id": 1, "finding": "f", "sources_read": ["a", "b", "and 2 more"]}
