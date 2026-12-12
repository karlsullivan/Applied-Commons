#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-ST (the storage rack).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.

Method: limit states after EN 1995-1-1 (Eurocode 5), simplified for a rack.
Material values: C24 from EN 338:2016 Table 1; birch plywood from the Metsä
Wood formwork technical data (18 mm, EN 789 values), weaker direction used
throughout. The screw model is the one used for AC-BP-WB and AC-BP-SH.
Stored goods are long-term actions (EN 1995-1-1 Table 2.2: "storage").
Assumptions are listed in ASSUMPTIONS and copied into results.md. These are
digital checks only: they do not replace the physical tests in
commissioning/acceptance-tests.md.
"""
import math

G = 9.81

# EN 338:2016 Table 1, strength class C24 (N/mm2, kg/m3)
C24 = {"fmk": 24.0, "fc0k": 21.0, "fc90k": 2.5, "fvk": 4.0, "E0mean": 11000.0,
       "E005": 7400.0, "rho_k": 350.0, "rho_mean": 420.0}
# Metsä Wood plywood for concrete formwork, technical data, 18 mm standard
# lay-up (min 17.1 mm), EN 789 values; weaker direction.
PLY = {"fm": 34.1, "E": 7452.0, "fr": 2.34, "t_min": 17.1}

KMOD = {"long": 0.7, "medium": 0.8, "short": 0.9}   # EN 1995-1-1 Table 3.1, service class 1 or 2
KDEF = 0.8          # EN 1995-1-1 Table 3.2, solid timber, service class 2
PSI2 = 0.8          # EN 1990 Table A1.1, category E (storage)
GAMMA_M = {"timber": 1.3, "plywood": 1.2, "connection": 1.3}
GAMMA_Q = 1.5
KCR = 0.67          # EN 1995-1-1 6.1.7, cracking factor for shear
KC90 = 1.25         # EN 1995-1-1 6.1.5, continuous support, solid softwood
CONT = 1.25         # interior support reaction of a continuous beam (two equal spans), used for all frames

SCREW_D_EF = {"S5x45": 3.4, "S5x70": 3.4, "S6x100": 4.0}   # effective diameters, conservative
SCREW_D = {"S5x45": 5.0, "S5x70": 5.0, "S6x100": 6.0}
SCREW_FU = 500.0

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5. Stored goods (shelves, timber, sheets) are long-term (k_mod 0.7); the point load and the horizontal forces are short-term (k_mod 0.9), and a combination takes the k_mod of its shortest action.",
    "Service class 2 (sheltered, possibly unheated); plywood EN 636-2 or EN 636-3.",
    "Deflections: instantaneous under unfactored loads, final = instantaneous x (1 + psi_2 k_def) = x %.2f for stored goods (psi_2 0.8, k_def 0.8)." % (1 + PSI2 * KDEF),
    "Slats and sills are checked as simply supported between frame centres (conservative: they are continuous). Every frame's rung takes 1.25 times the load on one frame spacing (the interior reaction of a two-span beam), so the end frames are checked as if they were interior.",
    "Rungs span between the screw lines at the post centres. Slat reactions are taken as a uniform load on the rung.",
    "The bottom rungs stand on the floor, as the posts do: the lowest timber level and the sheets bear straight on the floor through them, so their screws carry no stored load.",
    "Sills: the sheet load is spread over one sheet width (1525 mm) on the sills, which are checked as simply supported between frame centres.",
    "Posts: a rung lapped on one side of a post loads it 45 mm off its centreline (half the rung plus half the post), so each post is checked for compression with that bending about its thin axis. Buckling about the thin axis uses the longest height between slat levels or from the floor to the first slat level, where the slats hold the posts along the rack; about the deep axis it uses the full height.",
    "Along the rack, the horizontal force and the initial inclination of all vertical loads (EN 1995-1-1 5.4.4, 1/200) go to the two back panels; each panel's screws carry its share as a horizontal force and as the vertical couple between the panel's two screw lines.",
    "Across the rack, the frames are not braced: the rack must be anchored to the wall at its top rail. The anchors are checked to carry the horizontal force and the initial inclination of all vertical loads. The capacity of each anchor in its wall is a site requirement (anchor_design_capacity_N), not a calculated value.",
    "Screw capacities: EN 1995-1-1 8.2.2 (Johansen, single shear, beta = 1, no rope effect) with effective diameters of 3.4 mm (5 mm screws) and 4.0 mm (6 mm screws) and f_u = 500 N/mm2, all conservative; plywood embedment taken as C24's. Withdrawal: EN 1995-1-1 8.7.2, threaded length in the pointside member only.",
    "Stability: the empty, unanchored rack on a level floor tips forward about the front faces of the front posts. Stored goods all sit behind that line, so loading the rack only makes it more stable; the empty rack is the worst case. Self-weight from mean densities (C24 420 kg/m3, plywood 12.2 kg/m2).",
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


def shear_capacity(item, t1, t2, kmod):
    d = SCREW_D_EF[item]
    fh = 0.082 * (1 - 0.01 * d) * C24["rho_k"]          # predrilled
    my = 0.3 * SCREW_FU * d ** 2.6
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    return {"FvRk": fvrk, "mode": mode, "FvRd": kmod * fvrk / GAMMA_M["connection"], "t1": t1, "t2": t2,
            "kmod": kmod}


def withdrawal_capacity(item, lef, kmod):
    """EN 1995-1-1 eq. (8.38)-(8.40), screw axis at 90 degrees to the grain."""
    d = SCREW_D[item]
    fax = 0.52 * d ** -0.5 * lef ** -0.1 * C24["rho_k"] ** 0.8
    kd = min(d / 8.0, 1.0)
    rk = fax * d * lef * kd
    return {"FaxRk": rk, "FaxRd": kmod * rk / GAMMA_M["connection"], "lef": lef}


def check(cid, title, action, resistance, unit, notes=""):
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}


def kc(length, i):
    lam_rel = length / i / math.pi * math.sqrt(C24["fc0k"] / C24["E005"])
    k = 0.5 * (1 + 0.2 * (lam_rel - 0.3) + lam_rel ** 2)
    return min(1.0, 1 / (k + math.sqrt(k * k - lam_rel ** 2)))


def fmd(kmod, depth):
    return kmod * C24["fmk"] * _kh(depth) / GAMMA_M["timber"]


def run(geo):
    p, d = geo["p"], geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    E = C24["E0mean"]
    res = {"checks": [], "predictions": {}, "stability": {}, "screws": {}, "assumptions": ASSUMPTIONS}
    C = res["checks"]
    cc = geo["cc"]
    n_sl = p["slats_per_shelf"]
    Ws = d["shelf_load_kg_per_bay"] * G
    Wt = d["timber_level_load_kg"] * G
    Wsh = d["sheet_load_kg"] * G
    P = d["point_load_kg"] * G
    creep = 1 + PSI2 * KDEF

    # ---- slats (45 x 95 laid flat): bending about the 45 mm depth
    I_f, W_f = h * t ** 3 / 12, h * t ** 2 / 6
    w = Ws / geo["bay_cc_length"] / n_sl                         # N/mm on one slat
    C.append(check("SLAT-UDL", "Slat: bending under the shelf load (%d slats per shelf)" % n_sl,
                   GAMMA_Q * w * cc ** 2 / 8 / W_f, fmd(KMOD["long"], t), "N/mm2", "span %.0f mm" % cc))
    du = 5 * w * cc ** 4 / (384 * E * I_f)
    C.append(check("SLAT-SLS", "Slat: final deflection under the shelf load (limit span/200)",
                   du * creep, cc / 200, "mm"))
    C.append(check("SLAT-POINT", "Slat: point load at mid-span on one slat, with the shelf load",
                   GAMMA_Q * (P * cc / 4 + w * cc ** 2 / 8) / W_f, fmd(KMOD["short"], t), "N/mm2"))
    dp = P * cc ** 3 / (48 * E * I_f)
    res["predictions"]["slat_point_deflection_mm"] = dp
    res["predictions"]["slat_udl_final_deflection_mm"] = du * creep

    # ---- rungs (45 x 95 on edge) between post centres
    I_r, W_r = t * h ** 3 / 12, t * h ** 2 / 6
    L_r = geo["rung_span"]
    R_shelf = CONT * Ws * cc / geo["bay_cc_length"]
    R_timber = CONT * Wt * cc / geo["frame_line_length"]
    R_rung = max(R_shelf, R_timber)
    C.append(check("RUNG", "Rung: bending under the larger of a shelf and a timber level's share",
                   GAMMA_Q * R_rung * L_r / 8 / W_r, fmd(KMOD["long"], h), "N/mm2",
                   "shelf %.0f N, timber %.0f N per rung, span %.0f mm" % (R_shelf, R_timber, L_r)))
    C.append(check("RUNG-SHEAR", "Rung: shear at the post", 1.5 * GAMMA_Q * R_rung / 2 / (KCR * t * h),
                   KMOD["long"] * C24["fvk"] / GAMMA_M["timber"], "N/mm2"))
    res["predictions"]["rung_deflection_mm"] = 5 * R_rung * L_r ** 3 / (384 * E * I_r) * creep
    rs = shear_capacity("S5x70", geo["rung_screw_t1"], geo["rung_screw_t2"], KMOD["long"])
    res["screws"]["S5x70 rung to post"] = rs
    n_rs = geo["rung_screws_per_joint"]
    V_end = R_rung / 2
    C.append(check("RUNG-SCREWS", "Rung to post: largest joint reaction on %d screws 5 x 70" % n_rs,
                   GAMMA_Q * V_end / n_rs, rs["FvRd"], "N", "mode %s; joint reaction %.0f N" % (rs["mode"], V_end)))
    fc90d = KC90 * KMOD["long"] * C24["fc90k"] / GAMMA_M["timber"]
    C.append(check("BEARING", "Slat on rung: compression perpendicular to the grain under the shelf load",
                   GAMMA_Q * R_shelf / n_sl / (h * t), fc90d, "N/mm2"))

    # ---- sills (45 x 95 flat, side by side) under the sheets
    n_si = geo["n_sills"]
    w_sh = Wsh / geo["sheet_width"] / n_si
    C.append(check("SILL", "Sill: bending under the sheet load spread over a sheet's width (%d sills)" % n_si,
                   GAMMA_Q * w_sh * cc ** 2 / 8 / W_f, fmd(KMOD["long"], t), "N/mm2"))

    # ---- posts
    N = GAMMA_Q * (R_shelf * 3 / 2 + R_timber / 2) + 1.35 * geo["post_self_N"]
    i_weak, i_strong = t / math.sqrt(12), h / math.sqrt(12)
    kcw = kc(geo["post_free_length"], i_weak)
    kcs = kc(p["height"], i_strong)
    fc0d = KMOD["long"] * C24["fc0k"] / GAMMA_M["timber"]
    M_ecc = GAMMA_Q * R_rung / 2 * geo["rung_eccentricity"]
    u = N / (t * h) / (min(kcw, kcs) * fc0d) + M_ecc / (h * t ** 2 / 6) / fmd(KMOD["long"], t)
    C.append(check("POST", "Post: compression with the lapped rung's eccentric reaction (interaction)", u, 1.0, "-",
                   "N %.0f N, k_c %.2f, buckling length %.0f mm" % (N, min(kcw, kcs), geo["post_free_length"])))

    # ---- sheets leaning on a rear post
    lean = geo["slot_width"] / geo["sheet_height"]
    H_lean = Wsh * lean / 2
    a = geo["sheet_top"] - geo["rear_post_lower_z"]
    Lp = geo["rear_post_span"]
    M_rear = H_lean * a * (Lp - a) / Lp
    C.append(check("REAR-POST", "Rear post: sheets leaning on one post, between the bottom and top rungs",
                   GAMMA_Q * M_rear / W_r, fmd(KMOD["long"], h), "N/mm2", "lean force %.0f N" % H_lean))

    # ---- horizontal: along the rack (back panels) and across it (anchors)
    W_self = geo["mass_kg"] * G
    W_all = W_self + 3 * geo["bays_n"] * Ws + 2 * Wt + Wsh
    Hd = GAMMA_Q * d["horizontal_force_N"] + GAMMA_Q * d["initial_inclination"] * W_all
    n_pan = geo["n_panels"]
    Vp = Hd / n_pan
    C.append(check("PANEL-SHEAR", "Back panel: shear along the rack (rolling shear value, conservative)",
                   Vp / (PLY["t_min"] * geo["panel_width"]), KMOD["short"] * PLY["fr"] / GAMMA_M["plywood"], "N/mm2"))
    ps = shear_capacity("S5x45", PLY["t_min"], geo["panel_screw_t2"], KMOD["short"])
    res["screws"]["S5x45 back panel to post"] = ps
    n_e = geo["panel_screws_per_edge"]
    f_v = Vp * geo["top_z"] / geo["panel_line_spacing"] / n_e
    f_h = Vp / 2 / n_e
    C.append(check("PANEL-SCREWS", "Back panel to posts: couple and shear on %d screws 5 x 45 per edge" % n_e,
                   math.hypot(f_v, f_h), ps["FvRd"], "N"))
    n_a = geo["n_anchors"]
    Fa = Hd / n_a
    C.append(check("ANCHOR", "Wall anchor: force across the rack per anchor (%d anchors) against the required anchor capacity" % n_a,
                   Fa, d["anchor_design_capacity_N"], "N"))
    rw = withdrawal_capacity("S6x100", geo["rail_screw_t2"], KMOD["short"])
    rv = shear_capacity("S6x100", t, geo["rail_screw_t2"], KMOD["short"])
    res["screws"]["S6x100 rear rail to post"] = dict(rv, **rw)
    n_rl = geo["rail_screws_per_post"]
    C.append(check("RAIL-SCREWS", "Top rail to rear post: the anchor force in withdrawal on %d screws 6 x 100" % n_rl,
                   Fa / n_rl, rw["FaxRd"], "N"))
    res["predictions"]["design_horizontal_force_N"] = Hd

    # ---- stability of the empty, unanchored rack
    sf = d["tipping_safety_factor"]
    Htop = geo["top_z"]
    st = res["stability"]
    st["front"] = {"tipping_force_N": W_self * geo["y_cg"] / Htop}
    st["along"] = {"tipping_force_N": W_self * geo["x_base"] / 2 / Htop}
    for k in ("front", "along"):
        st[k]["operating_limit_N"] = st[k]["tipping_force_N"] / sf
    C.append(check("TIP-FRONT", "Stability: empty, unanchored rack pulled forward at the top shelf, factor %s" % sf,
                   sf * d["horizontal_force_N"], st["front"]["tipping_force_N"], "N"))
    C.append(check("TIP-ALONG", "Stability: empty, unanchored rack pushed along at the top shelf, factor %s" % sf,
                   sf * d["horizontal_force_N"], st["along"]["tipping_force_N"], "N"))

    # ---- stored boards between frames (prediction only)
    tb = 22.0
    wb = h * tb * C24["rho_mean"] * 1e-9 * G
    res["predictions"]["board_22mm_sag_final_mm"] = 5 * wb * cc ** 4 / (384 * E * h * tb ** 3 / 12) * (1 + KDEF)
    res["strength_pass"] = all(c["pass"] for c in C if not c["id"].startswith("TIP"))
    res["all_pass"] = all(c["pass"] for c in C)
    return res


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    import build  # noqa: E402
    pack = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    geo = build.geometry(build.load_parameters(pack))
    for c in run(geo)["checks"]:
        print("%-14s %6.2f  %s" % (c["id"], c["utilisation"], "pass" if c["pass"] else "FAIL"))
