#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-CM revision B (chainsaw mill for logs to 450 mm).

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
    "A1: a saw of about 60 cc gives 3300 W, drives its chain at 20 m/s, weighs 7 kg ready to work, and its centre of mass lies 150 mm behind the bar's root. Look yours up.",
    "A2: sawing along the grain takes 1.5 times the energy measured for sawing across it (sources S2), and 70 % of the engine's power reaches the wood. Neither was found measured for a ripping chain.",
    "A3: a chain that jams pulls with 1000 N, about five times its steady pull at full torque, for the flywheel's push. Not measured.",
    "A4: friction 0.15 between oily steel faces, 0.35 between steel and wet wood.",
    "A5: green logs weigh 800 kg/m3.",
    "A6: the push into the wood is 0.7 times the pull of the chain.",
    "A7: the bar bends like a solid strip of steel; bars made of three sheets bend more.",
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
    g, out = 9.81, []

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    bolt = d["torque_yoke"] / (0.2 * c["rod_d"] / 1000)
    hold = 2 * 2 * 2 * bolt * d["mu_steel"]                          # two yokes, two faces, two rods each
    add("the pads hold the bar when the chain jams", d["gamma_Q"] * k["jam"], hold, "N", "nuts at %.0f N m give %.0f N in each rod; both yokes, two faces each, friction only" % (d["torque_yoke"], bolt))
    t, w = c["tube"], c["wall"]
    I = (t ** 4 - (t - 2 * w) ** 4) / 12 - 2 * 6.5 * w * ((t - w) / 2) ** 2
    M = bolt * (c["rod_x"] - c["pad_x"] / 2)
    add("a yoke carries its nuts' pull", M / (I / (t / 2)), m["fy"], "N/mm2", "twice that torque would still not bend it; hole for the pad's screw taken off")
    yb = c["bar_t"] / 2 + c["pad_t"]
    free = c["kerf"] / 2 + c["t_max"] + c["rail_h"] - 2 * c["nut"] - yb - t
    core = 10.36
    Mr = d["gamma_Q"] * k["jam"] / 4 * free / 2
    add("the four rods stand a jam at the greatest height", Mr / (math.pi * core ** 3 / 32), m["rod_f"], "N/mm2", "%.0f mm of rod free between the nuts, held at both ends" % free)
    sway = 4 * 12 * m["E_steel"] * math.pi * core ** 4 / 64 / free ** 3
    pull = k["power"] / k["chain_speed"]
    add("the frame hardly sways over the bar while cutting", pull / sway, 0.5, "mm", "steady pull of the chain %.0f N" % pull)
    Ib = c["bar_w"] * c["bar_t"] ** 3 / 12
    L = c["far"] - c["near"]
    tilt = k["saw_kg"] * g * (k["saw_y"] + c["near"]) * L ** 2 / (9 * math.sqrt(3) * m["E_steel"] * Ib)
    chip = 30 * L ** 3 / (48 * m["E_steel"] * Ib)
    add("the bar bows no more than allowed", tilt + chip, d["bow"], "mm", "%.1f mm because the saw hangs on its root, no hand holding it, and %.1f mm for 30 N up or down on the chain" % (tilt, chip))
    steel = (2 * c["rail_len"] + 2 * c["end_len"]) / 1000 * m["tube50_kg"] + (4 * c["yoke"] + 2 * 230 + 380) / 1000 * m["tube30_kg"] + (4 * 30 + 2 * (c["hood_end"] - c["far"] + 15)) / 1000 * m["flat_kg"] + 4 * c["rod_len"] / 1000 * m["rod_kg"]
    small = 1.2
    wood = (2 * c["hood_x"] * c["wood_t"] * c["wood_h"] + 2 * 125 * c["board_t"] * c["board_w"] + 264 * c["board_t"] * c["board_w"]) / 1e9 * m["rho_wood"]
    frame = steel + small + wood
    total = frame + k["saw_kg"] + k["bar_kg"]
    edge = c["near"] + t / 2 + c["log_d"] / 2 - c["ladder_w"] / 2
    over = d["gamma_Q"] * k["saw_kg"] * g * (k["saw_y"] + edge)
    back = 0.9 * g * (frame * (c["rail_len"] / 2 - edge) + k["bar_kg"] * (c["bar_free"] / 2 - edge))
    add("a hand on the grip keeps the mill flat on the ladder", max(0, over - back) / (250 - edge), d["grip"], "N", "saw %.0f mm outside the ladder's near side; without the hand the mill may tip towards the saw" % (k["saw_y"] + edge))
    arm = 28
    bear = 2.5 * 0.5 * m["fu"] * 8 * w / 1.25                       # EC3 bearing, edge distance 11 mm in a tube of 2 mm
    rack = d["gamma_Q"] * d["push"] * (c["bar_free"] / 2 + k["saw_y"])
    add("the frame stays square when pushed at one end only", rack / 4 / arm, bear, "N", "%.0f N at the saw against a stuck tip; each corner has two M8 screws %d mm apart" % (d["push"], arm))
    feed = 0.7 * pull
    rub = d["mu_wood"] * total * g
    side = d["mu_wood"] * pull
    add("one person can push it", feed + rub + side, d["push"], "N", "%.0f N into the wood, %.0f N for the rails sliding, %.0f N for the near yoke, which the chain pulls against the log; level ground" % (feed, rub, side))
    add("one person can lift it", total, d["lift"], "kg", "mill %.1f kg, saw with bar %.1f kg" % (frame, k["saw_kg"] + k["bar_kg"]))
    span = (c["log_l"] + c["wood_h"]) / 4
    Il = 2 * c["wood_t"] * c["wood_h"] ** 3 / 12
    load = total * g + d["grip"]
    add("the ladder hardly sags between its rungs", load * span ** 3 / (48 * m["E_wood"] * Il), 0.5, "mm", "rungs %.0f mm apart, each packed up on the log" % span)
    ladder = (2 * c["ladder_l"] + 5 * (c["ladder_w"] - 2 * c["wood_t"])) * c["wood_t"] * c["wood_h"] / 1e9 * m["rho_wood"]
    fh = 0.082 * m["rho_k"] * 6 ** -0.3 / 3                          # taken as a third in end grain
    one = 0.4 * fh * 6 * 50 * m["k_mod"] / m["gamma_M"]
    add("the two screws of an end block carry the ladder's end", 1.35 * ladder * g / 2 + d["gamma_Q"] * load, 2 * one, "N", "ladder %.0f kg, half of it, and the whole mill with a pressing hand over this end; screws 6 x 120, 50 mm in the block, end grain taken at a third" % ladder)
    little = math.pi * 0.1 ** 2 * 2 * d["rho_green"]
    grip = 4 * 0.4 * fh * 3 * 6 * 45 * m["k_mod"] / m["gamma_M"]
    add("four chock screws keep a small log from being pushed along", d["gamma_Q"] * d["push"], grip, "N", "log 200 mm thick, 2 m long, %.0f kg; its own friction left out" % little)
    area = c["log_d"] * c["log_l"] / 100
    sec = area * k["energy"] * k["rip"] / (k["power"] * k["used"])
    vol = math.pi * (c["log_d"] / 2000) ** 2 * c["log_l"] / 1000
    note = dict(frame_kg=round(frame, 1), total_kg=round(total, 1), log_kg=round(vol * d["rho_green"]), log_m3=round(vol, 2), minutes=round(sec / 60), feed_m_min=round(c["log_l"] / 1000 / (sec / 60), 2), chips_l=round(area * c["kerf"] / 10 / 1000 * 3), ladder_kg=round(ladder), push_n=round(feed + rub + side), pull_n=round(pull), clear=c["far"] - c["near"] - t, rod_free=round(free))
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
    L = ["# Calculations: AC-BP-CM revision B", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Time, chips, weight", "", "- A cut 450 mm wide and 4 m long: about %d minutes, %.2f m a minute (A1, A2). A cut half as wide takes half the time. Not measured." % (note["minutes"], note["feed_m_min"]),
          "- Such a cut makes about %d litres of loose chips, taken as three times the wood." % note["chips_l"],
          "- Log 450 mm thick and 4 m long: %.2f m3, about %d kg green." % (note["log_m3"], note["log_kg"]),
          "- Mill %.1f kg; with a saw %.1f kg. Ladder %d kg." % (note["frame_kg"], note["total_kg"], note["ladder_kg"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-CM revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:110]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
