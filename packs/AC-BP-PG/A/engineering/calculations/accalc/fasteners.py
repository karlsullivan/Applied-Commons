# SPDX-License-Identifier: GPL-3.0-or-later
"""Dowel-type fasteners in timber: screws, nails and bolts (EN 1995-1-1 section 8)."""
import math

from .method import OutOfScope, method, scope

# EN 1995-1-1 8.2.2(2): the rope-effect contribution may not exceed this share of the Johansen part.
ROPE_SHARE = {"round nail": 0.15, "square nail": 0.25, "other nail": 0.5, "screw": 1.0, "bolt": 0.25, "dowel": 0.0}
FU_SCREW = 500.0   # N/mm2: the packs' conservative tensile strength of screw wire
FU_BOLT_46 = 400.0  # N/mm2: property class 4.6


@method(basis="EN 1995-1-1:2004+A1:2008 8.3.1.1 eqs. (8.15), (8.16); 8.7.1(4) for screws d <= 6 mm",
        inputs={"d": "mm (effective diameter for screws)", "rho_k": "kg/m3", "predrilled": "bool"},
        output="N/mm2",
        assumptions=["nails, and screws treated as nails (EN 1995-1-1 8.7.1)"],
        limits=["d <= 8 mm (nail rules)", "softwood"])
def embedding_nail(d, rho_k, predrilled=True):
    """Characteristic embedment strength for nails and small screws."""
    return 0.082 * (1 - 0.01 * d) * rho_k if predrilled else 0.082 * rho_k * d ** -0.3


@method(basis="EN 1995-1-1:2004+A1:2008 8.5.1.1 eqs. (8.31)-(8.33)",
        inputs={"d": "mm", "rho_k": "kg/m3", "alpha": "degrees between force and grain"},
        output="N/mm2",
        assumptions=["softwood: k_90 = 1.35 + 0.015 d"],
        limits=["bolts and dowels up to 30 mm"])
def embedding_bolt(d, rho_k, alpha=0.0):
    """Characteristic embedment strength for bolts at an angle to the grain."""
    f0 = 0.082 * (1 - 0.01 * d) * rho_k
    k90 = 1.35 + 0.015 * d
    a = math.radians(alpha)
    return f0 / (k90 * math.sin(a) ** 2 + math.cos(a) ** 2)


@method(basis="EN 1995-1-1:2004+A1:2008 eqs. (8.14) and (8.30)",
        inputs={"d": "mm (effective diameter for screws)", "fu": "N/mm2"},
        output="Nmm",
        assumptions=["round nails, screws through their effective diameter, and bolts"],
        limitations=["where a screw's ETA gives M_y,k, use that instead"])
def yield_moment(d, fu):
    """Characteristic fastener yield moment 0.3 f_u d^2.6."""
    return 0.3 * fu * d ** 2.6


@method(basis="EN 1995-1-1:2004+A1:2008 8.2.2 eq. (8.6), rope effect 8.2.2(2)",
        inputs={"t1": "mm, headside", "t2": "mm, pointside", "d": "mm", "fh1": "N/mm2, member 1", "my": "Nmm",
                "beta": "- (f_h,2 / f_h,1)", "fax_rk": "N, withdrawal for the rope effect", "rope_share": "-"},
        output="(N, failure mode a-f)",
        assumptions=["single shear, timber to timber or panel to timber"],
        limitations=["rope effect only when fax_rk and rope_share are given (ROPE_SHARE by fastener)"])
