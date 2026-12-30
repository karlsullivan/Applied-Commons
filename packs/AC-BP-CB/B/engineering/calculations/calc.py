#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-CB revision B (compost bays).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. The screw capacity
comes from the AC calculation library (accalc version 3), copied beside this file. The geometry is
checked by tools/model.py. Digital checks do not replace the tests in commissioning/acceptance-tests.md.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import accalc  # noqa: E402
from accalc.fasteners import embedding_nail, johansen_timber, yield_moment  # noqa: E402
from accalc.report import check  # noqa: E402

ASSUMPTIONS = [
    "A1: a moist heap weighs 7 kN/m3 over its whole height and presses sideways with half its weight. Fresh material is lighter; finished compost is heavier but fills a third of the bay.",
    "A2: boards and battens are as strong as C16. They are not strength graded: test T1 sorts them.",
    "A3: a deck screw 4.5 mm has a 3.0 mm core, steel of 600 N/mm2, a head 8 mm across and f_head,k 10 N/mm2. These are low values, not the maker's.",
    "A4: the stakes are not calculated. The gust that tips an unstaked empty set is a rough figure.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def beam(load_at, top, za, zb, n=2000):
    """Reactions (N) and greatest bending moment (N mm) of an upright on supports at za and zb (mm),
    under load_at(z) in N/mm from 0 to top."""
    dz = top / n
    zs = [(i + 0.5) * dz for i in range(n)]
    q = [load_at(z) * dz for z in zs]
    rb = sum(f * (z - za) for f, z in zip(q, zs)) / (zb - za)
    ra = sum(q) - rb
    big = 0.0
    for z0 in range(0, int(top) + 1, 5):
        m = ra * max(z0 - za, 0) + rb * max(z0 - zb, 0) - sum(f * (z0 - z) for f, z in zip(q, zs) if z < z0)
        big = max(big, abs(m))
    return ra, rb, big


def run(p):
    c, h, d, m = (p[k] for k in ("controlled", "hardware", "duty", "materials"))
    k = m["k_mod"] / m["gamma_M"]
    T, H, F, b = c["board_thickness"], c["board_height"], c["fill_height"], c["batten"]
    B = (c["length"] - 2 * c["overhang"] - 4 * T) / 3
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    def push(z):
        """Design side pressure in N/mm2 at height z above the ground."""
        return (d["gamma_G"] * d["K0"] * d["gamma_compost"] * (F - z) / 1000 + d["gamma_Q"] * d["K0"] * d["surcharge"]) / 1000

    w = push(H / 2) * H                                     # N/mm on the lowest board
    bear = b - (B - c["front_length"]) / 2                  # a centred front board on its stop
    span_f = c["front_length"] - bear
    fm = lambda t: m["f_m_k"] * min((150 / t) ** 0.2, m["k_h_max"]) * k  # noqa: E731
    add("the lowest front board does not break", w * span_f ** 2 / 8 / (H * T ** 2 / 6), fm(T), "N/mm2",
        "%.2f N/mm over %.0f mm" % (w, span_f))
    t2 = T - d["decay_allowed"]
    add("the same board holds when %.0f mm of it has gone soft" % d["decay_allowed"], w * span_f ** 2 / 8 / (H * t2 ** 2 / 6), fm(t2), "N/mm2",
        "%.0f mm of sound timber left; at this depth the board is changed (maintenance.md)" % t2)
    span_w = c["wall_length"] - b
    add("the lowest wall board does not break between front stop and back batten", w * span_w ** 2 / 8 / (H * T ** 2 / 6), fm(T), "N/mm2",
        "%.0f mm; the rear stop is not counted; the back boards span less (%.0f mm)" % (span_w, B - b))
    head = m["screw_f_head_k"] * h["screw_head"] ** 2
    add("the end walls' boards stay on their battens", w * span_w / 2 / 2, head * k, "N", "two screws at each batten; the heap pushes the board off, the screw's head holds it")
    add("the back boards stay on their battens", w * B / 2 / 2, head * k, "N", "two screws at each batten")

    # The front stop of an end wall: an upright held by the bottom rail and the top rail.
    za = (h["bottom_screw_1"] + h["bottom_screw_2"] + h["bottom_screw_3"]) / 3
    zb = (h["rail_screw_1"] + h["rail_screw_2"]) / 2
    ra, rb, M = beam(lambda z: push(z) * span_w / 2, F, za, zb)
    add("the end wall's front stop does not break", M / (b ** 3 / 6), fm(b), "N/mm2",
        "half the wall's push on one 45 x 45, held at %.0f and %.0f mm; the rear stop is not counted" % (za, zb))
    de = 1.1 * h["screw_root_d"]
    fh = embedding_nail(de, m["rho_k"], True)
    rk, mode = johansen_timber(T, h["screw55"] - T, de, fh, yield_moment(de, m["screw_f_u"]))
    lat = rk * k
    add("the bottom rail ties the walls together", ra / 3, lat, "N",
        "%.0f N at the foot of the stop on three screws; %.0f N each (characteristic), mode %s" % (ra, rk, mode))
    add("the top rail ties the walls together", rb / 2, lat, "N", "%.0f N at the top of the stop on two screws" % rb)
    one = w * B / 2 / 2                                     # N on one screw at a wall board's end
    add("the front stops and back battens stay on the walls", one, lat, "N", "front boards push forward, back boards backward; two screws in each wall board")
    # These screws stand closer to the ends than EN 1995-1-1 Table 8.2 asks (12 d and 7 d), so splitting is checked directly.
    e, pen = h["wall_screw_y"], h["screw55"] - T
    add("the batten does not split along those screws", 2 * one, 14 * pen * ((b - e) / (1 - (b - e) / b)) ** 0.5 * k, "N",
        "EN 1995-1-1 8.1.4: loaded edge %.0f mm from the screws, %.0f mm of screw in the batten" % (b - e, pen))
    add("the end of the wall board does not shear out", one, 2 * e * T * m["f_v_k"] * 0.67 * k, "N",
        "two planes %.0f mm long and %.0f mm thick; screws %.0f mm from the end" % (e, T, e))

    vol = B * (c["wall_length"] - b - T) * F / 1e9
    boards = (24 * c["wall_length"] + 8 * c["length"] + 15 * c["front_length"]) * H * T / 1e9
    batt = 18 * c["batten_length"] * b ** 2 / 1e9
    area = c["length"] * c["batten_length"] / 1e6
    kg = (boards + batt) * m["rho_mean"]
    depth = c["wall_length"] + 2 * T
    tip = kg * 9.81 * depth / 2 / (c["batten_length"] / 2)       # N of wind that tips an empty, unstaked set backward
    note.update(gust_tips_empty_m_s=round((2 * tip / area / 1.3 / 1.25) ** 0.5), bay_volume_m3=round(vol, 2), finished_per_bay_m3=round(vol / 3, 2), heap_kg=round(vol * d["gamma_compost"] * 1000 / 9.81, -1),
                timber_kg=round(kg), bay_width_mm=round(B), lowest_front_board_N_per_mm=round(w, 3))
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
    L = ["# Calculations: AC-BP-CB revision B", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Results used elsewhere", "",
          "- One bay holds %.2f m3, about %d kg at 700 kg/m3. At a third of its volume that is %.2f m3 of finished compost." % (note["bay_volume_m3"], note["heap_kg"], note["finished_per_bay_m3"]),
          "- Timber about %d kg." % note["timber_kg"],
          "- An empty set without stakes tips backward at a gust of roughly %d m/s (force factor 1.3 on the whole side, no safety factor)." % note["gust_tips_empty_m_s"],
          "", "## Assumptions", ""] + ["- " + a for a in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-CB revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL"))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
