"""What code settles before a review: python3 -m pytest packs/tests/test_review_report.py"""
import hashlib
import importlib.util
import json
import os

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("review_report", os.path.join(HERE, "review_report.py"))
rr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rr)

CALC = '''import os
if __name__ == "__main__":
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.md"), "w") as f:
        f.write("%s")
'''


@pytest.fixture
def pack(tmp_path, monkeypatch):
    folder = tmp_path / "packs" / "AC-BP-XX" / "A"
    calc = folder / "engineering" / "calculations"
    calc.mkdir(parents=True)
    (folder / "README.md").write_text("a thing")
    (calc / "calc.py").write_text(CALC % "42 N")
    (calc / "results.md").write_text("42 N")

    def manifest():
        files = [{"path": str(p.relative_to(folder)).replace(os.sep, "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                 for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "manifest.json"]
        (folder / "manifest.json").write_text(json.dumps({"files": files}))
    manifest()
    folder_run = rr._run
    monkeypatch.setattr(rr, "_run", lambda *a, **k: (0, ["PASS: 1 pack revisions"]) if a[0] == rr.CHECKS else folder_run(*a, **k))
    return folder, manifest


def test_a_sound_pack_passes_and_names_what_is_not_attached(pack):
    ok, text = rr.report(str(pack[0]), ["README.md"], execute=True)
    assert ok and "all 3 files" in text and "results.md come out identical" in text
    assert "NOT ATTACHED" in text and "engineering/calculations/results.md (4 bytes)" in text
    assert "README.md (" not in text and "FAILS" not in text


def test_a_changed_and_a_missing_file_fail(pack):
    (pack[0] / "README.md").write_text("another thing")
    (pack[0] / "engineering" / "calculations" / "results.md").unlink()
    ok, text = rr.report(str(pack[0]))
    assert not ok and "README.md differs from the manifest" in text and "results.md is missing" in text


def test_results_that_do_not_come_out_again_fail(pack):
    (pack[0] / "engineering" / "calculations" / "results.md").write_text("41 N")
    pack[1]()
    ok, text = rr.report(str(pack[0]), execute=True)
    assert not ok and "results.md differs" in text
    assert (pack[0] / "engineering" / "calculations" / "results.md").read_text() == "41 N"  # the pack itself is untouched


def test_the_packs_own_code_runs_only_when_asked(pack):
    (pack[0] / "engineering" / "calculations" / "results.md").write_text("41 N")
    pack[1]()
    ok, text = rr.report(str(pack[0]))
    assert ok and "calc.py" not in text


def test_a_calc_that_only_prints_is_not_a_failure(pack):
    (pack[0] / "engineering" / "calculations" / "calc.py").write_text('if __name__ == "__main__":\n    print("42 N")\n')
    pack[1]()
    ok, text = rr.report(str(pack[0]), execute=True)
    assert ok and "run again" not in text


def test_a_calc_that_stops_is_a_failure(pack):
    (pack[0] / "engineering" / "calculations" / "calc.py").write_text('if __name__ == "__main__":\n    raise SystemExit(3)\n')
    pack[1]()
    ok, text = rr.report(str(pack[0]), execute=True)
    assert not ok and "calc.py run again" in text
