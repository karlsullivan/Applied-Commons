#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-FD revision A (food dryer).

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
    "A1: aspen without knots: 350 kg/m3 (5 % value), bending strength 18 N/mm2. Lower than graded spruce; aspen is not sold by strength.",
    "A2: wool 0.037 W/mK, wood 0.13 W/mK. Air in the duct takes 11 W/m2K from the plates with the fans on, 7 W/m2K without, heat rays included. Wood stays sound for hours at 120 C.",
    "A3: fruit holds 85 % water. 1.6 g of air pass the vents each second, from the vent size and a pressure of 1 to 3 Pa. Not measured.",
    "A4: a thermal fuse may open 15 K below its rated temperature when it stays there for long.",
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
    c, q, m, e = (p[k] for k in ("controlled", "load", "material", "electrical"))
    g, out, f = 9.81, [], q["factor"]

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))
    kd = m["k_mod"] / m["gamma"]
    # wood and hanging
    strip = c["strip_t"] * c["board_t"] * m["aspen_rho"] / 1e9
    tray = strip * (4 * c["tray"] - 4 * c["board_t"]) + (c["mesh"] / 1000) ** 2 * 2.1
    rack = strip * (4 * c["rack_h"] + 4 * (c["tray"] + 4 + 2 * c["board_t"]) + 2 * (c["rack_h"] - 56)) + 12 * c["runner_w"] * c["board_t"] * c["tray"] * m["aspen_rho"] / 1e9
    full = rack + c["trays"] * tray + q["food_max"]
    span = c["tray"] - 2 * c["board_t"]
    add("a tray's cross piece bears a hand", f * q["press"] * span / 4 / (c["board_t"] * c["strip_t"] ** 2 / 6), m["aspen_f"] * kd, "N/mm2", "%.0f N in the middle of %.0f mm" % (q["press"], span))
    fh = 0.082 * (1 - 0.01 * 4) * m["aspen_k"]
    add("a runner's screws carry a tray pressed down at one end", f * (q["press"] + tray * g), 0.4 * fh * c["runner_w"] * 4 * kd, "N", "one screw 4 x 40 alone; wood crushed over the runner's thickness, 0.4 for the screw leaning")
    pull = f * q["pull"] * full * g
    fax = 0.52 * 8 ** -0.5 * 60 ** -0.1 * m["aspen_k"] ** 0.8
    add("one ceiling hook holds the whole rack", pull, fax * 8 * 60 * kd, "N", "%.1f kg, doubled for a tug; hook 8 mm, 60 in the joist, the other hook gone" % full)
    lean = math.sqrt(c["chain_l"] ** 2 - ((c["tray"] - c["strip_t"]) / 2) ** 2) / c["chain_l"]
    add("two of the four bolts hold the whole rack", pull / 2 / lean, 0.082 * (1 - 0.01 * 6) * m["aspen_k"] * 6 * c["board_t"] * kd, "N", "M6 pressing on a post %.0f thick; the chains lean, %.2f of their pull is upwards" % (c["board_t"], lean))
    # electricity
    r = e["res"] / e["per_bank"]
    amp = e["volt"] / r
    bank = e["volt"] * amp
    one = bank / e["per_bank"]
    heat = bank * e["banks"]
    total = heat + 2 * e["fan_w"]
    add("current through a thermal fuse", amp, e["cut_amp"], "A", "%.0f resistors of %.0f ohm side by side: %.0f W a bank" % (e["per_bank"], e["res"], bank))
    add("current from the adapter", total / e["volt"] + 0.1, 0.8 * e["amp"], "A", "two banks, two fans, relay; 80 %% of %.2f A" % e["amp"])
    add("current through the relay", 2 * amp, e["relay_a"], "A", "both banks over one contact")
    area = 2 * c["plate_w"] * c["plate_h"] / 1e6
    hot = e["air_set"] + 5 + bank / (area * m["film"])
    still = e["air_set"] + 5 + bank / (area * m["film_still"])
    add("the plate stays below what its fuse holds", hot, e["cut_plate"] - e["hold"], "C", "air of %.0f C at the switch's upper tolerance and %.0f W on %.3f m2" % (e["air_set"] + 5, bank, area))
    add("a resistor on the hot plate", one, e["res_w"] * (e["res_max"] - hot) / (e["res_max"] - 25), "W", "rated %.0f W at 25 C, nothing left at %.0f C" % (e["res_w"], e["res_max"]))
    # warmth
    t, k, wd = c["frame"] / 1000, m["wool"], m["wood"]
    skin = 2 * c["ply"] / 1000 / wd + 0.17
    pt = c["frame"] + 2 * c["ply"]
    a3 = lambda w, d, h: 2 * (w * d + w * h + d * h) / 1e6
    mean = (a3(c["in_w"], c["in_d"], c["in_h"]) + a3(c["in_w"] + 2 * pt, c["in_d"] + 2 * pt, c["in_h"] + 2 * pt)) / 2
    ua = mean * (0.72 / (t / k + skin) + 0.28 / (t / wd + skin))
    dT = q["air"] - q["room"]
    lost, blown = ua * dT, q["vent"] * 1.005 * dT
    add("the heat keeps %.0f C with the vents open" % q["air"], lost + blown, total, "W", "%.0f W through the walls, %.0f W out of the vents, room %.0f C" % (lost, blown, q["room"]))
    add("wood stays cool enough until the air fuse opens", e["cut_air"], m["wood_max"], "C", "relay stuck, vents shut: the air would reach %.0f C" % (q["room"] + total / ua))
    spare = (total - lost - blown) / 2450
    hours = lambda kg: kg * (1 - (1 - q["wet"]) / (1 - q["left"])) / spare / 3.6
    carry = spare / q["vent"]
    plys = (2 * a3(c["in_w"], c["in_d"], c["in_h"]) / 2 + 2 * a3(c["in_w"] + 2 * pt, c["in_d"] + 2 * pt, c["in_h"] + 2 * pt) / 2) * c["ply"] / 1000 * m["ply_rho"]
    cab = plys + 15.4 * 0.045 ** 2 * 420 + mean * 0.72 * 0.045 * 35 + 2 * area / 2 * c["plate_t"] * 2.7 + 2.5
    water = lambda kg: kg * (1 - (1 - q["wet"]) / (1 - q["left"]))
    note = dict(mass=round(cab + rack + 6 * tray), rack=round(rack + 6 * tray), tray=round(tray, 1), full=round(full), area=round(6 * (span / 1000) ** 2, 2), heat=round(heat), power=round(total), plate=round(hot), still=round(still), ua=round(ua, 1), stuck=round(q["room"] + total / ua), water=round(water(q["food"]), 1),
                hours=round(hours(q["food"])), hours_max=round(hours(q["food_max"])), kwh=round(hours(q["food"]) * total / 880, 1), grams=round(1000 * (carry + 0.007)), width=round(c["in_w"] + 2 * pt), depth=round(c["in_d"] + 2 * pt), height=round(c["foot"] + c["in_h"] + 2 * pt), low=round(lost), blown=round(blown))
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
    L = ["# Calculations: AC-BP-FD revision A", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`. Loads are multiplied by %.1f." % (sha12, accalc.VERSION, p["load"]["factor"]), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Weights and measures", "", "- Cabinet with rack and trays %d kg; rack with empty trays %d kg, with 5 kg of food %d kg; one tray %.1f kg. Six trays hold %.2f m2." % (note["mass"], note["rack"], note["full"], note["tray"], note["area"]), "- The walls lose %.1f W for each degree. Heater %d W, with fans %d W." % (note["ua"], note["heat"], note["power"]), "- Plates: about %d C with the fans on, about %d C if they stop." % (note["plate"], note["still"]), "- 3 kg of fresh fruit give up %.1f kg of water: about %d hours and %.1f kWh. 5 kg: about %d hours. The last water leaves more slowly than the heat allows; not counted. The air leaves with about %d g of water in each kg." % (note["water"], note["hours"], note["kwh"], note["hours_max"], note["grams"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-FD revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
