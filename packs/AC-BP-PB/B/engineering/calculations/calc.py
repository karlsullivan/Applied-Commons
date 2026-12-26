#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-PB revision B (propagation bench).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build. Run on its own to print the results:

    python3 engineering/calculations/calc.py

Methods: the AC calculation library (accalc), copied beside this file; its
version is named in the manifest. Limit states after EN 1995-1-1 (Eurocode 5),
simplified for a bench. Material values: C18 from EN 338:2016 Table 1 (C24 for
the sensitivity run). k_mod and k_def from EN 1995-1-1 Tables 3.1 and 3.2 for
the service class in the parameters (3 by default: a greenhouse bench is
wetted daily). Assumptions are listed in ASSUMPTIONS and copied into
results.md. Digital checks only: they do not replace the physical tests in
commissioning/acceptance-tests.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import accalc  # noqa: E402
from accalc.fasteners import FU_SCREW, design, embedding_nail, johansen_timber, yield_moment  # noqa: E402
from accalc.report import check  # noqa: E402
from accalc.statics import tipping_force  # noqa: E402
from accalc.timber import (C18, C24, GAMMA_M, GAMMA_Q, KCR, KDEF, KMOD, final_deflection, fm_d, kc, rect,  # noqa: E402
                           shear_stress, simple_beam)

G = 9.81
CALC_LIBRARY = accalc.VERSION
DESIGN, SENSITIVITY = C18, C24
# National-annex run: EN 1995-1-1 2.4.1 (gamma_M) and 6.1.7(2) (k_cr) are
# nationally determined, and the Estonian annex has not been read.
NA_GAMMA_M = 1.35     # the highest structural-timber value found (Danish annex)
NA_FV_EFF = 2.0       # k_cr * f_v,k limited to this (N/mm2)
SCREW_D_EF = 3.4      # effective diameter of a 5 mm A2 screw without an ETA, conservative

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5. The distributed load (wet trays standing for weeks) is medium-term; the point load and horizontal forces are short-term; where a short-term load acts with the distributed load, k_mod for short-term is used (EN 1995-1-1 3.1.3(2)).",
    "Service class from the parameters (3 by default): a propagation bench is watered daily and stands in air above 85 % RH for much of the season. k_def is applied to the whole distributed load (psi_2 = 1), which is conservative.",
    "Slats span between the long-rail centrelines, simply supported. The whole point load is put on one slat at mid-span (no sharing with the next slat).",
    "Each upper long rail carries half the top's distributed load and, separately, the whole point load; it is checked simply supported between the side-leg centrelines, and as a cantilever over the end (the end rails, which also carry the end slats, are ignored).",
    "The side leg takes the rail's reaction plus the whole point load, pinned at both ends over its full height, buckling about its thin axis (the rails' bracing is ignored).",
    "Along the bench each side frame takes half the horizontal force through one brace between the long rails, lapped on both side legs and fixed with one screw at each end. The upper long rail takes the force from the deck into one side leg; the brace takes it to the other side leg at mid-height; that leg carries it to the floor. Conservatively one corner's upper rail-to-leg screws take the whole half force, with the gravity load at the same time; each leg is checked in bending over the larger of foot-to-brace and brace-to-rail. Feet are pinned. No portal action is counted.",
    "Across the bench each end frame takes half the horizontal force: the end slat's screws carry it from the deck into the upper end rail, the rail carries it into one end leg, the brace (between the end rails, lapped on both end legs, one screw at each end) carries it to the other end leg at mid-height, and that leg carries it to the floor. The braces put no vertical force into any rail, so no leg top is a loaded end.",
    "The end-leg-to-side-leg tie screws locate the two legs at a corner; no load is assigned to them.",
    "Screw lateral capacity: EN 1995-1-1 8.2.2 (Johansen, single shear, beta = 1, no rope effect), effective diameter %.1f mm, f_u = %.0f N/mm2, predrilled. Set-out: EN 1995-1-1 Table 8.2 for predrilled holes (screws of 6 mm or less follow the nail rules, 8.7.1) with d = 5 mm, every distance taken for the force direction at that joint; the build stops if one is short (table in results.md). Without predrilling the same distances would be short." % (SCREW_D_EF, FU_SCREW),
    "Material values: EN 338:2016 Table 1, as reproduced in Swedish Wood, Design of timber structures vol. 2 (2022), Table 3.3 (C18: f_v,k 3.4 N/mm2; C24: 4.0). k_mod, k_def and gamma_M = 1.3 (timber and connections) are the EN 1995-1-1 values (Tables 3.1, 3.2 and 2.3), and k_cr = 0.67 is the value in 6.1.7(2). Older tables give lower shear strengths (C18 2.0 N/mm2 in a 2006 handbook); they predate EN 338:2016.",
    "gamma_M (EN 1995-1-1 2.4.1) and k_cr (6.1.7(2)) are nationally determined. The Estonian annex (EVS-EN 1995-1-1 NA:2007 and NA:2009, sold by EVS) has not been read, so a national-annex run repeats every strength check with gamma_M = %s (the Danish value for structural timber) and k_cr * f_v,k limited to %s N/mm2." % (NA_GAMMA_M, NA_FV_EFF),
    "Timber: strength graded C18 (EN 338) is the design basis, because graded treated C24 was not found in Estonian retail; C24 is the sensitivity run.",
    "Stability: the empty bench on a level floor tips about the outer faces of its legs; self-weight from the mean density of C24 (420 kg/m3), which understates the mass of treated timber delivered wet and is conservative for tipping.",
]


