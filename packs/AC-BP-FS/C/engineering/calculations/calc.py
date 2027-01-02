#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-FS revision C (router sled for flattening boards).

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
    "A1: birch plywood bends with 8000 N/mm2 and carries 30 N/mm2, along or across; it weighs 680 kg/m3. Grade IV/IV has patches and knots on both faces.",
    "A2: the glued sled bottom and sides bend as one. The slot is taken as open over the whole length.",
    "A3: the router takes 2100 W and all of it goes into the cut: the motor is about to stall. In a normal pass the force is a few per cent of that, with a peak at each tooth that is not calculated.",
    "A4: the push of the cutter on the board is twice its mean force. Friction under the board is left out.",
    "A5: the sags are added up although they are not largest at the same place.",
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
    c, k, d, m = (p[x] for x in ("controlled", "cutting", "duty", "materials"))
    out = []

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))
        return action

    add("the cutter is rated above the router's highest speed", k["router_max"], k["cutter_max"], "rpm", "even with the dial set wrong; at the dial's %d rpm the edge runs at %.0f m/s" % (k["speed"], math.pi * c["cutter"] / 1000 * k["speed"] / 60))
    add("the first crossing takes no more than the router's maker allows", c["cutter"] * k["depth"], k["section"], "mm2", "full width of the cutter, %.0f mm deep; the maker gives 5 mm for a cutter of 20. Later crossings cut %.0f mm2" % (k["depth"], k["step"] * k["depth"]))
    press = k["router_kg"] * 9.81 + d["hands"]
    span = c["clear"] + c["rail_t"]
    half = (c["router_base"] + c["router_play"]) / 2 + c["ply"]
    fl = half - c["slot"] / 2                                       # one side of the sled: bottom strip and side as an L
    a1, a2 = fl * c["thin"], c["ply"] * c["side_h"]
    y = (a1 * c["thin"] / 2 + a2 * (c["thin"] + c["side_h"] / 2)) / (a1 + a2)
    I = 2 * (fl * c["thin"] ** 3 / 12 + a1 * (y - c["thin"] / 2) ** 2 + c["ply"] * c["side_h"] ** 3 / 12 + a2 * (c["thin"] + c["side_h"] / 2 - y) ** 2)
    sled = press * span ** 3 / (48 * m["E_ply"] * I)
    add("the sled hardly sags under router and hands", sled, 0.2, "mm", "%.0f N in the middle of %.0f mm" % (press, span))
    Ir = c["rail_t"] * c["rail_h"] ** 3 / 12
    vol = lambda *q: q[0] * q[1] * q[2] / 1e9
    sw = 2 * half
    sled_kg = (vol(sw, c["sled_length"], c["thin"]) + 2 * vol(c["ply"], c["sled_length"], c["side_h"]) + 2 * vol(c["ply"], c["side_h"], sw - 36)) * m["rho_ply"] + 2 * vol(sw, c["rail_t"], c["rail_h"]) * m["rho_wood"]
    one = (press + sled_kg * 9.81) / 2
    mid = one * c["horse_gap"] ** 3 / (48 * m["E_wood"] * Ir)
    over = (c["rail_length"] - c["horse_gap"]) / 2 - (c["stop_x"] + c["pin_d"] / 2 + half)
    end = one * over ** 2 * (c["horse_gap"] + over) / (3 * m["E_wood"] * Ir)
    rail = max(mid, end)
    add("the rails hardly sag between and beyond the sawhorses", rail, 0.2, "mm", "%.0f N on one rail alone; %.2f mm in the middle, %.2f mm at the end; the base's help left out" % (one, mid, end))
    gap = (c["sheet"] - 45) / (c["runners"] - 1) - 45
    tray = 50 * gap ** 3 / (192 * m["E_ply"] * (200 * c["thin"] ** 3 / 12))
    add("the tray hardly gives under the cutter", tray, 0.2, "mm", "50 N midway between runners %.0f mm apart, a strip 200 mm wide" % gap)
    add("the finished board is flat", sled + rail + tray + d["straight"], d["flat"], "mm", "sags of sled, rail and tray and %.1f mm for rails that are not quite straight, added" % d["straight"])
    vc = math.pi * c["cutter"] / 1000 * k["speed"] / 60
    F = 2 * k["power"] / vc
    fax = 0.52 * 4 ** -0.5 * 20 ** -0.1 * m["rho_k"] ** 0.8          # EC5 eq. 8.38
    fh = 0.082 * m["rho_k"] * 4 ** -0.3
    one_screw = min(fh * 4 * (c["thin"] - 3), 0.4 * fh * 4 * 15) * m["k_mod"] / m["gamma_M"]
    add("a stop strip holds the board against the cutter", d["gamma_Q"] * F, 3 * one_screw, "N", "motor about to stall: %.0f N; an end strip has three screws 4 x 30, heads sunk 3 mm" % F)
    M = d["gamma_Q"] * d["lean"] * span / 4
    add("the sled carries a person leaning on it", M * max(y, c["thin"] + c["side_h"] - y) / I, m["f_ply"] * m["k_mod"] / m["gamma_M"], "N/mm2", "%.0f N in the middle" % d["lean"])
    bed = (vol(c["sheet"], c["clear"] + 2 * c["rail_t"], c["ply"]) + vol(c["sheet"], c["upper_width"], c["ply"])) * m["rho_ply"] + 2 * vol(c["rail_length"], c["rail_t"], c["rail_h"]) * m["rho_wood"] + 4 * vol(95, 200, 45) * m["rho_wood"]
    tray_kg = (vol(c["sheet"], c["tray_width"], c["thin"]) + c["runners"] * vol(45, c["tray_width"], c["ply"])) * m["rho_ply"]
    out_ = (c["rail_length"] - c["horse_gap"]) / 2
    tip = d["lean"] * out_
    hold = (0.9 * bed * c["horse_gap"] / 2 + 0.9 * 13 * c["horse_gap"]) * 9.81
    add("leaning on the end does not tip the empty bed", tip / 1000, hold / 1000, "N m", "%.0f N on the rails' end, %.0f mm beyond a sawhorse; bed %.0f kg, and the far sawhorse, 13 kg, screwed to it" % (d["lean"], out_, bed))
    total = bed + tray_kg + sled_kg + k["router_kg"] + d["work_kg"] + d["lean"] / 9.81
    add("a sawhorse carries its share", total * 0.75, d["horse_kg"], "kg", "bed, tray, sled, router, a board of %.0f kg and a person leaning, three quarters on one sawhorse" % d["work_kg"])
    e, t = c["thin"] / 2, c["stop_deep"]
    pin = fh * c["pin_d"] * (0.082 * m["rho_k"] * 0.9 / fh) * (math.sqrt(4 * e * e + 4 * e * t + 2 * t * t) - 2 * e - t) * m["k_mod"] / m["gamma_M"]
    add("a stop bolt holds the sled when it is pushed against it", d["gamma_Q"] * d["lean"], pin, "N", "%.0f N on one bolt, bolt stiff in the wood" % d["lean"])
    cross = c["travel"] / 1000
    each = cross / k["feed"] * 60 + cross / 10 * 60 + 5
    n = math.ceil((c["work_length"] + c["cutter"]) / k["step"])
    note = dict(sled_mm=round(sled, 2), rail_mm=round(rail, 2), tray_mm=round(tray, 2), bed_kg=round(bed), tray_kg=round(tray_kg), sled_kg=round(sled_kg, 1), total_kg=round(bed + tray_kg + sled_kg), edge_speed=round(vc), chip=round(k["feed"] * 1000 / k["speed"] / k["teeth"], 3),
                pass_min=round(n * each / 60), crossings=n, litres=round(c["work_length"] * c["work_width"] * k["depth"] / 1e6 * 3, 1), thick_low=c["least"], thick_tray=round(c["ply"] + c["rail_h"] - c["gap"] - 3 * c["ply"] - c["thin"]), base_low=round(c["ply"] + c["rail_h"] + c["thin"] - c["reach"] - 2 * c["ply"]), thick_high=round(c["ply"] + c["rail_h"] - c["gap"] - 2 * c["ply"]))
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
    L = ["# Calculations: AC-BP-FS revision C", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Time, chips, weight", "", "- One pass over a board of 1400 x 500: %d crossings, about %d minutes at 3 m/min with a quick way back and 5 seconds for each step, or about %d minutes with 15 seconds more for stopping and starting the motor. Not measured." % (note["crossings"], note["pass_min"], round(note["pass_min"] + note["crossings"] * 15 / 60)),
          "- Each tooth takes %.2f mm. Slower feed rubs and burns." % note["chip"], "- Such a pass, 3 mm deep, makes about %.0f litres of loose chips, taken as three times the wood." % note["litres"],
          "- Bed %d kg, tray %d kg, sled %.1f kg without the router." % (note["bed_kg"], note["tray_kg"], note["sled_kg"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-FS revision C: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:110]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
