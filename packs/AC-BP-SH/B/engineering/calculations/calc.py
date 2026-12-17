#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-SH revision B (one sawhorse).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build. Run on its own to print the results:

    python3 engineering/calculations/calc.py

Methods: the AC calculation library (accalc), copied beside this file; its
version is named in the manifest. Limit states after EN 1995-1-1 (Eurocode 5),
simplified for a sawhorse. Material values: C24 from EN 338:2016 Table 1;
birch plywood from the Metsä Wood formwork technical data (18 mm, EN 789
values), weaker direction throughout. Structural screws: Rotho Blaas HBS with
the values of their ETA. Assumptions are listed in ASSUMPTIONS and copied into
results.md. These are digital checks only: they do not replace the physical
tests in commissioning/acceptance-tests.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import accalc  # noqa: E402
from accalc.fasteners import (FU_SCREW, centroid, design, embedding_nail, group_force, johansen_timber,  # noqa: E402
                              screw_axial_eta, yield_moment)
from accalc.report import check  # noqa: E402
from accalc.statics import tipping_force  # noqa: E402
from accalc.timber import (C24, GAMMA_M, GAMMA_Q, KCR, KMOD, PLY_FORM_18 as PLY, compression_bending, fm_d,  # noqa: E402
                           kc, rect, shear_stress, simple_beam)

G = 9.81
CALC_LIBRARY = accalc.VERSION
KC90 = 1.25         # EN 1995-1-1 6.1.5(4), continuous support, solid softwood

# Rotho Blaas HBS, ETA-11/0030 issued 2022-01-18, section 3: the outer thread diameter is the effective
# diameter for lateral load; M_y,k and f_tens,k for carbon-steel HBS; f_ax,k 11.7 N/mm2 and f_head,k
# 10.5 N/mm2 at rho_a 350 kg/m3. Thread lengths b and head diameters d_k from the HBS data sheet.
ETA_REF = "ETA-11/0030 (Rotho Blaas HBS), issued 2022-01-18"
HBS = {"S5x70": {"code": "HBS570", "d": 5.0, "My": 5400.0, "ftens": 7900.0, "b": 35.0, "dk": 10.0},
       "S5x90": {"code": "HBS590", "d": 5.0, "My": 5400.0, "ftens": 7900.0, "b": 45.0, "dk": 10.0}}
FAX_K, FHEAD_K, RHO_A = 11.7, 10.5, 350.0
GAMMA_STEEL = 1.25  # EN 1993-1-1 gamma_M2 for the screw's own tensile strength
# Generic 5 x 45 wood screws (plywood to timber, lateral load only): revision A's effective diameter.
PANEL_D_EF = 3.4

ASSUMPTIONS = [
    "Loads are variable actions with gamma_Q = 1.5; the distributed load is medium-term, the point load and horizontal forces short-term. Deflections under unfactored loads.",
    "Service class 2 (sheltered, possibly unheated); plywood EN 636-2 or EN 636-3.",
    "The beam spans between the cleat centrelines as a simply supported 45 x 95 member on edge carrying the whole distributed load on the span; the overhangs, which relieve it, and the web, which stiffens it, are ignored. Shear: EN 1995-1-1 6.1.7(2), eq. (6.13a), with k_cr = 0.67.",
    "Each end frame is checked for the point load directly over it plus half the distributed load.",
    "Leg thrust: the floor is taken as frictionless, so the spreader carries the whole horizontal thrust at the feet and the legs bend between the foot and the spreader.",
    "Across the beam the end frame acts as a triangle: the gusset and cleat carry the force at the top into the legs; the gusset screws take the shear and the moment from the beam top down to the screw group's centroid.",
    "Along the beam the horizontal force goes through the web to the stretcher and the spreaders; the legs bend as cantilevers from the spreader level to the floor. The overturning couple is taken in full both by the beam-to-cleat screws and by the stretcher-to-spreader screws, each in withdrawal (a conservative double count).",
    "Structural screws (5 x 70 and 5 x 90) are Rotho Blaas HBS (%s). Lateral: EN 1995-1-1 8.2.2 (Johansen, single shear, beta = 1, no rope effect) with d = 5.0 mm and the ETA's M_y,k = 5.4 Nm, predrilled. Axial: f_ax,k = 11.7 N/mm2 over the thread inside the pointside member, head pull-through f_head,k = 10.5 N/mm2 with d_k = 10 mm into timber, and the tensile strength 7.9 kN over gamma_M2 = 1.25; the smallest governs." % ETA_REF,
    "The 5 x 45 screws holding the plywood are generic wood screws, loaded laterally only: effective diameter %.1f mm and f_u %.0f N/mm2, conservative. Plywood embedment taken as C24's (lower than birch plywood's). Combined loading: EN 1995-1-1 8.7.3, (F_ax/R_ax)^2 + (F_v/R_v)^2." % (PANEL_D_EF, FU_SCREW),
    "Stability: the empty sawhorse on a level floor tips about the outer faces of the legs; self-weight from mean densities (C24 420 kg/m3, plywood 12.2 kg/m2).",
    "The horizontal working forces are used for the strength checks and, with the distributed duty load in place, for a loaded tipping check. Pushing an empty sawhorse is a limit of use (each direction's tipping force divided by the safety factor), not a pass or fail check.",
]