def _run(geo, mat, gamma_m=GAMMA_M["timber"], kcr=KCR):
    """Every strength and stiffness check for one grade, with the given gamma_M (timber and
    connections) and k_cr."""
    p, d = geo["p"], geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    W = p["width"]
    sc = d["service_class"]
    km, kdef = KMOD[sc], KDEF[sc]
    E = mat["E0mean"]
    C, pred = [], {}
    q = d["distributed_load_kg_m2"] * G * 1e-6          # N/mm2
    P = d["point_load_kg"] * G
    fvd = km["short"] * mat["fvk"] / gamma_m
    slat, rail = rect(h, t), rect(t, h)                 # slats laid flat, rails on edge

    def fmd(dur, depth):
        return fm_d(mat, km[dur], depth, gamma_m)

    # ---- slats: 95 wide, 45 deep (laid flat)
    s = geo["slat_span"]
    w = q * geo["slat_pitch"]
    sb = simple_beam(s, E, slat["I"], Q=w * s, P=P)
    C.append(check("SLAT-UDL", "Slat: bending under the distributed duty load", GAMMA_Q * sb["M_udl"] / slat["W"],
                   fmd("medium", t), "N/mm2", "span %.0f mm" % s))
    C.append(check("SLAT-POINT", "Slat: bending under the point load at mid-span, with the distributed load",
                   GAMMA_Q * (sb["M_point"] + sb["M_udl"]) / slat["W"], fmd("short", t), "N/mm2", "whole point load on one slat"))
    V = GAMMA_Q * (P + w * s / 2)
    C.append(check("SLAT-SHEAR", "Slat: shear with the point load next to a rail", shear_stress(V, h, t, kcr), fvd, "N/mm2"))
    pred["slat_point_deflection_mm"] = sb["w_point"]
    C.append(check("SLAT-POINT-SLS", "Slat: deflection under the point load (limit span/150)", sb["w_point"], s / 150, "mm"))
    C.append(check("SLAT-UDL-SLS", "Slat: final deflection under the distributed load, with creep (limit span/200)",
                   final_deflection(sb["w_udl"], kdef), s / 200, "mm"))

    # ---- upper long rail: on edge
    sr, cr = geo["rail_span"], geo["rail_cantilever"]
    wr = q * W / 2
    rb = simple_beam(sr, E, rail["I"], Q=wr * sr, P=P)
    C.append(check("RAIL-UDL", "Upper long rail: bending under half the distributed load",
                   GAMMA_Q * rb["M_udl"] / rail["W"], fmd("medium", h), "N/mm2", "span %.0f mm" % sr))
    C.append(check("RAIL-POINT", "Upper long rail: bending under the point load at mid-span, with the distributed load",
                   GAMMA_Q * (rb["M_point"] + rb["M_udl"]) / rail["W"], fmd("short", h), "N/mm2"))
    C.append(check("RAIL-CANT", "Upper long rail: bending over the end, point load at the end",
                   GAMMA_Q * (P * cr + wr * cr ** 2 / 2) / rail["W"], fmd("short", h), "N/mm2", "cantilever %.0f mm" % cr))
    Vr = GAMMA_Q * (P + wr * (sr / 2 + cr))
    C.append(check("RAIL-SHEAR", "Upper long rail: shear at a side leg", shear_stress(Vr, t, h, kcr), fvd, "N/mm2"))
    pred["rail_udl_deflection_mm"] = rb["w_udl"]
    pred["rail_udl_final_mm"] = final_deflection(rb["w_udl"], kdef)
    C.append(check("RAIL-UDL-SLS", "Upper long rail: final deflection under the distributed load, with creep (limit span/200)",
                   pred["rail_udl_final_mm"], sr / 200, "mm"))
    pred["rail_point_deflection_mm"] = rb["w_point"]
    C.append(check("RAIL-POINT-SLS", "Upper long rail: deflection under the point load (limit span/300)",
                   rb["w_point"], sr / 300, "mm"))

    # ---- end rail
    se = geo["end_rail_span"]
    C.append(check("END-RAIL", "Upper end rail: bending under the point load at mid-span",
                   GAMMA_Q * simple_beam(se, E, rail["I"], P=P)["M_point"] / rail["W"], fmd("short", h), "N/mm2",
                   "span %.0f mm" % se))

    # ---- side leg
    N = GAMMA_Q * (wr * (sr / 2 + cr) + P)
    k_c = min(kc(geo["leg_length"], t / math.sqrt(12), mat), kc(geo["leg_length"], h / math.sqrt(12), mat))
    fc0d = km["short"] * mat["fc0k"] / gamma_m
    C.append(check("LEG", "Side leg: compression with buckling about the thin axis", N / rail["A"], k_c * fc0d, "N/mm2",
                   "N %.0f N, k_c %.2f" % (N, k_c)))

    # ---- screws
    rk, mode = johansen_timber(geo["screw_t1"], geo["screw_t2"], SCREW_D_EF, embedding_nail(SCREW_D_EF, mat["rho_k"]),
                               yield_moment(SCREW_D_EF, FU_SCREW))
    cap = {"FvRk": rk, "mode": mode, "FvRd": design(rk, km["short"], gamma_m), "kmod": km["short"]}
    leg_grp = geo["leg_groups"][0]
    end_grp = geo["end_groups"][0]
    n_v = len(leg_grp) + geo["joints_count"]["long rail to end leg"] // 4
    C.append(check("JOINT-VERT", "Upper long rail to its legs at a corner: the rail's reaction and the point load on %d screws (%d into the side leg, %d into the end leg)" % (
        n_v, len(leg_grp), n_v - len(leg_grp)), N / n_v, cap["FvRd"], "N per screw"))
    C.append(check("JOINT-END-VERT", "End rail to end leg: half the point load on %d screws" % len(end_grp),
                   GAMMA_Q * P / 2 / len(end_grp), cap["FvRd"], "N per screw"))
    # along the bench: one brace in each side frame, lapped on the side legs
    Fl = GAMMA_Q * d["horizontal_force_length_N"]
    phs = geo["phs"]
    Ns = Fl / 2 / math.cos(phs)
    C.append(check("RACK-LENGTH", "Along the bench: upper rail-to-leg screws at a corner, half the along-bench force with the gravity load (conservative: one corner takes it)",
                   math.hypot(N / n_v, Fl / 2 / n_v), cap["FvRd"], "N per screw"))
    n_deck = geo["joints_count"]["slat to long rail"]
    C.append(check("DECK-ALONG", "Along the bench: the force from the slats into the long rails (%d screws)" % n_deck,
                   Fl / n_deck, cap["FvRd"], "N per screw"))
    ks = kc(geo["side_edge"], t / math.sqrt(12), mat)
    C.append(check("SIDE-BRACE", "Side brace: axial force with buckling about the thin axis over its whole length",
                   Ns / rail["A"], ks * fc0d, "N/mm2", "N %.0f N, angle %.1f deg, k_c %.2f" % (Ns, math.degrees(phs), ks)))
    C.append(check("SIDE-BRACE-SCREW", "Side brace to side leg: the brace force on 1 screw per end", Ns, cap["FvRd"], "N per screw"))
    zs = [z for _, z in geo["side_pts"]]
    m_side = Fl / 2 * max(min(zs), geo["upper_group_z"] - max(zs))
    C.append(check("SIDE-LEG-BEND", "Side leg: bending where the brace force enters (half the along-bench force over the larger of foot-to-brace and brace-to-rail)",
                   m_side / rail["W"], fmd("short", h), "N/mm2", "M %.0f Nmm" % m_side))
    # across the bench: one brace in each end frame, lapped on the end legs
    Fe = GAMMA_Q * d["horizontal_force_width_N"] / 2
    phi = geo["phi"]
    Nb = Fe / math.cos(phi)
    n_es = geo["joints_count"]["end slat to end rail"] // 2
    C.append(check("DECK-ACROSS", "Across the bench: deck to end frame through the end slat's %d screws" % n_es,
                   Fe / n_es, cap["FvRd"], "N per screw"))
    kb = kc(geo["brace_edge"], t / math.sqrt(12), mat)
    C.append(check("BRACE", "End brace: axial force with buckling about the thin axis over its whole length", Nb / rail["A"], kb * fc0d, "N/mm2",
                   "N %.0f N, angle %.1f deg, k_c %.2f" % (Nb, math.degrees(phi), kb)))
    C.append(check("BRACE-SCREW", "End brace to end leg: the brace force on 1 screw per end", Nb, cap["FvRd"], "N per screw"))
    C.append(check("RACK-WIDTH", "Across the bench: upper end-rail screws at one end leg, the across-bench force with half the point load",
                   math.hypot(GAMMA_Q * P / 2, Fe) / len(end_grp), cap["FvRd"], "N per screw"))
    zb_ = [z for _, z in geo["brace_pts"]]
    m_end = Fe * max(min(zb_), geo["upper_group_z"] - max(zb_))
    C.append(check("END-LEG-BEND", "End leg: bending where the brace force enters (the across-bench force over the larger of foot-to-brace and brace-to-rail)",
                   m_end / rail["W"], fmd("short", h), "N/mm2", "M %.0f Nmm" % m_end))
    return C, pred, cap


