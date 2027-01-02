#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-PG revision B (grow light and heated tray).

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
    "A1: of the strip maker's highest figure 80 % reaches the open air: less than the best figure, a warm strip, the varnish, a little lost voltage and age. 1000 lumens of white light carry 15 micromoles a second; the source gives 7 % either way. Each millimetre of strip shines like a matt surface. Light thrown back by walls and white wood is left out.",
    "A2: a core of 0.22 mm2 copper has 0.085 ohm a metre. Reels differ, copper-clad aluminium has more: step 7 measures the reel and cuts to 7.5 ohm.",
    "A3: a clear lid or film over the trays lets 4.5 W/m2K through, from the sand to the air of the room. The insulation board conducts 0.035 W/mK. An open wet tray loses about three times as much, mostly by drying.",
    "A4: wet sand weighs 2000 kg/m3, a watered module tray 5.5 kg.",
    "A5: the aluminium angle is 1.5 mm thick; the shop page does not say. 14 of the strip's 20 W a metre turn into heat; the bar gives off 10 W/m2K.",
    "A6: the battens are not graded; taken as C16 with 9000 N/mm2.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def field(lines, x0, x1, flux, h, area, nx=25, ny=13):
    """Light on a level face h below matt line lamps: mean, lowest and highest of a grid. flux in umol/s per mm."""
    vals = []
    for i in range(nx):
        x = area[0] + (area[1] - area[0]) * i / (nx - 1)
        for j in range(ny):
            y = area[2] + (area[3] - area[2]) * j / (ny - 1)
            s = 0.0
            for b in lines:
                u = x0 + 10
                while u < x1:
                    r2 = (x - u) ** 2 + (y - b) ** 2 + h * h
                    s += h * h / (r2 * r2)
                    u += 20
            vals.append(s * flux * 20 / math.pi * 1e6)
    return sum(vals) / len(vals), min(vals), max(vals)


