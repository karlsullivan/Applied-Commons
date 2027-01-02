#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-VT revision B (vibrating table).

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
    "A1: the table moves as one stiff body, with all of the concrete moving along. The motor runs at 50 turns a second. Its force turns in the plane across its shaft, so the table moves up and down and lengthways, not sideways.",
    "A2: a mount of 55 Shore A has a shear modulus of 0.8 N/mm2 and is 1.4 times as stiff at 10 to 50 Hz. The maker gives only the highest load. Rubber differs by a third either way.",
    "A3: the plywood bends with 7000 N/mm2, flat or on edge, in either direction. For the main ribs the top is left out.",
    "A4: glued birch plywood stands 5 N/mm2 of bending to and fro without end. About an eighth of its short-time strength; not tested.",
    "A5: a bolt keeps 60 % of its preload between two checks; plywood pressed on its edge carries 12 N/mm2; friction between motor foot and plywood is 0.3.",
    "A6: concrete that vibrates presses like a liquid. Its pressure grows with the acceleration upwards; the push of an end wall sets only a shallow layer in motion (Housner's formula for a tank).",
    "A7: the pull on the clamps is reckoned as if mould and concrete were one stiff block held by the clamps alone.",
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
    c, m, q, t, u = (p[k] for k in ("controlled", "motor", "mould", "material", "duty"))
    g, out = 9.81, []

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    L, W, ply, rib = c["length"], c["width"], c["ply"], c["rib"]
    F, hz = m["force"], m["rpm"] / 60
    w = 2 * math.pi * hz
    # masses, kg, with the height of their middle above the ribs' underside, mm
    rp = t["rho_ply"] * ply / 1e9
    pad_l = c["edge_off"] + ply - c["rib_off"] + c["twin"] / 2
    ribs = (4 * (L - 2 * ply) + 2 * L + 4 * 2 * c["edge_off"]) * rib * rp
    top = L * W * rp
    pads = 4 * c["pad_x"] * pad_l * rp
    beams = 2 * c["clamp_w"] * c["clamp_h"] * W * t["rho_wood"] / 1e9
    iron = 2.6                                                  # rods, nuts, washers, screws
    stiff = 4 * q["stiff_l"] * q["batten"] ** 2 * t["rho_wood"] / 1e9
    table = ribs + top + pads + iron + m["mass"]
    mould = q["empty"] + stiff
    up = rib + ply
    bodies = [(ribs, rib / 2), (top, rib + ply / 2), (pads, -ply / 2), (iron, rib), (m["mass"], -m["shaft_h"]), (beams, up + q["batten"] + ply + q["height"] + 22),
              (mould, up + 45), (q["concrete"], up + q["batten"] + ply + q["height"] / 2)]
    full = sum(b[0] for b in bodies)
    empty = full - q["concrete"]
    half = full - q["concrete"] / 2
    acc = lambda mass: F / mass / g
    add("the full mould is shaken hard enough", u["g_min"], acc(full), "g", "%.0f N on %.0f kg; with the first shovel of concrete in the mould it is %.1f g, half full %.1f g" % (F, full, acc(empty), acc(half)))
    zc = sum(a * b for a, b in bodies) / full
    arm = zc + m["shaft_h"]
    J = sum(a * ((0 if a == m["mass"] else L ** 2 / 12) + (b - zc) ** 2) for a, b in bodies) / 1e6
    pitch = F * arm / 1000 / J * (q["length"] / 2 / 1000) / g
    end = math.hypot(acc(full), pitch)
    add("the ends are not shaken too hard", end, u["g_max"], "g", "the motor hangs %.0f mm below the common centre of gravity and rocks the table: %.1f g at the ends of the mould, %.1f g in the middle" % (arm, end, acc(full)))
    A = math.pi * c["mount_d"] ** 2 / 4
    shape = c["mount_d"] / 4 / c["mount_h"]
    k = 3 * t["G_rubber"] * (1 + 2 * shape ** 2) * A / c["mount_h"]
    kd = 4 * k * t["dyn"] * 1.33
    fv = math.sqrt(kd * 1000 / half) / 2 / math.pi
    add("the table on its rubber swings far more slowly than the motor turns", fv, hz / 2.5, "Hz", "a mount %.0f N/mm at rest, taken a third stiffer; mould half full. Full it is %.0f Hz" % (k, math.sqrt(kd * 1000 / full) / 2 / math.pi))
    amp = F / (full * w ** 2) * 1000
    k_top = k * (hz / 2.5 / fv) ** 2                                       # stiffest mount with which S3 still passes
    sag = lambda q_: u["sag_load"] * g / 4 / q_
    amp0 = F / (half * w ** 2) * 1000 / (1 - (fv / hz) ** 2)
    wood = (4 * c["leg_h"] + 4 * L) * c["leg_w"] * c["leg_t"] * t["rho_wood"] / 1e9
    stand = wood + (L * c["panel"] + 2 * W * c["panel"] + 2 * W * c["seat"]) * rp
    add("the stand does not hop on the floor", kd * amp0, 0.7 * (stand + half) * g, "N", "mould half full, movement %.2f mm to each side; the stand and what lies on it weigh %.0f kg, seven tenths of it counted. With an empty mould it could hop: do not run it so" % (amp0, stand + half))
    each = (full + 20) * g / 4 * (c["mount_off"] + 100) / c["mount_off"]
    add("a mount carries its share, with the load 100 mm off the middle", each, t["mount_max"], "N", "%.0f kg on the table, 20 kg of spilt concrete with it. The maker's figure is for a load at rest; for shaking he gives none, so T11 looks at the bond of rubber and steel" % (full + 20))
    side = (q["concrete"] + mould) / 2 * g * (q["width"] / 2 - c["mount_off"])
    add("the table does not tip when the full mould is set on its edge first", side, table * g * c["mount_off"], "Nmm", "half the mould's weight on the long edge; the mounts' bolts are left out")
    Im = (2 * c["twin"] + 2 * ply) * rib ** 3 / 12
    free = lambda ei, mass, ln: 3.56 * math.sqrt(ei / 1e6 / (mass / (ln / 1000) * (ln / 1000) ** 4))
    fb = free(t["E_ply"] * Im, full, L)
    add("the table is too stiff lengthways to swing along with the motor", u["f_ratio"] * hz, fb, "Hz", "a free bar with four rib lines and the mass spread evenly; the top is left out")
    # cross ribs as cantilevers from the main ribs, notched to half height all along, 250 mm of the top with them
    b1, a1, h1 = 250, 250 * ply, rib / 2
    a2 = ply * h1
    ys = (a1 * ply / 2 + a2 * (ply + h1 / 2)) / (a1 + a2)
    Ic = b1 * ply ** 3 / 12 + a1 * (ys - ply / 2) ** 2 + ply * h1 ** 3 / 12 + a2 * (ply + h1 / 2 - ys) ** 2
    out_l = (W / 2 - c["rib_off"] - c["twin"] / 2) / 1000
    line = (full - m["mass"]) / (L / 1000) / (W / 1000) * L / 4000
    fc = 0.56 * math.sqrt(t["E_ply"] * Ic / 1e6 / (line * out_l ** 4))
    add("the sides of the table are too stiff to flap", u["f_ratio"] * hz, fc, "Hz", "four cross ribs, half their height left at the notches, sticking out %.0f mm from the main ribs; without them the bare top would flap at about %.0f Hz" % (out_l * 1000, 0.56 * math.sqrt(t["E_ply"] * L * ply ** 3 / 12 / 1e6 / (4 * line * out_l ** 4))))
    area = q["rho"] * q["height"] / 1000 + t["rho_ply"] * ply / 1000
    Dp = t["E_ply"] * 1000 * ply ** 3 / 12 / 1e6
    ss = lambda ln: math.pi / 2 * math.sqrt(Dp / (area * (ln / 1000) ** 4))
    bay = q["length"] / 2 - 60 - 1.5 * q["batten"]
    add("the mould's base does not drum between the stiffeners", u["f_ratio"] * hz, ss(2 * q["stiff_off"]), "Hz", "stiffeners %.0f mm apart. On its three bearers alone the base would drum at about %.0f Hz between them, close to the motor's %.0f" % (2 * q["stiff_off"], ss(bay + q["batten"]), hz))
    # main ribs at the notch: inertia of the outer part
    x0 = c["cross_x"] - ply / 2
    Mb = F * x0 ** 2 / 2 / L * end / acc(full)
    Wn = 2 * c["twin"] * (rib / 2) ** 2 / 6 + 2 * ply * rib ** 2 / 6
    add("the ribs stand the shaking where they are notched", Mb / Wn, t["fat_ply"], "N/mm2", "bending %.0f Nm to and fro; main ribs with half their height, edge ribs whole, top left out" % (Mb / 1000))
    peel = math.hypot(F / 4, F * m["shaft_h"] / m["hole_across"] / 2)
    keep = u["preload_m"] * u["keep"]
    add("the motor's bolts stay tight", 1.5 * peel, keep, "N", "each gives and takes %.0f N; preload %.0f N, of which %.0f %% are counted" % (peel, u["preload_m"], 100 * u["keep"]))
    add("the motor's foot does not slide", 1.2 * F, t["mu"] * 4 * keep, "N", "friction only; the bolts would not touch their holes")
    ring = math.pi / 4 * (c["twin"] ** 2 - 14 ** 2)
    add("the washers do not sink into the ribs", u["preload_m"] / ring, t["bear_ply"], "N/mm2", "washer 37 mm on a rib of %.0f mm, hole 14" % c["twin"])
    pull = max((mould + q["concrete"]) * (end - 1), mould * (acc(empty) * end / acc(full) - 1)) * g / 4
    add("the clamps hold the mould down", 1.2 * pull, u["preload_c"] * u["keep"], "N", "a rod; the full mould wants to jump with %.1f g, the empty one with %.1f g" % (end, acc(empty) * end / acc(full)))
    lever = c["rod_off"] - q["wall_off"]
    kh = min((150 / c["clamp_h"]) ** 0.2, 1.3)
    add("a clamp beam bears a nut turned too far", u["preload_c_max"] * lever / (c["clamp_w"] * c["clamp_h"] ** 2 / 6), t["f_m"] * kh * t["k_mod"] / t["gamma_M"], "N/mm2", "%.0f N on each rod, the walls %.0f mm inside the rods" % (u["preload_c_max"], lever))
    still = q["rho"] * g * q["height"] / 1000 / 2
    up_p = still * acc(full) * end / acc(full)
    ratio = q["bay"] / 2 / q["height"]
    shove = q["rho"] * acc(full) * g * q["height"] / 1000 * math.tanh(math.sqrt(3) * ratio) / math.sqrt(3)
    p_mean = (still + math.hypot(up_p, shove)) / 1000
    add("the wet concrete presses on the walls less than they were reckoned for", p_mean, q["wall_p"], "kPa", "mean over the height: %.1f at rest, %.1f from moving up and down, %.1f from moving lengthways, the last two a quarter turn apart" % (still / 1000, up_p / 1000, shove / 1000))
    add("the wedges hold the long wall", 1.5 * (still + up_p) / 1000 * q["height"] * q["wall_l"] / 1000, q["wedges"] * u["keep"], "N", "the table does not shake across the mould; three pairs of wedges, %.0f %% of their push counted" % (100 * u["keep"]))
    total = stand + table + beams + 1.0
    add("the empty table does not tip when somebody leans on it", 200 * (c["leg_h"] + 2 * ply + c["mount_h"] + rib + ply), total * g * W / 2, "Nmm", "200 N sideways at the height of the top; %.0f kg" % total)
    add("two people lift the full mould off", (mould + q["concrete"]) / 2, u["lift_two"], "kg", "mould with its stiffeners %.1f kg, concrete %.0f kg" % (mould, q["concrete"]))
    note = dict(sag=round(sag(k), 1), sag_min=round(sag(k_top), 2), full=round(full, 1), empty=round(empty, 1), table_kg=round(table, 1), total_kg=round(total, 1), g_full=round(acc(full), 1), g_end=round(end, 1), g_empty=round(acc(empty), 1), g_half=round(acc(half), 1), amp=round(amp, 2), amp_half=round(amp0, 2), mould_kg=round(mould, 1), mould_full=round(mould + q["concrete"], 1), mount_k=round(k), swing=round(fv, 1),
                length=L + 2 * ply, width=W + ply, height=c["leg_h"] + 2 * ply + c["mount_h"] + rib + ply, turn_kg=round(table, 0))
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
    L = ["# Calculations: AC-BP-VT revision B", "", "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.3g %s | %.3g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""] + ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Weights and movement", "", "- What moves: %.1f kg with a full mould, %.1f kg with an empty one. The table alone, with its motor: %.1f kg. Everything with the stand: %.0f kg." % (note["full"], note["empty"], note["table_kg"], note["total_kg"]),
          "- Acceleration: %.1f g in the middle and %.1f g at the ends, full mould." % (note["g_full"], note["g_end"]),
          "- Movement: %.2f mm to each side of rest, full mould; %.2f mm half full." % (note["amp"], note["amp_half"]), "- Mounts: %d kg on the table should press them in by %.1f mm. Less than %.2f mm: they are too stiff for S3 (test T3)." % (p["duty"]["sag_load"], note["sag"], note["sag_min"]), "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-VT revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:150]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