def johansen_timber(t1, t2, d, fh1, my, beta=1.0, fax_rk=0.0, rope_share=0.0):
    """Characteristic lateral capacity per shear plane per fastener (Johansen)."""
    b, r = beta, t2 / t1
    j = {
        "a": fh1 * t1 * d,
        "b": b * fh1 * t2 * d,
        "c": fh1 * t1 * d / (1 + b) * (math.sqrt(b + 2 * b * b * (1 + r + r * r) + b ** 3 * r * r) - b * (1 + r)),
        "d": 1.05 * fh1 * t1 * d / (2 + b) * (math.sqrt(2 * b * (1 + b) + 4 * b * (2 + b) * my / (fh1 * d * t1 * t1)) - b),
        "e": 1.05 * fh1 * t2 * d / (1 + 2 * b) * (math.sqrt(2 * b * b * (1 + b) + 4 * b * (1 + 2 * b) * my / (fh1 * d * t2 * t2)) - b),
        "f": 1.15 * math.sqrt(2 * b / (1 + b)) * math.sqrt(2 * my * fh1 * d),
    }
    for m in "cdef":
        j[m] += min(fax_rk / 4.0, rope_share * j[m])
    mode = min(j, key=j.get)
    return j[mode], mode


@method(basis="EN 1995-1-1:2004+A1:2008 8.2.3 eqs. (8.9), (8.10) and 8.2.3(1) interpolation",
        inputs={"t_steel": "mm", "t1": "mm, timber", "d": "mm", "fh1": "N/mm2", "my": "Nmm",
                "fax_rk": "N", "rope_share": "-"},
        output="(N, failure mode)",
        assumptions=["single shear, steel plate to timber; thin plate t <= 0.5 d, thick t >= d (hole tolerance < 0.1 d), linear between"])
def steel_plate(t_steel, t1, d, fh1, my, fax_rk=0.0, rope_share=0.0):
    """Characteristic lateral capacity of a steel-to-timber fastener in single shear."""
    def rope(x):
        return x + min(fax_rk / 4.0, rope_share * x)
    thin = {"a": 0.4 * fh1 * t1 * d, "b": rope(1.15 * math.sqrt(2 * my * fh1 * d))}
    thick = {"c": fh1 * t1 * d,
             "d": rope(fh1 * t1 * d * (math.sqrt(2 + 4 * my / (fh1 * d * t1 * t1)) - 1)),
             "e": rope(2.3 * math.sqrt(my * fh1 * d))}
    k = min(max((t_steel - 0.5 * d) / (0.5 * d), 0.0), 1.0)
    mt, mk = min(thin, key=thin.get), min(thick, key=thick.get)
    if k == 0.0:
        return thin[mt], "thin plate " + mt
    if k == 1.0:
        return thick[mk], "thick plate " + mk
    return thin[mt] + k * (thick[mk] - thin[mt]), "interpolated %s/%s" % (mt, mk)


@method(basis="EN 1995-1-1:2004+A1:2008 2.4.3 eq. (2.17)",
        inputs={"rk": "N", "k_mod": "-", "gamma_m": "-"},
        output="N")
def design(rk, k_mod, gamma_m=1.3):
    """Design resistance from a characteristic one."""
    return k_mod * rk / gamma_m


@method(basis="EN 1995-1-1:2004+A1:2008 8.7.2 eqs. (8.38)-(8.40)",
        inputs={"d": "mm, outer thread diameter", "lef": "mm, threaded length in the pointside member",
                "rho_k": "kg/m3", "alpha": "degrees between screw axis and grain", "n_ef": "-",
                "allow_extrapolation": "bool"},
        output="dict: FaxRk N, lef mm, extrapolated bool",
        assumptions=["softwood; inner/outer thread diameter 0.6-0.75"],
        limits=["6 mm <= d <= 12 mm", "lef >= 6 d (8.7.2(3))"],
        limitations=["outside the limits only as an estimate (allow_extrapolation): use the screw's ETA where there is one"])
def screw_withdrawal(d, lef, rho_k, alpha=90.0, n_ef=1.0, allow_extrapolation=False):
    """Characteristic withdrawal capacity of a screw (EN 1995-1-1 formula)."""
    ex = scope(6.0 <= d <= 12.0, "EN 1995-1-1 eq. (8.39) covers 6 to 12 mm screws, not %s mm" % d, allow_extrapolation)
    ex = scope(lef >= 6 * d, "threaded penetration %s mm is under 6 d" % lef, allow_extrapolation) or ex
    fax = 0.52 * d ** -0.5 * lef ** -0.1 * rho_k ** 0.8
    a = math.radians(alpha)
    rk = n_ef * min(d / 8.0, 1.0) * fax * d * lef / (1.2 * math.cos(a) ** 2 + math.sin(a) ** 2)
    return {"FaxRk": rk, "lef": lef, "extrapolated": ex}


