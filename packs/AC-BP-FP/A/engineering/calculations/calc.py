#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-FP revision A (fruit press).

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
from accalc import timber  # noqa: E402
from accalc.report import check  # noqa: E402

ASSUMPTIONS = [
    "A1: the jack gives 2 t at most. The shop's page states no overload valve. The factor of 1.5 is the margin.",
    "A2: the jack's foot covers 90 x 90 mm or more. It stands on one block or more, which spreads its load at 45 degrees.",
    "A3: fruit lies in the form at 0.9 kg a litre and is pressed to about a third of its thickness. Between 50 and 65 % of its weight becomes juice.",
    "A4: a hand on the lever pushes sideways with 60 N.",
    "A5: aspen across the grain carries 2 N/mm2 and weighs 450 kg/m3.",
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
    c, j, q, m = (p[k] for k in ("controlled", "jack", "load", "material"))
    g, out, f = 9.81, [], q["factor"]
    ply = timber.PLY_FORM_18

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))
    b, h, t = c["member_b"], c["beam_h"], c["ply"]
    P, area = f * j["force"], c["pack"] ** 2
    kt, kp = m["k_mod"] / timber.GAMMA_M["timber"], m["k_mod"] / timber.GAMMA_M["plywood"]
    span, wide = 2 * c["rod_y"], 3 * b
    bar = j["force"] / area * 10
    add("the fruit gets the pressure wanted", q["aim"] / 1e5, bar, "bar", "%.0f N on %d x %d mm" % (j["force"], c["pack"], c["pack"]))
    M = P * (span / 4 - c["pad_l"] / 8)
    add("the head beam does not break in bending", M / timber.rect(wide, h)["W"], timber.fm_d(timber.C24, m["k_mod"], h), "N/mm2", "three beams 45 x 145 on %d mm between the rods, load spread over %d mm" % (span, c["pad_l"]))
    add("nor in shear", timber.shear_stress(P / 2, wide, h), kt * timber.C24["fvk"], "N/mm2", "%.0f N at each end, loads multiplied" % (P / 2))
    add("the head beam is not crushed above its pad", P / (wide * (c["pad_l"] + 60)), kt * timber.C24["fc90k"], "N/mm2", "EN 1995-1-1 6.1.5: length of the pad and 30 mm on each side, no other increase")
    ends = 2 * b * (c["plate_w"] + 60) + b * (c["plate_w"] + 30 + c["mid_half"] - c["rod_y"] - c["plate_w"] / 2)
    add("the beams are not crushed under the end plates", P / 2 / ends, kt * timber.C24["fc90k"], "N/mm2", "the same rule; the middle beam ends at the plate")
    add("the rods hold", P / 4, 0.9 * m["rod_u"] * m["rod_as"] / 1.25, "N", "four rods M12, EN 1993-1-8 Table 3.4")
    d_hole, rx = c["rod_d"] + 1, (b + t) / 2
    arm = b + t - rx
    add("the end plates do not bend", P / 2 / 3 * arm, m["f_y"] * (c["plate_w"] - d_hole) * c["plate_t"] ** 2 / 4, "Nmm", "a third of the end load on each beam, %.1f mm from rod to the middle of the outer beam; plastic" % arm)
    add("the ram pad brings the load to the outer beams", P / 3 * (b + t), 2 * m["f_y"] * c["plate_w"] * c["plate_t"] ** 2 / 4, "Nmm", "two plates 80 x 10 on each other; the plywood above them not counted; plastic")
    press = P / area
    over = (c["pack"] - wide - 2 * t) / 2
    bed = 2 * t
    add("the bed holds where it stands out over the beams", 1.5 * press * over / bed, kp * ply["fr"], "N/mm2", "shear between the layers, %.1f mm out" % over)
    foot = j["base"] + 2 * c["block_t"]
    out_ = (c["pack"] - foot) / 2
    add("the pressing plate holds round the jack", 1.5 * press * out_ / (2 * t), kp * ply["fr"], "N/mm2", "shear between the layers, %.0f mm out from the block; bending is %.1f N/mm2 of %.1f" % (out_, press * out_ ** 2 / 2 / ((2 * t) ** 2 / 6), kp * ply["fm"]))
    share = (c["slats"] * c["slat_w"] / c["rack"]) ** 2
    add("the slats are not crushed where they cross", press / share, kt * m["aspen_f"], "N/mm2", "%.0f %% of the area carries" % (100 * share))
    # weights
    wood = (2 * (4 * 0 + 2 * 2 * (c["post_y"] + c["post_w"]) + 2 * c["mid_half"]) * b * h + (2 * (c["open"] + 2 * h) + 4 * (c["base_z"] + h) + 2 * c["foot_l"]) * b * c["post_w"]) * timber.C24["rho_mean"] / 1e9
    sheet = (12 * c["post_w"] * h + 2 * c["bed_x"] * c["bed_y"] + 2 * c["rack"] ** 2 + 6 * c["block"] ** 2 + 2 * (wide + 2 * t) * c["pad_l"]) * t * m["ply_rho"] / 1e9
    racks = 5 * 2 * c["slats"] * c["rack"] * c["slat_w"] * c["slat_t"] * m["aspen_rho"] / 1e9
    steel = 6 * (wide + 2 * t) * c["plate_w"] * c["plate_t"] * 7.85e-6 + 4 * 0.72 + 0.3
    mass = wood + sheet + racks + steel + j["mass"] + 1.0
    level = c["base_z"] + 2 * h + c["open"] - h
    back = -c["foot_x"]
    add("the press does not tip when the lever is pulled", f * q["push"] * level, mass * g * back, "Nmm", "%.0f N at %.0f mm, empty press, over the back ends of the feet" % (q["push"], level))
    fruit = c["layers"] * area * c["layer"] / 1e9 * m["pulp_rho"]
    note = dict(mass=round(mass, 1), bar=round(bar, 1), fruit=round(fruit, 1), low=round(0.5 * fruit), high=round(0.65 * fruit), length=c["foot_l"], width=round(2 * (c["post_y"] + c["post_w"] + b)), height=round(c["base_z"] - c["rod_out"] + c["rod_l"]),
                spare=round(c["open"] - 2 * t * 3 - 1 - 2 * c["plate_t"] - c["layers"] * c["layer"] - (c["layers"] + 1) * 2 * c["slat_t"] - 2 * c["block_t"] - j["low"]), rod=round(P / 4 / f), end=round(j["force"] / 2))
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
    L = ["# Calculations: AC-BP-FP revision A", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`. Loads are multiplied by %.1f." % (sha12, accalc.VERSION, p["load"]["factor"]), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Weights and measures", "", "- Press %.1f kg. One filling is %.1f kg of fruit, about %d to %d kg of juice." % (note["mass"], note["fruit"], note["low"], note["high"]), "- %.1f bar on the fruit at 2 t. Each rod then carries %d N." % (note["bar"], note["rod"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-FP revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
