#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks for AC-BP-CS revision A: the crosscut sled.

The geometry comes from design/parameters.json, so a change to the measured
saw or a controlled dimension changes these results in the same run:

    python3 engineering/calculations/calc.py

Methods: the AC calculation library (accalc) version 3, copied beside this
file: workshop.runner sizes the mitre-slot runners, workshop.five_cut sizes
the fence correction from the five-cut test, workshop.clamp_friction gives
the slip resistance of the knob-clamped length stops. Limit states after
EN 1995-1-1 (Eurocode 5); material values C24 from EN 338:2016 Table 1 and
birch plywood from the Metsä Wood formwork technical data (weaker direction).
Assumptions are listed in ASSUMPTIONS and copied into results.md.
These are digital checks only: they do not replace the physical tests in
commissioning/acceptance-tests.md.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import accalc  # noqa: E402
from accalc.report import check  # noqa: E402
from accalc.workshop import clamp_friction, five_cut, runner  # noqa: E402

PACK = os.path.abspath(os.path.join(HERE, "..", ".."))
CALC_LIBRARY = accalc.VERSION
G = 9.81

ASSUMPTIONS = [
    "A1: the saw section of design/parameters.json holds reference placeholders; the builder measures the saw and re-runs this file and tools/model.py before building.",
    "A2: the torque-preload relation T = K F d with K = 0.2 for plain dry steel threads; hand-tightened knobs scatter widely, so the checks use a low torque and a low friction coefficient.",
    "A3: the epoxied M8 nut in the plywood arm cap resists 1200 N uplift (parameters.json materials.insert_uplift_assumed_N); this is an assumption, not a tested value: the independent review and physical test T6 must confirm it.",
    "A4: the guard through-bolts are tightened to 5 N m; the joint is checked as staying clamped, so friction at the block-fence interface is not needed for S9.",
    "A5: runners of hardwood are fitted in the season of use; PE-UHMW bar is the alternative for a stable fit. A timber runner moves with humidity.",
    "A6: the five-cut test board is turned the same way between cuts with the same edge to the fence, and is at least 200 mm between the measurements.",
    "A7: plywood strengths use the weaker direction of the Metsä Wood formwork data; C24 values from EN 338:2016 Table 1.",
]