@method(basis="screw ETA values (for example ETA-11/0030, Rotho Blaas HBS); EN 1993-1-1 gamma_M2 for tension",
        inputs={"d": "mm", "lef": "mm", "b": "mm, thread length", "rho_k": "kg/m3", "fax_k": "N/mm2 at rho_a",
                "rho_a": "kg/m3", "ftens": "N", "k_mod": "-", "gamma_m": "-", "gamma_steel": "-",
                "dk": "mm, head diameter", "fhead_k": "N/mm2 at rho_a", "head_rho_k": "kg/m3, headside timber"},
        output="dict: FaxRk, FaxRd_thread, FtensRd, FheadRk (when the head bears on timber), FaxRd in N; lef mm",
        assumptions=["axis at 90 degrees to the grain", "the ETA's own f_ax,k, f_head,k, f_tens,k and rho_a"],
        limits=["the screw types, sizes and timber the ETA covers"])
def screw_axial_eta(d, lef, b, rho_k, fax_k, rho_a, ftens, k_mod, gamma_m=1.3, gamma_steel=1.25,
                    dk=None, fhead_k=None, head_rho_k=None):
    """Design axial capacity of a screw from its ETA: thread withdrawal, head pull-through and tension."""
    lef = min(lef, b)
    rk = fax_k * d * lef * (rho_k / rho_a) ** 0.8
    out = {"FaxRk": rk, "lef": lef, "FaxRd_thread": k_mod * rk / gamma_m, "FtensRd": ftens / gamma_steel}
    rd = min(out["FaxRd_thread"], out["FtensRd"])
    if head_rho_k:
        out["FheadRk"] = fhead_k * dk ** 2 * (head_rho_k / rho_a) ** 0.8
        rd = min(rd, k_mod * out["FheadRk"] / gamma_m)
    out["FaxRd"] = rd
    return out


@method(basis="EN 1995-1-1:2004+A1:2008 8.5.2(2)",
        inputs={"fc90k": "N/mm2", "washer_d": "mm, outer", "hole_d": "mm"},
        output="N",
        assumptions=["round washer; bearing at 3 f_c,90,k"])
def washer_bearing(fc90k, washer_d, hole_d):
    """Characteristic bearing capacity of a washer under a bolt (its axial capacity for the rope effect)."""
    return 3.0 * fc90k * math.pi / 4 * (washer_d ** 2 - hole_d ** 2)


@method(basis="EN 1995-1-1:2004+A1:2008 8.1.4 eq. (8.4)",
        inputs={"b": "mm, member thickness", "h": "mm, member depth", "he": "mm, loaded-edge distance to the farthest fastener"},
        output="N",
        assumptions=["softwood, w = 1"])
def splitting(b, h, he):
    """Characteristic splitting capacity of a member under a force at an angle to the grain."""
    return 14.0 * b * math.sqrt(he / (1 - he / h))


@method(basis="EN 1995-1-1:2004+A1:2008 7.1 Table 7.1, 7.1(2), 7.1(3)",
        inputs={"rho_m": "kg/m3 (sqrt(rho_m1 rho_m2) for two members)", "d": "mm", "predrilled": "bool",
                "steel_to_timber": "bool"},
        output="N/mm per shear plane",
        assumptions=["dowels, bolts, screws and predrilled nails: rho_m^1.5 d / 23; nails without predrilling: rho_m^1.5 d^0.8 / 30"])
def k_ser(rho_m, d, predrilled=True, steel_to_timber=False):
    """Slip modulus per shear plane per fastener at serviceability."""
    k = rho_m ** 1.5 * d / 23.0 if predrilled else rho_m ** 1.5 * d ** 0.8 / 30.0
    return 2 * k if steel_to_timber else k


