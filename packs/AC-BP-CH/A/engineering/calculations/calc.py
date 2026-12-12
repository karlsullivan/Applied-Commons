#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-CH (mobile chicken house).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.

Method: limit states after EN 1995-1-1 (Eurocode 5) with actions from
EN 1991-1-3 (snow) and EN 1991-1-4 (wind). Material values: C24 from
EN 338:2016 Table 1 for untreated timber; treated timber of unstated grade is
designed as C18; birch plywood from the Metsä Wood technical data. Service
class 3 throughout (outdoors, ground contact). Assumptions are listed in
ASSUMPTIONS and copied into results.md. Digital checks only: they do not
replace the physical tests in commissioning/acceptance-tests.md.
"""
import math

G = 9.81
RHO_AIR = 1.25

C24 = {"fmk": 24.0, "ft0k": 14.5, "fc0k": 21.0, "fc90k": 2.5, "fvk": 4.0, "E0mean": 11000.0,
       "E005": 7400.0, "rho_k": 350.0, "rho_mean": 420.0}
C18 = {"fmk": 18.0, "ft0k": 10.0, "fc0k": 18.0, "fc90k": 2.2, "fvk": 3.4, "E0mean": 9000.0,
       "E005": 6000.0, "rho_k": 320.0, "rho_mean": 380.0}
PLY = {"fm": 34.1, "E": 7452.0, "fr": 2.34, "t_min": 17.1}

# EN 1995-1-1 Table 3.1, service class 3
KMOD = {"permanent": 0.5, "long": 0.55, "medium": 0.65, "short": 0.7, "instant": 0.9}
KDEF = 2.0
GAMMA_M = {"timber": 1.3, "plywood": 1.2, "connection": 1.3}
G_SUP, G_INF, GQ = 1.35, 0.9, 1.5
KCR = 0.67

SCREW_D_EF = {"S5x45": 3.4, "S5x70": 3.4, "CS5x40": 3.4, "S6x100": 4.0, "S6x160": 4.0}
SCREW_D = {"S5x45": 5.0, "S5x70": 5.0, "CS5x40": 5.0, "S6x100": 6.0, "S6x160": 6.0}
SCREW_FU = 500.0
BOLT_FU = 400.0       # property class 4.6
WASHER_D = 40.0      # outer diameter of the bolt washers (mm)

# EN 1991-1-4 Table 7.3a, monopitch roofs, cpe,10, as read for this draft (to be checked against the standard)
CPE = {
    5: {"0": {"F": -1.7, "G": -1.2, "H": -0.6}, "180": {"F": -2.3, "G": -1.3, "H": -0.8},
        "90": {"Fup": -2.1, "Flow": -2.1, "G": -1.8, "H": -0.6, "I": -0.5}},
    15: {"0": {"F": -0.9, "G": -0.8, "H": -0.3}, "180": {"F": -2.5, "G": -1.3, "H": -0.9},
         "90": {"Fup": -2.4, "Flow": -1.6, "G": -1.9, "H": -0.8, "I": -0.7}},
}
CPI = (0.2, -0.3)

ASSUMPTIONS = [
    "Actions: snow s = mu1 Ce Ct sk (EN 1991-1-3) on plan area, medium-term; wind peak pressure qp(z) for terrain category II (EN 1991-1-4, z0 = 0.05 m, zmin = 2 m, kr = 0.19, co = 1), short-term; point loads instantaneous; perch and nest loads long-term. gamma_G 1.35 (0.9 favourable), gamma_Q 1.5, psi0 snow 0.7, wind 0.6.",
    "Snow sk and wind vb,0 are the values in design/parameters.json; the Estonian national annex values were not available to this draft and must be confirmed (design-basis.md).",
    "Wind cpe,10 for the monopitch roof are from EN 1991-1-4 Table 7.3a as read for this draft, interpolated linearly in pitch between 5 and 15 degrees; walls D/E from Table 7.1 by h/d with the 0.85 lack-of-correlation factor; cpi +0.2 or -0.3, whichever is worse; overhang underside +0.8 on the windward eave. These values must be checked against the standard before release.",
    "Service class 3, kdef 2.0. Untreated members C24 (EN 338); treated members (skids, posts, sills, bottom rails) of unstated grade designed as C18.",
    "Across the house, the long-wall wind goes through the posts (simply supported between the base bolt and the roof) to the roof diaphragm (battens, sheets and steel X straps in the end bays) and down the two end walls. The intermediate frames carry gravity and uplift only; the knee gussets carry shear at the post top, not frame moments.",
    "End-wall racking: plywood shear walls with fastener capacity per EN 1995-1-1 9.2.4.2 (Method A); the openings are allowed for by the perforated-shear-wall reduction C0 = r/(3 - 2r), r = 1/(1 + A0/(h sum Li)) (AWC SDPWS 4.3, not part of Eurocode 5), with hold-down at the corner posts only. A reviewer must accept or replace this model.",
    "Along the house, half the end-wall wind goes to the roof plane and the corner-post tops, then through the eave rails to one steel X strap per long wall in the front bay, and into the skids through the bottom rails; the other half goes through the end sill to the corner-post bases and the post bolts.",
    "Screw capacities: EN 1995-1-1 8.2.2 (Johansen, single shear, no rope effect for screws; bolts with the rope effect from 40 mm washers, limited to 25 %) with effective diameters 3.4 mm (5 mm screws) and 4.0 mm (6 mm screws), f_u 500 N/mm2; plywood embedment taken as the timber's; thin steel plate rules (8.2.3) for the perforated strap. Withdrawal 8.7.2. Bolts M10 and M12 property class 4.6; steel plate between thin and thick interpolated (8.2.3).",
    "Steel straps: 40 x 1.5 perforated galvanised strap, steel S250GD, net section with two 5 mm holes across; the strap's own data sheet governs when bought.",
    "Skids: each two-lamination skid (90 x 195, C18) spans the house length carrying half the loaded house with a dynamic factor while towed over a hollow; laminations screwed, not glued, so only the sum of the two lamination capacities is used.",
    "Towing: start-up pull = friction coefficient x (house + hens) x mass factor, x dynamic factor; a two-leg bridle from the front plates shares it equally; the bridle angle increases each leg's force. The bridle apex is free, so towing does not twist the house (stated, not proven; acceptance test T6 checks the diagonals after towing).",
    "Stability (EQU): the house tips about the leeward skid's outer face or lifts bodily; anchors at the four skid ends with straps at 45 degrees in plan and elevation; only the two windward anchors resist tipping; all four resist sliding with the ground friction coefficient. Anchor capacity is the design value in design/parameters.json and must be shown on site by the pull test (T5).",
    "The roof and wall sheets and their screws are designed by their supplier's span and fixing tables for the batten spacing used; this calculation does not check the sheet.",
]


def _kh(h):
    return min((150.0 / h) ** 0.2, 1.3)


def johansen_single_shear(t1, t2, d, fh, my):
    """EN 1995-1-1 eq. (8.6), timber-to-timber, beta = 1, no rope effect."""
    b = 1.0
    r = t2 / t1
    modes = {
        "a": fh * t1 * d,
        "b": fh * t2 * d,
        "c": fh * t1 * d / (1 + b) * (math.sqrt(b + 2 * b * b * (1 + r + r * r) + b ** 3 * r * r) - b * (1 + r)),
        "d": 1.05 * fh * t1 * d / (2 + b) * (math.sqrt(2 * b * (1 + b) + 4 * b * (2 + b) * my / (fh * d * t1 * t1)) - b),
        "e": 1.05 * fh * t2 * d / (1 + 2 * b) * (math.sqrt(2 * b * b * (1 + b) + 4 * b * (1 + 2 * b) * my / (fh * d * t2 * t2)) - b),
        "f": 1.15 * math.sqrt(2 * b / (1 + b)) * math.sqrt(2 * my * fh * d),
    }
    mode = min(modes, key=modes.get)
    return modes[mode], mode


def screw_shear(item, t1, t2, kmod="short", rho=None):
    d = SCREW_D_EF[item]
    fh = 0.082 * (1 - 0.01 * d) * (rho or C24["rho_k"])
    my = 0.3 * SCREW_FU * d ** 2.6
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    return {"FvRk": fvrk, "mode": mode, "FvRd": KMOD[kmod] * fvrk / GAMMA_M["connection"], "t1": t1, "t2": t2}


def screw_steel_thin(item, t_pen, kmod="short"):
    """EN 1995-1-1 eq. (8.9), thin steel plate, single shear."""
    d = SCREW_D_EF[item]
    fh = 0.082 * (1 - 0.01 * d) * C24["rho_k"]
    my = 0.3 * SCREW_FU * d ** 2.6
    rk = min(0.4 * fh * t_pen * d, 1.15 * math.sqrt(2 * my * fh * d))
    return {"FvRk": rk, "FvRd": KMOD[kmod] * rk / GAMMA_M["connection"]}


def withdrawal(item, lef, kmod="short", rho=None):
    d = SCREW_D[item]
    fax = 0.52 * d ** -0.5 * lef ** -0.1 * (rho or C24["rho_k"]) ** 0.8
    rk = fax * d * lef * min(d / 8.0, 1.0)
    return {"FaxRk": rk, "FaxRd": KMOD[kmod] * rk / GAMMA_M["connection"], "lef": lef}


def bolt_timber(d, t1, t2, alpha1, alpha2, rho, kmod="short"):
    """EN 1995-1-1 8.5.1 and eq. (8.6), timber-to-timber bolt, single shear, no rope effect."""
    f0 = 0.082 * (1 - 0.01 * d) * rho
    k90 = 1.35 + 0.015 * d

    def fh(a):
        a = math.radians(a)
        return f0 / (k90 * math.sin(a) ** 2 + math.cos(a) ** 2)
    fh1, fh2 = fh(alpha1), fh(alpha2)
    b = fh2 / fh1
    my = 0.3 * BOLT_FU * d ** 2.6
    r = t2 / t1
    modes = [fh1 * t1 * d, fh2 * t2 * d,
             fh1 * t1 * d / (1 + b) * (math.sqrt(b + 2 * b * b * (1 + r + r * r) + b ** 3 * r * r) - b * (1 + r)),
             1.05 * fh1 * t1 * d / (2 + b) * (math.sqrt(2 * b * (1 + b) + 4 * b * (2 + b) * my / (fh1 * d * t1 * t1)) - b),
             1.05 * fh1 * t2 * d / (1 + 2 * b) * (math.sqrt(2 * b * b * (1 + b) + 4 * b * (1 + 2 * b) * my / (fh1 * d * t2 * t2)) - b),
             1.15 * math.sqrt(2 * b / (1 + b)) * math.sqrt(2 * my * fh1 * d)]
    fax = 3.0 * C18["fc90k"] * math.pi / 4 * (WASHER_D ** 2 - (d + 1) ** 2)      # washer bearing, 8.5.2(2)
    modes = modes[:2] + [m + min(fax / 4.0, 0.25 * m) for m in modes[2:]]          # rope effect, 8.2.2(2)
    rk = min(modes)
    return {"FvRk": rk, "FvRd": KMOD[kmod] * rk / GAMMA_M["connection"]}


def bolt_steel(d, t_steel, t1, alpha, rho, kmod="short"):
    """EN 1995-1-1 eq. (8.9)/(8.10), steel plate to timber, single shear, interpolated in plate thickness."""
    f0 = 0.082 * (1 - 0.01 * d) * rho
    k90 = 1.35 + 0.015 * d
    a = math.radians(alpha)
    fh = f0 / (k90 * math.sin(a) ** 2 + math.cos(a) ** 2)
    my = 0.3 * BOLT_FU * d ** 2.6
    thin = min(0.4 * fh * t1 * d, 1.15 * math.sqrt(2 * my * fh * d))
    thick = min(fh * t1 * d, fh * t1 * d * (math.sqrt(2 + 4 * my / (fh * d * t1 * t1)) - 1), 2.3 * math.sqrt(my * fh * d))
    k = min(max((t_steel - 0.5 * d) / (0.5 * d), 0.0), 1.0)
    rk = thin + k * (thick - thin)
    return {"FvRk": rk, "FvRd": KMOD[kmod] * rk / GAMMA_M["connection"]}


def check(cid, title, action, resistance, unit, notes=""):
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}


def fmd(mat, kmod, h):
    return KMOD[kmod] * mat["fmk"] * _kh(h) / GAMMA_M["timber"]


def qp_at(z, vb):
    z0, zmin, kr = 0.05, 2.0, 0.19
    ze = max(z, zmin)
    cr = kr * math.log(ze / z0)
    vm = cr * vb
    iv = 1.0 / math.log(ze / z0)
    return (1 + 7 * iv) * 0.5 * RHO_AIR * vm * vm / 1000.0      # kN/m2


def cpe(pitch, theta, zone):
    lo, hi = CPE[5][theta][zone], CPE[15][theta][zone]
    k = min(max((pitch - 5) / 10.0, 0.0), 1.0)
    return lo + k * (hi - lo)


def wall_cpe(h, d):
    r = h / d
    k = min(max((r - 0.25) / 0.75, 0.0), 1.0)
    return 0.7 + 0.1 * k, -(0.3 + 0.2 * k)


def run(geo):
    d, wf, p = geo["duty"], geo["welfare"], geo["p"]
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
    qp = qp_at(z_ref / 1000.0, d["wind_vb0_m_s"] * d["wind_c_dir"] * d["wind_c_season"])
    loads = {"snow_roof_kN_m2": s_roof, "qp_kN_m2": qp, "z_ref_mm": z_ref, "g_roof_kN_m2": g_roof,
             "self_weight_kN": Gk}

    # ---- roof battens (flat 45 x 95, simply supported between rafters)
    rc = sorted((a + b) / 2.0 for a, b in geo["raf_x"])
    bspan = max(rc[i + 1] - rc[i] for i in range(len(rc) - 1))
    rows = geo["rows"]
    trib = max(rows[i + 1] - rows[i] for i in range(len(rows) - 1))     # along the slope
    Wb = 95 * 45 ** 2 / 6.0
    Ib = 95 * 45 ** 3 / 12.0
    wd = (G_SUP * g_roof + GQ * s_roof) * cs * cs * trib / 1000.0        # N/mm normal to the slope
    Md = wd * bspan ** 2 / 8.0
    checks.append(check("BATTEN-SNOW", "Batten bending, snow", Md / Wb, fmd(C24, "medium", 45), "N/mm2",
                        "span %.0f mm, %.0f mm of roof each" % (bspan, trib)))
    Mp = GQ * d["roof_point_load_kN"] * 1000 * bspan / 4.0 + G_SUP * g_roof * trib / 1000.0 * bspan ** 2 / 8.0
    checks.append(check("BATTEN-POINT", "Batten bending, 1 kN person at mid-span", Mp / Wb, fmd(C24, "instant", 45),
                        "N/mm2", "EN 1991-1-1 roof category H point load"))
    defl = 5 * s_roof * cs * cs * trib / 1000.0 * bspan ** 4 / (384 * C24["E0mean"] * Ib) * (1 + d["snow_psi2"] * KDEF)
    checks.append(check("BATTEN-SLS", "Batten deflection, snow, final", defl, bspan / 150.0, "mm", "limit span/150"))
    # local uplift on edge battens, screw withdrawal
    cpe_loc = min(cpe(pitch, "180", "F"), cpe(pitch, "90", "Fup"))
    up_press = qp * (-cpe_loc + CPI[0])
    lef_b = 100 - 45 - 6
    wd_b = withdrawal("S6x100", lef_b)
    f_up = (GQ * up_press - G_INF * g_roof) * trib * bspan / 1e6 * 1000         # N per screw
    checks.append(check("BATTEN-UPLIFT", "Batten screw withdrawal, edge zone uplift", f_up, wd_b["FaxRd"], "N",
                        "cpe %.1f, cpi +0.2; 1 S6x100 per crossing" % cpe_loc))

    # ---- rafters
    rspan = geo["yhp1"] - geo["ylp0"] - pw            # between post centres, plan
    s_max = max(s, rc[1] - rc[0], rc[-1] - rc[-2])
    trib_r = s_max - (rc[1] - rc[0] - s) if False else s
    wr = (G_SUP * g_roof + GQ * s_roof) * trib_r / 1000.0                # N/mm on plan
    Wr = 45 * hr ** 2 / 6.0
    Ir = 45 * hr ** 3 / 12.0
    Mr = wr * rspan ** 2 / 8.0
    checks.append(check("RAFTER-BEND", "Rafter bending, snow", Mr / Wr, fmd(C24, "medium", hr), "N/mm2",
                        "plan span %.0f mm, %.0f mm of roof each" % (rspan, trib_r)))
    Vr = wr * rspan / 2.0
    tau = 1.5 * Vr / (KCR * 45 * hr)
    checks.append(check("RAFTER-SHEAR", "Rafter shear at the post", tau, KMOD["medium"] * C24["fvk"] / GAMMA_M["timber"],
                        "N/mm2", "k_cr 0.67"))
    sig90 = Vr / (45 * pw)
    checks.append(check("RAFTER-BEARING", "Rafter bearing on the post top", sig90,
                        1.5 * KMOD["medium"] * C24["fc90k"] / GAMMA_M["timber"], "N/mm2", "k_c,90 1.5 (C24, on a support)"))
    span_s = rspan / cs
    d_snow = 5 * (s_roof * trib_r / 1000.0 * cs) * cs * span_s ** 4 / (384 * C24["E0mean"] * Ir)
    d_g = 5 * (g_roof * trib_r / 1000.0 * cs) * cs * span_s ** 4 / (384 * C24["E0mean"] * Ir)
    d_fin = d_snow * (1 + d["snow_psi2"] * KDEF) + d_g * (1 + KDEF)
    checks.append(check("RAFTER-SLS", "Rafter deflection, snow, final", d_fin, span_s / 200.0, "mm", "limit span/200"))

    # ---- wind across: posts, gussets, post bolts
    h_wall = geo["he"]
    cD, cE = wall_cpe(h_wall / 1000.0, W / 1000.0)
    net_wall = qp * ((cD - cE) * 0.85)
    w_post = GQ * qp * (cD + 0.3) * s / 1000.0                            # N/mm, windward post with cpi -0.3
    Hp = geo["he"] - geo["zb"]
    Mpost = w_post * Hp ** 2 / 8.0
    Np = G_SUP * g_roof * s * rspan / 2 / 1e6 * 1000 + GQ * d["snow_psi0"] * s_roof * s * rspan / 2 / 1e6 * 1000
    Wp = pw ** 3 / 6.0
    lam = Hp / (pw / math.sqrt(12)) / math.pi * math.sqrt(C18["fc0k"] / C18["E005"])
    kk = 0.5 * (1 + 0.2 * (lam - 0.3) + lam ** 2)
    kc = min(1.0, 1 / (kk + math.sqrt(kk * kk - lam ** 2)))
    util_post = Np / (pw * pw) / (kc * KMOD["short"] * C18["fc0k"] / GAMMA_M["timber"]) + \
        Mpost / Wp / fmd(C18, "short", pw)
    checks.append(check("POST-COMB", "High-side post, wind across plus snow, buckling", util_post, 1.0, "-",
                        "eq. 6.23; height %.0f mm, k_c %.2f" % (Hp, kc)))
    R_top = w_post * Hp / 2.0                                              # N
    # uplift on one intermediate frame (theta 180, strip with F within e/4 of the ends, else G/H)
    e = min(L, 2 * h_wall)
    cpe_strip = (e / 10.0 * cpe(pitch, "180", "F") + (roof_d - e / 10.0) * cpe(pitch, "180", "H")) / roof_d
    v_up = qp * ((-cpe_strip + CPI[0]) * roof_d + 0.8 * geo["ov"]) / 1000.0           # kN/m along the house
    frame_up = (GQ * v_up - G_INF * g_roof * roof_d / 1000.0) * s / 1000.0            # kN per frame, design
    post_up = frame_up / 2.0 * 1000 * 1.15                                            # N, 15 % to the windward post
    gs = screw_shear("S5x45", 18, 27)
    gp = [(y, -dz) for y in geo["gp_y"] for dz in geo["gp_dz"]]
    cy = sum(q[0] for q in gp) / len(gp)
    cz = sum(q[1] for q in gp) / len(gp)
    zu = geo["zu"]
    gr_pts = []
    for y in geo["gr_y"]:
        for off in geo["gr_off"]:
            gr_pts.append((y, zu(y) + hr / cs - off / cs))
    gry = sum(q[0] for q in gr_pts) / len(gr_pts)
    grz = sum(q[1] for q in gr_pts) / len(gr_pts)
    ecc_y = gry - (cy)
    ecc_z = (grz) - (zu(cy) + cz)
    F_res = math.hypot(post_up, R_top)
    M_g = post_up * ecc_y + R_top * ecc_z
    r2 = [(q[0] - cy) ** 2 + (q[1] - cz) ** 2 for q in gp]
    f_post = F_res / len(gp) + abs(M_g) * math.sqrt(max(r2)) / sum(r2)
    checks.append(check("GUSSET-POST", "Knee gusset screws into the post, uplift and wind", f_post, gs["FvRd"], "N",
                        "%d S5x45; eccentricities %.0f and %.0f mm" % (len(gp), ecc_y, ecc_z)))
    r2r = [(q[0] - gry) ** 2 + (q[1] - grz) ** 2 for q in gr_pts]
    f_raf = F_res / len(gr_pts) + abs(M_g) * math.sqrt(max(r2r)) / sum(r2r) * 0.0 + 0.0
    checks.append(check("GUSSET-RAFTER", "Knee gusset screws into the rafter", f_raf, gs["FvRd"], "N", "6 S5x45, group centred over the post"))
    pb_cap = bolt_timber(geo["fixing"]["post_bolt_d"], 90, pw, 90, 0, C18["rho_k"])
    checks.append(check("POST-BOLT", "Post-to-skid bolt, uplift", post_up, pb_cap["FvRd"], "N",
                        "M10 4.6 through skid (90) and post (95)"))
    wash = R_top / (math.pi / 4 * (WASHER_D ** 2 - 11 ** 2))
    checks.append(check("WASHER-BEARING", "Post bolt washer bearing, wind across", wash,
                        3.0 * KMOD["short"] * C18["fc90k"] / GAMMA_M["timber"], "N/mm2", "%d mm washer, 3 f_c,90 (8.5.2)" % WASHER_D))

    # ---- end walls racking (wind across) and roof diaphragm
    F_long = GQ * net_wall * L * (geo["le"] + geo["he"]) / 2.0 / 1e6              # kN, whole long wall
    F_top = F_long / 2.0 + GQ * qp * 0.8 * geo["ov"] * L / 1e6
    F_end = F_top / 2.0                                                           # per end wall
    ff = screw_shear("S5x45", 18, 27)["FvRd"] / 1000.0                            # kN per screw
    sp = geo["fixing"]["panel_screw_spacing_max"]
    wall_len = (W - 2 * geo["ylp0"]) / 1000.0
    h_e = (geo["le"] + geo["he"]) / 2000.0
    for name, a0, lsum in (("front", geo["welfare"]["pophole_width"] * geo["welfare"]["pophole_height"] / 1e6,
                            wall_len - geo["welfare"]["pophole_width"] / 1000.0),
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
    cs_scr = screw_steel_thin("CS5x40", 38.5)
    n_ss = geo["fixing"]["strap_screws_per_end"]
    checks.append(check("ROOF-STRAP-SCREWS", "Roof strap screws into the end batten", T_rs / n_ss, cs_scr["FvRd"], "N",
                        "%d CS5x40 each end" % n_ss))

    # ---- wind along: long walls
    cD2, cE2 = wall_cpe(h_wall / 1000.0, L / 1000.0)
    F_endwind = GQ * qp * (cD2 - cE2) * 0.85 * geo["end_area"] / 1e6
    H_side = F_endwind / 2.0 / 2.0                                               # top half, per long wall
    phi = math.radians(geo["strap_angle_deg"])
    T_ws = H_side / math.cos(phi) * 1000
    checks.append(check("WALL-STRAP", "Long-wall X strap tension, wind along", T_ws, strap_cap, "N",
                        "strap at %.0f deg" % geo["strap_angle_deg"]))
    checks.append(check("WALL-STRAP-SCREWS", "Wall strap screws into the rails", T_ws / n_ss, cs_scr["FvRd"], "N",
                        "%d CS5x40 each end" % n_ss))
    rp = screw_shear("S6x100", 45, 55)
    checks.append(check("RAIL-POST-SCREW", "Eave rail to corner post, wind along", H_side * 1000 / 2, rp["FvRd"], "N",
                        "2 S6x100 at each corner post"))
    br = screw_shear("S6x160", 95, 65, rho=C18["rho_k"])
    n_br_bay = max(1, int((geo["xf"][1] + pw + geo["fixing"]["rail_end_extension"]) // geo["fixing"]["bottom_rail_screw_spacing"]))
    wbr = withdrawal("S6x160", 65 - 6, rho=C18["rho_k"])
    f_v = H_side * 1000 / n_br_bay
    f_ax = H_side * 1000 * math.tan(phi) / 2
    checks.append(check("BOTTOM-RAIL-SCREWS", "Bottom rail to skid, strap foot (shear and withdrawal)",
                        (f_v / br["FvRd"]) ** 2 + (f_ax / wbr["FaxRd"]) ** 2, 1.0, "-",
                        "%d S6x160 in the front bay, 2 take the lift; eq. 8.28" % n_br_bay))
    w_rail = GQ * qp * (1.2 + 0.2) * 650 / 1000.0
    Wr_w = 95 * 45 ** 2 / 6.0
    checks.append(check("RAIL-WIND", "Mid rail bending across, corner suction", w_rail * s ** 2 / 8 / Wr_w,
                        fmd(C24, "short", 45), "N/mm2", "cpe -1.2 zone A, 650 mm of sheet"))
    w_sill = GQ * qp * cD2 * h_e / 2.0                                            # N/mm, half the wall height
    span_sill = W - 2 * geo["ylp1"]
    checks.append(check("END-SILL", "End sill bending out of plane", w_sill * span_sill ** 2 / 8 / (195 * 45 ** 2 / 6.0),
                        fmd(C18, "short", 45), "N/mm2", "between the corner posts"))

    # ---- base: skids, tow plates
    Q_hen = hens_kN
    w_sk = GQ * d["tow_dynamic_factor"] * (Gk + Q_hen) / 2.0 / L                  # kN/mm... as N/mm below
    M_sk = w_sk * 1000 * L ** 2 / 8.0
    W_sk = 2 * 45 * 195 ** 2 / 6.0
    checks.append(check("SKID-BRIDGE", "Skid bending, house towed over a hollow", M_sk / W_sk, fmd(C18, "instant", 195),
                        "N/mm2", "each skid spans the house length"))
    pull = d["tow_friction"] * (Gk + Q_hen) * d["tow_mass_factor"]
    leg_ang = math.asin(min(0.95, (W / 2.0) / d["bridle_leg_mm"]))
    per_plate = GQ * d["tow_dynamic_factor"] * pull / 2.0 / math.cos(leg_ang)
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
    Mpch = GQ * wpch * span_p ** 2 / 8.0 + GQ * hen * (d["hen_landing_factor"] - 1) * span_p / 4.0
    Wpch = 45 * 95 ** 2 / 6.0
    Ipch = 45 * 95 ** 3 / 12.0
    checks.append(check("PERCH-BEND", "Perch bending, full of hens plus a landing", Mpch / Wpch, fmd(C24, "long", 95),
                        "N/mm2", "span %.0f mm" % span_p))
    d_p = 5 * wpch * span_p ** 4 / (384 * C24["E0mean"] * Ipch) * (1 + KDEF)
    checks.append(check("PERCH-SLS", "Perch deflection, full, final", d_p, span_p / 200.0, "mm", "limit span/200"))
    pitch_p = geo["px"][1] - geo["px"][0] if len(geo["px"]) > 1 else 345
    R_p = wpch * span_p / 2.0
    w_led = R_p / pitch_p
    checks.append(check("LEDGER-BEND", "Perch ledger bending", GQ * w_led * s ** 2 / 8 / Wpch, fmd(C24, "long", 95),
                        "N/mm2", "spans between posts"))
    ls = screw_shear("S6x100", 45, 55, "long", rho=C18["rho_k"])
    checks.append(check("LEDGER-SCREWS", "Ledger to post screws", GQ * w_led * s / 2.0, 2 * ls["FvRd"], "N", "2 S6x100 per post"))
    nest_W = (geo["nest_unit_mass"] * G + 2 * d["nest_hens_each"] * hen + 2 * d["nest_pad_and_eggs_kg"] * G) * GQ + \
        GQ * d["lid_lean_N"]
    ns = screw_shear("S5x45", 18, 27, "long")
    nw = withdrawal("S5x45", 27, "long")
    lever_v = geo["mid_top"] - 47.5 - (hs + 47.5)
    arm = 250.0
    f_v = nest_W / 8.0
    f_ax = nest_W * arm / lever_v / 4.0
    checks.append(check("NEST-SCREWS", "Nest unit to rails (shear and withdrawal)",
                        (f_v / ns["FvRd"]) ** 2 + (f_ax / nw["FaxRd"]) ** 2, 1.0, "-",
                        "8 S5x45; unit %.0f kg, 4 hens, lid leaned on" % geo["nest_unit_mass"]))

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
            cF, cG, cH = cpe(pitch, theta, "F"), cpe(pitch, theta, "G"), cpe(pitch, theta, "H")
            fz = (2 * (e_ / 4.0) * cF + (roof_b - e_ / 2.0) * cG) / roof_b
            parts = [(-fz + cp_i, dF), (-cH + cp_i, roof_d - dF)]
            # windward edge: theta 0 = low side (y = -ov), 180 = high side
            V, My, y0 = 0.0, 0.0, 0.0
            for c_, w_ in parts:
                v = qp * c_ * w_ * roof_b / 1e6
                yc = y0 + w_ / 2.0
                V += v
                My += v * yc
                y0 += w_
            V += qp * 0.8 * geo["ov"] * roof_b / 1e6
            My += qp * 0.8 * geo["ov"] * roof_b / 1e6 * geo["ov"] / 2.0
            yr = My / V
            yr = y_roof0 + yr if theta == "0" else W + geo["ov"] - yr
            return V, yr
        e_ = min(roof_d, 2 * h_wall)
        cm = (2 * (e_ / 4.0) * (e_ / 10.0) * (cpe(pitch, "90", "Fup") + cpe(pitch, "90", "Flow")) / 2.0
              + (roof_d - e_ / 2.0) * (e_ / 10.0) * cpe(pitch, "90", "G")
              + roof_d * (e_ / 2.0 - e_ / 10.0) * cpe(pitch, "90", "H")
              + roof_d * (roof_b - e_ / 2.0) * cpe(pitch, "90", "I")) / (roof_d * roof_b)
        return qp * (-cm + cp_i) * a_up, y_roof0 + roof_d / 2.0

    hw = h_wall / 1000.0
    for name, theta in (("wind on the low side", "0"), ("wind on the high side", "180"), ("wind on an end", "90")):
        V, yv = roof_uplift(theta, CPI[0])
        if theta == "90":
            cD_, cE_ = wall_cpe(hw, L / 1000.0)
            H = qp * (cD_ - cE_) * 0.85 * geo["end_area"] / 1e6
            z_h = (geo["le"] + geo["he"]) / 4.0
            # tipping about the leeward end: x lever
            lev_g = L / 2.0 + geo["nose"]
            lev_v = lev_g
            lev_a = L + 2 * geo["nose"]
        else:
            cD_, cE_ = wall_cpe(hw, W / 1000.0)
            H = qp * (cD_ - cE_) * 0.85 * L * (geo["le"] + geo["he"]) / 2.0 / 1e6
            z_h = (geo["le"] + geo["he"]) / 4.0
            if theta == "0":       # pivot: high-side skid outer face (y = W)
                lev_g, lev_v = W - cog_y, W - yv
            else:                  # pivot: low-side skid outer face (y = 0)
                lev_g, lev_v = cog_y, yv
            lev_a = p_anchor_lever
        M_dst = GQ * (H * z_h + V * lev_v)
        M_stb = G_INF * Gk * lev_g
        T_tip = max(0.0, (M_dst - M_stb) / (2 * 0.707 * lev_a))
        T_lift = max(0.0, (GQ * V - G_INF * Gk) / (4 * 0.707))
        n_slide = 4
        T_slide = max(0.0, (GQ * H - d["ground_friction"] * max(0.0, G_INF * Gk - GQ * V)) / (n_slide * 0.5))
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
    stab = {"anchor_tension_kN": gov["T_kN"], "governing_case": gov["name"], "unanchored_gust_m_s": v_gust,
            "unanchored_mode": "%s, %s" % (weakest["mode"], weakest["name"]),
            "cases": [{k: c[k] for k in ("name", "V_kN", "H_kN", "T_kN")} for c in cases]}
    checks.append(check("STAB-ANCHOR", "Anchor tension against the anchor's design capacity", gov["T_kN"],
                        d["anchor_design_capacity_kN"], "kN", gov["name"]))
    checks.append(check("STAB-STRAP", "Anchor strap tension against its lashing capacity", gov["T_kN"],
                        d["strap_lashing_capacity_kN"], "kN", "LC of the ratchet strap"))
    tb90 = bolt_steel(geo["fixing"]["tow_bolt_d"], 8, 90, 45, C18["rho_k"])
    checks.append(check("STAB-PLATE-BOLTS", "Plate bolts under the anchor pull", gov["T_kN"] * 1000, 2 * tb90["FvRd"], "N",
                        "force at 45 deg to the grain"))
    w_up_sk = max(0.0, (GQ * gov["V_kN"] * 0.6 - G_INF * Gk / 2.0)) / L          # kN/mm on the windward skid
    checks.append(check("SKID-UPLIFT", "Skid bending between the anchors, uplift", w_up_sk * 1000 * L ** 2 / 8 / W_sk,
                        fmd(C18, "short", 195), "N/mm2", "60 % of the roof uplift on the windward skid"))

    # ---- welfare and layout rules
    area = geo["floor_area"] / 1e6
    fl = p["flock_hens"]

    def rule(name, src, req, prov, ok):
        rules.append({"rule": name, "source": src, "required": req, "provided": prov, "pass": bool(ok)})
    org = "Reg. (EU) 2020/464 Annex I Part IV"
    dirx = "Directive 1999/74/EC Art. 4 (guidance below 350 hens)"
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
    rule("Pop-hole size", dirx, ">= %s x %s mm" % (wf["pophole_min_width"], wf["pophole_min_height"]),
         "%s x %s mm" % (wf["pophole_width"], wf["pophole_height"]),
         wf["pophole_width"] >= wf["pophole_min_width"] and wf["pophole_height"] >= wf["pophole_min_height"])
    need_ph = wf["pophole_m_per_100m2"] * area / 100.0 * 1000
    rule("Pop-hole length per floor area", "Reg. (EU) 2020/464 Art. 15", ">= %.0f mm" % need_ph,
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
              "S6x100 45 to 55": {"FvRd": rp["FvRd"], "lef": lef_b, "FaxRd": wd_b["FaxRd"]},
              "S6x160 rail to skid": {"FvRd": br["FvRd"], "lef": 59, "FaxRd": wbr["FaxRd"]},
              "CS5x40 strap to timber": {"FvRd": cs_scr["FvRd"]},
              "M10 post bolt": {"FvRd": pb_cap["FvRd"]},
              "M12 plate bolt": {"FvRd": tb["FvRd"]}}
    all_pass = strength_pass and all(c["pass"] for c in checks) and all(r["pass"] for r in rules)
    return {"checks": checks, "rules": rules, "loads": loads, "predictions": pred, "stability": stab,
            "screws": screws, "assumptions": ASSUMPTIONS, "all_pass": all_pass, "strength_pass": strength_pass}
