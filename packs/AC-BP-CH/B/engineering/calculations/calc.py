#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-CH revision B (mobile chicken house).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build. Run on its own to print the results:

    python3 engineering/calculations/calc.py

Methods: the AC calculation library (accalc), copied beside this file; its
version is named in the manifest. Limit states after EN 1995-1-1 (Eurocode 5)
with actions from EN 1991-1-3 (snow) and EN 1991-1-4 (wind). Material values:
C24 from EN 338:2016 Table 1 for untreated timber; treated timber of unstated
grade is designed as C18; birch plywood from the Metsä Wood technical data.
Service class 3 throughout (outdoors, ground contact). Assumptions are listed
in ASSUMPTIONS and copied into results.md. Digital checks only: they do not
replace the physical tests in commissioning/acceptance-tests.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import accalc  # noqa: E402
from accalc.fasteners import (FU_BOLT_46, FU_SCREW, ROPE_SHARE, design, embedding_bolt, embedding_nail,  # noqa: E402
                              johansen_timber, screw_axial_eta, screw_withdrawal, steel_plate, washer_bearing,
                              yield_moment)
from accalc.report import check  # noqa: E402
from accalc.timber import C18, C24, GAMMA_M, GAMMA_G, GAMMA_Q, KCR, KDEF, KMOD, PLY_FORM_18 as PLY, fm_d, kc  # noqa: E402,F401
from accalc.wind import CPI, RHO_AIR, monopitch_cpe, peak_pressure, wall_cpe  # noqa: E402

G = 9.81
CALC_LIBRARY = accalc.VERSION
SERVICE_CLASS = 3
G_INF = 0.9          # EN 1990 Table A1.2(A) and (B): permanent action, favourable

# Generic wood and connector screws: effective diameter for lateral load (EN 1995-1-1 8.7.1(3)), conservative.
SCREW_D_EF = {"S5x45": 3.4, "S5x70": 3.4, "CS5x40": 3.4, "S6x100": 4.0, "S6x160": 4.0}
SCREW_D = {"S6x100": 6.0, "S6x160": 6.0}
# Nest-unit screws, loaded in withdrawal: Rotho Blaas HBS 5 x 45 (HBS545), ETA-11/0030 issued 2022-01-18.
# EN 1995-1-1 8.7.2 covers withdrawal of screws from 6 mm only, so a 5 mm screw in withdrawal needs its ETA values.
ETA_REF = "ETA-11/0030 (Rotho Blaas HBS), issued 2022-01-18"
HBS545 = {"code": "HBS545", "d": 5.0, "My": 5400.0, "ftens": 7900.0, "b": 24.0, "dk": 10.0}
FAX_K, FHEAD_K, RHO_A = 11.7, 10.5, 350.0
GAMMA_STEEL = 1.25   # EN 1993-1-1 gamma_M2 for the screw's own tensile strength
WASHER_D = 40.0      # outer diameter of the bolt washers (mm)

ASSUMPTIONS = [
    "Actions: snow s = mu1 Ce Ct sk (EN 1991-1-3) on plan area, medium-term; wind peak pressure qp(z) for terrain category II (EN 1991-1-4, z0 = 0.05 m, zmin = 2 m, kr = 0.19, co = 1), short-term; point loads instantaneous; perch and nest loads long-term. Combinations (design-basis.md): gamma_G 1.35 (0.9 favourable), gamma_Q 1.5, psi0 snow 0.7, wind 0.6; stability (EQU) 0.9 permanent, 1.5 wind.",
    "Snow sk and wind vb,0 are the values in design/parameters.json; the Estonian national annex values were not available to this draft and must be confirmed (design-basis.md).",
    "Wind cpe,10 for the monopitch roof from EN 1991-1-4 Tables 7.3a and 7.3b, linear in pitch between 5 and 15 degrees; walls D/E from Table 7.1 by h/d with the 0.85 lack-of-correlation factor (7.2.2(3)); cpi +0.2 or -0.3, whichever is worse (7.2.9(6)); overhang underside +0.8 on the windward eave, as the windward wall. The values used are listed in results.md.",
    "Service class 3, kdef 2.0. Untreated members C24 (EN 338); treated members (skids, posts, sills, bottom rails) of unstated grade designed as C18. k_h = 1 for members 150 mm deep or more (EN 1995-1-1 3.2(3)).",
    "Across the house, the long-wall wind goes through the posts (simply supported between the base bolt and the roof) to the roof diaphragm (battens, sheets and steel X straps in the end bays) and down the two end walls. The intermediate frames carry gravity and uplift only; the knee gussets carry shear at the post top, not frame moments.",
    "End-wall racking: plywood shear walls with fastener capacity per EN 1995-1-1 9.2.4.2 (Method A); the openings are allowed for by the perforated-shear-wall reduction C0 = r/(3 - 2r), r = 1/(1 + A0/(h sum Li)) (AWC SDPWS 4.3, not part of Eurocode 5), with hold-down at the corner posts only. A reviewer must accept or replace this model.",
    "Along the house, half the end-wall wind goes to the roof plane and the corner-post tops, then through the eave rails to one steel X strap per long wall in the front bay, and into the skids through the bottom rails; the other half goes through the end sill to the corner-post bases and the post bolts.",
    "Generic screws, lateral: EN 1995-1-1 8.2.2 (Johansen, single shear, no rope effect) with effective diameters 3.4 mm (5 mm screws) and 4.0 mm (6 mm screws), f_u %.0f N/mm2; plywood embedment taken as the timber's; thin steel plate rules (8.2.3) for the perforated strap. Withdrawal of 6 mm screws: EN 1995-1-1 8.7.2. Bolts M10 and M12 property class 4.6 with the rope effect from 40 mm washers, limited to 25 %%; steel plate between thin and thick interpolated (8.2.3)." % FU_SCREW,
    "Nest-unit screws: HBS 5 x 45 (%s), the only 5 mm screws loaded in withdrawal. Lateral: Johansen with d = 5.0 mm and the ETA's M_y,k 5.4 Nm, embedment in C18 (the bottom rail). Axial: f_ax,k 11.7 N/mm2 over the 24 mm thread in the mid rail (C24), head pull-through f_head,k 10.5 N/mm2 with d_k 10 mm and the plywood taken as C24 (birch plywood is denser), tension 7.9 kN over gamma_M2 1.25; the smallest governs. Combined: EN 1995-1-1 8.7.3." % ETA_REF,
    "Steel straps: 40 x 1.5 perforated galvanised strap, steel S250GD, net section with two 5 mm holes across; the strap's own data sheet governs when bought.",
    "Skids: each two-lamination skid (90 x 195, C18) spans the house length carrying half the loaded house with a dynamic factor while towed over a hollow; laminations screwed, not glued, so only the sum of the two lamination capacities is used.",
    "Towing: start-up pull = friction coefficient x (house + hens) x mass factor, x dynamic factor, x gamma_Q 1.5; a two-leg bridle from the front plates shares it equally; the bridle angle increases each leg's force. The bridle apex is free, so towing does not twist the house (stated, not proven; acceptance test T6 checks the diagonals after towing).",
    "Stability (EQU): the house tips about the leeward skid's outer face or lifts bodily; anchors at the four skid ends with straps at 45 degrees in plan and elevation; only the two windward anchors resist tipping; all four resist sliding with the ground friction coefficient. The anchor tension is a design value. Each anchor is proof-loaded on site above it (T5). The loss of one windward anchor is not designed for: the other would take twice the tension.",
    "The roof and wall sheets and their screws are designed by their supplier's span and fixing tables for the batten spacing used; this calculation does not check the sheet.",
]