def main():
    raw = open(os.path.join(PACK, "design", "parameters.json"), "rb").read()
    p = json.loads(raw)
    sha12 = hashlib.sha256(raw).hexdigest()[:12]
    c = p["controlled"]
    saw = p["saw"]
    hw = p["hardware"]
    duty = p["duty"]
    mat = p["materials"]
    sf = duty["safety_factor"]

    checks = []

    # S1, S2: the runners slide in the slots with at least the method's minimum
    # clearances; workshop.runner enforces the method's own limits as well.
    r = runner(saw["slot_width"], saw["slot_depth"], c["runner_clearance"], c["runner_bottom"])
    checks.append(check("S1", "runner width leaves at least 0.05 mm side clearance in the slot",
                        r["width"] + 0.05, saw["slot_width"], "mm",
                        "runner %.2f mm in a %.1f mm slot" % (r["width"], saw["slot_width"])))
    checks.append(check("S2", "runner thickness leaves at least 0.5 mm below it in the slot",
                        r["thickness"] + 0.5, saw["slot_depth"], "mm",
                        "runner %.2f mm in a %.1f mm slot; the runner never bears on the slot floor" % (r["thickness"], saw["slot_depth"])))

    # S3, S4: the five-cut fence correction. The adjusting slot must take the
    # correction for a badly out fence; the test board must be long enough.
    arm = hw["adjust_y"] - hw["pivot_y"]
    fc = five_cut(100.0, 105.0, 600.0, arm)  # 5 mm/m error on a 600 mm board
    checks.append(check("S3", "the fence adjusting slot takes the correction for a 5 mm/m fence error",
                        abs(fc["move_mm"]), hw["adjust_slot_length"] / 2, "mm",
                        "5 mm/m gives %.3f mm at the adjusting screw (arm %.0f mm); the slot takes %.1f mm each way"
                        % (fc["move_mm"], arm, hw["adjust_slot_length"] / 2)))
    checks.append(check("S4", "the five-cut test board is long enough for the method",
                        200.0, 600.0, "mm", "the worked example measures over 600 mm; the method needs 200 mm or more"))

    # S5: a length stop must not slip under the work's side push.
    cl = clamp_friction(duty["stop_hand_torque_Nm"], hw["stop_bolt_d"], hw["steel_friction"],
                        hw["clamp_faces"], hw["nut_factor"])
    checks.append(check("S5", "a knob-clamped length stop resists the work's side push with the safety factor",
                        duty["work_side_push_N"] * sf, cl["resistance"], "N",
                        "%.0f N m on M8 gives %.0f N preload and %.0f N slip resistance (mu %.2f, %d faces)"
                        % (duty["stop_hand_torque_Nm"], cl["preload"], cl["resistance"], hw["steel_friction"], hw["clamp_faces"])))

    # S6: the guard stud's preload against the epoxied nut's assumed uplift.
    preload = duty["guard_hand_torque_Nm"] * 1000.0 / (hw["nut_factor"] * hw["guard_stud_d"])
    checks.append(check("S6", "the guard stud preload is within the epoxied nut's assumed uplift (assumption A3)",
                        preload, mat["insert_uplift_assumed_N"], "N",
                        "%.0f N m on M8 gives %.0f N; assumed uplift resistance %.0f N - confirm by review and test T6"
                        % (duty["guard_hand_torque_Nm"], preload, mat["insert_uplift_assumed_N"])))

    # S7: the hold-down block bears on the work without crushing it.
    block_area = 40.0 * 60.0
    f_cd = mat["f_c_0_k"] * mat["k_mod_short"] / mat["gamma_M_timber"]
    checks.append(check("S7", "the hold-down block's bearing pressure on the work is low",
                        preload / block_area, f_cd, "N/mm2",
                        "%.0f N over a 40 x 60 mm block; C24 f_c,0,d = %.1f N/mm2" % (preload, f_cd)))

    # S8: the arm cap as a cantilever from the reaction block to the stud.
    cantilever = (c["fence_x"] - 45) - (c["fence_x"] - 60)  # reaction block front to stud
    moment = preload * cantilever
    width, thick = 60.0, c["base_thickness"]
    w_el = width * thick ** 2 / 6.0
    i_el = width * thick ** 3 / 12.0
    stress = moment / w_el
    f_md = mat["plywood_f_m_k"] * mat["k_mod_short_plywood"] / mat["gamma_M_plywood"]
    deflection = preload * cantilever ** 3 / (3 * mat["plywood_E_mean"] * i_el)
    checks.append(check("S8", "the guard arm cap's bending and deflection under the hold-down force",
                        stress, f_md, "N/mm2",
                        "%.0f N at %.0f mm from the block: stress %.2f N/mm2, deflection %.3f mm"
                        % (preload, cantilever, stress, deflection)))

    # S9: the guard reaction block stays clamped to the fence under the arm's moment.
    fence_preload = duty["fence_hand_torque_Nm"] * 1000.0 / (hw["nut_factor"] * hw["guard_bolt_d"])
    bolt_spacing = 108.0 - 75.0
    leg_moment = preload * (c["fence_x"] - (c["fence_x"] - 60))
    checks.append(check("S9", "the guard reaction block's through-bolts keep the block clamped to the fence",
                        leg_moment, fence_preload * bolt_spacing, "Nmm",
                        "%.0f N m at the fence; bolt preload %.0f N over %.0f mm spacing gives %.0f Nmm"
                        % (leg_moment, fence_preload, bolt_spacing, fence_preload * bolt_spacing)))

    # S10: a stop plate registers the full thickness of the heaviest work.
    checks.append(check("S10", "a stop plate registers the full work thickness",
                        c["work_thickness_max"], c["stop_plate_height"], "mm",
                        "work up to %.0f mm thick; the plate stands %.0f mm above the base"
                        % (c["work_thickness_max"], c["stop_plate_height"])))

    passed = all(x["pass"] for x in checks)
    governing = max(checks, key=lambda x: x["utilisation"])

    # Mass estimate from the parameters (plywood 12.2 kg/m2 for 18 mm, C24 420 kg/m3).
    ply_kg_m2 = 12.2
    base_kg = c["base_length"] / 1000 * c["base_width"] / 1000 * ply_kg_m2
    fence_kg = 0.045 * 0.095 * c["fence_length"] / 1000 * 420
    guard_kg = 2 * (0.045 * 0.060 * 0.045 * 420      # reaction blocks
                    + 0.080 * 0.060 * ply_kg_m2      # arm caps
                    + 0.040 * 0.060 * ply_kg_m2)     # hold-down blocks
    stops_kg = 2 * (0.070 * 0.060 * ply_kg_m2)
    runners_kg = 2 * (c["runner_length"] / 1000 * r["width"] / 1000 * r["thickness"] / 1000 * 700)
    mass = base_kg + fence_kg + guard_kg + stops_kg + runners_kg + 0.5  # + hardware

    result = {
        "pack": "AC-BP-CS",
        "revision": "A",
        "parameters_sha256_12": sha12,
        "calc_library": CALC_LIBRARY,
        "checks": checks,
        "calc_checks_pass": passed,
        "governing_utilisation": round(governing["utilisation"], 3),
        "governing_check": governing["id"],
        "model_checks": "design/model.json checks C1 to C14 are run by tools/model.py, not by this file",
        "notes": {
            "runner_width_mm": round(r["width"], 2),
            "runner_thickness_mm": round(r["thickness"], 2),
            "five_cut_example": fc,
            "stop_preload_N": round(cl["preload"], 1),
            "stop_resistance_N": round(cl["resistance"], 1),
            "guard_preload_N": round(preload, 1),
            "sled_mass_kg": round(mass, 1),
        },
        "assumptions": ASSUMPTIONS,
    }
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
        f.write("\n")

    lines = [
        "# Calculations: AC-BP-CS revision A",
        "",
        "Digital checks only; they do not replace the physical tests in commissioning/acceptance-tests.md.",
        "Parameters sha256 (12): `%s`. Calculation library: accalc v%s." % (sha12, CALC_LIBRARY),
        "",
        "## Checks",
        "",
        "| ID | Check | Action | Resistance | Utilisation | Pass |",
        "|---|---|---|---|---|---|",
    ]
    for x in checks:
        lines.append("| %s | %s | %.3g %s | %.3g %s | %.3f | %s |"
                     % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"],
                        x["utilisation"], "yes" if x["pass"] else "NO"))
    lines += ["", "Notes:"]
    lines += ["- " + x["notes"] for x in checks]
    lines += ["", "Governing check: %s at %.3f." % (governing["id"], governing["utilisation"]),
              "", "Worked example (five-cut): %s" % json.dumps(fc),
              "", "Mass estimate: %.1f kg (plywood 12.2 kg/m2, C24 420 kg/m3, plus 0.5 kg hardware)." % mass,
              "", "## Assumptions", ""]
    lines += ["- " + a for a in ASSUMPTIONS]
    lines.append("")
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    print("AC-BP-CS revision A: %d checks, %s; governing %s %.3f; mass %.1f kg"
          % (len(checks), "PASS" if passed else "FAIL", governing["id"], governing["utilisation"], mass))
    for x in checks:
        if not x["pass"]:
            print("FAIL %s %s" % (x["id"], x["title"]))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
