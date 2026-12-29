"""Engineering data shared by the standalone worker, API, exporter and site."""
import base64
import io
import runpy
import zipfile
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "orchestrator/app"), str(ROOT / "orchestrator/ops/packs")]
import packdata as p
import packs
import export_draft


def csv_file(path, *rows):
    return ",".join(p.HEADERS[path]) + "\n" + "".join(row + "\n" for row in rows)


ITEM = "1,T1,P01,Spruce,2,m,3,m,,,,,,buy,"
MATERIALS = {p.BOM: csv_file(p.BOM, ITEM), p.CUT: csv_file(p.CUT),
             p.STOCK: csv_file(p.STOCK), p.TOOLS: csv_file(p.TOOLS, "Saw,Cutting,yes,,")}
UNPRICED = csv_file(p.PRICES, "T1,Spruce,m,,,,,,,,,Quote pending")


def test_generated_templates_and_worker_are_self_contained(tmp_path):
    request = packs.DraftRequest(project_id=None, pack_id="AC-BP-HP", revision="A", stage="materials",
                                 title="Pump", requested_by="maintainer (test)", brief={"design": {"code": "pump"}},
                                 template={p.BOM: "item,qty\nT1,1\n"})
    payload = packs.draft_input(request)
    assert payload["template"][p.BOM] == csv_file(p.BOM)
    assert p.VERSION in payload["instructions"]
    zipfile.ZipFile(io.BytesIO(base64.b64decode(payload["toolbox"]))).extract("tools/packdata.py", tmp_path)
    ns = runpy.run_path(str(tmp_path / "tools/packdata.py"))
    assert ns["validate"](MATERIALS, stage="materials") == []
    assert ns["validate"]({**MATERIALS, p.BOM: "item,qty\nP1,1"}, stage="materials")
    with pytest.raises(ValueError, match="columns must be"):
        packs.validate_draft(payload, {"files": {p.BOM: "item,qty\nP1,1"}, "summary": "test invalid header"})


@pytest.mark.parametrize("path,row", [
    (p.BOM, ITEM.replace(",2,", ",-2,")), (p.BOM, ITEM + ",extra"),
    (p.TOOLS, "Saw,Cutting,maybe,,"), (p.STOCK, "Board,1,900,P01,800,0,-1"),
    (p.CUT, "P01,Wall,C24,1.2,500,60,19,600,1,"),
    (p.PRICES, "T1,Spruce,m,3,yes,2026-02-30,Seller,url,,EU,specified,"),
    (p.TESTS, "T1,,,,,,,pass,")])
def test_invalid_cells(path, row):
    assert p.table(path, csv_file(path, row))[1]


def test_price_identity_and_cost_stage():
    data = {p.BOM: MATERIALS[p.BOM], p.PRICES: UNPRICED}
    assert not p.validate(data, earlier=MATERIALS, stage="costs")
    assert p.validate({**data, p.PRICES: UNPRICED.replace("T1", "T2")})
    assert p.validate({**data, p.PRICES: UNPRICED.replace("Quote pending", "")})
    assert p.validate({**data, p.BOM: data[p.BOM].replace("Spruce", "Oak")}, earlier=MATERIALS, stage="costs")


def test_parameters_and_dimensions():
    assert not p.validate({p.PARAMS: '{"width":{"value":400,"unit":"mm","source":"plan"}}'})
    assert not p.validate({p.PARAMS: '{"seat":{"height":{"value":400,"unit":"mm","source":"plan"}}}'})
    assert p.validate({p.PARAMS: '{"width":{"value":400}}'})
    assert p.dimensions({"length": 1})
    assert not p.dimensions({"length": 1, "width": 2, "height": 3})


def test_legacy_exception_cannot_be_reused(tmp_path):
    unit = "AC-BP-CS/A"
    bad = {p.BOM: "item,qty\nP01,1\n"}
    (tmp_path / "materials").mkdir()
    (tmp_path / p.BOM).write_text(bad[p.BOM])
    (tmp_path / "legacy-data.json").write_text(json.dumps({unit: p.fingerprint(bad, {})}))
    export_draft.require_data(tmp_path, unit, tmp_path, {})
    with pytest.raises(SystemExit, match="engineering.data"):
        export_draft.require_data(tmp_path, "AC-BP-CS/B", tmp_path, {})
    with pytest.raises(SystemExit, match="columns must be"):
        export_draft.require_data(tmp_path, unit, tmp_path, {"engineering_data": p.VERSION})
    (tmp_path / p.BOM).write_text(bad[p.BOM].replace("P01", "P02"))
    with pytest.raises(SystemExit, match="engineering.data"):
        export_draft.require_data(tmp_path, unit, tmp_path, {})


def test_build_template_and_step_fields():
    assert p.templates([p.BUILD])[p.BUILD] == p.BUILD_TEMPLATE
    source = """## Skills needed
Sawing
## Before you start
Clamp stock.
## Steps
1. **Cut.** Saw the rail.
   Details: P01 | 500 mm
   Drawing: Rail on bench
   Check: Measure before drilling.
"""
    assert not p.assembly_steps(source, p.PREVIOUS_ASSEMBLY)[1]
    assert p.assembly_steps(source)[1]
    source = """## Skills needed
Sawing square ends.
## Before you start
Time: Estimated 20 minutes for one person
Assistance: One person with a clamped workpiece
Preparation: Clamp stock and wear eye protection.
## Steps
1. **Cut.** Saw the rail.
   Tools: Saw and square
   Details: P01 | 500 mm
   Drawing: Rail on bench
   Check: Compare length with the drawing tolerance.
   If outside limits: Replace an undersized rail.
"""
    rows, errors = p.assembly_steps(source)
    assert not errors and rows[0]["caption"] == "Rail on bench"
    for bad in (source.replace("1.", "2."), source.replace("Check:", "Note:"), p.BUILD_TEMPLATE):
        assert p.assembly_steps(bad)[1]
    assert rows[0]["tools"] == "Saw and square"
    assert rows[0]["correction"].startswith("Replace")
    for label in ("Time", "Assistance", "Preparation", "Tools", "Details", "Drawing", "Check", "If outside limits"):
        assert p.assembly_steps(source.replace(label + ":", "Omitted:"))[1]
    req = packs.DraftRequest(project_id=None, pack_id="AC-BP-HP", revision="A", stage="build",
                             title="Pump", requested_by="maintainer (test)", brief={"design": {"code": "pump"}},
                             template={p.BUILD: "legacy instructions"})
    payload = packs.draft_input(req)
    assert payload["template"][p.BUILD] == p.BUILD_TEMPLATE
    with pytest.raises(ValueError, match="Tools"):
        packs.validate_draft(payload, {"files": {p.BUILD: source.replace("Tools:", "Other:")}, "summary": "invalid build example"})
    assert packs.validate_draft(payload, {"files": {p.BUILD: source}, "summary": "valid build"})["files"][p.BUILD] == source