def run(geo):
    p, d = geo["p"], geo["duty"]
    t, h = p["timber_thickness"], p["timber_depth"]
    a = math.radians(p["splay_deg"])
    km = KMOD[d["service_class"]]
    gm = GAMMA_M["connection"]
    rho = C24["rho_k"]
    res = {"checks": [], "predictions": {}, "stability": {}, "screws": {}, "assumptions": ASSUMPTIONS,
           "library": CALC_LIBRARY}
    C = res["checks"]
    E = C24["E0mean"]
    sec = rect(t, h)
    fmd_med = fm_d(C24, km["medium"], h)
    fmd_sh = fm_d(C24, km["short"], h)
    Q = d["distributed_load_kg"] * G
    P = d["point_load_kg"] * G

    def lateral(item, t1, t2):
        if item in HBS:
            dd, my = HBS[item]["d"], HBS[item]["My"]
        else:
            dd = PANEL_D_EF
            my = yield_moment(dd, FU_SCREW)
        rk, mode = johansen_timber(t1, t2, dd, embedding_nail(dd, rho), my)
        return {"FvRk": rk, "mode": mode, "FvRd": design(rk, km["short"], gm), "t1": t1, "t2": t2}

    def axial(item, t2):
        s = HBS[item]
        return screw_axial_eta(s["d"], t2, s["b"], rho, FAX_K, RHO_A, s["ftens"], km["short"], gm, GAMMA_STEEL,
                               s["dk"], FHEAD_K, rho)

    # ---- beam
    s = geo["beam_span"]
    bm = simple_beam(s, E, sec["I"], Q=Q, P=P)
    C.append(check("BEAM-UDL", "Beam: bending under the distributed duty load",
                   GAMMA_Q * bm["M_udl"] / sec["W"], fmd_med, "N/mm2", "span %.0f mm" % s))
    C.append(check("BEAM-UDL-SLS", "Beam: deflection under the distributed duty load (limit span/200)",
                   bm["w_udl"], s / 200, "mm"))
    C.append(check("BEAM-POINT", "Beam: bending under the point duty load at midspan",
                   GAMMA_Q * bm["M_point"] / sec["W"], fmd_sh, "N/mm2"))
    hk = h - geo["raw"]["fixing"]["steel_free_depth"]
    C.append(check("BEAM-KERFED", "Beam cut down to the steel-free depth: bending under the point load at a saw kerf",
                   GAMMA_Q * bm["M_point"] / rect(t, hk)["W"], fm_d(C24, km["short"], hk), "N/mm2",
                   "section %s x %s" % (t, hk)))
    res["predictions"]["beam_point_deflection_mm"] = bm["w_point"]
    res["predictions"]["beam_udl_deflection_mm"] = bm["w_udl"]
    V = GAMMA_Q * (P + Q / 2)
    C.append(check("BEAM-SHEAR", "Beam: shear with the point load next to an end frame",
                   shear_stress(V, t, h, KCR), km["short"] * C24["fvk"] / GAMMA_M["timber"], "N/mm2"))

    # ---- bearing on the cleat (compression perpendicular to the grain)
    fc90d = KC90 * km["short"] * C24["fc90k"] / GAMMA_M["timber"]
    a_beam = min(t + 60, geo["cleat_length"]) * h                     # beam on cleat, +30 mm each side along the cleat's grain
    a_leg = t * h / math.cos(a)                                       # one leg top under the cleat
    C.append(check("BEARING", "Cleat: bearing of the beam on it and of it on the leg tops",
                   max(V / a_beam, V / 2 / a_leg), fc90d, "N/mm2"))

    # ---- legs under the end-frame load, with the thrust at the feet
    Vleg = V / 2
    N = Vleg / math.cos(a)
    Hf = Vleg * math.tan(a)
    z_s = geo["spreader_centre_z"]
    k_c = min(kc(geo["leg_length"], t / math.sqrt(12), C24), kc(z_s / math.cos(a), h / math.sqrt(12), C24))
    fc0d = km["short"] * C24["fc0k"] / GAMMA_M["timber"]
    C.append(check("LEG", "Leg: compression with bending from the foot thrust (interaction)",
                   compression_bending(N / sec["A"], k_c, fc0d, Hf * z_s / sec["W"], fmd_sh), 1.0, "-",
                   "N %.0f N, thrust %.0f N, k_c %.2f" % (N, Hf, k_c)))

    # ---- spreader screws carry the thrust
    sp = lateral("S5x70", geo["spreader_screw_t1"], geo["spreader_screw_t2"])
    res["screws"]["HBS 5 x 70 spreader to leg"] = sp
    C.append(check("SPREADER-SCREWS", "Spreader to leg: thrust at the foot on %d screws HBS 5 x 70" % geo["spreader_screws_per_leg"],
                   Hf / geo["spreader_screws_per_leg"], sp["FvRd"], "N", "mode %s" % sp["mode"]))

    # ---- across the beam: gusset screws
    Fw = GAMMA_Q * d["horizontal_force_width_N"] / 2                  # per end frame
    gs = lateral("S5x45", PLY["t_min"], geo["panel_screw_t2"])
    res["screws"]["5 x 45 plywood to timber"] = gs
    pts = geo["gusset_leg_screws"]
    cz = centroid(pts)[1]
    C.append(check("GUSSET-SCREWS", "Gusset to legs: across-beam force at the top (%d screws 5 x 45)" % len(pts),
                   group_force(pts, Fw * (p["height"] - cz), Fw), gs["FvRd"], "N"))
    res["predictions"]["leg_axial_from_across_force_N"] = Fw / (2 * math.sin(a))

    # ---- along the beam: web, its screws, stretcher screws, legs
    Fl = GAMMA_Q * d["horizontal_force_length_N"]
    C.append(check("WEB-SHEAR", "Web: shear under the along-beam force (rolling shear value, conservative)",
                   Fl / (PLY["t_min"] * geo["web_depth"]), km["short"] * PLY["fr"] / GAMMA_M["plywood"], "N/mm2"))
    n_row = geo["web_screws_per_row"]
    C.append(check("WEB-SCREWS", "Web to beam and to stretcher: along-beam force on %d screws per row, %.0f mm apart" % (
        n_row, geo["web_screw_pitch"]), Fl / n_row, gs["FvRd"], "N"))
    lever = p["height"] - geo["stretcher_bottom_z"]
    dV = Fl * lever / geo["frame_screw_spacing"]
    bc_v = lateral("S5x70", geo["beam_screw_t1"], geo["beam_screw_t2"])
    bc_ax = axial("S5x70", geo["beam_screw_t2"])
    res["screws"]["HBS 5 x 70 cleat to beam"] = dict(bc_v, **bc_ax)
    nb = geo["beam_screws_per_cleat"]
    C.append(check("BEAM-SCREWS", "Cleat to beam: uplift from the along-beam force with the across force (%d screws HBS 5 x 70 per cleat)" % nb,
                   (dV / nb / bc_ax["FaxRd"]) ** 2 + (Fw / nb / bc_v["FvRd"]) ** 2, 1.0, "-", "uplift %.0f N per cleat" % dV))
    ss_v = lateral("S5x90", geo["stretcher_screw_t1"], geo["stretcher_screw_t2"])
    ss_ax = axial("S5x90", geo["stretcher_screw_t2"])
    res["screws"]["HBS 5 x 90 spreader to stretcher"] = dict(ss_v, **ss_ax)
    C.append(check("STRETCHER-SCREW", "Spreader to stretcher: uplift and shear on 1 screw HBS 5 x 90 per end",
                   (dV / ss_ax["FaxRd"]) ** 2 + (Fl / 2 / ss_v["FvRd"]) ** 2, 1.0, "-"))
    C.append(check("LEG-ALONG", "Legs: bending about the thin axis from the along-beam force",
                   Fl / 4 * z_s / (h * t ** 2 / 6), fmd_sh, "N/mm2"))

    # ---- stability
    Wself = geo["mass_kg"] * G
    b_w = geo["foot_half_spread"]
    b_l = p["beam_length"] / 2 - p["beam_overhang"]
    H = p["height"]
    sf = d["tipping_safety_factor"]
    st = res["stability"]
    st["width"] = {"tipping_force_N": tipping_force(Wself, b_w, H)}
    st["length"] = {"tipping_force_N": tipping_force(Wself, b_l, H)}
    for k in ("width", "length"):
        st[k]["operating_limit_N"] = st[k]["tipping_force_N"] / sf
    st["end_point_N"] = Wself * b_l / p["beam_overhang"]
    st["loaded_width_N"] = tipping_force(Wself + Q, b_w, H)
    C.append(check("TIP-END", "Stability: %s kg on the end of the beam, empty sawhorse, factor %s" % (
        d["end_point_load_kg"], sf), sf * d["end_point_load_kg"] * G, st["end_point_N"], "N"))
    C.append(check("TIP-LOADED", "Stability: across-beam working force with the distributed duty load in place, factor %s" % sf,
                   sf * d["horizontal_force_width_N"], st["loaded_width_N"], "N"))
    res["strength_pass"] = all(c["pass"] for c in C if not c["id"].startswith("TIP"))
    res["all_pass"] = all(c["pass"] for c in C)
    return res


def _main():
    pack = os.path.abspath(os.path.join(HERE, "..", ".."))
    sys.path.insert(0, os.path.join(pack, "tools"))
    import build  # noqa: E402
    geo = build.geometry(build.load_parameters(pack))
    for c in run(geo)["checks"]:
        print("%-16s %-5s %8.3f / %8.3f %-6s util %.2f  %s" % (
            c["id"], "ok" if c["pass"] else "FAIL", c["action"], c["resistance"], c["unit"], c["utilisation"], c["notes"]))


if __name__ == "__main__":
    _main()
