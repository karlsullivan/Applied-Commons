#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load, connection and stability calculations for AC-BP-ST (the storage rack).

The geometry comes from tools/build.py, so a change to design/parameters.json
changes these results in the same build.

Method: limit states after EN 1995-1-1 (Eurocode 5), simplified for a rack.
Material values: C24 from EN 338:2016 Table 1; birch plywood from the Metsä
Wood formwork technical data (18 mm, EN 789 values), weaker direction used
throughout. The 5 and 6 mm screws are Rotho Blaas HBS structural screws with
the characteristic values of ETA-11/0030 (issued 2022-01-18); the 4 mm screws
of the Gridfinity shelf keep the model used for AC-BP-WB and AC-BP-SH.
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

SCREW_D_EF = {"S5x45": 3.4, "S5x70": 3.4, "S4x40": 2.8, "S4x30": 2.8, "S5x90": 3.4}   # effective diameters, conservative
SCREW_D = {"S5x45": 5.0, "S5x70": 5.0, "S4x40": 4.0, "S4x30": 4.0, "S5x90": 5.0}
STUD_RHO_K = 320.0  # existing wall studs taken as C18 (EN 338), lower than the rack's C24: their grade is not known
EDGE_FACTOR = 0.5   # screws into the edge of plywood: half the face value (judgement; EN 1995-1-1 gives no rule)
K_SER_DIV = 23.0    # EN 1995-1-1 Table 7.1, screws in predrilled holes: K_ser = rho_m^1.5 d / 23
SCREW_FU = 500.0
# Rotho Blaas HBS, ETA-11/0030 issued 2022-01-18, section 3: outer thread diameter d is the
# effective diameter for lateral load; My,k and f_tens,k for carbon-steel HBS; f_ax,k 11.7 N/mm2
# and f_head,k 10.5 N/mm2 at rho_a 350 kg/m3. Thread length b and head diameter d_k from the
# Rotho Blaas HBS data sheet (codes HBS545, HBS570, HBS590).
ETA_REF = "ETA-11/0030 (Rotho Blaas HBS), issued 2022-01-18"
HBS = {"S5x45": {"code": "HBS545", "d": 5.0, "My": 5400.0, "ftens": 7900.0, "b": 24.0, "dk": 10.0},
       "S5x70": {"code": "HBS570", "d": 5.0, "My": 5400.0, "ftens": 7900.0, "b": 35.0, "dk": 10.0},
       "S5x90": {"code": "HBS590", "d": 5.0, "My": 5400.0, "ftens": 7900.0, "b": 45.0, "dk": 10.0}}
