#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-WB.

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.  Run on its own to print the results:

    python3 engineering/calculations/calc.py

Method: limit states after EN 1995-1-1 (Eurocode 5), simplified for a
workbench.  Material values: C24 from EN 338:2016 Table 1; birch plywood from
the Metsä Wood formwork technical data (18 mm, standard lay-up, EN 789
values), weaker direction used throughout.  Assumptions are listed in
ASSUMPTIONS and copied into results.md.  These are digital checks only: they
do not replace the physical tests in commissioning/acceptance-tests.md.
"""
import math
import os
import sys

G = 9.81

# EN 338:2016 Table 1, strength class C24 (N/mm2, kg/m3)
C24 = {"fmk": 24.0, "fc0k": 21.0, "fvk": 4.0, "E0mean": 11000.0,
       "E005": 7400.0, "rho_k": 350.0, "rho_mean": 420.0}

# Metsä Wood plywood for concrete formwork, technical data, p.3,
# "Metsä Wood Form and FormPLUS, standard lay-up", 18 mm (min 17.1 mm).
# EN 789 values at 12 % moisture content.  Weaker (crosswise) values used.
PLY = {"fm": 34.1, "E": 7452.0, "fr": 2.34, "t_min": 17.1,
       "mass_m2": 12.2}

KMOD = {"medium": 0.8, "short": 0.9}   # EN 1995-1-1 Table 3.1, service class 1 or 2
GAMMA_M = {"timber": 1.3, "plywood": 1.2, "connection": 1.3}  # EN 1995-1-1 Table 2.3
GAMMA_Q = 1.5                           # EN 1990, variable action

# Screw model for lateral capacity (EN 1995-1-1 8.2.2 and 8.7.1)
SCREW_D_EF = 4.0      # mm, effective diameter of a 6.0 mm screw: conservative
SCREW_FU = 500.0      # N/mm2, conservative tensile strength of the wire
PREDRILLED = True

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5; the distributed load is medium-term, the point load and horizontal forces short-term.",
    "Service class 2 (sheltered, unheated building, not outdoors); plywood must then be EN 636-2 or EN 636-3.",
    "Plywood is checked in its weaker (crosswise) direction, so face-grain orientation does not matter for the check.",
    "The top spans between the centrelines of the long rails as a simply supported plate strip; a point load acts on an effective width of patch + span/2 (a simplified plate assumption, checked physically by test T4).",
    "Each long rail is checked for half the distributed load and, separately, the whole point load at midspan, simply supported between leg centrelines.",
    "One leg is checked for half the distributed load plus the whole point load, pinned at both ends over its full length.",
    "Screw lateral capacity uses an effective diameter of 4.0 mm and f_u = 500 N/mm2 (both conservative for 6.0 mm wood screws), predrilled, no rope effect.",
    "Racking: the top and shelf act as stiff diaphragms; the horizontal force is shared equally by the four legs; joint moments assume double curvature between the rings plus the leg stub below the lower ring.",
    "Stability: the bench stands on its four legs on a level floor and tips about the outer faces of the legs; self-weight from mean densities (C24 420 kg/m3, plywood 12.2 kg/m2).",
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


def screw_capacity(t1, t2):
    d = SCREW_D_EF
    fh = 0.082 * (1 - 0.01 * d) * C24["rho_k"] if PREDRILLED else 0.082 * C24["rho_k"] * d ** -0.3
    my = 0.3 * SCREW_FU * d ** 2.6
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    fvrd = KMOD["short"] * fvrk / GAMMA_M["connection"]
    return {"fh": fh, "my": my, "FvRk": fvrk, "mode": mode, "FvRd": fvrd}


def group_force(screws, moment, shear):
    """Largest screw force in a group from an in-plane moment and a shear."""
    n = len(screws)
    cx = sum(p[0] for p in screws) / n
    cz = sum(p[1] for p in screws) / n
    r2 = [(p[0] - cx) ** 2 + (p[1] - cz) ** 2 for p in screws]
    sum_r2 = sum(r2)
    r_max = math.sqrt(max(r2))
    f_m = moment * r_max / sum_r2 if sum_r2 > 0 else float("inf")
    return f_m + shear / n


def check(cid, title, action, resistance, unit, notes=""):
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}


def run(geo):
    """Return the calculation results for the geometry from tools/build.py."""
    p = geo["p"]
    d = geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    tt = p["top_thickness"]
    res = {"checks": [], "predictions": {}, "stability": {}, "assumptions": ASSUMPTIONS}
    C = res["checks"]

    # ---- top, distributed load (plate strip 1 m wide)
    s_top = geo["top_span"]
    q = d["distributed_load_kg"] * G / (p["length"] * p["width"])        # N/mm2
    b = 1000.0
    tmin = PLY["t_min"]
    I_b = b * tmin ** 3 / 12
    Z_b = b * tmin ** 2 / 6
    M = GAMMA_Q * q * b * s_top ** 2 / 8
    f_d = KMOD["medium"] * PLY["fm"] / GAMMA_M["plywood"]
    C.append(check("TOP-UDL", "Top: bending under the distributed duty load", M / Z_b, f_d, "N/mm2"))
    defl_udl = 5 * q * b * s_top ** 4 / (384 * PLY["E"] * I_b)
    res["predictions"]["top_udl_deflection_mm"] = defl_udl
    C.append(check("TOP-UDL-SLS", "Top: deflection under the distributed duty load (limit span/200)",
                   defl_udl, s_top / 200, "mm"))

    # ---- top, point load on a patch
    a = d["point_load_patch"]
    P = d["point_load_kg"] * G
    b_ef = min(a + s_top / 2, p["length"])
    I_p = b_ef * tmin ** 3 / 12
    Z_p = b_ef * tmin ** 2 / 6
    M = GAMMA_Q * P * s_top / 4
    f_d = KMOD["short"] * PLY["fm"] / GAMMA_M["plywood"]
    C.append(check("TOP-POINT", "Top: bending under the point duty load at mid-depth", M / Z_p, f_d, "N/mm2",
                   "effective width %.0f mm" % b_ef))
    tau = 1.5 * (GAMMA_Q * P / 2) / (b_ef * tmin)
    C.append(check("TOP-SHEAR", "Top: rolling (planar) shear under the point load", tau,
                   KMOD["short"] * PLY["fr"] / GAMMA_M["plywood"], "N/mm2"))
    defl_p = P * s_top ** 3 / (48 * PLY["E"] * I_p)
    res["predictions"]["top_point_deflection_mm"] = defl_p
    C.append(check("TOP-POINT-SLS", "Top: deflection under the point duty load (limit span/150)",
                   defl_p, s_top / 150, "mm"))

    # ---- long rail
    s_r = geo["long_rail_span"]
    I_r = t * h ** 3 / 12
    Z_r = t * h ** 2 / 6
    w = GAMMA_Q * d["distributed_load_kg"] * G / 2 / s_r            # N/mm
    M_udl = w * s_r ** 2 / 8
    M_pt = GAMMA_Q * P * s_r / 4
    f_md = KMOD["short"] * _kh(h) * C24["fmk"] / GAMMA_M["timber"]
    C.append(check("RAIL-LONG", "Long rail: bending, worse of half the distributed load and the point load",
                   max(M_udl, M_pt) / Z_r, f_md, "N/mm2"))
    defl_r = P * s_r ** 3 / (48 * C24["E0mean"] * I_r)
    res["predictions"]["long_rail_point_deflection_mm"] = defl_r
    C.append(check("RAIL-LONG-SLS", "Long rail: deflection under the point load (limit span/300)",
                   defl_r, s_r / 300, "mm"))

    # ---- short rail
    s_s = geo["short_rail_span"]
    M_s = GAMMA_Q * P * s_s / 4
    C.append(check("RAIL-SHORT", "Short rail: bending under the point load at midspan", M_s / Z_r, f_md, "N/mm2"))

    # ---- leg
    lx, ly = geo["leg_x"], geo["leg_y"]
    A = lx * ly
    N = GAMMA_Q * G * (d["distributed_load_kg"] / 2 + d["point_load_kg"])
    lam = geo["leg_length"] * math.sqrt(12) / min(lx, ly)
    lam_rel = lam / math.pi * math.sqrt(C24["fc0k"] / C24["E005"])
    k = 0.5 * (1 + 0.2 * (lam_rel - 0.3) + lam_rel ** 2)
    kc = min(1.0, 1 / (k + math.sqrt(k * k - lam_rel ** 2)))
    fc_d = KMOD["short"] * C24["fc0k"] / GAMMA_M["timber"]
    C.append(check("LEG", "Leg: compression with buckling (EN 1995-1-1 6.3.2)", N / A, kc * fc_d, "N/mm2",
                   "k_c %.2f" % kc))

    # ---- rail-to-leg screws
    cap = screw_capacity(t, geo["screw_long"]["length"] - t)
    res["screw"] = cap
    longs = [(sx, sz) for sx, sz in geo["joint_long_screws"]]
    shorts = [(sy, sz) for sy, sz in geo["joint_short_screws"]]
    # vertical: whole point load at one end of a long rail
    V_vert = GAMMA_Q * P
    C.append(check("JOINT-VERT", "Rail-leg joint: point load next to one joint, shared by its screws",
                   V_vert / len(longs), cap["FvRd"], "N per screw"))
    # racking
    zu, zl = geo["upper_group_z"], geo["lower_group_z"]
    for key, F, grp, name in (("length", d["horizontal_force_length_N"], longs, "long rails"),
                              ("width", d["horizontal_force_width_N"], shorts, "short rails")):
        V = GAMMA_Q * F / 4
        M_up = V * (zu - zl) / 2
        M_lo = M_up + V * zl
        f_up = group_force(grp, M_up, V)
        f_lo = group_force(grp, M_lo, V)
        C.append(check("RACK-" + key.upper(), "Racking along the %s: worst screw at the lower joint of the %s" % (key, name),
                       max(f_up, f_lo), cap["FvRd"], "N per screw"))

    # ---- stability
    W = geo["mass_kg"] * G
    H = p["height"]
    st = res["stability"]
    sf = d["tipping_safety_factor"]
    for key, arm, F in (("width", geo["tip_arm_width"], d["horizontal_force_width_N"]),
                        ("length", geo["tip_arm_length"], d["horizontal_force_length_N"])):
        f_tip = W * arm / H
        need = sf * F
        ballast = max(0.0, (need * H / arm - W) / G)
        st[key] = {"tipping_force_N": f_tip, "required_N": need, "ballast_kg": ballast,
                   "operating_limit_N": f_tip / sf}
        C.append(check("TIP-" + key.upper(),
                       "Stability: horizontal force at the top across the %s, unfixed and empty (needs %.1f x duty)" % (key, sf),
                       need, f_tip, "N",
                       "fails unless fixed to a wall or ballasted with %.0f kg on the shelf" % ballast if f_tip < need else ""))
    # vertical load on the overhanging edge
    edge_arm = p["overhang_side"] + t
    p_edge = W * geo["tip_arm_width"] / edge_arm
    st["edge_point_N"] = p_edge
    st["edge_ballast_kg"] = max(0.0, (sf * P * edge_arm / geo["tip_arm_width"] - W) / G)
    C.append(check("TIP-EDGE", "Stability: vertical point load on the front edge, empty bench (needs %.1f x duty)" % sf,
                   sf * P, p_edge, "N"))
    res["all_pass"] = all(c["pass"] for c in C)
    res["passes_when_fixed"] = all(c["pass"] for c in C if not c["id"].startswith("TIP"))
    return res


def _main():
    here = os.path.dirname(os.path.abspath(__file__))
    pack = os.path.abspath(os.path.join(here, "..", ".."))
    sys.path.insert(0, os.path.join(pack, "tools"))
    import build  # noqa: E402
    geo = build.geometry(build.load_parameters(pack))
    r = run(geo)
    for c in r["checks"]:
        print("%-14s %-5s %8.3f / %8.3f %-12s util %.2f  %s" % (
            c["id"], "ok" if c["pass"] else "FAIL", c["action"], c["resistance"], c["unit"], c["utilisation"], c["notes"]))


if __name__ == "__main__":
    _main()
