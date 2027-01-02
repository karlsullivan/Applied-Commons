#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Adversarial tests: the checks must catch what they are meant to catch.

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
    d = tempfile.mkdtemp(prefix="acst-test-")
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
        node = d[section][key]
        if isinstance(value, list):
            for (name, leaf), v in zip(node.items(), value):
                leaf["value"] = v
        else:
            node["value"] = value
        return json.dumps(d, indent=2) + "\n"
    edit(p, "design/parameters.json", fn)


def failed(p):
    return set(check.run(p).failed())


def cut(p):
    with open(os.path.join(p, "materials", "cut-list.csv"), encoding="utf-8") as f:
        return {r["part"]: r for r in csv.DictReader(f)}


def stl_extent(p, k):
    with open(os.path.join(p, "design", "cad", "storage-rack.stl"), encoding="utf-8") as f:
        v = [float(m[k]) for m in re.findall(r"vertex (\S+) (\S+) (\S+)", f.read())]
    return max(v) - min(v)

def test_clean_pack_passes():
    p = copy()
    assert failed(p) == set(), check.run(p).results


def test_dimension_change_without_rebuild_fails():
    p = copy()
    set_param(p, "controlled", "height", 2000)
    f = failed(p)
    assert "rebuild.derived_current" in f and "manifest.hashes" in f, f


def test_height_change_with_rebuild_passes_and_propagates():
    p = copy()
    set_param(p, "controlled", "height", 2000)
    assert build(p).returncode == 0
    assert cut(p)["P01"]["length_mm"] == "2000"
    assert failed(p) == set()
    assert check.svg_meta(p, "design/drawings/ST-002-parts.svg")["dims"]["P01.length"] == "2000"
    assert check.svg_meta(p, "design/drawings/ST-001-general-arrangement.svg")["dims"]["overall_height"] == "2045"
    with open(os.path.join(p, "construction", "instructions.md"), encoding="utf-8") as f:
        assert "P01 posts at 2000" in f.read()
    assert stl_extent(p, 2) == 2045


def test_length_and_bays_change_updates_quantities():
    p = copy()
    set_param(p, "controlled", "length", 2400)
    set_param(p, "controlled", "bays", 2)
    assert build(p).returncode == 0
    assert failed(p) == set()
    c = cut(p)
    assert c["P01"]["qty"] == "9" and c["P04"]["length_mm"] == "2400"
    assert stl_extent(p, 0) == 2400
    with open(os.path.join(p, "design", "drawings", "nameplate.svg"), encoding="utf-8") as f:
        assert "150 kg" in f.read()


def test_duty_change_reaches_the_nameplate():
    p = copy()
    set_param(p, "duty", "shelf_load_kg_per_bay", 120)
    assert build(p).returncode == 0
    assert failed(p) == set()
    with open(os.path.join(p, "design", "drawings", "nameplate.svg"), encoding="utf-8") as f:
        assert "each shelf, each bay: 120 kg" in f.read()


def test_hand_edit_of_cut_list_fails():
    p = copy()
    edit(p, "materials/cut-list.csv", lambda s: s.replace(",1900,", ",1950,", 1))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "drawings.match_cut_list"} <= f, f


def test_hand_edit_of_nameplate_fails():
    p = copy()
    edit(p, "design/drawings/nameplate.svg", lambda s: s.replace("150 kg", "300 kg"))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "docs.okh_and_nameplate"} <= f, f


def test_vendored_gridfinity_files_keep_licence_and_hashes():
    p = copy()
    man = json.load(open(os.path.join(p, "manifest.json"), encoding="utf-8"))
    vend = {f["path"]: f for f in man["files"] if f["role"] == "vendored"}
    assert "design/cad/gridfinity/LICENSE" in vend and "design/cad/gridfinity/gridfinity-rebuilt-baseplate.scad" in vend
    assert all(f["licence"] in ("MIT", "CC0-1.0") and "@910e22d8607f" in f["upstream"] for f in vend.values())
    edit(p, "design/cad/gridfinity/src/core/standard.scad", lambda s: s + "// edited\n")
    os.remove(os.path.join(p, "design", "cad", "gridfinity", "LICENSE"))
    f = failed(p)
    assert {"manifest.hashes", "manifest.files_present"} <= f, f


def test_stud_spacing_change_propagates():
    p = copy()
    set_param(p, "controlled", "stud_spacing", 400)
    assert build(p).returncode == 0
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        b = {r["item"]: r for r in csv.DictReader(f)}
    # 5 rows x 4 studs a cleat + up to 9 studs x 2 anchor screws + 4 top rail screws
    assert b["S5x90"]["qty_required"] == "42", b["S5x90"]
    assert not failed(p)


def test_unknown_price_is_shown_as_unknown_not_zero():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",14.65,", ",,"))
    assert build(p).returncode == 0
    assert failed(p) == set()
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        b = {r["item"]: r for r in csv.DictReader(f)}
    assert b["S4x40"]["unit_price_eur"] == "unknown" and b["S4x40"]["line_total_eur"] == "unknown"


def test_zero_in_place_of_an_unknown_price_fails():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",14.65,", ",,"))
    assert build(p).returncode == 0
    edit(p, "materials/bom.csv", lambda s: re.sub(r"(S4x40,.*?),unknown,unknown,", r"\1,0.00,0.00,", s))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def _load(p):
    import importlib.util
    sys.path.insert(0, os.path.join(p, "tools"))
    try:
        import build as b
        spec = importlib.util.spec_from_file_location("calc_t", os.path.join(p, "engineering", "calculations", "calc.py"))
        cm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cm)
        return b, cm
    finally:
        sys.path.pop(0)
        sys.modules.pop("build", None)


