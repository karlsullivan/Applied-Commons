# SPDX-License-Identifier: GPL-3.0-or-later
"""Worked examples: one or more per method, with the arithmetic written out.

Values marked 'published' are read from the standard's own figures or tables; the rest are
hand calculations by the method's formula, kept as numerical regression values.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
from accalc import OutOfScope, aquaculture as A, fasteners as F, report as R, statics as S, timber as T, wind as W  # noqa: E402
from accalc import stock as ST, workshop as K  # noqa: E402


def near(a, b, rel=1e-6):
    assert math.isclose(a, b, rel_tol=rel), (a, b)


def raises(fn, *a, **k):
    try:
        fn(*a, **k)
    except OutOfScope:
        return
    raise AssertionError("%s accepted out-of-scope input" % fn.__name__)


# ---- timber

def test_kmod():
    assert T.kmod(2, "short") == 0.9 and T.kmod(3, "medium") == 0.65 and T.kmod(1, "permanent") == 0.6


def test_kh():
    near(T.kh(95), (150 / 95) ** 0.2)          # 1.0957
    near(T.kh(50), 3 ** 0.2)                    # 1.246
    assert T.kh(20) == 1.3                       # 7.5^0.2 = 1.50, capped
    assert T.kh(150) == 1.0 and T.kh(220) == 1.0


def test_fm_d():
    # C24, k_mod 0.9, 45 x 95 on edge: 0.9 x 24 x 1.0957 / 1.3 = 18.20 N/mm2
    near(T.fm_d(T.C24, 0.9, 95), 18.204716897964342)


def test_rect():
    s = T.rect(45, 95)
    assert s["A"] == 4275 and math.isclose(s["W"], 67687.5) and math.isclose(s["I"], 3215156.25)
    near(s["i"], 95 / math.sqrt(12))


def test_shear_stress():
    # V 1000 N on 45 x 95: 1.5 x 1000 / (0.67 x 45 x 95) = 0.5237 N/mm2
    near(T.shear_stress(1000, 45, 95), 0.5236973029588897)


def test_kc():
    # C24 45 x 95, 2000 mm about the thin axis: i 12.99 mm, lambda 153.96, lambda_rel 2.611,
    # k 0.5(1 + 0.2 x 2.311 + 2.611^2) = 4.139, k_c = 1 / (4.139 + sqrt(4.139^2 - 2.611^2)) = 0.1360
    near(T.kc(2000, 45 / math.sqrt(12), T.C24), 0.13604508510933871)
    assert T.kc(100, 27.4, T.C24) == 1.0        # lambda_rel < 0.3


def test_compression_bending():
    near(T.compression_bending(2, 0.5, 10, 5, 15), 2 / 5 + 5 / 15)


def test_simple_beam():
    # 2000 mm span, 45 x 95 C24: Q 1000 N -> M 250 kNmm, w 5 x 1000 x 2000^3 / (384 x 11000 x 3215156) = 2.945 mm
    b = T.simple_beam(2000, 11000, T.rect(45, 95)["I"], Q=1000, P=500)
    assert b["M_udl"] == 250000 and b["M_point"] == 250000
    near(b["w_udl"], 2.945330252517889)
    near(b["w_point"], 2.3562642020143114)


def test_final_deflection():
    near(T.final_deflection(4.0, 0.8, 0.8), 4.0 * 1.64)


# ---- fasteners

def test_embedding_nail():
    near(F.embedding_nail(4.0, 350), 0.082 * 0.96 * 350)         # 27.55
    near(F.embedding_nail(4.0, 350, predrilled=False), 0.082 * 350 * 4.0 ** -0.3)


def test_embedding_bolt():
    # 12 mm bolt across the grain: 0.082 x 0.88 x 350 / (1.35 + 0.18) = 16.51 N/mm2
    near(F.embedding_bolt(12, 350, 90), 16.50718954248366)
    near(F.embedding_bolt(12, 350, 0), 0.082 * 0.88 * 350)


def test_yield_moment():
    near(F.yield_moment(4.0, 500), 0.3 * 500 * 4.0 ** 2.6)       # 5514 Nmm


def test_johansen_timber():
    # 6 mm screw (d_ef 4.0), 45 + 45 mm C24 predrilled: f_h 27.55, M_y 5514;
    # a = b = 4959, c = 2054, d = e = 1862, f = 1.15 sqrt(2 x 5514 x 27.55 x 4) = 1268 N -> mode f
    rk, mode = F.johansen_timber(45, 45, 4.0, F.embedding_nail(4.0, 350), F.yield_moment(4.0, 500))
    near(rk, 1267.777433350266)
    assert mode == "f"
    # 12 mm bolt, both members across the grain one way, rope effect from a 40 mm washer on C18
    fh0, fh90 = F.embedding_bolt(12, 350, 0), F.embedding_bolt(12, 350, 90)
    rk, mode = F.johansen_timber(45, 45, 12, fh0, F.yield_moment(12, 400), fh90 / fh0,
                                 F.washer_bearing(2.2, 40, 13), F.ROPE_SHARE["bolt"])
    near(rk, 5799.609684364358)
    assert mode == "c"


def test_design():
    near(F.design(1267.777433350266, 0.9), 877.6920692424918)


def test_steel_plate():
    # 5 mm screw through a 2 mm plate into 45 mm C24: thin plate, b = 1.15 sqrt(2 x 5400 x 27.27 x 5) = 1395 N
    rk, mode = F.steel_plate(2, 45, 5, F.embedding_nail(5, 350), 5400)
    near(rk, 1395.3959921828641)
    assert mode == "thin plate b"
    rk, mode = F.steel_plate(10, 45, 8, F.embedding_bolt(8, 350), F.yield_moment(8, 400))
    near(rk, 4752.994465638511)
    assert mode == "thick plate d"
    rk, mode = F.steel_plate(6, 45, 8, F.embedding_bolt(8, 350), F.yield_moment(8, 400))
    near(rk, 4277.585232819256)
    assert mode == "interpolated a/d"


def test_screw_withdrawal():
    # 6 mm screw, 40 mm thread in C24: f_ax 0.52 x 6^-0.5 x 40^-0.1 x 350^0.8 = 15.92 N/mm2,
    # k_d 0.75 -> 0.75 x 15.92 x 6 x 40 = 2866 N
    r = F.screw_withdrawal(6, 40, 350)
    near(r["FaxRk"], 2865.818354826838)
    assert r["extrapolated"] is False
    raises(F.screw_withdrawal, 5, 40, 350)        # under 6 mm
    raises(F.screw_withdrawal, 6, 30, 350)        # under 6 d
    assert F.screw_withdrawal(5, 40, 350, allow_extrapolation=True)["extrapolated"] is True


def test_screw_axial_eta():
    # HBS 5 x 70 (b 35 mm): 11.7 x 5 x 35 = 2048 N; head 10.5 x 10^2 = 1050 N governs: 0.9 x 1050 / 1.3 = 727 N
    r = F.screw_axial_eta(5, 40, 35, 350, 11.7, 350, 7900, 0.9, dk=10, fhead_k=10.5, head_rho_k=350)
    assert r["lef"] == 35 and r["FaxRk"] == 2047.5 and r["FtensRd"] == 6320.0
    near(r["FaxRd"], 726.9230769230769)


def test_washer_bearing():
    near(F.washer_bearing(2.2, 40, 13), 3 * 2.2 * math.pi / 4 * (1600 - 169))


def test_splitting():
    near(F.splitting(45, 45, 22.5), 14 * 45 * math.sqrt(45))     # 4226 N


def test_a_gap_weakens_a_screw_and_no_gap_is_the_johansen_joint():
    args = dict(fh1=29.0, t1=18, fh2=29.0, t2=40, d=6.0, my=9500)
    fits = [F.lateral_gap(gap=g, **args) for g in (0, 5, 13, 30)]
    assert fits == sorted(fits, reverse=True) and fits[-1] > 0
    # The six modes of eq. (8.6) without the 1.05 and 1.15 factors: no gap lies between them and the code's value.
    code, _ = F.johansen_timber(18, 40, 6.0, 29.0, 9500)
    assert code / 1.15 - 1 <= fits[0] <= code + 1


def test_head_pull_through_caps_a_panel():
    near(F.head_pull_through(12, 18, 630, True), 8 * 144 * (380 / 350) ** 0.8)
    near(F.head_pull_through(12, 45, 350, False), 10.5 * 144)
    near(F.head_pull_through(12, 21, 350, True), 10.5 * 144)
    try:
        F.head_pull_through(12, 9, 630, True)
    except OutOfScope:
        pass
    else:
        raise AssertionError("a 9 mm panel is outside the ETA")


def test_k_ser():
    near(F.k_ser(420, 5), 420 ** 1.5 * 5 / 23)                   # 1871 N/mm
    near(F.k_ser(420, 5, steel_to_timber=True), 2 * 420 ** 1.5 * 5 / 23)


def test_group_force_and_centroid():
    # four screws on a 100 mm square: r_max 70.7, sum r^2 20000; 1e5 x 70.7 / 20000 + 1000 / 4 = 603.6 N
    pts = [(0, 0), (0, 100), (100, 0), (100, 100)]
    assert F.centroid(pts) == (50, 50)
    near(F.group_force(pts, 1e5, 1000), 603.5533905932738)


# ---- wind

def test_peak_pressure():
    # published: EN 1991-1-4 Figure 4.2 gives c_e(10 m) of about 2.35 (terrain II) and 1.71 (terrain III)
    qb = 0.5 * 1.25 * 25 ** 2
    near(W.peak_pressure(25, "II", 10)[0] / qb, 2.35, rel=0.01)
    near(W.peak_pressure(25, "III", 10)[0] / qb, 1.71, rel=0.01)
    assert W.peak_pressure(25, "III", 2)[1] == 5.0              # z_min
    raises(W.peak_pressure, 25, "II", 250)


def test_monopitch_cpe():
    near(W.monopitch_cpe(10, "180", "F"), -2.4)                  # halfway between -2.3 and -2.5
    raises(W.monopitch_cpe, 20, "0", "F")


def test_wall_cpe():
    assert W.wall_cpe(1, 8) == (0.7, -0.3)
    near(W.wall_cpe(2, 1)[1], -0.55)
    raises(W.wall_cpe, 6, 1)


# ---- statics and report

def test_tipping_force():
    assert S.tipping_force(500, 300, 1500) == 100


def test_two_support_shares():
    assert S.two_support_shares(0, 3000, 500, 2500) == (0.5, 0.5, 3000)
    assert S.two_support_shares(0, 1000, 0, 2000) == (0.75, 0.25, 1000)


def test_check():
    c = R.check("B1", "bending", 9.0, 18.0, "N/mm2")
    assert c["utilisation"] == 0.5 and c["pass"] is True
    assert R.check("B2", "x", 1.0, 0.0, "N")["pass"] is False



# ---- aquaculture and aquaponics (SRAC 452, 453, 454; reference feed 150 g a day)

def test_circulation_flow():
    lo, hi = A.circulation_flow(0.15)
    near(lo, 6.3)
    near(hi, 12.6)
    near(A.circulation_flow(0.45359)[0], 5 * 3.7854, 1e-2)   # published: 5 gal/min per lb of daily feed


def test_blown_air():
    near(A.blown_air(0.15), 28.05)
    near(A.blown_air(1.0, airlift=True), 249.0)


def test_biofilter_media():
    near(A.biofilter_media(0.15, "moving bed", 1.5)[0], 0.0140625)
    near(A.biofilter_media(0.15, "moving bed", 1.5)[1], 0.028125)
    near(A.biofilter_media(32.0, "fluidised sand")[0], 1.0)


def test_plant_area():
    assert A.plant_area(0.15, "gravel or nft") == (6.0, 10.0)
    assert A.plant_area(0.15, "raft") == (1.5, 2.5)


def test_settling_volume():
    assert A.settling_volume(12.6) == (189.0, 378.0)


def test_do_saturation():
    assert A.do_saturation(26) == 7.99 and A.do_saturation(10) == 10.92   # published, SRAC 452 Table 1
    near(A.do_saturation(25), 8.12)
    raises(A.do_saturation, 40)


def test_oxygen_reserve():
    near(A.oxygen_reserve(1000, 20, 0.582, 7.99), 25.7216, 1e-5)
    # SRAC 452 p. 2's scenario, from which the uptake is derived: 16 minutes at 1/4 lb/gal and 84 F.
    near(A.oxygen_reserve(1000, 0.25 * 453.59 / 3.7854, A.UPTAKE_SRAC452["0.23 kg fish, 29 C"],
                          A.do_saturation((84 - 32) / 1.8)), 16.0, 2e-3)


def test_backup_battery():
    b = A.backup_battery(5, 72, 0.5, 0.9)
    near(b["Wh"], 800.0)
    near(b["Ah"], 800.0 / 12)


def test_heat_loss():
    near(A.heat_loss(5, 24, 4, 10), 100 + 10 * 2.45e6 / 86400)
    assert A.heat_loss(5, 24, 4) == 100


def test_bicarbonate_dose():
    near(A.bicarbonate_dose(0.15)[0], 0.0255)
    near(A.bicarbonate_dose(10)[1], 2.0)   # published: 10 lb of feed a day, about 2 lb of bicarbonate


# ---- workshop (version 3)

def test_support_height():
    near(K.support_height(900, 2.0), 898.0)
    raises(K.support_height, 900, 8.0)


def test_runner():
    r = K.runner(19.05, 9.5, 0.15, 1.0)
    near(r["width"], 18.9)
    near(r["thickness"], 8.5)
    raises(K.runner, 19.05, 9.5, 0.0)


def test_five_cut():
    r = K.five_cut(100.0, 100.4, 500, 600)
    near(r["mm_per_m"], 0.2)
    near(r["move_mm"], 0.12)
    near(r["deg"], math.degrees(math.atan(0.0002)))
    assert K.five_cut(100.4, 100.0, 500, 600)["move_mm"] < 0
    raises(K.five_cut, 100.0, 100.1, 150, 600)


def test_roller_tube():
    r = K.roller_tube(50, 1.5, 400, 500)
    I = math.pi * (50 ** 4 - 47 ** 4) / 64
    near(r["I"], I)
    near(r["stress"], 500 * 400 / 4 / (I / 25))
    near(r["deflection"], 500 * 400 ** 3 / (48 * 210000 * I))
    raises(K.roller_tube, 100, 1.0, 400, 500)


def test_clamp_friction():
    r = K.clamp_friction(4, 8, 0.3)
    near(r["preload"], 2500.0)
    near(r["resistance"], 1500.0)


def test_tip_ratio():
    near(K.tip_ratio(100, 250, 200, 100, 40, 900), 1.25)
    near(K.tip_ratio(100, 250, 200, -50, 40, 900), 25000 / (36000 + 10000))
    assert K.tip_ratio(100, 250, 0, 0, 0, 900) == float("inf")


# ---- stock (version 3)

def test_cut_lengths():
    r = ST.cut_lengths([("A", 1500), ("A", 1500), ("B", 900), ("B", 900), ("C", 600)], 3600, 3.0, 10.0)
    assert r["count"] == 2
    assert [p for p, _ in r["boards"][0]["pieces"]] == ["A", "A"]
    near(r["boards"][1]["offcut"], 3580 - 2409)
    near(r["waste"], 0.25)
    try:
        ST.cut_lengths([("X", 3590)], 3600)
    except ValueError:
        pass
    else:
        raise AssertionError("a piece longer than the usable length was accepted")


def test_sheet_layout():
    r = ST.sheet_layout([("top", 1200, 800, False), ("shelf", 1000, 600, False)], (1525, 1525), 3.0, 5.0)
    assert r["count"] == 1
    assert r["sheets"][0] == [("top", 5.0, 5.0, 1200, 800), ("shelf", 5.0, 808.0, 1000, 600)]
    near(r["yield"], (1200 * 800 + 1000 * 600) / 1525 ** 2)
    assert ST.sheet_layout([("a", 1400, 1400, False)] * 2, (1525, 1525))["count"] == 2
    assert ST.sheet_layout([("g", 400, 1500, False)], (1525, 1525))["sheets"][0][0][3:] == (1500, 400)


def test_priced():
    r = ST.priced([{"item": "T45x95", "qty": 5}, {"item": "S5x90", "qty": 64, "pack": 50},
                   {"item": "GLUE", "qty": 1}], {"T45x95": 7.5, "S5x90": 14.9, "GLUE": None})
    near(r["known_total"], 67.3)
    assert r["unknown"] == ["GLUE"] and r["rows"][1]["purchase_qty"] == 2 and r["rows"][2]["total"] is None


if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_") and callable(f):
            try:
                f()
                print("ok   ", n)
            except AssertionError as e:
                fails += 1
                print("FAIL ", n, e)
    sys.exit(1 if fails else 0)
