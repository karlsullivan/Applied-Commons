#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Adversarial tests: the checks must catch what they are meant to catch.

    python3 tools/test_pack.py        (or: python3 -m pytest tools/test_pack.py)

Each test works on a temporary copy of the pack and its research folder.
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
    d = tempfile.mkdtemp(prefix="acdr-test-")
    root = os.path.join(d, "pack-root")
    shutil.copytree(os.path.dirname(PACK), root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return os.path.join(root, os.path.basename(PACK))


def build(p):
    return subprocess.run([sys.executable, os.path.join(p, "tools", "build.py"), p], capture_output=True, text=True)


def edit(p, rel, fn):
    path = os.path.join(p, rel)
    with open(path, encoding="utf-8") as f:
        s = f.read()
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(fn(s))


def set_param(p, section, key, value):
    def fn(s):
        d = json.loads(s)
        leaf = d[section]
        for k in key.split("."):
            leaf = leaf[k]
        leaf["value"] = value
        return json.dumps(d, indent=2) + "\n"
    edit(p, "design/parameters.json", fn)


def failed(p):
    return set(check.run(p).failed())


def cut(p):
    with open(os.path.join(p, "materials", "cut-list.csv"), encoding="utf-8") as f:
        return {r["part"]: r for r in csv.DictReader(f)}


def bom(p):
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        return {r["item"]: r for r in csv.DictReader(f)}


def text(p, rel):
    with open(os.path.join(p, rel), encoding="utf-8") as f:
        return f.read()


def test_clean_pack_passes():
    p = copy()
    assert failed(p) == set(), [r for r in check.run(p).results if not r["pass"]]


def test_dimension_change_without_rebuild_fails():
    p = copy()
    set_param(p, "controlled", "stack_width", 1500)
    f = failed(p)
    assert "rebuild.derived_current" in f and "manifest.hashes" in f, f


def test_width_change_with_rebuild_passes_and_propagates():
    p = copy()
    set_param(p, "controlled", "stack_width", 1500)
    proc = build(p)
    assert proc.returncode == 0, proc.stderr
    assert failed(p) == set()
    c = cut(p)
    assert c["P01"]["length_mm"] == c["P02"]["length_mm"] == "1500" and c["P03"]["length_mm"] == "1600"
    assert check.svg_meta(p, "design/drawings/DR-002-parts.svg")["dims"]["P01.length"] == "1500"
    assert check.svg_meta(p, "design/drawings/DR-001-general-arrangement.svg")["dims"]["stack_width"] == "1500"
    assert "P01 1500" in text(p, "construction/instructions.md")
    assert abs(check.stl_extents(p)[1] - 2000) < 0.01


def test_length_change_updates_spacing_and_roof():
    p = copy()
    set_param(p, "controlled", "stack_length", 2400)
    proc = build(p)
    assert proc.returncode == 0, proc.stderr
    assert failed(p) == set()
    assert cut(p)["P05"]["length_mm"] == "1650"            # 3 sheets of 1100, two frames
    ga = check.svg_meta(p, "design/drawings/DR-001-general-arrangement.svg")["dims"]
    assert ga["sticker_spacing"] == "392.5" and ga["roof_length"] == "3300"
    assert abs(check.stl_extents(p)[0] - 3300) < 0.01


def test_height_change_changes_the_load_and_nameplate():
    p = copy()
    set_param(p, "controlled", "stack_height", 800)
    assert build(p).returncode == 0
    assert failed(p) == set()
    res = json.loads(text(p, "engineering/calculations/results.json"))
    kg = 10 * round(res["loads"]["stack_green_kN"] * 1000 / 9.81 / 10.0)
    assert kg < 3000 and ("%d kg" % kg) in text(p, "design/drawings/nameplate.svg")


def test_hand_edit_of_cut_list_fails():
    p = copy()
    edit(p, "materials/cut-list.csv", lambda s: s.replace(",1500,", ",1550,", 1))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "drawings.match_cut_list"} <= f, f


def test_unknown_price_is_left_blank_not_zero():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",25.00,", ",,"))
    assert build(p).returncode == 0
    assert failed(p) == set()
    b = bom(p)["S6x100"]
    assert b["unit_price_eur"] == "" and b["line_total_eur"] == ""
    assert "Total unknown" in text(p, "README.md")


