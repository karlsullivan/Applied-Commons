"""The numbers of an engineering pack are worked out by code (maintainer 2026-12-29): the calculation
sheet (app/packcalc.py), the tables and value marks (app/packfill.py), the toolbox a drafting job
carries, and a review finding's own arithmetic (app/packs.py)."""
import base64
import io
import json
import pathlib
import subprocess
import sys
import zipfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import packcalc as C  # noqa: E402
import packdata  # noqa: E402
import packfill as F  # noqa: E402
import packs  # noqa: E402
import stagecheck  # noqa: E402

PACK, REV = "AC-BP-XX", "A"
SHELF = {"shelf": {k: {"value": v, "unit": "mm", "source": "plan"} for k, v in (("width", 300), ("thickness", 18), ("span", 700))},
         "duty": {"load": {"value": 400, "unit": "N", "source": "basis"}}}
PARTS = ("item,qty,name,material,stock,shape,length_mm,width_mm,thickness_mm,instances\n"
         "P01,2,Side,plywood,PLY18,box,900,300,18,a b\nP02,3,Shelf,plywood,PLY18,box,700,300,18,c d e\n"
         "P03,4,Bolt,steel,M8,cylinder,60,8,8,f\n")
STOCK = {"format": "ac-pack-stock/1", "kerf_mm": 3, "stocks": [
    {"item": "PLY18", "kind": "sheet", "length_mm": 1525, "width_mm": 1525, "trim_mm": 5, "parts": ["P01", "P02"]}],
    "not_cut": {"P03": "a bought bolt"}}


def bom(qty="1"):
    row = dict.fromkeys(packdata.HEADERS[packdata.BOM], "")
    row.update(line="1", item="PLY18", parts="P01 P02", description="Plywood", qty_required="1", unit_required="sheet",
               purchase_qty=qty, purchase_unit="sheet", make_buy_reuse="buy")
    return F._csv(packdata.HEADERS[packdata.BOM], [row])


def sheet(change=lambda s: None):
    s = json.loads(C.example())
    change(s)
    return s


@pytest.mark.skipif(not (ROOT.parent / "calc").is_dir(), reason="the library is not beside orchestrator/")
def test_the_app_and_the_library_hold_the_same_methods():
    lib, copy = ROOT.parent / "calc" / "accalc", ROOT / "app" / "accalc"
    names = sorted(p.name for p in lib.glob("*.py"))
    assert names == sorted(p.name for p in copy.glob("*.py"))
    assert [n for n in names if (lib / n).read_bytes() != (copy / n).read_bytes()] == []


def test_the_image_holds_every_tool():
    copied = (ROOT / "app" / "Dockerfile").read_text()
    for name in ("packcalc.py", "packfill.py", "packmodel.py", "packdata.py", "stagecheck.py", "accalc"):
        assert name in copied, name


def test_the_guides_example_is_worked_out():
    res = C.resolve(SHELF, sheet())
    assert res["errors"] == []
    [c] = res["checks"]
    # By hand: Q = 1.5 x 400 = 600 N, M = Q L / 8 = 52 500 N mm, W = 300 x 18^2 / 6 = 16 200 mm3.
    assert c["value"] == pytest.approx(52_500 / 16_200) and c["pass"]


@pytest.mark.parametrize("change,said", [
    (lambda s: s["values"][2]["notes"].clear(), "E"),  # a typed number without its source
    (lambda s: s["values"][0].update(expr="=gamma_Q * duty.weight"), "duty.weight"),
    (lambda s: s["values"][1].update(method="timber.nothing"), "timber.nothing"),
    (lambda s: s["checks"][0].update(value="=gamma_Q", limit="=gamma_Q"), "C1"),  # cannot fail
    (lambda s: s["values"][0].update(expr="=__import__('os').getpid()"), "Q_d"),
])
def test_a_sheet_is_refused_for_what_nobody_could_check(change, said):
    errors = C.resolve(SHELF, sheet(change))["errors"]
    assert errors and said in " ".join(errors)


