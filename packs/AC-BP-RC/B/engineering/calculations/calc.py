#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-RC revision B (root store for eight crates, sunk in the ground).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json and thermal.json (written by thermal.py, run it first); writes results.json and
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
    "A1: a person's foot is shared by three lid boards, since three battens tie them together. Nobody jumps on a lid.",
    "A2: snow lies on the lid in full, with 300 mm of soaked leaves or straw under it.",
    "A3: boards and battens are as strong as C16; they are not graded. A board counts as 24 mm thick for its grooves.",
    "A4: garden soil weighs 18 kN/m3 and presses with half its weight sideways, drained. Water standing round the box is not calculated: the site is chosen for it, test T1. Soil grips a stake with 0.4 of its own pressure.",
    "A5: a lid is lifted with a pressure factor of 0.9 over its whole area. A lid propped open is not calculated.",
    "T1: moist loam: conductivity 1.6 W/mK, 2.2 MJ/m3K, 20 per cent water by volume, which freezes between 0 and -1 degrees C. The ground's surface is at air temperature all year: no snow, no sun.",
    "T2: extruded polystyrene 0.036, wood 0.14, dry leaves or straw 0.07 W/mK. Wet leaves insulate far worse: a tarpaulin keeps them dry.",
    "T3: the produce gives off 15 W a tonne at 0 degrees C and about twice that at 5, as beet. Taken from a search excerpt of USDA Handbook 66; the page itself was not read. Carrots give more, which helps against frost and hinders cooling in autumn.",
    "T4: 0.2 W/K leaks through the lids' joints. On cold nights in November and December the lids are propped, which changes air at 5 W/K on the day's average. Neither is measured.",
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
    c, d, m = (p[k] for k in ("controlled", "duty", "materials"))
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    b, t, tn, bh = c["batten"], c["board_t"], m["board_net_t"], c["board_h"]
    gQ, gG, gM = d["gamma_Q"], d["gamma_G"], m["gamma_M"]
    per, med, sho = m["k_mod_perm"] / gM, m["k_mod_medium"] / gM, m["k_mod_short"] / gM
    flat, edge = bh * tn ** 2 / 6, tn * bh ** 2 / 6                 # one board, lying and on edge
    f_flat, f_edge = m["f_m_k"] * min((150 / tn) ** 0.2, 1.3), m["f_m_k"] * min((150 / bh) ** 0.2, 1.3)
    mid = c["in_length"] / 2 + t
    span = mid - t / 2
    F = gQ * d["person"]
    add("a lid carries a person's foot", F * span / 4 / 3 / flat, f_flat * sho, "N/mm2", "%.0f N in the middle of %.0f mm, shared by three boards" % (d["person"], span))
    s = d["mu"] * d["snow_sk"]
    w = gQ * s + gG * d["cover_wet"] * p["thermal"]["cover_t"] / 1000
    add("a lid carries full snow on a soaked cover", w * bh / 1000 * span ** 2 / 8 / flat, f_flat * med, "N/mm2", "%.2f kN/m2, factors included" % w)
    B = c["in_width"]
    add("the beam carries a person and the snow", (F * B / 4 + w * span / 1000 * B ** 2 / 8) / (2 * edge), f_edge * sho, "N/mm2", "two boards on edge over %.0f mm; the middle posts' help is left out" % B)
    deep = (c["courses"] - c["courses_above"]) * bh / 1000
    z = deep - bh / 2000
    soil = gG * m["soil_k0"] * m["soil_gamma"] * z
    add("the lowest end board holds the soil back for good", soil * bh / 1000 * B ** 2 / 8 / flat, f_flat * per, "N/mm2", "%.1f kN/m2 at %.0f mm depth, over %.0f mm" % (soil / gG, z * 1000, B))
    push = soil + gQ * m["soil_k0"] * d["side_load"]
    add("the same board with people at the edge", push * bh / 1000 * B ** 2 / 8 / flat, f_flat * sho, "N/mm2", "%.0f kN/m2 on the ground beside the box" % d["side_load"])
    add("a middle post holds the long wall", push * span / 1000 * c["mid_post"] ** 2 / 8 / edge, f_edge * sho, "N/mm2", "the pressure at the foot taken over its whole height")
    crate = c["crate_load"] + 1.1
    add("the slats carry the crates", gG * 2 * c["crate_layers"] * crate * 9.81 / c["slats_each_bay"] * c["slat_length"] / 8 / flat, f_flat * per, "N/mm2", "four crates of %.1f kg in a bay" % crate)
    area = c["lid_board"] * c["lid_boards"] * bh / 1e6
    plug = c["in_length"] / 2 - t - 20
    lid_kg = (area * t / 1000 + 3 * c["lid_batten"] * b * b / 1e9) * m["rho_mean"] + plug * c["lid_batten"] * 0.095 / 1e6 * m["xps_kg"]
    qp = peak_pressure(d["wind_vb"], d["terrain"], 2.0)[0]
    up = gQ * d["cp_up"] * qp * area - d["gamma_G_low"] * lid_kg * 9.81
    zs = c["stake_depth"] / 1000
    grip = m["stake_gamma"] * zs / 2 * m["stake_k_tan"] * 2 * (c["stake_width"] + t) * c["stake_depth"] / 1e6 * 1000 / 1.4
    add("cord and stakes hold a lid down in a storm", up / 2, grip, "N", "one cord over each lid, a stake at each end; safety 1.4 on the grip")
    add("one person can lift a lid off", lid_kg, 16, "kg", "limit is this pack's choice")
    err = max(abs(heat["exact"][k] - heat["exact"][k + "_exact"]) for k in ("highest", "lowest"))
    cases = heat["cases"]
    frz = p["thermal"]["freeze"]
    add("the produce does not freeze in a normal winter, covered", err, cases["normal"]["lowest"] - frz, "K", "lowest temperature %.1f, freezing at %.1f; the margin is set against the error found by comparing the method with an exact answer" % (cases["normal"]["lowest"], frz))
    add("the produce does not freeze in a hard winter, covered, with warm bottles", err, cases["hard_bottles"]["lowest"] - frz, "K", "%.0f l at %.0f degrees C each day the store is under 1 degree C" % (p["thermal"]["bottles"], p["thermal"]["bottle_from"]))
    walls = 2 * c["courses"] * (c["in_length"] + 2 * t + B) * t * bh / 1e9
    rest = (4 * c["corner_post"] + 4 * B) * b * b / 1e9 + 2 * (c["mid_post"] + B) * t * bh / 1e9
    reach, tc = 2 * p["thermal"]["cover_reach"] / 1000, p["thermal"]["cover_t"] / 1000
    note.update(snow_lid=round(s, 2), qp_N_m2=round(qp), box_kg=round((walls + rest) * m["rho_mean"]), lid_kg=round(lid_kg, 1), stake_test=round(up / 2 / 1.0 / 10 + 0.5) * 10,
                hold_kg=2 * 2 * c["crate_layers"] * c["crate_load"], cover_m3=round((c["in_length"] / 1000 + 0.156 + reach) * (c["lid_boards"] * bh / 1000 + reach) * tc, 1), error_K=round(err, 1))
    return out, note


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    p, sha12 = load(pack)
    with open(os.path.join(HERE, "thermal.json"), encoding="utf-8") as f:
        heat = json.load(f)
    if heat["parameters_sha256_12"] != sha12:
        print("thermal.json is older than the parameters: run thermal.py first")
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
    L = ["# Calculations: AC-BP-RC revision B", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Temperature in the store", "", "Mean of each month in degrees C, from `thermal.py`. Loaded on 1 November with %d kg, covered on 1 December." % note["hold_kg"], "",
          "| Case | Oct, empty | Nov | Dec | Jan | Feb | Mar | Apr | Lowest | Days below 0 |", "|---|---|---|---|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.1f | %d |" % (k["title"], " | ".join("%.1f" % x for x in k["months"].values()), k["lowest"], k["days_below_zero"]) for k in heat["cases"].values()]
    e = heat["exact"]
    L += ["", "- **Normal winter:** monthly means of 1991 to 2020 at the coldest station in the national table, so that it holds for all of Estonia; most places are up to 2 degrees milder. **Hard winter:** January and February 6.5 degrees colder, one week at -25, no snow.",
          "- **How good the method is:** for bare soil %.2f m down it gives %.1f to %.1f degrees C over the year, where the exact answer is %.1f to %.1f. Soil, produce and air change are assumed, so a real store can differ by more: keep a thermometer in it." % (e["depth_m"], e["lowest"], e["highest"], e["lowest_exact"], e["highest_exact"]),
          "", "## Loads", "", "- Snow on the lid %.2f kN/m2. Wind peak pressure %d N/m2, open country." % (note["snow_lid"], note["qp_N_m2"]),
          "- The box weighs about %d kg without lids and insulation, a lid %.0f kg." % (note["box_kg"], note["lid_kg"]),
          "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-RC revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:90]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
