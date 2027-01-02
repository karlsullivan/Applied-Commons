#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Calculations for AC-BP-PT revision B (modular polytunnel with a timber frame).

    python3 engineering/calculations/calc.py [PACK_DIR]

Reads design/parameters.json; writes results.json and results.md beside this file. One frame is solved as
a plane frame (linear elastic, bending and axial stiffness): hinges at the ground and at the ridge, stiff
eaves. The solver is checked first against a hand formula. Wind pressure, screw capacity and buckling come
from the AC calculation library (accalc version 3), copied beside this file. The geometry is checked by
tools/model.py. Digital checks do not replace the tests in commissioning/acceptance-tests.md.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import accalc  # noqa: E402
from accalc.fasteners import embedding_nail, johansen_timber, yield_moment  # noqa: E402
from accalc.report import check  # noqa: E402
from accalc.wind import peak_pressure  # noqa: E402

ASSUMPTIONS = [
    "A1: timber, boards and film weigh 0.06 kN on each metre of frame.",
    "A2: snow slides off the 45 degree film: shape factor 0.4, on both slopes or half of it on one. Wind with doors and sides shut: inside pressure +0.2 or -0.3.",
    "A3: garden soil of 17 kN/m3 and 30 degrees friction, well tamped round the stubs; it carries 100 kN/m2 at 700 mm depth.",
    "A4: a deck screw 4.5 mm has a 3.0 mm core and steel of 600 N/mm2; birch plywood has 630 kg/m3 and 35 N/mm2 on edge. These are low values, not the makers'.",
    "A5: frost is not calculated. The stubs end above the depth of frost and can lift.",
]