def test_results_follow_a_changed_parameter_and_a_failing_check_is_kept():
    weak = json.loads(json.dumps(SHELF))
    weak["duty"]["load"]["value"] = 40_000
    res, files = C.derive(json.dumps(weak), json.dumps(sheet()), None, PACK, REV)
    assert res["errors"] == [] and [c["pass"] for c in json.loads(files[C.RESULTS])["checks"]] == [False]
    assert f"{PACK} revision {REV}" in files[C.REPORT]


def test_the_cut_list_and_stock_plan_come_from_the_parts():
    made, errors = F.cut_files(PARTS, json.dumps(STOCK), bom())
    assert errors == []
    assert [(r["part"], r["qty"]) for r in F.rows_of(made[F.CUT])] == [("P01", "2"), ("P02", "3")]
    assert len(F.rows_of(made[F.PLAN])) == 1 and packdata.validate(made) == []
    assert "in no stock" in " ".join(F.cut_files(PARTS, json.dumps({**STOCK, "not_cut": {}}), bom())[1])
    short = PARTS.replace("P01,2,", "P01,12,")
    assert "the stock plan needs" in " ".join(F.cut_files(short, json.dumps(STOCK), bom())[1])


def test_value_marks_take_the_packs_numbers():
    files = {"design/parameters.json": json.dumps(SHELF), C.SHEET: json.dumps(sheet()), F.PARTS: PARTS,
             "README.md": "Holds {{p.duty.load}} N; bending {{c.C1.value|1}} {{c.C1.unit}}; side {{part.P01.length_mm}} mm."}
    out, errors = F.fill_folder(files, PACK, REV)
    assert errors == [] and out["README.md"] == "Holds 400 N; bending 3.2 N/mm2; side 900 mm."
    assert F.missing_marks({"README.md": "{{p.duty.weight}}"}, files) == ["README.md: no value {{p.duty.weight}}"]
    held = F.marks(files)
    assert F.typed_values("README.md", "a load of 400 N, a 5 mm drill", held) == ["README.md: '400 N' is {{p.duty.load}}"]


def test_the_final_check_names_what_disagrees():
    files = {"design/parameters.json": json.dumps(SHELF), F.PARTS: PARTS,
             "commissioning/acceptance-tests.md": "| T1 | load |\n",
             "construction/instructions.md": "Screw P01 to P09, then do test T4. Leave it TODO.",
             "README.md": "It weighs 13 kg."}
    must, look = F.qc(files, PACK, REV)
    must, look = "\n".join(must), "\n".join(look)
    for said in ("names part P09", "names test T4", "TODO", "never uses: P02 Shelf"):
        assert said in must, said
    assert "13 kg" in look and "P03 Bolt" in look and "P03" not in must


def request(stage, **kw):
    return packs.draft_input(packs.DraftRequest(
        project_id=None, pack_id=PACK, revision=REV, stage=stage, title="Shelf", requested_by="maintainer (test)",
        brief={"design": {"code": "shelf"}}, template={packs.STAGES[stage][0]: "x"}, **kw))


def test_a_job_unpacks_to_a_folder_its_checks_run_in(tmp_path):
    """The command the instructions give, then the worker's own run, as a worker would do them."""
    payload = request("calculations", earlier={"design/parameters.json": json.dumps(SHELF)})
    (tmp_path / "in.json").write_text(json.dumps({"input": payload}))
    text = payload["instructions"]
    code = text[text.index('python3 -c "') + 12:].split('" .')[0].replace("<input file>", "in.json")
    run = lambda *a: subprocess.run([sys.executable, *a], cwd=tmp_path, capture_output=True, text=True)  # noqa: E731
    assert run("-c", code).returncode == 0
    (tmp_path / "pack/engineering/calculations").mkdir(parents=True)
    (tmp_path / "pack" / C.SHEET).write_text(C.example())
    done = run("tools/stagecheck.py", "pack", PACK, REV, "calculations")
    assert done.returncode == 0 and "ok   numbers.derived" in done.stdout, done.stdout + done.stderr
    assert "timber.simple_beam" in run("tools/packcalc.py", "--methods", "beam").stdout
    got = packs.validate_draft(payload, {"summary": "The shelf's calculations.", "files": {C.SHEET: C.example()}, "gaps": []})
    assert got["derived"] == [C.RESULTS, C.REPORT] and got["calculations"] == {"checks": 1, "failing": []}