def run(geo):
    d, wf, p = geo["duty"], geo["welfare"], geo["p"]
    km = KMOD[SERVICE_CLASS]
    gm_c = GAMMA_M["connection"]
    checks, rules = [], []
    W, L, s = geo["W"], geo["L"], geo["s"]
    pitch = math.degrees(geo["theta"])
    cs = geo["cos"]
    hr, pw, hs = geo["hr"], geo["pw"], geo["hs"]
    mass = geo["mass_kg"]
    Gk = mass * G / 1000.0                                  # kN
    hens_kN = p["flock_hens"] * d["hen_mass_kg"] * G / 1000.0
    roof_d = W + 2 * geo["ov"]                              # across, plan
    roof_b = geo["bx1"] - geo["bx0"]                        # along
    roof_area = roof_d * roof_b / 1e6
    gm = geo["group_mass"]
    g_roof = (gm["P07"] + gm["P32"] + gm["P33"]) * G / 1000.0 / roof_area       # kN/m2 plan
    s_roof = d["snow_mu1"] * d["snow_Ce"] * d["snow_Ct"] * d["snow_sk_kN_m2"]
    z_ref = geo["env"][5]
    qp = peak_pressure(d["wind_vb0_m_s"] * d["wind_c_dir"] * d["wind_c_season"], "II", z_ref / 1000.0)[0] / 1000.0
    loads = {"snow_roof_kN_m2": s_roof, "qp_kN_m2": qp, "z_ref_mm": z_ref, "g_roof_kN_m2": g_roof,
             "self_weight_kN": Gk}

    def fmd(mat, dur, h):
        return fm_d(mat, km[dur], h)

    def lateral(item, t1, t2, dur="short", rho=None):
        dd = SCREW_D_EF[item]
        rk, mode = johansen_timber(t1, t2, dd, embedding_nail(dd, rho or C24["rho_k"]), yield_moment(dd, FU_SCREW))
        return {"FvRk": rk, "mode": mode, "FvRd": design(rk, km[dur], gm_c), "t1": t1, "t2": t2}

    def withdrawal(item, lef, dur="short", rho=None):
        w = screw_withdrawal(SCREW_D[item], lef, rho or C24["rho_k"])
        return {"FaxRk": w["FaxRk"], "FaxRd": design(w["FaxRk"], km[dur], gm_c), "lef": lef}

    def strap_screw(item, t_pen, dur="short"):
        dd = SCREW_D_EF[item]
        rk, mode = steel_plate(1.5, t_pen, dd, embedding_nail(dd, C24["rho_k"]), yield_moment(dd, FU_SCREW))
        return {"FvRk": rk, "FvRd": design(rk, km[dur], gm_c)}

    def bolt_timber(dia, t1, t2, alpha1, alpha2, rho, dur="short"):
        fh1, fh2 = embedding_bolt(dia, rho, alpha1), embedding_bolt(dia, rho, alpha2)
        rk, mode = johansen_timber(t1, t2, dia, fh1, yield_moment(dia, FU_BOLT_46), fh2 / fh1,
                                   washer_bearing(C18["fc90k"], WASHER_D, dia + 1), ROPE_SHARE["bolt"])
        return {"FvRk": rk, "FvRd": design(rk, km[dur], gm_c)}

    def bolt_steel(dia, t_steel, t1, alpha, rho, dur="short"):
        rk, mode = steel_plate(t_steel, t1, dia, embedding_bolt(dia, rho, alpha), yield_moment(dia, FU_BOLT_46))
        return {"FvRk": rk, "FvRd": design(rk, km[dur], gm_c)}

    def cpe(theta, zone):
        return monopitch_cpe(pitch, theta, zone)

    # ---- roof battens (flat 45 x 95, simply supported between rafters)
    rc = sorted((a + b) / 2.0 for a, b in geo["raf_x"])
    bspan = max(rc[i + 1] - rc[i] for i in range(len(rc) - 1))
    rows = geo["rows"]
    trib = max(rows[i + 1] - rows[i] for i in range(len(rows) - 1))     # along the slope
    Wb = 95 * 45 ** 2 / 6.0
    Ib = 95 * 45 ** 3 / 12.0
    wd = (GAMMA_G * g_roof + GAMMA_Q * s_roof) * cs * cs * trib / 1000.0        # N/mm normal to the slope
    Md = wd * bspan ** 2 / 8.0
    checks.append(check("BATTEN-SNOW", "Batten bending, snow", Md / Wb, fmd(C24, "medium", 45), "N/mm2",
                        "span %.0f mm, %.0f mm of roof each" % (bspan, trib)))
    Mp = GAMMA_Q * d["roof_point_load_kN"] * 1000 * bspan / 4.0 + GAMMA_G * g_roof * trib / 1000.0 * bspan ** 2 / 8.0
    checks.append(check("BATTEN-POINT", "Batten bending, 1 kN person at mid-span", Mp / Wb, fmd(C24, "instantaneous", 45),
                        "N/mm2", "EN 1991-1-1 roof category H point load"))
    defl = 5 * s_roof * cs * cs * trib / 1000.0 * bspan ** 4 / (384 * C24["E0mean"] * Ib) * (1 + d["snow_psi2"] * KDEF[SERVICE_CLASS])
    checks.append(check("BATTEN-SLS", "Batten deflection, snow, final", defl, bspan / 150.0, "mm", "limit span/150"))
    # local uplift on edge battens, screw withdrawal
    cpe_loc = min(cpe("180", "F"), cpe("90", "Fup"))
    up_press = qp * (-cpe_loc + CPI[0])
    lef_b = 100 - 45 - 6
    wd_b = withdrawal("S6x100", lef_b)
    f_up = (GAMMA_Q * up_press - G_INF * g_roof) * trib * bspan / 1e6 * 1000         # N per screw
    checks.append(check("BATTEN-UPLIFT", "Batten screw withdrawal, edge zone uplift", f_up, wd_b["FaxRd"], "N",
                        "cpe %.1f, cpi +0.2; 1 S6x100 per crossing" % cpe_loc))

    # ---- rafters
    rspan = geo["yhp1"] - geo["ylp0"] - pw            # between post centres, plan
    trib_r = s
    wr = (GAMMA_G * g_roof + GAMMA_Q * s_roof) * trib_r / 1000.0                # N/mm on plan
    Wr = 45 * hr ** 2 / 6.0
    Ir = 45 * hr ** 3 / 12.0
    Mr = wr * rspan ** 2 / 8.0
    checks.append(check("RAFTER-BEND", "Rafter bending, snow", Mr / Wr, fmd(C24, "medium", hr), "N/mm2",
                        "plan span %.0f mm, %.0f mm of roof each" % (rspan, trib_r)))
    Vr = wr * rspan / 2.0
    tau = 1.5 * Vr / (KCR * 45 * hr)
    checks.append(check("RAFTER-SHEAR", "Rafter shear at the post", tau, km["medium"] * C24["fvk"] / GAMMA_M["timber"],
                        "N/mm2", "k_cr 0.67"))
    sig90 = Vr / (45 * pw)
    checks.append(check("RAFTER-BEARING", "Rafter bearing on the post top", sig90,
                        1.5 * km["medium"] * C24["fc90k"] / GAMMA_M["timber"], "N/mm2", "k_c,90 1.5 (C24, on a support)"))
    span_s = rspan / cs
    d_snow = 5 * (s_roof * trib_r / 1000.0 * cs) * cs * span_s ** 4 / (384 * C24["E0mean"] * Ir)
    d_g = 5 * (g_roof * trib_r / 1000.0 * cs) * cs * span_s ** 4 / (384 * C24["E0mean"] * Ir)
    d_fin = d_snow * (1 + d["snow_psi2"] * KDEF[SERVICE_CLASS]) + d_g * (1 + KDEF[SERVICE_CLASS])
    checks.append(check("RAFTER-SLS", "Rafter deflection, snow, final", d_fin, span_s / 200.0, "mm", "limit span/200"))

    # ---- wind across: posts, gussets, post bolts
    h_wall = geo["he"]
    cD, cE = wall_cpe(h_wall / 1000.0, W / 1000.0)
    net_wall = qp * ((cD - cE) * 0.85)
    w_post = GAMMA_Q * qp * (cD + 0.3) * s / 1000.0                            # N/mm, windward post with cpi -0.3
    Hp = geo["he"] - geo["zb"]
    Mpost = w_post * Hp ** 2 / 8.0
    Np = GAMMA_G * g_roof * s * rspan / 2 / 1e6 * 1000 + GAMMA_Q * d["snow_psi0"] * s_roof * s * rspan / 2 / 1e6 * 1000
    Wp = pw ** 3 / 6.0
    kcp = kc(Hp, pw / math.sqrt(12), C18)
    util_post = Np / (pw * pw) / (kcp * km["short"] * C18["fc0k"] / GAMMA_M["timber"]) + Mpost / Wp / fmd(C18, "short", pw)
    checks.append(check("POST-COMB", "High-side post, wind across plus snow, buckling", util_post, 1.0, "-",
                        "eq. 6.23; height %.0f mm, k_c %.2f" % (Hp, kcp)))
    R_top = w_post * Hp / 2.0                                              # N
    # uplift on one intermediate frame (theta 180, strip with F within e/4 of the ends, else G/H)
    e = min(L, 2 * h_wall)
    cpe_strip = (e / 10.0 * cpe("180", "F") + (roof_d - e / 10.0) * cpe("180", "H")) / roof_d
    v_up = qp * ((-cpe_strip + CPI[0]) * roof_d + 0.8 * geo["ov"]) / 1000.0           # kN/m along the house
    frame_up = (GAMMA_Q * v_up - G_INF * g_roof * roof_d / 1000.0) * s / 1000.0       # kN per frame, design
    post_up = frame_up / 2.0 * 1000 * 1.15                                            # N, 15 % to the windward post
    gs = lateral("S5x45", 18, 27)
    gp = [(y, -dz) for y in geo["gp_y"] for dz in geo["gp_dz"]]
    cy = sum(q[0] for q in gp) / len(gp)
    cz = sum(q[1] for q in gp) / len(gp)
    zu = geo["zu"]
    gr_pts = [(y, zu(y) + hr / cs - off / cs) for y in geo["gr_y"] for off in geo["gr_off"]]
    gry = sum(q[0] for q in gr_pts) / len(gr_pts)
    grz = sum(q[1] for q in gr_pts) / len(gr_pts)
    ecc_y = gry - cy
    ecc_z = grz - (zu(cy) + cz)
    F_res = math.hypot(post_up, R_top)
    M_g = post_up * ecc_y + R_top * ecc_z
    r2 = [(q[0] - cy) ** 2 + (q[1] - cz) ** 2 for q in gp]
    f_post = F_res / len(gp) + abs(M_g) * math.sqrt(max(r2)) / sum(r2)
    checks.append(check("GUSSET-POST", "Knee gusset screws into the post, uplift and wind", f_post, gs["FvRd"], "N",
                        "%d S5x45; eccentricities %.0f and %.0f mm" % (len(gp), ecc_y, ecc_z)))
    f_raf = F_res / len(gr_pts)
    checks.append(check("GUSSET-RAFTER", "Knee gusset screws into the rafter", f_raf, gs["FvRd"], "N", "6 S5x45, group centred over the post"))
    pb_cap = bolt_timber(geo["fixing"]["post_bolt_d"], 90, pw, 90, 0, C18["rho_k"])
    checks.append(check("POST-BOLT", "Post-to-skid bolt, uplift", post_up, pb_cap["FvRd"], "N",
                        "M10 4.6 through skid (90) and post (95)"))
    wash = R_top / (math.pi / 4 * (WASHER_D ** 2 - 11 ** 2))
    checks.append(check("WASHER-BEARING", "Post bolt washer bearing, wind across", wash,
                        3.0 * km["short"] * C18["fc90k"] / GAMMA_M["timber"], "N/mm2", "%d mm washer, 3 f_c,90 (8.5.2)" % WASHER_D))

    # ---- end walls racking (wind across) and roof diaphragm
    F_long = GAMMA_Q * net_wall * L * (geo["le"] + geo["he"]) / 2.0 / 1e6              # kN, whole long wall
    F_top = F_long / 2.0 + GAMMA_Q * qp * 0.8 * geo["ov"] * L / 1e6
    F_end = F_top / 2.0                                                               # per end wall
    ff = gs["FvRd"] / 1000.0                                                          # kN per screw
    sp = geo["fixing"]["panel_screw_spacing_max"]
    wall_len = (W - 2 * geo["ylp0"]) / 1000.0
    h_e = (geo["le"] + geo["he"]) / 2000.0
    for name, a0, lsum in (("front", wf["pophole_width"] * wf["pophole_height"] / 1e6,
                            wall_len - wf["pophole_width"] / 1000.0),
                           ("rear", (geo["ych"] - geo["ycl"]) * (geo["zj"] - geo["ply_bot"]) / 1e6,
                            wall_len - (geo["ych"] - geo["ycl"]) / 1000.0)):
        r = 1.0 / (1.0 + a0 / (h_e * lsum))
        c0 = r / (3 - 2 * r)
        cap = ff * 1000.0 / sp * wall_len * c0
        checks.append(check("ENDWALL-RACKING-" + name.upper(), "End wall racking, %s" % name, F_end, cap, "kN",
                            "Method A with perforated-wall factor C0 %.2f" % c0))
    T_hold = F_end * h_e / wall_len
    corner_up = post_up * (s / 2.0 + 195) / s          # half a bay plus the end overhang of the battens
    checks.append(check("ENDWALL-HOLDDOWN", "Corner post hold-down plus its roof uplift", T_hold * 1000 + corner_up,
                        pb_cap["FvRd"], "N", "M10 bolt"))
    # roof diaphragm X straps in the end bays: the end-wall reaction comes off the roof plane
    roof_strap_ang = math.atan2((W - 90) / cs, geo["xf"][1] + pw)
    T_rs = F_end / math.sin(roof_strap_ang) * 1000
    strap_cap = 250.0 * (40 - 2 * 5) * 1.5 / 1.0
    checks.append(check("ROOF-STRAP", "Roof X strap tension", T_rs, strap_cap, "N", "40 x 1.5 S250GD, net section"))
    cs_scr = strap_screw("CS5x40", 38.5)
    n_ss = geo["fixing"]["strap_screws_per_end"]
    checks.append(check("ROOF-STRAP-SCREWS", "Roof strap screws into the end batten", T_rs / n_ss, cs_scr["FvRd"], "N",
                        "%d CS5x40 each end" % n_ss))

    # ---- wind along: long walls
    cD2, cE2 = wall_cpe(h_wall / 1000.0, L / 1000.0)
    F_endwind = GAMMA_Q * qp * (cD2 - cE2) * 0.85 * geo["end_area"] / 1e6
    H_side = F_endwind / 2.0 / 2.0                                               # top half, per long wall
    phi = math.radians(geo["strap_angle_deg"])
    T_ws = H_side / math.cos(phi) * 1000
    checks.append(check("WALL-STRAP", "Long-wall X strap tension, wind along", T_ws, strap_cap, "N",
                        "strap at %.0f deg" % geo["strap_angle_deg"]))
    checks.append(check("WALL-STRAP-SCREWS", "Wall strap screws into the rails", T_ws / n_ss, cs_scr["FvRd"], "N",
                        "%d CS5x40 each end" % n_ss))
    rp = lateral("S6x100", 45, 55)
    checks.append(check("RAIL-POST-SCREW", "Eave rail to corner post, wind along", H_side * 1000 / 2, rp["FvRd"], "N",
                        "2 S6x100 at each corner post"))
    br = lateral("S6x160", 95, 65, rho=C18["rho_k"])
    n_br_bay = max(1, int((geo["xf"][1] + pw + geo["fixing"]["rail_end_extension"]) // geo["fixing"]["bottom_rail_screw_spacing"]))
    wbr = withdrawal("S6x160", 65 - 6, rho=C18["rho_k"])
    f_v = H_side * 1000 / n_br_bay
    f_ax = H_side * 1000 * math.tan(phi) / 2
    checks.append(check("BOTTOM-RAIL-SCREWS", "Bottom rail to skid, strap foot (shear and withdrawal)",
                        (f_v / br["FvRd"]) ** 2 + (f_ax / wbr["FaxRd"]) ** 2, 1.0, "-",
                        "%d S6x160 in the front bay, 2 take the lift; eq. 8.28" % n_br_bay))
    w_rail = GAMMA_Q * qp * (1.2 + 0.2) * 650 / 1000.0
    Wr_w = 95 * 45 ** 2 / 6.0
    checks.append(check("RAIL-WIND", "Mid rail bending across, corner suction", w_rail * s ** 2 / 8 / Wr_w,
                        fmd(C24, "short", 45), "N/mm2", "cpe -1.2 zone A, 650 mm of sheet"))
    w_sill = GAMMA_Q * qp * cD2 * h_e / 2.0                                      # N/mm, half the wall height
    span_sill = W - 2 * geo["ylp1"]
    checks.append(check("END-SILL", "End sill bending out of plane", w_sill * span_sill ** 2 / 8 / (195 * 45 ** 2 / 6.0),
                        fmd(C18, "short", 45), "N/mm2", "between the corner posts"))

    # ---- base: skids, tow plates
    w_sk = GAMMA_Q * d["tow_dynamic_factor"] * (Gk + hens_kN) / 2.0 / L          # kN/mm
    M_sk = w_sk * 1000 * L ** 2 / 8.0
    W_sk = 2 * 45 * 195 ** 2 / 6.0
    checks.append(check("SKID-BRIDGE", "Skid bending, house towed over a hollow", M_sk / W_sk, fmd(C18, "instantaneous", 195),
                        "N/mm2", "each skid spans the house length"))
    pull = d["tow_friction"] * (Gk + hens_kN) * d["tow_mass_factor"]
    leg_ang = math.asin(min(0.95, (W / 2.0) / d["bridle_leg_mm"]))
    per_plate = GAMMA_Q * d["tow_dynamic_factor"] * pull / 2.0 / math.cos(leg_ang)
    tb = bolt_steel(geo["fixing"]["tow_bolt_d"], 8, 90, 0, C18["rho_k"])
    nef = min(2.0, 2 ** 0.9 * (100.0 / (13 * geo["fixing"]["tow_bolt_d"])) ** 0.25)
    checks.append(check("TOW-PLATE-BOLTS", "Tow plate bolts, start-up pull", per_plate * 1000, nef * tb["FvRd"], "N",
                        "2 M12, n_ef %.2f" % nef))
    net_plate = (60 - 18) * 8 * 0.9 * 360 / 1.25
    checks.append(check("TOW-PLATE-STEEL", "Tow plate net section at the shackle hole", per_plate * 1000, net_plate, "N",
                        "EN 1993-1-1 6.2.3"))

    # ---- interior
    hen = d["hen_mass_kg"] * G
    span_p = geo["perch_span"]
    wpch = hen / d["perch_crowding_mm"]
    Mpch = GAMMA_Q * wpch * span_p ** 2 / 8.0 + GAMMA_Q * hen * (d["hen_landing_factor"] - 1) * span_p / 4.0
    Wpch = 45 * 95 ** 2 / 6.0
    Ipch = 45 * 95 ** 3 / 12.0
    checks.append(check("PERCH-BEND", "Perch bending, full of hens plus a landing", Mpch / Wpch, fmd(C24, "long", 95),
                        "N/mm2", "span %.0f mm" % span_p))
    d_p = 5 * wpch * span_p ** 4 / (384 * C24["E0mean"] * Ipch) * (1 + KDEF[SERVICE_CLASS])
    checks.append(check("PERCH-SLS", "Perch deflection, full, final", d_p, span_p / 200.0, "mm", "limit span/200"))
    pitch_p = geo["px"][1] - geo["px"][0] if len(geo["px"]) > 1 else 345
    R_p = wpch * span_p / 2.0
    w_led = R_p / pitch_p
    checks.append(check("LEDGER-BEND", "Perch ledger bending", GAMMA_Q * w_led * s ** 2 / 8 / Wpch, fmd(C24, "long", 95),
                        "N/mm2", "spans between posts"))
    ls = lateral("S6x100", 45, 55, "long", rho=C18["rho_k"])
    checks.append(check("LEDGER-SCREWS", "Ledger to post screws", GAMMA_Q * w_led * s / 2.0, 2 * ls["FvRd"], "N", "2 S6x100 per post"))
    nest_W = (geo["nest_unit_mass"] * G + 2 * d["nest_hens_each"] * hen + 2 * d["nest_pad_and_eggs_kg"] * G) * GAMMA_Q + \
        GAMMA_Q * d["lid_lean_N"]
    rk_n, mode_n = johansen_timber(18, 27, HBS545["d"], embedding_nail(HBS545["d"], C18["rho_k"]), HBS545["My"])
    ns = design(rk_n, km["long"], gm_c)
    nw = screw_axial_eta(HBS545["d"], 27, HBS545["b"], C24["rho_k"], FAX_K, RHO_A, HBS545["ftens"], km["long"], gm_c,
                         GAMMA_STEEL, HBS545["dk"], FHEAD_K, C24["rho_k"])
    lever_v = geo["mid_top"] - 47.5 - (hs + 47.5)
    arm = 250.0
    f_v = nest_W / 8.0
    f_ax = nest_W * arm / lever_v / 4.0
    checks.append(check("NEST-SCREWS", "Nest unit to rails (shear and withdrawal)",
                        (f_v / ns) ** 2 + (f_ax / nw["FaxRd"]) ** 2, 1.0, "-",
                        "8 HBS 5 x 45 (ETA); unit %.0f kg, 4 hens, lid leaned on" % geo["nest_unit_mass"]))

    strength_pass = all(c["pass"] for c in checks)

    # ---- stability (EQU), characteristic wind actions, gamma 1.5 / 0.9
    cog_y = geo["cog"][1]
    a_up = roof_d * roof_b / 1e6
    y_roof0 = -geo["ov"]
    cases = []
    p_anchor_lever = W + 8.0                                   # windward plate to the leeward skid face

    def roof_uplift(theta, cp_i):
        """Return (V kN, y of the resultant mm) for the roof, characteristic."""
        if theta in ("0", "180"):
            e_ = min(L, 2 * h_wall)
            dF = e_ / 10.0
            cF, cG, cH = cpe(theta, "F"), cpe(theta, "G"), cpe(theta, "H")
            fz = (2 * (e_ / 4.0) * cF + (roof_b - e_ / 2.0) * cG) / roof_b
            parts = [(-fz + cp_i, dF), (-cH + cp_i, roof_d - dF)]
            V, My, y0 = 0.0, 0.0, 0.0
            for c_, w_ in parts:
                v = qp * c_ * w_ * roof_b / 1e6
                V += v
                My += v * (y0 + w_ / 2.0)
                y0 += w_
            V += qp * 0.8 * geo["ov"] * roof_b / 1e6
            My += qp * 0.8 * geo["ov"] * roof_b / 1e6 * geo["ov"] / 2.0
            yr = My / V
            yr = y_roof0 + yr if theta == "0" else W + geo["ov"] - yr
            return V, yr
        e_ = min(roof_d, 2 * h_wall)
        cm = (2 * (e_ / 4.0) * (e_ / 10.0) * (cpe("90", "Fup") + cpe("90", "Flow")) / 2.0
              + (roof_d - e_ / 2.0) * (e_ / 10.0) * cpe("90", "G")
              + roof_d * (e_ / 2.0 - e_ / 10.0) * cpe("90", "H")
              + roof_d * (roof_b - e_ / 2.0) * cpe("90", "I")) / (roof_d * roof_b)
        return qp * (-cm + cp_i) * a_up, y_roof0 + roof_d / 2.0

    hw = h_wall / 1000.0
    for name, theta in (("wind on the low side", "0"), ("wind on the high side", "180"), ("wind on an end", "90")):
        V, yv = roof_uplift(theta, CPI[0])
        z_h = (geo["le"] + geo["he"]) / 4.0
        if theta == "90":
            cD_, cE_ = wall_cpe(hw, L / 1000.0)
            H = qp * (cD_ - cE_) * 0.85 * geo["end_area"] / 1e6
            lev_g = lev_v = L / 2.0 + geo["nose"]         # tipping about the leeward end
            lev_a = L + 2 * geo["nose"]
        else:
            cD_, cE_ = wall_cpe(hw, W / 1000.0)
            H = qp * (cD_ - cE_) * 0.85 * L * (geo["le"] + geo["he"]) / 2.0 / 1e6
            if theta == "0":       # pivot: high-side skid outer face (y = W)
                lev_g, lev_v = W - cog_y, W - yv
            else:                  # pivot: low-side skid outer face (y = 0)
                lev_g, lev_v = cog_y, yv
            lev_a = p_anchor_lever
        M_dst = GAMMA_Q * (H * z_h + V * lev_v)
        M_stb = G_INF * Gk * lev_g
        T_tip = max(0.0, (M_dst - M_stb) / (2 * 0.707 * lev_a))
        T_lift = max(0.0, (GAMMA_Q * V - G_INF * Gk) / (4 * 0.707))
        T_slide = max(0.0, (GAMMA_Q * H - d["ground_friction"] * max(0.0, G_INF * Gk - GAMMA_Q * V)) / (4 * 0.5))
        T = max(T_tip, T_lift, T_slide)
        # unanchored: characteristic, factor 1.0, find the qp multiplier at failure
        m_tip = Gk * lev_g / (H * z_h + V * lev_v)
        m_lift = Gk / V
        m_slide = d["ground_friction"] * Gk / (H + d["ground_friction"] * V)
        m = min(m_tip, m_lift, m_slide)
        mode = {m_tip: "tipping", m_lift: "lifting", m_slide: "sliding"}[m]
        cases.append({"name": name, "V_kN": V, "H_kN": H, "T_kN": T, "mult": m, "mode": mode})
    gov = max(cases, key=lambda c: c["T_kN"])
    weakest = min(cases, key=lambda c: c["mult"])
    qp_crit = qp * weakest["mult"]
    v_gust = math.sqrt(2 * qp_crit * 1000 / RHO_AIR)
    stab = {"anchor_tension_kN": gov["T_kN"], "anchor_proof_kN": gov["T_kN"] * d["anchor_proof_factor"],
            "governing_case": gov["name"], "unanchored_gust_m_s": v_gust,
            "unanchored_mode": "%s, %s" % (weakest["mode"], weakest["name"]),
            "cases": [{k: c[k] for k in ("name", "V_kN", "H_kN", "T_kN")} for c in cases]}
    checks.append(check("STAB-ANCHOR", "Anchor tension against the anchor's design capacity", gov["T_kN"],
                        d["anchor_design_capacity_kN"], "kN", gov["name"]))
    checks.append(check("STAB-STRAP", "Anchor strap tension against its lashing capacity", gov["T_kN"],
                        d["strap_lashing_capacity_kN"], "kN", "LC of the ratchet strap"))
    tb90 = bolt_steel(geo["fixing"]["tow_bolt_d"], 8, 90, 45, C18["rho_k"])
    checks.append(check("STAB-PLATE-BOLTS", "Plate bolts under the anchor pull", gov["T_kN"] * 1000, 2 * tb90["FvRd"], "N",
                        "force at 45 deg to the grain"))
    w_up_sk = max(0.0, (GAMMA_Q * gov["V_kN"] * 0.6 - G_INF * Gk / 2.0)) / L          # kN/mm on the windward skid
    checks.append(check("SKID-UPLIFT", "Skid bending between the anchors, uplift", w_up_sk * 1000 * L ** 2 / 8 / W_sk,
                        fmd(C18, "short", 195), "N/mm2", "60 % of the roof uplift on the windward skid"))

    # ---- wind pressure coefficients used (EN 1991-1-4), for results.md
    cpe_rows = [("Roof, wind on the low side (theta 0)", "F, G, H",
                 (cpe("0", "F"), cpe("0", "G"), cpe("0", "H")), "Table 7.3a"),
                ("Roof, wind on the high side (theta 180)", "F, G, H",
                 (cpe("180", "F"), cpe("180", "G"), cpe("180", "H")), "Table 7.3a"),
                ("Roof, wind on an end (theta 90)", "Fup, Flow, G, H, I",
                 tuple(cpe("90", z) for z in ("Fup", "Flow", "G", "H", "I")), "Table 7.3b"),
                ("Walls, wind across (h/d %.2f)" % (hw / (W / 1000.0)), "D, E", (cD, cE), "Table 7.1"),
                ("Walls, wind along (h/d %.2f)" % (hw / (L / 1000.0)), "D, E", (cD2, cE2), "Table 7.1"),
                ("Inside", "cpi", CPI, "7.2.9(6)"),
                ("Eave overhang, underside", "windward", (0.8,), "about the windward wall, zone D")]
    loads["cpe"] = [{"surface": a, "zones": z, "values": [round(v, 2) for v in vals], "source": src}
                    for a, z, vals, src in cpe_rows]
    loads["pitch_deg"] = pitch

    # ---- welfare and layout rules
    area = geo["floor_area"] / 1e6
    fl = p["flock_hens"]

    def rule(name, src, req, prov, ok):
        rules.append({"rule": name, "source": src, "required": req, "provided": prov, "pass": bool(ok)})
    org = "Reg. (EU) 2020/464 Annex I Part IV point 3 (guidance)"
    dirx = "Directive 1999/74/EC Art. 4(1) (guidance below 350 hens)"
    rule("Stocking density inside", org, "<= %s hens/m2" % wf["max_hens_per_m2"], "%.2f hens/m2 (%.2f m2)" % (fl / area, area),
         fl / area <= wf["max_hens_per_m2"])
    perch_total = geo["n_p"] * geo["Wi"]
    rule("Perch length per hen", org, ">= %s mm" % wf["perch_mm_per_hen"], "%.0f mm" % (perch_total / fl),
         perch_total / fl >= wf["perch_mm_per_hen"])
    rule("Hens per nest", org, "<= %s" % wf["hens_per_nest"], "%.1f" % (fl / float(geo["n_nests"])),
         fl / float(geo["n_nests"]) <= wf["hens_per_nest"])
    clear = (geo["px"][1] - geo["px"][0] - 45) if len(geo["px"]) > 1 else 999
    rule("Clear space between perches", dirx, ">= %s mm" % wf["perch_clear_spacing"], "%.0f mm" % clear,
         clear >= wf["perch_clear_spacing"])
    wall_clear = geo["px"][0] - 45
    back_clear = geo["xf"][geo["k_led"] + 1] - (geo["px"][-1] + 45)
    rule("Perch to wall", dirx, ">= %s mm" % wf["perch_wall_clearance"], "%.0f mm front, %.0f mm to the next post" % (
        wall_clear, back_clear), min(wall_clear, back_clear) >= wf["perch_wall_clearance"])
    rule("Pop-hole size", "Directive 1999/74/EC Art. 4(1)(3)(b)(i) (guidance below 350 hens)",
         ">= %s x %s mm" % (wf["pophole_min_width"], wf["pophole_min_height"]),
         "%s x %s mm" % (wf["pophole_width"], wf["pophole_height"]),
         wf["pophole_width"] >= wf["pophole_min_width"] and wf["pophole_height"] >= wf["pophole_min_height"])
    need_ph = wf["pophole_m_per_100m2"] * area / 100.0 * 1000
    rule("Pop-hole length per floor area", "Reg. (EU) 2020/464 Art. 15(1)(d) (guidance)", ">= %.0f mm" % need_ph,
         "%s mm" % wf["pophole_width"], wf["pophole_width"] >= need_ph)
    vent = geo["vent_area"] / geo["floor_area"]
    rule("Permanent ventilation opening", "AC design rule (about 1/10 of the floor, practical guidance)",
         ">= %.0f%% of floor" % (100 * wf["vent_fraction_min"]), "%.0f%%" % (100 * vent), vent >= wf["vent_fraction_min"])
    rule("Perches above the nest entrances", "AC design rule (hens roost on the highest place)", ">= 80 mm",
         "%.0f mm" % (p["perch_height"] - p["nest_floor"] - 250), p["perch_height"] - p["nest_floor"] - 250 >= 80)
    rule("Outdoor area", org, ">= %s m2 per hen" % wf["outdoor_m2_per_hen"],
         "%d m2 paddock, operating guide" % (wf["outdoor_m2_per_hen"] * fl), True)

    # ---- predictions
    pred = {
        "perch_40kg_deflection_mm": 392.4 * span_p ** 3 / (48 * C24["E0mean"] * Ipch),
        "rafter_snow_deflection_mm": d_fin,
        "tow_force_kN": pull,
        "tow_force_per_plate_design_kN": per_plate,
    }
    screws = {"S5x45 ply to timber": {"FvRd": gs["FvRd"]},
              "HBS 5 x 45 nest unit to rails (long-term)": {"FvRd": ns, "lef": nw["lef"], "FaxRd": nw["FaxRd"]},
              "S6x100 45 to 55": {"FvRd": rp["FvRd"], "lef": lef_b, "FaxRd": wd_b["FaxRd"]},
              "S6x160 rail to skid": {"FvRd": br["FvRd"], "lef": 59, "FaxRd": wbr["FaxRd"]},
              "CS5x40 strap to timber": {"FvRd": cs_scr["FvRd"]},
              "M10 post bolt": {"FvRd": pb_cap["FvRd"]},
              "M12 plate bolt": {"FvRd": tb["FvRd"]}}
    all_pass = strength_pass and all(c["pass"] for c in checks) and all(r["pass"] for r in rules)
    return {"checks": checks, "rules": rules, "loads": loads, "predictions": pred, "stability": stab,
            "screws": screws, "assumptions": ASSUMPTIONS, "all_pass": all_pass, "strength_pass": strength_pass,
            "library": CALC_LIBRARY}


def _main():
    pack = os.path.abspath(os.path.join(HERE, "..", ".."))
    sys.path.insert(0, os.path.join(pack, "tools"))
    import build  # noqa: E402
    r = run(build.geometry(build.load_parameters(pack)))
    for c in r["checks"]:
        print("%-22s %6.2f  %s  %s" % (c["id"], c["utilisation"], "pass" if c["pass"] else "FAIL", c["notes"]))
    for x in r["rules"]:
        print("%-36s %s  %s" % (x["rule"], "pass" if x["pass"] else "FAIL", x["provided"]))


if __name__ == "__main__":
    _main()