def load(pack):
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        if isinstance(node, dict):
            return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
        return node
    return plain(json.loads(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()[:12]


def solve(K, F):
    n = len(F)
    A = [K[i][:] + [F[i]] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        for r in range(i + 1, n):
            m = A[r][i] / A[i][i]
            if m:
                for k in range(i, n + 1):
                    A[r][k] -= m * A[i][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (A[i][n] - sum(A[i][k] * x[k] for k in range(i + 1, n))) / A[i][i]
    return x


def frame(pts, hinges, loads, E, A, I, n=10):
    """Plane frame along the points pts (mm), pinned at both ends, with hinges at the listed points.
    loads[m] = (qy, qz) N/mm of member length on member m. Returns member lists of (s, N, V, M),
    the two support reactions (Ry, Rz) and the displacement at each point."""
    nodes, el, dof = [], [], 0
    prev = None
    at = {}
    for m in range(len(pts) - 1):
        (y0, z0), (y1, z1) = pts[m], pts[m + 1]
        L = math.hypot(y1 - y0, z1 - z0)
        for i in range(n + 1):
            if i == 0 and prev is not None:
                nd = prev if m not in hinges else (prev[0], prev[1], dof)
                if m in hinges:
                    dof += 1
            else:
                nd = (dof, dof + 1, dof + 2)
                dof += 3
            nodes.append(nd)
            if i:
                el.append((m, last, nd, L / n, (y1 - y0) / L, (z1 - z0) / L))
            last = nd
            if i in (0, n):
                at[m if i == 0 else m + 1] = nd
        prev = nd
    K = [[0.0] * dof for _ in range(dof)]
    F = [0.0] * dof
    st = []
    for m, a, b, h, c, s in el:
        ea, ei = E * A / h, E * I / h ** 3
        kl = [[ea, 0, 0, -ea, 0, 0], [0, 12 * ei, 6 * h * ei, 0, -12 * ei, 6 * h * ei], [0, 6 * h * ei, 4 * h * h * ei, 0, -6 * h * ei, 2 * h * h * ei],
              [-ea, 0, 0, ea, 0, 0], [0, -12 * ei, -6 * h * ei, 0, 12 * ei, -6 * h * ei], [0, 6 * h * ei, 2 * h * h * ei, 0, -6 * h * ei, 4 * h * h * ei]]
        R = [[c, s, 0, 0, 0, 0], [-s, c, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, c, s, 0], [0, 0, 0, -s, c, 0], [0, 0, 0, 0, 0, 1]]
        qy, qz = loads[m]
        ql, qt = qy * c + qz * s, -qy * s + qz * c
        fl = [ql * h / 2, qt * h / 2, qt * h * h / 12, ql * h / 2, qt * h / 2, -qt * h * h / 12]
        d = list(a) + list(b)
        kr = [[sum(kl[i][k] * R[k][j] for k in range(6)) for j in range(6)] for i in range(6)]
        for i in range(6):
            F[d[i]] += sum(R[k][i] * fl[k] for k in range(6))
            for j in range(6):
                K[d[i]][d[j]] += sum(R[k][i] * kr[k][j] for k in range(6))
        st.append((d, kr, fl))
    fixed = [at[0][0], at[0][1], at[len(pts) - 1][0], at[len(pts) - 1][1]]
    free = [i for i in range(dof) if i not in fixed]
    u = [0.0] * dof
    for i, x in zip(free, solve([[K[i][j] for j in free] for i in free], [F[i] for i in free])):
        u[i] = x
    reac = [sum(K[i][j] * u[j] for j in range(dof)) - F[i] for i in fixed]
    out = [[] for _ in range(len(pts) - 1)]
    for (m, a, b, h, c, s), (d, kr, fl) in zip(el, st):
        f = [sum(kr[i][j] * u[d[j]] for j in range(6)) - fl[i] for i in range(6)]
        k = len(out[m])
        if not k:
            out[m].append((0.0, f[0], f[1], -f[2]))
            k = 1
        out[m].append((k * h, -f[3], -f[4], f[5]))
    return out, reac, {k: (u[x[0]], u[x[1]]) for k, x in at.items()}


def run(p):
    c, h, d, m = (p[k] for k in ("controlled", "hardware", "duty", "materials"))
    out, note = [], {}

    def add(title, action, resistance, unit, text):
        out.append(check("S%d" % (len(out) + 1), title, action, resistance, unit, text))

    b, dep = c["tb"], c["td"]
    A, I, W = b * dep, b * dep ** 3 / 12, b * dep ** 2 / 6
    a, ze, zf = c["half_width"], c["eave_z"], 150.0
    pts = [(-a, zf), (-a, ze), (0, ze + a), (a, ze), (a, zf)]
    s = c["frame_pitch"] / 1000                                   # m
    # check of the solver: pinned portal with stiff corners, uniform load on the beam: H = q L^2 / (4 h (2k+3)), k = h/L
    q, L0, h0 = 1.0, 3000.0, 1500.0
    _, r0, _ = frame([(0, 0), (0, h0), (L0, h0), (L0, 0)], (), [(0, 0), (0, -q), (0, 0)], m["E"], A * 1000, I)
    H0 = q * L0 ** 2 / (4 * h0 * (2 * h0 / L0 + 3))
    if abs(r0[0] - H0) > 0.01 * H0:
        raise SystemExit("frame solver: thrust %.1f, formula %.1f" % (r0[0], H0))
    note["solver_error_percent"] = round(100 * (r0[0] / H0 - 1), 3)

    qp = peak_pressure(d["wind_vb"], d["terrain"], (ze + a) / 1000)[0] / 1000       # kN/m2
    c45 = math.cos(math.radians(45))
    g = d["self"]
    # outward normals of the four faces; wind from the left
    nrm = [(-1, 0), (-c45, c45), (c45, c45), (1, 0)]

    def wind(cpe, cpi):
        return [(-(e - cpi) * qp * s * ny, -(e - cpi) * qp * s * nz) for e, (ny, nz) in zip(cpe, nrm)]
    roof = d["mu"] * d["snow_sk"] * s * c45
    G = [(0, -g)] * 4
    S = {"snow both": [(0, 0), (0, -roof), (0, -roof), (0, 0)], "snow left": [(0, 0), (0, -roof), (0, -roof / 2), (0, 0)]}
    WI = {"wind across, suction inside": wind((0.8, 0.7, -0.3, -0.5), -0.3), "wind across, pressure inside": wind((0.8, 0.7, -0.3, -0.5), 0.2),
          "wind across, windward roof 0": wind((0.8, 0.0, -0.3, -0.5), 0.2), "wind along": wind((-1.2, -1.2, -1.2, -1.2), 0.2)}
    gg, gl, gq, ps, pw = d["gamma_G"], d["gamma_G_low"], d["gamma_Q"], d["psi_snow"], d["psi_wind"]
    cases = []
    for sn, sv in S.items():
        cases.append((sn, m["k_mod_snow"], [(gg, G), (gq, sv)]))
        for wn in ("wind across, suction inside", "wind across, pressure inside"):
            cases.append((sn + " + " + wn, m["k_mod_wind"], [(gg, G), (gq, sv), (gq * pw, WI[wn])]))
            cases.append((wn + " + " + sn, m["k_mod_wind"], [(gg, G), (gq, WI[wn]), (gq * ps, sv)]))
    for wn, wv in WI.items():
        cases.append((wn, m["k_mod_wind"], [(gl, G), (gq, wv)]))
        cases.append((wn + ", heavy", m["k_mod_wind"], [(gg, G), (gq, wv)]))

    def total(parts):
        return [(sum(f * v[i][0] for f, v in parts), sum(f * v[i][1] for f, v in parts)) for i in range(4)]
    de = 1.1 * h["screw_root_d"]
    my = yield_moment(de, m["screw_f_u"])
    fp = 0.11 * m["ply_rho_k"] * de ** -0.3
    ft = embedding_nail(de, m["rho_k"], True)
    fb = embedding_nail(de, m["rho_board"], True)
    fax = m["screw_f_head_k"] * m["screw_head"] ** 2          # the head pulls through before the thread pulls out
    r_ply = johansen_timber(c["plate_t"], h["screw45"] - c["plate_t"], de, fp, my, beta=ft / fp, fax_rk=fax, rope_share=1.0)[0]
    r_board = johansen_timber(c["board_t"], h["screw55"] - c["board_t"], de, fb, my, beta=ft / fb)[0]
    r_lap = johansen_timber(b, h["screw75"] - b, de, ft, my)[0]
    nc, nr = h["columns"], h["rows"]
    xy = [((i - (nc - 1) / 2) * h["column_pitch"], (j - (nr - 1) / 2) * h["row_pitch"]) for i in range(nc) for j in range(nr)]
    sr2 = 2 * sum(x * x + y * y for x, y in xy)
    ng = 2 * nc * nr
    xg = h["first"] + (nc - 1) / 2 * h["column_pitch"] + h["offset"] / 2     # joint to the group's middle
    i_ = dep / math.sqrt(12)
    lam = 2.5 * (ze - zf) / i_
    lrel = lam / math.pi * math.sqrt(m["f_c0_k"] / m["E05"])
    kk = 0.5 * (1 + 0.2 * (lrel - 0.3) + lrel ** 2)
    kc = 1 / (kk + math.sqrt(kk ** 2 - lrel ** 2))
    kh = min((150 / dep) ** 0.2, 1.3)
    best = {}

    def top(key, util, *rest):
        if key not in best or util > best[key][0]:
            best[key] = (util,) + rest

    def group_moment(mem, at_end):
        """Bending moment where the screw group has its middle, xg from the eave."""
        L = mem[-1][0]
        x = L - xg if at_end else xg
        for (s0, _, _, m0), (s1, _, _, m1) in zip(mem, mem[1:]):
            if s0 <= x <= s1:
                return abs(m0 + (m1 - m0) * (x - s0) / (s1 - s0))
        return 0.0
    for name, kmod, parts in cases:
        res, R, _ = frame(pts, (2,), total(parts), m["E"], A, I)
        k = kmod / m["gamma_M"]
        for mi, mem in enumerate(res):
            for sx, N, V, M in mem:
                cu = max(-N, 0) / A / (kc * m["f_c0_k"] * k)
                top("bend", abs(M) / W / (m["f_m_k"] * kh * k) + cu, name, M, N)
                top("shear", 1.5 * abs(V) / (A * 0.67) / (m["f_v_k"] * k), name, V)
        for j, side in ((0, 1), (3, 0)):                      # eaves: end of post 0, start of post 3
            pm = res[j]
            M = abs(pm[-1][3] if side else pm[0][3])
            N, V = (pm[-1][1], pm[-1][2]) if side else (pm[0][1], pm[0][2])
            Mg = max(group_moment(res[j], side), group_moment(res[j + 1] if side else res[j - 1], not side))
            one = max(math.hypot(abs(V) / ng + Mg * abs(x) / sr2, abs(N) / ng + Mg * abs(y) / sr2) for x, y in xy)
            top("eave", one / (r_ply * k), name, one, r_ply * k, M)
            top("plate", M / (2 * c["plate_t"] * c["plate_w"] ** 2 / 6) / (m["ply_f_m"] * k), name, M)
        rn, rv = res[1][-1][1], res[1][-1][2]
        top("ridge", math.hypot(rn, rv) / (2 * h["ridge_screws"]) / (r_ply * k), name, math.hypot(rn, rv))
        for Ry, Rz in ((R[0], R[1]), (R[2], R[3])):
            top("down", max(Rz, 0), name)
            top("up", max(-Rz, 0), name)
            top("side", abs(Ry), name)
            top("lap", math.hypot(Ry, Rz) / h["lap_screws"] / (r_lap * k), name, math.hypot(Ry, Rz), r_lap * k)
    B = best
    add("posts and rafters do not break, buckling included", B["bend"][0], 1.0, "-", "%s; moment %.3f kNm, force %.2f kN" % (B["bend"][1], abs(B["bend"][2]) / 1e6, B["bend"][3] / 1000))
    add("posts and rafters do not shear", B["shear"][0], 1.0, "-", B["shear"][1])
    add("the screws of an eave hold", B["eave"][2], B["eave"][3], "N", "%s; %.3f kNm at the joint; %d screws in each member, both faces" % (B["eave"][1], B["eave"][4] / 1e6, ng))
    add("the eave plates do not break", B["plate"][0], 1.0, "-", B["plate"][1])
    add("the screws of the ridge hold", B["ridge"][0], 1.0, "-", "%s; %.2f kN" % (B["ridge"][1], B["ridge"][2] / 1000))
    add("the screws between post and stub hold", B["lap"][2] / h["lap_screws"], B["lap"][3], "N", B["lap"][1])
    foot = dep * b + 2 * b * c["cleat_length"]
    add("the soil carries a stub", B["down"][0] / foot * 1000, m["soil_bearing"], "kN/m2", "%s; %.2f kN on stub and two cleats" % (B["down"][1], B["down"][0] / 1000))
    D = c["stub_depth"] / 1000 - dep / 1000
    top_a = (3 * b / 1000 + 0.5 * D) * (c["cleat_length"] / 1000 + 0.5 * D)
    bot_a = 3 * b / 1000 * c["cleat_length"] / 1000
    wedge = D / 3 * (top_a + bot_a + math.sqrt(top_a * bot_a)) * m["soil_gamma"] * 1000
    add("the soil above the cleats holds a stub down", B["up"][0], d["gamma_G_low"] * wedge, "N", "%s; soil spreading 1 in 4 above the cleats" % B["up"][1])
    cl = johansen_timber(b, h["screw75"] - b, de, ft, my)[0]
    add("the cleats stay on the stub", max(B["down"][0] * (1 - dep * b / foot), B["up"][0]) / h["cleat_screws"], cl * m["k_mod_snow"] / m["gamma_M"], "N", "%d screws" % h["cleat_screws"])
    Lp = c["stub_depth"] / 1000
    Hu = 0.5 * m["soil_gamma"] * (b / 1000) * Lp ** 3 * 3 * m["soil_kp"] / (zf / 1000 + Lp) * 1000
    zh = (c["heel_top"] + c["base_w"] / 2) / 1000
    heel = 3 * m["soil_kp"] * m["soil_gamma"] * zh * (c["heel_length"] - b) / 1000 * c["base_w"] / 1000 * (Lp - zh) / (zf / 1000 + Lp) * 1000
    add("the soil holds a stub sideways", B["side"][0], (Hu + heel) / 1.4, "N", "%s; Broms' formula for a short stiff post, with the heel board; safety 1.4" % B["side"][1])
    up = gq * 1.4 * qp * a / 1000 * s * 1000                  # N at each frame: roof film pulling up on one hip board
    kw = m["k_mod_wind"] / m["gamma_M"]
    add("the hip boards hold the roof film", up / h["hip_screws"], r_board * kw, "N", "wind along the tunnel; %.0f N at each post" % up)
    add("the battens hold the roof film", up / (s * 1000 / h["clamp_pitch"]), r_board * kw, "N", "a screw every %.0f mm" % h["clamp_pitch"])
    face = (2 * a * (ze - 0) + a * a) / 1e6
    Fw = gq * 1.1 * qp * face / 2 * 1000                      # N: half of the end's wind reaches the eaves and roof
    ang = math.atan((ze - 200) / c["frame_pitch"])
    br = Fw / 4 / math.cos(ang)
    add("the diagonal boards hold the tunnel lengthwise", br / h["brace_screws"], r_board * kw, "N", "%.0f N on both ends' faces, shared by four side braces" % Fw)
    ws = gq * 1.1 * qp * (a * 1000 / 1000 / 1000 * 1.0)       # kN/m on a door stud, half the end's width at most
    Ls = ze + a - c["stud_x"] - dep / 2 * math.sqrt(2)
    add("a door stud does not break", ws * Ls ** 2 / 8 / W, m["f_m_k"] * kh * kw, "N/mm2", "%.2f kN/m over %.0f mm" % (ws, Ls))
    # stiffness, unfactored
    _, _, u = frame(pts, (2,), total([(1, G), (1, S["snow both"])]), m["E"], A, I)
    add("the ridge sinks little under full snow", -u[2][1] * 1.5, 2 * a / 100, "mm", "elastic %.1f mm, half as much again for creep and slip; limit span / 100, own choice" % -u[2][1])
    _, _, u = frame(pts, (2,), total([(1, G), (1, WI["wind across, suction inside"])]), m["E"], A, I)
    add("the frame leans little in the wind", abs(u[2][0]) * 1.5, (ze + a) / 60, "mm", "ridge, elastic %.1f mm, half as much again for slip in the joints; limit height / 60, own choice" % abs(u[2][0]))
    # snow that does not slide: factor 0.8
    stick = [(0, 0), (0, -0.8 / d["mu"] * roof), (0, -0.8 / d["mu"] * roof), (0, 0)]
    res, R_, _ = frame(pts, (2,), total([(gg, G), (gq, stick)]), m["E"], A, I)
    Ms, Ns, Vs = group_moment(res[0], True), res[0][-1][1], res[0][-1][2]
    ks = m["k_mod_snow"] / m["gamma_M"]
    note["stick_eave"] = round(max(math.hypot(abs(Vs) / ng + Ms * abs(x) / sr2, abs(Ns) / ng + Ms * abs(y) / sr2) for x, y in xy) / (r_ply * ks), 2)
    note["stick_timber"] = round(max(abs(M) for mem in res for _, _, _, M in mem) / W / (m["f_m_k"] * kh * ks), 2)
    one = max(math.hypot(abs(Vs) / ng + Ms * abs(x) / sr2, abs(Ns) / ng + Ms * abs(y) / sr2) for x, y in xy)
    add("the screws of an eave hold snow that does not slide", one, r_ply * ks, "N", "shape factor 0.8 x 1.75 kN/m2 = 1.40 kN/m2 on plan, both slopes, times 1.5; no wind; %.3f kNm" % (Ms / 1e6))
    top_m = max(abs(M) / W / (m["f_m_k"] * kh * ks) + max(-N, 0) / A / (kc * m["f_c0_k"] * ks) for mem in res for _, N, _, M in mem)
    add("posts and rafters hold snow that does not slide", top_m, 1.0, "-", "the same load, buckling included")
    foot_s = max(R_[1], R_[3])
    add("the soil carries a stub under snow that does not slide", foot_s / foot * 1000, m["soil_bearing"] * 1.4, "kN/m2", "%.2f kN; a rare load: 1.4 times the value of S7, still under what breaks firm soil" % (foot_s / 1000))
    n = c["frames"]
    note.update(qp_N_m2=round(qp * 1000), snow_roof_kN_m2=round(d["mu"] * d["snow_sk"], 2), area_m2=round(2 * (a + dep / 2) * ((n - 1) * c["frame_pitch"] + b) / 1e6, 1),
                kc=round(kc, 2), screw_ply_Rk_N=round(r_ply), screw_board_Rk_N=round(r_board), up_kN=round(B["up"][0] / 1000, 2), down_kN=round(B["down"][0] / 1000, 2), side_kN=round(B["side"][0] / 1000, 2), cases=len(cases))
    return out, note


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    p, sha12 = load(pack)
    checks, note = run(p)
    ok = all(x["pass"] for x in checks)
    gov = max(checks, key=lambda x: x["utilisation"])
    res = {"pack": p["document"]["id"], "revision": p["document"]["revision"], "parameters_sha256_12": sha12, "calc_library": accalc.VERSION,
           "checks": checks, "calc_checks_pass": ok, "governing_utilisation": round(gov["utilisation"], 3), "governing_check": gov["id"],
           "notes": note, "assumptions": ASSUMPTIONS}
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    L = ["# Calculations: AC-BP-PT revision B", "",
         "Written by `calc.py` from `design/parameters.json` (sha256 `%s`), with accalc version %s. The geometry checks are in `design/model-report.md`." % (sha12, accalc.VERSION), "",
         "| ID | Check | Action | Resistance | Utilisation | Pass |", "|---|---|---|---|---|---|"]
    L += ["| %s | %s | %.4g %s | %.4g %s | %.2f | %s |" % (x["id"], x["title"], x["action"], x["unit"], x["resistance"], x["unit"], x["utilisation"], "yes" if x["pass"] else "**NO**") for x in checks]
    L += ["", "Governing: %s at %.2f." % (gov["id"], gov["utilisation"]), "", "## Basis of each check", ""]
    L += ["- **%s:** %s." % (x["id"], x["notes"]) for x in checks]
    L += ["", "## Loads and method", "", "- Snow on the ground 1.75 kN/m2; on the roof %.2f kN/m2 on plan." % note["snow_roof_kN_m2"],
          "- Wind peak pressure %d N/m2 at the ridge, open country." % note["qp_N_m2"],
          "- One frame is solved in %d load cases. Hinges at the ground and at the ridge; stiff eaves. The solver gives the thrust of a rectangular portal within %.2f %% of the hand formula." % (note["cases"], abs(note["solver_error_percent"])),
          "- On one leg at most: %.2f kN down, %.2f kN up, %.2f kN sideways, factors included." % (note["down_kN"], note["up_kN"], note["side_kN"]),
          "- Snow that sticks and does not slide is S17 to S19. Drifts are not calculated.",
          "- Under suction the film lifts off the rafters and pulls at the hip boards. The frame is solved with the suction on the rafters, which bends them more.",
          "", "## Assumptions", ""] + ["- " + x for x in ASSUMPTIONS] + [""]
    with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("AC-BP-PT revision B: %d checks, %s; governing %s %.3f" % (len(checks), "PASS" if ok else "FAIL", gov["id"], gov["utilisation"]))
    for x in checks:
        print("  %s %.3f %s%s | %s" % (x["id"], x["utilisation"], x["title"], "" if x["pass"] else "  <-- FAIL", x["notes"][:90]))
    print(json.dumps(note))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
