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
    d = tempfile.mkdtemp(prefix="acpb-test-")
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
        d[section][key] = value
        return json.dumps(d, indent=2) + "\n"
    edit(p, "design/parameters.json", fn)


def failed(p):
    return set(check.run(p).failed())


def cut(p):
    with open(os.path.join(p, "materials", "cut-list.csv"), encoding="utf-8") as f:
        return {r["part"]: r for r in csv.DictReader(f)}


def stl_extent(p, k):
    with open(os.path.join(p, "design", "cad", "bench.stl"), encoding="utf-8") as f:
        v = [float(m[k]) for m in re.findall(r"vertex (\S+) (\S+) (\S+)", f.read())]
    return max(v) - min(v)


def readf(p, rel):
    with open(os.path.join(p, rel), encoding="utf-8") as f:
        return f.read()


def test_clean_pack_passes():
    p = copy()
    assert failed(p) == set(), check.run(p).results


def test_dimension_change_without_rebuild_fails():
    p = copy()
    set_param(p, "controlled", "height", 760)
    f = failed(p)
    assert "rebuild.derived_current" in f and "manifest.hashes" in f, f


def test_height_change_with_rebuild_passes_and_propagates():
    p = copy()
    before = cut(p)["P04"]["length_mm"]
    set_param(p, "controlled", "height", 760)
    assert build(p).returncode == 0
    after = cut(p)["P04"]["length_mm"]
    assert before != after == "715"      # 760 - 45
    assert failed(p) == set()
    assert check.svg_meta(p, "design/drawings/PB-002-parts.svg")["dims"]["P04.length"] == "715"
    assert check.svg_meta(p, "design/drawings/PB-001-general-arrangement.svg")["dims"]["height"] == "760"
    assert "P04 side legs and P05 end legs: 715" in readf(p, "construction/instructions.md")
    assert stl_extent(p, 2) == 760


def test_length_change_updates_slats_and_rails():
    p = copy()
    set_param(p, "controlled", "length", 1850)
    assert build(p).returncode == 0
    assert failed(p) == set()
    c = cut(p)
    assert c["P01"]["qty"] == "16" and c["P02"]["length_mm"] == "1850", c
    assert stl_extent(p, 0) == 1850


def test_width_change_updates_tray_fit():
    p = copy()
    set_param(p, "controlled", "width", 1000)
    assert build(p).returncode == 0
    assert failed(p) == set()
    assert cut(p)["P01"]["length_mm"] == "1000"
    assert "| Standard seed tray | 375 x 230 | 16 |" in readf(p, "README.md")
    assert stl_extent(p, 1) == 1000


def test_hand_edit_of_tray_fit_fails():
    p = copy()
    edit(p, "README.md", lambda s: s.replace("| Standard seed tray | 375 x 230 | 14 |", "| Standard seed tray | 375 x 230 | 18 |"))
    assert "design.tray_fit_stated" in failed(p)


def test_hand_edit_of_cut_list_fails():
    p = copy()
    edit(p, "materials/cut-list.csv", lambda s: s.replace(",780,", ",790,", 1))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "drawings.match_cut_list"} <= f, f


def test_unknown_price_is_shown_as_unknown_not_zero():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",31.00,", ",,"))
    assert build(p).returncode == 0
    assert failed(p) == set()
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        b = {r["item"]: r for r in csv.DictReader(f)}
    assert b["S5x80A2"]["unit_price_eur"] == "unknown" and b["S5x80A2"]["line_total_eur"] == "unknown"


def test_zero_in_place_of_an_unknown_price_fails():
    p = copy()
    edit(p, "materials/bom.csv", lambda s: re.sub(r"(PRES-END,.*?),unknown,unknown,", r"\1,0.00,0.00,", s))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def test_wrong_line_total_fails():
    p = copy()
    edit(p, "materials/bom.csv", lambda s: s.replace(",31.00,62.00,", ",31.00,26.00,"))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def test_zinc_screws_in_service_class_3_fail():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace("full thread, stainless steel A2", "full thread, yellow zinc"))
    assert build(p).returncode == 0
    assert "materials.wet_service" in failed(p)


def test_service_class_1_is_refused():
    p = copy()
    set_param(p, "duty", "service_class", 1)
    assert build(p).returncode != 0


def test_service_class_2_lowers_utilisation():
    p = copy()
    before = json.loads(readf(p, "engineering/calculations/results.json"))
    set_param(p, "duty", "service_class", 2)
    assert build(p).returncode == 0
    after = json.loads(readf(p, "engineering/calculations/results.json"))
    u = {c["id"]: c["utilisation"] for c in before["checks"]}
    assert all(c["utilisation"] < u[c["id"]] for c in after["checks"] if c["id"] == "RAIL-POINT")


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
    edit(p, "commissioning/test-record.csv", lambda s: s.replace("T3,,,A,,,", "T3,2027-05-01,someone,A,,0.2 mm,", 1).replace(
        "mm,,", "mm,pass,", 1))
    assert "status.no_unearned_claims" in failed(p)


def test_missing_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "design", "drawings", "PB-003-joints.svg"))
    assert "manifest.files_present" in failed(p)


def test_okh_without_licence_fails():
    p = copy()
    edit(p, "okh.yml", lambda s: s.replace('  hardware: "CERN-OHL-S-2.0"\n', ""))
    assert "standards.build_pack_docs" in failed(p)


def test_nameplate_without_rating_fails():
    p = copy()
    edit(p, "design/drawings/nameplate.svg", lambda s: s.replace("Rated load", "Load"))
    assert "standards.build_pack_docs" in failed(p)


def test_external_resource_in_offline_page_fails():
    p = copy()
    edit(p, "pack.html", lambda s: s.replace("</body>", '<img src="https://example.org/x.png"></body>'))
    assert "offline.no_external_loads" in failed(p)


def test_overload_duty_fails_the_calculation_gate():
    p = copy()
    set_param(p, "duty", "point_load_kg", 600)
    assert build(p).returncode == 0
    assert "calc.strength_and_stiffness" in failed(p)


def test_out_of_range_parameter_is_refused():
    p = copy()
    set_param(p, "controlled", "height", 1000)
    assert build(p).returncode != 0


def test_a_short_table_8_2_distance_is_refused():
    """Rail-to-leg rows at 35 and 70 mm leave 25 mm to the rail's loaded lower edge; Table 8.2 asks 35."""
    p = copy()
    edit(p, "tools/build.py", lambda s: s.replace("GROUP_Z = (35.0, 60.0)", "GROUP_Z = (35.0, 70.0)", 1))
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.2" in proc.stdout + proc.stderr


def test_a_brace_screw_needing_loaded_end_distance_is_refused():
    """The brace screw must sit 12d along the grain from its end cut; 7d (35 mm) must stop the build."""
    p = copy()
    edit(p, "tools/build.py", lambda s: s.replace(
        'du = math.ceil(ec5_min("a3t", 0) * math.cos(a)) + 1.0', 'du = math.ceil(ec5_min("a3c", 0) * math.cos(a)) + 1.0', 1))
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.2" in proc.stdout + proc.stderr


def test_a_short_overhang_is_refused():
    """With a 10 mm overhang the slat screws come too near the slat ends (and it is outside the limits)."""
    p = copy()
    set_param(p, "controlled", "slat_overhang", 10)
    assert build(p).returncode != 0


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
