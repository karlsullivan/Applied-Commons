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
    d = tempfile.mkdtemp(prefix="acch-test-")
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
    with open(os.path.join(p, "design", "cad", "chicken-house.stl"), encoding="utf-8") as f:
        v = [float(m[k]) for m in re.findall(r"vertex (\S+) (\S+) (\S+)", f.read())]
    return max(v) - min(v)




def results(p):
    with open(os.path.join(p, "engineering", "calculations", "results.json"), encoding="utf-8") as f:
        return json.load(f)


def test_clean_pack_passes():
    p = copy()
    assert failed(p) == set(), check.run(p).results


def test_dimension_change_without_rebuild_fails():
    p = copy()
    set_param(p, "controlled", "width", 2500)
    f = failed(p)
    assert "rebuild.derived_current" in f and "manifest.hashes" in f, f


def test_flock_change_with_rebuild_passes_and_propagates():
    p = copy()
    before = cut(p)
    set_param(p, "controlled", "flock_hens", 30)
    assert build(p).returncode == 0
    after = cut(p)
    assert int(after["P37"]["qty"]) < int(before["P37"]["qty"])
    assert int(after["P01"]["length_mm"]) < int(before["P01"]["length_mm"])
    assert failed(p) == set()
    ga = check.svg_meta(p, "design/drawings/CH-001-general-arrangement.svg")["dims"]
    assert ga["flock_hens"] == "30"
    for r in results(p)["rules"]:
        assert r["pass"], r


def test_width_change_propagates_to_cad():
    p = copy()
    set_param(p, "controlled", "width", 2200)
    assert build(p).returncode == 0
    assert failed(p) == set()
    man = json.load(open(os.path.join(p, "manifest.json"), encoding="utf-8"))
    assert abs(stl_extent(p, 1) - man["variant"]["width"]) < 1.0


def test_hand_edit_of_cut_list_fails():
    p = copy()
    edit(p, "materials/cut-list.csv", lambda s: re.sub(r"^(P37,Perch,T45x95,\d+,)(\d+)", lambda m: m.group(1) + "1999", s, flags=re.M))
    f = failed(p)
    assert {"rebuild.derived_current", "manifest.hashes", "drawings.match_cut_list"} <= f, f


def test_unknown_price_is_shown_as_unknown_not_zero():
    p = copy()
    edit(p, "materials/prices.csv", lambda s: s.replace(",14.00,", ",,"))
    assert build(p).returncode == 0
    assert failed(p) == set()
    with open(os.path.join(p, "materials", "bom.csv"), encoding="utf-8") as f:
        b = {r["item"]: r for r in csv.DictReader(f)}
    assert b["S6x100"]["unit_price_eur"] == "unknown" and b["S6x100"]["line_total_eur"] == "unknown"


def test_zero_in_place_of_an_unknown_price_fails():
    p = copy()
    edit(p, "materials/bom.csv", lambda s: re.sub(r"(,S6x160,.*?),unknown,unknown,", r"\1,0.00,0.00,", s))
    assert "bom.arithmetic_and_unknowns" in failed(p)


def test_wrong_line_total_fails():
    p = copy()
    edit(p, "materials/bom.csv", lambda s: re.sub(r",73\.11,(\d+\.\d\d),", ",73.11,1.00,", s, count=1))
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
    edit(p, "commissioning/test-record.csv", lambda s: re.sub(r"^T3,,,B,,,(.*?),,", r"T3,2027-05-01,someone,B,,2 mm,\1,pass,", s, flags=re.M))
    assert "status.no_unearned_claims" in failed(p)


def test_missing_drawing_fails():
    p = copy()
    os.remove(os.path.join(p, "design", "drawings", "CH-004-nests-perches-doors.svg"))
    assert "manifest.files_present" in failed(p)


def test_external_resource_in_offline_page_fails():
    p = copy()
    edit(p, "pack.html", lambda s: s.replace("</body>", '<img src="https://example.org/x.png"></body>'))
    assert "offline.no_external_loads" in failed(p)


def test_heavy_snow_fails_the_calculation_gate():
    p = copy()
    set_param(p, "duty", "snow_sk_kN_m2", 6.0)
    assert build(p).returncode == 0
    assert "calc.strength_and_stiffness" in failed(p)


def test_weak_anchors_fail_the_stability_gate():
    p = copy()
    set_param(p, "duty", "anchor_design_capacity_kN", 1.0)
    assert build(p).returncode == 0
    assert "calc.stability" in failed(p)


def test_a_failing_welfare_rule_fails_the_gate():
    p = copy()
    edit(p, "engineering/calculations/results.json",
         lambda s: s.replace('"pass": true,\n      "provided": "', '"pass": false,\n      "provided": "', 1))
    assert "calc.welfare_rules" in failed(p)


def test_too_few_nests_fails_the_welfare_rule():
    p = copy()
    set_param(p, "welfare", "hens_per_nest", 5)
    proc = build(p)
    if proc.returncode == 0:
        # the build adds nests; if they fit, the rule still holds
        assert all(r["pass"] for r in results(p)["rules"])
    else:
        assert "nest units do not fit" in proc.stdout + proc.stderr


def test_out_of_range_parameter_is_refused():
    p = copy()
    set_param(p, "controlled", "flock_hens", 200)
    assert build(p).returncode != 0


def test_screw_too_close_to_a_loaded_end_is_refused():
    """Rails cut flush with the end frames put the corner screw inside Table 8.2's loaded end distance."""
    p = copy()
    set_param(p, "fixing", "rail_end_extension", 0)
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.2/8.4 set-out not met" in proc.stdout + proc.stderr


def test_post_bolt_too_high_in_the_skid_is_refused():
    p = copy()
    set_param(p, "fixing", "post_bolt_z", 170)
    proc = build(p)
    assert proc.returncode != 0 and "Table 8.4" in proc.stdout + proc.stderr


def test_a_failing_setout_row_fails_the_check():
    p = copy()
    edit(p, "engineering/calculations/results.json", lambda s: s.replace('"ok": true', '"ok": false', 1))
    assert "calc.fastener_setout" in failed(p)


def test_anchor_force_missing_from_the_guide_fails():
    p = copy()
    t = "%.1f kN" % results(p)["stability"]["anchor_tension_kN"]
    edit(p, "operation/operating-guide.md", lambda s: s.replace(t, "some kN"))
    assert "calc.anchor_force_stated" in failed(p)


def test_an_open_step_solid_fails():
    p = copy()
    edit(p, "design/cad/chicken-house.step",
         lambda s: re.sub(r"(CLOSED_SHELL\('',\()#\d+,", r"\1", s, count=1))
    assert "docs_standard.step_okh_nameplate" in failed(p)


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
