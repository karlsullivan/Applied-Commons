#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-DR (one drying rack).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.

Method: limit states after EN 1990 and EN 1995-1-1 (Eurocode 5), service
class 3 (outdoors), simplified for a stack of boards on a timber foundation.
Snow after EN 1991-1-3 and wind after EN 1991-1-4 with the characteristic
values in design/parameters.json (above the Estonian national annex values
for any site in Estonia; see design-basis.md). Material values: C18 from EN 338:2016 Table 1 for the
45 x 95 parts and the treated 95 x 95 beams (C24 for the sensitivity run).
Assumptions are listed in ASSUMPTIONS and copied into results.md. These are
digital checks only: they do not replace the physical tests in
commissioning/acceptance-tests.md.
"""
import math

G = 9.81

# EN 338:2016 Table 1 (N/mm2, kg/m3)
C24 = {"name": "C24", "fmk": 24.0, "fc0k": 21.0, "fc90k": 2.5, "fvk": 4.0, "E0mean": 11000.0,
       "E005": 7400.0, "rho_k": 350.0, "rho_mean": 420.0}
C18 = {"name": "C18", "fmk": 18.0, "fc0k": 18.0, "fc90k": 2.2, "fvk": 3.4, "E0mean": 9000.0,
       "E005": 6000.0, "rho_k": 320.0, "rho_mean": 380.0}
DESIGN, SENSITIVITY = C18, C24
# EN 1995-1-1 Table 3.1 (solid timber, service class 3) and Table 3.2
KMOD = {"permanent": 0.50, "long": 0.55, "medium": 0.65, "short": 0.70, "instantaneous": 0.90}
KDEF = 2.0
GAMMA_M = 1.3
GAMMA_G, GAMMA_G_FAV, GAMMA_Q = 1.35, 0.9, 1.5
KCR = 0.67
PSI2 = {"stack": 0.8, "snow": 0.2}
# EN 1991-1-4 Table 4.1: terrain category -> (z0, zmin) in m
TERRAIN = {"0": (0.003, 1.0), "I": (0.01, 1.0), "II": (0.05, 2.0), "III": (0.3, 5.0), "IV": (1.0, 10.0)}
RHO_AIR = 1.25
SCREW_D = 6.0
SCREW_D_EF = 4.0
SCREW_FU = 500.0

ASSUMPTIONS = [
    "Timber: strength graded C18 (EN 338) is the design basis, because Estonian builders' merchants sell ungraded or C18 timber more often than C24; C24 is the sensitivity run. Ungraded timber is covered by neither.",
    "Service class 3 throughout (outdoors). k_mod: stack load long-term (it stays for months), snow medium-term, wind short-term (EN 1995-1-1 Table 3.1); k_def 2.0.",
    "The stacked boards are a variable (storage) action with gamma_Q 1.5 and psi_2 0.8; snow gamma_Q 1.5, psi_2 0.2; self-weight gamma_G 1.35, or 0.9 where it helps.",
    "Green stack load: every course filled edge to edge with boards of the maximum thickness, at the design green density (basic density x (1 + green moisture content), rounded up; see design-basis.md).",
    "Stability uses the lightest likely stack: boards of the typical thickness, dried, at the minimum dry density, with the gaps between courses.",
    "Each sticker line carries the stack over its share of the length; the roof and its snow reach the stack only at the four roof-bearer lines, by the statics of the purlins.",
    "Foundation beam: simply supported between the pier centres with the stack load spread over the stack width, the overhangs relieving the span; the 390 mm pier blocks, which shorten the real span, are ignored.",
    "Snow on the roof: s = mu_1 x C_e x C_t x s_k with C_e = C_t = 1 (EN 1991-1-3). The roof sheet's own span is not calculated: the seller's span table must cover the purlin spacing and overhang (design-basis.md).",
    "Wind: v_b = v_b,0 (c_dir = c_season = 1); peak pressure q_p at the roof height or z_min (EN 1991-1-4 4.5). Roof uplift: c_p,net of a monopitch canopy fully blocked beneath (EN 1991-1-4 Table 7.6, phi = 1), on the whole roof; the larger local c_p for the purlin and roofing screws. Across the stack: c_f on the gross side area (gaps between courses ignored).",
    "The roof is held down only by the straps to the ground anchors: its uplift does not load the stack. Each strap runs from its loop round the bearer end to its anchor's eye, inclined from the vertical, so its tension is the bearer end's design uplift share divided by the cosine of that angle; the small horizontal pull of the windward strap is ignored (it acts against the wind).",
    "Anchor: a concrete paving flag in a backfilled hole, pulled along its rod. Its resistance counts only the weight of the flag and of the backfill directly over it (unit weight as stated, drained ground, no shear on the hole sides or across the soil), a lower bound in any firm soil; gamma 0.9 on it. The anchor's tested hold is the proof load it held on site (T4), so the ANCHOR check also compares the strap tension with the proof load, and ANCHOR-PROOF shows the lower bound alone exceeds that proof load.",
    "Anchor rod: M12, property class 8.8, hot-dip galvanised; tension resistance 0.9 f_ub A_s / 1.25 (EN 1993-1-1 and EN 1993-1-8 Table 3.4). It lies on the strap line of the design stack height; a lower stack steepens the strap, and the difference is taken as a sideways force at the eye, the rod fixed at the stated depth below ground (the backfill above that ignored), against the elastic moment of the thread's core.",
    "Eye nut: DIN 582, the seller's stated working load for a vertical (axial) pull, taken as the design resistance.",
    "Flag: plain concrete, taken no stronger than C12/15 (EN 1992-1-1 Table 3.1, f_ctk,0.05 1.1 N/mm2; alpha_ct,pl 0.8 and gamma_c 1.5, 12.3.1). Bending: the strap tension spread uniformly over the flag by the soil above, each half a cantilever from the washer's edge. Shear: on the perimeter half the flag's thickness out from the washer, 1.5 x the mean stress against f_cvd = f_ctd (12.6.3 with no axial stress).",
    "Windward straps take the stated share of a bearer's uplift (centre of pressure towards the windward edge).",
    "Ground: the design case is firm clay under the topsoil, taken as 100 kPa design bearing under the pads; firmer, free-draining ground (sand, gravel) is at least as good. The topsoil is stripped under each pier; soft clay, peat or fill under a pad is outside this design. Anchor holes are dug and backfilled before the pads, their edges clear of the pads in plan by at least the stated distance, so no pad bears on an open hole.",
    "Tipping is about the outer edge of the leeward pier blocks; the windward blocks are not tied to the beams and do not count. Sliding: the stops stop the beams sliding on the blocks, so the rack slides only on the gravel pads, with the blocks' weight.",
    "Lateral restraint of the roof on the stack: friction of the roof's weight and the strap pretension.",
    "Screw set-out: EN 1995-1-1 Table 8.2, predrilled, for every fastener in every member it passes, with the direction of the force it carries. Stops carry force along the beam grain one way (the pier pushes the stop towards its marked end); seats, purlins and roofing screws carry the roof's sideways forces along and across the grain both ways, so both ends and both edges count as loaded. Horizontal forces reach the piers only through a stop's end bearing on a block face in compression; no screw sits closer to a loaded timber end than a3,t.",
    "Sideways roof forces: wind across on the roof edge (c_f on the edge area) or friction along the roof (c_fr = wind_friction_cfr on both faces, EN 1991-1-4 7.5), shared equally by the purlin crossings.",
    "Purlin screws in uplift: ESSVE W (WAF) 6 mm wide-head screws to ETA-23/0747, one at each crossing, from the purlin through any seats into the 95 mm bearer, so the seats carry no tension. Head pull-through f_head,k and withdrawal f_ax,k are the assessment's values for timber of 350 kg/m3, scaled to the grade's density by (rho_k/350)^0.8 (EN 1995-1-1 eq. 8.40a and 8.40b); C18 is below the assessment's 350 kg/m3, so for C18 this is an extrapolation. The thread counted stops one diameter short of the point. The 6 x 100 screws, the friction and the roof's weight are not counted.",
    "Roofing screws in uplift: each holds its share of a purlin's load width and half the distance to the screws beside it, with the c_p of zone C. Withdrawal by EN 1995-1-1 eq. 8.38 with k_d = d/8; the equation is given for 6 mm and thicker, so for 4.8 mm it is an estimate, and a screw with a declared withdrawal value is asked for (procurement.md). Pull-over by EN 1993-1-3 Table 8.2, halved for repeated wind.",
    "Screws in shear: EN 1995-1-1 8.2.2 single shear (Johansen, beta = 1, no rope effect) with an effective diameter of 4.0 mm for 6 mm screws, f_u 500 N/mm2, as in AC-BP-WB and AC-BP-SH.",
]


def _kh(h):
    return min((150.0 / h) ** 0.2, 1.3)


def fmt_(v):
    return "%g" % v


def check(cid, title, action, resistance, unit, notes=""):
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}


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


def shear_capacity(t1, t2, g):
    d = SCREW_D_EF
    fh = 0.082 * (1 - 0.01 * d) * g["rho_k"]
    my = 0.3 * SCREW_FU * d ** 2.6
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    return {"FvRk": fvrk, "mode": mode, "FvRd": KMOD["short"] * fvrk / GAMMA_M}


def wide_head_capacity(ws, lef, g):
    """ETA-23/0747 values with EN 1995-1-1 eq. (8.40a) withdrawal, (8.40b) head pull-through, (8.40c) tension."""
    k = (g["rho_k"] / ws["rho_ref"]) ** 0.8
    f = KMOD["short"] / GAMMA_M
    return {"FaxRd": f * ws["f_ax_k"] * SCREW_D * lef * k, "FheadRd": f * ws["f_head_k"] * ws["head_d"] ** 2 * k,
            "FtRd": ws["f_tens_k"] / 1.25, "lef": lef}


def withdrawal_capacity(d, lef, g):
    """EN 1995-1-1 eq. (8.38)-(8.40), screw axis at 90 degrees to the grain."""
    fax = 0.52 * d ** -0.5 * lef ** -0.1 * g["rho_k"] ** 0.8
    rk = fax * d * lef * min(d / 8.0, 1.0)
    return {"FaxRk": rk, "FaxRd": KMOD["short"] * rk / GAMMA_M, "lef": lef}


def peak_pressure(vb, cat, z):
    z0, zmin = TERRAIN[cat]
    z = max(z, zmin)
    kr = 0.19 * (z0 / 0.05) ** 0.07
    vm = kr * math.log(z / z0) * vb
    iv = 1.0 / math.log(z / z0)
    return (1 + 7 * iv) * 0.5 * RHO_AIR * vm * vm, z


def fmd(kmod, h, g):
    return kmod * g["fmk"] * _kh(h) / GAMMA_M


def purlin_reactions(xa, xb, x1, x2):
    """Shares of a uniform load on [xa, xb] carried at supports x1 < x2."""
    ln = xb - xa
    xc = (xa + xb) / 2
    r2 = (xc - x1) / (x2 - x1)
    return (1 - r2), r2, ln


def run(geo):
    res = _run(geo, DESIGN)
    alt = _run(geo, SENSITIVITY)
    worst = max((c for c in alt["checks"] if not c["id"].startswith(("SETOUT", "PURLIN-POINT"))), key=lambda c: c["utilisation"])
    res["grade"] = DESIGN["name"]
    res["sensitivity"] = {"grade": SENSITIVITY["name"], "max_util": worst["utilisation"],
                          "governing": worst["id"], "all_pass": alt["all_pass"]}
    return res


def _run(geo, g):
    p, d, fx = geo["p"], geo["duty"], geo["raw"]["fixing"]
    t, h, bs = p["timber_thickness"], p["timber_depth"], p["beam_section"]
    L, W, Hs = p["stack_length"], p["stack_width"], p["stack_height"]
    tb, tmax, ts = p["board_thickness_typical"], p["board_thickness_max"], p["sticker_thickness"]
    res = {"checks": [], "predictions": {}, "stability": {}, "screws": {}, "loads": {}, "assumptions": ASSUMPTIONS}
    C, lo = res["checks"], res["loads"]
    E = g["E0mean"]

    # ---- loads (kN, m)
    V = L * W * Hs * 1e-9
    stack_green = d["green_density_kg_m3"] * tmax / (tmax + ts) * V * G / 1000
    stack_dry = d["dry_density_min_kg_m3"] * tb / (tb + ts) * V * G / 1000
    roof = geo["roof_mass_kg"] * G / 1000
    found = geo["found_mass_kg"] * G / 1000
    blocks = geo["block_mass_kg"] * G / 1000
    roof_area = geo["roof_length"] * 2 * geo["ysh"] * 1e-6
    s_roof = d["snow_shape_mu1"] * d["snow_ground_kN_m2"]
    snow = s_roof * roof_area
    qp, zw = peak_pressure(d["basic_wind_velocity_m_s"], d["terrain_category"], geo["top"] / 1000)
    uplift = qp * d["wind_uplift_cp_net"] * roof_area / 1000
    n = p["sticker_lines"]
    hb = p["pier_blocks"] * geo["block_h"]
    areas = [(L * (geo["z_top"] - geo["zf"]) * 1e-6, (geo["zf"] + geo["z_top"]) / 2000),
             (geo["roof_length"] * (geo["top"] - geo["z_top"]) * 1e-6, (geo["z_top"] + geo["top"]) / 2000),
             (n * (geo["block_w"] * hb + bs * bs) * 1e-6, hb / 2000)]
    side_area = sum(a for a, _ in areas)
    side = qp * d["wind_force_cf_stack"] * side_area / 1000
    m_side = qp * d["wind_force_cf_stack"] * sum(a * z for a, z in areas) / 1000
    lo.update({"stack_green_kN": stack_green, "stack_dry_kN": stack_dry, "roof_kN": roof, "found_kN": found,
               "blocks_kN": blocks, "roof_area_m2": roof_area, "snow_roof_kN_m2": s_roof, "snow_kN": snow,
               "qp_Pa": qp, "z_wind_m": zw, "uplift_kN": uplift, "side_area_m2": side_area, "side_kN": side})

    # ---- share of the stack, roof and snow on each sticker line
    xs, sp = geo["xs"], geo["sticker_spacing"]
    trib = [(xs[0] + sp / 2) if i == 0 else ((L - xs[-1] + sp / 2) if i == n - 1 else sp) for i in range(n)]
    roof_share = [0.0] * n
    bl = geo["bearer_lines"]
    xb_list = []
    for (xa, xb), (i1, i2) in (((geo["xr0"], geo["xm"]), (bl[0], bl[1])), ((geo["xm"], geo["xr1"]), (bl[2], bl[3]))):
        r1, r2, ln = purlin_reactions(xa, xb, xs[i1], xs[i2])
        roof_share[i1] += r1 * ln / geo["roof_length"]
        roof_share[i2] += r2 * ln / geo["roof_length"]
        xb_list.append((xa, xb, xs[i1], xs[i2], r1 * ln, r2 * ln))
    beam_self = bs * bs * W * 1e-9 * 480 * G / 1000

    def line(i):
        st_ = stack_green * trib[i] / L
        return st_, snow * roof_share[i], roof * roof_share[i]
    lines = [line(i) for i in range(n)]
    i_g = max(range(n), key=lambda i: GAMMA_Q * (lines[i][0] + lines[i][1]) + GAMMA_G * lines[i][2])
    st_g, sn_g, rf_g = lines[i_g]

    # ---- foundation beam
    l_b = 2 * geo["yp"]
    a_b = W / 2 - geo["yp"]
    Wsec = bs ** 3 / 6
    I_b = bs ** 4 / 12

    def beam_moment(F):            # F in kN spread over W; result kNmm
        w = F / W
        return max(abs(w * l_b ** 2 / 8 - w * a_b ** 2 / 2), w * a_b ** 2 / 2)
    F_mt = GAMMA_Q * (st_g + sn_g) + GAMMA_G * (rf_g + beam_self)
    F_lt = GAMMA_Q * st_g + GAMMA_G * (rf_g + beam_self)
    C.append(check("BEAM-BEND-MT", "Foundation beam: bending, stack + snow + roof (line %d)" % (i_g + 1),
                   beam_moment(F_mt) * 1000 / Wsec, fmd(KMOD["medium"], bs, g), "N/mm2",
                   "pier centres %.0f mm" % l_b))
    C.append(check("BEAM-BEND-LT", "Foundation beam: bending, stack + roof, long-term",
                   beam_moment(F_lt) * 1000 / Wsec, fmd(KMOD["long"], bs, g), "N/mm2"))
    V_b = F_mt / W * l_b / 2 * 1000
    C.append(check("BEAM-SHEAR", "Foundation beam: shear at a pier",
                   1.5 * V_b / (KCR * bs * bs), KMOD["medium"] * g["fvk"] / GAMMA_M, "N/mm2"))

    def defl(F):                   # mm, F in kN spread over W, simply supported on l_b
        w = F * 1000 / W
        return 5 * w * l_b ** 4 / (384 * E * I_b)
    d_inst = defl(st_g + sn_g + rf_g)
    d_fin = defl(st_g) * (1 + PSI2["stack"] * KDEF) + defl(sn_g) * (1 + PSI2["snow"] * KDEF) + defl(rf_g) * (1 + KDEF)
    C.append(check("BEAM-SLS", "Foundation beam: final deflection with creep (limit span/150)", d_fin, l_b / 150, "mm"))
    res["predictions"]["foundation_beam_deflection_mm"] = d_inst

    # ---- piers and ground
    R_d = F_mt / 2 + GAMMA_G * beam_self / 2
    fc90d = 1.0 * KMOD["medium"] * g["fc90k"] / GAMMA_M
    C.append(check("PIER-BEARING", "Foundation beam bearing on a pier block (compression across the grain)",
                   R_d * 1000 / (bs * geo["block_len"]), fc90d, "N/mm2"))
    pad = geo["raw"]["stock"]["pad"]
    blk_pier = p["pier_blocks"] * geo["raw"]["stock"]["block_mass_kg"] * G / 1000
    pad_w = pad[0] * pad[1] * pad[2] * 1e-9 * geo["raw"]["stock"]["gravel_density_kg_m3"] * G / 1000
    C.append(check("GROUND", "Gravel pad on the clay: pressure under the most loaded pier against firm clay (design value to confirm on site)",
                   (R_d + GAMMA_G * (blk_pier + pad_w)) / (pad[0] * pad[1] * 1e-6), d["soil_bearing_design_kPa"], "kPa",
                   "pad weight included; no spread through the gravel"))
    res["predictions"]["pier_load_kN"] = (st_g + sn_g + rf_g + beam_self) / 2 + blk_pier

    # ---- stickers
    nc = geo["n_courses"]
    F_st = GAMMA_Q * (st_g * (nc - 1) / nc + sn_g) + GAMMA_G * rf_g
    C.append(check("STICKER-CRUSH", "Bottom sticker layer: compression across the grain under the stack",
                   F_st * 1000 / (t * W * d["board_fill_fraction"]), fc90d, "N/mm2"))

    # ---- purlins under snow
    run_ = geo["run"]
    trib_y = max(run_, run_ / 2 + h / 2 + p["roof_side_overhang"])
    sheet_kn_m2 = geo["raw"]["stock"]["sheet_mass_kg_m2"] * G / 1000
    w_d = (GAMMA_Q * s_roof + GAMMA_G * sheet_kn_m2) * trib_y / 1000          # kN/m = N/mm
    w_c = (s_roof + sheet_kn_m2) * trib_y / 1000
    spans = [(x2 - x1, max(x1 - xa, xb - x2)) for xa, xb, x1, x2, _, _ in xb_list]
    l_p = max(s for s, _ in spans)
    c_p = max(c for _, c in spans)
    M_p = max(w_d * l_p ** 2 / 8, w_d * c_p ** 2 / 2)                # Nmm (w in N/mm)
    I_p = h * t ** 3 / 12
    # over a bearer, where the bending peaks: less the head recess (top) and the pilot hole
    ws = fx["wide_head_screw"]
    cuts = [(ws["recess_d"], ws["recess_depth"], t / 2 - ws["recess_depth"] / 2),
            (fx["pilot_hole_6mm_screw"], t - ws["recess_depth"], -ws["recess_depth"] / 2)]
    A_n = h * t - sum(b * q for b, q, _ in cuts)
    z_n = -sum(b * q * z for b, q, z in cuts) / A_n
    I_n = I_p + h * t * z_n ** 2 - sum(b * q ** 3 / 12 + b * q * (z - z_n) ** 2 for b, q, z in cuts)
    W_p = I_n / (t / 2 + abs(z_n))
    C.append(check("PURLIN-BEND", "Purlin (laid flat): bending under snow, span %.0f mm, cantilever %.0f mm" % (l_p, c_p),
                   M_p / W_p, fmd(KMOD["medium"], t, g), "N/mm2", "section less the head recess and the pilot hole"))
    wcn = w_c                     # N/mm
    dsp = 5 * wcn * l_p ** 4 / (384 * E * I_p) * (1 + PSI2["snow"] * KDEF)
    dca = wcn * c_p ** 4 / (8 * E * I_p) * (1 + PSI2["snow"] * KDEF)
    C.append(check("PURLIN-SLS", "Purlin: final deflection under snow (limit span/150, cantilever 2 x length/150)",
                   max(dsp / (l_p / 150), dca / (2 * c_p / 150)), 1.0, "-",
                   "span %.1f mm, cantilever %.1f mm" % (dsp, dca)))

    # ---- uplift: purlin screws, bearers, straps, anchors
    trib_x = max(max(r1, r2) for _, _, _, _, r1, r2 in xb_list)              # purlin length on one bearer, mm
    F_cross = GAMMA_Q * qp * d["wind_cp_local_fixings"] * trib_y * trib_x * 1e-6
    pen = {k: ws["length_" + k] - (t - ws["recess_depth"]) - ns * t for k, ns in (("low", 0), ("mid", 1), ("high", 2))}
    lef = min(min(ws["thread"], v) for v in pen.values()) - SCREW_D
    wc = wide_head_capacity(ws, lef, g)
    res["screws"]["W6 wide-head, in the bearer"] = {"lef": lef, "FaxRd": wc["FaxRd"], "FheadRd": wc["FheadRd"]}
    nc_ = fx["screws_per_crossing"]
    up = "uplift with the local c_p"
    C.append(check("PURLIN-HEAD", "Purlin on its wide-head screw: head pull-through, %s" % up, F_cross / nc_, wc["FheadRd"], "N",
                   "ETA-23/0747: head %s mm, f_head,k %s N/mm2" % (fmt_(ws["head_d"]), fmt_(ws["f_head_k"]))))
    C.append(check("PURLIN-HOLD", "Wide-head screw in the bearer: withdrawal, %s" % up, F_cross / nc_, wc["FaxRd"], "N",
                   "%.0f mm of thread, the least of the three lengths (%s mm in the bearer)" % (lef, ", ".join("%.0f" % pen[k] for k in ("low", "mid", "high")))))
    C.append(check("PURLIN-TENSION", "Wide-head screw: steel in tension, %s" % up, F_cross / nc_, wc["FtRd"], "N", "ETA-23/0747, gamma_M2 1.25"))
    C.append(check("PURLIN-POINT", "Wide-head screw: its longest reach into the bearer against the bearer's depth", max(pen.values()), bs, "mm", "the point stays inside"))
    # roofing screws
    rs, k_ = fx["roofing_screw"], geo["raw"]["stock"]
    rx = sorted(x for _, _, xx in geo["roof_screws"] for x in xx)
    br = [geo["xr0"]] + [(a_ + b_) / 2 for a_, b_ in zip(rx, rx[1:])] + [geo["xr1"]]
    share = max(b_ - a_ for a_, b_ in zip(br, br[1:]))
    F_rs = GAMMA_Q * qp * d["wind_cp_sheet_screws"] * trib_y * share * 1e-6
    gap = h / 2 * geo["tan_a"]                                    # sheet over the purlin's centreline
    lr = rs["length"] - rs["washer_t"] - k_["sheet_thickness"] - gap - rs["point"]
    wr_ = withdrawal_capacity(4.8, lr, g)
    res["screws"]["SROOF in the purlin"] = dict(wr_)
    C.append(check("SHEET-SCREW-HOLD", "Roofing screw in the purlin: withdrawal, uplift with the edge-strip c_p", F_rs, wr_["FaxRd"], "N",
                   "%.0f mm of thread through a sheet valley; load width %.0f mm; estimate, see Assumptions" % (lr, share)))
    C.append(check("SHEET-PULL-OVER", "Roof sheet over its screw's washer: pull-over in repeated wind, same uplift", F_rs,
                   0.5 * rs["washer_d"] * k_["sheet_core_thickness"] * k_["sheet_fu_MPa"] / 1.25, "N",
                   "EN 1993-1-3 Table 8.2, washer %s mm, steel core %s mm" % (fmt_(rs["washer_d"]), fmt_(k_["sheet_core_thickness"]))))
    # sideways forces at a crossing: wind across on the roof edge, friction along the roof
    n_cross = geo["n_cross"]
    roof_edge = qp * d["wind_force_cf_stack"] * (geo["roof_length"] * (geo["top"] - geo["z_top"]) * 1e-6) / 1000
    roof_fric = qp * d["wind_friction_cfr"] * 2 * roof_area / 1000
    sv_c = shear_capacity(t - ws["recess_depth"], t, g)
    res["screws"]["W6 wide-head crossing (shear)"] = {"lef": 0.0, "FaxRd": 0.0, "FvRd": sv_c["FvRd"], "mode": sv_c["mode"]}
    C.append(check("CROSSING-SHEAR", "Wide-head screw at a crossing: sideways roof force (wind across the roof edge, or friction along the roof) shared by the %d crossings" % n_cross,
                   GAMMA_Q * max(roof_edge, roof_fric) * 1000 / n_cross, sv_c["FvRd"], "N", "mode %s; the seats' 6 x 100 screws not counted" % sv_c["mode"]))
    u_ax = F_cross / nc_ / min(wc["FaxRd"], wc["FheadRd"])
    u_v = GAMMA_Q * max(roof_edge, roof_fric) * 1000 / n_cross / sv_c["FvRd"]
    C.append(check("CROSSING-COMBINED", "Wide-head screw: uplift and sideways force together", u_ax ** 2 + u_v ** 2, 1.0, "-", "EN 1995-1-1 eq. 8.28"))
    # axial set-out, EN 1995-1-1 Table 8.6, in the bearer
    d6 = SCREW_D
    y_end = W / 2 + p["bearer_end_projection"] - (W / 2 - h / 2)
    for cid, what, need, have in (("THICK", "bearer depth, at least 12d", 12 * d6, bs), ("END", "distance to the bearer's end, a1,CG 10d", 10 * d6, y_end),
                                  ("EDGE", "distance to the bearer's edge, a2,CG 4d", 4 * d6, bs / 2)):
        C.append(check("SETOUT-AXIAL-" + cid, "Wide-head screw, axial set-out (Table 8.6): " + what, need, have, "mm", "required vs actual"))
    yl = W / 2 + p["bearer_end_projection"] / 2
    ys = [-W / 2 + h / 2, 0.0, W / 2 - h / 2]
    tys = [run_ / 2 + h / 2 + p["roof_side_overhang"], run_, run_ / 2 + h / 2 + p["roof_side_overhang"]]
    Pk = [GAMMA_Q * qp * d["wind_uplift_cp_net"] * ty * trib_x * 1e-6 for ty in tys]       # N
    M_bu = sum(Pk) / 2 * yl - sum(P * (yl - abs(y)) for P, y in zip(Pk, ys) if y < 0)
    C.append(check("BEARER-UPLIFT", "Roof bearer: bending between the strap loops under uplift",
                   M_bu / ((bs - fx["pilot_hole_6mm_screw"]) * bs ** 2 / 6), fmd(KMOD["short"], bs, g), "N/mm2", "treated 95 x 95, less the pilot hole"))
    roof_bearer_share = roof * trib_x / geo["roof_length"] * 1000                         # N
    U_b = sum(Pk) - GAMMA_G_FAV * roof_bearer_share
    F_strap = max(0.0, U_b) * d["uplift_windward_share"]
    an, st_k, fx_ = geo["anchor"], geo["raw"]["stock"], geo["raw"]["fixing"]
    th = math.radians(an["theta_deg"])
    T = F_strap / math.cos(th)                                                           # N, along the strap
    res["predictions"]["strap_design_force_N"] = T
    C.append(check("STRAP", "Strap at the windward end of a bearer: design tension (%.1f deg from vertical) against its lashing capacity" % an["theta_deg"],
                   T, d["strap_LC_daN"] * 10.0, "N", "LC from the strap's EN 12195-2 label"))
    C.append(check("ANCHOR", "Ground anchor: design tension against the proof load it must hold on site (T4)",
                   T, d["anchor_proof_N"], "N"))
    a_f, b_f, t_f = st_k["flag"]
    A_plan = a_f * b_f * math.cos(th) * 1e-6                                              # m2
    W_soil = d["backfill_unit_weight_kN_m3"] * A_plan * (an["depth"] - t_f) / 1000 * 1000  # N
    W_flag = st_k["flag_mass_kg"] * G
    R_k = W_soil + W_flag
    res["predictions"]["anchor_lower_bound_N"] = R_k
    C.append(check("ANCHOR-SOIL", "Anchor flag: vertical part of the design tension against the weight of the flag and the backfill over it",
                   T * math.cos(th), GAMMA_G_FAV * R_k, "N",
                   "backfill %s kN/m3 over %.3f m2 in plan, %.0f mm deep: %.0f N; flag %.0f N; no shear counted" % (
                       fmt_(d["backfill_unit_weight_kN_m3"]), A_plan, an["depth"] - t_f, W_soil, W_flag)))
    C.append(check("ANCHOR-PROOF", "Anchor flag: the proof load (T4) against the same weight unfactored, so a sound anchor passes the test",
                   d["anchor_proof_N"] * math.cos(th), R_k, "N", "vertical part of the proof load"))
    F_t = 0.9 * fx_["rod_fub"] * fx_["rod_As_mm2"] / 1.25
    C.append(check("ANCHOR-ROD", "Anchor rod M12 8.8: design tension against its tension resistance",
                   T, F_t, "N", "EN 1993-1-8 Table 3.4, k2 0.9, gamma_M2 1.25"))
    dev = math.radians(an["theta_low_deg"]) - th
    M_rod = T * math.sin(dev) * (fx_["eye_above_ground"] + fx_["rod_support_depth"])
    W_core = math.pi * fx_["rod_d3_mm"] ** 3 / 32
    C.append(check("ANCHOR-ROD-BEND", "Anchor rod: bending from the strap of the lowest stack (%.1f deg off the rod line)" % math.degrees(dev),
                   M_rod / W_core, fx_["rod_fyb"] / 1.0, "N/mm2",
                   "sideways %.0f N at the eye, fixed %s mm below ground; elastic, core diameter %s mm" % (
                       T * math.sin(dev), fmt_(fx_["rod_support_depth"]), fmt_(fx_["rod_d3_mm"]))))
    C.append(check("ANCHOR-EYE", "Anchor eye nut DIN 582: design tension against its working load in an axial pull",
                   T, fx_["eye_nut_working_load_kg"] * G, "N", "working load %s kg (seller)" % fmt_(fx_["eye_nut_working_load_kg"])))
    fctd = d["flag_alpha_ct_pl"] * d["flag_fctk005_MPa"] / d["gamma_c"]
    lc = a_f / 2 - fx_["washer_side"] / 2
    sig = 6 * (T / (a_f * b_f)) * lc ** 2 / 2 / t_f ** 2
    C.append(check("ANCHOR-FLAG", "Anchor flag: bending, plain concrete, cantilever from the washer edge",
                   sig, fctd, "N/mm2", "C12/15 lower bound; cantilever %.0f mm" % lc))
    u_p = 4 * (fx_["washer_side"] + t_f)
    C.append(check("ANCHOR-PUNCH", "Anchor flag: shear round the washer, plain concrete",
                   1.5 * T / (u_p * t_f), fctd, "N/mm2", "perimeter %.0f mm" % u_p))
    C.append(check("ANCHOR-CLEAR", "Anchor hole: its edge clear of the nearest pier pad in plan",
                   fx_["hole_clearance_min"], an["hole_inner"] - an["pad_outer"], "mm", "required vs actual"))
    n_straps = 2 * len(bl)
    roof_side = qp * d["wind_force_cf_stack"] * areas[1][0] / 1000
    C.append(check("ROOF-SLIDE", "Roof on the stack: wind across against friction from its weight and the strap pretension",
                   GAMMA_Q * roof_side, d["friction_timber_concrete"] * (GAMMA_G_FAV * roof + n_straps * d["strap_pretension_N"] / 1000),
                   "kN", "friction coefficient %s, timber on timber taken as low as timber on concrete" % d["friction_timber_concrete"]))

    # ---- stops
    sv = shear_capacity(t, SCREWS_T2(fx), g)
    res["screws"]["S6x100 stop to beam (shear)"] = {"lef": 0.0, "FaxRd": 0.0, "FvRd": sv["FvRd"], "mode": sv["mode"]}
    n_beams = n
    C.append(check("STOP-SCREWS", "Stops: wind across on the %d engaged stops, 2 screws 6 x 100 each, in shear" % n_beams,
                   GAMMA_Q * side * 1000 / (n_beams * fx["screws_per_stop"]), sv["FvRd"], "N", "mode %s" % sv["mode"]))

    # ---- screw set-out, EN 1995-1-1 Table 8.2 (computed in tools/build.py setout())
    for r in geo.get("setout", []):
        worst = max(r["items"], key=lambda it: it[2] / it[1])
        C.append(check("SETOUT-" + r["joint"].split()[0].replace("/", "-") + "-" + r["member"].split()[0],
                       "Set-out, %s, in %s: %s" % (r["joint"], r["member"], worst[0]),
                       worst[2], worst[1], "mm", "required vs actual; force %s" % r["force"]))

    # ---- stability: dried stack, wind across, roof anchored
    lever = geo["tip_lever"] / 1000
    W_res = stack_dry + found
    M_ot = GAMMA_Q * m_side
    M_res = GAMMA_G_FAV * W_res * lever
    st = res["stability"]
    st["overturning_kNm"] = M_ot
    st["restoring_kNm"] = M_res
    st["ballast_kg"] = (GAMMA_Q * uplift - GAMMA_G_FAV * roof) / GAMMA_G_FAV / G * 1000
    C.append(check("TIP", "Stability: dried stack, design wind across, about the leeward pier edge",
                   M_ot, M_res, "kNm", "lever %.0f mm" % geo["tip_lever"]))
    C.append(check("SLIDE", "Stability: dried stack sliding on the gravel pads under the design wind",
                   GAMMA_Q * side, d["friction_concrete_gravel"] * GAMMA_G_FAV * (W_res + blocks), "kN"))
    stab = ("TIP", "SLIDE", "ROOF-SLIDE")
    res["strength_pass"] = all(c["pass"] for c in C if c["id"] not in stab)
    res["all_pass"] = all(c["pass"] for c in C)
    return res


def SCREWS_T2(fx):
    """Pointside penetration of a 6 x 100 screw through a 45 mm stop into the beam."""
    return 100.0 - 45.0


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    import build  # noqa: E402
    pack = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    geo = build.geometry(build.load_parameters(pack))
    geo["setout"], geo["roof_screws"] = build.setout(geo)
    r = run(geo)
    for c in r["checks"]:
        print("%-16s %6.2f  %s" % (c["id"], c["utilisation"], "pass" if c["pass"] else "FAIL"))
    print(r["grade"], "basis; sensitivity:", r["sensitivity"])