FAX_K, FHEAD_K, RHO_A = 11.7, 10.5, 350.0
GAMMA_STEEL = 1.25  # EN 1993-1-1 gamma_M2 for the screw's own tensile strength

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
    "Across the rack, each frame carries its own horizontal force without the wall: the design force on one frame is 1.5 x the 300 N pull at the top shelf plus 1/200 of the frame's design vertical load (EN 1995-1-1 5.4.4). The two braces make the shelf zone above the lower shelf a rigid truss. Below it, the front and middle posts act as columns pinned at the floor and held rigidly at the lower brace (the rungs there add no stiffness), with second-order amplification from the frame's vertical load and E_0,05. The rear post hangs between the top and bottom rungs and takes no horizontal load. Brace and post forces at the eccentric brace ends are small and are not added to the post check.",
    "Sway: the lower posts bending (E_0,mean) plus the slip of the brace screws (K_ser, EN 1995-1-1 Table 7.1) in both braces; limit: height / 300.",
    "The wall anchors only stop the rack tipping. The wall is timber frame: studs at the stated centres, at least 45 x 95, taken as C18; a lining of up to 12 mm (wood-based board) between stud and fixing gets no withdrawal or embedment credit. A bracket sits at every stud behind the top rail; each is checked, conservatively, for one whole frame's design horizontal force (no credit for self-weight), its two 5 x 90 screws in withdrawal in the stud (EN 1995-1-1 8.7.2) and its two 5 x 45 screws in shear in the rail (8.2.3, thin steel plate). Prying of the bracket leg is not modelled. The top rail carries a frame's force to the nearest stud as a cantilever of one stud spacing (conservative).",
    "Structural screws: every 5 mm screw is a Rotho Blaas HBS screw with an ETA (%s). Lateral: EN 1995-1-1 8.2.2 and 8.2.3 (Johansen, beta = 1, no rope effect) with the outer thread diameter as the effective diameter and the ETA's yield moment (5.4 Nm), as the ETA requires; plywood embedment taken as C24's. Withdrawal: F_ax,Rk = f_ax,k d l_ef (rho_k / 350)^0.8 with f_ax,k = 11.7 N/mm2, l_ef the threaded length b inside the pointside member; where the head side is timber, also head pull-through f_head,k d_k^2 (rho_k / 350)^0.8 with f_head,k = 10.5 N/mm2, and the screw's tensile strength (7.9 kN) over gamma_M2 1.25." % ETA_REF,
    "Screw set-out: every frame screw is placed for EN 1995-1-1 Table 8.2 (lateral, predrilled) or Table 8.6 (axial), taking each distance for the force direction it carries; the table is in results.md and the build stops if a distance is short. Racking across the depth runs through the rung joints along the rungs, so each rung end has a 12 d loaded end. A 5 mm screw in a 45 mm face cannot have the 7 d loaded edge when the force crosses that face: the slat and sill screws (along-rack force), the back panel screws (their along-rack share) and the anchor bracket screws (the anchor force, across the top rail). Those screws are checked for splitting instead, EN 1995-1-1 8.1.4: F_90,Rk = 14 b (h_e / (1 - h_e / h))^0.5 with h = 45 mm, h_e = 22.5 mm and b the screw's penetration (EDGE-SPLIT).",
    "Gridfinity shelf screws (4 mm, not structural screws): Johansen with an effective diameter of 2.8 mm and f_u = 500 N/mm2; withdrawal by EN 1995-1-1 eq. (8.38), given for d >= 6 mm and applied here as an estimate.",
    "Screws into the edge of 18 mm plywood (Gridfinity shelf): EN 1995-1-1 gives no rule; half the face capacity is used, as judgement. The 4 x 30 screws of the hanging cleat reach 12 mm into the shelf back, less than the 6 d of EN 1995-1-1 8.7.2: their withdrawal value is also halved.",
    "Gridfinity shelf load: %s kg per grid unit, from full bins of steel screws. A 1 x 1 bin 6 units tall holds about 39 x 39 x 35 mm; steel screws pile at about 4 g/cm3 (half the density of steel), so about 0.2 kg; a bin 12 units tall about 0.45 kg. Long-term." ,
    "Gridfinity shelf on the cleat: the weight hangs on the 45 degree bevel, which can only push the shelf top towards the wall (no friction credited); the bottom of the shelf back bears on the cleat below. The shelf leans out if its load acts farther from the top contact than the height between the contacts: the check takes all the load on the front row of bins, with the tipping factor.",
    "Wall cleats: the bevel pushes each cleat down and towards the wall, so its 5 x 90 screws into the studs carry shear only (Johansen, plywood 18 mm on C18, lining not counted). Between studs a cleat bends both down and towards the wall (45 degree bevel, no friction), under the larger of the line load and one loaded shelf at mid-span; its section is taken as the short face by the plywood thickness. Set-out of the wall screws: 4 d from the stud edges (EN 1995-1-1 Table 8.6, axial) and 7 d above the cleat's loaded edge, 3 d below its top (8.3.1.3).",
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


def _d_my(item):
    if item in HBS:
        return HBS[item]["d"], HBS[item]["My"]
    d = SCREW_D_EF[item]
    return d, 0.3 * SCREW_FU * d ** 2.6


def shear_capacity(item, t1, t2, kmod, rho_k=C24["rho_k"]):
    d, my = _d_my(item)
    fh = 0.082 * (1 - 0.01 * d) * rho_k          # predrilled
    fvrk, mode = johansen_single_shear(t1, t2, d, fh, my)
    return {"FvRk": fvrk, "mode": mode, "FvRd": kmod * fvrk / GAMMA_M["connection"], "t1": t1, "t2": t2,
            "kmod": kmod}