def run(p):
    c, b, li, ht, t = (p[k] for k in ("controlled", "bench", "light", "heat", "material"))
    g, out = 9.81, []

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    # light
    lines = [c["bar_%d" % k] + c["flange"] / 2 for k in range(1, 7)]
    x0 = (b["length"] - c["strip_l"]) / 2
    flux = li["lumen"] * li["keep"] / 1000 * li["umol_klm"] / 1000
    tx, ty = (b["length"] - c["tray_l"]) / 2, (b["width"] - c["tray_w"]) / 2
    tray = (tx, tx + c["tray_l"], ty, ty + c["tray_w"])
    top = (50, b["length"] - 50, 40, b["width"] - 40)
    f = lambda h, a: field(lines, x0, x0 + c["strip_l"], flux, h, a)
    mean, low, high = f(li["height"], tray)
    day = 3600 * li["hours"] / 1e6
    heights = {h: (f(h, tray)[0], f(h, top)[0]) for h in (225, 300, 375, 450, 525, 600)}
    metres = 6 * c["strip_l"] / 1000
    watts = metres * li["watt"]
    add("the lamp alone gives seedlings on the heated tray a full day's light", li["dli"], mean * day, "mol/m2 a day", "%.0f umol/m2s on average, %.0f mm below the strips, %.0f h; lowest %.0f, highest %.0f" % (mean, li["height"], li["hours"], low, high))
    add("the light is even over the heated tray", li["even"], low / mean, "-", "lowest over mean; over the whole bench top the corners get %.0f %% of the mean" % (100 * f(li["height"], top)[1] / f(li["height"], top)[0]))
    face = 2 * (c["flange"] + c["fin"]) / 1000
    warm = 14 / (face * 10)
    add("the strip stays cool enough for its varnish", ht["air_hot"] + warm + 5, 60, "C", "air of %.0f C; the bar runs %.0f K warmer, the strip 5 K more" % (ht["air_hot"], warm))
    amp = watts / 2 / li["volt"]
    add("an adapter is not loaded over nine tenths", watts / 2, 0.9 * li["adapter"], "W", "three bars on each of two adapters: %.0f W, %.2f A" % (watts / 2, amp))
    r_lead = 2 * ht["lead_l"] * ht["lead_ohm"]
    drop = amp * r_lead + amp / 3 * 2 * 0.7 * ht["core_ohm"] / 2
    add("little voltage is lost on the way to the strips", drop, 0.03 * li["volt"], "V", "%.1f m of 1.5 mm2, then 0.7 m of alarm cable with two cores side by side for each pole" % ht["lead_l"])
    # heat
    area = c["tray_l"] * c["tray_w"] / 1e6
    edge = 2 * (c["tray_l"] + c["tray_w"]) / 1000 * (c["xps"] / 2 + c["sand"]) / 1000 * 3.5
    ua = area * ht["u_cover"] + area / (c["xps"] / 1000 / ht["xps_l"] + 0.2) + edge
    power = li["volt"] ** 2 / (ht["ohm"] + r_lead) ** 2 * ht["ohm"]
    need = ua * (ht["set"] - ht["air"])
    add("the cable holds the sand warm with lids on the trays", need, power, "W", "%.0f C in air of %.0f C; %.0f W/m2 at full power. Without lids it holds about %.0f C" % (ht["set"], ht["air"], power / area, ht["air"] + power / (ua + 2 * ht["u_cover"] * area)))
    current = li["volt"] / (ht["ohm"] - 0.3 + r_lead)
    add("the heating cable does not overload its adapter", current * li["volt"], 0.9 * li["adapter"], "W", "loop at its lowest allowed %.1f ohm" % (ht["ohm"] - 0.3))
    cable = ht["ohm"] / ht["core_ohm"] / ht["cores"]
    room = c["runs"] * c["run_l"] / 1000 + (c["runs"] - 1) * math.pi / 2 * c["pitch"] / 1000
    add("the cable fits in its rows", cable, room + 1.5, "m", "%.1f m for %.1f ohm; %d rows of %.0f mm take %.1f m, up to 1.5 m may stay in the two tails" % (cable, ht["ohm"], c["runs"], c["run_l"], room))
    sun = mean / 4.6 * area
    stuck = ht["room"] + (power + sun) / ua
    add("a thermostat that sticks does not burn anybody", stuck, 55, "C", "full power without end, lids on, lamp on (%.0f W of light on the tray), air of %.0f C. Seedlings die of it" % (sun, ht["room"]))
    per_m = power / cable
    core = stuck + per_m / (2 * math.pi * 0.3) * math.log(4 * 12 / 4) + 3
    add("the cable's own insulation stands that", core, 70, "C", "%.1f W a metre in dry sand" % per_m)
    # loads
    sand = area * c["sand"] / 1000 * t["sand_wet"]
    wood = (2 * (c["tray_l"] + 44) + 2 * c["tray_w"] + 4 * (c["tray_w"] + 44)) * c["side_h"] * c["side_t"] * t["rho_wood"] / 1e9
    box = wood + area * c["xps"] / 1000 * 33 + 1.5
    foot = (c["tray_l"] + 44) * (c["tray_w"] + 44) / 1e6
    full = sand + box + 4 * t["tray_wet"]
    add("the bench carries the full tray", full / foot, b["load"], "kg/m2", "%.0f kg of wet sand, box %.0f kg, four module trays %.0f kg" % (sand, box, 4 * t["tray_wet"]))
    ybar = (c["flange"] * c["alu_t"] * c["alu_t"] / 2 + (c["fin"] - c["alu_t"]) * c["alu_t"] * (c["fin"] + c["alu_t"]) / 2) / (c["alu_t"] * (c["flange"] + c["fin"] - c["alu_t"]))
    a1, a2, h2 = c["flange"] * c["alu_t"], (c["fin"] - c["alu_t"]) * c["alu_t"], c["fin"] - c["alu_t"]
    inertia = c["flange"] * c["alu_t"] ** 3 / 12 + a1 * (ybar - c["alu_t"] / 2) ** 2 + c["alu_t"] * h2 ** 3 / 12 + a2 * (c["alu_t"] + h2 / 2 - ybar) ** 2
    bar_m = (a1 + a2) * t["rho_alu"] / 1e6 + 0.03
    span = b["length"] - c["b"]
    add("a light bar does not sag visibly", 5 * bar_m * g / 1000 * span ** 4 / (384 * t["E_alu"] * inertia), span / 300, "mm", "%.2f kg a metre, resting on both battens" % bar_m)
    lamp = 6 * bar_m * (b["length"] - 10) / 1000 + 2 * c["b"] ** 2 * c["batten_l"] * t["rho_wood"] / 1e9 + 0.8
    f_d = t["f_m"] * t["k_mod"] / t["gamma_M"]
    lever = c["hole_1"] + (c["holes"] - 1) * c["hole_step"] - b["up"] - b["slat"] / 2
    net = (c["b"] ** 3 - 10 * c["b"] ** 2) / 6
    add("a post stands a pull at the lamp", 1.5 * t["push"] / 2 * lever / net, f_d, "N/mm2", "%.0f N sideways at the highest hole, one end's two posts take it, all on one of them; hole of 10 taken off" % t["push"])
    slot = c["b"] * (c["b"] - c["fin"] - 1) ** 2 / 6
    add("a batten holds where it is slotted", 1.5 * (lamp * g / 2 + 50) * (b["width"] - 2 * c["post_y"] - c["b"]) / 4 / slot, f_d, "N/mm2", "half the lamp, %.1f kg in all, and 50 N of a hand on its middle" % lamp)
    posts = 4 * c["b"] ** 2 * (c["post_l"] + 2 * b["slat"]) * t["rho_wood"] / 1e9 + 1.2
    high_z = c["hole_1"] + (c["holes"] - 1) * c["hole_step"]
    add("the empty bench does not tip when somebody pulls at the lamp", 1.5 * t["push"] * high_z, (b["mass"] + posts + lamp) * g * b["arm"], "Nmm", "%.0f N across the bench at the highest hole; no tray on it" % t["push"])
    kwh = watts / 0.9 * li["hours"] / 1000
    note = dict(ppfd=round(mean), dli=round(mean * day, 1), low=round(low), high=round(high), klx=round(mean / li["umol_klm"], 1), watts=round(watts), mains=round(watts / 0.9), amp=round(amp, 2), kwh=round(kwh, 1), power=round(power), heat_kwh=round(need / 0.9 * 24 / 1000, 1),
                cable=round(cable, 1), stuck=round(stuck), full_kg=round(full), sand_kg=round(sand), box_kg=round(box), lamp_kg=round(lamp, 1), frame_kg=round(posts, 1), total_kg=round(sand + box + lamp + posts, 1), shade=round(100 * 6 * c["flange"] / b["width"]),
                heights={str(k): [round(a), round(a * day, 1), round(z), round(z * day, 1)] for k, (a, z) in heights.items()},
                length=b["length"] + 2 * c["b"], width=b["width"], height=b["low"] + c["post_l"])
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
    L = ["# Calculations: AC-BP-PG revision B", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Light at other heights, %.0f hours a day" % p["light"]["hours"], "", "| Strip above the trays, mm | Heated tray, umol/m2s | mol/m2 a day | Whole bench top, umol/m2s | mol/m2 a day |", "|---|---|---|---|---|"]
    L += ["| %s | %d | %.1f | %d | %.1f |" % ((k,) + tuple(z)) for k, z in note["heights"].items()]
    L += ["", "## Weights and power", "", "- Lamp %.1f kg, posts with blocks and rods %.1f kg, empty tray %d kg, wet sand %d kg: %.1f kg together." % (note["lamp_kg"], note["frame_kg"], note["box_kg"], note["sand_kg"], note["total_kg"]),
          "- Lamp: %d W at 24 V, about %d W from the socket, %.1f kWh a day. Tray: %d W while it heats, about %.1f kWh a day at 14 K above the air." % (note["watts"], note["mains"], note["kwh"], note["power"], note["heat_kwh"]),
          "- The bars cover %d %% of the bench's width and take that much daylight." % note["shade"], "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-PG revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
