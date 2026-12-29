"""The stage checks a pack draft's worker runs before returning (app/stagecheck.py), and the draft
instructions that ask for them (maintainer 2026-12-28)."""
import hashlib
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "app"))
import packs  # noqa: E402
import stagecheck as S  # noqa: E402

PACK, REV = "AC-BP-XX", "A"
ROWS = "\n".join(f"| {q} | stated |" for q in S.REQUIREMENTS)
BASIS = f"# Thing: design basis\n\n{PACK} revision {REV}\n\n## Requirements\n\n| Requirement | Value |\n|---|---|\n{ROWS}\n\n## Parameters\n"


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
    folder = put(tmp_path, {"design-basis.md": BASIS, "design/parameters.json": '{"height": {"value": 900, "unit": "mm", "source": "drawing"}}',
                            "sources/sources.md": "# Sources\n", "ATTRIBUTION.md": "# Attribution\n"})
    r = S.run(folder, PACK, REV, "basis")
    assert not r.failed, r.lines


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


def calc_files(sha_of, passes=True, code="import sys\nsys.exit(0)\n"):
    results = {"pack": PACK, "revision": REV, "parameters_sha256_12": sha_of,
               "checks": [{"id": "C1", "what": "bending", "value": 5, "limit": 10, "unit": "MPa", "pass": passes}]}
    return {"design/parameters.json": '{"span": 900}\n',
            "engineering/calculations/calc.py": code,
            "engineering/calculations/results.json": json.dumps(results),
            "engineering/calculations/results.md": f"# Results\n\n{PACK} revision {REV}\n",
            "engineering/risk-assessment.md": "# Risks\n"}


def test_calculations_run_calc_py_and_tie_results_to_the_parameters(tmp_path):
    sha = hashlib.sha256(b'{"span": 900}\n').hexdigest()[:12]
    ok = S.run(put(tmp_path / "ok", calc_files(sha)), PACK, REV, "calculations")
    assert not ok.failed, ok.lines
    stale = S.run(put(tmp_path / "stale", calc_files("0" * 12)), PACK, REV, "calculations")
    assert stale.failed and "parameters_sha256_12" in "\n".join(stale.lines)
    broken = S.run(put(tmp_path / "broken", calc_files(sha, code="raise SystemExit(3)\n")), PACK, REV, "calculations")
    assert broken.failed and "exit status 3" in "\n".join(broken.lines)
    # A check that does not pass is the design's problem, said in 'gaps', not the files'.
    failing = S.run(put(tmp_path / "failing", calc_files(sha, passes=False)), PACK, REV, "calculations")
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
               PACK, REV, "build")
    assert not ok.failed, ok.lines
    bad = S.run(put(tmp_path / "bad", {**files, "commissioning/test-record.csv": f"{head}\nT1,,,A,,,,pass,\n"}),
                PACK, REV, "build")
    text = "\n".join(bad.lines)
    assert bad.failed and "T2" in text and "nobody has tested it" in text


def test_every_stage_carries_the_checks_and_the_basis_leaves_strength_to_the_calculations():
    def request(stage, **kw):
        return packs.DraftRequest(project_id=None, pack_id="AC-BP-HP", revision="A", stage=stage,
                                  title="Afridev hand pump", requested_by="maintainer (test)",
                                  brief={"design": {"code": "afridev-hand-pump"}},
                                  template={packs.STAGES[stage][0]: "x"}, **kw)
    basis = packs.draft_input(request("basis"))
    assert set(basis["tools"]) == {"stagecheck.py"}
    assert "from packdata import" not in basis["tools"]["stagecheck.py"]
    compile(basis["tools"]["stagecheck.py"], "stagecheck.py", "exec")
    assert "python3 stagecheck.py <folder> AC-BP-HP A basis" in basis["instructions"]
    assert "does not check strength, stiffness or stability" in basis["instructions"]
    assert "with python3 and copy the printed value" in basis["instructions"]
    calc = packs.draft_input(request("calculations"))
    assert "does not check strength" not in calc["instructions"]
    assert "python3 stagecheck.py <folder> AC-BP-HP A calculations" in calc["instructions"]
    assert set(packs.draft_input(request("model"))["tools"]) == {"stagecheck.py", "model.py", "MODEL-GUIDE.md"}


def test_the_script_runs_from_the_command_line(tmp_path, capsys):
    folder = put(tmp_path, {"design-basis.md": BASIS})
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