def _na_run(geo):
    """The design grade with gamma_M = NA_GAMMA_M for timber and connections,
    and k_cr cut so that k_cr * f_v,k is at most NA_FV_EFF."""
    return _run(geo, DESIGN, NA_GAMMA_M, min(KCR, NA_FV_EFF / DESIGN["fvk"]))[0]


def run(geo):
    d = geo["duty"]
    geo = dict(geo, joints_count={name: n for _, name, n in geo["joints"]})
    C, pred, cap = _run(geo, DESIGN)
    p = geo["p"]
    # ---- stability (empty bench)
    Wself = geo["mass_kg"] * G
    H = p["height"]
    sf = d["tipping_safety_factor"]
    st = {}
    for key, arm in (("width", geo["tip_arm_width"]), ("length", geo["tip_arm_length"])):
        f = tipping_force(Wself, arm, H)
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
    alt, _, _ = _run(geo, SENSITIVITY)
    worst = max(alt, key=lambda c: c["utilisation"])
    res = {"checks": C, "predictions": pred, "stability": st, "screw": cap, "assumptions": ASSUMPTIONS,
           "library": CALC_LIBRARY,
           "kmod": KMOD[d["service_class"]], "kdef": KDEF[d["service_class"]],
           "total_distributed_kg": d["distributed_load_kg_m2"] * p["length"] * p["width"] / 1e6,
           "grade": DESIGN["name"], "sensitivity": {"grade": SENSITIVITY["name"], "max_util": worst["utilisation"], "governing": worst["id"],
                   "all_pass": all(c["pass"] for c in alt)}}
    na = _na_run(geo)
    worst_na = max(na, key=lambda c: c["utilisation"])
    res["na_sensitivity"] = {"gamma_m": NA_GAMMA_M, "fv_eff": NA_FV_EFF, "max_util": worst_na["utilisation"],
                             "governing": worst_na["id"], "all_pass": all(c["pass"] for c in na)}
    res["strength_pass"] = all(c["pass"] for c in C if not c["id"].startswith("TIP"))
    res["all_pass"] = all(c["pass"] for c in C)
    return res


def _main():
    pack = os.path.abspath(os.path.join(HERE, "..", ".."))
    sys.path.insert(0, os.path.join(pack, "tools"))
    import build  # noqa: E402
    r = run(build.geometry(build.load_parameters(pack)))
    for c in r["checks"]:
        print("%-16s %6.2f  %s  %s" % (c["id"], c["utilisation"], "pass" if c["pass"] else "FAIL", c["notes"]))
    print(r["grade"], "basis; sensitivity:", r["sensitivity"], "; national annex:", r["na_sensitivity"])


if __name__ == "__main__":
    _main()