def withdrawal_capacity(item, lef, kmod, rho_k=C24["rho_k"], head_rho_k=None):
    """HBS screws: ETA-11/0030 withdrawal over the thread inside the pointside member, limited by
    head pull-through (when the head side is timber of density head_rho_k) and by the screw's
    tensile strength. Other screws: EN 1995-1-1 eq. (8.38)-(8.40). Axis at 90 degrees to the grain."""
    if item in HBS:
        s = HBS[item]
        lef = min(lef, s["b"])
        rk = FAX_K * s["d"] * lef * (rho_k / RHO_A) ** 0.8
        out = {"FaxRk": rk, "lef": lef, "FaxRd_thread": kmod * rk / GAMMA_M["connection"],
               "FtensRd": s["ftens"] / GAMMA_STEEL}
        rd = min(out["FaxRd_thread"], out["FtensRd"])
        if head_rho_k:
            out["FheadRk"] = FHEAD_K * s["dk"] ** 2 * (head_rho_k / RHO_A) ** 0.8
            rd = min(rd, kmod * out["FheadRk"] / GAMMA_M["connection"])
        out["FaxRd"] = rd
        return out
    d = SCREW_D[item]
    fax = 0.52 * d ** -0.5 * lef ** -0.1 * rho_k ** 0.8
    kd = min(d / 8.0, 1.0)
    rk = fax * d * lef * kd
    return {"FaxRk": rk, "FaxRd": kmod * rk / GAMMA_M["connection"], "lef": lef}


