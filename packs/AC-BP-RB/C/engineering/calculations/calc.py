#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-RB revision C (timber raised bed).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. Checks use the AC
calculation library (accalc version 3), copied beside this file. The geometry is checked by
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
from accalc.fasteners import washer_bearing  # noqa: E402
from accalc.report import check  # noqa: E402

ASSUMPTIONS = [
    "A1: soil 20 kN/m3 saturated, pressing sideways with half its weight (at rest). For strength the bed is also taken as waterlogged to the surface: buoyant soil plus full water pressure.",
    "A2: the deck boards are as strong as C16 and lose 4 mm of thickness to their grooves. They are not strength graded: test T1 refuses large knots and loads every board once.",
    "A3: the rod loses 1.0 mm a side in 25 years, our own assumption, taken high: 2 mm off a rod of 10, for wet garden soil with compost in it. No standard was read for it. Zinc is not counted.",
    "A4: a deck screw 4.5 x 75 has a head 8 mm across, f_head,k 10 N/mm2 and f_ax,k 8 N/mm2 in wet softwood. These are low values, not the maker's.",
    "A5: frost pressure is not calculated. The bed is open below, drains, and its walls can give; test T7 measures them after a winter.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def band(slope, q, k0, top, bottom):
    """Side push in N/mm (= kN/m) on the wall between two depths in mm: (from the soil, from the surcharge)."""
    a, b = top / 1000, bottom / 1000
    return slope * (b ** 2 - a ** 2) / 2, k0 * q * (b - a)


def run(p):
    c, h, d, m = (p[k] for k in ("controlled", "hardware", "duty", "materials"))
    gG, gQ, psi = d["gamma_G"], d["gamma_Q"], d["psi_0"]
    H, D, t = c["board_height"], c["soil_depth"], m["board_net_thickness"]
    med, sho = m["k_mod_medium"] / m["gamma_M"], m["k_mod_short"] / m["gamma_M"]
    wet = d["K0"] * (d["gamma_soil"] - d["gamma_water"]) + d["gamma_water"]    # kPa per m of depth
    dry = d["K0"] * d["gamma_soil"]
    W, inertia = H * t ** 2 / 6, H * t ** 3 / 12
    kh = min((150.0 / t) ** 0.2, m["k_h_max"])
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    # Spans between post centres.
    Lend = c["end_length"] - c["post_size"]
    Lside = c["side_length"] / 2 - c["board_thickness"] - c["post_size"] / 2
    lower = band(wet, d["surcharge"], d["K0"], D - H, D)
    upper = band(wet, d["surcharge"], d["K0"], 0, D - H)
    whole = band(wet, d["surcharge"], d["K0"], 0, D)
    wl = gG * lower[0] + gQ * lower[1]
    wu = gG * upper[0] + gQ * upper[1]
    wul = gG * upper[0] + gQ * psi * upper[1]
    wt = gG * whole[0] + gQ * whole[1]
    fmd, fms = m["f_m_k"] * kh * med, m["f_m_k"] * kh * sho
    P = gQ * d["lean"]

    add("the lower end board does not break under wet soil", wl * Lend ** 2 / 8 / W, fmd, "N/mm2",
        "%.2f N/mm over a single span of %.0f mm; net thickness %.0f mm; the side boards run on over the middle post and bend no more than this" % (wl, Lend, t))
    add("the upper end board does not break when leaned on", (wul * Lend ** 2 / 8 + P * Lend / 4) / W, fms, "N/mm2",
        "%.0f N (1.5 times %.0f N) outward at the middle of the top board, with the soil behind it; the lower board's help is not counted" % (P, d["lean"]))
    w_long = band(dry, 0, d["K0"], D - H, D)[0]
    inst = 5 * w_long * Lend ** 4 / (384 * m["E_mean"] * inertia)
    add("the lower end board does not bulge too far in the long run", inst * (1 + m["k_def"]), d["bulge_limit"], "mm",
        "drained soil alone, %.2f N/mm; %.1f mm at once, times 3 for creep in wet timber" % (w_long, inst))

    # Tie rod: the middle support of two spans takes 1.25 w L.
    N = 1.25 * wt * Lside
    zr = (gG * whole[0] * D / 3 + gQ * whole[1] * D / 2) / wt
    washer = washer_bearing(m["f_c_90_k"], h["washer_outer"], h["rod_hole"])
    add("the rod's washer does not sink into the board", N, washer * med, "N",
        "the full push at the middle of a long side, %.2f N/mm x 1.25 x %.0f mm; M10 large washer at 3 f_c,90,k on its contact area, EN 1995-1-1 8.5.2(2)" % (wt, Lside))
    off = max(abs(D / 3 - c["rod_z"]), abs(D / 2 - c["rod_z"]))
    b = c["post_size"]
    add("the middle post does not break when the push acts above or below the rod", N * off / ((b - h["rod_hole"]) * b ** 2 / 6),
        m["f_m_k"] * med, "N/mm2",
        "the full push acts %.0f mm above the gravel, the rod is at %.0f mm; soil alone acts at %.0f mm and a surcharge alone at %.0f mm, so %.0f mm off the rod is checked with the whole force"
        % (zr, c["rod_z"], D / 3, D / 2, off))
    area = math.pi / 4 * (h["rod_root_d"] - 2 * m["steel_loss"]) ** 2
    add("the rusted rod still holds after 25 years", N, area * m["rod_f_yk"] / m["gamma_M0"], "N",
        "%.1f mm2 left of the thread's core (A3)" % area)

    # Screws: the soil pushes the boards off the posts.
    head = m["screw_f_head_k"] * h["screw_head"] ** 2
    draw = m["screw_f_ax_k"] * h["screw_d"] * (h["screw_length"] - c["board_thickness"])
    cap = min(head, draw)
    txt = "head %.0f N, thread %.0f N (characteristic)" % (head, draw)
    add("the lower end boards stay on the corner posts", wl * Lend / 2 / h["screws_corner"], cap * med, "N", "two screws at each end; " + txt)
    add("the upper side boards stay on the middle posts", 1.25 * wu * Lside / h["screws_mid_upper"], cap * med, "N", "three screws; " + txt)
    add("an upper side board leaned on at its middle post stays on", (1.25 * wul * Lside + P) / h["screws_mid_upper"], cap * sho, "N",
        "the whole %.0f N on one post, with the soil's push; %s" % (P, txt))
    add("an upper end board leaned on at its corner stays on", (wul * Lend / 2 + P) / h["screws_corner"], cap * sho, "N",
        "the whole %.0f N on one corner, with the soil's push; %s" % (P, txt))

    # The soil alone, for years: permanent load. Taken waterlogged all the time, which is worse than it is.
    per = m["k_mod_permanent"] / m["gamma_M"]
    ws = gG * lower[0]
    add("the lower end board carries the soil alone for years", ws * Lend ** 2 / 8 / W, m["f_m_k"] * kh * per, "N/mm2", "%.2f N/mm, permanent load, k_mod %.2f" % (ws, m["k_mod_permanent"]))
    add("the washer carries the soil alone for years", 1.25 * gG * whole[0] * Lside, washer * per, "N", "permanent load, k_mod %.2f" % m["k_mod_permanent"])
    add("the lower end boards stay on the corner posts for years", ws * Lend / 2 / h["screws_corner"], cap * per, "N", "permanent load; " + txt)
    need = max(wl * Lend ** 2 / 8 / W / med, (wul * Lend ** 2 / 8 + P * Lend / 4) / W / sho, ws * Lend ** 2 / 8 / W / per)
    add("test T1 loads a board as hard as S1, S2 and S11 count on", need, d["proof_load"] * Lend / 4 / W, "N/mm2", "%.0f N on the middle of a span of %.0f mm; the boards are not strength graded, so each is tried" % (d["proof_load"], Lend))

    inner = (c["side_length"] - 2 * c["board_thickness"]) * c["end_length"]
    vol = (inner - 6 * c["post_size"] ** 2) * D / 1e9
    boards = c["courses"] * 2 * (c["side_length"] + c["end_length"]) * H * c["board_thickness"] / 1e9
    posts = 6 * c["post_size"] ** 2 * c["post_length"] / 1e9
    ring = (c["side_length"] + 1000) * (c["end_length"] + 2 * c["board_thickness"] + 1000) - c["side_length"] * (c["end_length"] + 2 * c["board_thickness"])
    gravel = (2 * (c["side_length"] + c["end_length"]) * c["gravel_width"] * c["gravel_depth"]) / 1e9
    note.update(growing_area_m2=round(inner / 1e6, 2), fill_volume_m3=round(vol, 3), fill_with_settling_m3=round(vol * 1.15, 2),
                bags_60_l=math.ceil(vol * 1.15 / 0.06 - 1e-9), wet_fill_kg=round(vol * d["gamma_soil"] * 1000 / 9.81, -1),
                topsoil_from_paths_m3=round(ring * 100 / 1e9, 2), timber_kg=round((boards + posts) * m["rho_mean"], 1),
                gravel_m3=round(gravel, 3), membrane_length_mm=2 * (c["side_length"] + c["end_length"]) - 4 * c["board_thickness"] + 2 * 2 * c["post_size"] + 150,
                rod_force_N=round(N), push_height_mm=round(zr))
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
    L = ["# Calculations: AC-BP-RB revision C", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Results used elsewhere", "",
          "- Growing area %.2f m2. Fill %.2f m3, or %.2f m3 with 15 %% for settling: %d bags of 60 l." % (note["growing_area_m2"], note["fill_volume_m3"], note["fill_with_settling_m3"], note["bags_60_l"]),
          "- Wet fill about %d kg. Timber %.0f kg." % (note["wet_fill_kg"], note["timber_kg"]),
          "- Topsoil from a path 500 mm wide around the bed, taken 100 mm deep: %.2f m3." % note["topsoil_from_paths_m3"],
          "- Gravel strip %.3f m3. Membrane %.1f m long, round the middle posts, with 150 mm overlap." % (note["gravel_m3"], note["membrane_length_mm"] / 1000),
          "", "## Assumptions", ""] + ["- " + a for a in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-RB revision C: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL"))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
