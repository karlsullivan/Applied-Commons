#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-PB (propagation bench).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.

Method: limit states after EN 1995-1-1 (Eurocode 5), simplified for a bench.
Material values: C24 from EN 338:2016 Table 1 (C18 for the sensitivity run).
k_mod and k_def from EN 1995-1-1 Tables 3.1 and 3.2 for the service class in
the parameters (3 by default: a greenhouse bench is wetted daily). The screw
model is the one used for AC-BP-SH. Assumptions are listed in ASSUMPTIONS and
copied into results.md. Digital checks only: they do not replace the
physical tests in commissioning/acceptance-tests.md.
"""
import math

G = 9.81

# EN 338:2016 Table 1 (N/mm2, kg/m3)
C24 = {"name": "C24", "fmk": 24.0, "fc0k": 21.0, "fvk": 4.0, "E0mean": 11000.0, "E005": 7400.0, "rho_k": 350.0}
C18 = {"name": "C18", "fmk": 18.0, "fc0k": 18.0, "fvk": 3.4, "E0mean": 9000.0, "E005": 6000.0, "rho_k": 320.0}

KMOD = {2: {"medium": 0.8, "short": 0.9}, 3: {"medium": 0.65, "short": 0.7}}   # EN 1995-1-1 Table 3.1, solid timber
KDEF = {2: 0.8, 3: 2.0}                                                         # EN 1995-1-1 Table 3.2, solid timber
GAMMA_M = {"timber": 1.3, "connection": 1.3}
GAMMA_Q = 1.5
KCR = 0.67
SCREW_D_EF = 3.4      # effective diameter of a 5 mm screw, conservative (as AC-BP-SH)
SCREW_FU = 500.0      # N/mm2, conservative for A2 stainless wire

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5. The distributed load (wet trays standing for weeks) is medium-term; the point load and horizontal forces are short-term; where a short-term load acts with the distributed load, k_mod for short-term is used (EN 1995-1-1 3.1.3(2)).",
    "Service class from the parameters (3 by default): a propagation bench is watered daily and stands in air above 85 % RH for much of the season. k_def is applied to the whole distributed load (psi_2 = 1), which is conservative.",
    "Slats span between the long-rail centrelines, simply supported. The whole point load is put on one slat at mid-span (no sharing with the next slat).",
    "Each upper long rail carries half the top's distributed load and, separately, the whole point load; it is checked simply supported between the side-leg centrelines, and as a cantilever over the end (the end rails, which also carry the end slats, are ignored).",
    "The side leg takes the rail's reaction plus the whole point load, pinned at both ends over its full height, buckling about its thin axis (the rails' bracing is ignored).",
    "Along the bench the two side frames (side legs with upper and lower long rails) resist the horizontal force as portal frames, shared equally by the four side legs; feet are pinned; joint moments as AC-BP-WB (double curvature between the rails plus the leg below the lower rail).",
    "Across the bench each end frame takes half the horizontal force: the end slats' screws carry it from the deck into the upper end rail, the brace carries it to the lower end rail, and the end legs below the lower rail carry it to the floor as short cantilevers. The worst end-rail joint takes the brace's whole horizontal and vertical components plus the moment of half the force at the foot.",
    "The end-leg-to-side-leg tie screws locate the two legs at a corner; no load is assigned to them.",
    "Screw lateral capacity: EN 1995-1-1 8.2.2 (Johansen, single shear, beta = 1, no rope effect), effective diameter 3.4 mm, f_u = 500 N/mm2, predrilled. Set-out: spacing at least 5d, edge distance at least 3d and end distance at least 7d (EN 1995-1-1 Table 8.2 values for predrilled holes with the force direction least favourable for spacing and unloaded edges and ends); the 7d to 12d loaded-end and loaded-edge values of Table 8.2 are not met at every screw, and the design forces there are small: listed for the reviewer.",
    "Stability: the empty bench on a level floor tips about the outer faces of its legs; self-weight from the mean density of C24 (420 kg/m3), which understates the mass of treated timber delivered wet and is conservative for tipping.",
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


def screw_capacity(t1, t2, mat, kmod):
    d = SCREW_D_EF
    fh = 0.082 * (1 - 0.01 * d) * mat["rho_k"]
    my = 0.3 * SCREW_FU * d ** 2.6
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    return {"FvRk": fvrk, "mode": mode, "FvRd": kmod * fvrk / GAMMA_M["connection"], "kmod": kmod}


def group_force(points, moment, shear):
    n = len(points)
    cy = sum(p[0] for p in points) / n
    cz = sum(p[1] for p in points) / n
    r2 = [(p[0] - cy) ** 2 + (p[1] - cz) ** 2 for p in points]
    return moment * math.sqrt(max(r2)) / sum(r2) + shear / n


def check(cid, title, action, resistance, unit, notes=""):
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}


def kc(length, i, mat):
    lam_rel = length / i / math.pi * math.sqrt(mat["fc0k"] / mat["E005"])
    k = 0.5 * (1 + 0.2 * (lam_rel - 0.3) + lam_rel ** 2)
    return min(1.0, 1 / (k + math.sqrt(k * k - lam_rel ** 2)))


def _run(geo, mat):
    p, d = geo["p"], geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    L, W, H = p["length"], p["width"], p["height"]
    sc = d["service_class"]
    km, kdef = KMOD[sc], KDEF[sc]
    E = mat["E0mean"]
    C, pred = [], {}
    q = d["distributed_load_kg_m2"] * G * 1e-6          # N/mm2
    P = d["point_load_kg"] * G

    def fmd(dur, depth):
        return km[dur] * mat["fmk"] * _kh(depth) / GAMMA_M["timber"]
    fvd = km["short"] * mat["fvk"] / GAMMA_M["timber"]

    # ---- slats: 95 wide, 45 deep (laid flat)
    s = geo["slat_span"]
    w = q * geo["slat_pitch"]
    I_s, W_s = h * t ** 3 / 12, h * t ** 2 / 6
    C.append(check("SLAT-UDL", "Slat: bending under the distributed duty load", GAMMA_Q * w * s ** 2 / 8 / W_s,
                   fmd("medium", t), "N/mm2", "span %.0f mm" % s))
    C.append(check("SLAT-POINT", "Slat: bending under the point load at mid-span, with the distributed load",
                   GAMMA_Q * (P * s / 4 + w * s ** 2 / 8) / W_s, fmd("short", t), "N/mm2", "whole point load on one slat"))
    V = GAMMA_Q * (P + w * s / 2)
    C.append(check("SLAT-SHEAR", "Slat: shear with the point load next to a rail", 1.5 * V / (KCR * h * t), fvd, "N/mm2"))
    dp = P * s ** 3 / (48 * E * I_s)
    du = 5 * w * s ** 4 / (384 * E * I_s) * (1 + kdef)
    pred["slat_point_deflection_mm"] = dp
    C.append(check("SLAT-POINT-SLS", "Slat: deflection under the point load (limit span/150)", dp, s / 150, "mm"))
    C.append(check("SLAT-UDL-SLS", "Slat: final deflection under the distributed load, with creep (limit span/200)",
                   du, s / 200, "mm"))

    # ---- upper long rail: on edge
    sr, cr = geo["rail_span"], geo["rail_cantilever"]
    wr = q * W / 2
    I_r, W_r = t * h ** 3 / 12, t * h ** 2 / 6
    C.append(check("RAIL-UDL", "Upper long rail: bending under half the distributed load",
                   GAMMA_Q * wr * sr ** 2 / 8 / W_r, fmd("medium", h), "N/mm2", "span %.0f mm" % sr))
    C.append(check("RAIL-POINT", "Upper long rail: bending under the point load at mid-span, with the distributed load",
                   GAMMA_Q * (P * sr / 4 + wr * sr ** 2 / 8) / W_r, fmd("short", h), "N/mm2"))
    C.append(check("RAIL-CANT", "Upper long rail: bending over the end, point load at the end",
                   GAMMA_Q * (P * cr + wr * cr ** 2 / 2) / W_r, fmd("short", h), "N/mm2", "cantilever %.0f mm" % cr))
    Vr = GAMMA_Q * (P + wr * (sr / 2 + cr))
    C.append(check("RAIL-SHEAR", "Upper long rail: shear at a side leg", 1.5 * Vr / (KCR * t * h), fvd, "N/mm2"))
    dr = 5 * wr * sr ** 4 / (384 * E * I_r)
    pred["rail_udl_deflection_mm"] = dr
    pred["rail_udl_final_mm"] = dr * (1 + kdef)
    C.append(check("RAIL-UDL-SLS", "Upper long rail: final deflection under the distributed load, with creep (limit span/200)",
                   dr * (1 + kdef), sr / 200, "mm"))
    drp = P * sr ** 3 / (48 * E * I_r)
    pred["rail_point_deflection_mm"] = drp
    C.append(check("RAIL-POINT-SLS", "Upper long rail: deflection under the point load (limit span/300)",
                   drp, sr / 300, "mm"))

    # ---- end rail
    se = geo["end_rail_span"]
    C.append(check("END-RAIL", "Upper end rail: bending under the point load at mid-span",
                   GAMMA_Q * P * se / 4 / W_r, fmd("short", h), "N/mm2", "span %.0f mm" % se))

    # ---- side leg
    RA = wr * (sr / 2 + cr) + P
    N = GAMMA_Q * RA
    k_c = min(kc(geo["leg_length"], t / math.sqrt(12), mat), kc(geo["leg_length"], h / math.sqrt(12), mat))
    fc0d = km["short"] * mat["fc0k"] / GAMMA_M["timber"]
    C.append(check("LEG", "Side leg: compression with buckling about the thin axis", N / (t * h), k_c * fc0d, "N/mm2",
                   "N %.0f N, k_c %.2f" % (N, k_c)))

    # ---- screws
    cap = screw_capacity(geo["screw_t1"], geo["screw_t2"], mat, km["short"])
    leg_grp = geo["leg_groups"][0]
    end_grp = geo["end_groups"][0]
    n_v = len(leg_grp) + geo["joints_count"]["long rail to end leg"] // 4
    C.append(check("JOINT-VERT", "Upper long rail to its legs at a corner: the rail's reaction and the point load on %d screws (%d into the side leg, %d into the end leg)" % (
        n_v, len(leg_grp), n_v - len(leg_grp)), N / n_v, cap["FvRd"], "N per screw"))
    C.append(check("JOINT-END-VERT", "End rail to end leg: half the point load on %d screws" % len(end_grp),
                   GAMMA_Q * P / 2 / len(end_grp), cap["FvRd"], "N per screw"))
    # along the bench: portal frames
    Fl = GAMMA_Q * d["horizontal_force_length_N"]
    Vl = Fl / 4
    zu, zlc = geo["upper_group_z"], geo["lower_group_z"]
    m_up = Vl * (zu - zlc) / 2
    m_lo = m_up + Vl * zlc
    C.append(check("RACK-LENGTH", "Along the bench: worst screw at the lower joint of a side frame",
                   max(group_force(leg_grp, m_up, Vl), group_force(leg_grp, m_lo, Vl)), cap["FvRd"], "N per screw",
                   "joint moment %.0f Nmm" % m_lo))
    n_deck = geo["joints_count"]["slat to long rail"]
    C.append(check("DECK-ALONG", "Along the bench: the force from the slats into the long rails (%d screws)" % n_deck,
                   Fl / n_deck, cap["FvRd"], "N per screw"))
    # across the bench: braced end frames
    Fe = GAMMA_Q * d["horizontal_force_width_N"] / 2
    phi = geo["phi"]
    Nb = Fe / math.cos(phi)
    n_es = geo["joints_count"]["end slat to end rail"] // 2
    C.append(check("DECK-ACROSS", "Across the bench: deck to end frame through the end slat's %d screws" % n_es,
                   Fe / n_es, cap["FvRd"], "N per screw"))
    kb = kc(geo["brace_edge"], t / math.sqrt(12), mat)
    C.append(check("BRACE", "Brace: axial force with buckling about the thin axis", Nb / (t * h), kb * fc0d, "N/mm2",
                   "N %.0f N, angle %.1f deg" % (Nb, math.degrees(phi))))
    C.append(check("BRACE-SCREWS", "Brace to end rail: brace force on 2 screws", Nb / 2, cap["FvRd"], "N per screw"))
    res_force = math.hypot(Fe, Fe * math.tan(phi))
    m_foot = Fe / 2 * zlc
    C.append(check("RACK-WIDTH", "Across the bench: worst screw at a lower end-rail joint (brace force and foot moment)",
                   group_force(end_grp, m_foot, res_force), cap["FvRd"], "N per screw"))
    Mstub = Fe / 2 * zlc
    C.append(check("END-LEG-STUB", "End leg below the lower rail: bending from the foot reaction",
                   Mstub / (h * t ** 2 / 6), fmd("short", t), "N/mm2"))
    return C, pred, cap


def run(geo):
    d = geo["duty"]
    geo = dict(geo, joints_count={name: n for _, name, n in geo["joints"]})
    C, pred, cap = _run(geo, C24)
    p = geo["p"]
    # ---- stability (empty bench)
    Wself = geo["mass_kg"] * G
    H = p["height"]
    sf = d["tipping_safety_factor"]
    st = {}
    for key, arm in (("width", geo["tip_arm_width"]), ("length", geo["tip_arm_length"])):
        f = Wself * arm / H
        st[key] = {"tipping_force_N": f, "operating_limit_N": f / sf}
    st["edge_width_N"] = Wself * geo["tip_arm_width"] / geo["edge_arm_width"]
    st["edge_length_N"] = Wself * geo["tip_arm_length"] / geo["edge_arm_length"]
    C.append(check("TIP-WIDTH", "Stability: across-bench working force at the top, empty bench, factor %s" % sf,
                   sf * d["horizontal_force_width_N"], st["width"]["tipping_force_N"], "N"))
    C.append(check("TIP-LENGTH", "Stability: along-bench working force at the top, empty bench, factor %s" % sf,
                   sf * d["horizontal_force_length_N"], st["length"]["tipping_force_N"], "N"))
    C.append(check("TIP-EDGE", "Stability: %s kg pressed on the front edge, empty bench, factor %s" % (
        d["edge_point_load_kg"], sf), sf * d["edge_point_load_kg"] * G, st["edge_width_N"], "N"))
    C.append(check("TIP-END", "Stability: %s kg pressed on the end of the top, empty bench, factor %s" % (
        d["edge_point_load_kg"], sf), sf * d["edge_point_load_kg"] * G, st["edge_length_N"], "N"))
    c18, _, _ = _run(geo, C18)
    worst = max(c18, key=lambda c: c["utilisation"])
    res = {"checks": C, "predictions": pred, "stability": st, "screw": cap, "assumptions": ASSUMPTIONS,
           "kmod": KMOD[d["service_class"]], "kdef": KDEF[d["service_class"]],
           "total_distributed_kg": d["distributed_load_kg_m2"] * p["length"] * p["width"] / 1e6,
           "c18": {"max_util": worst["utilisation"], "governing": worst["id"],
                   "all_pass": all(c["pass"] for c in c18)}}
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
    r = run(geo)
    for c in r["checks"]:
        print("%-16s %6.2f  %s  %s" % (c["id"], c["utilisation"], "pass" if c["pass"] else "FAIL", c["notes"]))
    print("C18:", r["c18"])