def test_removing_the_braces_fails_the_racking_check():
    """Without the braces only the rung joints resist sway across the depth: the calculation must fail."""
    p = copy()
    b, cm = _load(p)
    geo = b.geometry(b.load_parameters(p))
    braced = {c["id"]: c for c in cm.run(geo)["checks"]}
    assert braced["RACK-POST"]["pass"] and braced["RACK-BRACE-SCREWS"]["pass"]
    geo["braces_per_frame"] = 0
    res = cm.run(geo)
    bad = [c["id"] for c in res["checks"] if not c["pass"]]
    assert "RACK-JOINTS" in bad and not res["strength_pass"], bad


def test_gridfinity_size_change_propagates():
    p = copy()
    set_param(p, "controlled", "gf_units_x", 8)
    assert build(p).returncode == 0
    assert failed(p) == set()
    c = cut(p)
    assert c["P11"]["length_mm"] == "337" and c["P14"]["length_mm"] == "373"
    dims = check.svg_meta(p, "design/drawings/ST-005-cleat-wall-and-gridfinity-shelf.svg")["dims"]
    assert dims["P11.length"] == "337" and dims["gf_units"] == "8 x 3"


def test_deeper_gridfinity_shelf_fails_lean_out():
    """A shelf four units deep on rows 200 mm apart leans out off its cleat: the calculation gate must fail."""
    p = copy()
    set_param(p, "controlled", "gf_units_y", 4)
    assert build(p).returncode == 0
    with open(os.path.join(p, "engineering", "calculations", "results.json"), encoding="utf-8") as f:
        res = {c["id"]: c for c in json.load(f)["checks"]}
    assert not res["GF-LEAN"]["pass"]
    assert "calc.strength_and_stiffness" in failed(p)


def test_wrong_line_total_fails():
    p = copy()
    edit(p, "materials/bom.csv", lambda s: s.replace(",14.65,14.65,", ",14.65,41.00,"))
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

    def fn(s):
        rows = list(csv.reader(io.StringIO(s)))
        for r in rows:
            if r[0] == "T3":
                r[1], r[2], r[5], r[7] = "2027-05-01", "someone", "1.0 mm", "pass"
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows)
        return buf.getvalue()
    edit(p, "commissioning/test-record.csv", fn)
    assert "status.no_unearned_claims" in failed(p)


def test_missing_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "design", "drawings", "ST-003-joints.svg"))
    assert "manifest.files_present" in failed(p)


def test_external_resource_in_offline_page_fails():
    p = copy()
    edit(p, "pack.html", lambda s: s.replace("</body>", '<img src="https://example.org/x.png"></body>'))
    assert "offline.no_external_loads" in failed(p)


def test_overload_duty_fails_the_calculation_gate():
    p = copy()
    set_param(p, "duty", "shelf_load_kg_per_bay", 400)
    assert build(p).returncode == 0
    assert "calc.strength_and_stiffness" in failed(p)


def test_dropping_the_anchor_requirement_fails():
    p = copy()
    edit(p, "tools/templates/operating-guide.md.in", lambda s: s.replace("**Anchor it.**", "Anchoring is optional."))
    assert build(p).returncode == 0
    assert "calc.anchor_required_stated" in failed(p)


def test_out_of_range_parameter_is_refused():
    p = copy()
    set_param(p, "controlled", "height", 2500)
    assert build(p).returncode != 0


def test_frames_too_far_apart_are_refused():
    p = copy()
    set_param(p, "controlled", "bays", 2)
    proc = build(p)
    assert proc.returncode != 0 and "apart" in proc.stdout + proc.stderr


def test_levels_too_close_are_refused():
    p = copy()
    set_param(p, "controlled", "height", 1850)
    set_param(p, "controlled", "shelf_level_2", 1650)
    proc = build(p)
    assert proc.returncode != 0 and "clear above" in proc.stdout + proc.stderr


def test_short_rung_end_distance_is_refused():
    """Rung screws 35 mm from the rung's end: Table 8.2 asks 12 d = 60 mm for the loaded end racking makes."""
    p = copy()
    edit(p, "tools/build.py", lambda s: s.replace("RUNG_END = 60.0", "RUNG_END = 35.0", 1))
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.2" in proc.stdout + proc.stderr


def test_too_few_clear_studs_is_refused():
    """Frames that hide all but one stud behind the top rail: the anchors need at least two."""
    p = copy()
    edit(p, "tools/build.py", lambda s: s.replace("FRAME_CLEAR = 10.0", "FRAME_CLEAR = 400.0", 1))
    proc = build(p)
    assert proc.returncode != 0 and "fewer than two studs" in proc.stdout + proc.stderr


def test_brace_screws_near_the_post_edge_are_refused():
    """Brace screws 20 mm from the post's inner face: Table 8.2 asks about 34 mm for the brace force."""
    p = copy()
    edit(p, "tools/build.py", lambda s: s.replace("BRACE_SCREW_IN = 60.0", "BRACE_SCREW_IN = 75.0", 1))
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.2" in proc.stdout + proc.stderr


def test_a_deeper_rung_counterbore_is_refused():
    """A deeper counterbore drives the rung screw's tip out of the far face of the post."""
    p = copy()
    set_param(p, "fixing", "counterbore_rung", [10, 25])
    proc = build(p)
    assert proc.returncode != 0 and "through the posts" in proc.stdout + proc.stderr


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
