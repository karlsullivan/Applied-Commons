#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-WB revision B.

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.  Run on its own to print the results:

    python3 engineering/calculations/calc.py

Methods: the AC calculation library (accalc), copied beside this file; its
version is named in the manifest.  Limit states after EN 1995-1-1 (Eurocode 5).
Material values: C24 from EN 338:2016 Table 1; birch plywood from the Metsä
Wood formwork technical data (weaker direction).  Assumptions are listed in
ASSUMPTIONS and copied into results.md.  These are digital checks only: they
do not replace the physical tests in commissioning/acceptance-tests.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import accalc  # noqa: E402
from accalc.fasteners import design, embedding_nail, johansen_timber, k_ser, yield_moment, FU_SCREW  # noqa: E402
from accalc.report import check  # noqa: E402
from accalc.statics import tipping_force  # noqa: E402
from accalc.timber import (C24, GAMMA_M, GAMMA_Q, KMOD, PLY_FORM_18 as PLY, compression_bending, fm_d, kc,  # noqa: E402
                           rect, simple_beam)

G = 9.81
CALC_LIBRARY = accalc.VERSION

# Rotho Blaas HBS 5 x 90 (code HBS590), ETA-11/0030 issued 2022-01-18, section 3: the outer thread
# diameter is the effective diameter for lateral load, M_y,k 5.4 Nm. Thread length from the HBS data sheet.
ETA_REF = "ETA-11/0030 (Rotho Blaas HBS), issued 2022-01-18"
HBS590 = {"code": "HBS590", "d": 5.0, "length": 90.0, "My": 5400.0, "b": 45.0}
# Generic 5 mm wood screws without an ETA (top and shelf): two thirds of d as the effective diameter,
# the ratio revision A took for its 6 mm screws (4.0 mm).
PANEL_D_EF = 3.3

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5; the distributed load is medium-term, the point load and horizontal forces short-term. RACK-LEG and RACK-JOINT add the full vertical and horizontal duties together, which errs high.",
    "Service class 2 (sheltered, unheated building, not outdoors); plywood must then be EN 636-2 or EN 636-3.",
    "Plywood is checked in its weaker (crosswise) direction, so face-grain orientation does not matter for the check.",
    "The top spans between the centrelines of the long rails as a simply supported plate strip; a point load acts on an effective width of patch + span/2 (a simplified plate assumption, checked physically by test T4).",
    "Each long rail is checked for half the distributed load and, separately, the whole point load at midspan, simply supported between leg centrelines; each short rail for the whole point load at midspan.",
    "One leg is checked for half the distributed load plus the whole point load, pinned at both ends over its full length.",
    "Rail joints and braces use Rotho Blaas HBS 5 x 90 structural screws (%s): lateral capacity by EN 1995-1-1 8.2.2 (Johansen, beta = 1, no rope effect) with d = 5.0 mm and the ETA's M_y,k = 5.4 Nm, predrilled, 45 mm through the rail or brace and 45 mm into the leg. Every joint is taken as a pin: no screw group resists a moment." % ETA_REF,
    "The two laminae of a leg, glued and screwed, act as one 95 x 90 mm section, also for screw edge distances across the glue line.",
    "Racking: the top is a diaphragm screwed to every upper rail. Along the length, the back frame's brace takes the whole force; the front frame is open and unbraced. A force at the front edge also twists the top, and the two end frames resist the twist as a couple. Across the width the end frames take the force; with it at one end of the top, the nearer end frame takes F (Lf - t/2 + overhang) / (Lf - t).",
    "Braces carry axial force only. The leg at a brace's foot carries the force to the floor in bending, bounded by the whole force at the foot times the height of the brace screws; a rail joint carries at most the whole force of its frame along the rail.",
    "Top screws are generic 5 mm wood screws without an ETA: effective diameter %.1f mm (two thirds of d, as revision A took for its 6 mm screws), f_u %.0f N/mm2, plywood embedment taken as C24's." % (PANEL_D_EF, FU_SCREW),
    "Stability: the bench stands on its four legs on a level floor and tips about the outer faces of the legs; self-weight and centre of mass from the parts at mean densities (C24 420 kg/m3, plywood 12.2 kg/m2).",
    "Stability requirement: EN 527-2:2016, 4.3 (test method EN 1730:2012, 7.2): a vertical force on the edge must not overturn the empty table. It is applied here at the very edge of the top, on the side nearer the centre of mass, which is harder than any point inside it.",
    "The horizontal working forces are used for the strength and racking checks. Pushing at the top is a stated limit of use (tipping force divided by the safety factor), not a pass or fail check.",
]


