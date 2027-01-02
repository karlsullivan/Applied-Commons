#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-MV revision D (Moxon vise, twin-screw, clamped to a bench top).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json and writes engineering/calculations/results.json and results.md.
Python 3.8+ standard library only. Every input is a parameter; every formula is stated in the
check that uses it. The output is deterministic: the same parameters give the same files.
"""
import hashlib
import json
import math
import os
import sys

G = 9.81  # m/s2


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()
    def plain(node):                       # engineering data v1: an object with "value" stands for its value
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(v) for k, v in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def masses(p):
    """Each part group's mass (kg) and the y of its centre (mm, frame of design/model.json), and
    whether it lies above the joint between the base and the rear chop."""
    c, h, m = p["controlled"], p["hardware"], p["materials"]
    T, L, H, o = c["lamina_thickness"], c["chop_length"], c["chop_height"], c["model_opening"]
    timber = m["rho_mean"] * L * T * H * 1e-9            # one lamina
    ply = m["plywood_mass_per_m2"]
    base = ply * c["base_length"] * c["base_depth"] * 1e-6
    wheel = ply * 0.8284 * c["wheel_across_flats"] ** 2 * 1e-6   # regular octagon: 2(sqrt2 - 1) a^2
    rod = h["rod_mass_per_m"] * h["rod_length"] / 1000
    plate = m["steel_density"] * h["plate_thickness"] * (h["plate_width"] ** 2 - math.pi / 4 * h["plate_hole"] ** 2) * 1e-9
    nut, washer, acorn = 0.030, 0.040, 0.050             # DIN 934 M16, ISO 7093-1 M16, DIN 1587 M16
    bolt_set = 0.08                                      # DIN 603 M10 x 60, ISO 7093-1 M10, DIN 315 M10
    yb, yf = -2 * T, o + 2 * T
    rod_y0 = yb - h["nut_height"] - h["rear_end_past_nut"]
    return [("base", base, -c["base_depth"] / 2, False), ("fixing bolts", 2 * bolt_set, c["bolt_y"], False),
            ("rear chop", 2 * timber, -T, True), ("front chop", 2 * timber, o + T, True),
            ("anchor plates", 2 * plate, yb + h["plate_thickness"] / 2, True),
            ("rods", 2 * rod, rod_y0 + h["rod_length"] / 2, True), ("anchor nuts", 4 * nut, yb, True),
            ("washers", 2 * washer, yf, True), ("handwheel nuts", 2 * nut, yf + 10, True),
            ("handwheels", 2 * wheel, yf + 13, True), ("acorn nuts", 2 * acorn, rod_y0 + h["rod_length"], True)]


def run(p):
    c, h, d, m, b = p["controlled"], p["hardware"], p["duty"], p["materials"], p["host_bench"]
    sf = d["safety_factor"]
    T, H = c["lamina_thickness"], c["chop_height"]
    dia = h["rod_diameter"] / 1000                     # m
    kmod_gm = m["k_mod_short"] / m["gamma_M_timber"]
    checks, notes = [], {}

    def check(cid, what, demand, capacity, unit, basis):
        u = demand / capacity
        checks.append({"id": cid, "check": what, "demand": round(demand, 2), "capacity": round(capacity, 2),
                       "unit": unit, "utilisation": round(u, 3), "result": "pass" if u <= 1.0 else "FAIL",
                       "basis": basis})

    # Clamp force from hand torque: T = K F d (torque-tension relation, nut factor K).
    F_n = d["hand_torque_normal_Nm"] / (d["nut_factor"] * dia)
    F_x = d["hand_torque_max_Nm"] / (d["nut_factor"] * dia)
    notes["clamp_force_per_rod_N"] = {"normal": round(F_n, 1), "max_credible": round(F_x, 1)}

    # S1 rod tension, EN 1993-1-8 Table 3.4: F_t,Rd = 0.9 f_ub A_s / gamma_M2.
    Ft_Rd = 0.9 * h["rod_tensile"] * h["rod_stress_area"] / m["gamma_M2_steel"]
    check("S1", "Rod tension at the largest credible hand torque", F_x, Ft_Rd, "N",
          "F = T / (K d); F_t,Rd = 0.9 f_ub A_s / gamma_M2 (EN 1993-1-8 Table 3.4), class 8.8 f_ub = 800 N/mm2")

    # S2 washer bearing on the front chop, EN 1995-1-1 8.5.2(2): 3.0 f_c,90,k on the contact area.
    A_w = math.pi / 4 * (h["washer_outer"] ** 2 - h["front_hole"] ** 2)
    f_w = m["washer_bearing_factor"] * m["f_c_90_k"] * kmod_gm
    check("S2", "Washer bearing on the front chop, largest credible torque", F_x / A_w, f_w, "N/mm2",
          "area pi/4 (50^2 - 20^2) = %.0f mm2 over the 20 mm hole; 3.0 f_c,90,k k_mod / gamma_M "
          "(EN 1995-1-1 8.5.2(2), Table 3.1, Table 2.3)" % A_w)

    # S3 anchor plate (square washer DIN 436) bearing on the floor of its housing, less the
    # counterbore under it.
    A_p = h["plate_width"] ** 2 - math.pi / 4 * h["counterbore_diameter"] ** 2
    check("S3", "Anchor plate bearing on the rear chop, largest credible torque", F_x / A_p, f_w, "N/mm2",
          "effective area 50 x 50 less the 30 mm counterbore = %.0f mm2; as S2" % A_p)

    # S4 anchor plate bending across the counterbore: the outer nut's load spread over its 24 mm
    # across flats on a 30 mm simply supported span: M = F/4 (span - b/2).
    span, bnut = h["counterbore_diameter"], h["nut_across_flats"]
    M_p = F_x / 4 * (span - bnut / 2)
    W_p = h["plate_width"] * h["plate_thickness"] ** 2 / 6
    check("S4", "Anchor plate bending over the counterbore", M_p / W_p, m["plate_f_y"] / m["gamma_M0_steel"], "N/mm2",
          "M = F/4 (30 - 24/2) on a 50 x 5 strip, W = b t^2 / 6; DIN 436 washer f_y = %g N/mm2 (assumption A8)"
          % m["plate_f_y"])

    # S5 jam-nut lock: the two anchor nuts tightened against the plate; friction on both nut
    # faces must hold the whole handwheel torque (an upper bound: part of it is lost at the washer).
    P_j = d["jam_torque_Nm"] / (d["nut_factor"] * dia)
    T_lock = 2 * d["steel_friction"] * P_j * d["nut_bearing_radius"] / 1000
    check("S5", "Rod lock: anchor nuts against the plate hold the handwheel torque", sf * d["hand_torque_max_Nm"],
          T_lock, "N m", "preload P = T_j / (K d) = %.0f N; lock torque 2 mu P r_m (r_m = %.1f mm); demand 1.5 x "
          "the largest credible handwheel torque, a margin on friction" % (P_j, d["nut_bearing_radius"]))
    check("S6", "Jam preload within the rod's tension resistance", P_j + F_x, Ft_Rd, "N",
          "preload plus the largest clamp force, against S1's F_t,Rd")

    # S7 plate turning in its housing: the plate's edges bear on the housing's end-grain walls.
    F_wall = sf * d["hand_torque_max_Nm"] * 1000 / h["plate_width"]
    A_wall = h["plate_thickness"] * 20.0
    check("S7", "Anchor plate bearing on its housing walls (end grain)", F_wall / A_wall,
          m["f_c_0_k"] * kmod_gm, "N/mm2", "the housing takes what the lock takes (S5): couple 1.5 T / 50 mm on 5 x 20 mm of each wall; f_c,0,k = 21 N/mm2")

    # S8, S9 front chop bending and shear: two glued laminae, span = screw centres, a narrow board
    # at mid-length takes both rods' force (the worst case for the chop).
    span_c = c["screw_centres"]
    t2 = 2 * T
    W_c, I_c, A_c = H * t2 ** 2 / 6, H * t2 ** 3 / 12, H * t2
    M_c = 2 * F_x * span_c / 4
    k_h = min((150 / t2) ** 0.2, 1.3) if t2 < 150 else 1.0
    check("S8", "Front chop bending, narrow board at mid-length, largest credible torque", M_c / W_c,
          k_h * m["f_m_k"] * kmod_gm, "N/mm2",
          "M = 2F L/4, L = %d; section %d x %d (glued laminae); k_h = %.3f (EN 1995-1-1 3.2)" % (span_c, H, t2, k_h))
    tau = 1.5 * F_x / A_c
    check("S9", "Front chop shear at the glue line (the neutral axis)", tau,
          m["k_cr"] * m["f_v_k"] * kmod_gm, "N/mm2", "tau = 1.5 V / A, V = F; k_cr f_v,k (EN 1995-1-1 6.1.7)")
    defl_n = 2 * F_n * span_c ** 3 / (48 * m["E_0_mean"] * I_c)
    defl_x = 2 * F_x * span_c ** 3 / (48 * m["E_0_mean"] * I_c)
    check("S10", "Front chop bow at normal torque (jaws stay parallel)", defl_n, 0.5, "mm",
          "P L^3 / (48 E I), P = 2F at normal torque; limit 0.5 mm; at the largest credible torque %.2f mm" % defl_x)

    # S11, S19 rods bending under the edge force on the open, unclamped front chop. The force may act
    # anywhere along the chop's edge: at its end the nearer rod carries more than the whole force.
    yf = c["max_opening"] + 2 * T
    F_e = d["edge_force_N"]
    x_e, x_r = c["chop_length"] / 2, c["screw_centres"] / 2
    R_end = F_e * (x_e + x_r) / (2 * x_r)
    M_r = R_end * yf
    d_s = math.sqrt(4 * h["rod_stress_area"] / math.pi)
    W_pl, W_el = d_s ** 3 / 6, math.pi * d_s ** 3 / 32
    notes["rod_edge_force_N"] = {"force_at_mid_length": round(F_e / 2, 0), "force_at_chop_end": round(R_end, 0)}
    check("S11", "Rod bending, strength: 750 N x 1.5 down on the open front chop's edge, at its end", sf * M_r / W_pl,
          h["rod_yield"] / m["gamma_M0_steel"], "N/mm2",
          "the nearer rod takes 750 (%g + %g) / %g = %.0f N, a cantilever from the rear chop's jaw face, lever %d mm; "
          "plastic modulus d^3 / 6 of the stress area's circle (d = %.2f mm; EN 1993-1-1 6.2.5); class 8.8 f_yb = "
          "640 N/mm2 (EN 1993-1-8 Table 3.1); at mid-length each rod takes 375 N, %.2f"
          % (x_e, x_r, 2 * x_r, R_end, yf, d_s, sf * F_e / 2 * yf / W_pl / h["rod_yield"]))
    sag = R_end * yf ** 3 / (3 * 210000 * math.pi * d_s ** 4 / 64)
    check("S19", "Rod bending, no set: 750 N x 1.0 at the front chop's end", M_r / W_el, h["rod_yield"], "N/mm2",
          "as S11, unfactored, elastic modulus pi d^3 / 32; the front chop's end sinks about %.0f mm and comes back" % sag)

    # S12 the rods' bearing in the rear chop's holes under the same moment: a couple over the
    # chop's depth, each force on a third of it (EN 1995-1-1 8.5.1.1, load across the grain).
    dr = h["rod_diameter"]
    f_h0 = 0.082 * (1 - 0.01 * dr) * m["rho_k"]
    f_h90 = f_h0 / (1.35 + 0.015 * dr)
    F_cpl = sf * M_r / (2 * t2 / 3) + sf * R_end / 2
    check("S12", "Rod bearing in the rear chop's holes, 750 N x 1.5 at the front chop's end", F_cpl / (dr * t2 / 3),
          f_h90 * kmod_gm, "N/mm2",
          "couple 1.5 M / (2/3 x %d) plus half the shear, on 16 x %d mm; f_h,90,k = f_h,0,k / k_90 = %.1f N/mm2 "
          "(EN 1995-1-1 8.5.1.1 (8.31), (8.33))" % (t2, t2 / 3, f_h90))

    # S13 plywood handwheel: the hex recess drives the nut (epoxy not counted). The flats press at
    # several angles to the face grain, so the strength is the least over all angles (Tsai-Hill).
    r_c = h["nut_across_flats"] / 2
    a_flat = h["nut_across_flats"] / math.sqrt(3) / 3 * h["wheel_recess_depth"]
    F_flat = d["hand_torque_max_Nm"] * 1000 / (3 * r_c)
    fx, fy, fs = m["plywood_f_c_k"], m["plywood_f_c_across_k"], m["plywood_f_v_k"]

    def f_angle(deg):
        co, si = math.cos(math.radians(deg)) ** 2, math.sin(math.radians(deg)) ** 2
        return (co * co / fx ** 2 + si * si / fy ** 2 + co * si * (1 / fs ** 2 - 1 / fx ** 2)) ** -0.5
    f_ply_c, worst = min((f_angle(a), a) for a in range(91))
    check("S13", "Handwheel hex recess bearing at the largest credible torque", F_flat / a_flat,
          f_ply_c * m["k_mod_short"] / m["gamma_M_plywood"], "N/mm2",
          "three flats bear, a third of each flat's length, at r = 12 mm, recess %g deep; birch plywood f_c,k 27.2 along "
          "and 24.8 across the face grain, panel shear 9.5 N/mm2 (S11 in sources.md); least at %d degrees to the grain: %.1f"
          % (h["wheel_recess_depth"], worst, f_ply_c))

    # S14 work held: friction on both jaw faces against the largest working force.
    N = 2 * F_n
    check("S14", "Work held at normal torque against the largest working force", sf * max(
          d["vertical_work_N"], d["push_along_N"], d["push_across_N"]), 2 * d["jaw_friction"] * N, "N",
          "resistance 2 mu N, N = both rods' clamp force at normal torque; demand 1.5 x 300 N")

    # Vise mass and centre.
    rows = masses(p)
    mv = sum(r[1] for r in rows)
    yc = sum(r[1] * r[2] for r in rows) / mv
    m_above = sum(r[1] * r[2] for r in rows if r[3])       # kg mm, about the jaw face line
    notes["vise_mass_kg"] = round(mv, 2)
    notes["vise_centre_y_mm"] = round(yc, 1)

    # S15 the joint between the rear chop and the base: the edge force tips the chop forward about
    # its front bottom edge; the screws up through the base resist it in tension, two rows of n,
    # forces in proportion to their distance from that edge (glue not counted).
    M_j = sf * (F_e * yf + G * m_above)
    n = h["base_screws_per_row"]
    r1, r2 = T / 2, 1.5 * T
    F_s = M_j * r2 / (n * (r1 ** 2 + r2 ** 2))
    R_ax = m["screw_f_ax_k"] * h["base_screw_diameter"] * h["base_screw_thread"] * kmod_gm
    R_head = (m["screw_f_head_k"] * h["base_screw_head"] ** 2
              * (m["screw_head_rho_k"] / m["screw_rho_a"]) ** 0.8 * kmod_gm)
    T_all = F_s * n * (r1 + r2) / r2                      # all the screws' tension
    x_pull = sf * F_e * x_e / (sf * F_e + T_all)
    notes["base_screw_tension_N"] = round(F_s, 0)
    check("S15", "Rear chop held to the base: most loaded screw against withdrawal and head pull-through",
          F_s, min(R_ax, R_head), "N",
          "%d screws 5 x 70 in each of two rows %g and %g mm behind the jaw face; F = 1.5 M r / (n sum r^2); "
          "withdrawal f_ax,k d l_ef = %.0f N, head pull-through f_head,k d_h^2 (rho_k / rho_a)^0.8 = %.0f N (both x k_mod / "
          "gamma_M; f_head,k 8 N/mm2 for panels 12 to 20 mm thick, d_h %g mm, rho_k %g kg/m3: no density credit; assumption A11); with the force at the chop's end "
          "the screws pull the same and the pressure under the front edge centres %.0f mm from the middle, inside the chop"
          % (n, r1, r2, R_ax, R_head, h["base_screw_head"], m["screw_head_rho_k"], x_pull))

    # S16, S17 the fixing bolts: the vise tips forward about the bench's front edge (y = 0); two
    # bolts at bolt_y hold it down. Bearing on C24 values without the factor 3.0 of S2: a lower
    # bound for birch plywood (assumption A10). Bolt steel: F_t,Rd of M10 4.8 = 16.7 kN, not critical.
    lever_b = -c["bolt_y"]
    R_b = sf * (F_e * yf + mv * G * yc) / (2 * lever_b)
    notes["bolt_tension_factored_N"] = round(R_b, 0)
    f_ply = m["f_c_90_k"] * kmod_gm
    A_head = math.pi / 4 * (h["bolt_head_diameter"] ** 2 - h["bolt_hole"] ** 2)
    A_bw = math.pi / 4 * (h["bolt_washer_outer"] ** 2 - h["bolt_hole"] ** 2)
    check("S16", "Fixing bolt head bearing on the base under 750 N x 1.5 on the front chop", R_b / A_head, f_ply, "N/mm2",
          "R = 1.5 (750 y_f + m_v g y_c) / (2 x %d) = %.0f N per bolt; head 25 mm over an 11 mm hole, %.0f mm2; "
          "f_c,90,k 2.5 N/mm2 (assumption A10); with the force at the chop's end the pressure under the base "
          "centres %.0f mm from the middle, inside the base, and the bolts pull the same"
          % (lever_b, R_b, A_head, sf * F_e * x_e / (sf * F_e + 2 * R_b)))
    check("S17", "Fixing washer bearing under the bench top", R_b / A_bw, f_ply, "N/mm2",
          "washer 30 mm over an 11 mm hole, %.0f mm2; as S16" % A_bw)
    # S18 sliding: the bolt shanks bear in the base's holes (after up to 1 mm of slip in the
    # 11 mm holes); embedment on C24 values, a lower bound for birch plywood.
    db = h["bolt_diameter"]
    R_emb = 2 * 0.082 * (1 - 0.01 * db) * m["rho_k"] * c["base_thickness"] * db * kmod_gm
    check("S18", "Vise does not slide on the bench under the working pushes", sf * max(d["push_across_N"], d["push_along_N"]),
          R_emb, "N", "two bolt shanks bearing in the 18 mm base, f_h,0,k = 0.082 (1 - 0.01 d) rho_k "
          "(EN 1995-1-1 (8.32)) on t d; demand 1.5 x 150 N")

    # Host bench stability (the companion AC-BP-WB revision B, free-standing): forward tipping
    # about the front legs; the vise sits in front of them. Every overturning load x 1.5.
    a = b["com_inside_tipping_edge"]
    e = b["top_edge_outside_tipping_edge"]
    restore = b["mass"] * G * a
    vise_over = mv * G * (e + yc)
    h_push = b["height"] + c["base_thickness"] + H + d["work_above_jaws"]
    over_push = sf * (d["push_across_N"] * h_push + vise_over)
    over_edge = sf * (F_e * (e + yf) + vise_over)
    shelf = b["shelf_com_inside_tipping_edge"]
    ballast_push = max(0.0, (over_push - restore) / (G * shelf))
    ballast_edge = max(0.0, (over_edge - restore) / (G * shelf))
    uplift = max(0.0, (over_edge - restore) / b["tipping_edges_apart"])
    notes["host_bench"] = {
        "bench": b["name"], "push_height_mm": h_push,
        "restoring_kNmm": round(restore / 1000, 1),
        "overturning_push_kNmm": round(over_push / 1000, 1), "overturning_edge_kNmm": round(over_edge / 1000, 1),
        "ballast_for_push_kg": round(ballast_push, 1), "ballast_for_edge_kg": round(ballast_edge, 1),
        "uplift_at_back_legs_if_fixed_N": round(uplift, 0),
        "tipping_pull_unfixed_N": round((restore - vise_over) / h_push, 0)}
    ball = b["ballast_kg"] * G * shelf
    check("B1", "Companion bench with %g kg on its shelf: 100 N pull at the work top x 1.5" % b["ballast_kg"],
          over_push, restore + ball, "N mm",
          "pull toward the user at %d mm, tipping about the front legs; the vise's weight acts %d mm in front of "
          "them; free-standing and empty the bench needs %.0f kg" % (h_push, e + yc, ballast_push))
    check("B2", "Companion bench with %g kg on its shelf: 750 N x 1.5 down on the front chop" % b["ballast_kg"],
          over_edge, restore + ball, "N mm",
          "EN 527-2:2016 4.3 force at the front chop's front edge, %d mm in front of the front legs, and the vise's "
          "weight, both x 1.5; free-standing and empty the bench needs %.0f kg" % (e + yf, ballast_edge))
    check("B3", "Companion bench fixed instead: uplift per fixing at the back legs, 750 N x 1.5 on the front chop",
          uplift / b["fixings"], b["fixing_capacity_N"], "N",
          "(overturning - restoring) / %d mm between the tipping edges, shared by %d fixings; each fixing's design "
          "resistance is %d N or more (design-basis.md, The bench)" % (b["tipping_edges_apart"], b["fixings"], b["fixing_capacity_N"]))
    # B4 to B6 the shelf, its long rails and their joints under the ballast, a permanent load.
    P_b = sf * b["ballast_kg"] * G
    M_s = P_b / b["ballast_bags"] * b["shelf_span"] / 4
    W_s = b["shelf_strip_width"] * m["plywood_min_thickness"] ** 2 / 6
    check("B4", "Companion bench shelf under one 20 kg bag of the ballast", M_s / W_s,
          m["plywood_f_m_k"] * m["k_mod_permanent_plywood"] / m["gamma_M_plywood"], "N/mm2",
          "1.5 x one bag at mid-span of a %d mm span, on its own %d mm strip of 18 mm plywood (17.1 at the least); f_m,k %g "
          "N/mm2 across the face grain (S11 in sources.md), k_mod 0.6 permanent"
          % (b["shelf_span"], b["shelf_strip_width"], m["plywood_f_m_k"]))
    perm = m["k_mod_permanent_plywood"]                   # EN 1995-1-1 Table 3.1: 0.6 for timber too
    check("B5", "Companion bench lower long rail under half the ballast", P_b / 2 * b["lower_rail_length"] / 8 / (T * H ** 2 / 6),
          m["f_m_k"] * perm / m["gamma_M_timber"], "N/mm2",
          "1.5 x half the ballast spread along a %d mm rail, 45 x 95 on edge, C24, k_mod 0.6" % b["lower_rail_length"])
    check("B6", "Companion bench lower rail joints under the ballast", P_b / 8,
          b["joint_screw_short_N"] * perm / m["k_mod_short"], "N per screw",
          "four joints of two HBS 5 x 90; the bench's own short-term capacity per screw x 0.6 / 0.9")
    return checks, notes


def markdown(p, sha, checks, notes):
    n = notes
    hb = n["host_bench"]
    c = p["controlled"]
    out = ["# Calculations: AC-BP-MV revision D", "",
           "Generated by `engineering/calculations/calc.py` from `design/parameters.json` (SHA-256 %s). "
           "Units: N, mm, kg. A utilisation of 1.0 or less passes." % sha, "",
           "## Load convention", "",
           "- Strength and stability: working forces and the 750 N edge force x 1.5 (EN 1990, variable actions) on every "
           "part in the path: S11, S12, S14 to S18, B1 to B6. The vise's own weight is factored with them; the bench's, "
           "which helps, is not.",
           "- Clamping: the 20 N m torque is already an upper bound, four times the normal torque (assumption A2), and is "
           "not factored again (S1 to S4, S6, S8, S9, S13). S5 and S7 keep 1.5 as the margin on the lock's friction.",
           "- Serviceability: unfactored: the jaws' bow (S10) and no set in the rods (S19).", "",
           "## Inputs that set the loads", "",
           "- Clamp force from hand torque, T = K F d with K = %.2f (assumption A1) and d = 16 mm: "
           "%.0f N per rod at the normal %g N m, %.0f N at the largest credible %g N m (two hands on a 150 mm wheel, "
           "assumption A2)." % (p["duty"]["nut_factor"], n["clamp_force_per_rod_N"]["normal"],
                               p["duty"]["hand_torque_normal_Nm"], n["clamp_force_per_rod_N"]["max_credible"],
                               p["duty"]["hand_torque_max_Nm"]),
           "- 750 N down on the front chop's front top edge at maximum opening, anywhere along it: the EN 527-2:2016 4.3 "
           "test force for a work table's edge, used for the rods, the joints, the fixing and the bench.",
           "- Timber C24 (EN 338): f_m,k 24, f_c,90,k 2.5, f_c,0,k 21, f_v,k 4.0 N/mm2, E_0,mean 11 000 N/mm2, "
           "characteristic density 350, mean 420 kg/m3. Every load is short-term: k_mod 0.9 (EN 1995-1-1 Table 3.1, "
           "service class 1 or 2); gamma_M 1.3 (Table 2.3). The ballast on the bench shelf is permanent: k_mod 0.6.",
           "- Steel: rod class 8.8, f_yb 640, f_ub 800 N/mm2 (EN 1993-1-8 Table 3.1); stress area 157 mm2; anchor "
           "plate a DIN 436 square washer, steel 100 HV, f_y taken as %g N/mm2 (assumption A8)." % p["materials"]["plate_f_y"],
           "- Vise mass %.1f kg; its centre lies %.0f mm in front of the bench's front edge at maximum opening."
           % (n["vise_mass_kg"], n["vise_centre_y_mm"]), "",
           "## Checks", "",
           "| ID | Check | Demand | Capacity | Unit | Utilisation | Result | Basis |",
           "|---|---|---|---|---|---|---|---|"]
    for x in checks:
        out.append("| %s | %s | %s | %s | %s | %.2f | %s | %s |" % (
            x["id"], x["check"], _num(x["demand"]), _num(x["capacity"]), x["unit"], x["utilisation"],
            x["result"], x["basis"]))
    vise = [x for x in checks if x["id"].startswith("S")]
    out += ["", "## Result", "",
            "Vise checks S1 to S19: %s; governing utilisation %.2f (%s)." % (
                "all pass" if all(x["result"] == "pass" for x in vise) else "a check FAILS",
                max(x["utilisation"] for x in vise), max(vise, key=lambda x: x["utilisation"])["id"]),
            "",
            "## Fixing the vise to the bench", "",
            "Two carriage bolts M10 x 60 pass through the base and the bench top, %d mm behind the bench's front "
            "edge and %d mm either side of the vise's centre, with a washer and a wing nut under the top. Under 750 N "
            "on the front chop each carries %d N with the safety factor (S16, S17). On the companion bench the bolt "
            "line lies behind the front rail (model check C12). The rear chop is glued and screwed to the base from "
            "below; its most loaded screw carries %d N (S15)."
            % (-c["bolt_y"], c["bolt_x"], n["bolt_tension_factored_N"], n["base_screw_tension_N"]), "",
            "## The bench the vise is fixed to", "",
            "The vise sits at the bench's front edge, in front of the bench's front legs, and raises the work by "
            "113 mm. A light free-standing bench tips forward. The companion bench, AC-BP-WB revision B, weighs "
            "43.7 kg; its centre of mass lies 218 mm inside its front legs' tipping edge and its top edge 70 mm in "
            "front of that edge. Standing free and empty with the vise on it:", "",
            "- Pulled toward the user at the work top (%d mm above the floor), it tips at %d N; the duty is 100 N "
            "with every load x 1.5, which needs %.0f kg on the shelf."
            % (hb["push_height_mm"], hb["tipping_pull_unfixed_N"], hb["ballast_for_push_kg"]),
            "- 750 N x 1.5 leaning on the front chop needs %.0f kg on the shelf." % hb["ballast_for_edge_kg"],
            "- Fixed to the floor or wall at its back legs instead, the fixings hold %d N of uplift between them (x 1.5 included)."
            % hb["uplift_at_back_legs_if_fixed_N"], "",
            "So the vise is used on the companion bench only when the bench is fixed (B3) or carries %g kg on its "
            "shelf (B1, B2, B4 to B6: %s); design-basis.md, The bench. Any other bench is checked the same way: its mass "
            "times the distance from its centre of mass to its front legs' tipping edge must exceed the overturning "
            "moments above." % (p["host_bench"]["ballast_kg"], p["host_bench"]["ballast_basis"]), ""]
    return "\n".join(out) + "\n"


def _num(x):
    return ("%.0f" % x) if abs(x) >= 100 else ("%.2f" % x)


def main(argv):
    pack = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    p, sha = load(pack)
    checks, notes = run(p)
    vise = [x for x in checks if x["id"].startswith("S")]
    res = {"pack": p["document"]["id"], "revision": p["document"]["revision"], "parameters_sha256_12": sha,
           "checks": checks, "notes": notes,
           "vise_checks_pass": all(x["result"] == "pass" for x in vise),
           "governing_utilisation": max(x["utilisation"] for x in vise),
           "companion_bench_rule_pass": all(x["result"] == "pass" for x in checks if x["id"].startswith("B"))}
    here = os.path.join(pack, "engineering", "calculations")
    with open(os.path.join(here, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(here, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(markdown(p, sha, checks, notes))
    for x in checks:
        print("%-4s %-5s %.2f  %s" % (x["id"], x["result"], x["utilisation"], x["check"]))
    print(json.dumps(notes, sort_keys=True))
    return 0 if res["vise_checks_pass"] and res["companion_bench_rule_pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
