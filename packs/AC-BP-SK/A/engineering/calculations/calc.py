#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-SK revision A (solar kiln for 0.8 m3 of boards).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json and drying.json (written by drying.py, run it first); writes results.json and
results.md beside this file. Wind pressure comes from the AC calculation library (accalc version 3), copied beside this file. The
geometry is checked by tools/model.py. Digital checks do not replace the tests in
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
from accalc.report import check  # noqa: E402
from accalc.wind import peak_pressure  # noqa: E402

ASSUMPTIONS = [
    "A1: battens of 45 x 45 are as strong as C16; they are not graded. Rafters, header and back posts are C24; floor beams and joists are taken as C16.",
    "A2: snow lies on the whole roof and does not slide. The snow is on no other part.",
    "A3: backfill over an anchor weighs 16 kN/m3; ground under a block bears 100 kN/m2; the ground in front of a sunk block resists with three times its own weight; concrete on gravel slides at 0.4.",
    "A4: wind presses on the whole side with a factor of 1.3 and does not lift the roof separately. The kiln is empty, doors shut. An open door in a storm is not calculated.",
    "D1: dry wood weighs 430 kg/m3, as spruce or pine; birch is heavier and holds more water at the same moisture content.",
    "D2: sugar maple stands for the load. It dries more slowly than birch or softwood sapwood should; no diffusion value for Estonian spruce, pine or birch was found in the same form.",
    "D3: 0.65 of the sunlight on the clear roof ends as heat inside. Wood, lining and air have one temperature. Polystyrene 0.036, wood and OSB 0.13 W/mK.",
    "D4: four holes of 100 mm change 80 m3 of air an hour with the fans running, joints 5 m3. Neither is measured.",
    "D5: the fans turn fast enough from 200 W/m2 of sun on the panel, about half speed. The fans' lowest and highest voltage were not found on the pages read.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def run(p, heat):
    c, d, m, th, e = (p[k] for k in ("controlled", "duty", "materials", "drying", "electrics"))
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    gQ, gG, gM = d["gamma_Q"], d["gamma_G"], m["gamma_M"]
    lng, sho = m["k_mod_long"] / gM, m["k_mod_short"] / gM
    pitch = math.radians(c["pitch"])
    b, h = c["stud"], c["deep"]
    W, L = c["width"], c["length"]
    edge, inertia = b * h ** 2 / 6, b * h ** 3 / 12
    fr = m["f_m_k"] * min((150 / h) ** 0.2, 1.3)
    fb = m["f_batten"] * min((150 / h) ** 0.2, 1.3)
    s = d["mu"] * d["snow_sk"]                                      # kN/m2 on plan
    clear = c["rafter_pitch"] - b
    add("the clear roof carries full snow", s * math.cos(pitch) ** 2, m["glazing_load"] * (m["glazing_width"] / clear) ** 2, "kN/m2",
        "%.0f mm clear between rafters; from the maker's 0.8 kN/m2 at 700 mm, by the square of the width" % clear)
    wr = (gQ * s + gG * 0.10) * c["rafter_pitch"] / 1000            # N/mm on plan
    span = W - 95
    notch = b * (h - 45 * math.sin(pitch)) ** 2 / 6
    add("a rafter carries the snow, notched at its seats", wr * span ** 2 / 8 / notch, fr * sho, "N/mm2", "%.2f kN/m2 on plan, span %.0f mm, the notched depth taken over the whole length" % (gQ * s + gG * 0.10, span))
    wh = (gQ * s + gG * 0.12) * W / 2 / 1000
    door = L - 4 * b
    add("the header carries the roof over the doors", wh * door ** 2 / 8 / (2 * edge), fr * sho, "N/mm2", "two boards on edge over %.0f mm" % door)
    sag = 5 * s * W / 2 / 1000 * door ** 4 / (384 * m["E_mean"] * 2 * inertia)
    add("the header does not sag onto the doors", sag, 10, "mm", "full snow; the doors overlap it by 21 mm")
    vol = c["board_length"] * c["stack_width"] * c["layers"] * c["board_thick"] / 1e9
    load = vol * d["load_density"] + 25
    deck_kg = W * L / 1e6 * (18 * m["osb_rho"] / 1000 + 1.7)
    q = (gQ * load * 9.81 / 7) / c["stack_width"]                   # N/mm on a joist, one stack bearer over each
    sj = c["beam_y2"] - c["beam_y1"]
    add("a joist carries its share of the load", q * sj ** 2 / 8 / edge, fb * lng, "N/mm2", "%.0f kg of boards on seven joists; span %.0f mm, the overhangs' help left out" % (load, sj))
    walls = ((2 * L + 2 * 1400 + 6 * 579 + 2 * (900 + 1208) + 2 * 1521 + 8 * 1630 + 6 * 1158 + 7 * 900 + 2444) * b * b + (6 * c["rafter_length"] + 2 * L + 2 * 1589 + 7 * W + 2 * c["beam_length"]) * b * h) / 1e9 * m["rho_mean"]
    sheets = (5.2 * 1.5 + 4 * 2.03 + 2.2) * 8 * m["osb_rho"] / 1000 + deck_kg + 1.3 * 18 * m["osb_rho"] / 1000 + (10.5 * 1.25 * 22 * m["rho_mean"] / 1000) + 5.3 * 1.7 + 12 * 1.65
    empty = walls + sheets
    snow_kg = s * W * L / 1e6 * 1000 / 9.81
    per = (gQ * (load + snow_kg) + gG * empty) * 9.81 / 6 * 1.25    # the middle block takes more
    sb = (c["beam_length"] - 390) / 2 - 190
    add("a floor beam carries load, kiln and snow", per / sb * sb ** 2 / 8 / edge, fb * sho, "N/mm2", "%.0f mm clear between blocks; one block's share spread over a span; without snow it is lower against the long-term strength" % sb)
    add("the ground carries a block", per / 1.4 / (0.39 * 0.19) / 1000 + 5, m["soil_bearing"], "kN/m2", "each block 390 x 190 mm on firm ground or tamped gravel; loads without factors")
    top = c["plate_top"] + math.tan(pitch) * W + 130 - (-2 * h - c["block_h"] + c["sunk"])
    qp = peak_pressure(d["wind_vb"], d["terrain"], max(2.0, top / 1000))[0]
    F = gQ * qp * d["cf"] * L * (top - 90) / 1e6
    arm = (top + 90) / 2 / 1000
    lift = max(0.0, (F * arm - d["gamma_G_low"] * empty * 9.81 * (c["beam_y2"] - c["beam_y1"] + 95) / 2000) / ((1290 - 295 + 95) / 1000)) / 2
    a = c["flag"] / 1000
    hold = d["gamma_G_low"] * (a * a * (c["flag_depth"] - 50) / 1000 * m["soil_gamma"] + a * a * 0.05 * 24) * 1000
    add("the anchors keep the empty kiln standing in a storm", lift, hold, "N", "wind %.0f N on the back at %.2f m; two anchors in tension, each a buried flag with the soil straight above it" % (F, arm))
    pads = 6 * 17 * 9.81
    passive = 6 * m["kp"] * m["soil_gamma"] * (c["sunk"] / 1000) ** 2 / 2 * 0.39 * 1000
    grip = m["friction"] * (d["gamma_G_low"] * (empty * 9.81 + pads)) + passive / 1.4
    add("wind does not push the empty kiln along", F, grip + hold * 2 * m["friction"], "N", "friction %.0f N, sunk blocks %.0f N, two anchors with their nuts tight %.0f N" % (m["friction"] * (d["gamma_G_low"] * (empty * 9.81 + pads)), passive / 1.4, hold * 2 * m["friction"]))
    doorkg = 2 * 1.248 * 1.63 * 8 * m["osb_rho"] / 1000 + (2 * 1630 + 3 * 1158) * b * b / 1e9 * m["rho_mean"] + 1.7 * 0.03 * 33
    pull = doorkg * 9.81 * gG * c["door_width"] / 2 / 1400
    scr = 0.52 * 4 ** -0.5 * 20 ** -0.1 * 350 ** 0.8 * 4 * 20 * sho      # EC5 eq. 8.38 used for a 4 mm screw, 20 mm deep
    add("the upper hinge holds a door", pull, 3 * scr, "N", "door of %.0f kg on four hinges; three screws 4 x 25 in the upper one" % doorkg)
    cases, warm = heat["cases"], [heat["cases"]["start %s" % x] for x in ("May", "June", "July", "August")]
    add("the air stays cool enough for the fans with a load inside", max(k["highest"] for k in warm), th["fan_limit"], "degrees C", "hottest hour of five years, vents open, fans turning")
    add("a load is dry within a month, May to August", max(max(k["days"]) for k in warm), th["longest"], "days", "slowest of twenty loads, from 20 to 8 per cent")
    add("the boards do not dry too fast", max(k["fastest"] for k in warm), th["safe_rate"], "points a day", "Virginia Tech's limit for 1 inch yellow birch")
    volts = min(e["panel_v"], e["fan_v"])
    add("the panel drives six fans in full sun", c["fans"] * e["fan_w"] * (volts / e["fan_v"]) ** 3, e["panel_w"], "W", "power of a fan taken with the cube of its voltage, %.1f of 24 V" % volts)
    # heat loss, for drying.py
    def u(*layers):
        return 1 / (0.17 + sum(t / 1000 / k for t, k in layers))
    glass = th["glazing"] * m["glazing_u"]
    wall = u((50, m["k_xps"]), (8, m["k_wood"])) * 1.15
    shell = wall * (2.65 * 0.65 + 2 * 1.45 * 1.2) + u((30, m["k_xps"]), (16, m["k_wood"])) * 1.25 * 4.1 + u((50, m["k_xps"]), (18, m["k_wood"])) * 0.7 * 3.8
    low = th["fan_from"] / 1000 * 2.46
    v_low = e["fan_v"] * math.sqrt(low / (c["fans"] * e["fan_w"] / e["fan_v"]))
    note.update(stack_m3=round(vol * 0.95, 2), load_kg=round(load), empty_kg=round(empty), qp_N_m2=round(qp), wind_N=round(F), snow=round(s, 2), door_kg=round(doorkg), anchor_test=int(math.ceil(max(lift, 500) / 1.5 / 100) * 100), anchor_hold=round(hold),
                heat_loss_W_K=round(glass + shell, 1), glass_W_K=round(glass, 1), flow_full=round(c["fans"] * e["fan_flow"] * volts / e["fan_v"], -1), flow_low=round(c["fans"] * e["fan_flow"] * v_low / e["fan_v"], -1), volts_low=round(v_low, 1),
                air_speed=round(c["fans"] * e["fan_flow"] * volts / e["fan_v"] / 3600 / (c["layers"] * c["sticker"] / 1000 * c["board_length"] / 1000), 2), top_mm=round(top))
    add("the drying model uses the kiln's heat loss", note["heat_loss_W_K"], th["heat_loss"] * 1.05, "W/K", "clear roof %.1f, the rest %.1f; joints are counted as air change" % (glass, shell))
    return out, note


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    p, sha12 = load(pack)
    with open(os.path.join(HERE, "drying.json"), encoding="utf-8") as f:
        heat = json.load(f)
    if heat["parameters_sha256_12"] != sha12:
        print("drying.json is older than the parameters: run drying.py first")
        return 1
    checks, note = run(p, heat)
    ok = all(x["pass"] for x in checks)
    gov = max(checks, key=lambda x: x["utilisation"])
    res = {"pack": p["document"]["id"], "revision": p["document"]["revision"], "parameters_sha256_12": sha12, "calc_library": accalc.VERSION,
           "checks": checks, "calc_checks_pass": ok, "governing_utilisation": round(gov["utilisation"], 3), "governing_check": gov["id"],
           "notes": note, "assumptions": ASSUMPTIONS}
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    L = ["# Calculations: AC-BP-SK revision A", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    def cell(k):
        return " | ".join("%.0f" % x if x is not None else "not dry: %.0f %%" % y for x, y in zip(k["days"], k["left"]))
    L += ["", "## Days to dry", "", "From `drying.py`: %.2f m3 of 25 mm boards from 20 to 8 per cent, in the weather of each year. A load that is not dry by 30 November is given with the moisture left." % p["drying"]["volume"], "",
          "| Case | %s | Hottest air, degrees C | Fastest, points a day |" % " | ".join(map(str, heat["years"])), "|---|%s---|---|" % ("---|" * len(heat["years"]))]
    L += ["| %s | %s | %.0f | %.1f |" % (("on the 1st: " + n[6:]) if n.startswith("start ") else "June: " + n, cell(k), k["highest"], k["fastest"]) for n, k in heat["cases"].items()]
    L += ["", "**How good the method is.** The same board model run on measured air drying of green 29 mm lumber to 20 per cent (source S2), with one mean climate for the whole time:", "",
          "| Wood | Stacked in | Measured, days | Calculated, days |", "|---|---|---|---|"]
    L += ["| %s | %s | %d | %.0f |" % (k["wood"], k["stacked"], k["measured_days"], k["calculated_days"]) for k in heat["measured"]]
    L += ["", "- Stacked in May it is right within a fifth. Stacked in July or August it is about a third too fast. For autumn and winter one mean climate cannot stand for months that change so much, and the result means nothing. The pine value is far too fast and is not used.",
          "- So plan with half as many days again as the table says.",
          "- **If the fans stop on a hot day the air can pass 75 degrees C,** which polystyrene does not stand for long, and 70, which the fans do not.",
          "", "## Loads and flows", "", "- Snow %.2f kN/m2 on plan. Wind peak pressure %d N/m2, open country, %.2f m high." % (note["snow"], note["qp_N_m2"], note["top_mm"] / 1000),
          "- The empty kiln weighs about %d kg, a door %d kg, a full load %d kg at 20 per cent." % (note["empty_kg"], note["door_kg"], note["load_kg"]),
          "- Fans: about %d m3/h in full sun, %.2f m/s between the boards; about %d m3/h at %.0f V in weak sun. The resistance of stack and passages is left out: at this speed it is under 1 Pa." % (note["flow_full"], note["air_speed"], note["flow_low"], note["volts_low"]),
          "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-SK revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:90]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