def test_zero_in_place_of_an_unknown_price_fails():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",25.00,", ",,"))
    assert build(p).returncode == 0
    edit(p, "materials/bom.csv", lambda s: re.sub(r"(S6x100,.*?box of 100),,,", r"\1,0.00,0.00,", s))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def test_wrong_line_total_fails():
    p = copy()
    b = bom(p)["BLK"]
    edit(p, "materials/bom.csv", lambda s: s.replace(",%s,%s," % (b["unit_price_eur"], b["line_total_eur"]),
                                                     ",%s,999.99," % b["unit_price_eur"], 1))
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
        rows = list(csv.DictReader(io.StringIO(s)))
        rows[0].update(date="2027-05-01", tester="someone", measured="2 mm", result="pass")
        out = io.StringIO()
        w = csv.DictWriter(out, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        return out.getvalue()
    edit(p, "commissioning/test-record.csv", fn)
    assert "status.no_unearned_claims" in failed(p)


def test_missing_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "design", "drawings", "DR-003-foundation-and-roof.svg"))
    assert "manifest.files_present" in failed(p)


def test_external_resource_in_offline_page_fails():
    p = copy()
    edit(p, "pack.html", lambda s: s.replace("</body>", '<img src="https://example.org/x.png"></body>'))
    assert "offline.no_external_loads" in failed(p)


def test_overload_duty_fails_the_calculation_gate():
    p = copy()
    set_param(p, "duty", "green_density_kg_m3", 2500)
    assert build(p).returncode == 0
    assert "calc.strength_and_stiffness" in failed(p)


def test_weak_wind_restraint_fails_the_stability_gate():
    p = copy()
    set_param(p, "duty", "basic_wind_velocity_m_s", 40)
    assert build(p).returncode == 0
    assert "calc.stability" in failed(p)


def test_out_of_range_parameter_is_refused():
    p = copy()
    set_param(p, "controlled", "stack_width", 2000)
    assert build(p).returncode != 0


def test_even_sticker_lines_are_refused():
    p = copy()
    set_param(p, "controlled", "sticker_lines", 6)
    proc = build(p)
    assert proc.returncode != 0 and "odd" in proc.stdout + proc.stderr


def test_stops_that_would_overlap_are_refused():
    p = copy()
    set_param(p, "controlled", "stack_width", 1150)
    set_param(p, "controlled", "pier_inset", 300)
    proc = build(p)
    assert proc.returncode != 0 and "overlap" in proc.stdout + proc.stderr


def test_roofing_screws_that_cannot_clear_the_purlin_screws_are_refused():
    """A sheet has eight valleys: nine roofing screws find no valley left clear (Table 8.2)."""
    p = copy()
    set_param(p, "fixing", "roof_screws_per_sheet_per_purlin", 9)
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.2" in proc.stdout + proc.stderr


def strength_fails(p):
    res = json.loads(text(p, "engineering/calculations/results.json"))
    assert "calc.strength_and_stiffness" in failed(p)
    return {c["id"] for c in res["checks"] if not c["pass"]}


def test_a_small_head_fails_pull_through():
    """A 9 mm head under the design uplift: the fault class revision C did not check."""
    p = copy()
    set_param(p, "fixing", "wide_head_screw.head_d", 9)
    assert build(p).returncode == 0
    assert strength_fails(p) == {"PURLIN-HEAD", "CROSSING-COMBINED"}


def test_a_screw_that_stops_short_of_the_bearer_fails():
    p = copy()
    set_param(p, "fixing", "wide_head_screw.length_high", 160)
    assert build(p).returncode == 0
    assert "PURLIN-HOLD" in strength_fails(p)


def test_a_screw_that_comes_through_the_bearer_fails():
    p = copy()
    set_param(p, "fixing", "wide_head_screw.length_low", 160)
    assert build(p).returncode == 0
    assert "PURLIN-POINT" in strength_fails(p)


def test_roofing_screws_sit_in_the_valleys():
    p = copy()
    t = text(p, "engineering/calculations/results.md")
    xs = [float(v) for v in re.findall(r"sheet \d: ([\d., ]+)", t)[0].split(", ")]
    assert all(abs((x / 137.5) % 1 - 0.5) < 0.01 for x in xs), xs


def test_setout_table_removed_from_results_fails():
    p = copy()
    edit(p, "engineering/calculations/results.md", lambda s: s.replace("Table 8.2", "Table X"))
    assert "calc.screw_setout_table_8_2" in failed(p)


def test_nameplate_without_url_fails():
    p = copy()
    edit(p, "design/drawings/nameplate.svg", lambda s: s.replace("https://karlsullivan.github.io", "http://example.org"))
    assert "nameplate.fields" in failed(p)


def test_okh_without_licence_fails():
    p = copy()
    edit(p, "okh.yml", lambda s: s.replace("hardware: CERN-OHL-S-2.0", "hardware: unknown"))
    assert "okh.fields" in failed(p)


def test_research_must_open_with_ac_holdings():
    p = copy()
    edit(p, "research/G-01-adopt-screen.md", lambda s: s.replace("## What AC already holds", "## Background"))
    assert "research.ac_holdings_first" in failed(p)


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
