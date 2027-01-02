#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-SH (one sawhorse).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.

Method: limit states after EN 1995-1-1 (Eurocode 5), simplified for a
sawhorse. Material values: C24 from EN 338:2016 Table 1; birch plywood from
the Metsä Wood formwork technical data (18 mm, EN 789 values), weaker
direction used throughout. The screw model is the one used for AC-BP-WB.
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

KMOD = {"medium": 0.8, "short": 0.9}   # EN 1995-1-1 Table 3.1, service class 1 or 2
GAMMA_M = {"timber": 1.3, "plywood": 1.2, "connection": 1.3}
GAMMA_Q = 1.5
KCR = 0.67          # EN 1995-1-1 6.1.7, cracking factor for shear
KC90 = 1.25         # EN 1995-1-1 6.1.5, continuous support, solid softwood

SCREW_D_EF = {"S5x45": 3.4, "S5x70": 3.4, "S6x100": 4.0}   # effective diameters, conservative
SCREW_D = {"S5x45": 5.0, "S5x70": 5.0, "S6x100": 6.0}
SCREW_FU = 500.0

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5; the distributed load is medium-term, the point load and horizontal forces short-term. Deflections under unfactored loads.",
    "Service class 2 (sheltered, possibly unheated); plywood EN 636-2 or EN 636-3.",
    "The beam spans between the cleat centrelines as a simply supported 45 x 95 member on edge carrying the whole distributed load on the span; the overhangs, which relieve it, and the web, which stiffens it, are ignored.",
    "Each end frame is checked for the point load directly over it plus half the distributed load.",
    "Leg thrust: the floor is taken as frictionless, so the spreader carries the whole horizontal thrust at the feet and the legs bend between the foot and the spreader.",
    "Across the beam the end frame acts as a triangle: the gusset and cleat carry the force at the top into the legs; the gusset screws take the shear and the moment from the beam top down to the screw group's centroid.",
    "Along the beam the horizontal force goes through the web to the stretcher and the spreaders; the legs bend as cantilevers from the spreader level to the floor. The overturning couple is taken in full both by the beam-to-cleat screws and by the stretcher-to-spreader screws, each in withdrawal (a conservative double count).",
    "Screw capacities: EN 1995-1-1 8.2.2 (Johansen, single shear, beta = 1, no rope effect) with effective diameters of 3.4 mm (5 mm screws) and 4.0 mm (6 mm screws) and f_u = 500 N/mm2, all conservative; plywood embedment taken as C24's (lower than birch plywood's). Withdrawal: EN 1995-1-1 8.7.2, threaded length in the pointside member only. Combined loading: EN 1995-1-1 8.7.3, (F_ax/R_ax)^2 + (F_v/R_v)^2.",
    "Stability: the empty sawhorse on a level floor tips about the outer faces of the legs; self-weight from mean densities (C24 420 kg/m3, plywood 12.2 kg/m2).",
    "The horizontal working forces are used for the strength checks and, with the distributed duty load in place, for a loaded tipping check. Pushing an empty sawhorse is a limit of use (tipping force divided by the safety factor), not a pass or fail check.",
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


def shear_capacity(item, t1, t2):
    d = SCREW_D_EF[item]
    fh = 0.082 * (1 - 0.01 * d) * C24["rho_k"]          # predrilled
    my = 0.3 * SCREW_FU * d ** 2.6
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    return {"FvRk": fvrk, "mode": mode, "FvRd": KMOD["short"] * fvrk / GAMMA_M["connection"],
            "t1": t1, "t2": t2}


def withdrawal_capacity(item, lef):
    """EN 1995-1-1 eq. (8.38)-(8.40), screw axis at 90 degrees to the grain."""
    d = SCREW_D[item]
    fax = 0.52 * d ** -0.5 * lef ** -0.1 * C24["rho_k"] ** 0.8
    kd = min(d / 8.0, 1.0)
    rk = fax * d * lef * kd
    return {"FaxRk": rk, "FaxRd": KMOD["short"] * rk / GAMMA_M["connection"], "lef": lef}


def group_force(points, moment, shear):
    n = len(points)
    cy = sum(p[0] for p in points) / n
    cz = sum(p[1] for p in points) / n
    r2 = [(p[0] - cy) ** 2 + (p[1] - cz) ** 2 for p in points]
    return moment * math.sqrt(max(r2)) / sum(r2) + shear / n, (cy, cz)


def check(cid, title, action, resistance, unit, notes=""):
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}


