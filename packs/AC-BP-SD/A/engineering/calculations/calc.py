#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-SD revision A (seed drill for the wheel hoe).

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
    "A1: a blunt upright bar meets twice the soil resistance of the hoe's flat blade: 0.057 N/mm2 on its face. The chain drags with 5 N. Raked, crumbly soil.",
    "A2: a press disc grips raked soil with 0.4 of its load.",
    "A3: brush, seed and bearings together hold the roller back with 10 N at its rim.",
    "A4: the discs roll without slipping. Real drills slip a little: test T3 counts it.",
    "A5: the loads of 250 and 600 N are chosen, not measured.",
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
    c, h, sd, q, s, m = (p[k] for k in ("controlled", "hoe", "seed", "load", "soil", "material"))
    g, out, f, t = 9.81, [], q["factor"], c["ply"]

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    # weights: (kg, distance behind the pivot)
    ax = c["axle_x"] - h["tool_x"]
    ply = t * m["ply_rho"] / 1e9
    hop = c["top_z"] - c["throat_top"]
    slope = math.hypot(hop, (c["inner"] - c["gap"]) / 2)
    stem = c["throat_top"] - c["throat_z"]
    front, rear = ax - c["chan_l"] / 2 - t / 2, ax + c["chan_l"] / 2 + t / 2
    end = (c["inner"] * hop + c["stem_w"] * stem) * ply
    items = [(2 * c["side_l"] * c["side_h"] * ply, c["side_x"] + c["side_l"] / 2 - h["tool_x"]), (end, front), (end, rear),
             (2 * c["chan_l"] * (stem + slope) * ply, ax), (2 * math.pi / 4 * c["disc_d"] ** 2 * ply, ax), (2 * c["cover_w"] * c["cover_h"] * ply, ax),
             (c["bar_l"] * c["bar_w"] * c["bar_t"] * 7.85e-6, front - t / 2), (c["axle_l"] * 0.72e-3 + 6 * 0.017 + 0.08, ax), (2 * c["block_w"] * c["gap"] * stem * 0.95e-6 + 0.05, ax)]
    mass = sum(a for a, _ in items) + 2 * c["rod_l"] * 0.72e-3 + 0.13 + 0.25
    turn = sum(a * b for a, b in items) * g
    force = lambda d: s["blunt"] * s["k"] * c["bar_w"] * d + s["chain"]
    low = h["pivot_z"]
    deep, mid = c["depth"] + c["depth_range"], c["depth"]
    lift = lambda d: force(d) * (low + d / 2)
    add("the drill's weight keeps the opener down at its deepest", f * lift(deep), turn, "Nmm", "the soil pushes the opener back with %.0f N, %.0f mm below the pivot; empty hopper" % (force(deep), low + deep / 2))
    press = (turn - lift(deep)) / ax
    add("the press discs turn the roller", f * q["roller_drag"] * c["roller_d"] / 2, s["grip"] * press * c["disc_d"] / 2, "Nmm", "%.0f N left on the discs at the deepest setting, %.0f N at the middle one" % (press, (turn - lift(mid)) / ax))
    round_ = math.pi * c["disc_d"]
    sp = {k: round_ / c["holes_%d" % k] for k in (1, 2, 3, 4)}
    add("radish falls as thin as wanted", sd["radish"], 1.1 * sp[2], "mm", "one pocket every %.0f mm of row; a tenth nearer is allowed" % sp[2])
    add("peas and beets fall as thin as wanted", sd["pea"], 1.1 * sp[3], "mm", "one pocket every %.0f mm" % sp[3])
    add("beans fall no farther apart than wanted", sp[4], sd["bean_max"], "mm", "one pocket every %.0f mm; wanted %.0f to %.0f" % (sp[4], sd["bean_min"], sd["bean_max"]))
    push = force(deep) + s["rolling"] * (h["mass"] + mass) * g
    push_mid = force(mid) + s["rolling"] * (h["mass"] + mass) * g
    add("a person can push hoe and drill at the deepest setting", f * push, s["most"], "N", "%.0f N; %.0f N at the middle setting" % (push, push_mid))
    lever = c["throat_z"] + deep / 2
    add("the opener does not bend against a stone", f * q["jolt"] * lever / (c["bar_w"] * c["bar_t"] ** 2 / 6), m["f_y"], "N/mm2", "%.0f N, %.0f mm below the stem that backs it" % (q["jolt"], lever))
    root = math.pi * m["rod_root"] ** 3 / 32
    yo = c["inner"] / 2 + t
    arm = yo - c["bear_b"] / 2 - c["disc_y"] - t / 2
    add("the axle does not bend when the drill is dropped", f * q["drop"] / 2 * arm, m["rod_y"] * root, "Nmm", "%.0f N on two discs, %.1f mm from disc to bearing" % (q["drop"], arm))
    add("the bearings carry that", f * q["drop"] / 2, m["bearing_c0"], "N", "half on each")
    hang = turn / h["stop"] / 2
    add("the stop rod carries the lifted drill", 2 * f * hang / (c["rod_d"] * t), m["ply_embed"] * m["k_mod"] / m["gamma"], "N/mm2", "%.0f N in each side plate, doubled for the swing" % hang)
    vol = (c["gap"] + c["inner"]) / 2 * hop * c["chan_l"] / 1e6
    note = dict(mass=round(mass, 1), both=round(mass + h["mass"], 1), press=round((turn - lift(mid)) / ax), spacing={str(k): round(x) for k, x in sp.items()}, push_mid=round(push_mid), push_deep=round(push), hopper=round(vol, 2),
                width=round(2 * yo + 2 * t), length=round(c["side_l"] + 20), height=round(c["top_z"] + 25), rods=round(2 * c["rod_l"] + c["axle_l"]), slope=round(math.degrees(math.atan(hop / ((c["inner"] - c["gap"]) / 2)))), turn10=round(10 * round_ / 1000, 2),
                float=round((c["stop_hole"] - c["rod_d"]) / 2 / h["stop"] * ax))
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
    L = ["# Calculations: AC-BP-SD revision A", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`. Loads are multiplied by %.1f." % (sha12, accalc.VERSION, p["load"]["factor"]), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Weights and measures", "", "- Drill %.1f kg, with the hoe %.1f kg. %d N on the press discs at the middle setting, hopper empty." % (note["mass"], note["both"], note["press"]),
          "- Hopper %.2f litres. Ten turns of the discs are %.2f m of row." % (note["hopper"], note["turn10"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-SD revision A: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