@method(basis="elastic polar method for fastener groups",
        inputs={"points": "list of (y, z) in mm", "moment": "Nmm about the group centroid", "shear": "N"},
        output="N, largest fastener force",
        assumptions=["rigid members, equal fastener stiffness", "moment and shear components added as if aligned (upper bound)"])
def group_force(points, moment, shear):
    """Largest fastener force in a group under an in-plane moment and a shear."""
    n = len(points)
    cy, cz = centroid(points)
    r2 = [(p[0] - cy) ** 2 + (p[1] - cz) ** 2 for p in points]
    s = sum(r2)
    fm = moment * math.sqrt(max(r2)) / s if s > 0 else (0.0 if moment == 0 else float("inf"))
    return fm + shear / n


@method(basis="geometry", inputs={"points": "list of (y, z) in mm"}, output="(mm, mm)")
def centroid(points):
    """Centroid of a fastener group."""
    n = len(points)
    return sum(p[0] for p in points) / n, sum(p[1] for p in points) / n


HISTORY_4 = ("1 (2026-12-29): lifted from the AC-BP-TC revision B calculations",)
STATUS_4 = "implemented; checked against its worked example; not independently reviewed"


@method(basis="rigid-plastic (Johansen) equilibrium of a fastener across a gap that carries nothing; without a gap, "
              "EN 1995-1-1 eq. (8.6) without its 1.05 and 1.15 factors and without the rope effect",
        inputs={"fh1": "N/mm2, embedment strength, headside", "t1": "mm, headside", "fh2": "N/mm2, embedment strength, pointside",
                "t2": "mm, penetration in the pointside member", "d": "mm", "my": "Nmm, characteristic yield moment",
                "gap": "mm, thickness of the lining or air between the members"},
        output="N, characteristic lateral capacity per fastener",
        assumptions=["single shear", "the layer in the gap carries nothing", "no rope effect (on the safe side)"],
        limitations=["strength only: a gap also makes the joint much softer; check the slip where it matters"],
        status=STATUS_4, history=HISTORY_4)
def lateral_gap(fh1, t1, fh2, t2, d, my, gap):
    """Characteristic lateral capacity of a screw or nail across a gap, such as wall lining."""
    if gap < 0 or min(fh1, t1, fh2, t2, d, my) <= 0:
        raise OutOfScope("lateral_gap needs positive strengths and thicknesses and a gap of 0 or more")
    q1, q2 = fh1 * d, fh2 * d

    def face(q, t, f):
        a = f / q
        return min(q * (t * t / 4 - a * t / 2 - a * a / 4), my - q * a * a / 2)
    lo, hi = 0.0, min(q1 * t1, q2 * t2)
    for _ in range(80):
        f = (lo + hi) / 2
        if face(q1, t1, f) + face(q2, t2, f) >= f * gap:
            lo = f
        else:
            hi = f
    return lo


@method(basis="ETA-11/0030 (2022 issue), Rotho Blaas screws: f_head,k = 8.0 N/mm2 for wood-based panels 12 to 20 mm "
              "thick, 10.5 N/mm2 for softwood and panels over 20 mm; rho_a = 350 kg/m3; panel density taken at most "
              "380 kg/m3; EN 1995-1-1 eq. (8.40b) density correction",
        inputs={"dk": "mm, head diameter", "t": "mm, thickness of the member under the head",
                "rho_k": "kg/m3, its characteristic density", "panel": "bool, true for plywood and other wood-based panels"},
        output="N, characteristic head pull-through capacity",
        assumptions=["a screw this ETA covers, with its head on the member"],
        limits=["panels of 12 mm or more"],
        limitations=["the 2025 issue of the ETA has not been compared", "another maker's screw: use its own ETA"],
        status=STATUS_4, history=HISTORY_4)
def head_pull_through(dk, t, rho_k, panel):
    """Characteristic head pull-through of a screw in softwood or a wood-based panel."""
    if panel:
        scope(t >= 12, "the panel is %s mm: the ETA's value starts at 12 mm" % t, False)
        rho_k = min(rho_k, 380.0)
    f = 8.0 if panel and t <= 20 else 10.5
    return f * dk ** 2 * (rho_k / 350.0) ** 0.8
