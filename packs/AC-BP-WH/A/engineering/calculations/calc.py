#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-WH revision A (wheel hoe).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. The geometry is checked by
tools/model.py. Digital checks do not replace the tests in commissioning/acceptance-tests.md.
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
from accalc.fasteners import embedding_bolt, splitting  # noqa: E402
from accalc.report import check  # noqa: E402

ASSUMPTIONS = [
    "A1: the soil resists as in the field trial of source S1: 384 N for a cut 450 wide and 30 deep, 0.028 N/mm2, dry loam, weeds one month old. That draft was itself worked out from a soil resistance, not read from a scale. Wet clay and old turf resist several times more. Test T5 measures it.",
    "A2: the wheel takes 15 % of the hoe's weight to roll on loose soil.",
    "A3: the wood is taken as C16 whatever is bought; outdoor work, short loads.",
    "A4: birch plywood bends at 30 N/mm2 or more in any direction and weighs 680 kg/m3.",
    "A5: a 6201 bearing carries 3000 N standing still.",
    "A6: the loads of 300, 600 and 1500 N are chosen, not measured: a person of 80 kg who runs into a stone, or lets the hoe drop off a kerb.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def run(p):
    c, q, s, t = (p[k] for k in ("controlled", "load", "soil", "material"))
    g, out, f = 9.81, [], q["factor"]

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    wood = t["k_mod"] / t["gamma_M"]
    ply = t["k_mod"] / t["gamma_ply"]
    d = c["rod_d"]
    # weight
    m_ply = (2 * c["cheek_l"] * c["cheek_h"] + 2 * math.pi / 4 * c["wheel_d"] ** 2 + 4 * c["pack_w"] * c["pack_h"]) * c["ply"] * t["ply_rho"] / 1e9
    m_wood = (c["pole_l"] * c["pole_h"] + c["pack_h"] * c["pole_h"] + c["grip_l"] * c["pole_b"]) * c["pole_b"] * t["rho_wood"] / 1e9
    flat_l = c["inner"] + 2 * c["bar_t"] + 2 * (c["leg"] + c["stop"] + c["leg_top"]) - 2 * (2 * (c["bend_r"] + c["bar_t"]) - math.pi / 2 * (c["bend_r"] + 0.44 * c["bar_t"]))
    m_flat = flat_l * c["bar_w"] * c["bar_t"] * 7.85e-6
    rods = 3 * c["rod_short"] + 2 * c["rod_long"] + c["rod_grip"]
    mass = m_ply + m_wood + m_flat + rods * 0.72e-3 + 12 * 0.032 + 0.1
    # work
    soil = s["draft"] / (s["width"] * s["depth"])
    width = c["inner"] + 2 * c["bar_t"]
    roll = s["rolling"] * mass * g
    push = {k: soil * width * k + roll for k in (10, 15, 20, 30, 50)}
    add("a person can push the hoe at 30 mm depth", push[30], s["most"], "N", "%.0f N of soil on a blade %.0f wide, %.0f N to roll" % (push[30] - roll, width, roll))
    # pole
    arm = c["grip_at"] - c["lock_r"]
    w_pole = c["pole_b"] * c["pole_h"] ** 2 / 6 * (1 - (d / c["pole_h"]) ** 3)
    add("the pole does not break at the lock rod", f * q["hand"] * arm / w_pole, t["f_m"] * wood, "N/mm2", "%.0f N square to the pole, %.0f mm from the lock rod, hole taken off" % (q["hand"], arm))
    lock = q["hand"] * c["grip_at"] / c["lock_r"]
    pin = lock - q["hand"]
    fh = embedding_bolt(d, t["rho_k"], 90)
    add("the rods do not crush the pole", f * lock / (d * c["pole_b"]), fh * wood, "N/mm2", "%.0f N on the lock rod, %.0f N on the pivot, across the grain" % (lock, pin))
    he = c["pole_h"] / 2
    split = 14 * c["pole_b"] * math.sqrt(he / (1 - he / c["pole_h"]))
    add("the rods do not split the pole", f * pin, split * wood, "N", "EN 1995-1-1 equation 8.4, rods in the middle of %.0f; the greater shear is %.0f N" % (c["pole_h"], pin))
    root = math.pi * t["rod_root"] ** 3 / 32
    add("the lock rod does not bend", f * lock / 2 * (c["ply"] / 2 + c["pole_b"] / 4), t["rod_y"] * root, "Nmm", "carried by both cheeks, lever from the middle of a cheek to the middle of half the pole")
    # cheeks
    grip_z = c["pole_z"] + c["grip_at"] * math.sin(math.radians(c["angle_3"])) + (c["pole_h"] / 2 - c["notch"] + c["pole_b"] / 2) * math.cos(math.radians(c["angle_3"]))
    tilt = q["hand"] * (grip_z + 30) / c["tool_x"]
    h = c["cheek_h"]
    holes = sum((c["cheek_z"] + h / 2 - z) ** 2 for z in (c["pivot_z"], c["pivot_z"] + c["stop"])) * d
    net = 2 * c["ply"] * (h ** 3 / 12 - holes) / (h / 2)
    add("the cheeks do not break at the stirrup's holes", f * tilt * c["tool_x"] / net, t["ply_f"] * ply, "N/mm2", "%.0f N straight forward at the highest grip, blade caught: the wheel then carries %.0f N" % (q["hand"], tilt))
    # wheel
    load_w = max(q["wheel"], tilt)
    lever = (c["gap"] / 2 + c["ply"] / 2) - (c["ply"] - c["bear_b"] / 2)
    add("the axle does not bend", f * load_w / 2 * lever, t["rod_y"] * root, "Nmm", "%.0f N on the wheel, %.1f mm from the middle of a bearing to the middle of a cheek" % (load_w, lever))
    add("the bearings carry the wheel", f * load_w / 2, t["bearing_c0"], "N", "half on each of two")
    add("the bearings do not work loose in the wood", f * load_w / 2 / (c["bear_d"] * c["bear_b"]), 0.6 * t["ply_f"] * ply, "N/mm2", "seat %.0f x %.0f; plywood on its edge taken at 60 %% of its bending strength" % (c["bear_d"], c["bear_b"]))
    # stirrup
    leg_w = c["bar_t"] * (c["bar_w"] ** 3 - (d + 0.5) ** 3) / (6 * c["bar_w"])
    add("a leg of the stirrup does not bend", f * q["jolt"] * c["leg"] / leg_w, t["f_y"], "N/mm2", "%.0f N on one corner, all of it on one leg; hole of 12.5 taken off" % q["jolt"])
    add("the blade does not bend upwards", f * q["jolt"] * c["inner"] / 8 / (c["bar_w"] * c["bar_t"] ** 2 / 6), t["f_y"], "N/mm2", "%.0f N under its middle, ends held by the bent corners, new blade" % q["jolt"])
    stop = q["jolt"] * c["leg"] / c["stop"]
    piv = stop + q["jolt"]
    add("the stirrup's pivot rod does not bend", f * piv * 10, t["rod_y"] * root, "Nmm", "%.0f N from one leg, taken to act 10 mm outside its support in the packer; the stop rod gets %.0f N" % (piv, stop))
    fh_ply = 0.11 * (1 - 0.01 * d) * 610
    add("the rods do not crush the packers", f * piv * 4 / (3 * c["ply"] * d), fh_ply * t["k_mod"] / t["gamma_M"], "N/mm2", "%.0f N at the end of a rod: the outermost wood taken to get four times the mean over 54 mm" % piv)
    # grip
    lever_g = c["grip_l"] / 2 - 50
    w_grip = (c["pole_b"] - d) * c["pole_b"] ** 2 / 6
    add("the grip does not break", f * q["hand"] / 2 * lever_g / w_grip, t["f_m"] * wood, "N/mm2", "%.0f N on each end, %.0f mm from the middle; hole taken off" % (q["hand"] / 2, lever_g))
    add("the grip does not twist off the pole", f * q["uneven"] * lever_g / (0.208 * c["pole_b"] ** 3), t["f_v"] * wood, "N/mm2", "one hand pushes %.0f N more than the other; glue face 45 x 45 alone, without notch and rod" % q["uneven"])
    heights = []
    for k in (1, 2, 3):
        a = math.radians(c["angle_%d" % k])
        heights.append(round(c["pole_z"] + c["grip_at"] * math.sin(a) + (c["pole_h"] / 2 - c["notch"] + c["pole_b"] / 2) * math.cos(a)))
    a = math.radians(c["angle_1"])
    length = c["wheel_d"] / 2 + c["pole_x"] + (c["pole_l"] - c["pole_end"]) * math.cos(a) + c["pole_h"] / 2 * math.sin(a)
    note = dict(mass=round(mass, 1), flat=round(flat_l), rods=round(rods), push={str(k): round(x) for k, x in push.items()}, grip=heights, width=round(width), length=round(length), height=round(heights[2] + 25), across=round(c["grip_l"]),
                swing=round(math.degrees(math.atan((c["stop_hole"] - d) / 2 / c["stop"])), 1), travel=round((c["stop_hole"] - d) / c["stop"] * c["leg"]), area=round(s["speed"] * 60 * width / 1000), soil=round(soil * 1000, 1))
    return out, note


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    p, sha12 = load(pack)
    checks, note = run(p)
    ok = all(x["pass"] for x in checks)
    gov = max(checks, key=lambda x: x["utilisation"])
    res = {"pack": p["document"]["id"], "revision": p["document"]["revision"], "parameters_sha256_12": sha12, "calc_library": accalc.VERSION,
           "checks": checks, "calc_checks_pass": ok, "governing_utilisation": round(gov["utilisation"], 3), "governing_check": gov["id"], "notes": note, "assumptions": ASSUMPTIONS}
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    L = ["# Calculations: AC-BP-WH revision A", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`. Loads are multiplied by %.1f." % (sha12, accalc.VERSION, p["load"]["factor"]), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Push at each depth", "", "Soil as in A1. A person keeps up %.0f N without tiring and %.0f N for a short time (source S1)." % (p["soil"]["steady"], p["soil"]["most"]), "", "| Depth, mm | Push, N |", "|---|---|"]
    L += ["| %s | %d |" % (k, x) for k, x in note["push"].items()]
    L += ["", "## Weight and lengths", "", "- Whole hoe %.1f kg." % note["mass"], "- Flat bar for the stirrup %d mm before bending, rods %d mm in all." % (note["flat"], note["rods"]),
          "- Grip %d, %d or %d mm above the ground." % tuple(note["grip"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-WH revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