def test_results_the_worker_typed_are_replaced_by_the_worked_out_ones():
    payload = request("calculations", earlier={"design/parameters.json": json.dumps(SHELF)})
    got = packs.validate_draft(payload, {"summary": "Results by hand.", "gaps": [],
                                         "files": {C.SHEET: C.example(), C.RESULTS: "{}"}})
    assert json.loads(got["files"][C.RESULTS])["checks"][0]["id"] == "C1"


def test_a_basis_without_an_existing_design_is_refused_and_an_older_job_is_not():
    payload = request("basis")
    out = {"summary": "A new kind of shelf.", "files": {"design/parameters.json": json.dumps(SHELF)}, "gaps": []}
    with pytest.raises(ValueError, match="existing design this one adapts"):
        packs.validate_draft(payload, out)
    dims = {k: {"value": v, "unit": "mm", "source": "sheet 1"} for k, v in (("height", 914), ("width", 1220), ("depth", 305))}
    words = {k: {"value": v, "unit": "-", "source": "sheet 1"} for k, v in (
        ("design", "Farm shelf"), ("source", "https://example.org/plan"), ("licence", "public domain"))}
    ok = {**out, "files": {"design/parameters.json": json.dumps({**SHELF, "reference": {**words, **dims}})}}
    assert packs.validate_draft(payload, ok)["files"]
    # Queued before the change: its instructions never asked for a reference.
    assert packs.validate_draft({k: v for k, v in payload.items() if k != "numbers"}, out)["files"]


def test_prices_return_without_the_bom_and_code_fills_it(tmp_path):
    head = packdata.HEADERS[packdata.PRICES]
    def prices(item):
        return F._csv(head, [{**dict.fromkeys(head, ""), "item": item, "description": "Plywood", "purchase_unit": "sheet",
                              "unit_price_eur": "73.11", "vat": "yes", "price_date": "2026-12-10", "supplier": "Yard",
                              "source": "https://example.org", "region": "EU", "match": "specified"}])
    payload = request("costs", earlier={packdata.BOM: bom("2")})
    got = packs.validate_draft(payload, {"summary": "The prices found.", "files": {packdata.PRICES: prices("PLY18")}, "gaps": []})
    assert F.rows_of(got["files"][packdata.BOM])[0]["line_total_eur"] == "146.22"
    with pytest.raises(ValueError, match="item codes must match"):
        packs.validate_draft(payload, {"summary": "The prices found.", "files": {packdata.PRICES: prices("PLY9")}, "gaps": []})
    (tmp_path / "materials").mkdir()
    (tmp_path / packdata.BOM).write_text(bom("2"))
    for item, failed in (("PLY18", False), ("PLY9", True)):
        (tmp_path / packdata.PRICES).write_text(prices(item))
        r = stagecheck.run(str(tmp_path), PACK, REV, "costs")
        assert r.failed is failed, r.lines


@pytest.mark.parametrize("calculation,severity", [
    ({"expression": "1.5 * 400 * 700 / 8", "result": 52_500}, "major"),
    ({"expression": "1.5 * 400 * 700 / 8", "result": 105_000}, "note"),
    ({"expression": "M / W", "result": 3}, "major"),  # cannot be worked out: says nothing about the finding
    ({"expression": "", "result": 0}, "major"),
])
def test_a_finding_whose_own_sum_does_not_come_out_is_a_note(calculation, severity):
    f = packs.PackReviewResult.model_validate({"summary": "One finding about the shelf.", "review": {
        "recommendation": "revise", "summary": "One finding about the shelf.", "checked": [], "unchecked": [],
        "findings": [{"area": "calculations", "severity": "major", "file": "engineering/calculations/checks.json",
                      "location": "C1", "issue": "The shelf breaks.", "suggestion": "Use a thicker board.",
                      "source_url": None, "calculation": calculation}]}}).review.findings[0]
    assert f.severity == severity


def test_a_toolbox_is_the_same_for_every_job_of_a_version():
    a, b = request("basis")["toolbox"], request("readme")["toolbox"]
    assert a == b and len(zipfile.ZipFile(io.BytesIO(base64.b64decode(a))).namelist()) > 10
