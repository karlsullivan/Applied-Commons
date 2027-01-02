#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-EM revision A (climate monitor with alarm).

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
    "A1: cable has 100 pF a metre, sensor and pins together 50 pF. A bought SHT4x board carries its own pull-ups of 10 kohm.",
    "A2: ESP32 board: 500 mA for moments while it sends, 130 mA on average; regulator for 800 mA; a pin gives 40 mA at most; air round it up to 85 C.",
    "A3: a closed box gives off 6 W/m2K from its whole surface.",
    "A4: on a clear night the tunnel cools by 3 K an hour.",
    "A5: arm, saucers and sensor weigh 1 kg; a screw in end grain holds a third of what it holds across the grain (11 N/mm2).",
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
    c, e, k, q = (p[x] for x in ("controlled", "electric", "climate", "load"))
    out, f = [], q["factor"]

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))
    pull = 1 / (1 / e["pull"] + 1 / e["module_pull"])
    pf = e["cable_pf"] * c["cable"] / 1000 + e["pins_pf"]
    add("the air sensor's signal rises in time", 0.8473 * pull * pf / 1000, 1000, "ns", "%.0f ohm with %.0f pF; 1000 ns is allowed up to 100 kHz, the bus runs at %.0f kHz" % (pull, pf, e["bus_khz"]))
    add("the sensor can pull the signal down", 1000 * e["v"] / pull, 3, "mA", "both pull-ups together")
    pf1 = e["cable_pf"] * e["probe_m"] + e["pins_pf"]
    add("a probe's signal rises in time", 1.2 * e["pull"] * pf1 / 1e6, 5, "us", "%.1f m of cable; the box looks about 10 us after it lets go" % e["probe_m"])
    ohm = 2 * 0.0178 * c["cable"] / 1000 / e["core_mm2"]
    add("the sensor keeps its voltage while its heater runs", ohm * e["heater_ma"], 100, "mV", "%.2f ohm there and back" % ohm)
    led, horn = 1000 * (e["v"] - e["led_v"]) / e["led_ohm"], 1000 * e["v"] / e["horn_ohm"]
    small = e["heater_ma"] + led + horn + 3 * 1.5 + 5
    add("the board's regulator carries everything at once", e["esp_peak"] + small, e["reg_ma"], "mA", "sending, sensor heater, horn, lamp and three probes")
    add("a 1 A adapter is enough", 1.25 * (e["esp_peak"] + small), e["supply_ma"], "mA", "with a quarter to spare")
    add("no pin gives more than it can", max(led, horn), e["pin_ma"], "mA", "horn %.0f mA behind %.0f ohm, lamp %.0f mA behind %.0f ohm" % (horn, e["horn_ohm"], led, e["led_ohm"]))
    l, w, d = (c[x] / 1000 for x in ("box_l", "box_h", "box_d"))
    area = 2 * (l * w + l * d + w * d)
    warm = 5 * e["esp_mean"] / 1000 / (area * k["film"])
    add("the box stays cool enough for the board", k["hot"] + warm, k["esp_max"], "C", "%.2f W make it %.0f K warmer than air of %.0f C. In the sun it gets hotter: shade it" % (5 * e["esp_mean"] / 1000, warm, k["hot"]))
    late = (k["hyst_delay"] + k["look"]) / 3600 * k["cooling"]
    add("the frost alarm comes before the frost", k["probe_err"] + late, k["alarm"], "K", "sensor error %.1f K, %.1f K lost while it waits; %.0f minutes stay until 0 C" % (k["probe_err"], late, 60 * (k["alarm"] - k["probe_err"] - late) / k["cooling"]))
    add("humidity is as good as it needs to be", k["rh_typ"] + k["rh_creep"], k["rh_need"], "%RH", "typical error of a new SHT40 and its drift after 60 hours above 80 %RH")
    wind = q["wind"] * q["shape"] * c["saucer_d"] * (c["saucers"] * c["pitch"]) / 1e6
    lever = c["board"] + c["tube"] + c["saucers"] * c["pitch"] / 2
    m = f * (q["mass"] * 9.81 * c["mid_x"] + wind * lever)
    hold = q["withdraw"] * q["screw_d"] * q["screw_in"] * q["k_mod"] / q["gamma"]
    add("the arm holds in a storm", m / (c["back_l"] / 2) / 2, hold, "N", "wind %.0f N on the saucers; two screws into the end of the arm, gusset not counted" % wind)
    note = dict(pull=round(pull), ohm=round(ohm, 2), warm=round(warm, 1), minutes=round(60 * (k["alarm"] - k["probe_err"] - late) / k["cooling"]), wind=round(wind), kwh=round(5 * e["esp_mean"] / 1000 / 0.75 * 8.76, 1), mass=1.6,
                length=round(c["mid_x"] + c["saucer_d"] / 2 + 7), width=c["wide"], height=c["back_l"])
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
    L = ["# Calculations: AC-BP-EM revision A", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`. Loads are multiplied by %.1f." % (sha12, accalc.VERSION, p["load"]["factor"]), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Use", "", "- About %.0f kWh of electricity a year." % note["kwh"], "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-EM revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
