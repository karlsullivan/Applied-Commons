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
    d = tempfile.mkdtemp(prefix="achs-test-")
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


def fails(p):
    """Calculation checks that fail after a rebuild, by id."""
    proc = build(p)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return {c["id"] for c in json.loads(text(p, "engineering/calculations/results.json"))["checks"] if not c["pass"]}


def test_dimension_change_without_rebuild_fails():
    p = copy()
    set_param(p, "controlled", "beam_length", 1300)
    f = failed(p)
    assert "rebuild.derived_current" in f and "manifest.hashes" in f, f


def test_beam_change_with_rebuild_passes_and_propagates():
    p = copy()
    set_param(p, "controlled", "beam_length", 1300)
    assert build(p).returncode == 0
    assert failed(p) == set(), failed(p)
    assert cut(p)["P01"]["length_mm"] == "1300" and "P01 (1300 mm)" in text(p, "construction/instructions.md").replace("halves ", "")
    assert abs(check.stl_extents(p)[0] - 1300) < 0.01


def test_seat_change_moves_the_legs_and_the_pivot():
    p = copy()
    before = float(cut(p)["P03"]["length_mm"])
    set_param(p, "controlled", "seat_height", 470)
    assert build(p).returncode == 0
    assert float(cut(p)["P03"]["length_mm"]) > before
    assert check.svg_meta(p, "design/drawings/HS-001-general-arrangement.svg")["dims"]["pivot_height"] == "490"


def test_hand_edit_of_cut_list_fails():
    p = copy()
    edit(p, "materials/cut-list.csv", lambda s: s.replace(",1270,", ",1250,", 1))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "drawings.match_cut_list"} <= f, f


def test_unknown_price_is_left_blank_not_zero():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",22.00,", ",,"))
    assert build(p).returncode == 0
    assert failed(p) == set()
    b = bom(p)["S6x80"]
    assert b["unit_price_eur"] == "" and b["line_total_eur"] == "" and "Total unknown" in text(p, "README.md")


def test_missing_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "design", "drawings", "HS-003-joints-and-clamp.svg"))
    assert "manifest.files_present" in failed(p)


def test_slippery_work_fails_the_hold():
    p = copy()
    set_param(p, "duty", "friction", 0.2)
    assert {"HOLD-LOWER", "HOLD-UPPER"} <= fails(p) and "calc.strength_and_stiffness" in failed(p)


def test_work_too_thick_for_the_crossbar_is_refused():
    p = copy()
    set_param(p, "controlled", "work_max", 95)
    set_param(p, "controlled", "bar_radius_upper", 290)
    set_param(p, "layout", "pivot_to_table_top", 160)
    proc = build(p)
    assert proc.returncode != 0 and "too thick" in proc.stdout + proc.stderr


def test_a_top_heavy_clamp_that_would_hang_shut_fails():
    p = copy()
    set_param(p, "layout", "arm_end_above_top_hole", 200)
    assert {"OPEN-LOWER", "OPEN-UPPER"} <= fails(p)


def test_a_short_user_out_of_reach_fails():
    p = copy()
    set_param(p, "duty", "leg_reach_popliteal", 320)
    assert fails(p) == {"REACH"}


def test_a_short_end_above_the_crossbar_hole_fails():
    p = copy()
    set_param(p, "layout", "arm_end_above_top_hole", 60)
    assert fails(p) == {"SETOUT-ARM-TOP"}


def test_nuts_proud_of_the_main_posts_fail():
    p = copy()
    set_param(p, "fixing", "recess_depth", 6)
    assert "CLEAR-NUTS" in fails(p)


def test_a_narrow_stance_fails_stability():
    p = copy()
    set_param(p, "layout", "leg_splay", 5)
    assert "TIP-SIDE" in fails(p) and "calc.stability" in failed(p)


def test_a_heavy_push_fails_strength():
    p = copy()
    set_param(p, "duty", "max_foot_force", 1200)
    assert {"PIVOT-WOOD", "BAR-ROD"} <= fails(p)


def test_out_of_range_parameter_is_refused():
    p = copy()
    set_param(p, "controlled", "seat_height", 520)
    assert build(p).returncode != 0


def test_wrong_line_total_fails():
    p = copy()
    b = bom(p)["ROD12"]
    edit(p, "materials/bom.csv", lambda s: s.replace(",%s,%s," % (b["unit_price_eur"], b["line_total_eur"]),
                                                     ",%s,999.99," % b["unit_price_eur"], 1))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def claim_build_ready(s):
    d = json.loads(s)
    d["status"]["build_ready"] = True
    d["status"]["release"] = "build-ready"
    return json.dumps(d, indent=2) + "\n"


def margin(p, cid):
    return next(m for m in json.loads(text(p, "engineering/calculations/results.json"))["margins"] if m["id"] == cid)


def test_hold_break_even_is_where_the_check_fails():
    mu = margin(PACK, "HOLD-UPPER")["values"]["friction"]
    for v, fail in ((round(mu + 0.002, 4), False), (round(mu - 0.002, 4), True)):
        p = copy()
        set_param(p, "duty", "friction", v)
        assert ("HOLD-UPPER" in fails(p)) == fail, v


def test_reach_break_even_is_where_the_check_fails():
    need = margin(PACK, "REACH")["values"]["leg_reach_mm"]
    for dv, fail in ((1, False), (-1, True)):
        p = copy()
        pop = json.loads(text(PACK, "design/parameters.json"))["duty"]["leg_reach_popliteal"]["value"]
        set_param(p, "duty", "leg_reach_thigh", round(need - pop + dv, 1))
        assert ("REACH" in fails(p)) == fail, dv


def test_tipping_break_even_is_where_the_check_fails():
    m = margin(PACK, "TIP-SIDE")["values"]["light_user_kg"]
    for dv, fail in ((0.5, False), (-0.5, True)):
        p = copy()
        set_param(p, "duty", "light_user_mass", round(m + dv, 2))
        assert ("TIP-SIDE" in fails(p)) == fail, dv


def test_unexplained_narrow_margin_fails():
    p = copy()

    def fn(s):
        d = json.loads(s)
        d["margins"] = [m for m in d["margins"] if m["id"] != "TIP-SIDE"]
        return json.dumps(d, indent=2, sort_keys=True) + "\n"
    edit(p, "engineering/calculations/results.json", fn)
    assert "calc.narrow_margins_explained" in failed(p)


def test_a_step_without_its_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "construction", "figures", "step-7.svg"))
    assert "instructions.match_parts_and_drawings" in failed(p)


def test_build_ready_claim_on_an_earlier_revisions_review_fails():
    p = copy()
    def fn(s):
        d = json.loads(claim_build_ready(s))
        d["status"]["blockers"] = []
        return json.dumps(d, indent=2) + "\n"
    edit(p, "manifest.json", fn)
    assert "status.no_unearned_claims" in failed(p)


def test_clean_pack_passes():
    p = copy()
    assert failed(p) == set(), [r for r in check.run(p).results if not r["pass"]]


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


def test_external_resource_in_offline_page_fails():
    p = copy()
    edit(p, "pack.html", lambda s: s.replace("</body>", '<img src="https://example.org/x.png"></body>'))
    assert "offline.no_external_loads" in failed(p)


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
