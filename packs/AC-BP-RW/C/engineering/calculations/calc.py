#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-RW revision C (rainwater tank with gravity drip).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. The check table comes
from the AC calculation library (accalc version 3), copied beside this file. The geometry is checked by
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

G = 9.81
ASSUMPTIONS = [
    "A1: a block weighs 16 kg and the smallest pallet foot bears on 100 x 50 mm. Firm garden soil under the gravel carries 50 kN/m2; the middle wall takes half of the tank.",
    "A2: wind pressure 460 N/m2 on the tank's long side; friction 0.5 between pallet, blocks and gravel.",
    "A3: a common 1000 l IBC, 1200 x 1000 x 1160 mm, 60 kg empty, valve axis 150 mm above the pallet's underside. Tanks differ: measure the one bought.",
    "A4: a bed loses 4 mm of water on a dry day in June.",
    "A5: a cloudburst brings 0.03 l/s on each square metre of roof; over a month 80 % of the rain reaches the tank.",
    "A6: hole discharge coefficient 0.75; fittings and filter as in parameters.json; holes in one set differ by 0.04 mm at most. Test T6 measures the real flow.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def pipe_loss(q, d, length):
    """Friction loss (m) of q (m3/s) in a smooth pipe of bore d (m) at 10 C."""
    if q <= 0:
        return 0.0
    v = q / (math.pi * d ** 2 / 4)
    re = v * d / 1.31e-6
    f = 64 / re if re < 2300 else 0.316 / re ** 0.25
    return f * length / d * v ** 2 / (2 * G)


def drip(p, head):
    """Flow of one bed's set under a head (m) above the lines: total m3/s, head at the header, loss inside the set."""
    c, y = p["controlled"], p["hydraulics"]
    n = c["lines"] * c["holes_per_line"]
    a = math.pi * (c["hole_d"] / 1000) ** 2 / 4
    d = (c["pipe_od"] - 2 * c["pipe_wall"]) / 1000

    def lost(q):
        v = q / (math.pi * d ** 2 / 4)
        return pipe_loss(q, d, c["supply_length"]) + y["minor_k"] * v ** 2 / (2 * G) + y["filter_loss"] * (q / 1e-4) ** 2
    lo, hi = 0.0, head
    for _ in range(60):                                     # head at the header, by halving
        h = (lo + hi) / 2
        q = n * y["cd"] * a * math.sqrt(2 * G * h)
        lo, hi = (h, hi) if h + lost(q) < head else (lo, h)
    q = n * y["cd"] * a * math.sqrt(2 * G * lo)
    # full flow along the whole header, one line's flow along the whole line: on the safe side
    inside = pipe_loss(q, d, (c["lines"] - 1) * c["line_pitch"] / 1000) + pipe_loss(q / c["lines"], d, c["line_length"] / 1000)
    return q, lo, inside


def run(p):
    c, u, m, y = (p[k] for k in ("controlled", "duty", "materials", "hydraulics"))
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    stand = c["courses"] * c["block_h"]
    full = (u["tank_empty_kg"] + u["water_kg"]) * G         # N
    blocks = c["walls"] * c["courses"] * 2.5 * m["block_kg"] * G
    fmax = u["gamma_G"] * full / 2 / 3                      # half on the middle wall, three feet there
    add("a pallet foot does not crush the block", fmax / m["foot"], m["block_f"] / m["gamma_M"], "N/mm2", "%.0f N on one foot of the middle row" % fmax)
    t, g = c["block_t"] / 1000, m["gravel"] / 1000
    N = u["gamma_G"] * (full / 2 + blocks / 3) / 1000
    add("the ground carries the middle wall", N / ((t + g) * (c["wall_length"] / 1000 + g)), m["ground"], "kN/m2", "%.1f kN, spread 1 in 2 through %d mm of gravel" % (N, m["gravel"]))
    wind = u["wind_cf"] * u["wind_q"] * c["tank_l"] * c["tank_h"] / 1e6
    H = u["gamma_Q"] * (wind + u["lean"])
    add("the dry walls do not rock over sideways, tank full, wind and a person leaning", H, u["gamma_G_low"] * (full + blocks / 2) * c["block_t"] / stand, "N",
        "wind %.0f N; each wall can lean until the load stands on its edge" % wind)
    arm = stand + c["tank_h"] / 2
    add("the full tank and stand do not tip", H * arm / 1000, u["gamma_G_low"] * (full + blocks) * c["tank_w"] / 2 / 1000, "N m", "about the outer edge of an outer wall")
    low = (u["tank_empty_kg"] + u["keep_l"]) * G
    tied = low + blocks * 2 / 3
    add("wind does not slide the nearly empty tank with the two walls strapped to it", u["gamma_Q"] * wind, u["gamma_G_low"] * m["friction"] * tied, "N", "%.0f l left in the tank; without straps and water it slides" % u["keep_l"])
    left = low * c["tank_w"] / 2 + blocks / 3 * (c["tank_w"] - c["block_t"] / 2)
    add("wind does not tip the nearly empty tank", u["gamma_Q"] * wind * arm / 1000, u["gamma_G_low"] * (left + blocks / 3 * c["block_t"] / 2) / 1000, "N m", "straps hold the two outer walls to the pallet")
    a = math.pi * (u["overflow_id"] / 1000) ** 2 / 4
    room = (c["overflow_below_top"] - 30) / 1000
    add("the overflow passes a cloudburst before the tank is full to 30 mm below its top", u["roof_area"] * u["rain_peak"], 0.6 * a * math.sqrt(2 * G * room) * 1000, "l/s", "%.0f m2 of roof, 50 mm pipe" % u["roof_area"])
    vol = math.pi * (u["flush_pipe_id"] / 1000) ** 2 / 4 * u["flush_length"]
    add("the first-flush pipe holds the first rain", u["first_flush"] * u["roof_area"], vol, "l", "%.1f l on each square metre of roof" % u["first_flush"])

    line = c["bed_soil"]
    hlow = (stand + c["outlet_above_pallet"] + 100 - line) / 1000      # 100 l left: about 100 mm above the valve
    hfull = (stand + c["tank_h"] - c["overflow_below_top"] - line) / 1000
    q, h, inside = drip(p, hlow)
    low_h = h - inside - y["uneven"] / 1000
    ratio = (max(low_h, 0) / h) ** 0.5 * ((c["hole_d"] - y["hole_spread"] / 2) / (c["hole_d"] + y["hole_spread"] / 2)) ** 2
    add("holes in one bed give nearly the same, tank low", 1 - ratio, 0.20, "-", "%.2f m at the header, %.0f mm lost in the set, %.0f mm uneven ground, holes %.2f mm apart; limit: sources.md S1" % (h, inside * 1000, y["uneven"], y["hole_spread"]))
    dose = u["need"] * c["bed_area"]
    add("one bed gets a day's water in a quarter of an hour, tank low", dose / (q * 1000) / 60, 15, "min", "%.1f l at %.0f l/h" % (dose, q * 3.6e6))
    days = u["usable_l"] / (dose * u["beds"])
    add("the tank lasts two dry weeks", 14, days, "days", "%d beds, %.0f l a day" % (u["beds"], dose * u["beds"]))
    grip = (u["gamma_Q"] * wind / (u["gamma_G_low"] * m["friction"]) - low) / 4      # two straps, two legs each
    add("the straps press the nearly empty tank's pallet on its walls hard enough that wind does not slide it off them", grip, u["strap_tension"], "N",
        "pull in each strap leg; the tank and %.0f l alone hold %.0f N of the wind's %.0f N" % (u["keep_l"], u["gamma_G_low"] * m["friction"] * low, u["gamma_Q"] * wind))
    add("a strap holds its tension and its wall's weight when the wind lifts one side", u["strap_tension"] + u["gamma_Q"] * blocks / 3 / 2, u["strap_rating_kg"] * G / 2, "N", "one leg; the wall's weight x 1.5 on two legs, against half of 800 kg, the strap's working load limit for the loop: never tighten beyond it")
    table = []
    for part in (1.0, 0.75, 0.5, 0.25, 0.0):
        hh = hlow + part * (hfull - hlow)
        qq = drip(p, hh)[0]
        table.append({"level": part, "head_m": round(hh, 2), "bed_l_per_h": round(qq * 3.6e6), "minutes_for_dose": round(dose / (qq * 1000) / 60, 1)})
    note.update(dose_l=round(dose, 1), days=round(days), rain_to_fill_mm=round(950 / (u["roof_area"] * u["runoff"])), flow_table=table, hole_ml_per_min_low=round(q / 28 * 6e7),
                full_kg=round((full + blocks) / G), stand_kg=round(blocks / G), wind_N=round(wind), first_flush_l=round(vol, 1), holes=c["lines"] * c["holes_per_line"], head_low_m=round(hlow, 2), head_full_m=round(hfull, 2))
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
    L = ["# Calculations: AC-BP-RW revision C", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Flow of one bed", "", "%d holes, 10 m of supply pipe, clean filter. Calculated, not measured." % note["holes"], "",
          "| Water in the tank | Head above the lines | Flow | Time for %.1f l |" % note["dose_l"], "|---|---|---|---|"]
    names = {1.0: "full", 0.75: "three quarters", 0.5: "half", 0.25: "a quarter", 0.0: "last 100 l"}
    L += ["| %s | %.2f m | %d l/h | %.1f min |" % (names[r["level"]], r["head_m"], r["bed_l_per_h"], r["minutes_for_dose"]) for r in note["flow_table"]]
    L += ["", "- %d mm of rain on a 40 m2 roof fills the tank." % note["rain_to_fill_mm"], "- Tank, water and stand weigh about %d kg." % note["full_kg"],
          "", "## Assumptions", ""] + ["- " + a for a in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-RW revision C: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL"))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
