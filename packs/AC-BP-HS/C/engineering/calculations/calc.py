#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Clamp, strength and stability calculations for AC-BP-HS (shaving horse).

The geometry comes from tools/build.py. Limit states after EN 1995-1-1, service
class 2. Digital checks only: they do not replace commissioning/acceptance-tests.md.
"""
import math

G = 9.81
C18 = {"name": "C18", "fmk": 18.0, "fvk": 3.4, "fc0k": 18.0, "rho_k": 320.0}
C24 = {"name": "C24", "fmk": 24.0, "fvk": 4.0, "fc0k": 21.0, "rho_k": 350.0}
KMOD, GAMMA_M, GAMMA_Q, GAMMA_G_FAV = 0.90, 1.3, 1.5, 0.9     # short-term, service class 2

ASSUMPTIONS = [
    "Clamp: the arms, crossbar and foot bar are one rigid frame turning on the pivot. The crossbar, free to turn, presses square to the table at the work's top face. The jaw angle is between the arms and the table's normal.",
    "Grip from foot push: moments about the pivot. Push x (pivot height less foot bar height) = grip x R x (sin b + mu cos b), b the jaw angle and R the crossbar's radius. The mu term is friction while the clamp closes, taken against the user. The foot push is taken as horizontal.",
    "Hold: friction at the crossbar and at the table, 2 x mu x grip. The pull on the work drags the crossbar towards the user and raises the grip further; that gain is not counted in the hold, and is counted in the strength checks.",
    "Friction 0.3: the low end of the US Wood Handbook's range for smooth dry wood (0.3 to 0.5); it gives 0.7 to 0.9 near fibre saturation. A wet, slimy or icy surface can be lower: bark and sap film are scraped off first (operating guide).",
    "HOLD-UPPER and REACH pass because of what is assumed, with little to spare: a pull over about 260 N on 45 mm work in the upper holes, or a user with legs shorter than the 5th percentile, is outside them. The lower holes hold 45 mm work with far more.",
    "Drawknife pull 250 N and foot push 350 N are assumptions, tested in T4. The pull itself draws the user forward by 250 N, which the feet take; the rest is the seat's friction.",
    "Strength: foot push 700 N (T5 applies it) and pull 400 N, factor 1.5, short-term, C18, k_mod 0.9, gamma_M 1.3.",
    "Bolts and rods: EN 1995-1-1 8.2.2 single shear (Johansen, no rope effect) with 0.9 of the thread's outer diameter, embedment at the force's angle to each member's grain, f_u 800 N/mm2. Screws beside a bolt are not counted.",
    "User: 120 kg, x 1.5 for sitting down hard, x 1.5.",
    "Beam: simply supported on the crosspieces; the clamp's own closed loop (crossbar down on the near posts, pivot up on the main posts) added at its full lever as if it fell at the same place as the user.",
    "Reach: seated leg reach as buttock to back of knee plus back of knee to sole, stretched to 95%, for women of the 5th percentile in US surveys (sources S8, S12), from the seat to the foot bar.",
]


def check(cid, title, action, resistance, unit, notes=""):
    u = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance, "unit": unit, "utilisation": u, "pass": u <= 1.0, "notes": notes}


def johansen(t1, t2, d, fh1, fh2, my):
    """EN 1995-1-1 8.2.2, expression (8.6): timber to timber, single shear, without the rope effect."""
    b, r = fh2 / fh1, t2 / t1
    k = fh1 * t1 * d
    m = [k, fh2 * t2 * d,
         k / (1 + b) * (math.sqrt(b + 2 * b * b * (1 + r + r * r) + b ** 3 * r * r) - b * (1 + r)),
         1.05 * k / (2 + b) * (math.sqrt(2 * b * (1 + b) + 4 * b * (2 + b) * my / (fh1 * d * t1 * t1)) - b),
         1.05 * fh1 * t2 * d / (1 + 2 * b) * (math.sqrt(2 * b * b * (1 + b) + 4 * b * (1 + 2 * b) * my / (fh1 * d * t2 * t2)) - b),
         1.15 * math.sqrt(2 * b / (1 + b)) * math.sqrt(2 * my * fh1 * d)]
    return min(m)


def embed(d, g, ang):
    """Embedment strength at an angle (radians) to the grain, softwood, (8.31) to (8.33)."""
    return 0.082 * (1 - 0.01 * d) * g["rho_k"] / ((1.35 + 0.015 * d) * math.sin(ang) ** 2 + math.cos(ang) ** 2)


def bolt_rd(dn, t1, t2, g, fu, a1=math.pi / 2, a2=math.pi / 2):
    d = 0.9 * dn
    return KMOD * johansen(t1, t2, d, embed(d, g, a1), embed(d, g, a2), 0.3 * fu * d ** 2.6) / GAMMA_M


def grain_angle(v, axis):
    """Angle (0 to 90 degrees) between a force and a member's grain, both as (x, z)."""
    c = abs(v[0] * axis[0] + v[1] * axis[1]) / (math.hypot(*v) * math.hypot(*axis))
    return math.acos(min(1.0, c))