def thin_plate_shear(item, t2, kmod, rho_k=C24["rho_k"]):
    """EN 1995-1-1 eq. (8.9), thin steel plate (t <= 0.5 d), single shear, no rope effect."""
    d, my = _d_my(item)
    fh = 0.082 * (1 - 0.01 * d) * rho_k
    ra, rb = 0.4 * fh * t2 * d, 1.15 * math.sqrt(2 * my * fh * d)
    rk = min(ra, rb)
    return {"FvRk": rk, "mode": "thin plate a" if ra <= rb else "thin plate b", "FvRd": kmod * rk / GAMMA_M["connection"], "kmod": kmod}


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
    res["predictions"]["design_horizontal_force_N"] = Hd
    rw = withdrawal_capacity("S5x90", geo["rail_screw_t2"], KMOD["short"], head_rho_k=C24["rho_k"])
    rv = shear_capacity("S5x90", t, geo["rail_screw_t2"], KMOD["short"])
    res["screws"]["S5x90 top rail to rear post"] = dict(rv, **rw)
    n_rl = geo["rail_screws_per_post"]

    # ---- racking across the depth: one frame, without the wall
    n_f = geo["n_frames"]
    R_sheet = CONT * Wsh * cc / geo["frame_line_length"]
    V_k = W_self / n_f + 3 * R_shelf + 2 * R_timber + R_sheet
    V_d = 1.35 * W_self / n_f + GAMMA_Q * (3 * R_shelf + 2 * R_timber + R_sheet)
    H_r = GAMMA_Q * d["horizontal_force_N"] + d["initial_inclination"] * V_d
    H_rk = d["horizontal_force_N"] + d["initial_inclination"] * V_k
    res["predictions"]["frame_racking_force_N"] = H_r
    I_s, W_s = t * h ** 3 / 12, t * h ** 2 / 6
    rb = shear_capacity("S5x70", geo["rung_screw_t1"], geo["rung_screw_t2"], KMOD["short"])
    res["screws"]["S5x70 brace to post, short-term"] = rb
    fc0d_s = KMOD["short"] * C24["fc0k"] / GAMMA_M["timber"]
    if geo["braces_per_frame"]:
        z_fix = geo["brace_fix_z"]
        a_p = geo["post_lever"]
        k_d = 2 * 3 * C24["E005"] * I_s / z_fix ** 3
        amp = 1 / (1 - V_d / (k_d * z_fix))
        M_r = amp * H_r / 2 * z_fix
        N_r = N + H_r * geo["top_z"] / a_p
        kcs_r = kc(2 * z_fix, i_strong)
        u_r = (N_r / (t * h) / (min(kcs_r, kcw) * fc0d_s) + M_r / W_s / fmd(KMOD["short"], h)
               + 0.7 * M_ecc / (h * t ** 2 / 6) / fmd(KMOD["short"], t))
        C.append(check("RACK-POST", "Racking across: lower front or middle post, compression with bending (interaction)", u_r, 1.0, "-",
                       "H %.0f N on one frame; posts held at %.0f mm; amplification %.2f; M %.0f Nm; N %.0f N" % (
                           H_r, z_fix, amp, M_r / 1000, N_r)))
        flat = min(geo["brace"].values(), key=lambda b: b["t"])
        th = math.atan(flat["t"])
        N_b = H_r / math.cos(th)
        L_b = (geo["brace_screw_y"][1] - geo["brace_screw_y"][0]) / math.cos(th)
        C.append(check("RACK-BRACE", "Racking across: brace in compression, buckling out of the frame",
                       N_b / (t * h), kc(L_b, t / math.sqrt(12)) * fc0d_s, "N/mm2",
                       "brace force %.0f N at %.0f degrees, length %.0f mm" % (N_b, math.degrees(th), L_b)))
        C.append(check("RACK-BRACE-SCREWS", "Racking across: brace end, 2 screws 5 x 70", N_b / 2, rb["FvRd"], "N",
                       "mode %s" % rb["mode"]))
        k_ser = C24["rho_mean"] ** 1.5 * SCREW_D["S5x70"] / K_SER_DIV
        k_post = 2 * 3 * E * I_s / z_fix ** 3
        sway = H_rk / k_post
        for b in geo["brace"].values():
            c2 = math.cos(math.atan(b["t"])) ** 2
            sway += H_rk / (k_ser * 2 / 2 * c2)
        res["predictions"]["frame_sway_mm"] = sway
        C.append(check("RACK-SWAY", "Racking across: sway at the top of one frame under %.0f N (limit height/300)" % H_rk,
                       sway, geo["top_z"] / 300, "mm"))
        # the racking force runs along the rungs between the brace ends: take a whole frame's
        # force through the most loaded rung joint, with its shelf reaction
        F_rr = math.hypot(GAMMA_Q * V_end / n_rs, H_r / n_rs)
        C.append(check("RUNG-RACK", "Rung to post: the largest joint reaction with one frame's racking force along the rung, on %d screws 5 x 70" % n_rs,
                       F_rr, rb["FvRd"], "N", "short-term; vertical %.0f N and along the rung %.0f N a screw" % (
                           GAMMA_Q * V_end / n_rs, H_r / n_rs)))
    else:
        # no braces: only the rung joints resist sway (portal method, two posts per storey)
        lv = geo["levels"]
        zj = [z - sum(geo["rung_screw_z"]) / 2 for z in lv]
        st_h = [zj[i + 1] - zj[i] for i in range(len(zj) - 1)]
        M_j = max(H_r / 2 * (st_h[i - 1] + (st_h[i] if i < len(st_h) else 0)) / 2 for i in range(1, len(zj)))
        dy, dz = geo["rung_screw_dy"], geo["rung_screw_dz"]
        r = math.hypot(dy / 2, dz / 2)
        F_j = M_j / (n_rs * r) + GAMMA_Q * R_rung / 2 / n_rs
        C.append(check("RACK-JOINTS", "Racking across, frame without braces: largest rung joint moment on %d screws 5 x 70" % n_rs,
                       F_j, rb["FvRd"], "N", "joint moment %.0f Nm" % (M_j / 1000)))

    # ---- wall anchors into the studs (timber-frame wall); each bracket and each rear post takes one frame's force
    st_ = geo["stud"]
    C.append(check("RAIL-SCREWS", "Top rail to rear post: one frame's horizontal force in withdrawal on %d screw%s HBS 5 x 90" % (
                       n_rl, "" if n_rl == 1 else "s"),
                   H_r / n_rl, rw["FaxRd"], "N", "least of thread %.0f N, head pull-through and tension" % rw["FaxRd_thread"]))
    W_rw = h * t ** 2 / 6
    C.append(check("RAIL-BEND", "Top rail between a rear post and a stud bracket: one frame's force on a cantilever of one stud spacing",
                   H_r * st_["spacing"] / W_rw, fmd(KMOD["short"], t), "N/mm2", "%.0f N, %.0f mm" % (H_r, st_["spacing"])))
    aw = withdrawal_capacity("S5x90", st_["pen_bracket"], KMOD["short"], STUD_RHO_K)
    res["screws"]["S5x90 bracket to stud"] = aw
    C.append(check("ANCHOR-STUD", "Wall anchor: one frame's force in withdrawal on the bracket's 2 screws HBS 5 x 90 in a stud",
                   H_r / 2, aw["FaxRd"], "N", "%.0f mm into the stud past a %.0f mm lining; thread %.0f mm counted" % (
                       st_["pen_bracket"], st_["lining"], aw["lef"])))
    ar = thin_plate_shear("S5x45", 45 - st_["bracket_t"], KMOD["short"])
    res["screws"]["S5x45 bracket to rail (thin plate)"] = ar
    C.append(check("ANCHOR-RAIL", "Wall anchor: one frame's force in shear on the bracket's 2 screws 5 x 45 in the rail",
                   H_r / 2, ar["FvRd"], "N"))
    C.append(check("SETOUT-STUD", "Wall screws: edge distance in the stud, 4 d (EN 1995-1-1 Table 8.6)",
                   4 * SCREW_D["S5x90"], st_["width"] / 2, "mm"))

    # ---- screws whose force crosses a 45 mm face (Table 8.2 loaded edge not met): splitting, EN 1995-1-1 8.1.4
    def f90_rd(b):
        he, hh = t / 2, t
        return KMOD["short"] * 14 * b * math.sqrt(he / (1 - he / hh)) / GAMMA_M["connection"]
    split = [
        ("slat and sill screws, the along-rack force at the top shelf", Hd / (n_sl * n_f), geo["slat_screw_t2"]),
        ("back panel screws, the along-rack share", f_h, geo["panel_screw_t2"]),
        ("anchor bracket, both screws, one frame's force", H_r, 45 - st_["bracket_t"]),
    ]
    worst = max(split, key=lambda s_: s_[1] / f90_rd(s_[2]))
    C.append(check("EDGE-SPLIT", "Screws pushed across a 45 mm face: splitting (EN 1995-1-1 8.1.4), worst case",
                   worst[1], f90_rd(worst[2]), "N", "; ".join("%s %.0f N / %.0f N" % (nm, f, f90_rd(b)) for nm, f, b in split)))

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

    # ---- Gridfinity shelf on the cleat wall
    w = geo["wall"]
    tp = PLY["t_min"]
    W_gf = d["gf_load_kg_per_unit"] * w["gx"] * w["gy"] * G
    W_sh = w["gf_mass"] * G
    W_tot = W_gf + W_sh
    fmd_ply = KMOD["long"] * PLY["fm"] / GAMMA_M["plywood"]
    M_b = GAMMA_Q * W_gf * w["Wi"] / 8
    C.append(check("GF-BASE", "Gridfinity shelf: base spanning between the cheeks under the bins",
                   M_b / (w["Di"] * tp ** 2 / 6), fmd_ply, "N/mm2", "%.1f kg of bins" % (W_gf / G)))
    d_b = 5 * W_gf * w["Wi"] ** 3 / (384 * PLY["E"] * w["Di"] * tp ** 3 / 12) * creep
    res["predictions"]["gf_base_final_deflection_mm"] = d_b
    es = shear_capacity("S4x40", tp, 40 - 18, KMOD["long"])
    res["screws"]["S4x40 into a plywood edge (before the edge factor)"] = es
    edge_R = EDGE_FACTOR * es["FvRd"]
    C.append(check("GF-CHEEK-SCREWS", "Gridfinity shelf: base to cheek, half the load on %d screws 4 x 40 in the base edge" % w["cheek_screws"]["base"],
                   GAMMA_Q * W_tot / 2 / w["cheek_screws"]["base"], edge_R, "N", "edge factor %s" % EDGE_FACTOR))
    s_back = (w["back_h"] - 60) / 2
    e_c = 9 + w["Di"] / 2
    V_c, M_c = GAMMA_Q * W_tot / 2, GAMMA_Q * W_tot / 2 * e_c
    F_c = math.hypot(V_c / 3, M_c / (2 * s_back))
    C.append(check("GF-BACK-SCREWS", "Gridfinity shelf: cheek to back, shear and moment on %d screws 4 x 40 in the back's edge" % w["cheek_screws"]["back"],
                   F_c, edge_R, "N"))
    # lean-out: lever of the load from the top contact against the height between the contacts
    y_top, z_top = (w["yc0"] + w["y_wall"]) / 2, w["gf_pos"][0][1] - 9
    z_bot = w["gf_pos"][0][1] - w["pitch"] - w["overlap"] / 2
    h_l = z_top - z_bot
    e_front = y_top - (w["yb0"] - w["Di"] + 0.5 + w["grid"] / 2)
    C.append(check("GF-LEAN", "Gridfinity shelf: leaning out off the cleat, all load on the front row, factor %s" % d["tipping_safety_factor"],
                   d["tipping_safety_factor"] * e_front / h_l, 1.0, "-",
                   "load %.0f mm from the top contact, contacts %.0f mm apart" % (e_front, h_l)))
    F_pull = GAMMA_Q * W_tot * e_front / h_l / w["n_hang"]
    F_sh = GAMMA_Q * W_tot / w["n_hang"]
    hs = shear_capacity("S4x30", tp, 30 - 18, KMOD["long"])
    hw = withdrawal_capacity("S4x30", 30 - 18, KMOD["long"])
    res["screws"]["S4x30 hanging cleat to back"] = dict(hs, **hw)
    C.append(check("GF-HANG-SCREWS", "Gridfinity shelf: hanging cleat to back, shear and pull-off on %d screws 4 x 30 (interaction)" % w["n_hang"],
                   (F_sh / hs["FvRd"]) ** 2 + (F_pull / (EDGE_FACTOR * hw["FaxRd"])) ** 2, 1.0, "-"))
    st_ = geo["stud"]
    q_m = d["cleat_load_kg_per_m"] * G / 1000.0                   # N/mm
    q_c = q_m * w["Lc"]
    cs = shear_capacity("S5x90", tp, st_["pen_cleat"], KMOD["long"], STUD_RHO_K)
    res["screws"]["S5x90 cleat to stud"] = cs
    C.append(check("WALL-CLEAT-SCREWS", "Wall cleat: %s kg/m on %d screws 5 x 90 into the studs, shear" % (
        d["cleat_load_kg_per_m"], w["n_ws"]), GAMMA_Q * q_c / w["n_ws"], cs["FvRd"], "N", "mode %s" % cs["mode"]))
    s_ = st_["spacing"]
    M_cl = GAMMA_Q * max(q_m * s_ ** 2 / 8, W_tot * s_ / 4)
    hc = w["cl_short"]
    C.append(check("CLEAT-SPAN", "Wall cleat between studs: bending down and towards the wall together",
                   M_cl / (tp * hc ** 2 / 6) + M_cl / (hc * tp ** 2 / 6), fmd_ply, "N/mm2",
                   "span %.0f mm" % s_))
    C.append(check("SETOUT-CLEAT", "Wall cleat: screw 7 d above the loaded edge and 3 d below the top of the wall face (8.3.1.3)",
                   10 * SCREW_D["S5x90"], hc, "mm"))
    res["predictions"]["gf_shelf_load_kg"] = W_gf / G
    res["assumptions"] = [a % d["gf_load_kg_per_unit"] if "%s kg per grid unit" in a else a for a in ASSUMPTIONS]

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
