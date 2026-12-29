# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare shared calculation methods and replay pack-specific numerical checks.

    python3 calc/tests/test_pack_regression.py     (or: python3 -m pytest calc/tests)

Each pack revision keeps its own calc.py: a released revision is never edited. These tests load
each one and compare its helpers with the library over a grid of inputs. Standalone load models are also compared
with the numerical records saved with their own revision. Where the library differs
on purpose, the test states the direction of the difference.
"""
import json
from pathlib import Path
import glob
import importlib.util
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "calc"))
from accalc import fasteners as F, report as R, statics as S, timber as T, wind as W  # noqa: E402

# Pack helpers that are not calculation methods (no library equivalent needed).
NOT_METHODS = {"run", "_run", "_na_run", "_main", "SCREWS_T2"}


def packs():
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "packs", "AC-BP-*", "*", "engineering", "calculations", "calc.py"))):
        rel = os.path.relpath(path, os.path.join(ROOT, "packs")).split(os.sep)
        name = "packcalc_%s_%s" % (rel[0].replace("-", "_"), rel[1])
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.append(("%s/%s" % (rel[0], rel[1]), mod))
    return out


PACKS = packs()
# Revisions that import the library (CALC_LIBRARY) have no methods of their own to compare.
# Only these historical implementations supply the common timber helper interface.
TIMBER = {"DR/B", "DR/C", "DR/D", "SH/A", "ST/B", "WB/A"}
LEGACY = [(n, m) for n, m in PACKS if n[6:] in TIMBER]

# Pack-specific load models are covered by replay, alongside the helper grids.
MODELS = {
    "CB/A": {"beam"}, "CF/A": set(), "CS/B": {"masses"}, "FS/A": set(),
    "MV/B": {"_num", "markdown", "masses"}, "MV/C": {"_num", "markdown", "masses"},
    "PT/A": {"frame", "solve"}, "RB/A": {"band"}, "RC/A": set(),
    "RW/A": {"drip", "pipe_loss"}, "SK/A": set(),
    "TC/B": {"_n", "markdown", "panels", "lateral_gap"},
}
SPECIAL = {
    "MV/A": {"C", "add", "g", "load"},
    "TC/A": {"build_checks", "head_pull_through_rk", "lateral_rk", "load_model",
             "load_parameters", "sha256_12", "tension_path", "val", "withdrawal_rk",
             "write_results_json", "write_results_md"},
    "HS/B": {"bolt_rd", "embed", "grain_angle", "johansen", "withdrawal_rd"},
    "DR/C": {"fmt_"}, "DR/D": {"fmt_", "wide_head_capacity"},
}


def test_calculation_interfaces_are_accounted_for():
    # A new independent calculation needs either helper comparisons or a replay.
    names = {name[6:] for name, _ in PACKS}
    assert set(MODELS) | set(SPECIAL) | TIMBER <= names
    for name, mod in PACKS:
        key = name[6:]
        if key in TIMBER:
            assert {"_kh", "johansen_single_shear", "check"} <= helpers(mod), name
        elif key not in MODELS and key not in SPECIAL:
            assert hasattr(mod, "CALC_LIBRARY"), name


def test_saved_pack_checks_replay():
    for name, mod in PACKS:
        key = name[6:]
        if key not in MODELS and key not in ("MV/A", "TC/A"):
            continue
        folder = Path(mod.__file__).parent
        saved = json.loads((folder / "results.json").read_text())
        if key == "MV/A":
            assert mod.out == saved
            continue
        if key == "TC/A":
            params = mod.load_parameters()
            loads = mod.load_model(params)
            checks = mod.build_checks(params, loads, mod.tension_path(params, loads))
        else:
            params, sha = mod.load(str(folder.parents[1]))
            assert sha == saved["parameters_sha256_12"], name
            args = [params]
            if key in ("RC/A", "SK/A"):
                heat = json.loads((folder / ("thermal.json" if key == "RC/A" else "drying.json")).read_text())
                assert heat["parameters_sha256_12"] == sha
                args.append(heat)
            checks, _ = mod.run(*args)
        assert checks and checks == saved["checks"], name


def test_specialised_connections():
    modules = dict(PACKS)
    hs = modules["AC-BP-HS/B"]
    for g, ang in itertools.product((hs.C18, hs.C24), (0, 30, 90)):
        a = math.radians(ang)
        assert close(hs.grain_angle((math.cos(a), math.sin(a)), (1, 0)), a)
        fh = F.embedding_bolt(9, g["rho_k"], ang)
        assert close(hs.embed(9, g, a), fh)
        other = F.embedding_bolt(9, g["rho_k"], 90)
        my = F.yield_moment(9, 800)
        rk, _ = F.johansen_timber(45, 95, 9, fh, my, beta=other / fh)
        assert close(hs.johansen(45, 95, 9, fh, other, my), rk)
        assert close(hs.bolt_rd(10, 45, 95, g, 800, a), F.design(rk, hs.KMOD))
        axial = F.screw_withdrawal(6, 50, g["rho_k"])["FaxRk"]
        assert close(hs.withdrawal_rd(50, g), F.design(axial, hs.KMOD))
    tc = modules["AC-BP-TC/B"]
    for gap in (0, 6, 15):
        assert close(tc.lateral_gap(100, 18, 120, 45, 5400, gap),
                     F.lateral_gap(25, 18, 30, 45, 4, 5400, gap))
    dr = modules["AC-BP-DR/D"]
    ws = dict(rho_ref=350, f_ax_k=10, f_head_k=8, head_d=15, f_tens_k=9000)
    for grade in (dr.C18, dr.C24):
        rho = grade["rho_k"]
        got = dr.wide_head_capacity(ws, 50, grade)
        ref = F.screw_axial_eta(6, 50, 50, rho, 10, 350, 9000, 0.7,
                                dk=15, fhead_k=8, head_rho_k=rho)
        assert close(got["FaxRd"], ref["FaxRd_thread"])
        assert close(got["FtRd"], ref["FtensRd"])
        assert close(got["FheadRd"], F.design(ref["FheadRk"], 0.7))



def close(a, b, rel=1e-12):
    return math.isclose(a, b, rel_tol=rel, abs_tol=1e-12)


def helpers(mod):
    return {n for n, v in vars(mod).items() if callable(v) and getattr(v, "__module__", None) == mod.__name__}


GRID_T = (12.0, 17.1, 24.0, 45.0)
GRID_T2 = (20.0, 45.0, 70.0)
GRID_D = (2.8, 3.4, 4.0, 5.0)
GRID_FH = (20.0, 27.5, 30.0)
GRID_MY = (2000.0, 5400.0, 8000.0)


def lateral(d, t1, t2, rho, k_mod, my=None):
    fvrk, mode = F.johansen_timber(t1, t2, d, F.embedding_nail(d, rho), my or F.yield_moment(d, F.FU_SCREW))
    return fvrk, mode, F.design(fvrk, k_mod, T.GAMMA_M["connection"])


def test_every_pack_is_loaded():
    assert len(PACKS) >= 6


def test_library_based_revisions_are_told_apart():
    assert 0 < len(PACKS) - len(LEGACY) < len(PACKS)


def test_every_pack_helper_has_a_library_equivalent():
    covered = {"_kh", "johansen_single_shear", "check", "kc", "fmd", "shear_capacity", "withdrawal_capacity",
               "screw_capacity", "screw_shear", "withdrawal", "screw_steel_thin", "thin_plate_shear", "group_force",
               "peak_pressure", "qp_at", "cpe", "wall_cpe", "purlin_reactions", "bolt_timber", "bolt_steel", "_d_my"}
    for name, mod in PACKS:
        key = name[6:]
        own = SPECIAL.get(key, set())
        if key in MODELS:
            own = MODELS[key] | {"load"}
        assert own <= helpers(mod), name
        missing = helpers(mod) - covered - NOT_METHODS - own - {"main"}
        assert not missing, "%s: no library method for %s" % (name, sorted(missing))


def test_material_values_match():
    for name, mod in PACKS:
        for attr, lib in (("C24", T.C24), ("C18", T.C18), ("PLY", T.PLY_FORM_18)):
            for k, v in getattr(mod, attr, {}).items():
                if k != "name" or attr != "PLY":
                    assert lib[k] == v, "%s %s.%s %s, library %s" % (name, attr, k, v, lib[k])
        for k, v in (("KCR", T.KCR), ("SCREW_FU", F.FU_SCREW), ("GAMMA_Q", T.GAMMA_Q), ("G", 9.80665 if name == "AC-BP-TC/A" else 9.81)):
            if hasattr(mod, k):
                assert getattr(mod, k) == v, (name, k)


def test_kmod_kdef_and_partial_factors_match():
    alias = {"instant": "instantaneous"}
    for name, mod in PACKS:
        if name[6:] in (set(MODELS) - {"TC/B"}) | {"CS/A", "MV/A", "TC/A"}:
            assert not any(hasattr(mod, attr) for attr in ("KMOD", "KDEF", "GAMMA_M")), name
            continue
        km = mod.KMOD
        if name == "AC-BP-HS/B":
            assert km == T.KMOD[2]["short"] and mod.GAMMA_M == T.GAMMA_M["timber"]
            continue
        tables = km.values() if all(isinstance(k, int) for k in km) else [km]
        for table in tables:
            assert any(all(T.KMOD[sc][alias.get(k, k)] == v for k, v in table.items()) for sc in (1, 2, 3)), (name, table)
        kd = mod.KDEF if hasattr(mod, "KDEF") else {}
        for v in (kd.values() if isinstance(kd, dict) else [kd]):
            assert v in T.KDEF.values(), (name, v)
        if name == "AC-BP-TC/B":
            assert not hasattr(mod, "GAMMA_M")
            continue
        gm = mod.GAMMA_M
        for k, v in (gm.items() if isinstance(gm, dict) else [("timber", gm)]):
            assert T.GAMMA_M[k] == v, (name, k)


def test_kh_matches_below_150_mm_and_is_less_conservative_above():
    for name, mod in LEGACY:
        for h in (20.0, 45.0, 70.0, 95.0, 120.0, 145.0, 149.9):
            assert close(mod._kh(h), T.kh(h)), (name, h)
        for h in (150.0, 195.0, 245.0):
            assert mod._kh(h) <= T.kh(h) == 1.0, (name, h)


def test_johansen_matches():
    for name, mod in LEGACY:
        for t1, t2, d, fh, my in itertools.product(GRID_T, GRID_T2, GRID_D, GRID_FH, GRID_MY):
            a, ma = mod.johansen_single_shear(t1, t2, d, fh, my)
            b, mb = F.johansen_timber(t1, t2, d, fh, my)
            assert close(a, b) and ma == mb, (name, t1, t2, d, fh, my)


def test_check_record_matches():
    for name, mod in PACKS:
        if name[6:] in ("MV/A", "MV/B", "MV/C", "TC/A", "TC/B"):
            assert not hasattr(mod, "check")
            continue
        for action, resistance in ((1.0, 2.0), (3.0, 2.0), (1.0, 0.0)):
            assert mod.check("X", "t", action, resistance, "N", "n") == R.check("X", "t", action, resistance, "N", "n")


def test_kc_and_bending_strength_match():
    for name, mod in LEGACY:
        for length, i in itertools.product((300.0, 900.0, 2000.0), (12.99, 27.4)):
            if hasattr(mod, "kc"):
                try:
                    a = mod.kc(length, i)
                    g = mod.C24
                except TypeError:
                    a = mod.kc(length, i, mod.C24)
                    g = mod.C24
                assert close(a, T.kc(length, i, g)), (name, length, i)
        for h in (45.0, 95.0, 145.0):
            if not hasattr(mod, "fmd"):
                continue
            if name.startswith("AC-BP-CH"):
                pairs = [(mod.fmd(mod.C24, k, h), T.fm_d(T.C24, mod.KMOD[k], h)) for k in mod.KMOD]
            elif name.startswith("AC-BP-DR/"):
                pairs = [(mod.fmd(0.7, h, g), T.fm_d(g, 0.7, h, 1.3)) for g in (mod.C24, mod.C18)]
            else:
                pairs = [(mod.fmd(0.9, h), T.fm_d(T.C24, 0.9, h))]
            for a, b in pairs:
                assert close(a, b), (name, h)


def test_screw_lateral_capacity_matches():
    for name, mod in LEGACY:
        for t1, t2 in itertools.product(GRID_T, GRID_T2):
            if name.startswith("AC-BP-CH"):
                for item, (k, rho) in itertools.product(mod.SCREW_D_EF, (("short", None), ("medium", 320.0))):
                    p = mod.screw_shear(item, t1, t2, k, rho)
                    rk, mode, rd = lateral(mod.SCREW_D_EF[item], t1, t2, rho or T.C24["rho_k"], mod.KMOD[k])
                    assert close(p["FvRk"], rk) and close(p["FvRd"], rd) and p["mode"] == mode, (name, item)
            elif name.startswith("AC-BP-DR/"):
                for g in (mod.C24, mod.C18):
                    p = mod.shear_capacity(t1, t2, g)
                    rk, mode, rd = lateral(4.0, t1, t2, g["rho_k"], 0.7)
                    assert close(p["FvRk"], rk) and close(p["FvRd"], rd), name
            elif name.startswith("AC-BP-PB"):
                for g, km in itertools.product((mod.C24, mod.C18), (0.65, 0.9)):
                    p = mod.screw_capacity(t1, t2, g, km)
                    rk, mode, rd = lateral(3.4, t1, t2, g["rho_k"], km)
                    assert close(p["FvRk"], rk) and close(p["FvRd"], rd), name
            elif name.startswith("AC-BP-SH"):
                for item in mod.SCREW_D_EF:
                    p = mod.shear_capacity(item, t1, t2)
                    rk, mode, rd = lateral(mod.SCREW_D_EF[item], t1, t2, 350.0, 0.9)
                    assert close(p["FvRk"], rk) and close(p["FvRd"], rd), (name, item)
            elif name.startswith("AC-BP-ST"):
                hbs = getattr(mod, "HBS", {})
                for item, rho in itertools.product(mod.SCREW_D_EF, (350.0, 320.0)):
                    p = mod.shear_capacity(item, t1, t2, 0.8, rho)
                    d, my = (hbs[item]["d"], hbs[item]["My"]) if item in hbs else (mod.SCREW_D_EF[item], None)
                    rk, mode, rd = lateral(d, t1, t2, rho, 0.8, my)
                    assert close(p["FvRk"], rk) and close(p["FvRd"], rd), (name, item)
            elif name.startswith("AC-BP-WB"):
                p = mod.screw_capacity(t1, t2)
                rk, mode, rd = lateral(4.0, t1, t2, 350.0, 0.9)
                assert close(p["FvRk"], rk) and close(p["FvRd"], rd), name


def en_withdrawal(d, lef, rho, k_mod):
    rk = F.screw_withdrawal(d, lef, rho, allow_extrapolation=True)["FaxRk"]
    return rk, F.design(rk, k_mod, 1.3)


def test_screw_withdrawal_matches():
    for name, mod in LEGACY:
        for lef in (12.0, 24.0, 40.0, 55.0):
            if name.startswith("AC-BP-CH"):
                for item in mod.SCREW_D:
                    p = mod.withdrawal(item, lef, "short", 320.0)
                    rk, rd = en_withdrawal(mod.SCREW_D[item], lef, 320.0, mod.KMOD["short"])
                    assert close(p["FaxRk"], rk) and close(p["FaxRd"], rd), (name, item)
            elif name.startswith("AC-BP-DR/"):
                p = mod.withdrawal_capacity(6.0, lef, mod.C18) if name.endswith("/D") else mod.withdrawal_capacity(lef, mod.C18)
                rk, rd = en_withdrawal(6.0, lef, 320.0, 0.7)
                assert close(p["FaxRk"], rk) and close(p["FaxRd"], rd), name
            elif name.startswith("AC-BP-SH"):
                for item in mod.SCREW_D:
                    p = mod.withdrawal_capacity(item, lef)
                    rk, rd = en_withdrawal(mod.SCREW_D[item], lef, 350.0, 0.9)
                    assert close(p["FaxRk"], rk) and close(p["FaxRd"], rd), (name, item)
            elif name.startswith("AC-BP-ST"):
                hbs = getattr(mod, "HBS", {})
                for item in mod.SCREW_D:
                    if item in hbs:
                        s = hbs[item]
                        for head in (None, 320.0):
                            p = mod.withdrawal_capacity(item, lef, 0.8, 350.0, head)
                            q = F.screw_axial_eta(s["d"], lef, s["b"], 350.0, mod.FAX_K, mod.RHO_A, s["ftens"], 0.8,
                                                  1.3, mod.GAMMA_STEEL, s["dk"], mod.FHEAD_K, head)
                            assert all(close(p[k], q[k]) for k in p), (name, item, head)
                    else:
                        p = mod.withdrawal_capacity(item, lef, 0.8, 350.0)
                        rk, rd = en_withdrawal(mod.SCREW_D[item], lef, 350.0, 0.8)
                        assert close(p["FaxRk"], rk) and close(p["FaxRd"], rd), (name, item)


def test_steel_plate_and_bolts_match():
    for name, mod in LEGACY:
        if hasattr(mod, "screw_steel_thin"):
            for item, t in itertools.product(mod.SCREW_D_EF, (20.0, 45.0)):
                d = mod.SCREW_D_EF[item]
                rk, _ = F.steel_plate(0.0, t, d, F.embedding_nail(d, 350.0), F.yield_moment(d, F.FU_SCREW))
                p = mod.screw_steel_thin(item, t)
                assert close(p["FvRk"], rk) and close(p["FvRd"], F.design(rk, mod.KMOD["short"])), (name, item)
        if hasattr(mod, "thin_plate_shear"):
            for item, t in itertools.product(mod.SCREW_D_EF, (20.0, 45.0)):
                d = mod.SCREW_D_EF[item]
                rk, mode = F.steel_plate(0.0, t, d, F.embedding_nail(d, 350.0), F.yield_moment(d, F.FU_SCREW))
                p = mod.thin_plate_shear(item, t, 0.8)
                assert close(p["FvRk"], rk) and p["mode"] == mode and close(p["FvRd"], F.design(rk, 0.8)), (name, item)
        if hasattr(mod, "bolt_timber"):
            for d, t1, t2, a1, a2 in itertools.product((10.0, 12.0), (45.0, 70.0), (45.0, 95.0), (0.0, 90.0), (0.0, 90.0)):
                fh1, fh2 = F.embedding_bolt(d, 350.0, a1), F.embedding_bolt(d, 350.0, a2)
                rk, _ = F.johansen_timber(t1, t2, d, fh1, F.yield_moment(d, mod.BOLT_FU), fh2 / fh1,
                                          F.washer_bearing(T.C18["fc90k"], mod.WASHER_D, d + 1), F.ROPE_SHARE["bolt"])
                p = mod.bolt_timber(d, t1, t2, a1, a2, 350.0)
                assert close(p["FvRk"], rk), (name, d, t1, t2, a1, a2)
        if hasattr(mod, "bolt_steel"):
            for d, ts, t1, a in itertools.product((10.0, 12.0), (3.0, 6.0, 8.0, 12.0), (45.0, 95.0), (0.0, 90.0)):
                rk, _ = F.steel_plate(ts, t1, d, F.embedding_bolt(d, 350.0, a), F.yield_moment(d, mod.BOLT_FU))
                p = mod.bolt_steel(d, ts, t1, a, 350.0)
                assert close(p["FvRk"], rk), (name, d, ts, t1, a)


def test_group_force_matches():
    groups = [[(0, 0), (0, 100), (100, 0), (100, 100)], [(10, 20), (60, 20), (35, 80)], [(0, 0), (0, 40)]]
    for name, mod in LEGACY:
        if not hasattr(mod, "group_force"):
            continue
        for pts, m, v in itertools.product(groups, (0.0, 5e4, 2e5), (0.0, 800.0)):
            a = mod.group_force(pts, m, v)
            if isinstance(a, tuple):
                a, c = a
                assert all(close(x, y) for x, y in zip(c, F.centroid(pts))), name
            assert close(a, F.group_force(pts, m, v)), (name, pts, m, v)


def test_wind_matches_within_the_pack_range():
    for name, mod in PACKS:
        if hasattr(mod, "peak_pressure"):
            if "peak_pressure" in helpers(mod):
                assert mod.TERRAIN == W.TERRAIN and mod.RHO_AIR == W.RHO_AIR, name
            else:
                assert mod.peak_pressure.__module__ == "accalc.wind", name
            for vb, cat, z in itertools.product((20.0, 21.0, 25.0), W.TERRAIN, (0.5, 2.0, 4.0, 10.0)):
                a, b = mod.peak_pressure(vb, cat, z), W.peak_pressure(vb, cat, z)
                assert close(a[0], b[0]) and a[1] == b[1], (name, vb, cat, z)
        if hasattr(mod, "qp_at"):
            for vb, z in itertools.product((20.0, 21.0, 25.0), (0.5, 2.0, 2.3, 4.0)):
                assert close(mod.qp_at(z, vb) * 1000.0, W.peak_pressure(vb, "II", z)[0]), (name, vb, z)
        if hasattr(mod, "cpe"):
            assert mod.CPE == W.MONOPITCH_CPE10 and tuple(mod.CPI) == W.CPI, name
            for pitch, theta in itertools.product((5.0, 8.0, 12.5, 15.0), ("0", "180", "90")):
                for zone in mod.CPE[5][theta]:
                    assert close(mod.cpe(pitch, theta, zone), W.monopitch_cpe(pitch, theta, zone)), (name, pitch, zone)
        if hasattr(mod, "wall_cpe"):
            for h, d in ((0.5, 4.0), (1.0, 2.0), (1.8, 2.4), (2.0, 2.0)):
                a, b = mod.wall_cpe(h, d), W.wall_cpe(h, d)
                assert close(a[0], b[0]) and close(a[1], b[1]), (name, h, d)
            for h, d in ((2.0, 1.5), (3.0, 1.0)):
                a, b = mod.wall_cpe(h, d), W.wall_cpe(h, d)
                if "wall_cpe" in helpers(mod):
                    # Historic implementation stops at h/d = 1, giving less suction.
                    assert close(a[0], b[0]) and b[1] < a[1], (name, h, d)
                else:
                    assert mod.wall_cpe.__module__ == "accalc.wind" and a == b, name


def test_load_sharing_matches():
    for name, mod in LEGACY:
        if hasattr(mod, "purlin_reactions"):
            for args in ((0, 3000, 500, 2500), (-200, 2800, 0, 2400), (100, 900, 0, 2000)):
                a, b = mod.purlin_reactions(*args), S.two_support_shares(*args)
                assert all(close(x, y) for x, y in zip(a, b)), (name, args)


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
