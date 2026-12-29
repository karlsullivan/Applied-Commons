"""ops/packs/export_draft.py: a new revision carries the stages its review did not question, against a fake
AC API: no database or network."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ops" / "packs"))
import export_draft as ed  # noqa: E402

PACK = "AC-BP-QQ"
OLD = {
    "manifest.json": json.dumps({"deliverables": {
        "cad": ["design/cad/house.scad", "design/cad/house.stl"],
        "drawings": ["design/drawings/QQ-001.svg"],
        "assembly_views": ["construction/figures/step-1.svg"],
        "bom": "materials/bom.csv",
        "schematics": {"applicable": False, "rationale": "no electrical or fluid systems"},
        "okh": "okh.yml"}}),
    "design-basis.md": "# Design basis: AC-BP-QQ revision B\n",
    "design/parameters.json": "{\"span\": 1}\n",
    "design/cad/house.scad": "// AC-BP-QQ revision B\ncube(1);\n",
    "design/cad/house.stl": "solid house\nendsolid house\n",
    "design/drawings/QQ-001.svg": "<svg><text>AC-BP-QQ, revision B</text></svg>\n",
    "construction/figures/step-1.svg": "<svg/>\n",
    "construction/instructions.md": "# Instructions: AC-BP-QQ revision B\nSee AC-BP-WB revision B for the bench.\n",
    "commissioning/acceptance-tests.md": "# Tests\n",
    "commissioning/test-record.csv": "test,result\n",
    "materials/bom.csv": "item,qty,line_total_eur\nT1,2,10.00\n",
    "materials/prices.csv": "item,price\nT1,5.00\n",
    "economics/productive-economics.md": "# Economics\n",
    "engineering/calculations/calc.py": "print(1)\n",
    "engineering/calculations/results.json": "{\"pack\": \"AC-BP-QQ\", \"revision\": \"B\", \"checks\": []}\n",
    "engineering/calculations/accalc/timber.py": "x = 1\n",
    "engineering/review.md": "# Review record\n",
    "CHANGELOG.md": "# Change log\n",
    "evidence/README.md": "# Evidence\n",
    "okh.yml": "version: B\n",
    "pack.html": "<html>B</html>\n",
    "tools/build.py": "print(2)\n",
    "operation/operating-guide.md": "# Guide: AC-BP-QQ revision B\n",
}


def make(tmp, files):
    for path, text in files.items():
        f = tmp / PACK / "B" / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return tmp


def test_a_file_goes_with_the_stage_that_writes_it_or_whose_folder_holds_it():
    assert ed.carry_stage("design-basis.md") == "basis"
    assert ed.carry_stage("design/drawings/QQ-001.svg") == "model"
    assert ed.carry_stage("construction/figures/step-1.svg") == "build"
    assert ed.carry_stage("engineering/calculations/accalc/timber.py") == "calculations"
    assert ed.carry_stage("engineering/risk-assessment.md") == "calculations"
    assert ed.carry_stage("materials/prices.csv") == "costs"
    assert ed.carry_stage("materials/bom.csv") == "materials"
    for path in ("manifest.json", "CHANGELOG.md", "engineering/review.md", "okh.yml", "pack.html", "tools/build.py"):
        assert ed.carry_stage(path) is None


def test_carry_copies_only_the_carried_stages_and_names_the_new_revision(tmp_path):
    make(tmp_path, OLD)
    copied = ed.carry(str(tmp_path), PACK, "B", "C", ["model", "materials", "costs", "build", "operation"])
    new = tmp_path / PACK / "C"
    assert "design-basis.md" not in copied and "engineering/calculations/calc.py" not in copied
    assert not (new / "manifest.json").exists() and not (new / "okh.yml").exists() and not (new / "tools").exists()
    assert (new / "design/cad/house.scad").read_text() == "// AC-BP-QQ revision C\ncube(1);\n"
    assert "AC-BP-QQ, revision C" in (new / "design/drawings/QQ-001.svg").read_text()
    text = (new / "construction/instructions.md").read_text()
    assert "AC-BP-QQ revision C" in text and "AC-BP-WB revision B" in text  # another pack's revision stays
    assert (new / "materials/prices.csv").exists() and (new / "operation/operating-guide.md").exists()


def test_a_carried_test_record_moves_only_the_tests_not_done(tmp_path):
    make(tmp_path, dict(OLD, **{"commissioning/test-record.csv": (
        "test,date,tester,revision,as_built_changes,measured,predicted_or_limit,result,notes\n"
        "T1,,,B,,,within 10 mm,,\nT2,2026-12-20,KS,B,,8 mm,within 10 mm,pass,\nT3,,,B,,,<= 3.7 mm,not done,\n")}))
    ed.carry(str(tmp_path), PACK, "B", "C", ["build"])
    rows = (tmp_path / PACK / "C/commissioning/test-record.csv").read_text().splitlines()
    assert [r.split(",")[3] for r in rows[1:]] == ["C", "B", "C"]


def test_carried_calculations_say_the_new_revision(tmp_path):
    make(tmp_path, OLD)
    ed.carry(str(tmp_path), PACK, "B", "C", ["calculations"])
    res = json.loads((tmp_path / PACK / "C/engineering/calculations/results.json").read_text())
    assert res["revision"] == "C"
    assert (tmp_path / PACK / "C/engineering/calculations/accalc/timber.py").exists()


def test_the_missing_deliverables_a_carried_stage_fills_are_taken_from_the_earlier_manifest(tmp_path):
    make(tmp_path, OLD)
    stages = ["model", "materials", "costs", "build", "operation"]
    ed.carry(str(tmp_path), PACK, "B", "C", stages)
    folder = str(tmp_path / PACK / "C")
    d, _ = ed.deliverables(folder, {}, {})
    assert "missing" in d["cad"] and "missing" in d["assembly_views"]
    out = ed.carried_deliverables(d, json.loads(OLD["manifest.json"])["deliverables"], folder, stages)
    assert out["cad"] == ["design/cad/house.scad", "design/cad/house.stl"]
    assert out["assembly_views"] == ["construction/figures/step-1.svg"]
    assert out["schematics"] == {"applicable": False, "rationale": "no electrical or fluid systems"}
    assert "missing" in out["okh"]  # made at release, never carried
    assert "missing" in out["design_basis"]  # the basis is redrafted, not carried


def test_an_export_records_the_carried_stages_and_the_stages_still_to_draft(tmp_path, monkeypatch):
    make(tmp_path, {**OLD,
        "materials/bom.csv": "line,item,parts,description,qty_required,unit_required,purchase_qty,"
                             "purchase_unit,unit_price_eur,line_total_eur,vat,price_date,supplier,make_buy_reuse,notes\n"
                             "1,T1,P1,Board,2,m,2,m,5,10,yes,2026-01-02,Seller,buy,\n",
        "materials/prices.csv": "item,description,purchase_unit,unit_price_eur,vat,price_date,supplier,"
                                "source,stock_at_check,region,match,note\n"
                                "T1,Board,m,5,yes,2026-01-02,Seller,https://example.org,,EU,specified,\n",
        "commissioning/test-record.csv": "test,date,tester,revision,as_built_changes,measured,"
                                         "predicted_or_limit,result,notes\nT1,,,B,,,5 mm,,\n"})
    stages = ["model", "materials", "costs", "build", "operation"]
    ed.carry(str(tmp_path), PACK, "B", "C", stages)
    job = {"id": 3286, "status": "completed", "worker": "apollo-hermes", "completed_at": "2026-12-27T22:52:36",
           "input": {"format": "ac-pack-draft/1", "pack_id": PACK, "revision": "C", "stage": "basis"},
           "output": {"files": {"design-basis.md": "# Design basis: AC-BP-QQ revision C\n",
                                "design/parameters.json": "{\"span\": {\"value\": 2, \"unit\": \"mm\", \"source\": \"plan\"}}\n"}, "gaps": []}}
    graph = {"implementations": [{"code": "ac-bp-qq", "kind": "design", "primary_capability": "food-x"}]}
    monkeypatch.setattr(ed, "get", lambda api, path: job if path.startswith("/jobs/") else graph)
    monkeypatch.setattr(ed, "check", lambda *a: [])
    monkeypatch.setattr(sys, "argv", ["export_draft.py", "--packs", str(tmp_path), "--pack", PACK, "--revision", "C",
                                      "--design", "ac-bp-qq", "--title", "House", "--jobs", "3286",
                                      "--carried-from", "B", "--carried-stages", *stages])
    assert ed.main() == 0
    man = json.loads((tmp_path / PACK / "C/manifest.json").read_text())
    assert man["carried"] == {"from": "B", "stages": stages}
    assert man["status"]["stages_pending"] == ["calculations"]
    assert man["deliverables"]["cad"] == ["design/cad/house.scad", "design/cad/house.stl"]
    assert "missing" in man["deliverables"]["calculations"]
    assert any("carried unchanged from revision B" in x for x in man["status"]["limitations"])
    assert "Carried unchanged from revision B" in (tmp_path / PACK / "C/CHANGELOG.md").read_text()


def test_an_export_without_carried_stages_lists_every_stage_not_drafted(tmp_path, monkeypatch):
    job = {"id": 1, "status": "completed", "worker": "w", "completed_at": "2026-12-27T00:00:00",
           "input": {"format": "ac-pack-draft/1", "pack_id": PACK, "revision": "A", "stage": "basis"},
           "output": {"files": {"design-basis.md": "# Design basis: AC-BP-QQ revision A\n"}, "gaps": []}}
    graph = {"implementations": [{"code": "ac-bp-qq", "kind": "design"}]}
    monkeypatch.setattr(ed, "get", lambda api, path: job if path.startswith("/jobs/") else graph)
    monkeypatch.setattr(ed, "check", lambda *a: [])
    monkeypatch.setattr(sys, "argv", ["export_draft.py", "--packs", str(tmp_path), "--pack", PACK, "--revision", "A",
                                      "--design", "ac-bp-qq", "--title", "House", "--jobs", "1"])
    assert ed.main() == 0
    man = json.loads((tmp_path / PACK / "A/manifest.json").read_text())
    assert "carried" not in man
    assert man["status"]["stages_pending"] == ["model", "calculations", "materials", "costs", "build", "operation"]
