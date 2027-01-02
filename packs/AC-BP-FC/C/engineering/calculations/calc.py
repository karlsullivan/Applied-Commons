#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-FC revision C (fruit crusher).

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
    "A1: PE-HD (PE 300 or PE 500) yields at 20 N/mm2, runs wet and slow against stainless steel at up to 5 N/mm2 and weighs 950 kg/m3.",
    "A2: the teeth are 5 mm stainless screws with a core of 3.4 mm. A stuck stone presses on the middle of one head.",
    "A3: crushing takes 6 kJ for each kg of apples, a person turns with 75 W. Taken from the size of motors on bought mills, not measured.",
    "A4: the person cranking keeps 300 N on the tread.",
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
    c, q, m = (p[k] for k in ("controlled", "load", "material"))
    g, out, f = 9.81, [], q["factor"]

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))
    F, d, pin = f * q["hand"], m["rod_root"], c["pin_d"]
    T = F * c["handle_r"]
    fy = m["rod_y"] / 1.1
    wb, wt = math.pi * d ** 3 / 32, math.pi * d ** 3 / 16
    nb, nt = wb - pin * d ** 2 / 6, wt - pin * d ** 2 / 6
    mises = lambda M, W, tw, Wt: math.hypot(M / W, math.sqrt(3) * tw / Wt)
    yb = c["inner_y"] / 2 + c["board_t"] + c["disc_t"] / 2
    face = c["wheel_y"] + c["wheel_t"]
    add("the shaft holds at the bearing beside the wheel", mises(F * (c["handle_y"] - yb), wb, T, wt), fy, "N/mm2", "%.0f N on the grip, %.0f mm outside the bearing" % (F, c["handle_y"] - yb))
    add("the shaft holds at the wheel's cross pin", mises(F * (c["handle_y"] - face), nb, T, nt), fy, "N/mm2", "hole of %.0f taken off" % pin)
    tip = c["drum_d"] / 2 + c["tooth"]
    jam = T / tip
    half = c["disc_n"] * c["disc_t"] / 2
    rings = [-half + c["disc_t"] * (i // 2) + (5, 15)[i % 2] for i in range(2 * c["disc_n"])]

    def bend(y, at, way):
        """Bending at y (0: middle of the drum, wheel side positive) from a jam at ring `at`; the grip pushes with (1) or against (-1) it."""
        far = (jam * (yb - at) - way * F * (c["handle_y"] - yb)) / (2 * yb)
        return abs(far * (y + yb) - jam * max(0, y - at))
    spot = -(half - 4 - pin / 2)
    Md, at, way = max((bend(spot, a, w), a, w) for a in rings for w in (1, -1))
    add("the shaft holds at the drum's cross pin", mises(Md, nb, T, nt), fy, "N/mm2", "%.0f Nmm of bending there, the worst of a jam at any ring (here %.0f from the drum's middle, on the pin's side) with the grip pushing either way; hole taken off; with the jam at the middle %.0f Nmm" % (Md, abs(at), max(bend(spot, 0, w) for w in (1, -1))))
    add("the cross pins are not cut", T / c["rod_d"], 0.6 * 700 * 14.2 / 1.25, "N", "M5 A4-70, cut at both sides of the shaft")
    arm = pin * ((c["pin_l"] / 2) ** 2 - (c["rod_d"] / 2) ** 2)
    add("the drum's groove holds the pin", T / arm, m["pe_y"] / 1.25, "N/mm2", "%.0f Nmm over a pin of %.0f" % (T, c["pin_l"]))
    add("the wheel's groove holds the pin", T / arm, m["ply_embed"] * m["k_mod"] / m["gamma"], "N/mm2", "the clamping of the nut not counted")
    far = F * (c["handle_y"] + yb) / (2 * yb)
    share = (yb + rings[-1]) / (2 * yb)
    add("the plastic bearings carry shaft and jam", (far + jam * share) / (c["tube_d"] * c["disc_t"]), m["pe_run"], "N/mm2", "%.0f N from the grip and %.0f of the %.0f N at the teeth, jammed at the ring next to the wheel" % (far, jam * share, jam))
    add("one tooth holds when a stone jams it", jam * c["tooth"] / 2, 1.7 * math.pi * m["screw_root"] ** 3 / 32 * m["screw_y"] / 1.1, "Nmm", "the whole push on one head; plastic")
    wood = (2 * c["rail_l"] + 4 * (c["shaft_z"] - 40) + 2 * 2 * (yb + c["board_t"] * 0 - c["disc_t"] / 2 + 2 * c["timber_b"]) + c["rail_l"]) * c["timber_b"] * c["timber_h"] * 420e-9
    sx = c["front_x"] - c["back_x"] + 2 * c["board_t"]
    aspen = (10 * (sx + c["inner_y"]) * c["board_h"] + 4 * c["batten_l"] * c["batten_w"] + 2 * 156 * 70 + 220 * 38) * c["board_t"] * m["aspen_rho"] / 1e9
    drum = math.pi / 4 * c["drum_d"] ** 2 * c["disc_n"] * c["disc_t"] * m["pe_rho"] / 1e9
    wheel = math.pi / 4 * c["wheel_d"] ** 2 * c["wheel_t"] * m["ply_rho"] / 1e9
    mass = wood + aspen + drum + wheel + (2 * c["block"] ** 2 + c["breaker_h"] * 164) * 20 * m["pe_rho"] / 1e9 + 0.61 * 1.3 + 64 * 0.005 + 0.6
    add("it does not tip while someone cranks", f * q["work"] * (c["shaft_z"] + c["handle_r"]), (mass * g + q["foot"]) * c["rail_l"] / 2, "Nmm", "%.0f N forwards at the top of the turn, one foot on the tread" % q["work"])
    Mu = max(bend(a, a, w) for a in rings for w in (1, -1))
    add("the shaft holds under a jammed ring", mises(Mu, wb, T, wt), fy, "N/mm2", "%.0f Nmm, the worst ring and direction; the drum's own stiffness not counted" % Mu)
    time = q["fruit"] * q["energy"] / q["power"] / 60
    hop = (c["front_x"] - c["back_x"]) * c["inner_y"] * (280 - tip) / 1e6
    note = dict(mass=round(mass), drum=round(drum, 1), wheel=round(wheel, 1), minutes=round(time), jam=round(jam / f), hopper=round(hop, 1), length=round(c["rail_l"] + 2 * c["timber_b"]), width=round(c["inner_y"] / 2 + c["board_t"] + 2 * c["timber_b"] + c["handle_y"] + 50), height=round(c["shaft_z"] + 280), gap=round(c["front_x"] - c["breaker_t"] - c["shims"] * c["shim"] - tip, 1))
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
    L = ["# Calculations: AC-BP-FC revision C", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`. Loads are multiplied by %.1f." % (sha12, accalc.VERSION, p["load"]["factor"]), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Weights and measures", "", "- Crusher %d kg; drum %.1f kg, wheel %.1f kg. The hopper holds %.1f litres above the teeth." % (note["mass"], note["drum"], note["wheel"], note["hopper"]), "- One filling of the press, %.0f kg, takes about %d minutes of cranking by A3." % (p["load"]["fruit"], note["minutes"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-FC revision C: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
