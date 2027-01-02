#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-PM revision A (paving slab mould).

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
from accalc.report import check  # noqa: E402

ASSUMPTIONS = [
    "A1: the heaviest load is one wheel of a barrow or a person's heel, 1500 N. A barrow with 100 l of wet concrete weighs about 260 kg, 60 % of it on the wheel. No cars, no tractors.",
    "A2: the slab lies on a compacted bed of 0.05 N/mm3 and may have lost it under its middle, supported only near two opposite edges, 350 mm apart. The load's print has a radius of 50 mm.",
    "A3: after a day at 15 degrees or more the concrete carries 0.5 N/mm2 in bending. Not measured; colder concrete needs longer.",
    "A4: cement 3.1 kg/l, sand and stone 2.65 kg/l, 2 % trapped air, fresh concrete 2350 kg/m3 or 24 kN/m3.",
    "A5: tamping by hand presses 5 kPa sideways on a wall, over its whole height, on top of the wet concrete's own pressure. Not measured. A vibrating table is not covered.",
    "A6: a wedge tapped in with a mallet of 300 g presses with 300 N; friction between wet wood and film is 0.2.",
    "A7: the plywood bends with 7000 N/mm2 across its thickness, in either direction.",
    "A8: the concrete reaches class C30/37. The test bar checks it; nothing else does.",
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
    c, s, x, m = (p[k] for k in ("controlled", "slab_duty", "mix", "mould_duty"))
    g, out = 9.81, []

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    b, t = c["slab"], c["slab_t"]
    size = max(1.6 - t / 1000, 1)
    fd = size * s["fctk"] * s["alpha_pl"] / s["gamma_C"]
    P = s["gamma_Q"] * s["wheel"]
    W = b * t ** 2 / 6
    add("a slab with nothing under its middle carries a barrow's wheel", P * s["span"] / 4 / W, fd, "N/mm2", "%.0f N in the middle, spanning %.0f mm; plain concrete C30/37 in bending, %.2f x %.1f x %.1f / %.1f" % (P, s["span"], size, s["fctk"], s["alpha_pl"], s["gamma_C"]))
    stiff = (s["E_c"] * t ** 3 / (12 * (1 - s["nu"] ** 2) * s["bed_k"])) ** 0.25
    add("a corner carries the wheel on a full bed", 3 * P / t ** 2 * (1 - (s["contact"] * math.sqrt(2) / stiff) ** 0.6), fd, "N/mm2", "Westergaard's corner formula, radius of relative stiffness %.0f mm. With no bed under the corner it would be %.1f N/mm2 and break: bed the corners" % (stiff, 3 * P / t ** 2))
    slab_kg = b * b * t * x["rho_fresh"] / 1e9
    q = slab_kg * g / b
    add("a slab one day old can be lifted at two edges", 2 * q * b ** 2 / 8 / W, s["fct_day1"] / 1.5, "N/mm2", "own weight doubled for a jerk")
    p_wall = (m["rho_wet"] * t / 1000 + m["tamp"]) / 1000
    line = p_wall * t
    Iw = t * c["ply"] ** 3 / 12
    length = 2 * (c["side"] + c["stub"] + c["ply"]) + 2 * b + 2 * c["ply"] + c["bar_w"]
    width = 2 * c["batten"] + 2 * c["ply"] + b + c["gap"] + c["pack"]
    step = length / 2 - c["wedge_1"]
    bow = lambda span: 5 * line * span ** 4 / (384 * m["E_ply"] * Iw)
    add("the long wall stays straight between the wedges", bow(step), m["bow"], "mm", "%.1f kPa over the full height, wedges %.0f mm apart, each part taken as simply supported" % (p_wall * 1000, step))
    add("a cross wall stays straight with one side full and the other empty", bow(b), m["bow"], "mm", "%.0f mm between its housings" % b)
    wall_len = length - 2 * c["side"]
    need = s["gamma_Q"] * line * wall_len
    hold = 3 * m["wedge_push"]
    add("the wedges press harder than the concrete", need, hold, "N", "three pairs of %.0f N; the wall is %.0f mm long" % (m["wedge_push"], wall_len))
    slope = (c["wedge_thick"] - c["wedge_thin"]) / c["wedge_l"]
    add("a wedge does not slide back by itself", slope, 2 * m["mu"] / (1 - m["mu"] ** 2), "-", "slope 1 in %.0f against friction on both its faces" % (1 / slope))
    d, inb = 5, 90 - c["batten"] - c["ply"]
    fax = 0.52 * d ** -0.5 * inb ** -0.1 * m["rho_k"] ** 0.8
    pull = fax * d * inb * min(d / 8, 1) * m["k_mod"] / m["gamma_M"]
    add("the screws keep the cleat from tipping over", s["gamma_Q"] * hold / 5, pull, "N", "three screws 5 x 90, %.0f mm in the bearers, and two 5 x 60 from below, all taken as the weaker 5 x 90; the push acts at half the cleat's height, so each screw pulls as much as it is pushed; EN 1995-1-1 8.7.2 with d = 5 instead of 6 or more" % inb)
    fh = 0.082 * m["rho_k"] * d ** -0.3
    lat = 0.4 * fh * d * inb * m["k_mod"] / m["gamma_M"]
    add("the same screws hold against the push and the pull together", (s["gamma_Q"] * hold / 5 / pull) ** 2 + (s["gamma_Q"] * hold / 5 / lat) ** 2, 1, "-", "sideways %.0f N against %.0f N a screw, thread as smooth shank, friction left out" % (s["gamma_Q"] * hold / 5, lat))
    vol = (2 * b * b + c["bar_w"] * b) * t / 1e6
    ply = (length * width + 2 * wall_len * t + 4 * (b + 2 * c["housing"]) * t) * c["ply"] / 1e9 * m["rho_ply"]
    wood = (2 * length + 3 * width + 3 * c["wedge_l"]) * c["batten"] ** 2 / 1e9 * m["rho_wood"]
    empty = ply + wood
    full = empty + vol / 1000 * x["rho_fresh"]
    Ib = 2 * c["batten"] ** 4 / 12
    add("the filled mould hardly sags when two people carry it by its ends", 5 * (full * g / length) * length ** 4 / (384 * m["E_wood"] * Ib), 2, "mm", "%.0f kg; only the two cleats counted" % full)
    add("one person lifts a slab", slab_kg, m["lift_one"], "kg", "%.0f x %.0f x %.0f mm" % (b, b, t))
    add("two people lift the filled mould", full / 2, m["lift_two"], "kg", "mould %.1f kg, concrete %.1f kg; fill it where it stays if you can" % (empty, full - empty))
    made = (x["cement"] / x["rho_cement"] + (x["sand"] + x["stone"]) / x["rho_stone"] + x["water"]) / (1 - x["air"] / 100)
    add("one batch fills one mould", vol, made, "l", "%.1f + %.1f + %.1f + %.2f kg make %.1f l" % (x["cement"], x["sand"], x["stone"], x["water"], made))
    Wb = c["bar_w"] * t ** 2 / 6
    test = s["bar_test"] * 4 * Wb / s["bar_span"] / g
    note = dict(slab_kg=round(slab_kg, 1), empty_kg=round(empty, 1), full_kg=round(full, 1), volume_l=round(vol, 1), batch_l=round(made, 1), cement_m3=round(x["cement"] / made * 1000), wc=round(x["water"] / x["cement"], 2), test_kg=math.ceil(test), test_mpa_per_kg=round(g * s["bar_span"] / 4 / Wb, 4), length=length, width=width, height=2 * c["batten"] + c["ply"] - c["batten"] + t, slabs_m2=round(1e6 / b ** 2, 2), cement_slab=round(x["cement"] / 2, 2))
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
    L = ["# Calculations: AC-BP-PM revision A", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Concrete, weights, test bar", "", "- One batch: %.1f l for %.1f l of mould; %d kg of cement in a cubic metre; water to cement %.2f." % (note["batch_l"], note["volume_l"], note["cement_m3"], note["wc"]),
          "- Slab %.1f kg; mould %.1f kg empty, %.1f kg full." % (note["slab_kg"], note["empty_kg"], note["full_kg"]),
          "- Test bar 50 x 50 mm on supports 350 mm apart: %d kg hung from its middle, hanger included, bend it with %.1f N/mm2. Each kilogram adds %.4f N/mm2." % (note["test_kg"], p["slab_duty"]["bar_test"], note["test_mpa_per_kg"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-PM revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:110]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
