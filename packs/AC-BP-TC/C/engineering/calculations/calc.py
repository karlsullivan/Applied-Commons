#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-TC revision C, from design/parameters.json.

    python3 engineering/calculations/calc.py [PACK_DIR]

Writes results.json and results.md. Units N, mm, kg. Python 3.8+ standard library only.
"""
import hashlib
import json
import math
import os
import sys

G = 9.81
GG, GG_INF, GQ = 1.35, 0.9, 1.5      # EN 1990: permanent (unfavourable, favourable), variable
KMOD = {"long": 0.7, "short": 0.9}   # EN 1995-1-1 Table 3.1, plywood and solid timber, service classes 1 and 2
GM_PLY, GM_CONN, GM_TIMBER, GM2 = 1.2, 1.3, 1.3, 1.25


def plain(node):
    """The values of a parameters file, without their units and sources."""
    if isinstance(node, dict):
        return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
    return node


def load(pack):
    raw = open(os.path.join(pack, "design", "parameters.json"), "rb").read()
    p = plain(json.loads(raw))
    p["wall"]["stud_centres"] = [p["wall"]["stud_centres_wide"], p["wall"]["stud_centres_narrow"]]
    p.update(p["document"])
    return p, hashlib.sha256(raw).hexdigest()[:12]


def lateral_gap(q1, t1, q2, t2, my, gap):
    """Characteristic lateral capacity of a screw through a gap that carries nothing (the wall's lining).

    Rigid-plastic (Johansen) equilibrium. Each member resists a moment at its face, M(F), which is the
    lesser of a rigid screw turning in it, q (t^2/4 - a t/2 - a^2/4), and a hinge in it, My - q a^2/2, with
    a = F/q. The largest F with M1 + M2 >= F gap and F <= q t in both members is the capacity. With no gap
    this is EN 1995-1-1 (8.6) without its 1.05 and 1.15 factors and without the rope effect.
    """
    def face(q, t, f):
        a = f / q
        return min(q * (t * t / 4 - a * t / 2 - a * a / 4), my - q * a * a / 2)
    lo, hi = 0.0, min(q1 * t1, q2 * t2)
    for _ in range(80):
        f = (lo + hi) / 2
        if face(q1, t1, f) + face(q2, t2, f) >= f * gap:
            lo = f
        else:
            hi = f
    return lo


def panels(c):
    """(name, qty, length, height, y of the centre from the wall) of every plywood part; the bevels cancel."""
    t, W, H, d = c["panel"], c["width"], c["height"], c["carcass_depth"]
    yc = 2 * t + d / 2
    return [("cabinet cleat", 1, W, c["cabinet_cleat_height"] - t / 2, t / 2),
            ("back", 1, W, H, 1.5 * t), ("side", 2, d, H, yc),
            ("top, bottom, shelf", 3, W - 2 * t, d, yc),
            ("door", 2, (W - c["door_gap"]) / 2, H + c["door_lip"], 2 * t + d + t / 2)]


def run(p):
    c, w, u, m, h = p["controlled"], p["wall"], p["duty"], p["materials"], p["hardware"]
    t, tm, W, H = c["panel"], c["panel_min"], c["width"], c["height"]
    out = []

    def add(i, check, demand, cap, unit, basis, case):
        util = demand / cap
        out.append({"id": i, "check": check, "demand": round(demand, 3), "capacity": round(cap, 3), "unit": unit,
                    "utilisation": round(util, 3), "result": "pass" if util <= 1.0 else "fail", "basis": basis,
                    "case": case})

    # self-weight from the parts
    ps = [(n, q * a * b / 1e6 * m["ply_mass_kg_m2"], y) for n, q, a, b, y in panels(c)]
    mass = sum(x[1] for x in ps)
    y_self = sum(x[1] * x[2] for x in ps) / mass
    wall_mass = (W * (c["wall_cleat_height"] - t / 2) + W * c["batten_height"]) / 1e6 * m["ply_mass_kg_m2"]
    Wg, Wq = mass * G, u["contents_kg"] * G

    # geometry: the bevel's middle, and the batten's top edge (the shortest lever)
    y_c = t / 2
    lever = (H - c["cabinet_cleat_height"] + t / 2) - c["batten_height"]
    z_contact = c["wall_cleat_height"] - t / 2       # above the wall cleat's lower edge

    # load cases: (duration, [(vertical N, y, x)], outward pull N)
    xq = W / 2 - u["contents_side_offset"]
    contents = lambda f: (f * Wq, u["contents_y_from_wall"], xq)  # noqa: E731
    self_w = lambda f: (f * Wg, y_self, W / 2)                    # noqa: E731
    cases = {
        "LC1 stored tools": ("long", [self_w(GG), contents(GQ)]),
        "LC2 stored tools and %g N down on an open door's edge" % u["door_edge_down_N"]: (
            "short", [self_w(GG), contents(GQ), (GQ * u["door_edge_down_N"], u["door_edge_y_from_wall"], 0.0)]),
        "LC3 tools dropped in, dynamic factor %g on the contents" % u["dynamic_factor"]: (
            "short", [self_w(GG), contents(GQ * u["dynamic_factor"])]),
    }

    def studs():
        for s in w["stud_centres"]:
            off = w["offset_400_max"] if s < 600 else 0
            for o in {off, -off}:
                yield s, (W - s) / 2 + o, (W + s) / 2 + o

    def share(loads):
        """Largest load on one stud, by lever rule, for every stud layout."""
        best = (0, 0)
        for s, x1, x2 in studs():
            a = sum(v * (x2 - x) / s for v, _, x in loads)
            best = max(best, (a, s), (sum(v for v, _, _ in loads) - a, s))
        return best

    act = {}
    for name, (dur, loads) in cases.items():
        V = sum(v for v, _, _ in loads)
        M = sum(v * (y - y_c) for v, y, _ in loads)
        T = M / lever                      # the top is pulled out and the bottom pressed on the batten
        D = max(0.0, T - V)                # hold-down needed so that the bevel (no friction) does not ride up
        Hc = max(V, T)                     # outward push of the bevel on the wall cleat, no friction
        Vs, s = share(loads)
        act[name] = {"duration": dur, "V": V, "T": T, "hold_down": D, "H": Hc, "V_stud": Vs, "H_stud": Vs * Hc / V,
                     "stud_centres": s, "x": sum(v * x for v, _, x in loads) / V}

    # wall cleat screws
    d, dh = h["screw_d"], h["screw_head"]
    rows = [c["wall_screw_row_%d" % i] for i in (1, 2, 3, 4)]
    sz2 = sum(z * z for z in rows)
    pen = h["screw_length"] - t - w["lining_max"]
    lef = min(pen, h["screw_thread"])
    Rax = h["screw_f_ax_k"] * d * lef * (w["stud_rho_k"] / h["screw_rho_a"]) ** 0.8
    Rhead = h["screw_f_head_k_panel"] * dh ** 2 * (m["ply_rho_k_used"] / h["screw_rho_a"]) ** 0.8
    q_ply = 0.11 * m["ply_rho_k_used"] * d ** -0.3 * d
    q_stud = 0.082 * (1 - 0.01 * d) * w["stud_rho_k"] * d
    Rlat = lateral_gap(q_ply, tm, q_stud, pen, h["screw_My_k"], w["lining_max"])
    a1 = min(b - a for a, b in zip(rows, rows[1:]))
    kef = 0.5 + 0.2 * (min(a1 / d, 7.0) - 4.0) / 3.0       # EN 1995-1-1 Table 8.1, predrilled, 4d 0.5 to 7d 0.7
    nef = len(rows) ** kef
    screw = {}
    for i, (name, a) in enumerate(act.items(), 1):
        k = KMOD[a["duration"]]
        Fax = (a["H_stud"] * z_contact + a["V_stud"] * y_c) * rows[-1] / sz2
        Flat = a["V_stud"] / nef
        Rd_ax = min(k * min(Rax, Rhead) / GM_CONN, h["screw_f_tens_k"] / GM2)
        Rd_lat = k * Rlat / GM_CONN
        screw[name] = {"tension": Fax, "shear": Flat}
        add("W%d" % i, "Wall cleat, top screw: head pull-through and shear together", (Fax / Rd_ax) ** 2 + (Flat / Rd_lat) ** 2, 1.0, "-",
            "one stud carries %.0f N down and %.0f N out (studs at %d); top screw tension %.0f N by the lever rule about the "
            "cleat's lower edge against %.0f N (head %.0f, thread %.0f, x k_mod/gamma_M); shear %.0f N with n_ef %.2f of %d "
            "against %.0f N, through %g mm of lining; EN 1995-1-1 (8.28)"
            % (a["V_stud"], a["H_stud"], a["stud_centres"], Fax, Rd_ax, k * Rhead / GM_CONN, k * Rax / GM_CONN, Flat, nef,
               len(rows), Rd_lat, w["lining_max"]), name)
    # The long-term case is never the worst below: its loads are under 0.7 / 0.9 of the short-term ones.
    def worst(q):
        n = max(act, key=lambda k: q(act[k]))
        return n, act[n]

    # wall cleat bending out of its plane between and beyond the studs
    b_eff = c["wall_cleat_height"] / 2
    Zc = b_eff * tm ** 2 / 6
    x1_max = (W - 400) / 2 + w["offset_400_max"]
    span = max(a["H"] for a in act.values()) * 600 / 8
    case, A = worst(lambda a: a["H"] if a["x"] < xq else 0)      # the case with the door load, at the cabinet's side
    door = GQ * u["door_edge_down_N"]
    over = A["H"] / A["V"] * (door * x1_max + (A["V"] - door) / W * x1_max ** 2 / 2)
    fmd = KMOD["short"] * m["ply_f_m_k"] / GM_PLY
    add("W4", "Wall cleat bending outward, between studs at 600 or past a stud at 400", max(span, over) / Zc, fmd, "N/mm2",
        "larger of H L/8 = %.0f and the overhang's %.0f N mm, on the upper half of the cleat, %g x %g mm; f_m,k %.1f, the "
        "plywood's weaker direction" % (span, over, b_eff, tm, m["ply_f_m_k"]), case)

    # retaining screws: hold-down, knock from below, pull on a door
    t1r = 2 * tm
    pr = h["retaining_length"] - 2 * t - w["lining_max"]
    Rlat_r = lateral_gap(q_ply, t1r, q_stud, pr, h["screw_My_k"], w["lining_max"])
    lift = max(0.0, GQ * u["knock_up_N"] - GG_INF * Wg)
    hold = max(max(a["hold_down"] for a in act.values()), lift)
    one = max((x2 - xq) / s for s, _, x2 in studs())
    add("R1", "Retaining screws hold the cabinet down on its bevel", hold * one, KMOD["short"] * Rlat_r / GM_CONN, "N",
        "larger of the hold-down in LC2, %.0f N, and a %g N knock from below on the empty cabinet, %.0f N, both without "
        "friction; %.2f of it on one screw" % (max(a["hold_down"] for a in act.values()), u["knock_up_N"], lift, one), "LC2 or LC4")
    zp = (H + c["door_lip"]) / 2 - c["door_lip"]
    z_con = H - c["cabinet_cleat_height"] + t / 2
    pull = GQ * u["door_pull_out_N"]
    Rret = max(0.0, (pull * (z_con - zp) - GG_INF * Wg * (y_self - y_c)) / (z_con - c["retaining_screw_up"]))
    lr = min(pr, h["screw_thread"])
    Rax_r = min(h["screw_f_ax_k"] * d * lr * (w["stud_rho_k"] / h["screw_rho_a"]) ** 0.8, Rhead)
    add("R2", "Retaining screws hold the bottom against a pull on a stuck door", Rret * 1.0, KMOD["short"] * Rax_r / GM_CONN, "N",
        "%g N x 1.5 at the doors' mid-height, empty cabinet, all on one screw" % u["door_pull_out_N"], "LC5 pull on a door")
    top_pull = pull - Rret
    add("R3", "Bevel holds the top against the same pull", top_pull, GG_INF * Wg + KMOD["short"] * Rlat_r / GM_CONN, "N",
        "no friction: the pull at the bevel is held by the empty cabinet's weight (%.0f N) and one retaining screw in shear"
        % (GG_INF * Wg), "LC5 pull on a door")

    # cabinet cleat bolts
    zb = c["bolt_up_cleat"]
    hc = c["cabinet_cleat_height"]
    ratio = (hc - t / 2) / (hc - zb)
    xs = [c["bolt_x_%d" % i] for i in (1, 2, 3, 4)]
    xm = sum(xs) / len(xs)
    part = lambda a: 1 / len(xs) + abs(a["x"] - xm) * max(abs(x - xm) for x in xs) / sum((x - xm) ** 2 for x in xs)  # noqa: E731
    case, A = worst(lambda a: a["H"] * part(a))
    f_b = part(A)
    Fb = A["H"] * ratio * f_b
    area = math.pi / 4 * (h["bolt_head_min"] ** 2 - h["bolt_hole"] ** 2)
    add("B1", "Cabinet cleat bolts: head bearing on the plywood", Fb, 3 * m["bearing_f_c90_k"] * area * KMOD["short"] / GM_CONN, "N",
        "%.0f N out at the bevel, x %.2f about the cleat's top edge, %.2f on one of %d bolts; 3 f_c,90,k on %.0f mm2 "
        "(EN 1995-1-1 8.5.2(2)); the glue between cleat and back is not counted" % (A["H"], ratio, f_b, len(xs), area), case)
    left = tm - c["bolt_counterbore_depth"]
    add("B2", "Cabinet cleat bolts: head punching through the plywood left under the counterbore", Fb,
        math.pi * h["bolt_head_min"] * left * m["ply_f_r_k"] * KMOD["short"] / GM_PLY, "N",
        "perimeter of the head x %.1f mm x planar shear f_r,k %.2f" % (left, m["ply_f_r_k"]), case)
    add("B3", "Cabinet cleat bolts: steel", Fb, 0.9 * h["bolt_f_ub"] * h["bolt_As"] / GM2, "N",
        "class 4.8, EN 1993-1-8 Table 3.4", case)

    # carcass
    case, A = worst(lambda a: a["T"])
    Zs = hc * tm ** 2 / 6
    add("K1", "Back bending across the cabinet at the cleat", A["T"] * (W - t) / 8 / Zs, fmd, "N/mm2",
        "the pull T = %.0f N spread between the sides, %g mm apart, on a strip of the back %g x %g mm alone (cleat and top "
        "panel not counted); weaker direction, so the grain may run either way" % (A["T"], W - t, hc, tm), case)
    At = (W - 2 * t) * tm
    I = 2 * At * ((H - t) / 2) ** 2 + 2 * tm * H ** 3 / 12
    skew = lambda a: 1 + abs(a["x"] - W / 2) / ((W - t) / 2)      # noqa: E731  load on the nearer side, x 2
    case, A = worst(lambda a: a["T"] * skew(a))
    torsion = skew(A)
    M = A["T"] * lever * torsion
    add("K2", "Glue line, carcass to back: tension across the joint", M * H / 2 / I, KMOD["short"] * m["glue_f_t90_k"] / GM_TIMBER, "N/mm2",
        "moment %.0f N m x %.2f for the load's sideways offset, on the glued edges of top, bottom and sides; limited to "
        "f_t,90,k 0.4 of softwood (A6); the assembly screws are not counted" % (A["T"] * lever / 1000, torsion), case)
    case, A = worst(lambda a: a["V"] * skew(a))
    torsion = skew(A)
    Ag = 2 * H * tm
    add("K3", "Glue line, sides to back: shear", A["V"] * torsion / Ag, KMOD["long"] * m["ply_f_r_k"] / GM_PLY, "N/mm2",
        "sides alone; planar shear of the plywood, long-term", case)
    d_sh = c["carcass_depth"]
    L = W - 2 * t
    q3 = GQ * u["dynamic_factor"] * Wq
    Wsh = L * d_sh / 1e6 * m["ply_mass_kg_m2"] * G          # the shelf's own weight; the bottom is the same panel
    q3 += GG * Wsh
    add("K4", "Shelf or bottom bending with all the contents on it", q3 * L / 8 / (d_sh * tm ** 2 / 6), KMOD["long"] * m["ply_f_m_k"] / GM_PLY, "N/mm2",
        "simply supported over %g mm; its own weight %.1f N included; dynamic factor with the long-term k_mod; weaker direction" % (L, Wsh), "LC3")
    bend = 5 * (Wq + Wsh) * L ** 3 / (384 * m["ply_E_face"] * d_sh * tm ** 3 / 12)
    shear = 1.2 * (Wq + Wsh) * L / (8 * m["ply_G_face"] * d_sh * tm)
    creep = 1 + m["ply_k_def"]
    add("K5", "Shelf or bottom deflection", (bend + shear) * creep, L / 250, "mm",
        "contents %.0f N and its own weight %.1f N; bending %.2f mm and shear %.2f mm at once, x %.1f for creep in service class 2; "
        "face grain along the %g mm, E %g N/mm2; the back's support is not counted. With the face grain across it would be %.2f mm: "
        "over the limit" % (Wq, Wsh, bend, shear, creep, L, m["ply_E_face"], (bend * m["ply_E_face"] / m["ply_E"] + shear) * creep), "service")
    add("K6", "Glue line, shelf or bottom to a side: shear", q3 / 2 / (d_sh * tm), KMOD["long"] * m["ply_f_r_k"] / GM_PLY, "N/mm2",
        "all the contents on one of them, and its own weight", "LC3")

    # lower batten: the cabinet's bottom presses it on the studs
    case, A = worst(lambda a: a["T"])
    Zb = c["batten_height"] * tm ** 2 / 6
    k = A["T"] / A["H"]
    add("L1", "Lower batten bending inward, between studs at 600 or past a stud at 400", max(A["T"] * 600 / 8, over * k) / Zb, fmd, "N/mm2",
        "the push %.0f N spread along it as in W4, on %g x %g mm; weaker direction" % (A["T"], c["batten_height"], tm), case)
    press = A["H_stud"] * k
    add("L2", "Lower batten pressed on one stud", press / (w["stud_width_min"] * c["batten_height"]), KMOD["short"] * m["stud_f_c90_k"] / GM_CONN, "N/mm2",
        "%.0f N on %g x %g mm of stud. The push goes straight into the stud; the batten's screw carries only the batten's own weight"
        % (press, w["stud_width_min"], c["batten_height"]), case)

    chars = {}
    Wd = u["door_edge_down_N"]
    for name, loads in (("stored tools", [(Wg, y_self), (Wq, u["contents_y_from_wall"])]),
                        ("stored tools and the door load", [(Wg, y_self), (Wq, u["contents_y_from_wall"]), (Wd, u["door_edge_y_from_wall"])])):
        V = sum(v for v, _ in loads)
        T = sum(v * (y - y_c) for v, y in loads) / lever
        chars[name] = {"down_N": round(V, 1), "outward_N": round(max(V, T), 1)}
    proof_V = (Wg + u["proof_load_kg"] * G)
    notes = {"cabinet_mass_kg": round(mass, 2), "wall_parts_mass_kg": round(wall_mass, 2), "total_plywood_mass_kg": round(mass + wall_mass, 2),
             "self_weight_centre_from_wall_mm": round(y_self, 1), "lever_mm": lever,
             "actions": {n: {k: (round(v, 1) if isinstance(v, float) else v) for k, v in a.items()} for n, a in act.items()},
             "top_screw": {n: {k: round(v, 1) for k, v in s.items()} for n, s in screw.items()},
             "screw_characteristic_N": {"withdrawal": round(Rax), "head_pull_through": round(Rhead), "shear": round(Rlat),
                                        "shear_retaining": round(Rlat_r)},
             "n_ef": round(nef, 2), "wall_cleat_demand_characteristic": chars,
             "proof_load": {"contents_kg": u["proof_load_kg"], "total_down_N": round(proof_V, 1),
                            "share_of_design_LC3": round(proof_V / act[list(act)[2]]["V"], 2)}}
    return out, notes


def _n(x):
    return ("%.0f" % x) if abs(x) >= 100 else ("%.2f" % x) if abs(x) >= 0.1 else ("%.3f" % x)


def markdown(p, sha, checks, n):
    u, w = p["duty"], p["wall"]
    g = max(checks, key=lambda x: x["utilisation"])
    o = ["# Calculations: AC-BP-TC revision C", "",
         "Generated by `engineering/calculations/calc.py` from `design/parameters.json` (SHA-256 %s). Units: N, mm, kg. "
         "A utilisation of 1.0 or less passes." % sha, "",
         "## Loads", "",
         "- Cabinet %.2f kg from the parts' areas at 12.2 kg/m2, its centre %.0f mm from the wall's face. The wall cleat and "
         "batten add %.2f kg and hang on their own screws." % (n["cabinet_mass_kg"], n["self_weight_centre_from_wall_mm"], n["wall_parts_mass_kg"]),
         "- Contents %g kg, centre %g mm from the wall and up to %g mm to one side." % (u["contents_kg"], u["contents_y_from_wall"], u["contents_side_offset"]),
         "- Factors: 1.35 on the cabinet's weight (0.9 where it helps), 1.5 on everything else (EN 1990). k_mod 0.7 long-term, "
         "0.9 short-term; gamma_M 1.3 connections, 1.2 plywood (EN 1995-1-1).",
         "- Every plywood check uses the sheet's least thickness, 17.1 mm, and its weaker direction, except the shelf's deflection (K5), which needs the face grain along the shelf.", "",
         "## How the load reaches the wall", "",
         "The bevel carries the weight. Taken without friction, a 45 degree bevel pushes the wall cleat outward as hard as the "
         "cabinet pushes it down, and this pulls the screws. The load stands in front of the wall, so the cabinet's top is also "
         "pulled outward (T) and its bottom pressed on the batten, %g mm lower. If T is more than the weight on the bevel, the "
         "cabinet would ride up; the retaining screws supply the difference." % n["lever_mm"], "",
         "| Case (design values) | Down V | Outward at the top T | Hold-down needed | Bevel's push H | One stud, down | One stud, out |",
         "|---|---|---|---|---|---|---|"]
    for k, a in n["actions"].items():
        o.append("| %s | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f |" % (k, a["V"], a["T"], a["hold_down"], a["H"], a["V_stud"], a["H_stud"]))
    r = n["screw_characteristic_N"]
    o += ["", "One 6 x 80 screw, characteristic: thread %d N, head through the plywood %d N, shear through %g mm of lining %d N."
          % (r["withdrawal"], r["head_pull_through"], w["lining_max"], r["shear"]), "",
          "## Checks", "", "| ID | Check | Case | Demand | Capacity | Unit | Utilisation | Result | Basis |",
          "|---|---|---|---|---|---|---|---|---|"]
    for x in checks:
        o.append("| %s | %s | %s | %s | %s | %s | %.2f | %s | %s |" % (
            x["id"], x["check"], x["case"].split(" ")[0] if x["case"].startswith("LC") and " or " not in x["case"] else x["case"],
            _n(x["demand"]), _n(x["capacity"]), x["unit"], x["utilisation"], x["result"], x["basis"]))
    ch = n["wall_cleat_demand_characteristic"]
    pr = n["proof_load"]
    o += ["", "## Result", "", "%s; governing utilisation %.2f (%s)." % (
        "All checks pass" if all(x["result"] == "pass" for x in checks) else "A CHECK FAILS", g["utilisation"], g["id"]), "",
        "## Walls that are not timber studs", "",
        "This revision has no fixing for masonry, concrete, aerated block or steel studs. Whoever designs one needs these "
        "characteristic loads on the wall cleat, at the bevel %g mm above its lower edge, without load factors:" % (p["controlled"]["wall_cleat_height"] - p["controlled"]["panel"] / 2), "",
        "| Loads | Down | Outward |", "|---|---|---|"]
    for k, a in ch.items():
        o.append("| %s | %.0f N | %.0f N |" % (k, a["down_N"], a["outward_N"]))
    o += ["", "## Proof load", "",
          "Not run. Test T4 puts %g kg in the cabinet, %.0f N down with the cabinet's weight, %.2f of the design load in LC3. "
          "It is a test for the builder to run, not a calculated pass." % (pr["contents_kg"], pr["total_down_N"], pr["share_of_design_LC3"]), ""]
    return "\n".join(o)


def main(argv):
    pack = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    p, sha = load(pack)
    checks, notes = run(p)
    ok = lambda *ids: all(x["result"] == "pass" for x in checks if x["id"][0] in ids)  # noqa: E731
    g = max(checks, key=lambda x: x["utilisation"])
    res = {"pack": p["id"], "revision": p["revision"], "parameters_sha256_12": sha, "checks": checks, "notes": notes,
           "wall_fixing_pass": ok("W", "R"), "cabinet_cleat_pass": ok("B"), "carcass_pass": ok("K"),
           "governing_utilisation": g["utilisation"], "governing_check": g["id"]}
    here = os.path.join(pack, "engineering", "calculations")
    with open(os.path.join(here, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(here, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(markdown(p, sha, checks, notes))
    for x in checks:
        print("%-3s %-5s %.2f  %s [%s]" % (x["id"], x["result"], x["utilisation"], x["check"], x["case"]))
    return 0 if ok("W", "R", "B", "K") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
