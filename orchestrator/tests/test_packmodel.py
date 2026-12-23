"""The pack model tool (app/packmodel.py): one geometry file, checked and turned into a
drawing, a CAD model and a parts list by ordinary arithmetic. No pack code is run."""
import copy
import json
import re

import packmodel as M

PARAMS = {
    "seat": {"height": {"value": 450, "unit": "mm", "source": "test"},
             "thickness": {"value": 45, "unit": "mm", "source": "test"}},
    "bench": {"length": {"value": 1500, "unit": "mm", "source": "test"}},
    "clamp": {"head_arm": {"value": 150, "unit": "mm", "source": "test"},
              "foot_arm": {"value": 230, "unit": "mm", "source": "test"},
              "lever_ratio": {"value": 1.53, "unit": "", "source": "test"}},
}


def example() -> dict:
    """The worked example printed in the guide the drafting worker reads."""
    return json.loads(M.example())


def test_the_guides_worked_example_works():
    res = M.resolve(PARAMS, example())
    assert res["errors"] == [] and res["warnings"] == []
    assert [c["id"] for c in res["checks"] if not c["pass"]] == []
    assert {p["id"] for p in res["parts"]} >= {"rail", "rail-m", "leg-rear-m", "seat", "arm", "pin"}
    assert res["envelope"]["size"][0] == 1500 and res["points"]["foot-bar"][2] == 128


def test_derived_files_are_the_same_every_time_and_name_the_revision():
    args = (json.dumps(PARAMS), json.dumps(example()), "AC-BP-HS", "A", "Shaving horse")
    res, files = M.derive(*args)
    assert files == M.derive(*args)[1]
    assert set(files) == {"design/model-report.md", "design/drawings/HS-001-general-arrangement.svg",
                          "design/cad/model.scad", "design/cad/model.stl", "design/parts.csv"}
    for path in ("design/drawings/HS-001-general-arrangement.svg", "design/cad/model.scad",
                 "design/model-report.md"):
        assert "AC-BP-HS revision A" in files[path], path
    assert files["design/cad/model.stl"].count("facet normal") == sum(
        sum(len(f) - 2 for f in p["faces"]) for p in res["parts"])
    assert 'id="view-side"' in files["design/drawings/HS-001-general-arrangement.svg"]


def test_identical_parts_share_a_line_of_the_parts_list():
    rows = M.parts_csv(M.resolve(PARAMS, example())).splitlines()
    assert rows[0].startswith("item,qty,name,material,stock,shape,length_mm")
    rail = next(r for r in rows if ",Rail," in r)
    assert rail.split(",")[1] == "2" and rail.endswith("rail rail-m") and ",1500,95,45," in rail
    legs = [r for r in rows if "leg" in r.split(",")[2]]
    assert [r.split(",")[1] for r in legs] == ["2", "2"]


def test_a_failing_check_is_reported_not_hidden():
    m = example()
    m["checks"].append({"id": "C9", "what": "the head is below the pivot", "expr": "=P.head.z < P.pivot.z"})
    res = M.resolve(PARAMS, m)
    assert M.summary(res)["failing"] == ["C9: the head is below the pivot"] and res["errors"] == []


def test_a_part_that_touches_nothing_is_found():
    m = example()
    m["parts"].append({"id": "shelf", "name": "Shelf", "shape": "box", "size": [200, 95, 45],
                       "at": [600, -47.5, 150]})
    assert M.resolve(PARAMS, m)["warnings"] == ["shelf touches no other part and does not stand on the floor"]


def test_boxes_sharing_space_are_found_unless_they_are_a_joint():
    m = example()
    m["parts"].append({"id": "block", "name": "Block", "shape": "box", "size": [100, 45, 60],
                       "at": [800, 50, "=rail_top - 30"]})
    found = M.resolve(PARAMS, m)["warnings"]
    assert len(found) == 1 and found[0].startswith("rail and block occupy the same space")
    m["joints"] = [["rail", "block"]]
    assert M.resolve(PARAMS, m)["warnings"] == []


def test_a_rotated_part_and_a_cylinder_are_placed():
    m = {"format": M.FORMAT, "parts": [
        {"id": "leg", "name": "Leg", "shape": "box", "size": [45, 95, 400], "at": [0, 0, 0],
         "rotate": {"axis": "y", "deg": 90}},
        {"id": "bolt", "name": "Bolt", "shape": "cylinder", "diameter": 10, "length": 120, "axis": "y",
         "at": [100, 0, 20]}]}
    res = M.resolve({}, m)
    assert res["errors"] == []
    leg, bolt = res["parts"]
    assert leg["box"][1][0] == 400 and abs(leg["box"][0][2] + 45) < 1e-6   # lying along x, below its corner
    assert bolt["length"] == 120 and bolt["width"] == 10 and bolt["thickness"] is None
    assert bolt["box"][0][1] == 0 and bolt["box"][1][1] == 120


def test_expressions_are_arithmetic_only():
    m = example()
    for bad in ("=__import__('os').system('true')", "=open('x')", "=(lambda: 1)()", "=[1][0]",
                "=seat.height.__class__", "=nothing.here + 1", "=1 / 0", "='text'"):
        m2 = copy.deepcopy(m)
        m2["let"]["bad"] = bad
        errors = M.resolve(PARAMS, m2)["errors"]
        assert errors and errors[0].startswith("let bad"), bad
    assert M.value("=max(2, 3) * sqrt(16) + abs(-1)", M._Scope({}), "x") == 13


def test_a_model_that_cannot_be_read_gives_a_report_and_no_drawing():
    res, files = M.derive(json.dumps(PARAMS), json.dumps({"format": M.FORMAT, "parts": [
        {"id": "a", "shape": "box", "size": [0, 1, 1], "at": [0, 0, 0]}]}), "AC-BP-XX", "A", "t")
    assert res["errors"] and list(files) == ["design/model-report.md"]
    assert "## Errors" in files["design/model-report.md"]


def test_the_drawing_fits_its_sheet():
    _, files = M.derive(json.dumps(PARAMS), json.dumps(example()), "AC-BP-HS", "A", "Shaving horse")
    svg = files["design/drawings/HS-001-general-arrangement.svg"]
    xs = [float(x) for x in re.findall(r'x[12]="([0-9.]+)"', svg)]
    ys = [float(y) for y in re.findall(r'y[12]="([0-9.]+)"', svg)]
    assert 5 <= min(xs) and max(xs) <= 415 and 5 <= min(ys) and max(ys) <= 260
    assert "Scale 1:5 on A3" in svg
