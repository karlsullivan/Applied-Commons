#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Adversarial tests: the gate checks must catch what Rev 2 says they catch.

    python3 tools/test_pack.py        (or: python3 -m pytest tools/test_pack.py)

Each test works on a temporary copy of the pack.
"""
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import check  # noqa: E402


def copy():
    d = tempfile.mkdtemp(prefix="acof-test-")
    dst = os.path.join(d, "pack")
    shutil.copytree(PACK, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return dst


def build(p):
    proc = subprocess.run([sys.executable, os.path.join(p, "tools", "build.py"), p], capture_output=True, text=True)
    return proc


def edit(p, rel, fn):
    path = os.path.join(p, rel)
    with open(path, encoding="utf-8") as f:
        s = f.read()
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(fn(s))


def set_param(p, section, key, value):
    def fn(s):
        d = json.loads(s)
        v = (", ".join(str(x) for x in value) or "none") if isinstance(value, list) else value
        d[section][key]["value"] = v
        return json.dumps(d, indent=2) + "\n"
    edit(p, "design/parameters.json", fn)


def failed(p):
    return set(check.run(p).failed())


def cut(p):
    with open(os.path.join(p, "materials", "cut-list.csv"), encoding="utf-8") as f:
        return {r["part"]: r for r in csv.DictReader(f)}


def test_clean_pack_passes():
    p = copy()
    assert failed(p) == set(), check.run(p).results


def test_dimension_change_without_rebuild_fails():
    p = copy()
    set_param(p, "controlled", "saw_table_height", 852)
    f = failed(p)
    assert "rebuild.derived_current" in f and "manifest.hashes" in f, f


def test_dimension_change_with_rebuild_passes_and_propagates():
    p = copy()
    before = cut(p)["P03"]["length_mm"]
    set_param(p, "controlled", "saw_table_height", 852)
    assert build(p).returncode == 0
    after = cut(p)["P03"]["length_mm"]
    assert before != after == "812"
    assert failed(p) == set()
    assert check.svg_meta(p, "design/drawings/OF-002-parts.svg")["dims"]["P03.length"] == "812"
    assert check.svg_meta(p, "design/drawings/OF-001-general-arrangement.svg")["dims"]["height"] == "850"
    with open(os.path.join(p, "construction", "instructions.md"), encoding="utf-8") as f:
        assert "P03 leg laminae at 812" in f.read()
    with open(os.path.join(p, "design", "cad", "outfeed.stl"), encoding="utf-8") as f:
        zs = [float(m) for m in re.findall(r"vertex \S+ \S+ (\S+)", f.read())]
    assert max(zs) - min(zs) == 850


def test_length_change_updates_quantities():
    p = copy()
    set_param(p, "controlled", "length", 1500)
    assert build(p).returncode == 0
    assert failed(p) == set()
    assert cut(p)["P04"]["length_mm"] == "1310"
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        b = {r["item"]: r for r in csv.DictReader(f)}
    assert float(b["T45x95"]["qty_required"]) > 13.3


def test_hand_edit_of_cut_list_fails():
    p = copy()
    edit(p, "materials/cut-list.csv", lambda s: s.replace(",1360,", ",1350,"))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "drawings.match_cut_list"} <= f, f


def test_unknown_price_is_shown_as_unknown_not_zero():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",12.00,", ",,"))
    assert build(p).returncode == 0
    assert failed(p) == set()
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        b = {r["item"]: r for r in csv.DictReader(f)}
    assert b["S5x70"]["unit_price_eur"] == "unknown" and b["S5x70"]["line_total_eur"] == "unknown"


def test_zero_in_place_of_an_unknown_price_fails():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: re.sub(r"(?m)^(GLUE-D3,\"[^\"]*\",bottle,)8\.20,", r"\1,", s))
    assert build(p).returncode == 0
    edit(p, "materials/bom.csv", lambda s: re.sub(r"(GLUE-D3,.*?),unknown,unknown,", r"\1,0.00,0.00,", s))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def test_wrong_line_total_fails():
    p = copy()
    edit(p, "materials/bom.csv", lambda s: s.replace(",12.00,12.00,", ",12.00,21.00,"))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def claim_build_ready(s):
    d = json.loads(s)
    d["status"]["build_ready"] = True
    d["status"]["release"] = "build-ready"
    return json.dumps(d, indent=2) + "\n"


def test_build_ready_claim_without_review_fails():
    p = copy()
    edit(p, "manifest.json", claim_build_ready)
    edit(p, "engineering/review.md",
         lambda s: re.sub(r"^## Reviews[ \t]*$.*", "## Reviews\n\nNone yet.\n", s, flags=re.M | re.S))
    assert "status.no_unearned_claims" in failed(p)


def test_build_ready_claim_needs_an_approving_latest_review():
    # independent audit 2026-12-28: a review recorded as revise or reject earns no claim
    for rec in ("revise", "reject"):
        p = copy()
        edit(p, "manifest.json", claim_build_ready)
        edit(p, "engineering/review.md", lambda s: s.rstrip("\n") + (
            "\n\n### A later review\n\n| Field | Value |\n|---|---|\n"
            "| Recommendation (approve, revise, reject) | %s |\n" % rec))
        assert "status.no_unearned_claims" in failed(p), rec


def test_test_pass_without_evidence_fails():
    p = copy()
    edit(p, "commissioning/test-record.csv", lambda s: s.replace("T3,,,A,,,", "T3,2027-05-01,someone,A,,3 mm,", 1).replace(
        "mm,,", "mm,pass,", 1))
    assert "status.no_unearned_claims" in failed(p)


def test_missing_step_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "construction", "figures", "step-9.svg"))
    assert "instructions.match_parts_and_drawings" in failed(p)


def test_saw_compatibility_is_reported():
    import json
    with open(os.path.join(PACK, "engineering", "calculations", "results.json"), encoding="utf-8") as f:
        sw = json.load(f)["saw_compatibility"]
    shipped = [s for s in sw["slot_patterns"] if s["slot_offsets"] == [-150, 150]][0]
    assert any(a <= 700 <= b for a, b in shipped["blade_x_accepted"]), shipped
    assert all(h["accepted"] for h in sw["heights"]), sw["heights"]


def test_missing_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "design", "drawings", "OF-003-joints.svg"))
    f = failed(p)
    assert "manifest.files_present" in f


def test_external_resource_in_offline_page_fails():
    p = copy()
    edit(p, "pack.html", lambda s: s.replace("</body>", '<img src="https://example.org/x.png"></body>'))
    assert "offline.no_external_loads" in failed(p)


def test_overload_duty_fails_the_calculation_gate():
    p = copy()
    set_param(p, "duty", "point_load_kg", 400)
    assert build(p).returncode == 0
    assert "calc.strength_and_stiffness" in failed(p)


def test_out_of_range_parameter_is_refused():
    p = copy()
    set_param(p, "controlled", "saw_table_height", 1202)
    assert build(p).returncode != 0


def load_build(p):
    import importlib.util
    spec = importlib.util.spec_from_file_location("of_build_copy", os.path.join(p, "tools", "build.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_setout_below_table_8_2_is_refused():
    p = copy()
    b = load_build(p)
    raw = b.load_parameters(p)
    b.geometry(raw)
    b.LONG_E = 55.0                  # under 12 d from the loaded rail end
    try:
        b.geometry(raw)
    except SystemExit as e:
        assert "Table 8.2" in str(e) and "rail's end" in str(e), e
    else:
        raise AssertionError("a rail screw 55 mm from the rail end was accepted")


def test_overlapping_parts_are_refused():
    b = load_build(PACK)
    a = b.box(0, 0, 0, 10, 10, 10)
    assert b.overlap(a, b.box(5, 5, 5, 15, 15, 15))
    assert not b.overlap(a, b.box(10, 0, 0, 20, 10, 10))          # touching faces
    brace = b.prism("y", 0, 10, [(0, 0), (100, 40), (100, 60), (0, 20)])
    assert b.overlap(brace, b.box(40, 0, 20, 60, 10, 30))
    assert not b.overlap(brace, b.box(40, 0, 50, 60, 10, 60))     # above the brace's upper edge
    end = b.prism("x", 0, 10, [(0, 40), (100, 0), (100, 20), (0, 60)])   # rises the other way: high at the shared corner
    assert not b.overlap(brace, end)
    assert b.overlap(b.prism("y", 0, 10, [(0, 40), (10, 40), (10, 50), (0, 50)]), end)


def test_braces_at_the_back_and_both_ends_only():
    b = load_build(PACK)
    geo = b.geometry(b.load_parameters(PACK))
    parts = {pt["id"]: pt for pt in geo["parts"]}
    assert parts["P06"]["qty"] == 1 and parts["P07"]["qty"] == 2
    ys = [b.bbox(s)[1] for s in parts["P06"]["solids"]]
    assert ys == [geo["Df"] - 45], ys
    for s in parts["P07"]["solids"]:
        x0, _, _, x1, _, _ = b.bbox(s)
        assert x1 <= 45 or x0 >= geo["Lf"] - 45, (x0, x1)
    assert geo["joints"]["back brace to leg"] == 4 and geo["joints"]["end brace to leg"] == 8


def test_gap_over_an_end_frame_is_refused():
    p = copy()
    set_param(p, "controlled", "overhang_end", 150)
    set_param(p, "controlled", "blade_x", 400)      # the left gap at 250 mm: its edge 84 mm into the frame, over the end frame
    proc = build(p)
    assert proc.returncode != 0 and "end frame" in proc.stdout + proc.stderr, proc.stdout + proc.stderr


def test_panel_narrower_than_200_is_refused():
    p = copy()
    set_param(p, "controlled", "slot_offsets", [-90, 90])
    proc = build(p)
    assert proc.returncode != 0 and "less than 200 mm" in proc.stdout + proc.stderr, proc.stdout + proc.stderr


def test_top_level_with_or_above_the_saw_is_refused():
    p = copy()
    set_param(p, "controlled", "top_below_saw", 0)
    assert build(p).returncode != 0


def test_short_take_off_reach_fails_the_calculation_gate():
    p = copy()
    set_param(p, "controlled", "width", 850)
    set_param(p, "controlled", "spindle_to_saw_rear", 200)    # 200 + 10 + 850 = 1060 mm, under HSE's 1200
    assert build(p).returncode == 0
    assert "calc.strength_and_stiffness" in failed(p)


def test_gaps_follow_the_saw():
    p = copy()
    set_param(p, "controlled", "blade_x", 760)
    assert build(p).returncode == 0
    assert failed(p) == set()
    dims = check.svg_meta(p, "design/drawings/OF-001-general-arrangement.svg")["dims"]
    assert (dims["gap_centre_1"], dims["gap_centre_2"]) == ("610", "910"), dims
    c = cut(p)
    assert (c["P01A"]["length_mm"], c["P01B"]["length_mm"], c["P01C"]["length_mm"]) == ("594", "268", "624"), c


def test_private_terms_are_caught():
    p = copy()
    edit(p, "CHANGELOG.md", lambda s: s + "\nBuilt at Secretfarm.\n")
    os.environ["AC_PRIVATE_TERMS"] = "secretfarm"
    try:
        assert "privacy.no_private_terms" in failed(p)
    finally:
        del os.environ["AC_PRIVATE_TERMS"]


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    bad = 0
    for n, f in tests:
        try:
            f()
            print("ok   " + n)
        except AssertionError as e:
            bad += 1
            print("FAIL " + n + ": " + str(e)[:300])
    print("\n%d of %d tests pass" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