def withdrawal_rd(lef, g):
    d = 6.0
    return KMOD * 0.52 * d ** -0.5 * lef ** -0.1 * g["rho_k"] ** 0.8 * d * lef * min(d / 8, 1) / GAMMA_M


def run(geo):
    res = _run(geo, C18)
    alt = _run(geo, C24)
    w = max((c for c in alt["checks"] if c["unit"] in ("N", "N/mm2")), key=lambda c: c["utilisation"])
    res["grade"] = "C18"
    res["sensitivity"] = {"grade": "C24", "max_util": w["utilisation"], "governing": w["id"], "all_pass": alt["all_pass"]}
    return res


def _run(geo, g):
    raw, p, lay, fx, du = geo["raw"], geo["p"], geo["raw"]["layout"], geo["raw"]["fixing"], geo["raw"]["duty"]
    t, d, mu, fu = geo["t"], geo["d"], du["friction"], fx["rod_fub"]
    C = []
    fmd = lambda h: KMOD * g["fmk"] * min((150.0 / h) ** 0.2, 1.3) / GAMMA_M  # noqa: E731

    # ---- the clamp
    for s in geo["states"]:
        sb, cb = math.sin(s["beta"]), math.cos(s["beta"])
        s["ratio"] = s["foot_lever"] / (s["R"] * (sb + mu * cb))
        s["hold"] = 2 * mu * s["ratio"] * du["design_foot_force"]
        F, T = GAMMA_Q * du["max_foot_force"], GAMMA_Q * du["max_pull"]
        s["Nd"] = (F * s["foot_lever"] + T / 2 * s["R"] * cb) / (s["R"] * sb)     # friction now helping, pull shared by two faces
        s["Fd"], s["Td"] = F, T
    lo, up = geo["states"][:2], geo["states"][2:]
    for cid, name, ss in (("HOLD-LOWER", "lower", lo), ("HOLD-UPPER", "upper", up)):
        s = min(ss, key=lambda q: q["hold"])
        C.append(check(cid, "Clamp, crossbar in the %s holes: drawknife pull against the least hold (work %g mm)" % (name, s["t"]), du["drawknife_pull"], s["hold"], "N",
                       "foot push %g N, friction %g, grip %.2f x the push" % (du["design_foot_force"], mu, s["ratio"])))
    for cid, tmax, gap, hang in (("OPEN-LOWER", p["work_change"], geo["open_gap"][0], geo["hang"][0]), ("OPEN-UPPER", p["work_max"], geo["open_gap"][1], geo["hang"][1])):
        C.append(check(cid, "Clamp hanging free: gap over the table against the thickest work, plus 5 mm", tmax + 5, gap, "mm", "hangs %.1f degrees from upright, by the weights of its parts" % math.degrees(hang)))
    hip = lay["table_near_x"] - du["belly_clear"] - du["body_depth"]
    face = lambda q: (q["foot"][0] - lay["strip_width"] / 2 * math.cos(q["phi"]), q["foot"][1] - lay["strip_width"] / 2 * math.sin(q["phi"]))  # noqa: E731
    dist = lambda q: math.hypot(face(q)[0] - hip, p["seat_height"] - face(q)[1])  # noqa: E731
    far = max(geo["states"], key=dist)
    C.append(check("REACH", "Small user: seat to the foot bar's face, at its farthest, against leg reach", dist(far),
                   0.95 * (du["leg_reach_popliteal"] + du["leg_reach_thigh"]), "mm", "back of the user %g mm from the seat's rear" % hip))
    # the crossbar on the bare table, upper hole: the farthest the arms can swing
    b0 = math.acos((geo["h"] + t / 2) / p["bar_radius_upper"]) - geo["alpha"]
    corner = geo["P"][0] + geo["arm_down"] * math.sin(b0) + d / 2 * math.cos(b0)
    C.append(check("CLEAR-FRONT", "Arms at the end of their swing against the front inner cleat, 20 mm clear", corner + 20, geo["xf"] - d, "mm", "crossbar on the bare table"))
    low = min(geo["P"][1] - geo["arm_down"] * math.cos(a) - d / 2 * math.sin(a) for a in (0.0, 0.1, 0.2, b0))
    C.append(check("CLEAR-NUTS", "Main post joint: washer, nut and thread inside the recess", 3 + 8.4 + 1, fx["recess_depth"], "mm", "the arms pass %g mm outside the posts" % lay["arm_washer"]))
    near = min(geo["P"][0] + (geo["P"][1] - geo["zb"] - 95) * math.tan(q) - d / 2 / math.cos(q) for q in (min(geo["hang"]), 0.0))
    C.append(check("CLEAR-NEAR", "Near post joint: washer's edge clear of the arms, which its nuts would strike", geo["xn"] + 15 + 10, near, "mm", "10 mm clear; arms upright"))
    C.append(check("CLEAR-FLOOR", "Lower ends of the arms: at least 25 mm above the floor", 25, low, "mm", "required vs actual"))

    # ---- strength: arms, rods, crossbar, table
    N = max(s["Nd"] for s in geo["states"])
    M_arm = max(s["Fd"] * s["foot_lever"] for s in geo["states"]) / 2
    hole = fx["hole12"]
    W_arm = t * (d ** 3 - hole ** 3) / (6 * d)
    C.append(check("ARM-BEND", "Arm: bending at the pivot hole, hard shove", M_arm / W_arm, fmd(d), "N/mm2", "%.0f N of foot push on two arms" % (GAMMA_Q * du["max_foot_force"])))
    C.append(check("ARM-NOTCH", "Arm: bending at the foot bar's notch, hard shove", GAMMA_Q * du["max_foot_force"] / 2 * t / 2 / (t * (d - lay["strip_width"]) ** 2 / 6), fmd(d), "N/mm2"))
    piv, bar, edge = [], [], []
    nx, nz = math.sin(geo["alpha"]), math.cos(geo["alpha"])
    for s in geo["states"]:
        ax = (-math.sin(s["phi"]), math.cos(s["phi"]))                  # the arm's grain
        q = (s["Fd"] + s["Nd"] * nx + s["Td"] / 2 * nz, s["Nd"] * nz + s["Td"] / 2 * nx)     # on the pivot
        w = (s["Nd"] * nx + s["Td"] / 2 * nz, s["Nd"] * nz)               # on the crossbar
        aq, aw = grain_angle(q, ax), grain_angle(w, ax)
        piv.append((math.hypot(*q) / 2, bolt_rd(12, t, t, g, fu, aq, grain_angle(q, (0, 1)))))
        bar.append((math.hypot(*w) / 2, bolt_rd(12, t, t, g, fu, aw, math.pi / 2)))
        edge.append((2 + 2 * math.sin(max(aq, aw))) * 12)
    Q = 2 * max(q[0] for q in piv)
    pw = max(piv, key=lambda q: q[0] / q[1])
    C.append(check("PIVOT-WOOD", "Pivot rod in arm and post: shear at each side", pw[0], pw[1], "N", "foot push, grip and pull together; force at its angle to each grain"))
    gap = lay["arm_washer"]
    fhd = KMOD * 0.082 * (1 - 0.108) * g["rho_k"] / (1.35 + 0.015 * 10.8) / GAMMA_M
    M_rod = Q / 2 * (gap + Q / 2 / (fhd * 10.8)) / 1.0
    W12 = math.pi * fx["rod12_d3"] ** 3 / 32
    C.append(check("PIVOT-ROD", "Pivot rod M12 8.8: bending across the washer gap, thread core", M_rod / W12, fx["rod_fyb"] / 1.0, "N/mm2", "taken as a cantilever from the post"))
    cbl = 2 * geo["yi"] - 2 * gap
    I_b = t ** 4 / 12 - math.pi * hole ** 4 / 64
    C.append(check("BAR-BEND", "Crossbar: bending between its ends, narrow work in the middle", N * cbl / 4 / (I_b / (t / 2)), fmd(t), "N/mm2", "grip %.0f N; the rod inside not counted" % N))
    bw = max(bar, key=lambda q: q[0] / q[1])
    C.append(check("BAR-ROD", "Crossbar rod in the arms: shear at each side", bw[0], bw[1], "N", "arm to crossbar"))
    W_t = 2 * lay["plank_width"] * t ** 2 / 6
    C.append(check("TABLE-BEND", "Table planks: bending between the posts under the grip", N * (geo["P"][0] - geo["xn"]) / 4 / W_t, fmd(t), "N/mm2"))
    s_far = max(s["s"] for s in geo["states"])
    x_c = geo["tb"](s_far, geo["h"])[0]
    C.append(check("TABLE-NEAR", "Crossbar's nearest contact to the user: not past the near post's edge", geo["xn"] - d / 2, x_c, "mm", "required vs actual"))
    r10 = bolt_rd(10, t, t, g, fu)
    lift = [s["Nd"] * nz + s["Td"] / 2 * nx - s["Nd"] * nz * max(0.0, geo["tb"](s["s"], geo["h"])[0] - geo["xn"]) / (geo["P"][0] - geo["xn"])
            for s in geo["states"]]                                      # the crossbar presses the table between the two pairs of posts
    C.append(check("POST-JOINT", "Main post to beam: grip lifting the pivot less its table load, M10 in each post", max(lift) / 2, bolt_rd(10, t - fx["recess_depth"], t, g, fu, 0.0), "N", "screws not counted; post thinned by the recess"))
    T = GAMMA_Q * du["max_pull"]
    C.append(check("POST-RACK", "Posts: pull and shove turning them over, taken as a couple between the two pairs", max(s["Fd"] for s in geo["states"]) * (geo["P"][1] - geo["z0"] - d / 2) / (geo["P"][0] - geo["xn"]) / 2, r10, "N", "M10 in each post"))

    # ---- the bench under the user
    U = GAMMA_Q * du["user_dynamic"] * du["user_mass"] * G
    span = geo["xf"] - geo["xr"]
    a = min(lay["seat_boards"] * d, span / 2) - geo["xr"]
    M_u = U * a * (span - a) / span
    M_l = N * (geo["P"][0] - geo["xn"])
    W_b = 2 * t * d ** 2 / 6
    C.append(check("BEAM-BEND", "Beam: user at the seat's front edge plus the clamp's loop", (M_u + M_l) / W_b, fmd(d), "N/mm2", "span %g mm" % span))
    A_n = 2 * t * 0.67 * d
    C.append(check("BEAM-SHEAR", "Beam: shear", 1.5 * (U + N) / A_n, KMOD * g["fvk"] / GAMMA_M, "N/mm2"))
    ls = math.radians(lay["leg_splay"])
    C.append(check("LEG-JOINT", "Leg to crosspiece: the user's weight on one trestle, M10 in each leg", U / 2 / math.cos(ls), r10, "N", "screws not counted"))
    W_c = t * d ** 2 / 6
    C.append(check("CROSS-BEND", "Crosspiece: the user's weight on one trestle, legs at its bolts", U / 2 * (lay["leg_bolt_y"] - t), W_c * fmd(d), "Nmm", "beam bearing at its edges"))
    ov = lay["seat_board_length"] / 2 - t
    C.append(check("SEAT-BEND", "Seat board: half the user's load on two boards' overhang", U / 2 * ov / (2 * d * t ** 2 / 6), fmd(t), "N/mm2"))
    lef = fx["screw_length"] - t - 6
    n_s = lay["seat_boards"]
    e1, e2 = t - 22, t + 22
    C.append(check("SEAT-SCREWS", "Seat screws: the whole load at 90 mm off centre", U * (90 - t) * e2 / (n_s * (e1 ** 2 + e2 ** 2)), withdrawal_rd(lef, g), "N", "%g mm of thread" % lef))
    fb = lay["foot_bar_length"] / 2 - geo["yi"] - t / 2
    sw = lay["strip_width"]
    C.append(check("FOOT-BAR", "Foot bar: one foot at its end, half the shove", GAMMA_Q * du["max_foot_force"] / 2 * fb / (t * sw ** 2 / 6), fmd(sw), "N/mm2"))
    M_x = GAMMA_Q * du["side_push"] * geo["z0"] / 2
    C.append(check("RACK", "Trestle to beam: a push along the horse at seat height, on the two screws into an inner cleat", M_x / 22.5 / 2, withdrawal_rd(lef, g), "N", "lever half the cleat's 45 mm; one trestle takes half; outer cleats and the user's weight not counted"))

    # ---- stability
    w = (du["light_user_mass"] + geo["mass_kg"]) * G
    C.append(check("TIP-SIDE", "Tipping sideways: push at seat height against a light user's weight", GAMMA_Q * du["side_push"] * p["seat_height"] / 1000, GAMMA_G_FAV * w * geo["leg_out"] / 1000, "Nm", "legs %.0f mm out" % geo["leg_out"]))
    back = hip + du["body_depth"] / 2
    C.append(check("TIP-BACK", "Tipping backwards: push at seat height against a light user's weight", GAMMA_Q * du["side_push"] * p["seat_height"] / 1000,
                   GAMMA_G_FAV * G * (du["light_user_mass"] * (back - geo["xr"] + t) + geo["mass_kg"] * p["beam_length"] / 2) / 1000, "Nm", "user %g mm from the seat's rear" % back))
    e = 120.0
    C.append(check("TIP-LEAN", "Tipping sideways: heavy user leaning over the seat's edge", du["user_mass"] * G * (e if e > 0 else 0) / 1000, GAMMA_G_FAV * (du["user_mass"] + geo["mass_kg"]) * G * geo["leg_out"] / 1000 / 1.0, "Nm", "weight %g mm off centre" % e))

    # ---- set-out, EN 1995-1-1 Tables 8.2 (screws) and 8.4 (bolts)
    for cid, what, need, have in (
            ("ARM-TOP", "arm, upper crossbar hole to the end (7d)", 84, lay["arm_end_above_top_hole"]),
            ("ARM-EDGE", "arm, 12 mm holes to the edge ((2 + 2 sin a)d, a from the grain)", max(edge), d / 2),
            ("POST-TOP", "main post, pivot hole to the sloping top on the centreline (7d)", 84, geo["under"](geo["P"][0]) - geo["P"][1]),
            ("POST-END", "posts, bolt to the lower end (80 mm)", 80, lay["post_below_bolt"]),
            ("POST-EDGE", "beam and posts, M10 to the edge (4d)", 40, d / 2),
            ("LEG-END", "leg, M10 to the top cut (4d)", 40, d / 2 / math.cos(ls)),
            ("JOINT-EDGE", "screws beside the bolt to the edge (3d)", 18, d / 2 - max(fx["joint_dx"], fx["joint_dz"])),
            ("JOINT-BOLT", "screws to the bolt (4d of M10)", 40, math.hypot(fx["joint_dx"], fx["joint_dz"])),
            ("BEARER", "bearer clear of the pivot rod's hole", hole / 2, geo["h"] - t - lay["strip_width"])):
        C.append(check("SETOUT-" + cid, "Set-out: " + what, need, have, "mm", "required vs actual"))
    return {"checks": C, "all_pass": all(c["pass"] for c in C), "assumptions": ASSUMPTIONS}
