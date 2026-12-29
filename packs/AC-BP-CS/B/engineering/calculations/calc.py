#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-CS revision B (crosscut sled).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. The methods come
from the AC calculation library (accalc version 3), copied beside this file. The geometry of the
blade, the cut and the parts is checked by tools/model.py. Digital checks do not replace the tests in
commissioning/acceptance-tests.md.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import accalc  # noqa: E402
from accalc.fasteners import screw_axial_eta, washer_bearing  # noqa: E402
from accalc.report import check  # noqa: E402
from accalc.workshop import clamp_friction, five_cut, runner, tip_ratio  # noqa: E402

G = 9.81
ASSUMPTIONS = [
    "A1: the values under saw in design/parameters.json are references. The builder measures the saw, replaces them and runs tools/model.py and this file before cutting.",
    "A2: preload follows T = K F d with K = 0.2. Hand torque scatters widely: tests T4 to T6 check what the clamps hold.",
    "A3: friction 0.2 between wood faces and 0.15 between steel and wood, the low end of the usual ranges.",
    "A4: each F-clamp on the travel stop presses with 1000 N or more. Test T3 pushes against it.",
    "A5: the structural screws give f_ax,k 11 N/mm2 or more, f_head,k 10.5 N/mm2 or more in softwood at 350 kg/m3, and 7.9 kN in tension. Confirm them in the assessment of the screw bought.",
    "A6: the T-nut's flange is 20 mm or more across.",
    "A7: the six fence screws nearest the hold-downs carry the hold-down force; the glue and the other four are not counted.",
    "A8: polycarbonate values are typical ones for solid sheet, not a maker's.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def masses(c, s, h, m):
    """(name, kg, x of the centre in mm) for the parts that travel."""
    rho = m["rho_mean"] * 1e-9
    T, FX = c["base_thickness"], c["fence_x"]
    rw, rt = s["slot_width"] - c["runner_clearance"], s["slot_depth"] - c["runner_bottom"]
    ply = m["ply_mass"] * 1e-6
    return [
        ("base", ply * c["base_length"] * c["base_width"], c["base_length"] / 2),
        ("runners", 2 * m["beech_rho"] * 1e-9 * c["base_length"] * rw * rt, c["base_length"] / 2),
        ("foot", rho * c["foot_depth"] * c["foot_height"] * c["fence_length"], c["foot_depth"] / 2),
        ("fence", rho * c["fence_thickness"] * c["fence_height"] * c["fence_length"], FX - c["fence_thickness"] / 2),
        ("exit block", rho * c["foot_depth"] * c["exit_block_width"] * c["exit_block_height"], c["foot_depth"] / 2),
        ("bridge", rho * c["bridge_thickness"] * c["bridge_height"] * c["base_width"], c["bridge_x"] + c["bridge_thickness"] / 2),
        ("ledger", rho * 45 * c["ledger_width"] * c["ledger_height"], FX + 22.5),
        ("cover", m["pc_rho"] * 1e-9 * (c["base_length"] - FX) * c["cover_width"] * c["cover_thickness"], (FX + c["base_length"]) / 2),
        ("brackets and pads", 2 * rho * 45 * c["bracket_length"] * c["bracket_height"] + 2 * ply * c["pad_size"] ** 2, FX + 22.5),
        ("stop plate", ply * c["stop_plate_width"] * c["stop_plate_height"], FX + T / 2),
        ("hardware (estimate)", 0.7, FX - 20)]


def run(p):
    c, s, h, d, m = (p[k] for k in ("controlled", "saw", "hardware", "duty", "materials"))
    sf, k = d["safety_factor"], m["k_mod_short"] / m["gamma_M"]
    T, FX, R = c["base_thickness"], c["fence_x"], s["blade_diameter"] / 2
    area = lambda do, di: math.pi / 4 * (do ** 2 - di ** 2)  # noqa: E731
    fb = m["bearing_factor"] * m["f_c_90_k"] * k
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    r = runner(s["slot_width"], s["slot_depth"], c["runner_clearance"], c["runner_bottom"])
    arm = 2 * h["foot_bolt_y"]
    fc = five_cut(100.0, 112.0, 600.0, arm)
    add("the adjusting slot takes the correction for a fence 5 mm/m out", abs(fc["move_mm"]),
        (h["foot_slot_length"] - h["foot_bolt_hole"]) / 2, "mm",
        "an offcut 12 mm wider at one end over 600 mm is 5 mm/m; the fence moves %.2f mm at the adjusting bolt, %.0f mm from the pivot" % (fc["move_mm"], arm))

    # Fence on the base: two bolts, friction between foot and base (one face).
    Ff = clamp_friction(d["foot_torque_Nm"], h["bolt_d"], d["wood_friction"], 1, d["nut_factor"])
    end = c["fence_length"] / 2
    one = d["push_N"] * sf * (end + h["foot_bolt_y"]) / arm
    add("the fence does not slip on the base when pushed at one end", one, Ff["resistance"], "N",
        "%.0f N at the fence's end puts %.0f N on the nearer bolt; %.0f N m gives %.0f N preload and friction 0.2 on one face. The two lock screws are not counted"
        % (d["push_N"] * sf, one, d["foot_torque_Nm"], Ff["preload"]))

    # Hold-down: the stud presses the work, the fence is pulled up about the foot's rear edge.
    N = d["pad_torque_Nm"] * 1000 / (d["nut_factor"] * h["bolt_d"])
    xs = FX + 22.5
    bolt = N * xs / h["foot_bolt_x"]
    note["pad_force_N"], note["foot_bolt_force_N"] = round(N, 1), round(bolt, 1)
    add("the fence stays tight on the base under the hold-downs", bolt, Ff["preload"], "N",
        "%.1f N m on the knob gives %.0f N on the work, %.1f mm in front of the foot's rear edge; the bolt is %.0f mm from it and takes %.0f N; compared with the bolt's preload"
        % (d["pad_torque_Nm"], N, xs, h["foot_bolt_x"], bolt))
    slot_loss = (h["foot_slot_length"] - h["foot_bolt_hole"]) * h["foot_bolt_hole"]
    top = area(h["washer10_outer"], h["washer10_inner"]) - slot_loss
    need = max(bolt * sf, Ff["preload"])
    add("the washer on the foot does not crush the timber, over the adjusting slot", need, fb * top, "N",
        "the larger of the preload and 1.5 times the hold-down's pull; M10 large washer 30 mm, less the slot: %.0f mm2 at 3 f_c,90" % top)
    add("the base's plywood holds the bolt's washer", need, fb * area(h["washer10_outer"], h["washer10_inner"]), "N",
        "under the base, in the counterbore; softwood's f_c,90 used for the birch plywood, which is stronger")
    # Fence to foot: moment about the foot's top edge, screws in tension.
    lever = c["base_thickness"] + c["foot_height"] - h["fence_screw_z"]
    pull = 2 * N * sf * (22.5 + c["fence_thickness"]) / lever
    ax = screw_axial_eta(h["screw_d"], h["screw90_length"] - c["fence_thickness"], h["screw90_thread"], m["rho_k"], m["screw_f_ax_k"],
                         m["screw_rho_a"], m["screw_f_tens_k"], m["k_mod_short"], m["gamma_M"], 1.25, h["screw_head"], m["screw_f_head_k"], m["rho_k"])
    add("the screws from fence to foot hold the hold-downs' pull", pull / h["fence_screws_inner"], ax["FaxRd"], "N",
        "both hold-downs, 1.5 times %.0f N, %.1f mm from the joint; screws %.0f mm below the foot's top edge; six of ten counted (A7). Withdrawal %.0f N, head %.0f N (design)"
        % (N, 22.5 + c["fence_thickness"], lever, ax["FaxRd_thread"], k * ax["FheadRk"]))
    # Bracket on the fence.
    lb = c["bracket_z"] + c["bracket_height"] - h["bracket_bolt_z"]
    tb = N * sf * 22.5 / lb / 2
    pre = Ff["preload"]
    w8 = fb * area(h["washer8_outer"], h["bolt_d"] + 1)
    add("the bracket stays tight on the fence", tb * 2 / sf, 2 * pre, "N",
        "the bracket's pull about its top edge, %.0f mm above the bolts, against the two bolts' preload" % lb)
    add("the bracket's washers do not crush the timber", max(pre, tb), w8, "N", "M8 large washer 24 mm at 3 f_c,90; the preload governs")
    add("friction holds the bracket up, without the bolts bearing on the timber", N * sf, 2 * pre * d["wood_friction"], "N",
        "1.5 times the hold-down force against friction 0.2 under two bolts at %.0f N each" % pre)
    add("the T-nut does not pull into the bracket", N * sf, fb * area(h["tnut_flange"], h["tnut_hole"]), "N", "flange 20 mm (A6), pushed up against the bracket's underside")
    add("the pad does not mark the work", N, m["f_c_90_k"] * k * c["pad_size"] ** 2, "N", "40 x 40 mm pad on softwood, f_c,90")
    # Length stop.
    st = clamp_friction(d["stop_torque_Nm"], h["bolt_d"], d["steel_friction"], 1, d["nut_factor"])
    push = d["stop_push_N"] * sf
    couple = push * (c["stop_z"] - T) / c["stop_bolt_spacing"]
    add("the length stop does not slip along the fence", push, 2 * st["resistance"], "N",
        "two bolts at %.0f N m; friction 0.15 on one face each" % d["stop_torque_Nm"])
    add("the length stop does not turn: its two bolts bear on the slot", couple,
        0.082 * (1 - 0.01 * h["bolt_d"]) * m["rho_k"] / (1.35 + 0.015 * h["bolt_d"]) * h["bolt_d"] * c["fence_thickness"] * k, "N",
        "the push at the base's level, %.0f mm below bolts %.0f mm apart; embedment across the grain, EN 1995-1-1 (8.31) to (8.33)" % (c["stop_z"] - T, c["stop_bolt_spacing"]))
    # Travel stop.
    add("the travel stop holds the pushed sled", d["push_N"] * sf, 2 * d["clamp_force_N"] * d["steel_friction"], "N",
        "two F-clamps at %.0f N (A4), friction 0.15 under the block only" % d["clamp_force_N"])
    # Timber left above the kerf ties the two halves.
    hz = c["base_thickness"] + c["bridge_height"] - c["blade_height_max"]
    M = d["lift_one_end_N"] * sf * c["base_width"] / 2
    fm = m["f_m_k"] * k
    add("the bridge alone carries the sled lifted by one end, after the kerf is cut", M / (c["bridge_thickness"] * hz ** 2 / 6), fm, "N/mm2",
        "%.0f N at %.0f mm from the kerf; %.0f mm of timber left above it; the fence is not counted" % (d["lift_one_end_N"] * sf, c["base_width"] / 2, hz))
    b_net = c["fence_height"] - 9
    Mf = d["push_N"] * sf * (end - h["foot_bolt_y"])
    add("the fence does not break when pushed at its end", Mf / (b_net * c["fence_thickness"] ** 2 / 6), fm, "N/mm2",
        "%.0f mm past the bolt; the fence without its foot, less the stop's slot" % (end - h["foot_bolt_y"]))
    # Cover.
    L = c["bridge_x"] - (FX + 45)
    I = c["cover_width"] * c["cover_thickness"] ** 3 / 12
    defl = d["cover_load_N"] * L ** 3 / (48 * m["pc_E"] * I)
    add("a hand leaning on the cover does not press it onto the blade", defl, c["base_thickness"] + c["bridge_height"] - c["blade_height_max"] - 10, "mm",
        "%.0f N in the middle of %.0f mm; 10 mm kept in hand" % (d["cover_load_N"], L))
    add("the cover does not yield", sf * d["cover_load_N"] * L / 4 / (I / (c["cover_thickness"] / 2)), m["pc_strength"], "N/mm2", "the same load, times 1.5")
    # Tipping off the front of the table with the sled drawn back.
    ms = masses(c, s, h, m)
    W = sum(x[1] for x in ms)
    cog = sum(x[1] * x[2] for x in ms) / W
    chord = math.sqrt(R ** 2 - (R - c["blade_height_max"] + T) ** 2)
    edge = FX + c["work_width_max"] + chord + 5 - s["table_front_to_axis"]
    hx = FX - c["fence_thickness"] / 2
    ratio = tip_ratio(W * G, cog - edge, d["hand_down_N"], hx - edge, 0.0, 0.0)
    add("the sled does not tip off the table's front edge when drawn back for the widest work", sf, ratio, "-",
        "%.1f kg with its centre %.0f mm from the trailing edge, table edge at %.0f mm; %.0f N of hands on the fence; the work's own weight, which helps, is left out"
        % (W, cog, edge, d["hand_down_N"]))
    note.update(mass_kg=round(W, 1), centre_of_mass_mm=round(cog), runner_width_mm=round(r["width"], 2), runner_thickness_mm=round(r["thickness"], 2),
                blade_reach_at_stop_mm=round(chord - c["stop_gap"], 1), five_cut_example=fc, masses_kg={x[0]: round(x[1], 2) for x in ms})
    return out, note


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    p, sha12 = load(pack)
    checks, note = run(p)
    ok = all(x["pass"] for x in checks)
    gov = max(checks, key=lambda x: x["utilisation"])
    res = {"pack": p["document"]["id"], "revision": p["document"]["revision"], "parameters_sha256_12": sha12, "calc_library": accalc.VERSION,
           "checks": checks, "calc_checks_pass": ok, "governing_utilisation": round(gov["utilisation"], 3), "governing_check": gov["id"],
           "notes": note, "assumptions": ASSUMPTIONS}
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    L = ["# Calculations: AC-BP-CS revision B", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Results used elsewhere", "", "- Runner for the reference slot: %.2f x %.2f mm." % (note["runner_width_mm"], note["runner_thickness_mm"]),
          "- Mass %.1f kg, centre of mass %d mm from the trailing edge." % (note["mass_kg"], note["centre_of_mass_mm"]),
          "- At the travel stop the blade reaches %.1f mm behind the fence face at the base's top." % note["blade_reach_at_stop_mm"],
          "- Five-cut example: %.2f mm/m, move the adjusting end %.2f mm." % (note["five_cut_example"]["mm_per_m"], note["five_cut_example"]["move_mm"]),
          "", "## Assumptions", ""] + ["- " + a for a in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-CS revision B: %d checks, %s; governing %s %.3f; %.1f kg" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"], note["mass_kg"]))
    for x in checks:
        print("  %s %.3f %s%s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
