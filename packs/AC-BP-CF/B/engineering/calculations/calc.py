#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-CF revision B (cold frames, a pair for one raised bed).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. Wind pressure and
screw capacity come from the AC calculation library (accalc version 3), copied beside this file. The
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
from accalc.fasteners import embedding_nail, johansen_timber, yield_moment  # noqa: E402
from accalc.report import check  # noqa: E402
from accalc.wind import peak_pressure  # noqa: E402

ASSUMPTIONS = [
    "A1: snow lies on the lid in full: shape factor 0.8. Nothing slides off at this slope.",
    "A2: a shut lid is lifted by a net pressure factor of 1.1, inside pressure included, over its whole area. An open or propped lid is not calculated.",
    "A3: battens and boards are as strong as C16; they are not graded. A deck screw 4.5 mm has a 3.0 mm core, steel of 600 N/mm2 and holds 8 N/mm2 on its thread. These are low values, not the maker's.",
    "A4: a hinge and a hook each hold 200 N. Not taken from a maker: test T4 pulls them.",
    "A5: moist garden soil of 17 kN/m3 grips a stake with 0.4 of its own pressure. Loose or dry soil grips less: test T5 pulls the stakes.",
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
    c, h, d, m = (p[k] for k in ("controlled", "hardware", "duty", "materials"))
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    b, t, gQ, gM = c["batten"], c["board_t"], d["gamma_Q"], m["gamma_M"]
    med, sho, win = m["k_mod_medium"] / gM, m["k_mod_short"] / gM, m["k_mod_wind"] / gM
    s = d["mu"] * d["snow_sk"]                                     # kN/m2 = N/mm2 / 1000
    pitch = (c["lid_width"] - b) / 2                               # rails, centre to centre
    clear = pitch - b
    L = c["box_depth"] - t                                         # rail between the walls' middles
    lid_area = c["lid_width"] * c["sheet_length"] / 1e6
    lid_wood = (3 * c["rail_length"] + 2 * (c["lid_width"] - 3 * b)) * b * b / 1e9
    lid_kg = lid_wood * m["rho_mean"] + lid_area * m["sheet_kg"]
    side = c["box_depth"] - 2 * t
    wood = (c["front_boards"] + c["back_boards"]) * (c["box_length"] + side) * t * c["board_h"] / 1e9
    wood += 2 * (c["front_post"] + c["back_post"] + c["side_batten"]) * b * b / 1e9
    box_kg = wood * m["rho_mean"] + lid_kg
    w = 1.25 * (gQ * s + d["gamma_G"] * lid_kg * 9.81 / lid_area / 1e6 * 1000) * pitch / 1000      # N/mm; the sheet runs on over the middle rail
    W, I = b ** 3 / 6, b ** 4 / 12
    kh = min((150 / b) ** 0.2, 1.3)
    add("the lid's middle rail does not break under full snow", w * L ** 2 / 8 / W, m["f_m_k"] * kh * med, "N/mm2", "%.2f N/mm over %.0f mm; a quarter more for the sheet running on over it. Size factor for a rail only 45 deep, k_h = (150/45)^0.2 = %.2f, EN 1995-1-1 3.2(3)" % (w, L, kh))
    ws = 1.25 * s * pitch / 1000
    add("the middle rail sags little", 1.5 * 5 * ws * L ** 4 / (384 * m["E"] * I), L / 100, "mm", "half as much again for creep; limit 1 in 100, own choice")
    add("the sheet carries the snow between the rails", s, m["sheet_load"] * (m["sheet_width"] / clear) ** 2, "kN/m2", "a maker's table gives %.1f kN/m2 at %.0f mm width; taken up with the square of the width to %.0f mm" % (m["sheet_load"], m["sheet_width"], clear))
    tn = m["board_net_t"]
    span = c["box_length"] - 2 * t - b
    add("the upper front board does not break when leaned on", gQ * d["lean"] * span / 4 / (c["board_h"] * tn ** 2 / 6), m["f_m_k"] * min((150 / tn) ** 0.2, 1.3) * sho, "N/mm2", "%.0f N outward at its middle, times 1.5, on one board" % d["lean"])
    de = 1.1 * h["screw_root_d"]
    my, fh = yield_moment(de, m["screw_f_u"]), embedding_nail(de, m["rho_k"], True)
    r55 = johansen_timber(t, h["screw55"] - t, de, fh, my)[0]
    add("the screws of that board hold", gQ * d["lean"] / 2 / 2, m["f_ax_k"] * h["screw_d"] * (h["screw55"] - t) * sho, "N", "two at each end, pulled out of the post")
    qp = peak_pressure(d["wind_vb"], d["terrain"], 2.0)[0]
    up = gQ * d["cp_up"] * qp * lid_area
    lid_up = up - d["gamma_G_low"] * lid_kg * 9.81
    box_up = up - d["gamma_G_low"] * box_kg * 9.81
    add("hinges and hooks hold the shut lid in a storm", lid_up / h["lid_holds"], m["hook"], "N", "two hinges and two hooks")
    add("the screws between box and bars hold the box down", box_up / h["bar_screws"], r55 * win, "N", "on the raised bed; two screws on each side")
    add("the bars stay on the raised bed", c["frames"] * box_up / h["rim_screws"], m["f_ax_k"] * h["screw_d"] * (h["screw75"] - b) * win, "N", "six screws 4.5 x 75 into the edges of the bed's boards")
    z = c["stake_depth"] / 1000
    grip = m["soil_gamma"] * z / 2 * m["soil_k_tan"] * 4 * b * c["stake_depth"] / 1e6 * 1000 / 1.4
    add("four stakes hold a box on open ground", box_up / 4, grip, "N", "%.0f mm in the soil; safety 1.4 on the grip" % c["stake_depth"])
    add("one hand opens the lid", lid_kg * 9.81 / 2, 60, "N", "at the front edge; limit is this pack's choice")
    note.update(snow_lid=round(s, 2), qp_N_m2=round(qp), box_kg=round(box_kg, 1), lid_kg=round(lid_kg, 1), lid_up=round(lid_up), box_up=round(box_up), stake_test=round(box_up / 4 / 10 + 0.5) * 10, inside_m2=round((c["box_length"] - 2 * t) * side / 1e6, 2))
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
    L = ["# Calculations: AC-BP-CF revision B", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Loads and method", "", "- Snow on the ground 1.75 kN/m2; on the lid %.2f kN/m2, not sliding." % note["snow_lid"],
          "- Wind peak pressure %d N/m2, open country. Net upward pressure factor %.1f over the whole lid." % (note["qp_N_m2"], 1.1),
          "- One box with its lid weighs about %.0f kg, the lid %.0f kg. A storm lifts at the lid with %.0f N and at the box, its own weight taken off, with %.0f N, factors included." % (note["box_kg"], note["lid_kg"], note["lid_up"], note["box_up"]),
          "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-CF revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:90]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