def run(geo):
    """Return the calculation results for the geometry from tools/build.py."""
    p = geo["p"]
    d = geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    sc = d["service_class"]
    km_m, km_s = KMOD[sc]["medium"], KMOD[sc]["short"]
    res = {"checks": [], "predictions": {}, "stability": {}, "assumptions": ASSUMPTIONS, "library": CALC_LIBRARY}
    C = res["checks"]

    # ---- top, distributed load (plate strip 1 m wide)
    s_top = geo["top_span"]
    q = d["distributed_load_kg"] * G / (p["length"] * p["width"])        # N/mm2
    b = 1000.0
    tmin = PLY["t_min"]
    strip = rect(b, tmin)
    beam = simple_beam(s_top, PLY["E"], strip["I"], Q=q * b * s_top)
    C.append(check("TOP-UDL", "Top: bending under the distributed duty load", GAMMA_Q * beam["M_udl"] / strip["W"],
                   km_m * PLY["fm"] / GAMMA_M["plywood"], "N/mm2"))
    res["predictions"]["top_udl_deflection_mm"] = beam["w_udl"]
    C.append(check("TOP-UDL-SLS", "Top: deflection under the distributed duty load (limit span/200)",
                   beam["w_udl"], s_top / 200, "mm"))

    # ---- top, point load on a patch
    a = d["point_load_patch"]
    P = d["point_load_kg"] * G
    b_ef = min(a + s_top / 2, p["length"])
    patch = rect(b_ef, tmin)
    beam = simple_beam(s_top, PLY["E"], patch["I"], P=P)
    C.append(check("TOP-POINT", "Top: bending under the point duty load at mid-depth", GAMMA_Q * beam["M_point"] / patch["W"],
                   km_s * PLY["fm"] / GAMMA_M["plywood"], "N/mm2", "effective width %.0f mm" % b_ef))
    tau = 1.5 * (GAMMA_Q * P / 2) / (b_ef * tmin)
    C.append(check("TOP-SHEAR", "Top: rolling (planar) shear under the point load", tau,
                   km_s * PLY["fr"] / GAMMA_M["plywood"], "N/mm2"))
    res["predictions"]["top_point_deflection_mm"] = beam["w_point"]
    C.append(check("TOP-POINT-SLS", "Top: deflection under the point duty load (limit span/150)",
                   beam["w_point"], s_top / 150, "mm"))

    # ---- rails
    rail = rect(t, h)
    f_md = fm_d(C24, km_s, h)
    s_r = geo["long_rail_span"]
    beam = simple_beam(s_r, C24["E0mean"], rail["I"], Q=d["distributed_load_kg"] * G / 2, P=P)
    C.append(check("RAIL-LONG", "Long rail: bending, worse of half the distributed load and the point load",
                   GAMMA_Q * max(beam["M_udl"], beam["M_point"]) / rail["W"], f_md, "N/mm2"))
    res["predictions"]["long_rail_point_deflection_mm"] = beam["w_point"]
    C.append(check("RAIL-LONG-SLS", "Long rail: deflection under the point load (limit span/300)",
                   beam["w_point"], s_r / 300, "mm"))
    s_s = geo["short_rail_span"]
    beam = simple_beam(s_s, C24["E0mean"], rail["I"], P=P)
    C.append(check("RAIL-SHORT", "Short rail: bending under the point load at midspan", GAMMA_Q * beam["M_point"] / rail["W"],
                   f_md, "N/mm2"))
    res["predictions"]["short_rail_point_deflection_mm"] = beam["w_point"]
    C.append(check("RAIL-SHORT-SLS", "Short rail: deflection under the point load (limit span/300)",
                   beam["w_point"], s_s / 300, "mm"))

    # ---- leg
    lx, ly = geo["leg_x"], geo["leg_y"]
    A = lx * ly
    N = GAMMA_Q * G * (d["distributed_load_kg"] / 2 + d["point_load_kg"])
    k_c = kc(geo["leg_length"], min(lx, ly) / math.sqrt(12), C24)
    fc_d = km_s * C24["fc0k"] / GAMMA_M["timber"]
    C.append(check("LEG", "Leg: compression with buckling (EN 1995-1-1 6.3.2)", N / A, k_c * fc_d, "N/mm2",
                   "k_c %.2f" % k_c))

    # ---- rail-to-leg joints: 2 screws HBS 5 x 90 each
    # HBS 5 x 90: 45 mm through the rail or brace, 45 mm into the leg
    fh = embedding_nail(HBS590["d"], C24["rho_k"], True)
    rk, mode = johansen_timber(45.0, HBS590["length"] - 45.0, HBS590["d"], fh, HBS590["My"])
    cap = {"d": HBS590["d"], "fh": fh, "My": HBS590["My"], "FvRk": rk, "mode": mode,
           "FvRd": design(rk, km_s, GAMMA_M["connection"])}
    res["screw"] = cap
    n_j = geo["screws_per_rail_joint"]
    v_vert = GAMMA_Q * P / n_j
    C.append(check("JOINT-VERT", "Rail-leg joint: point load next to one joint, on %d screws HBS 5 x 90" % n_j,
                   v_vert, cap["FvRd"], "N per screw"))

    # ---- racking: braces, legs, joints and the top's screws
    F_L = GAMMA_Q * d["horizontal_force_length_N"]
    F_W = GAMMA_Q * d["horizontal_force_width_N"]
    R_back = F_L
    R_end = max(F_L * geo["twist_arm"] / geo["end_frame_spacing"], F_W * geo["end_load_arm"] / geo["end_frame_spacing"])
    res["racking"] = {"back_frame_N": R_back, "end_frame_N": R_end}
    worst_leg, worst_joint = 0.0, 0.0
    for key, R, br in (("BACK", R_back, geo["brace_back"]), ("END", R_end, geo["brace_end"])):
        Nb = R / math.cos(br["angle"])
        nb = br["screws_per_end"]
        C.append(check("RACK-BRACE-" + key, "%s brace: axial force %.0f N on the %d screws HBS 5 x 90 at one end" % (
            br["name"], Nb, nb), Nb / nb, cap["FvRd"], "N per screw"))
        if key == "BACK":
            k_b = kc(br["buckling_length"], t / math.sqrt(12), C24)
            C.append(check("RACK-BRACE-BUCKLE", "Back brace in compression, buckling out of the frame (%.0f mm between its screws)" % (
                br["buckling_length"]), Nb / (t * h), k_b * fc_d, "N/mm2", "k_c %.2f" % k_b))
        depth, width = br["leg_depth"], br["leg_width"]
        sec = rect(width, depth)
        u = compression_bending(N / A, k_c, fc_d, R * br["node_z"] / sec["W"], fm_d(C24, km_s, depth))
        worst_leg = max(worst_leg, u)
        h_j = R / n_j
        worst_joint = max(worst_joint, math.hypot(v_vert, h_j))
    C.append(check("RACK-LEG", "Leg at a brace's foot: compression with bending from the whole horizontal force at the foot",
                   worst_leg, 1.0, "-", "EN 1995-1-1 eq. (6.23)"))
    C.append(check("RACK-JOINT", "Rail-leg joint at a braced leg: the frame's horizontal force with the point load, per screw",
                   worst_joint, cap["FvRd"], "N per screw"))
    d_ef = PANEL_D_EF
    pk, pmode = johansen_timber(PLY["t_min"], 45.0 - p["top_thickness"], d_ef, embedding_nail(d_ef, C24["rho_k"], True),
                                yield_moment(d_ef, FU_SCREW))
    p_rd = design(pk, km_s, GAMMA_M["connection"])
    res["panel_screw"] = {"d_ef": d_ef, "FvRk": pk, "mode": pmode, "FvRd": p_rd}
    f_top = max(F_L / geo["top_screws_back_rail"], R_end / geo["top_screws_short_rail"])
    C.append(check("RACK-TOP-SCREWS", "Top to rails: the racking force on the screws along one rail", f_top, p_rd,
                   "N per screw", "%d screws on the back rail, %d on a short rail" % (
                       geo["top_screws_back_rail"], geo["top_screws_short_rail"])))
    # sway prediction for test T5 (unfactored push along the length)
    br = geo["brace_back"]
    Fk = d["horizontal_force_length_N"]
    Nk = Fk / math.cos(br["angle"])
    ks = k_ser(C24["rho_mean"], HBS590["d"])
    slip = Nk / (br["screws_per_end"] * ks) * 2 + Nk * br["length"] / (C24["E0mean"] * t * h)
    res["predictions"]["sway_length_mm"] = slip / math.cos(br["angle"]) + Fk / (n_j * ks)

    # ---- stability
    W = geo["mass_kg"] * G
    H = p["height"]
    st = res["stability"]
    sf = d["tipping_safety_factor"]
    for key, arm, F in (("width", geo["tip_arm_width"], d["horizontal_force_width_N"]),
                        ("length", geo["tip_arm_length"], d["horizontal_force_length_N"])):
        f_tip = tipping_force(W, arm, H)
        st[key] = {"tipping_force_N": f_tip, "duty_N": F, "operating_limit_N": f_tip / sf}
    p_edge = W * geo["tip_arm_width"] / geo["edge_arm"]
    st["edge_point_N"] = p_edge
    C.append(check("TIP-EDGE", "Stability: vertical force on the edge of the top, empty bench (EN 527-2:2016, 4.3)",
                   d["edge_vertical_force_N"], p_edge, "N"))
    res["all_pass"] = all(c["pass"] for c in C)
    res["strength_pass"] = all(c["pass"] for c in C if not c["id"].startswith("TIP"))
    return res


def _main():
    pack = os.path.abspath(os.path.join(HERE, "..", ".."))
    sys.path.insert(0, os.path.join(pack, "tools"))
    import build  # noqa: E402
    geo = build.geometry(build.load_parameters(pack))
    r = run(geo)
    for c in r["checks"]:
        print("%-18s %-5s %8.3f / %8.3f %-12s util %.2f  %s" % (
            c["id"], "ok" if c["pass"] else "FAIL", c["action"], c["resistance"], c["unit"], c["utilisation"], c["notes"]))


if __name__ == "__main__":
    _main()