def kc(length, i):
    lam_rel = length / i / math.pi * math.sqrt(C24["fc0k"] / C24["E005"])
    k = 0.5 * (1 + 0.2 * (lam_rel - 0.3) + lam_rel ** 2)
    return min(1.0, 1 / (k + math.sqrt(k * k - lam_rel ** 2)))


def run(geo):
    p, d = geo["p"], geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    a = math.radians(p["splay_deg"])
    res = {"checks": [], "predictions": {}, "stability": {}, "screws": {}, "assumptions": ASSUMPTIONS}
    C = res["checks"]
    E, kh = C24["E0mean"], _kh(h)
    fmd_med = KMOD["medium"] * C24["fmk"] * kh / GAMMA_M["timber"]
    fmd_sh = KMOD["short"] * C24["fmk"] * kh / GAMMA_M["timber"]
    Q = d["distributed_load_kg"] * G
    P = d["point_load_kg"] * G

    # ---- beam
    s = geo["beam_span"]
    I = t * h ** 3 / 12
    W = t * h ** 2 / 6
    C.append(check("BEAM-UDL", "Beam: bending under the distributed duty load",
                   GAMMA_Q * Q * s / 8 / W, fmd_med, "N/mm2", "span %.0f mm" % s))
    du = 5 * Q * s ** 3 / (384 * E * I)
    C.append(check("BEAM-UDL-SLS", "Beam: deflection under the distributed duty load (limit span/200)",
                   du, s / 200, "mm"))
    C.append(check("BEAM-POINT", "Beam: bending under the point duty load at midspan",
                   GAMMA_Q * P * s / 4 / W, fmd_sh, "N/mm2"))
    hk = h - geo["raw"]["fixing"]["steel_free_depth"]
    C.append(check("BEAM-KERFED", "Beam cut down to the steel-free depth: bending under the point load at a saw kerf",
                   GAMMA_Q * P * s / 4 / (t * hk ** 2 / 6), KMOD["short"] * C24["fmk"] * _kh(hk) / GAMMA_M["timber"],
                   "N/mm2", "section %s x %s" % (t, hk)))
    dp = P * s ** 3 / (48 * E * I)
    res["predictions"]["beam_point_deflection_mm"] = dp
    res["predictions"]["beam_udl_deflection_mm"] = du
    V = GAMMA_Q * (P + Q / 2)
    C.append(check("BEAM-SHEAR", "Beam: shear with the point load next to an end frame",
                   1.5 * V / (KCR * t * h), KMOD["short"] * C24["fvk"] / GAMMA_M["timber"], "N/mm2"))

    # ---- bearing on the cleat (compression perpendicular to the grain)
    fc90d = KC90 * KMOD["short"] * C24["fc90k"] / GAMMA_M["timber"]
    a_beam = min(t + 60, geo["cleat_length"]) * h                     # beam on cleat, +30 mm each side along the cleat's grain
    a_leg = t * h / math.cos(a)                                       # one leg top under the cleat
    sig = max(V / a_beam, V / 2 / a_leg)
    C.append(check("BEARING", "Cleat: bearing of the beam on it and of it on the leg tops", sig, fc90d, "N/mm2"))

    # ---- legs under the end-frame load, with the thrust at the feet
    Vleg = V / 2
    N = Vleg / math.cos(a)
    Hf = Vleg * math.tan(a)
    z_s = geo["spreader_centre_z"]
    M = Hf * z_s
    i_weak, i_strong = t / math.sqrt(12), h / math.sqrt(12)
    kcw = kc(geo["leg_length"], i_weak)
    kcs = kc(z_s / math.cos(a), i_strong)
    fc0d = KMOD["short"] * C24["fc0k"] / GAMMA_M["timber"]
    u = N / (t * h) / (min(kcw, kcs) * fc0d) + M / (t * h ** 2 / 6) / fmd_sh
    C.append(check("LEG", "Leg: compression with bending from the foot thrust (interaction)", u, 1.0, "-",
                   "N %.0f N, thrust %.0f N, k_c %.2f" % (N, Hf, min(kcw, kcs))))

    # ---- spreader screws carry the thrust
    sp = shear_capacity("S5x70", geo["spreader_screw_t1"], geo["spreader_screw_t2"])
    res["screws"]["S5x70 spreader to leg"] = sp
    C.append(check("SPREADER-SCREWS", "Spreader to leg: thrust at the foot on %d screws 5 x 70" % geo["spreader_screws_per_leg"],
                   Hf / geo["spreader_screws_per_leg"], sp["FvRd"], "N", "mode %s" % sp["mode"]))

    # ---- across the beam: gusset screws
    Fw = GAMMA_Q * d["horizontal_force_width_N"] / 2                  # per end frame
    gs = shear_capacity("S5x45", PLY["t_min"], geo["panel_screw_t2"])
    res["screws"]["S5x45 plywood to timber"] = gs
    pts = geo["gusset_leg_screws"]
    f_max, (cy, cz) = group_force(pts, 0.0, 0.0)
    moment = Fw * (p["height"] - cz)
    f_max, _ = group_force(pts, moment, Fw)
    C.append(check("GUSSET-SCREWS", "Gusset to legs: across-beam force at the top (%d screws 5 x 45)" % len(pts),
                   f_max, gs["FvRd"], "N"))
    leg_n = Fw / (2 * math.sin(a))
    res["predictions"]["leg_axial_from_across_force_N"] = leg_n

    # ---- along the beam: web, its screws, stretcher screws, legs
    Fl = GAMMA_Q * d["horizontal_force_length_N"]
    tau = Fl / (PLY["t_min"] * geo["web_depth"])
    C.append(check("WEB-SHEAR", "Web: shear under the along-beam force (rolling shear value, conservative)",
                   tau, KMOD["short"] * PLY["fr"] / GAMMA_M["plywood"], "N/mm2"))
    n_row = geo["web_screws_per_row"]
    C.append(check("WEB-SCREWS", "Web to beam and to stretcher: along-beam force on %d screws per row" % n_row,
                   Fl / n_row, gs["FvRd"], "N"))
    lever = p["height"] - geo["stretcher_bottom_z"]
    dV = Fl * lever / geo["frame_screw_spacing"]
    bc_v = shear_capacity("S5x70", geo["beam_screw_t1"], geo["beam_screw_t2"])
    bc_ax = withdrawal_capacity("S5x70", geo["beam_screw_t2"])
    res["screws"]["S5x70 cleat to beam"] = dict(bc_v, **bc_ax)
    nb = geo["beam_screws_per_cleat"]
    u = (dV / nb / bc_ax["FaxRd"]) ** 2 + (Fw / nb / bc_v["FvRd"]) ** 2
    C.append(check("BEAM-SCREWS", "Cleat to beam: uplift from the along-beam force with the across force (%d screws 5 x 70 per cleat)" % nb,
                   u, 1.0, "-", "uplift %.0f N per cleat" % dV))
    ss_v = shear_capacity("S6x100", geo["stretcher_screw_t1"], geo["stretcher_screw_t2"])
    ss_ax = withdrawal_capacity("S6x100", geo["stretcher_screw_t2"])
    res["screws"]["S6x100 spreader to stretcher"] = dict(ss_v, **ss_ax)
    u = (dV / ss_ax["FaxRd"]) ** 2 + (Fl / 2 / ss_v["FvRd"]) ** 2
    C.append(check("STRETCHER-SCREW", "Spreader to stretcher: uplift and shear on 1 screw 6 x 100 per end", u, 1.0, "-"))
    Ml = Fl / 4 * z_s
    C.append(check("LEG-ALONG", "Legs: bending about the thin axis from the along-beam force",
                   Ml / (h * t ** 2 / 6), fmd_sh, "N/mm2"))

    # ---- stability
    Wself = geo["mass_kg"] * G
    b_w = geo["foot_half_spread"]
    b_l = p["beam_length"] / 2 - p["beam_overhang"]
    H = p["height"]
    sf = d["tipping_safety_factor"]
    st = res["stability"]
    st["width"] = {"tipping_force_N": Wself * b_w / H}
    st["length"] = {"tipping_force_N": Wself * b_l / H}
    for k in ("width", "length"):
        st[k]["operating_limit_N"] = st[k]["tipping_force_N"] / sf
    st["end_point_N"] = Wself * b_l / p["beam_overhang"]
    st["loaded_width_N"] = (Wself + Q) * b_w / H
    C.append(check("TIP-END", "Stability: %s kg on the end of the beam, empty sawhorse, factor %s" % (
        d["end_point_load_kg"], sf), sf * d["end_point_load_kg"] * G, st["end_point_N"], "N"))
    C.append(check("TIP-LOADED", "Stability: across-beam working force with the distributed duty load in place, factor %s" % sf,
                   sf * d["horizontal_force_width_N"], st["loaded_width_N"], "N"))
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
        print("%-16s %6.2f  %s" % (c["id"], c["utilisation"], "pass" if c["pass"] else "FAIL"))
