#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build every derived file of this pack revision from its canonical sources.

    python3 tools/build.py [PACK_DIR]

Canonical (edited by hand): design/parameters.json, materials/prices.csv,
materials/tools.csv, tools/templates/*.in and the authored documents listed
in AUTHORED. Everything in DERIVED is written by this script; never edit a
derived file by hand. The output is deterministic: the same sources give
byte-identical files, which is what tools/check.py relies on.
Python 3.8+ standard library only.

Coordinates (mm): x along the house from the outer face of the front end
frame (the towing end), y across it from the outer face of the low-side skid,
z up from the ground. Every part is a prism: a polygon in one plane extruded
along x or y.
"""
import csv
import hashlib
import html
import importlib.util
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import packdocs  # noqa: E402

SITE = "https://karlsullivan.github.io/Applied-Commons/"
REVISION_DATE = "2026-12-17"
LIBRARY_DIR = "engineering/calculations/accalc"   # the AC calculation library, copied in (role "vendored")
PDF_BLOCKER = "no printable PDF yet: it is printed from pack.html at release"
PFX = "CH"

AUTHORED = [
    "LICENSE.md", "ATTRIBUTION.md", "CHANGELOG.md",
    "design/parameters.json",
    "materials/prices.csv", "materials/tools.csv", "materials/procurement.md",
    "engineering/calculations/calc.py", "engineering/risk-assessment.md", "engineering/review.md",
    "operation/maintenance.md", "economics/productive-economics.md",
    "evidence/README.md", "sources/sources.md", "sources/selection.md",
    "tools/build.py", "tools/check.py", "tools/test_pack.py", "tools/review_request.py", "tools/packdocs.py",
    "tools/templates/README.md.in", "tools/templates/design-basis.md.in",
    "tools/templates/instructions.md.in", "tools/templates/acceptance-tests.md.in",
    "tools/templates/operating-guide.md.in",
]

DRAWINGS = [
    ("CH-001", "general-arrangement", "General arrangement"),
    ("CH-002", "parts", "Parts schedule"),
    ("CH-003", "frames-walls-roof", "Frames, walls and roof"),
    ("CH-004", "nests-perches-doors", "Roll-away nest unit, perches and doors"),
    ("CH-005", "joints-anchoring", "Joints, fixings and anchoring"),
    ("CH-006", "cutting-plans", "Cutting plans"),
]
N_STEPS = 8

DERIVED = (["README.md", "design-basis.md", "pack.html"]
           + ["design/drawings/%s-%s.svg" % (n, s) for n, s, _ in DRAWINGS]
           + ["design/drawings/nameplate.svg", "okh.yml", "design/cad/chicken-house.step",
              "design/cad/chicken-house.scad", "design/cad/chicken-house.stl", "design/cad/plywood-parts.dxf",
              "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
              "construction/instructions.md"]
           + ["construction/figures/step-%d.svg" % (i + 1) for i in range(N_STEPS)]
           + ["engineering/calculations/results.json", "engineering/calculations/results.md",
              "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
              "operation/operating-guide.md"])
# manifest.json is derived too and is written last, over all other files.

SEC = {"T45x95": (45, 95), "T45x145": (45, 145), "TT45x95": (45, 95), "TT95x95": (95, 95), "TT45x195": (45, 195)}
TIMBER = list(SEC)
DENSITY = {"T45x95": 420.0, "T45x145": 420.0, "TT45x95": 380.0, "TT95x95": 380.0, "TT45x195": 380.0}
PLY_MASS_M2 = 12.2       # kg/m2, 18 mm birch, Metsä Wood data
SHEET_MASS_M2 = 4.5      # kg/m2, 0.5 mm trapezoidal steel sheet (retailer data for Ruukki T20)
SHEET_T = 0.5            # mm, as bought (procurement.md); the model draws the sheet 1 mm thick
STEEL_DENSITY = 7850.0
SCREW_LEN = {"S5x45": 45, "H5x45": 45, "S5x70": 70, "S6x100": 100, "S6x160": 160}
SCREW_D = {"S5x45": 5, "H5x45": 5, "S5x70": 5, "S6x100": 6, "S6x160": 6}
LAYER = {"P07": 1, "P32": 2, "P33": 3, "P46": 1, "P45": 1}


# --------------------------------------------------------------- parameters

def load_parameters(pack):
    with open(os.path.join(pack, "design", "parameters.json"), encoding="utf-8") as f:
        return json.load(f)


def fmt(v):
    if isinstance(v, str):
        return v
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return "%.1f" % v


def mm(v):
    return int(round(v))


def money(v):
    return "%.2f" % v


# ----------------------------------------------------------------- geometry

def area(poly):
    return abs(signed_area(poly))


def signed_area(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2


def prism(axis, a0, a1, poly):
    return {"axis": axis, "a0": a0, "a1": a1, "poly": [tuple(p) for p in poly]}


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def corners(pr):
    out = []
    for a in (pr["a0"], pr["a1"]):
        if pr["axis"] == "x":
            out.append([(a, u, v) for u, v in pr["poly"]])
        else:
            out.append([(u, a, v) for u, v in pr["poly"]])
    return out


def bbox(pr):
    pts = [p for cap in corners(pr) for p in cap]
    return tuple(min(p[k] for p in pts) for k in range(3)) + tuple(max(p[k] for p in pts) for k in range(3))


# Table 8.2 (screws d <= 6 mm follow the nail rules, predrilled) and Table 8.4 (bolts), EN 1995-1-1.
def spacing_rule(kind, d, alpha_deg):
    a = math.radians(alpha_deg)
    c, s = abs(math.cos(a)), abs(math.sin(a))
    if kind == "screw":
        return {"a1": (4 + c) * d, "a2": (3 + s) * d, "a3t": (7 + 5 * c) * d, "a3c": 7 * d,
                "a4t": ((3 + 4 * s) if d >= 5 else (3 + 2 * s)) * d, "a4c": 3 * d}
    return {"a1": (4 + c) * d, "a2": 4 * d, "a3t": max(7 * d, 80.0), "a3c": max(7 * d, 80.0) * s if s else 4 * d,
            "a4t": max((2 + 2 * s) * d, 3 * d), "a4c": 3 * d}


def geometry(raw):
    c = dict(raw["controlled"])
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    wf, fx, d = raw["welfare"], raw["fixing"], raw["duty"]
    t, h, hr, hs, tp, pw = 45, 95, 145, 195, 18, 95
    W, le, he = c["width"], c["low_eave"], c["high_eave"]
    flock = c["flock_hens"]
    ov, nose = c["rafter_overhang"], c["skid_nose"]
    ylp0, ylp1 = 2 * t, 2 * t + pw
    yhp0, yhp1 = W - 2 * t - pw, W - 2 * t
    Wi = W - 2 * ylp1
    a_req = flock / wf["max_hens_per_m2"] * 1e6
    L = int(math.ceil((a_req / Wi + 2 * pw) / 100.0)) * 100
    n_units_need = int(math.ceil(int(math.ceil(flock / float(wf["hens_per_nest"]))) / 2.0))
    U_need = 2 * wf["nest_width"] + 3 * 18 + 20

    def bays_ok(L_):
        nb = int(math.ceil((L_ - pw) / c["frame_spacing_max"]))
        return nb - 1 >= n_units_need and (L_ - pw) / nb - pw >= U_need
    while not bays_ok(L):
        L += 100          # one nest unit per bay behind the front bay, which holds the wall strap
    Li = L - 2 * pw
    floor_area = Wi * Li
    n_bays = int(math.ceil((L - pw) / c["frame_spacing_max"]))
    s = (L - pw) / n_bays
    xf = [i * s for i in range(n_bays + 1)]
    n_f = n_bays + 1
    tan = (he - le) / (W - 2 * ylp0)
    theta = math.atan(tan)
    cs = math.cos(theta)

    def zu(y):
        return le + (y - ylp0) * tan

    def zt(y):
        return zu(y) + hr / cs

    if he - le < 0.13 * (W - 2 * ylp0):
        raise SystemExit("roof pitch below 7.5 degrees: too flat for the trapezoidal sheet")
    # post-to-skid bolt (EN 1995-1-1 Table 8.4): uplift loads the post's bottom end and the skid's top edge
    db, zb = fx["post_bolt_d"], fx["post_bolt_z"]
    rb = spacing_rule("bolt", db, 90)
    pb = zb - spacing_rule("bolt", db, 0)["a3t"]
    if hs - zb < rb["a4t"]:
        raise SystemExit("post bolt %s mm below the skid top: Table 8.4 needs %s mm (loaded edge)" % (fmt(hs - zb), fmt(rb["a4t"])))
    if zb < rb["a4t"]:
        raise SystemExit("post bolt too close to the skid bottom (loaded edge under snow)")
    if pb < 30:
        raise SystemExit("post bottom %s mm above ground: the bolt is too low for the post's loaded end distance" % fmt(pb))
    if pw / 2.0 < rb["a4t"] - 1e-9 and db > 10:
        raise SystemExit("post too narrow for the bolt's loaded edge distance across it")
    sill_bot, sill_top = 30, 30 + hs
    ply_bot = sill_top - 60
    zj = c["panel_joint"]
    nf, nw, nd = c["nest_floor"], wf["nest_width"], wf["nest_depth"]
    mid_top = nf + 450
    eave_low_top = zu(t)
    if mid_top > eave_low_top - h - 100:
        raise SystemExit("nest too high: the mid rail meets the eave rail")
    if zj + 47.5 > zu(ylp1) - 50:
        raise SystemExit("panel joint too high for the low side of the end wall")
    if zj - ply_bot > raw["stock"]["sheet"][1] - 2 * raw["stock"]["sheet_edge_trim"]:
        raise SystemExit("lower end-wall panels taller than the plywood sheet")
    re_ = fx["rail_end_extension"]
    ph = c["perch_height"]
    if ph - nf - 250 < 80:
        raise SystemExit("perches must be at least 80 mm above the nest entrances")

    parts = []

    def part(pid, name, material, length, width, thick, solids, notes="", stock_length=None):
        parts.append({"id": pid, "name": name, "material": material, "length": length, "width": width,
                      "thickness": thick, "qty": len(solids), "solids": solids, "notes": notes,
                      "stock_length": mm(stock_length if stock_length is not None else length)})

    Ls = L + 2 * nose
    skid_poly = [(-nose + 150, 0), (L + nose - 150, 0), (L + nose, 80), (L + nose, hs), (-nose, hs), (-nose, 80)]
    part("P01", "Skid lamination", "TT45x195", Ls, hs, t,
         [prism("y", y0, y0 + t, skid_poly) for y0 in (0, t, W - 2 * t, W - t)],
         "both ends chamfered 150 x 80 underneath; pairs screwed face to face")
    part("P02", "End sill", "TT45x195", W - 2 * ylp1, hs, t,
         [prism("x", x0, x0 + t, rect(ylp1, W - ylp1, sill_bot, sill_top)) for x0 in (0, L - t)],
         "on edge between the corner posts, 30 mm above the ground")
    inter = list(range(1, n_bays))
    lp = rect(ylp0, ylp1, pb, 0)
    lp_int = [(ylp0, pb), (ylp1, pb), (ylp1, zu(ylp1)), (ylp0, zu(ylp0))]
    hp_int = [(yhp0, pb), (yhp1, pb), (yhp1, zu(yhp1)), (yhp0, zu(yhp0))]
    lp_cor = [(ylp0, pb), (ylp1, pb), (ylp1, zt(ylp1)), (ylp0, zt(ylp0))]
    hp_cor = [(yhp0, pb), (yhp1, pb), (yhp1, zt(yhp1)), (yhp0, zt(yhp0))]
    del lp
    part("P03", "Post, low side", "TT95x95", zu(ylp1) - pb, pw, pw,
         [prism("x", xf[i], xf[i] + pw, lp_int) for i in inter],
         "top cut to the roof slope (%.1f deg); length on the long edge" % math.degrees(theta))
    part("P04", "Post, high side", "TT95x95", zu(yhp1) - pb, pw, pw,
         [prism("x", xf[i], xf[i] + pw, hp_int) for i in inter], "top cut to the roof slope")
    part("P05", "Corner post, low side", "TT95x95", zt(ylp1) - pb, pw, pw,
         [prism("x", x0, x0 + pw, lp_cor) for x0 in (0, L - pw)], "rises beside the end rafter; top cut to the slope")
    part("P06", "Corner post, high side", "TT95x95", zt(yhp1) - pb, pw, pw,
         [prism("x", x0, x0 + pw, hp_cor) for x0 in (0, L - pw)], "rises beside the end rafter; top cut to the slope")
    raf = [(-ov, zu(-ov)), (W + ov, zu(W + ov)), (W + ov, zt(W + ov)), (-ov, zt(-ov))]
    raf_x = [(-t, 0)] + [(xf[i] + pw - t, xf[i] + pw) for i in inter] + [(L, L + t)]
    rlen = (W + 2 * ov) / cs
    part("P07", "Rafter", "T45x145", rlen, hr, t, [prism("x", a, b, raf) for a, b in raf_x],
         "both ends cut plumb; end rafters fixed to the outside of the corner posts", rlen + hr * tan + 1)
    G, Gr = 400, 400
    g_low = [(ylp0, zu(ylp0) - G), (ylp1, zu(ylp1) - G), (ylp0 + Gr, zu(ylp0 + Gr)),
             (ylp0 + Gr, zt(ylp0 + Gr)), (ylp0, zt(ylp0))]
    g_high = [(yhp0, zu(yhp0) - G), (yhp1, zu(yhp1) - G), (yhp1, zt(yhp1)),
              (yhp1 - Gr, zt(yhp1 - Gr)), (yhp1 - Gr, zu(yhp1 - Gr))]
    part("P08", "Knee gusset, low side", "PLY18", Gr, G + hr / cs, tp,
         [prism("x", xf[i] + pw, xf[i] + pw + tp, g_low) for i in inter], "five-sided, CH-003; face grain vertical")
    part("P09", "Knee gusset, high side", "PLY18", Gr, G + hr / cs, tp,
         [prism("x", xf[i] + pw, xf[i] + pw + tp, g_high) for i in inter], "five-sided, CH-003")
    ylo_r, yhi_r = (t, 2 * t), (W - 2 * t, W - t)
    rx0, rx1 = -re_, L + re_
    rail_len = L + 2 * re_
    part("P10", "Bottom rail", "TT45x95", rail_len, h, t,
         [prism("x", rx0, rx1, rect(y0, y1, hs, hs + h)) for y0, y1 in (ylo_r, yhi_r)],
         "on edge on the skid, outside the posts; runs %s mm past the end frames" % fmt(re_))
    part("P11", "Mid rail", "T45x95", rail_len, h, t,
         [prism("x", rx0, rx1, rect(y0, y1, mid_top - h, mid_top)) for y0, y1 in (ylo_r, yhi_r)],
         "on edge on the outer face of the posts")
    eave_tops = (zu(t), he)
    part("P12", "Eave rail", "T45x95", rail_len, h, t,
         [prism("x", rx0, rx1, rect(y0, y1, zt_ - h, zt_)) for (y0, y1), zt_ in zip((ylo_r, yhi_r), eave_tops)],
         "on edge under the rafters; carries the wall straps")
    # end walls -------------------------------------------------------------
    yc = W / 2.0
    dw = c["door_width"]
    yd0, yd1 = yc - dw / 2.0, yc + dw / 2.0
    ycl, ych = yd0 - h / 2.0, yd1 + h / 2.0

    def stud_poly(y0, y1):
        return [(y0, sill_top), (y1, sill_top), (y1, zt(y1)), (y0, zt(y0))]
    part("P13", "Centre stud, front wall", "T45x95", zt(yc + h / 2) - sill_top, h, t,
         [prism("x", 0, t, stud_poly(yc - h / 2, yc + h / 2))], "95 face in the wall; top cut to the slope")
    part("P14", "Door stud, low side", "T45x95", zt(yd0) - sill_top, h, t,
         [prism("x", L - t, L, stud_poly(yd0 - h, yd0))], "top cut to the slope")
    part("P15", "Door stud, high side", "T45x95", zt(yd1 + h) - sill_top, h, t,
         [prism("x", L - t, L, stud_poly(yd1, yd1 + h))], "top cut to the slope")
    zn0, zn1 = zj - h / 2.0, zj + h / 2.0
    part("P16", "Noggin, front wall", "T45x95", yc - h / 2 - ylp1, h, t,
         [prism("x", 0, t, rect(ylp1, yc - h / 2, zn0, zn1)), prism("x", 0, t, rect(yc + h / 2, W - ylp1, zn0, zn1))],
         "the plywood joint is on its centreline")
    part("P17", "Noggin, rear wall", "T45x95", yd0 - h - ylp1, h, t,
         [prism("x", L - t, L, rect(ylp1, yd0 - h, zn0, zn1)), prism("x", L - t, L, rect(yd1 + h, W - ylp1, zn0, zn1))])
    part("P18", "Door head", "T45x95", dw, h, t, [prism("x", L - t, L, rect(yd0, yd1, zn0, zn1))])
    pwid, phgt = wf["pophole_width"], wf["pophole_height"]
    pc = (ylp1 + yc - h / 2.0) / 2.0
    pop_top = sill_top + phgt
    py0, py1 = pc - pwid / 2.0, pc + pwid / 2.0
    ey0, ey1 = ylp0, W - ylp0
    front_lo = [(ey0, ply_bot), (py0, ply_bot), (py0, pop_top), (py1, pop_top), (py1, ply_bot), (yc, ply_bot),
                (yc, zj), (ey0, zj)]
    part("P19", "Front lower panel, pop-hole side", "PLY18", yc - ey0, zj - ply_bot, tp,
         [prism("x", -tp, 0, front_lo)], "pop hole %s x %s cut from the bottom edge" % (fmt(pwid), fmt(phgt)))
    part("P20", "Front lower panel, high side", "PLY18", ey1 - yc, zj - ply_bot, tp,
         [prism("x", -tp, 0, rect(yc, ey1, ply_bot, zj))])

    def upper(y0, y1):
        return [(y0, zj), (y1, zj), (y1, zu(y1)), (y0, zu(y0))]
    part("P21", "Front upper panel, low side", "PLY18", yc - ey0, zu(yc) - zj, tp,
         [prism("x", -tp, 0, upper(ey0, yc))], "top edge on the roof slope, under the end rafter")
    part("P22", "Front upper panel, high side", "PLY18", ey1 - yc, zu(ey1) - zj, tp,
         [prism("x", -tp, 0, upper(yc, ey1))], "top edge on the roof slope")
    part("P23", "Rear lower panel", "PLY18", ycl - ey0, zj - ply_bot, tp,
         [prism("x", L, L + tp, rect(ey0, ycl, ply_bot, zj)), prism("x", L, L + tp, rect(ych, ey1, ply_bot, zj))])
    part("P24", "Rear upper panel, low side", "PLY18", ycl - ey0, zu(ycl) - zj, tp, [prism("x", L, L + tp, upper(ey0, ycl))])
    part("P25", "Rear upper panel, middle", "PLY18", ych - ycl, zu(ych) - zj, tp, [prism("x", L, L + tp, upper(ycl, ych))])
    part("P26", "Rear upper panel, high side", "PLY18", ey1 - ych, zu(ey1) - zj, tp, [prism("x", L, L + tp, upper(ych, ey1))])
    part("P27", "Door", "PLY18", ych - ycl, zj - ply_bot, tp, [prism("x", L, L + tp, rect(ycl, ych, ply_bot, zj))],
         "lay-on, hinged on the low side; ledges outside")
    led_z = (ply_bot + 250, zj - 250 - h)
    part("P28", "Door ledge", "T45x95", ych - ycl - 40, h, t,
         [prism("y", ycl + 20, ych - 20, rect(L + tp, L + tp + t, z0, z0 + h)) for z0 in led_z], "flat on the door's outer face")
    dh = pop_top + 60 - ply_bot
    pdy0, pdy1 = pc - pwid / 2.0 - 60, pc + pwid / 2.0 + 60
    part("P29", "Pop-hole door", "PLY18", pdy1 - pdy0, dh, tp, [prism("x", -2 * tp, -tp, rect(pdy0, pdy1, ply_bot, ply_bot + dh))],
         "slides up in the guides; cord to a cleat")
    g_top = ply_bot + 2 * dh + 20
    if g_top > zj - 20:
        raise SystemExit("pop-hole guides do not fit under the panel joint")
    sp_y = [(pdy0 - 42, pdy0 - 2), (pdy1 + 2, pdy1 + 42)]
    cv_y = [(pdy0 - 42, pdy0 + 38), (pdy1 - 38, pdy1 + 42)]
    part("P30", "Pop-hole guide spacer", "PLY18", g_top - ply_bot, 40, tp,
         [prism("x", -2 * tp, -tp, rect(a, b, ply_bot, g_top)) for a, b in sp_y])
    part("P31", "Pop-hole guide cover", "PLY18", g_top - ply_bot, 80, tp,
         [prism("x", -3 * tp, -2 * tp, rect(a, b, ply_bot, g_top)) for a, b in cv_y])
    # roof ------------------------------------------------------------------
    S = rlen
    bmax = c["batten_spacing_max"]

    def slope_pt(u, off=0.0):
        """Point on the rafter top at slope distance u from its low end, offset off normal to it."""
        return (-ov + u * cs - off * math.sin(theta), zt(-ov) + u * math.sin(theta) + off * cs)
    u_lw = (t + ov) / cs
    u_hw = (W - t + ov) / cs - h
    rows = [0.0, u_lw]
    n_mid = int(math.ceil((u_hw - u_lw) / bmax))
    rows += [u_lw + (u_hw - u_lw) * k / n_mid for k in range(1, n_mid + 1)]
    rows.append(S - h)
    gaps = [rows[i + 1] - rows[i] for i in range(len(rows) - 1)]
    if max(gaps) > bmax + 1e-6:
        raise SystemExit("batten spacing %s exceeds %s" % (fmt(max(gaps)), fmt(bmax)))
    bx0, bx1 = -t - 150, L + t + 150

    def batten_poly(u):
        return [slope_pt(u), slope_pt(u + h), slope_pt(u + h, t), slope_pt(u, t)]
    part("P32", "Batten", "T45x95", bx1 - bx0, h, t, [prism("x", bx0, bx1, batten_poly(u)) for u in rows],
         "flat on the rafters, 150 mm past the end rafters")
    cover, gross = raw["stock"]["roof_sheet_cover"], raw["stock"]["roof_sheet_gross"]
    n_rs = int(math.ceil((bx1 - bx0) / cover))
    sh_len = S + 100

    def sheet_poly():
        a = (-ov - 50 * cs - t * math.sin(theta), zt(-ov) - 50 * math.sin(theta) + t * cs)
        b = (a[0] + sh_len * cs, a[1] + sh_len * math.sin(theta))
        nx, nz = -math.sin(theta), cs
        return [a, b, (b[0] + nx, b[1] + nz), (a[0] + nx, a[1] + nz)]
    rs = []
    for k in range(n_rs):
        a0 = bx0 + k * cover
        rs.append(prism("x", a0, min(a0 + cover, bx1), sheet_poly()))
    part("P33", "Roof sheet", "SHEET", sh_len, cover, SHEET_T, rs,
         "trapezoidal steel, ribs down the slope, anti-condensation backing; last sheet trimmed to %s" % fmt(
             (bx1 - bx0) - (n_rs - 1) * cover))
    # nests ------------------------------------------------------------------
    n_nests = int(math.ceil(flock / float(wf["hens_per_nest"])))
    n_units = int(math.ceil(n_nests / 2.0))
    n_nests = 2 * n_units
    U = 2 * nw + 3 * tp
    bay_clear = s - pw
    if U > bay_clear - 20:
        raise SystemExit("nest unit %s wider than the bay %s" % (fmt(U), fmt(bay_clear)))
    if n_units > n_bays - 1:
        raise SystemExit("%d nest units do not fit the %d bays behind the front bay" % (n_units, n_bays - 1))
    bays = list(range(1, n_units + 1))
    ux0 = [(xf[j] + pw + xf[j + 1]) / 2.0 - U / 2.0 for j in bays]
    slope = math.tan(math.radians(c["nest_floor_slope_deg"]))
    yb = t - tp                       # outer face of the back panels
    yfi = yb - nd                     # inner face of the nest front
    ych_ = yfi - tp - 110             # inner face of the egg-channel lip
    yl0 = ych_ - tp

    def zft(y):
        return nf - (yb - y) * slope
    fb = 18 / math.cos(math.atan(slope))
    k_lid = 150.0 / (nd + tp)

    def zlid(y):
        return nf + 450 + (y - yb) * k_lid
    front_bot = zft(yfi) + wf["egg_gap"]
    lip_top = zft(ych_) + 60
    ent_w, ent_h = 250, 250
    n_back_lo, n_back_up, n_floor, n_end, n_part, n_front, n_lip, n_cover, n_lid = ([] for _ in range(9))
    sheet_cut = []
    for x0 in ux0:
        x1 = x0 + U
        sheet_cut.append((x0, x1))
        n_back_lo.append(prism("y", yb, t, rect(x0, x1, hs, nf)))
        pts = [(x0, nf)]
        for k in range(2):
            ex = x0 + tp + nw / 2.0 + k * (nw + tp)
            pts += [(ex - ent_w / 2, nf), (ex - ent_w / 2, nf + ent_h), (ex + ent_w / 2, nf + ent_h), (ex + ent_w / 2, nf)]
        pts += [(x1, nf), (x1, nf + 450), (x0, nf + 450)]
        n_back_up.append(prism("y", yb, t, pts))
        n_floor.append(prism("x", x0 + tp, x1 - tp, [(ych_, zft(ych_) - fb), (yb, nf - fb), (yb, nf), (ych_, zft(ych_))]))
        end_poly = [(yb, nf - fb), (yl0, zft(yl0) - fb), (yl0, lip_top), (yfi - tp, lip_top), (yfi - tp, zlid(yfi - tp)),
                    (yb, zlid(yb))]
        end_poly = [(yb, nf - fb), (yb, zlid(yb)), (yfi - tp, zlid(yfi - tp)), (yfi - tp, lip_top), (yl0, lip_top),
                    (yl0, zft(yl0) - fb)]
        n_end += [prism("x", x0, x0 + tp, end_poly), prism("x", x1 - tp, x1, end_poly)]
        xm = x0 + tp + nw
        n_part.append(prism("x", xm, xm + tp, [(yfi, zft(yfi)), (yb, nf), (yb, zlid(yb)), (yfi, zlid(yfi))]))
        n_front.append(prism("y", yfi - tp, yfi, rect(x0 + tp, x1 - tp, front_bot, zlid(yfi - tp))))
        n_lip.append(prism("y", yl0, ych_, rect(x0 + tp, x1 - tp, zft(ych_) - fb, lip_top)))
        n_cover.append(prism("x", x0, x1, rect(yl0 - 10, yfi - tp, lip_top, lip_top + tp)))
        lf = yfi - tp - 20
        lb = t - 1
        kc_ = math.cos(math.atan(k_lid))
        n_lid.append(prism("x", x0 - 10, x1 + 10, [(lf, zlid(lf)), (lb, zlid(lb)), (lb, zlid(lb) + tp / kc_),
                                                   (lf, zlid(lf) + tp / kc_)]))
    # walls: sheets ----------------------------------------------------------
    wx0, wx1 = rx0, rx1
    n_ws = int(math.ceil((wx1 - wx0) / cover))
    high_top = he
    low_top = zu(t - 1)

    def wall_sheet(xa, xb, top, cuts):
        pts = [(xa, hs)]
        for c0, c1 in sorted(cuts):
            a, b = max(c0, xa), min(c1, xb)
            if a >= b:
                continue
            if a > xa + 1e-6:
                pts.append((a, hs))
            pts.append((a, mid_top))
            pts.append((b, mid_top))
            if b < xb - 1e-6:
                pts.append((b, hs))
        if pts[-1][0] < xb - 1e-6 or pts[-1][1] != hs:
            pts.append((xb, pts[-1][1] if abs(pts[-1][0] - xb) < 1e-6 else hs))
        if abs(pts[0][0] - xa) < 1e-6 and len(pts) > 1 and abs(pts[1][0] - xa) < 1e-6:
            pts = pts[1:]
        pts += [(xb, top), (xa, top)]
        out = []
        for p in pts:
            if not out or abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6:
                out.append(p)
        return out
    hw, lw = [], []
    for k in range(n_ws):
        xa = wx0 + k * cover
        xb = min(xa + cover, wx1)
        hw.append(prism("y", W - t, W - t + 1, rect(xa, xb, hs, high_top)))
        lw.append(prism("y", t - 1, t, wall_sheet(xa, xb, low_top, sheet_cut)))
    part("P34", "Wall sheet, high side", "SHEET", high_top - hs, cover, SHEET_T, hw, "ribs vertical, on the rails")
    part("P35", "Wall sheet, low side", "SHEET", low_top - hs, cover, SHEET_T, lw,
         "ribs vertical; cut out for the nest units (CH-003)")
    # perches --------------------------------------------------------------
    n_p = int(math.ceil(flock * wf["perch_mm_per_hen"] / float(Wi)))
    px = [t + wf["perch_wall_clearance"] + k * (t + wf["perch_clear_spacing"]) for k in range(n_p)]
    k_led = next((i for i in range(n_f) if xf[i] + pw >= px[-1] + t), None)
    if k_led is None or k_led >= n_bays:
        raise SystemExit("perches run past the second-last frame")
    led_len = xf[k_led] + pw
    led_z0 = ph - h - h
    part("P36", "Perch ledger", "T45x95", led_len, h, t,
         [prism("x", 0, led_len, rect(ylp1, ylp1 + t, led_z0, led_z0 + h)),
          prism("x", 0, led_len, rect(W - ylp1 - t, W - ylp1, led_z0, led_z0 + h))],
         "on the inner face of the posts")
    part("P37", "Perch", "T45x95", Wi, h, t,
         [prism("y", ylp1, W - ylp1, rect(x, x + t, ph - h, ph)) for x in px],
         "on edge, top edges rounded to 10 mm radius; all at one height")
    part("P38", "Nest back, lower", "PLY18", U, nf - hs, tp, n_back_lo, "screwed to the bottom rail")
    part("P39", "Nest back, upper", "PLY18", U, 450, tp, n_back_up, "two entrances %s x %s from the bottom edge" % (ent_w, ent_h))
    part("P40", "Nest floor", "PLY18", yb - ych_, U - 2 * tp, tp, n_floor,
         "slopes %s deg down to the egg channel; nest pad on top" % fmt(c["nest_floor_slope_deg"]))
    part("P41", "Nest end", "PLY18", yb - yl0, zlid(yb) - (zft(yl0) - fb), tp, n_end, "six-sided, CH-004")
    part("P42", "Nest partition", "PLY18", nd, zlid(yb) - zft(yfi), tp, n_part, "four-sided, CH-004")
    part("P43", "Nest front", "PLY18", U - 2 * tp, zlid(yfi - tp) - front_bot, tp, n_front,
         "%s mm egg gap under it" % fmt(wf["egg_gap"]))
    part("P44", "Egg channel lip", "PLY18", U - 2 * tp, lip_top - (zft(ych_) - fb), tp, n_lip)
    part("P45", "Egg channel cover", "PLY18", U, yfi - tp - (yl0 - 10), tp, n_cover, "hinged on the nest front")
    part("P46", "Nest lid", "PLY18", U + 20, (t - 1 - (yfi - tp - 20)) / math.cos(math.atan(k_lid)), tp, n_lid,
         "hinged at the wall")
    tpl_x = [(-nose - 50, -nose + 260), (L + nose - 260, L + nose + 50)]
    tpl = [prism("y", y0, y0 + 8, rect(a, b, fx["tow_bolt_z"] - 30, fx["tow_bolt_z"] + 30))
           for y0 in (-8, W) for a, b in tpl_x]
    part("P47", "Tow and anchor plate", "STEEL60x8", 310, 60, 8, tpl,
         "galvanised flat bar; 2 holes 13 mm for M12, 1 hole 18 mm for a shackle")
    parts.sort(key=lambda p: p["id"])

    # ---- fastener set-out to EN 1995-1-1 Table 8.2 / 8.4, per joint and force direction
    setouts = []

    def so(joint, fastener, d, kind, member, alpha, provided, rules):
        req = spacing_rule(kind, d, alpha)
        for key, have in provided.items():
            need = req[key]
            setouts.append({"joint": joint, "fastener": fastener, "member": member, "alpha": alpha,
                            "rule": key, "required": need, "provided": have, "ok": have >= need - 1e-6})
    gp_y = (ylp0 + 35, ylp1 - 35)
    gp_dz = (60, 90, 120, 150, 180, 210, 240, 270)
    so("J1 gusset to post", "S5x45", 5, "screw", "post, uplift along grain to its top end", 0,
       {"a3t": gp_dz[0], "a1": gp_dz[1] - gp_dz[0], "a4c": 35}, None)
    so("J1 gusset to post", "S5x45", 5, "screw", "post, wind across the grain (both edges loaded)", 90,
       {"a4t": 35, "a2": gp_y[1] - gp_y[0]}, None)
    gr_y = (ylp0 + 25, ylp0 + 70, ylp1 + 30)
    gr_off = (40, 85)                 # from the rafter top edge, normal to it
    so("J2 gusset to rafter", "S5x45", 5, "screw", "rafter, uplift across the grain to its top edge",
       90 - math.degrees(theta), {"a4t": gr_off[0], "a2": gr_off[1] - gr_off[0], "a4c": hr - gr_off[1]}, None)
    so("J2 gusset to rafter", "S5x45", 5, "screw", "rafter, wind along the grain", 0,
       {"a1": (gr_y[1] - gr_y[0]) * cs, "a3t": (gr_y[0] + ov) / cs}, None)
    so("J4 post to skid", "M%d" % db, db, "bolt", "post, uplift along the grain to its bottom end", 0,
       {"a3t": zb - pb}, None)
    so("J4 post to skid", "M%d" % db, db, "bolt", "skid, uplift across the grain to its top edge", 90,
       {"a4t": hs - zb}, None)
    so("J4 post to skid", "M%d" % db, db, "bolt", "skid, snow across the grain to its bottom edge", 90,
       {"a4t": zb}, None)
    so("J4 post to skid", "M%d" % db, db, "bolt", "corner post, end-wall wind across the grain (x)", 90,
       {"a4t": pw / 2.0}, None)
    so("J5 rail to post", "S6x100", 6, "screw", "post, wall-bracing force across the grain (x)", 90,
       {"a4t": pw / 2.0}, None)
    so("J5 rail to post", "S6x100", 6, "screw", "rail, force along the grain to its end", 0,
       {"a3t": re_ + pw / 2.0}, None)
    so("J5 rail to post", "S6x100", 6, "screw", "rail, strap uplift across the grain", 90,
       {"a4t": h / 2.0}, None)
    phi = math.degrees(math.atan2(eave_tops[0] - h / 2 - (hs + h / 2), (xf[1] - 60) - (pw + 60)))
    so("J6 wall strap to rail", "CS5x40", 5, "screw", "rail, strap force at %.0f deg to the grain" % phi, phi,
       {"a4t": 35, "a4c": 35, "a2": 25, "a1": 30, "a3t": re_ + pw + 60}, None)
    so("J7 bottom rail to skid", "S6x160", 6, "screw", "rail and skid, force along the grain", 0,
       {"a4t": t / 2.0, "a1": fx["bottom_rail_screw_spacing"], "a3t": 150}, None)
    so("J8 batten to rafter", "S6x100", 6, "screw", "rafter, diaphragm force along the grain", 0,
       {"a4t": t / 2.0}, None)
    so("J8 batten to rafter", "S6x100", 6, "screw", "batten, diaphragm force across the grain", 90,
       {"a4t": h / 2.0}, None)
    so("J9 roof strap to batten", "CS5x40", 5, "screw", "batten, strap force across the grain", 90,
       {"a4t": h / 2.0, "a3t": 150}, None)
    so("J10 end rafter to corner post", "S6x100", 6, "screw", "rafter, uplift across the grain to its top edge", 90,
       {"a4t": 50, "a2": 45, "a4c": hr - 95}, None)
    so("J10 end rafter to corner post", "S6x100", 6, "screw", "corner post, uplift along the grain to its top end", 0,
       {"a3t": 50 + 75}, None)
    so("J10 end rafter to corner post", "S6x100", 6, "screw", "corner post, diaphragm force across the grain (y)", 90,
       {"a4t": pw / 2.0}, None)
    so("J11 ledger to post", "S6x100", 6, "screw", "ledger, perch load across the grain to its top edge", 90,
       {"a4t": 50, "a4c": h - 50, "a1": 45}, None)
    so("J11 ledger to post", "S6x100", 6, "screw", "post, perch load along the grain", 0,
       {"a4t": 25, "a2": 45}, None)
    so("J12 nest back to rail", "H5x45", 5, "screw", "rail, nest weight across the grain to its bottom edge", 90,
       {"a4t": h / 2.0, "a4c": h / 2.0}, None)
    so("J12 nest back to rail", "H5x45", 5, "screw", "plywood back, weight towards its bottom edge", 90,
       {"a4t": min(nf - hs, 450) - 47.5 if False else (hs + h / 2.0) - hs}, None)
    tb_d, tb_z = fx["tow_bolt_d"], fx["tow_bolt_z"]
    z_bot_at_bolt = 80 - 80 * 110 / 150.0
    so("J13 tow plate to skid", "M%d" % tb_d, tb_d, "bolt", "skid, tow along the grain to its end", 0,
       {"a3t": 110, "a1": 100}, None)
    so("J13 tow plate to skid", "M%d" % tb_d, tb_d, "bolt", "skid, anchor pull down across the grain", 90,
       {"a4t": tb_z - z_bot_at_bolt, "a4c": hs - tb_z}, None)
    so("J14 end wall plywood to framing", "S5x45", 5, "screw", "plywood, racking parallel to the panel edge", 0,
       {"a4t": 20}, None)
    so("J14 end wall plywood to framing", "S5x45", 5, "screw", "sill, racking along the grain", 0,
       {"a4c": sill_top - (ply_bot + 30)}, None)
    bad = [x for x in setouts if not x["ok"]]
    if bad:
        b = bad[0]
        raise SystemExit("Table 8.2/8.4 set-out not met: %s, %s, %s %s < %s" % (
            b["joint"], b["member"], b["rule"], fmt(b["provided"]), fmt(b["required"])))

    # ---- fastener counts
    n_inter = len(inter)
    lam_per_skid = int((Ls - 100) // fx["lamination_screw_spacing"]) + 1
    n_br = int((rail_len - 300) // fx["bottom_rail_screw_spacing"]) + 1

    def panel_screws(poly):
        per = sum(math.hypot(poly[(i + 1) % len(poly)][0] - poly[i][0], poly[(i + 1) % len(poly)][1] - poly[i][1])
                  for i in range(len(poly)))
        return int(math.ceil(per / fx["panel_screw_spacing_max"]))
    end_panels = [s_ for p in parts if p["id"] in ("P19", "P20", "P21", "P22", "P23", "P24", "P25", "P26") for s_ in p["solids"]]
    n_end_ply = sum(panel_screws(s_["poly"]) for s_ in end_panels)
    straps_wall = 2 * 2
    straps_roof = 2 * 2
    joints = [
        ("S5x70", "skid laminations, face to face", 2 * lam_per_skid),
        ("S5x70", "end sills to corner posts, skewed", 2 * 4),
        ("S5x70", "studs to sill and end rafter", 3 * 4),
        ("S5x70", "noggins and door head, skewed", 5 * 4),
        ("S5x45", "knee gussets: 16 into the post, 6 into the rafter", 22 * 2 * n_inter),
        ("S5x45", "end wall plywood at 150 mm on the edges", n_end_ply),
        ("S5x45", "door ledges", 6 * 2),
        ("S5x45", "pop-hole guides", 5 * 4),
        ("H5x45", "nest units to the rails, 8 per unit (HBS, ETA)", 8 * n_units),
        ("S5x45", "nest units: 36 to assemble", 36 * n_units),
        ("S6x100", "rails to posts, 1 per crossing, 2 at corner posts", 3 * 2 * (n_f + 2)),
        ("S6x100", "battens to rafters, 1 per crossing", len(rows) * n_f),
        ("S6x100", "end rafters to corner posts and studs", 2 * (2 * 2 + 2) + 2 * 1 * 2),
        ("S6x100", "perch ledgers to posts, 2 per post", 2 * 2 * (k_led + 1)),
        ("S6x160", "bottom rails into the skids", 2 * n_br),
        ("S6x160", "perches down into the ledgers", 2 * n_p),
        ("B10x200", "posts to skids, 1 per post", 2 * n_f),
        ("B12x130", "tow and anchor plates, 2 per plate", 8),
        ("CS5x40", "steel straps, %d per end" % fx["strap_screws_per_end"], (straps_wall + straps_roof) * 2 * fx["strap_screws_per_end"]),
    ]
    count = {}
    for item, _, n in joints:
        count[item] = count.get(item, 0) + n
    count["RS48x35"] = n_rs * len(rows) * 4 + 2 * n_ws * 3 * 4
    # straps
    wall_strap = math.hypot((xf[1] - 60) - (pw + 60), (eave_tops[0] - h / 2) - (hs + h / 2))
    roof_strap = math.hypot(xf[1] - 0, (W - 2 * t) / cs)
    strap_m = (straps_wall * wall_strap + straps_roof * roof_strap) / 1000.0
    # mesh: apron 500 wide round the base, eave strips 250 wide
    apron_len = 2 * Ls + 2 * W
    eave_strip = 2 * rail_len
    mesh_strip_m = (apron_len + eave_strip) / 1000.0      # in 0.5 m wide strips cut from the roll
    vent_gaps = sorted(raf_x)
    vent_len = sum(max(0.0, vent_gaps[i + 1][0] - vent_gaps[i][1]) for i in range(len(vent_gaps) - 1))
    vent_area = 2 * vent_len * hr / cs
    # mass and centre of mass
    mass, mx, my, mz = 0.0, 0.0, 0.0, 0.0
    group_mass = {}
    for pt in parts:
        for s_ in pt["solids"]:
            ar = area(s_["poly"])
            th = s_["a1"] - s_["a0"]
            if pt["material"] == "PLY18":
                m = ar * 1e-6 * PLY_MASS_M2
            elif pt["material"] == "SHEET":
                m = ar * 1e-6 * SHEET_MASS_M2
            elif pt["material"].startswith("STEEL"):
                m = ar * th * 1e-9 * STEEL_DENSITY
            else:
                m = ar * th * 1e-9 * DENSITY[pt["material"]]
            b = bbox(s_)
            mass += m
            mx += m * (b[0] + b[3]) / 2
            my += m * (b[1] + b[4]) / 2
            mz += m * (b[2] + b[5]) / 2
            group_mass[pt["id"]] = group_mass.get(pt["id"], 0.0) + m
    allb = [bbox(s_) for pt in parts for s_ in pt["solids"]]
    env = [min(b[k] for b in allb) for k in range(3)] + [max(b[k + 3] for b in allb) for k in range(3)]
    nest_unit_mass = sum(group_mass[k] for k in ("P38", "P39", "P40", "P41", "P42", "P43", "P44", "P45", "P46")) / n_units
    frame_mass = (group_mass["P03"] + group_mass["P04"] + group_mass["P07"] * n_inter / n_f
                  + group_mass["P08"] + group_mass["P09"]) / max(n_inter, 1)
    return {
        "raw": raw, "p": c, "duty": d, "welfare": wf, "fixing": fx, "parts": parts, "joints": joints, "count": count,
        "W": W, "L": L, "Wi": Wi, "Li": Li, "floor_area": floor_area, "s": s, "xf": xf, "n_f": n_f, "n_bays": n_bays,
        "n_inter": n_inter, "tan": tan, "theta": theta, "cos": cs, "zu": zu, "zt": zt, "le": le, "he": he, "ov": ov,
        "nose": nose, "Ls": Ls, "hs": hs, "hr": hr, "pw": pw, "pb": pb, "zb": zb, "ylp0": ylp0, "ylp1": ylp1,
        "yhp0": yhp0, "yhp1": yhp1, "sill_top": sill_top, "ply_bot": ply_bot, "zj": zj, "pc": pc, "pop_top": pop_top,
        "yd0": yd0, "yd1": yd1, "ycl": ycl, "ych": ych, "mid_top": mid_top, "eave_tops": eave_tops,
        "rows": rows, "bx0": bx0, "bx1": bx1, "n_rs": n_rs, "sh_len": sh_len, "n_ws": n_ws, "rail_len": rail_len,
        "rx0": rx0, "rx1": rx1, "rlen": rlen, "raf_x": raf_x,
        "n_nests": n_nests, "n_units": n_units, "U": U, "ux0": ux0, "nest_bays": bays, "yb": yb, "yfi": yfi,
        "ych_": ych_, "yl0": yl0, "front_bot": front_bot, "lip_top": lip_top, "nest_slope": slope,
        "n_p": n_p, "px": px, "k_led": k_led, "led_len": led_len, "led_z0": led_z0, "perch_span": Wi - t,
        "gp_y": gp_y, "gp_dz": gp_dz, "gr_y": gr_y, "gr_off": gr_off, "G": G, "Gr": Gr,
        "setouts": setouts, "wall_strap_len": wall_strap, "roof_strap_len": roof_strap, "strap_m": strap_m,
        "strap_angle_deg": phi, "mesh_strip_m": mesh_strip_m, "apron_len": apron_len, "vent_area": vent_area,
        "mass_kg": mass, "cog": (mx / mass, my / mass, mz / mass), "env": env, "group_mass": group_mass,
        "nest_unit_mass": nest_unit_mass, "frame_mass": frame_mass, "n_br": n_br,
        "wall_area_long": (L, (le + he) / 2.0), "end_area": W * (le + he) / 2.0,
    }


# ------------------------------------------------------- cut list and stock

def cut_list(geo):
    return [{"part": pt["id"], "name": pt["name"], "material": pt["material"], "qty": pt["qty"],
             "length_mm": fmt(mm(pt["length"])), "width_mm": fmt(mm(pt["width"])),
             "thickness_mm": fmt(pt["thickness"]), "notes": pt["notes"],
             "stock_mm": fmt(pt["stock_length"]) if pt["material"] in SEC else ""} for pt in geo["parts"]]


def pack_lengths(pieces, stock_len, s):
    usable = stock_len - 2 * s["end_trim"]
    boards = []
    for ln, pid in pieces:
        for b in boards:
            if b["used"] + ln + s["kerf"] <= usable:
                b["pieces"].append((ln, pid))
                b["used"] += ln + s["kerf"]
                break
        else:
            boards.append({"pieces": [(ln, pid)], "used": ln + s["kerf"]})
    return boards


def stock_plan(geo):
    s = geo["raw"]["stock"]
    rows, timber = [], {}
    for mat in TIMBER:
        pieces = []
        for pt in geo["parts"]:
            if pt["material"] == mat:
                pieces += [(pt["stock_length"], pt["id"])] * pt["qty"]
        if not pieces:
            continue
        pieces.sort(key=lambda p: (-p[0], p[1]))
        longest = pieces[0][0] + s["kerf"] + 2 * s["end_trim"]
        best = None
        for sl in s["lengths_available"]:
            if sl < longest:
                continue
            b = pack_lengths(pieces, sl, s)
            key = (len(b) * sl, sl)
            if best is None or key < best[0]:
                best = (key, sl, b)
        if best is None:
            raise SystemExit("a %s mm piece of %s is longer than any stock length" % (pieces[0][0], mat))
        _, sl, boards = best
        timber[mat] = (sl, boards)
        usable = sl - 2 * s["end_trim"]
        for i, b in enumerate(boards, 1):
            rows.append({"stock": mat, "board": i, "stock_length_mm": sl,
                         "cuts": " + ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"]),
                         "used_mm": fmt(b["used"]), "offcut_mm": fmt(usable - b["used"])})
    sx, sy = s["sheet"]
    tr, k = s["sheet_edge_trim"], s["kerf"]
    rects = []
    for pt in geo["parts"]:
        if pt["material"] == "PLY18":
            w, hh = ply_rect(pt)
            if w < hh:
                w, hh = hh, w
            if w + 2 * tr > sx:
                w, hh = hh, w
            rects += [(pt["id"], w, hh)] * pt["qty"]
    rects.sort(key=lambda r: (-r[2], -r[1], r[0]))
    sheets = []                  # each: list of shelves [y, height, x_used, items]
    for pid, w, hh in rects:
        if w + 2 * tr > sx or hh + 2 * tr > sy:
            raise SystemExit("%s does not fit the stock sheet" % pid)
        placed = False
        for sh in sheets:
            for shelf in sh["shelves"]:
                if hh <= shelf["h"] and shelf["x"] + w <= sx - tr:
                    sh["items"].append((pid, shelf["x"], shelf["y"], w, hh))
                    shelf["x"] += w + k
                    placed = True
                    break
            if placed:
                break
            ytop = sh["shelves"][-1]["y"] + sh["shelves"][-1]["h"] + k
            if ytop + hh <= sy - tr:
                sh["shelves"].append({"y": ytop, "h": hh, "x": tr + w + k})
                sh["items"].append((pid, tr, ytop, w, hh))
                placed = True
                break
        if not placed:
            sheets.append({"shelves": [{"y": tr, "h": hh, "x": tr + w + k}], "items": [(pid, tr, tr, w, hh)]})
    layout = [sh["items"] for sh in sheets]
    for i, sh in enumerate(layout, 1):
        rows.append({"stock": "PLY18", "board": i, "stock_length_mm": "%s x %s" % (sx, sy),
                     "cuts": " + ".join("%s %s x %s" % (pid, fmt(mm(w)), fmt(mm(hh))) for pid, _, _, w, hh in sh),
                     "used_mm": "", "offcut_mm": ""})
    return rows, timber, layout


def ply_rect(pt):
    s_ = pt["solids"][0]
    us = [p[0] for p in s_["poly"]]
    vs = [p[1] for p in s_["poly"]]
    return mm(max(us) - min(us)) + 1, mm(max(vs) - min(vs)) + 1


# ---------------------------------------------------------------------- BOM

def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in fields})
    return buf.getvalue()


CUT_FIELDS = ["part", "name", "material", "qty", "length_mm", "width_mm", "thickness_mm", "stock_mm", "notes"]
BOM_FIELDS = ["line", "item", "parts", "description", "qty_required", "unit_required",
              "purchase_qty", "purchase_unit", "unit_price_eur", "line_total_eur",
              "vat", "price_date", "supplier", "make_buy_reuse", "notes"]


def pack_size(unit):
    m = re.match(r"(?:box|roll|pack) of (\d+)", unit)
    return int(m.group(1)) if m else None


def bom(geo, prices, timber, layout):
    pr = {r["item"]: r for r in prices}
    st = geo["raw"]["stock"]
    lines = []
    for mat in TIMBER:
        if mat not in timber:
            continue
        sl, boards = timber[mat]
        need = sum(p["stock_length"] * p["qty"] for p in geo["parts"] if p["material"] == mat) / 1000.0
        ids = sorted(p["id"] for p in geo["parts"] if p["material"] == mat)
        lines.append((mat, "%s-%s" % (ids[0], ids[-1]) if len(ids) > 1 else ids[0], need, "m",
                      len(boards) * sl / 1000.0, "buy", "%d lengths of %s mm; see stock-plan.csv" % (len(boards), fmt(sl))))
    lines.append(("PLY18", "end walls, gussets, nests, doors", len(layout), "sheet", len(layout), "buy",
                  "%d sheets 1525 x 1525; see CH-006" % len(layout)))
    sheet_m2 = (geo["n_rs"] * geo["sh_len"] * st["roof_sheet_gross"]
                + 2 * geo["n_ws"] * (geo["he"] + geo["eave_tops"][0]) / 2.0 * st["roof_sheet_gross"]) * 1e-6
    lines.append(("SHEET", "P33-P35", round(sheet_m2, 2), "m2", round(sheet_m2, 2), "buy",
                  "%d roof sheets %s long, %d wall sheets per side; ordered cut to length" % (
                      geo["n_rs"], fmt(mm(geo["sh_len"])), geo["n_ws"])))
    lines.append(("MESH13", "apron, eave vents", round(geo["mesh_strip_m"] * 0.5, 2), "m2",
                  int(math.ceil(geo["mesh_strip_m"] * 0.5 / (st["mesh_roll"][0] * st["mesh_roll"][1] * 1e-6))), "buy",
                  "cut into 500 mm strips: apron %.1f m round the base, eave strips %.1f m" % (
                      geo["apron_len"] / 1000.0, 2 * geo["rail_len"] / 1000.0)))
    lines.append(("STRAP40", "wall and roof bracing", round(geo["strap_m"], 2), "m",
                  int(math.ceil(geo["strap_m"] / st["strap_roll_m"])), "buy", "8 straps, CH-005"))
    lines.append(("FLAT60x8", "P47", 1.24, "m", 1.24, "buy", "4 plates of 310 mm"))
    for item, parts_txt in (("S5x45", "plywood to timber"), ("H5x45", "nest units to the rails"), ("S5x70", "laminations, studs, noggins"),
                            ("S6x100", "rails, battens, ledgers, end rafters"), ("S6x160", "bottom rails, perches"),
                            ("CS5x40", "steel straps"), ("RS48x35", "roof and wall sheets")):
        lines.append((item, parts_txt, geo["count"][item], "pcs", None, "buy", "CH-005"))
    for item, parts_txt, n, note in (
            ("B10x200", "posts to skids", geo["count"]["B10x200"], "with nut and 2 washers"),
            ("B12x130", "tow and anchor plates", geo["count"]["B12x130"], "with nut and 2 washers"),
            ("SHACKLE", "tow and anchor points", 4, ""),
            ("ANCHOR", "ground anchors", 4, "each proof-loaded on site (acceptance test T5)"),
            ("RATCHET", "anchor straps", 4, ""),
            ("HINGE", "door 2, lids 2 per unit, channel covers 2 per unit", 2 + 4 * geo["n_units"], ""),
            ("HASP", "door, lids, covers", 1 + 2 * geo["n_units"], ""),
            ("NESTPAD", "roll-away nest floors", geo["n_nests"], "cut to %s x %s" % (geo["welfare"]["nest_width"], geo["welfare"]["nest_depth"])),
            ("FILLER", "eave rib fillers under the roof sheet", int(math.ceil(2 * (geo["bx1"] - geo["bx0"]) / 1000.0)), "1 m pieces"),
            ("STAPLE", "mesh to timber", 1, ""),
            ("PEG", "apron ground pegs at 500 mm", int(math.ceil(geo["apron_len"] / 500.0)), ""),
            ("CORD", "pop-hole door cord and cleat", 1, ""),
            ("PAINT", "plywood edges and faces", 1, "")):
        lines.append((item, parts_txt, n, "pcs" if item not in ("STAPLE", "CORD", "PAINT") else "set", n, "buy", note))
    rows, known_total, unknown = [], 0.0, []
    for i, (item, parts_, qty, unit, pqty, mbr, note) in enumerate(lines, 1):
        p = pr[item]
        pu = p["purchase_unit"]
        if pqty is None:
            ps = pack_size(pu)
            pqty = int(math.ceil(qty / float(ps))) if ps else qty
        price = p["unit_price_eur"].strip()
        if price:
            total = float(price) * pqty
            known_total += round(total, 2)
            price_txt, total_txt = money(float(price)), money(total)
        else:
            unknown.append(item)
            price_txt, total_txt = "unknown", "unknown"
        rows.append({"line": i, "item": item, "parts": parts_, "description": p["description"],
                     "qty_required": "%.2f" % qty if isinstance(qty, float) else qty, "unit_required": unit,
                     "purchase_qty": "%.2f" % pqty if isinstance(pqty, float) else pqty,
                     "purchase_unit": pu, "unit_price_eur": price_txt, "line_total_eur": total_txt,
                     "vat": p["vat"] or "unknown", "price_date": p["price_date"],
                     "supplier": p["supplier"] or "unknown", "make_buy_reuse": mbr,
                     "notes": "; ".join(x for x in (note, p["note"]) if x)})
    summary = {"known_total_eur": round(known_total, 2), "unknown_items": unknown,
               "complete": not unknown, "currency": "EUR", "region": "Estonia, retail",
               "price_date": max(r["price_date"] for r in prices if r["price_date"])}
    return rows, summary


# ------------------------------------------------------------------ drawing

class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.items = []
        self.dims = {}

    def add(self, s):
        self.items.append(s)

    def rect(self, x, y, w, h, cls="part", extra=""):
        self.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" class="%s"%s/>' % (x, y, w, h, cls, extra))

    def poly(self, pts, cls="part", fill=None):
        f = ' style="fill:%s"' % fill if fill else ""
        self.add('<polygon points="%s" class="%s"%s/>' % (" ".join("%.2f,%.2f" % p for p in pts), cls, f))

    def line(self, x1, y1, x2, y2, cls="thin"):
        self.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="%s"/>' % (x1, y1, x2, y2, cls))

    def circle(self, x, y, r, cls="hole"):
        self.add('<circle cx="%.2f" cy="%.2f" r="%.2f" class="%s"/>' % (x, y, r, cls))

    def text(self, x, y, s, size=3.0, anchor="middle", cls="t", rot=None, extra=""):
        tr = ' transform="rotate(%d %.2f %.2f)"' % (rot, x, y) if rot else ""
        self.add('<text x="%.2f" y="%.2f" font-size="%.1f" text-anchor="%s" class="%s"%s%s>%s</text>' % (
            x, y, size, anchor, cls, tr, extra, html.escape(s)))

    def dim_h(self, x1, x2, y_ref, offset, value, key):
        y = y_ref + offset
        self.line(x1, y_ref, x1, y + (1.5 if offset > 0 else -1.5))
        self.line(x2, y_ref, x2, y + (1.5 if offset > 0 else -1.5))
        self.line(x1, y, x2, y, "dim")
        for x in (x1, x2):
            self.line(x - 1, y + 1, x + 1, y - 1, "dim")
        self.text((x1 + x2) / 2, y - 1, fmt(value), 2.4, extra=' data-dim="%s" data-value="%s"' % (key, fmt(value)))
        self.dims[key] = fmt(value)

    def dim_v(self, y1, y2, x_ref, offset, value, key):
        x = x_ref + offset
        self.line(x_ref, y1, x + (1.5 if offset > 0 else -1.5), y1)
        self.line(x_ref, y2, x + (1.5 if offset > 0 else -1.5), y2)
        self.line(x, y1, x, y2, "dim")
        for y in (y1, y2):
            self.line(x - 1, y + 1, x + 1, y - 1, "dim")
        self.text(x - 1, (y1 + y2) / 2, fmt(value), 2.4, rot=-90,
                  extra=' data-dim="%s" data-value="%s"' % (key, fmt(value)))
        self.dims[key] = fmt(value)

    def render(self, meta):
        meta = dict(meta)
        meta["dims"] = dict(sorted(self.dims.items()))
        style = ("<style>.part{fill:#fff;stroke:#111;stroke-width:0.3}.ply{fill:#f3ead7;stroke:#111;stroke-width:0.3}"
                 ".timber{fill:#fbf6ec;stroke:#111;stroke-width:0.3}.treated{fill:#e3ead2;stroke:#111;stroke-width:0.3}"
                 ".sheet{fill:#dfe4ea;stroke:#333;stroke-width:0.25}.steel{fill:#b8bec6;stroke:#111;stroke-width:0.3}"
                 ".thin{stroke:#555;stroke-width:0.18}.dim{stroke:#1f4e79;stroke-width:0.18}"
                 ".hole{fill:none;stroke:#c00000;stroke-width:0.25}.frame{fill:none;stroke:#111;stroke-width:0.5}"
                 ".strap{fill:none;stroke:#7030a0;stroke-width:0.45;stroke-dasharray:2,1}"
                 ".t{font-family:DejaVu Sans,Arial,sans-serif;fill:#111}.b{font-weight:bold}"
                 ".hid{fill:none;stroke:#777;stroke-width:0.2;stroke-dasharray:1.2,0.8}"
                 ".warn{font-family:DejaVu Sans,Arial,sans-serif;fill:#c00000;font-weight:bold}</style>")
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" viewBox="0 0 %s %s">\n'
                '<title>%s</title>\n<metadata id="ac-pack">%s</metadata>\n%s\n%s\n</svg>\n') % (
                    self.w, self.h, self.w, self.h, html.escape(self.title),
                    html.escape(json.dumps(meta, sort_keys=True)), style, "\n".join(self.items))


def sheet_frame(svg, geo, number, name, scale_txt, sheet_of):
    raw = geo["raw"]
    svg.rect(10, 10, svg.w - 20, svg.h - 20, "frame")
    x0, y0 = svg.w - 190, svg.h - 52
    svg.rect(x0, y0, 180, 42, "frame")
    for yy in (y0 + 10, y0 + 20, y0 + 30):
        svg.line(x0, yy, x0 + 180, yy, "thin")
    svg.text(x0 + 3, y0 + 7, "%s  %s" % (number, name), 4, "start", "t b")
    svg.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (raw["id"], raw["revision"], raw["title"]), 2.4, "start")
    svg.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale_txt, sheet_of), 2.5, "start")
    svg.text(x0 + 3, y0 + 37, "Parameters %s. Licence CERN-OHL-S-2.0. Applied Commons." % geo["param_hash"], 2.5, "start")
    svg.text(20, 20, "DRAFT: NOT BUILD-READY. Independent review and physical tests outstanding.", 4, "start", "warn")


def cls_for(mat):
    if mat == "PLY18":
        return "ply"
    if mat == "SHEET":
        return "sheet"
    if mat.startswith("STEEL"):
        return "steel"
    if mat.startswith("TT"):
        return "treated"
    return "timber"


def project(pr, view):
    x0, y0, z0, x1, y1, z1 = bbox(pr)
    if view == "side":                    # seen from -y: h = x, v = z
        out = pr["poly"] if pr["axis"] == "y" else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        return out, y0
    if view == "front":                   # seen from -x: h = -y, v = z
        out = [(-u, v) for u, v in pr["poly"]] if pr["axis"] == "x" else [(-y0, z0), (-y1, z0), (-y1, z1), (-y0, z1)]
        return out, x0
    if view == "end":                     # seen from +x: h = y, v = z
        out = pr["poly"] if pr["axis"] == "x" else [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        return out, -x1
    if view == "plan":
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -z1
    raise ValueError(view)


def draw_view(svg, geo, view, ox, oy, sc, only=None, skip=(), clip=None):
    items = []
    for pt in geo["parts"]:
        if pt["id"] in skip:
            continue
        for si, s_ in enumerate(pt["solids"]):
            key = "%s:%d" % (pt["id"], si)
            if only is not None and pt["id"] not in only and key not in only:
                continue
            if clip and not clip(s_):
                continue
            out, depth = project(s_, view)
            items.append((-depth, pt["id"], si, out, pt["material"]))
    items.sort(key=lambda i: (i[0], i[1], i[2]))
    for _, pid, _, out, mat in items:
        svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], cls_for(mat))


def iso_pt(x, y, z):
    return ((x - y) / math.sqrt(2), -(x + y + 2 * z) / math.sqrt(6))


def _newell(f):
    n = len(f)
    return (sum((f[i][1] - f[(i + 1) % n][1]) * (f[i][2] + f[(i + 1) % n][2]) for i in range(n)),
            sum((f[i][2] - f[(i + 1) % n][2]) * (f[i][0] + f[(i + 1) % n][0]) for i in range(n)),
            sum((f[i][0] - f[(i + 1) % n][0]) * (f[i][1] + f[(i + 1) % n][1]) for i in range(n)))


def _faces(pr):
    """Faces counter-clockwise seen from outside, with unit outward normals."""
    poly = list(pr["poly"])
    if signed_area(poly) < 0:
        poly.reverse()
    ax = pr["axis"]

    def p3(a, q):
        return (a, q[0], q[1]) if ax == "x" else (q[0], a, q[1])
    axis_v = (1, 0, 0) if ax == "x" else (0, 1, 0)
    faces = [([p3(pr["a0"], q) for q in poly], tuple(-c for c in axis_v)),
             ([p3(pr["a1"], q) for q in poly], tuple(axis_v))]
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        du, dv = poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]
        exp = (0, dv, -du) if ax == "x" else (dv, 0, -du)
        faces.append(([p3(pr["a0"], poly[i]), p3(pr["a0"], poly[j]), p3(pr["a1"], poly[j]), p3(pr["a1"], poly[i])], exp))
    out = []
    for f, exp in faces:
        nx, ny, nz = _newell(f)
        if nx * exp[0] + ny * exp[1] + nz * exp[2] < 0:
            f = list(reversed(f))
            nx, ny, nz = -nx, -ny, -nz
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        out.append((f, (nx / ln, ny / ln, nz / ln)))
    return out


def _shade(hexcol, f):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


VIEWER = (-1 / math.sqrt(3), -1 / math.sqrt(3), 1 / math.sqrt(3))
LIGHT = (-0.3, -0.55, 0.78)
COLOURS = {"PLY18": "#efe2c4", "SHEET": "#d5dbe2", "STEEL60x8": "#aab0b8"}


def _iso_rect(b):
    pts = [iso_pt(x, y, z) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def _iso_order(items):
    boxes = [bbox(s_) for s_, _, _ in items]
    tol = 1e-6

    def separated(a, b):
        return a[0] >= b[3] - tol or b[0] >= a[3] - tol or a[1] >= b[4] - tol or b[1] >= a[4] - tol \
            or a[2] >= b[5] - tol or b[2] >= a[5] - tol

    def behind(i, j):
        a, b = boxes[i], boxes[j]
        if separated(a, b):
            return a[0] >= b[3] - tol or a[1] >= b[4] - tol or a[5] <= b[2] + tol
        li, lj = items[i][2], items[j][2]
        if li != lj:
            return li < lj
        return (a[2] + a[5]) < (b[2] + b[5])
    n = len(items)
    rects = [_iso_rect(b) for b in boxes]
    after = {i: set() for i in range(n)}
    indeg = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            ri, rj = rects[i], rects[j]
            if ri[2] <= rj[0] or rj[2] <= ri[0] or ri[3] <= rj[1] or rj[3] <= ri[1]:
                continue
            bij, bji = behind(i, j), behind(j, i)
            if bij and not bji:
                after[i].add(j)
                indeg[j] += 1
            elif bji and not bij:
                after[j].add(i)
                indeg[i] += 1

    def depth(i):
        b = boxes[i]
        return ((b[0] + b[3]) + (b[1] + b[4]) - (b[2] + b[5]), -i)
    out, done = [], [False] * n
    while len(out) < n:
        ready = [i for i in range(n) if not done[i] and indeg[i] == 0] or [i for i in range(n) if not done[i]]
        i = max(ready, key=depth)
        done[i] = True
        out.append(items[i])
        for j in after[i]:
            indeg[j] -= 1
    return out


def solids(geo, only=None, new=(), skip=()):
    out = []
    for pt in geo["parts"]:
        if pt["id"] in skip:
            continue
        for si, s_ in enumerate(pt["solids"]):
            key = "%s:%d" % (pt["id"], si)
            if only is not None and pt["id"] not in only and key not in only:
                continue
            if pt["id"] in new or key in new:
                col = "#f4b183"
            else:
                col = COLOURS.get(pt["material"], "#e5ebd5" if pt["material"].startswith("TT") else "#f7eedb")
            out.append((s_, col, LAYER.get(pt["id"], 0)))
    return out


def draw_iso(svg, geo, ox, oy, sc, only=None, new=(), skip=()):
    for s_, col, _ in _iso_order(solids(geo, only, new, skip)):
        for f, n in _faces(s_):
            if n[0] * VIEWER[0] + n[1] * VIEWER[1] + n[2] * VIEWER[2] <= 1e-9:
                continue
            light = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in (iso_pt(*p) for p in f)], "part",
                     _shade(col, 0.72 + 0.28 * light))


def iso_fit(geo, bx, by, w, h, skip=()):
    rs = [_iso_rect(bbox(s_)) for pt in geo["parts"] if pt["id"] not in skip for s_ in pt["solids"]]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def nice_scale(extent_mm, room):
    for den in (10, 15, 20, 25, 30, 40, 50, 60, 75, 100):
        if extent_mm / den <= room:
            return den
    return 100


def part_of(geo, pid):
    return next(p for p in geo["parts"] if p["id"] == pid)


def drawing_ga(geo, meta):
    L, W, env = geo["L"], geo["W"], geo["env"]
    svg = Svg(420, 297, "CH-001 General arrangement")
    ext_x = env[3] - env[0]
    ext_y = env[4] - env[1]
    ext_z = env[5]
    den = nice_scale(max(ext_x, ext_y + 300), 175)
    while ext_z / den + ext_y / den > 205:
        den += 5
    sc = 1.0 / den
    sheet_frame(svg, geo, "CH-001", "General arrangement", "1:%d (isometric not to scale)" % den, "1 of 6")
    ox, oy = 30 - env[0] * sc, 40 + ext_z * sc
    svg.text(30, 34, "SIDE VIEW FROM THE LOW SIDE (nest units)", 3, "start", "t b")
    draw_view(svg, geo, "side", ox, oy, sc)
    svg.line(ox + env[0] * sc - 3, oy, ox + env[3] * sc + 3, oy, "thin")
    svg.dim_h(ox, ox + L * sc, oy, 7, L, "length")
    svg.dim_h(ox - geo["nose"] * sc, ox + (L + geo["nose"]) * sc, oy, 13, geo["Ls"], "skid_length")
    svg.dim_v(oy - geo["le"] * sc, oy, ox + env[0] * sc, -4, geo["le"], "low_eave")
    svg.dim_v(oy - env[5] * sc, oy, ox + env[3] * sc, 5, mm(env[5]), "height")
    # front view
    fx0 = ox + env[3] * sc + 25 + (env[4]) * sc
    svg.text(fx0 - env[4] * sc, 34, "FRONT (TOWING END)", 3, "start", "t b")
    draw_view(svg, geo, "front", fx0, oy, sc)
    svg.line(fx0 - env[4] * sc - 3, oy, fx0 - env[1] * sc + 3, oy, "thin")
    svg.dim_h(fx0 - W * sc, fx0, oy, 7, W, "width")
    svg.dim_v(oy - geo["he"] * sc, oy, fx0 - env[4] * sc, -4, geo["he"], "high_eave")
    svg.dim_h(fx0 - (geo["pc"] + 200) * sc, fx0 - (geo["pc"] - 200) * sc, oy - geo["pop_top"] * sc, -3,
              geo["welfare"]["pophole_width"], "pophole_width")
    # plan
    py = oy + 22 + (env[4]) * sc
    svg.text(30, oy + 19, "PLAN, ROOF SHEETS AND BATTENS REMOVED", 3, "start", "t b")
    for pt in geo["parts"]:
        if pt["id"] in ("P32", "P33"):
            continue
        for s_ in pt["solids"]:
            out, _ = project(s_, "plan")
            svg.poly([(ox + u * sc, py - v * sc) for u, v in out], cls_for(pt["material"]))
    svg.dim_v(py - W * sc, py, ox + (env[3]) * sc, 6, W, "plan_width")
    ix = fx0 + 12
    sc_i, ox_i, oy_i = iso_fit(geo, ix, 40, 400 - ix, 110)
    svg.text(ix, 36, "ISOMETRIC", 3, "start", "t b")
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    wf, d = geo["welfare"], geo["duty"]
    ky = max(160, py + 6)
    ky = 160
    kx = max(ix, 232)
    lines = [
        "Flock %d laying hens at %s per m2 of floor (%.2f m2 inside)." % (geo["p"]["flock_hens"], fmt(wf["max_hens_per_m2"]), geo["floor_area"] / 1e6),
        "Perches %d x %s = %.1f m (%s mm per hen needed); nests %d roll-away." % (
            geo["n_p"], fmt(geo["Wi"]), geo["n_p"] * geo["Wi"] / 1000.0, fmt(wf["perch_mm_per_hen"]), geo["n_nests"]),
        "Pop hole %s x %s; eave vents %.2f m2 (%.0f%% of the floor)." % (
            fmt(wf["pophole_width"]), fmt(wf["pophole_height"]), geo["vent_area"] / 1e6, 100 * geo["vent_area"] / geo["floor_area"]),
        "Mass about %s kg empty. Skids for towing; 4 ground anchors." % fmt(round(geo["mass_kg"])),
        "Snow s_k %s kN/m2; wind v_b,0 %s m/s (to confirm, design-basis.md)." % (fmt(d["snow_sk_kN_m2"]), fmt(d["wind_vb0_m_s"])),
        "Frames CH-003. Nests, perches, doors CH-004. Fixings CH-005.",
    ]
    for i, t_ in enumerate(lines):
        svg.text(kx, ky + i * 5, t_, 2.5, "start")
    svg.dims["flock_hens"] = str(geo["p"]["flock_hens"])
    svg.dims["n_nests"] = str(geo["n_nests"])
    svg.dims["n_perches"] = str(geo["n_p"])
    return svg.render(dict(meta, sheet="CH-001"))


def drawing_parts(geo, meta):
    svg = Svg(420, 297, "CH-002 Parts schedule")
    sheet_frame(svg, geo, "CH-002", "Parts schedule", "none (schedule)", "2 of 6")
    cols = [("Part", 0), ("Name", 12), ("Material", 72), ("Qty", 96), ("Length", 106), ("Width", 122), ("Thk", 136), ("Notes", 146)]
    parts = geo["parts"]
    half = (len(parts) + 1) // 2
    names = {"TT45x195": "treated 45x195", "TT95x95": "treated 95x95", "TT45x95": "treated 45x95",
             "T45x95": "C24 45x95", "T45x145": "C24 45x145", "PLY18": "birch ply 18", "SHEET": "steel sheet",
             "STEEL60x8": "steel 60x8"}
    for blk, chunk in enumerate((parts[:half], parts[half:])):
        x0 = 22 + blk * 200
        y = 32
        for title, dx in cols[:7]:
            svg.text(x0 + dx, y, title, 2.6, "start", "t b")
        svg.line(x0, y + 1.5, x0 + 195, y + 1.5, "thin")
        for i, pt in enumerate(chunk):
            yy = y + 6 + i * 8.0
            svg.text(x0, yy, pt["id"], 2.4, "start")
            svg.text(x0 + 12, yy, pt["name"], 2.4, "start")
            svg.text(x0 + 72, yy, names[pt["material"]], 2.4, "start")
            svg.text(x0 + 96, yy, str(pt["qty"]), 2.4, "start")
            ln, wd = fmt(mm(pt["length"])), fmt(mm(pt["width"]))
            svg.text(x0 + 106, yy, ln, 2.4, "start", extra=' data-dim="%s.length" data-value="%s"' % (pt["id"], ln))
            svg.text(x0 + 122, yy, wd, 2.4, "start", extra=' data-dim="%s.width" data-value="%s"' % (pt["id"], wd))
            svg.text(x0 + 136, yy, fmt(pt["thickness"]), 2.4, "start")
            svg.text(x0 + 12, yy + 3.4, pt["notes"][:95], 1.9, "start")
            svg.dims[pt["id"] + ".length"] = ln
            svg.dims[pt["id"] + ".width"] = wd
    svg.text(22, 236, "Lengths of timber parts are on the long edge; cut-list.csv gives the stock to allow for angled ends.", 2.5, "start")
    svg.text(22, 241, "Plywood outlines with holes and notches: design/cad/plywood-parts.dxf. Shapes: CH-003 and CH-004.", 2.5, "start")
    return svg.render(dict(meta, sheet="CH-002"))


def drawing_frames(geo, meta):
    svg = Svg(420, 297, "CH-003 Frames, walls and roof")
    sheet_frame(svg, geo, "CH-003", "Frames, walls and roof", "1:30 (frame), 1:40 (walls)", "3 of 6")
    W, L, zu, zt = geo["W"], geo["L"], geo["zu"], geo["zt"]
    sc = 1 / 30.0
    ov = geo["ov"]
    ox, oy = 25 + (ov + 30) * sc, 40 + (geo["env"][5]) * sc
    svg.text(22, 34, "A  Intermediate frame (section looking to the rear)", 3, "start", "t b")
    i1 = 1
    only = {"P01:0", "P01:1", "P01:2", "P01:3", "P03:0", "P04:0", "P07:1", "P08:0", "P09:0", "P10", "P11", "P12",
            "P32", "P33:0", "P36", "P34:0", "P35:0"}
    draw_view(svg, geo, "end", ox, oy, sc, only=only, clip=lambda s_: bbox(s_)[0] <= geo["xf"][i1] + 200 and bbox(s_)[3] >= geo["xf"][i1])
    svg.line(ox - (ov + 20) * sc, oy, ox + (W + ov + 20) * sc, oy, "thin")
    svg.circle(ox + (geo["ylp0"] - 45) * sc, oy - geo["zb"] * sc, 0.6)
    svg.circle(ox + (geo["yhp1"] + 45) * sc, oy - geo["zb"] * sc, 0.6)
    svg.dim_h(ox, ox + W * sc, oy, 6, W, "frame_width")
    svg.dim_h(ox - ov * sc, ox, oy - zt(-ov) * sc, -4, ov, "rafter_overhang")
    svg.dim_v(oy - geo["le"] * sc, oy, ox + geo["ylp0"] * sc, -8, geo["le"], "low_eave")
    svg.dim_v(oy - geo["he"] * sc, oy, ox + geo["yhp1"] * sc, 8, geo["he"], "high_eave")
    svg.dim_v(oy - geo["zb"] * sc, oy, ox + (W + 60) * sc, 14, geo["zb"], "post_bolt_z")
    svg.text(ox + W / 2 * sc, oy - (geo["le"] + 300) * sc, "roof %.1f deg" % math.degrees(geo["theta"]), 2.5)
    svg.text(ox + W * sc + 2, oy - 40 * sc - 4, "post bottom %s above ground" % fmt(mm(geo["pb"])), 2.2, "start")
    svg.dims["post_bottom"] = fmt(mm(geo["pb"]))
    # long wall elevation (low side) from outside
    sc2 = 1 / 40.0
    lx, ly = 190, 40 + 2400 * sc2
    svg.text(190, 34, "B  Low-side wall from outside: rails, nest units, wall strap (purple)", 3, "start", "t b")
    draw_view(svg, geo, "side", lx - geo["rx0"] * sc2, ly, sc2, only={"P01", "P10", "P11", "P12", "P03", "P05",
                                                                 "P38", "P39", "P40", "P41", "P43", "P44", "P45", "P46", "P47"},
              clip=lambda s_: bbox(s_)[1] < geo["W"] / 2)
    ex = lx - geo["rx0"] * sc2
    z_lo, z_hi = geo["hs"] + 47.5, geo["eave_tops"][0] - 47.5
    xa, xb = geo["pw"] + 60, geo["xf"][1] - 60
    svg.line(ex + xa * sc2, ly - z_lo * sc2, ex + xb * sc2, ly - z_hi * sc2, "strap")
    svg.line(ex + xa * sc2, ly - z_hi * sc2, ex + xb * sc2, ly - z_lo * sc2, "strap")
    svg.dim_h(ex + geo["rx0"] * sc2, ex + geo["rx1"] * sc2, ly, 6, geo["rail_len"], "rail_length")
    svg.dim_v(ly - geo["mid_top"] * sc2, ly, ex + geo["rx1"] * sc2, 5, geo["mid_top"], "mid_rail_top")
    for k, x in enumerate(geo["xf"]):
        svg.text(ex + (x + geo["pw"] / 2) * sc2, ly + 12, str(k), 2.2)
    svg.dim_h(ex + geo["xf"][1] * sc2, ex + geo["xf"][2] * sc2, ly - (geo["eave_tops"][0] + 250) * sc2, -2,
              mm(geo["s"]), "frame_spacing")
    svg.text(ex - 30 * sc2, ly + 12, "frame", 2.2, "end")
    # end walls
    sc3 = 1 / 40.0
    fy = 205
    for k, (title, xsel, flip) in enumerate((("C  Front wall from outside: pop hole, guides", lambda s_: bbox(s_)[3] <= 100, True),
                                              ("D  Rear wall from outside: door", lambda s_: bbox(s_)[0] >= L - 100, False))):
        bx = 22 + k * 105
        svg.text(bx, 160, title, 2.8, "start", "t b")
        base_y = fy + 20
        if flip:
            draw_view(svg, geo, "front", bx + (W + 100) * sc3, base_y, sc3,
                      only={"P02", "P05", "P06", "P13", "P16", "P19", "P20", "P21", "P22", "P29", "P30", "P31", "P07:0", "P10", "P11", "P12", "P01"},
                      clip=xsel)
        else:
            draw_view(svg, geo, "end", bx + 100 * sc3, base_y, sc3,
                      only={"P02", "P05", "P06", "P14", "P15", "P17", "P18", "P23", "P24", "P25", "P26", "P27", "P28",
                            "P10", "P11", "P12", "P01"}, clip=xsel)
    svg.dims["panel_joint"] = fmt(geo["zj"])
    svg.text(22, 236, "End walls: the plywood joint is at %s on the noggins; panels screwed at 150 mm on all edges." % fmt(geo["zj"]), 2.4, "start")
    # roof plan
    rx, ry = 240, 140
    sc4 = 1 / 50.0
    svg.text(rx, ry - 6, "E  Roof framing from above: battens, roof straps (purple)", 2.8, "start", "t b")
    draw_view(svg, geo, "plan", rx - geo["bx0"] * sc4, ry + geo["W"] * sc4 + 300 * sc4, sc4, only={"P07", "P32"})
    oy4 = ry + geo["W"] * sc4 + 300 * sc4
    o4 = rx - geo["bx0"] * sc4
    for xa_, xb_ in ((0, geo["xf"][1] + geo["pw"]), (geo["xf"][-2], L)):
        svg.line(o4 + xa_ * sc4, oy4 - 45 * sc4, o4 + xb_ * sc4, oy4 - (W - 45) * sc4, "strap")
        svg.line(o4 + xa_ * sc4, oy4 - (W - 45) * sc4, o4 + xb_ * sc4, oy4 - 45 * sc4, "strap")
    svg.dim_h(o4 + geo["bx0"] * sc4, o4 + geo["bx1"] * sc4, oy4 + 300 * sc4, 4, mm(geo["bx1"] - geo["bx0"]), "batten_length")
    svg.dims["batten_rows"] = str(len(geo["rows"]))
    svg.text(rx, oy4 + 300 * sc4 + 12, "%d batten rows at %s mm or less along the slope." % (
        len(geo["rows"]), fmt(geo["p"]["batten_spacing_max"])), 2.4, "start")
    return svg.render(dict(meta, sheet="CH-003"))


def drawing_nests(geo, meta):
    svg = Svg(420, 297, "CH-004 Roll-away nest unit, perches and doors")
    sheet_frame(svg, geo, "CH-004", "Roll-away nest unit, perches and doors", "1:10 (nest), 1:40 (perches)", "4 of 6")
    sc = 0.1
    ox, oy = 40 - geo["yl0"] * sc + 15, 40 + 950 * sc
    x0 = geo["ux0"][0]
    svg.text(22, 34, "A  Nest unit section through a nest (wall on the right, outside on the left)", 3, "start", "t b")
    sel = {"P38", "P39", "P40", "P43", "P44", "P45", "P46", "P10", "P11", "P05", "P03", "P01"}

    def clip(s_):
        b = bbox(s_)
        return b[0] <= x0 + 1 and b[3] >= x0 + 0.5 and b[1] < 400
    # draw as seen from +x (end view) mirrored so the wall is on the right
    items = []
    for pt in geo["parts"]:
        if pt["id"] not in sel:
            continue
        for s_ in pt["solids"]:
            if not clip(s_):
                continue
            out, depth = project(s_, "end")
            items.append((depth, pt["id"], out, pt["material"]))
    for _, pid, out, mat in sorted(items, key=lambda i: (-i[0], i[1])):
        svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], cls_for(mat))
    end = part_of(geo, "P41")["solids"][0]
    svg.add('<polygon points="%s" class="hid"/>' % " ".join("%.2f,%.2f" % (ox + u * sc, oy - v * sc) for u, v in end["poly"]))
    svg.text(ox + geo["yl0"] * sc, oy + 5, "dashed outline: nest end P41 (in front of the section)", 2.0, "start")
    nf = geo["p"]["nest_floor"]
    svg.dim_v(oy - nf * sc, oy, ox + geo["yl0"] * sc, -10, nf, "nest_floor")
    svg.dim_h(ox + geo["yfi"] * sc, ox + geo["yb"] * sc, oy - (nf + 470) * sc, -3, geo["welfare"]["nest_depth"], "nest_depth")
    svg.dim_v(oy - (geo["front_bot"]) * sc, oy - (geo["front_bot"] - geo["welfare"]["egg_gap"]) * sc,
              ox + (geo["yfi"] - 18) * sc, -14, geo["welfare"]["egg_gap"], "egg_gap")
    svg.text(ox + (geo["yb"] - 175) * sc, oy - (nf + 150) * sc, "nest pad on a %s deg floor" % fmt(geo["p"]["nest_floor_slope_deg"]), 2.4)
    svg.text(ox + (geo["yl0"] + 40) * sc, oy - (geo["lip_top"] + 60) * sc, "egg channel", 2.4)
    svg.text(ox + (geo["yl0"] + 40) * sc, oy - (geo["lip_top"] + 30) * sc, "cover lifts", 2.2)
    svg.text(ox + 20 * sc, oy - (nf + 150) * sc, "entrance", 2.2, "start")
    svg.dims["nest_slope_deg"] = fmt(geo["p"]["nest_floor_slope_deg"])
    # unit front view from outside (from -y)
    fx0, fy0 = 175, 40 + 950 * sc
    svg.text(fx0, 34, "B  Nest unit from inside the house (entrances)", 3, "start", "t b")
    U = geo["U"]
    up = part_of(geo, "P39")["solids"][0]
    lo = part_of(geo, "P38")["solids"][0]
    for s_ in (lo, up):
        svg.poly([(fx0 + (u - x0) * sc, fy0 - v * sc) for u, v in s_["poly"]], "ply")
    svg.dim_h(fx0, fx0 + U * sc, fy0, 6, U, "nest_unit_width")
    svg.dim_h(fx0 + 18 * sc, fx0 + (18 + geo["welfare"]["nest_width"]) * sc, fy0 - (nf + 470) * sc, -3,
              geo["welfare"]["nest_width"], "nest_width")
    svg.text(fx0, fy0 + 11, "%d units x 2 nests = %d nests, bays %s." % (geo["n_units"], 2 * geo["n_units"],
             ", ".join(str(b) for b in geo["nest_bays"])), 2.4, "start")
    # perches plan
    px0, py0 = 270, 40
    sc2 = 1 / 40.0
    svg.text(px0, 34, "C  Perches and ledgers from above", 3, "start", "t b")
    for pid in ("P36", "P37", "P03", "P05", "P02", "P13"):
        for s_ in part_of(geo, pid)["solids"]:
            b = bbox(s_)
            if b[0] > geo["led_len"] + 100:
                continue
            svg.rect(px0 + b[1] * sc2, py0 + b[0] * sc2, (b[4] - b[1]) * sc2, (b[3] - b[0]) * sc2, cls_for(part_of(geo, pid)["material"]))
    wf = geo["welfare"]
    svg.dim_v(py0 + geo["px"][0] * sc2, py0 + (geo["px"][1]) * sc2, px0 + geo["W"] * sc2, 4,
              wf["perch_clear_spacing"] + 45, "perch_pitch")
    svg.dim_v(py0 + 45 * sc2, py0 + geo["px"][0] * sc2, px0, -4, wf["perch_wall_clearance"], "perch_wall_clearance")
    svg.text(px0, py0 + (geo["led_len"] + 250) * sc2, "%d perches at %s mm centres, top %s mm above the ground." % (
        geo["n_p"], fmt(wf["perch_clear_spacing"] + 45), fmt(geo["p"]["perch_height"])), 2.4, "start")
    svg.dims["perch_height"] = fmt(geo["p"]["perch_height"])
    # pop-hole door
    dx0, dy0 = 30, 250
    sc3 = 0.1 / 1.5
    svg.text(22, 158, "D  Pop-hole door and guides from outside", 3, "start", "t b")
    base = 168 + 1250 * sc3
    for pid in ("P19", "P30", "P31", "P29"):
        for s_ in part_of(geo, pid)["solids"]:
            svg.poly([(dx0 + (u - geo["ylp0"]) * sc3, base - v * sc3) for u, v in s_["poly"]], cls_for("PLY18"))
    del dy0
    svg.text(dx0 + (geo["W"] / 2.0 - geo["ylp0"]) * sc3 + 6, base - 600 * sc3, "Door lifts on a cord to a cleat;", 2.4, "start")
    svg.text(dx0 + (geo["W"] / 2.0 - geo["ylp0"]) * sc3 + 6, base - 600 * sc3 + 4, "the guides take a bought automatic opener.", 2.4, "start")
    svg.dims["pophole_height"] = fmt(wf["pophole_height"])
    # rear door
    rx0 = 175
    svg.text(rx0, 158, "E  Rear door: lay-on, 2 T-hinges, hasp with a snap hook", 3, "start", "t b")
    sc4 = 1 / 40.0
    for pid in ("P23", "P27", "P28", "P14", "P15", "P18"):
        for s_ in part_of(geo, pid)["solids"]:
            out, _ = project(s_, "end")
            svg.poly([(rx0 + (u - 0) * sc4, 168 + 1700 * sc4 - v * sc4) for u, v in out], cls_for(part_of(geo, pid)["material"]))
    svg.dims["door_width"] = fmt(geo["p"]["door_width"])
    return svg.render(dict(meta, sheet="CH-004"))


def drawing_joints(geo, meta, res):
    svg = Svg(420, 297, "CH-005 Joints, fixings and anchoring")
    sheet_frame(svg, geo, "CH-005", "Joints, fixings and anchoring", "1:50 (plan)", "5 of 6")
    y = 32
    svg.text(22, y, "Fixings (all counts for one house; materials/bom.csv)", 3, "start", "t b")
    for i, (item, what, n) in enumerate(geo["joints"]):
        svg.text(22, y + 6 + i * 4.6, "%-8s %4d  %s" % (item, n, what), 2.4, "start")
    yy = y + 6 + len(geo["joints"]) * 4.6 + 3
    for k, item in enumerate(("S5x45", "H5x45", "S5x70", "S6x100", "S6x160", "B10x200", "B12x130", "CS5x40")):
        svg.dims["screw_count." + item] = str(geo["count"][item])
    svg.text(22, yy, "Totals: " + ", ".join("%s %d" % (k, geo["count"][k]) for k in
                                           ("S5x45", "H5x45", "S5x70", "S6x100", "S6x160", "B10x200", "B12x130", "CS5x40", "RS48x35")), 2.4, "start")
    yy += 7
    svg.text(22, yy, "Set-out to EN 1995-1-1 Table 8.2 (screws) and 8.4 (bolts), for the force direction in each member:", 2.6, "start", "t b")
    shown = {}
    for so in geo["setouts"]:
        shown.setdefault((so["joint"], so["member"]), []).append(so)
    for i, ((j, m), lst) in enumerate(sorted(shown.items())):
        txt = "%s, %s: %s" % (j, m, "; ".join("%s %s >= %s" % (x["rule"], fmt(round(x["provided"], 1)), fmt(round(x["required"], 1)))
                                                for x in lst))
        svg.text(22, yy + 5 + i * 3.9, txt, 2.0, "start")
    # anchoring plan
    sc = 1 / 50.0
    L, W = geo["L"], geo["W"]
    ax0, ay0 = 300, 60
    svg.text(245, 34, "Anchoring plan (ground anchors at 45 deg out from each skid end)", 2.8, "start", "t b")
    ox, oy = ax0, ay0 + 40
    for pid in ("P01", "P02", "P05", "P06", "P47"):
        for s_ in part_of(geo, pid)["solids"]:
            b = bbox(s_)
            svg.rect(ox + b[1] * sc, oy + b[0] * sc, (b[4] - b[1]) * sc, (b[3] - b[0]) * sc, cls_for(part_of(geo, pid)["material"]))
    st = res["stability"]
    reach = 900
    for yv, sy in ((-8, -1), (W + 8, 1)):
        for xv, sx in ((-geo["nose"] - 20, -1), (L + geo["nose"] + 20, 1)):
            x1, y1 = xv + sx * reach * 0.707, yv + sy * reach * 0.707
            svg.line(ox + yv * sc, oy + xv * sc, ox + y1 * sc, oy + x1 * sc, "strap")
            svg.circle(ox + y1 * sc, oy + x1 * sc, 1.4)
    svg.text(ax0 - 30, oy + (L + geo["nose"] + 1100) * sc + 4,
             "Each anchor: design tension %.1f kN; proof load %.1f kN when set, acceptance test T5." % (st["anchor_tension_kN"], st["anchor_proof_kN"]), 2.4, "start")
    svg.text(ax0 - 30, oy + (L + geo["nose"] + 1100) * sc + 9,
             "Strap 1 m out and 1 m down from the plate, so it runs at about 45 deg to the ground.", 2.4, "start")
    svg.text(ax0 - 30, oy + (L + geo["nose"] + 1100) * sc + 14,
             "Towing: 2-leg bridle, legs %s mm or longer, from the front plates." % fmt(geo["duty"]["bridle_leg_mm"]), 2.4, "start")
    svg.dims["anchor_tension_kN"] = "%.1f" % st["anchor_tension_kN"]
    return svg.render(dict(meta, sheet="CH-005"))


def drawing_cutting(geo, meta, timber, layout):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "CH-006 Cutting plans")
    sheet_frame(svg, geo, "CH-006", "Cutting plans", "1:50 (timber), 1:30 (sheet)", "6 of 6")
    sc = 1 / 50.0
    y = 32
    for mat in TIMBER:
        if mat not in timber:
            continue
        sl, boards = timber[mat]
        svg.text(22, y, "%s, stock %s mm: %d lengths (kerf %s, %s mm trimmed each end)" % (
            mat, fmt(sl), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 2.6, "start", "t b")
        y += 2
        for i, b in enumerate(boards):
            col = i % 2
            row = i // 2
            bx = 26 + col * 130
            by = y + row * 4.4
            svg.text(bx - 1, by + 2.2, str(i + 1), 2.0, "end")
            svg.rect(bx, by, sl * sc, 2.6, "part")
            x = bx + s["end_trim"] * sc
            for ln, pid in b["pieces"]:
                svg.rect(x, by, ln * sc, 2.6, cls_for(mat))
                svg.text(x + ln * sc / 2, by + 2.0, pid, 1.6)
                x += (ln + s["kerf"]) * sc
        y += ((len(boards) + 1) // 2) * 4.4 + 5
    sc2 = 1 / 40.0
    sx, sy = s["sheet"]
    per_row = 6
    y2 = max(y + 4, 150)
    svg.text(22, y2 - 4, "Plywood 18 mm, %d sheets of %s x %s:" % (len(layout), sx, sy), 2.6, "start", "t b")
    for si, sheet in enumerate(layout):
        x0 = 22 + (si % per_row) * (sx * sc2 + 5)
        yy = y2 + (si // per_row) * (sy * sc2 + 6)
        if yy + sy * sc2 > 240 and si % per_row == 0:
            pass
        svg.rect(x0, yy, sx * sc2, sy * sc2, "part")
        svg.text(x0 + 1, yy - 0.8, str(si + 1), 2.0, "start")
        for pid, px, py, w, hh in sheet:
            svg.rect(x0 + px * sc2, yy + py * sc2, w * sc2, hh * sc2, "ply")
            svg.text(x0 + (px + w / 2) * sc2, yy + (py + hh / 2) * sc2 + 0.7, pid, 1.8)
    return svg.render(dict(meta, sheet="CH-006"))


STEPS = [
    ("Skids: laminate, plates on", {"P01", "P47"}, {"P01", "P47"}),
    ("Frames: posts, rafter, gussets", {"P01", "P47", "P03:0", "P04:0", "P07:1", "P08:0", "P09:0"},
     {"P03:0", "P04:0", "P07:1", "P08:0", "P09:0"}),
    ("Posts bolted to the skids; end sills", {"P01", "P47", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09"},
     {"P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09"}),
    ("Rails, wall straps, perch ledgers", {"P01", "P47", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "P36"},
     {"P10", "P11", "P12", "P36"}),
    ("End-wall framing and plywood", {"P01", "P47", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "P36",
                                      "P13", "P14", "P15", "P16", "P17", "P18", "P19", "P20", "P21", "P22", "P23", "P24", "P25", "P26",
                                      "P27", "P28", "P29", "P30", "P31"},
     {"P13", "P14", "P15", "P16", "P17", "P18", "P19", "P20", "P21", "P22", "P23", "P24", "P25", "P26", "P27", "P28", "P29", "P30", "P31"}),
    ("Battens, roof straps, roof sheets", None, {"P32", "P33"}),
    ("Wall sheets and nest units", None, {"P34", "P35", "P38", "P39", "P40", "P41", "P42", "P43", "P44", "P45", "P46"}),
    ("Perches, mesh, apron, anchors", None, {"P37"}),
]


def step_only(i):
    title, only, new = STEPS[i]
    if only is not None:
        return only
    acc = set(STEPS[4][1])
    for k in range(5, i + 1):
        acc |= STEPS[k][2]
    return acc


def step_figure(geo, meta, i):
    title, _, new = STEPS[i]
    only = step_only(i)
    svg = Svg(160, 120, "Step %d: %s" % (i + 1, title))
    svg.text(5, 8, "Step %d: %s" % (i + 1, title), 4, "start", "t b")
    svg.text(5, 115, "New parts shaded orange. %s revision %s, DRAFT." % (geo["raw"]["id"], geo["raw"]["revision"]), 3, "start")
    sc, ox, oy = iso_fit(geo, 10, 14, 140, 92)
    draw_iso(svg, geo, ox, oy, sc, only=only, new=new)
    return svg.render(dict(meta, figure="step-%d" % (i + 1)))


# ---------------------------------------------------------------------- CAD

def triangulate(face, n):
    """Ear clipping of a planar polygon (counter-clockwise about n)."""
    k = max(range(3), key=lambda i: abs(n[i]))
    a, b = [(1, 2), (2, 0), (0, 1)][k]
    sgn = 1 if n[k] > 0 else -1
    pts = [(p[a], p[b]) for p in face]
    idx = list(range(len(face)))
    tris = []

    def cross(o, p, q):
        return ((p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])) * sgn

    def inside(p, a_, b_, c_):
        return cross(a_, b_, p) >= -1e-9 and cross(b_, c_, p) >= -1e-9 and cross(c_, a_, p) >= -1e-9
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for i in range(len(idx)):
            i0, i1, i2 = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cross(pts[i0], pts[i1], pts[i2]) <= 1e-9:
                continue
            if any(inside(pts[j], pts[i0], pts[i1], pts[i2]) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((face[i0], face[i1], face[i2]))
            idx.pop(i)
            break
        else:
            break
    if len(idx) == 3:
        tris.append(tuple(face[j] for j in idx))
    return tris


def stl(geo):
    out = ["solid ac_bp_ch"]
    for pt in geo["parts"]:
        for s_ in pt["solids"]:
            for f, n in _faces(s_):
                for tri in triangulate(f, n):
                    out.append("facet normal %.4f %.4f %.4f" % n)
                    out.append("outer loop")
                    for v in tri:
                        out.append("vertex %.1f %.1f %.1f" % v)
                    out.append("endloop")
                    out.append("endfacet")
    out.append("endsolid ac_bp_ch")
    return "\n".join(out) + "\n"


def scad(geo):
    p = geo["p"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0",
             "// %s revision %s: %s. Generated by tools/build.py from design/parameters.json." % (
                 geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"]),
             "// A variant becomes part of the pack only through design/parameters.json and a rebuild.",
             "hens = %s; W = %s; L = %s; le = %s; he = %s;   // flock, width, length, eave heights" % (
                 fmt(p["flock_hens"]), fmt(geo["W"]), fmt(geo["L"]), fmt(geo["le"]), fmt(geo["he"])),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }",
             "module py(a0, a1, pts) { translate([0, a1, 0]) rotate([90, 0, 0]) linear_extrude(a1 - a0) polygon(pts); }"]
    colours = {"PLY18": "BurlyWood", "SHEET": "LightSteelBlue", "STEEL60x8": "Gray"}
    for pt in geo["parts"]:
        lines.append("// %s %s" % (pt["id"], pt["name"]))
        col = colours.get(pt["material"], "DarkKhaki" if pt["material"].startswith("TT") else "Wheat")
        for s_ in pt["solids"]:
            pts = ", ".join("[%.1f, %.1f]" % q for q in s_["poly"])
            lines.append('color("%s") p%s(%.1f, %.1f, [%s]);' % (col, s_["axis"], s_["a0"], s_["a1"], pts))
    return "\n".join(lines) + "\n"


def dxf(geo):
    """DXF R12: every plywood part's outline, flat, with the gusset screw holes."""
    out = ["0", "SECTION", "2", "ENTITIES"]

    def line(a, b, layer):
        out.extend(["0", "LINE", "8", layer, "10", "%.1f" % a[0], "20", "%.1f" % a[1], "30", "0.0",
                    "11", "%.1f" % b[0], "21", "%.1f" % b[1], "31", "0.0"])

    def circle(c_, r, layer):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.1f" % c_[0], "20", "%.1f" % c_[1], "30", "0.0", "40", "%.1f" % r])

    def text(c_, s, layer):
        out.extend(["0", "TEXT", "8", layer, "10", "%.1f" % c_[0], "20", "%.1f" % c_[1], "30", "0.0", "40", "20.0", "1", s])
    x = 0.0
    yrow = 0.0
    row_h = 0.0
    for pt in geo["parts"]:
        if pt["material"] != "PLY18":
            continue
        s_ = pt["solids"][0]
        poly = s_["poly"]
        u0 = min(q[0] for q in poly)
        v0 = min(q[1] for q in poly)
        w = max(q[0] for q in poly) - u0
        hh = max(q[1] for q in poly) - v0
        if x + w > 6000:
            x, yrow, row_h = 0.0, yrow + row_h + 150, 0.0
        flat = [(x + q[0] - u0, yrow + q[1] - v0) for q in poly]
        layer = "%s_OUTLINE" % pt["id"]
        for i in range(len(flat)):
            line(flat[i], flat[(i + 1) % len(flat)], layer)
        if pt["id"] in ("P08", "P09"):
            zu = geo["zu"]
            ys = geo["gp_y"] if pt["id"] == "P08" else tuple(geo["W"] - y for y in geo["gp_y"])
            for yy in ys:
                for dz in geo["gp_dz"]:
                    circle((x + yy - u0, yrow + zu(yy) - dz - v0), 2.5, "%s_HOLES" % pt["id"])
        text((x, yrow + hh + 30), "%s %s x%d" % (pt["id"], pt["name"].upper(), pt["qty"]), "TEXT")
        x += w + 100
        row_h = max(row_h, hh + 60)
    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"


# --------------------------------------------------------------- documents

def page_url(geo):
    return SITE + "pack-%s.html" % geo["raw"]["id"].lower()


def step_model(geo):
    sol = [("%s %s" % (pt["id"], pt["name"]), [f for f, _ in _faces(s_)]) for pt in geo["parts"] for s_ in pt["solids"]]
    return packdocs.step(sol, "%s-%s" % (geo["raw"]["id"], geo["raw"]["revision"]), REVISION_DATE)


def nameplate(geo, res):
    raw, d = geo["raw"], geo["duty"]
    qr, side = packdocs.qr_svg_group(page_url(geo), 72, 8, 0.55)
    lines = [
        (7, 11, 5.2, "bold", "%s revision %s" % (raw["id"], raw["revision"])),
        (7, 18, 3.4, "normal", "Mobile chicken house"),
        (7, 26, 3.2, "bold", "Rated: %d laying hens" % geo["p"]["flock_hens"]),
        (7, 31, 2.9, "normal", "Snow s_k %s kN/m2. Anchor 4 corners," % fmt(d["snow_sk_kN_m2"])),
        (7, 35.5, 2.9, "normal", "each %.1f kN, whenever parked." % res["stability"]["anchor_tension_kN"]),
        (7, 41, 2.9, "bold", "Tow empty of people. Walking pace."),
        (7, 47, 3.0, "normal", "Maker ____________  Built ________"),
        (7, 53, 2.6, "normal", "Licence CERN-OHL-S-2.0. Applied Commons."),
    ]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="60mm" viewBox="0 0 100 60">',
           '<rect x="0.5" y="0.5" width="99" height="59" rx="3" fill="#fff" stroke="#000" stroke-width="0.6"/>']
    for x, y, size, weight, text in lines:
        out.append('<text x="%s" y="%s" font-family="Arial, Helvetica, sans-serif" font-size="%s" '
                   'font-weight="%s">%s</text>' % (x, y, size, weight, html.escape(text)))
    out.append(qr)
    out.append('<text x="%s" y="%s" font-family="Arial, Helvetica, sans-serif" font-size="1.9" '
               'text-anchor="middle">pack page</text>' % (72 + side / 2, 8 + side + 2.5))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def okh(geo):
    raw = geo["raw"]
    return packdocs.okh_yml({
        "okhv": "1.0",
        "title": raw["title"],
        "description": "A floorless mobile house for %d laying hens on timber skids, with roll-away nests reached from "
                       "outside, perches, a pop hole and a predator apron; moved to fresh grass by a small tractor or ATV "
                       "and anchored when parked." % geo["p"]["flock_hens"],
        "version": raw["revision"],
        "development-stage": "development (draft, not build-ready)",
        "made": False,
        "made-independently": False,
        "date-created": REVISION_DATE,
        "manifest-language": "en",
        "documentation-language": "en",
        "licensor": "Applied Commons",
        "license": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later"},
        "documentation-home": page_url(geo),
        "function": "Houses a small laying flock at night and for laying, on pasture, and is moved regularly so manure "
                    "and parasites do not build up.",
        "keywords": ["poultry", "laying hens", "mobile coop", "chicken tractor", "roll-away nest", "pasture"],
        "bom": "materials/bom.csv",
        "tool-list": "materials/tools.csv",
        "manufacturing-instructions": "construction/instructions.md",
        "user-manual": "operation/operating-guide.md",
        "design-files": ["design/cad/chicken-house.step", "design/cad/chicken-house.scad", "design/cad/chicken-house.stl",
                         "design/cad/plywood-parts.dxf"],
        "standards-used": ["EN 1995-1-1 (Eurocode 5)", "EN 1991-1-3", "EN 1991-1-4", "EN 338",
                           "Regulation (EU) 2020/464 Annex I Part IV", "AC ac-build-pack-docs"],
    })


def render_template(pack, name, ctx):
    with open(os.path.join(pack, "tools", "templates", name), encoding="utf-8") as f:
        src = f.read()

    def rep(m):
        k = m.group(1)
        if k not in ctx:
            raise SystemExit("template %s uses unknown field {{%s}}" % (name, k))
        return str(ctx[k])
    return re.sub(r"\{\{([a-zA-Z0-9_.]+)\}\}", rep, src)


def md_table(rows, fields, headers=None):
    headers = headers or fields
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in fields) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(f, "")).replace("|", "/") for f in fields) + " |")
    return "\n".join(out)


def results_md(geo, res):
    st = res["stability"]
    lines = ["# Calculation results: %s revision %s" % (geo["raw"]["id"], geo["raw"]["revision"]), "",
             "Generated by tools/build.py with engineering/calculations/calc.py. Digital checks only:",
             "they predict, they do not prove. Physical tests are in commissioning/acceptance-tests.md.", "",
             "Self-weight %s kg (centre of mass %s mm from the low-side skid face). Snow on the roof %.2f kN/m2; peak wind pressure %.3f kN/m2 at %s m." % (
                 fmt(round(geo["mass_kg"])), fmt(mm(geo["cog"][1])), res["loads"]["snow_roof_kN_m2"], res["loads"]["qp_kN_m2"],
                 "%.1f" % (res["loads"]["z_ref_mm"] / 1000.0)), "",
             "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |",
             "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (
            c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"],
            "pass" if c["pass"] else "**FAIL**", c["notes"]))
    lines += ["", "## Wind pressure coefficients", "",
              "EN 1991-1-4 c_pe,10 at a roof pitch of %.1f degrees (Tables 7.3a and 7.3b, linear between 5 and 15 degrees), "
              "walls by h/d (Table 7.1). Net forces on the building (windward plus leeward wall) are multiplied by 0.85 for lack of correlation (7.2.2(3)); checks on one wall are not." % res["loads"]["pitch_deg"], "",
              "| Surface | Zones | c_pe | Source |", "|---|---|---|---|"]
    for row in res["loads"]["cpe"]:
        lines.append("| %s | %s | %s | %s |" % (row["surface"], row["zones"], ", ".join("%+.2f" % v for v in row["values"]), row["source"]))
    lines += ["", "## Welfare and layout rules", "", "| Rule | Source | Required | Provided | Result |", "|---|---|---|---|---|"]
    for r in res["rules"]:
        lines.append("| %s | %s | %s | %s | %s |" % (r["rule"], r["source"], r["required"], r["provided"],
                                                   "pass" if r["pass"] else "**FAIL**"))
    lines += ["", "## Fastener set-out (EN 1995-1-1 Table 8.2 for screws, Table 8.4 for bolts)", "",
              "Distances in mm; d is the fastener diameter; alpha is the angle between the force and the grain.", "",
              "| Joint | Fastener | Member and force | alpha | Rule | Required | Provided | Result |",
              "|---|---|---|---:|---|---:|---:|---|"]
    for s_ in geo["setouts"]:
        lines.append("| %s | %s | %s | %.0f | %s | %.1f | %.1f | %s |" % (
            s_["joint"], s_["fastener"], s_["member"], s_["alpha"], s_["rule"], s_["required"], s_["provided"],
            "pass" if s_["ok"] else "**FAIL**"))
    lines += ["", "Force routing chosen to meet the set-out: along the house, wind and bracing forces travel only in members "
              "whose grain runs along the house (rails, skids, battens) or across a 95 mm face (posts); no screw in a 45 mm "
              "face is loaded across that face.", "",
              "## Stability and anchoring", "",
              "Unanchored, the empty house would lift, slide or overturn in a gust of about %.0f m/s (%.0f km/h) at roof height (%s). "
              "With the four anchors, the largest anchor tension is %.1f kN (design value, case %s)." % (
                  st["unanchored_gust_m_s"], 3.6 * st["unanchored_gust_m_s"], st["unanchored_mode"],
                  st["anchor_tension_kN"], st["governing_case"]), ""]
    for case in st["cases"]:
        lines.append("- %s: uplift %.1f kN, horizontal %.1f kN (characteristic); anchor tension %.1f kN (design)." % (
            case["name"], case["V_kN"], case["H_kN"], case["T_kN"]))
    lines += ["", "## Towing", "",
              "Pull to start on wet grass: about %.1f kN (characteristic, %.0f kg house and %d hens, friction %s). "
              "A compact tractor or a large ATV in four-wheel drive. Design tow force per plate %.1f kN." % (
                  res["predictions"]["tow_force_kN"], geo["mass_kg"], geo["p"]["flock_hens"], fmt(geo["duty"]["tow_friction"]),
                  res["predictions"]["tow_force_per_plate_design_kN"]),
              "", "## Predictions to check in commissioning", "",
              "- Perch, 40 kg at mid-span: %.1f mm" % res["predictions"]["perch_40kg_deflection_mm"],
              "- Rafter under full snow: %.1f mm (final, with creep)" % res["predictions"]["rafter_snow_deflection_mm"],
              "", "## Fastener capacities", ""]
    for name, s_ in sorted(res["screws"].items()):
        txt = "%s: F_v,Rd %.0f N" % (name, s_["FvRd"])
        if "FaxRd" in s_:
            txt += "; withdrawal %.0f mm, F_ax,Rd %.0f N" % (s_["lef"], s_["FaxRd"])
        lines.append("- " + txt)
    lines += ["", "## Assumptions", ""]
    lines += ["- " + a for a in res["assumptions"]]
    lines += ["", "## Result", "",
              ("All strength, stiffness and stability checks pass." if res["all_pass"] else
               "**A check fails: the design must change before release.**"), ""]
    return "\n".join(lines)


def md_to_html(md):
    out, para, lst, table = [], [], None, []

    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)
        return s

    def flush():
        nonlocal para, lst, table
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para = []
        if lst:
            tag, items = lst
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(i) for i in items), tag))
            lst = None
        if table:
            rows = [r for r in table if not re.match(r"^\|[\s:|-]+\|$", r)]
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in cells[1:])
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (
                "".join("<th>%s</th>" % inline(c) for c in cells[0]), body))
            table = []
    for line in md.splitlines():
        if line.startswith("|"):
            if not table:
                flush()
            table.append(line)
            continue
        elif table:
            flush()
        m = re.match(r"^(#{1,4}) (.*)", line)
        if m:
            flush()
            n = len(m.group(1)) + 1
            out.append("<h%d>%s</h%d>" % (n, inline(m.group(2)), n))
            continue
        m = re.match(r"^\s*(- |\d+\. )(.*)", line)
        if m:
            tag = "ol" if m.group(1)[0].isdigit() else "ul"
            if para:
                flush()
            if lst and lst[0] != tag:
                flush()
            if not lst:
                lst = (tag, [])
            lst[1].append(m.group(2))
            continue
        if lst and line.startswith("   ") and line.strip():
            lst[1][-1] += " " + line.strip()
            continue
        if not line.strip():
            flush()
            continue
        if lst:
            flush()
        para.append(line.strip())
    flush()
    return "\n".join(out)


def csv_html(text):
    rows = list(csv.reader(io.StringIO(text)))
    head = "".join("<th>%s</th>" % html.escape(c) for c in rows[0])
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % html.escape(c) for c in r) for r in rows[1:])
    return "<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (head, body)


def strip_xml(svg):
    return re.sub(r"^<\?xml[^>]*>\s*", "", svg)


def pack_html(geo, files, summary):
    raw = geo["raw"]
    sec = []

    def doc(title, path, anchor):
        sec.append('<section id="%s"><h1>%s</h1>%s</section>' % (anchor, html.escape(title), md_to_html(files[path])))
    sec.append('<section id="drawings"><h1>Drawings</h1>%s</section>' % "".join(
        '<figure>%s<figcaption>%s</figcaption></figure>' % (strip_xml(files[p]), html.escape(p))
        for p in DERIVED if p.startswith("design/drawings/")))
    doc("Design basis", "design-basis.md", "basis")
    sec.append('<section id="materials"><h1>Materials</h1><h2>Bill of materials</h2>%s<p>%s</p>'
               '<h2>Cut list</h2>%s<h2>Stock plan</h2>%s<h2>Tools (reusable, not in the BOM)</h2>%s%s</section>' % (
                   csv_html(files["materials/bom.csv"]), html.escape(summary_line(summary)),
                   csv_html(files["materials/cut-list.csv"]), csv_html(files["materials/stock-plan.csv"]),
                   csv_html(files["materials/tools.csv"]), md_to_html(files["materials/procurement.md"])))
    steps = md_to_html(files["construction/instructions.md"])
    for i in range(N_STEPS):
        steps = steps.replace("[figure step-%d]" % (i + 1), '<figure>%s</figure>' % strip_xml(
            files["construction/figures/step-%d.svg" % (i + 1)]))
    sec.append('<section id="assembly"><h1>Assembly</h1>%s</section>' % steps)
    doc("Calculations", "engineering/calculations/results.md", "calc")
    doc("Risk assessment", "engineering/risk-assessment.md", "risk")
    doc("Review", "engineering/review.md", "review")
    doc("Commissioning", "commissioning/acceptance-tests.md", "commissioning")
    doc("Operating guide", "operation/operating-guide.md", "operation")
    doc("Maintenance", "operation/maintenance.md", "maintenance")
    doc("Economics", "economics/productive-economics.md", "economics")
    doc("Evidence", "evidence/README.md", "evidence")
    doc("Sources", "sources/sources.md", "sources")
    doc("Design selection", "sources/selection.md", "selection")
    doc("Attribution", "ATTRIBUTION.md", "attribution")
    doc("Change log", "CHANGELOG.md", "changelog")
    nav = " | ".join('<a href="#%s">%s</a>' % (a, t) for a, t in (
        ("summary", "Summary"), ("drawings", "Drawings"), ("basis", "Design basis"), ("materials", "Materials"),
        ("assembly", "Assembly"), ("calc", "Calculations"), ("risk", "Risk"), ("review", "Review"),
        ("commissioning", "Commissioning"), ("operation", "Operation"), ("maintenance", "Maintenance"),
        ("economics", "Economics"), ("sources", "Sources")))
    css = ("body{font-family:DejaVu Sans,Arial,sans-serif;max-width:1100px;margin:auto;padding:1em;color:#111;line-height:1.45}"
           ".banner{background:#c00000;color:#fff;padding:.7em 1em;font-weight:bold}"
           "table{border-collapse:collapse;margin:.6em 0;font-size:.85em}td,th{border:1px solid #999;padding:.25em .4em;vertical-align:top}"
           "th{background:#eee}figure{margin:1em 0}figure svg{width:100%;height:auto;border:1px solid #ccc}"
           "code{background:#f2f2f2;padding:0 .2em}section{border-top:2px solid #333;margin-top:2em}"
           "@media print{.banner{color:#c00000;background:none;border:2px solid #c00000}section{page-break-before:always}}")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<title>%s revision %s: %s</title><style>%s</style></head><body>\n"
            "<div class=\"banner\" role=\"alert\">DRAFT, NOT BUILD-READY: independent review and physical tests are outstanding. "
            "See the review and release status below.</div>\n<nav>%s</nav>\n"
            "<section id=\"summary\">%s</section>\n%s\n"
            "<p>Offline copy: this file needs no network. Editable sources are in the pack folder; file hashes are in manifest.json.</p>"
            "</body></html>\n") % (raw["id"], raw["revision"], html.escape(raw["title"]), css, nav,
                                    md_to_html(files["README.md"]), "\n".join(sec))


def summary_line(s):
    if s["complete"]:
        return "Total %s EUR (%s, prices checked %s)." % (money(s["known_total_eur"]), s["region"], s["price_date"])
    return ("Total unknown: %s EUR for the priced lines, plus %d line(s) without a price (%s). %s, prices checked %s." % (
        money(s["known_total_eur"]), len(s["unknown_items"]), ", ".join(s["unknown_items"]), s["region"], s["price_date"]))


# ------------------------------------------------------------------- build

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_calc(pack):
    spec = importlib.util.spec_from_file_location("ac_ch_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def context(geo, res, cuts, bom_rows, bsum, timber, layout):
    p, raw, d, wf, fx = geo["p"], geo["raw"], geo["duty"], geo["welfare"], geo["fixing"]
    st = res["stability"]
    part = {r["part"]: r for r in cuts}
    lead = res["loads"]
    ctx = {
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "flock": p["flock_hens"], "width": fmt(geo["W"]), "length": fmt(geo["L"]), "skid_length": fmt(geo["Ls"]),
        "low_eave": fmt(geo["le"]), "high_eave": fmt(geo["he"]), "height": fmt(mm(geo["env"][5])),
        "env_l": fmt(mm(geo["env"][3] - geo["env"][0])), "env_w": fmt(mm(geo["env"][4] - geo["env"][1])),
        "pitch": "%.1f" % math.degrees(geo["theta"]), "n_frames": geo["n_f"], "frame_spacing": fmt(mm(geo["s"])),
        "floor_area": "%.2f" % (geo["floor_area"] / 1e6), "Wi": fmt(geo["Wi"]), "Li": fmt(geo["Li"]),
        "density": fmt(wf["max_hens_per_m2"]), "actual_density": "%.2f" % (p["flock_hens"] / (geo["floor_area"] / 1e6)),
        "n_perches": geo["n_p"], "perch_total": "%.1f" % (geo["n_p"] * geo["Wi"] / 1000.0),
        "perch_need": "%.1f" % (p["flock_hens"] * wf["perch_mm_per_hen"] / 1000.0),
        "perch_height": fmt(p["perch_height"]), "perch_mm": fmt(wf["perch_mm_per_hen"]),
        "n_nests": geo["n_nests"], "n_units": geo["n_units"], "hens_per_nest": wf["hens_per_nest"],
        "nest_w": fmt(wf["nest_width"]), "nest_d": fmt(wf["nest_depth"]), "nest_floor": fmt(p["nest_floor"]),
        "nest_slope": fmt(p["nest_floor_slope_deg"]), "egg_gap": fmt(wf["egg_gap"]),
        "pop_w": fmt(wf["pophole_width"]), "pop_h": fmt(wf["pophole_height"]), "pop_sill": fmt(geo["sill_top"]),
        "vent_area": "%.2f" % (geo["vent_area"] / 1e6), "vent_pct": "%.0f" % (100 * geo["vent_area"] / geo["floor_area"]),
        "outdoor_m2": fmt(wf["outdoor_m2_per_hen"] * p["flock_hens"]), "outdoor_per_hen": fmt(wf["outdoor_m2_per_hen"]),
        "mass_kg": fmt(round(geo["mass_kg"])), "sk": fmt(d["snow_sk_kN_m2"]), "s_roof": "%.2f" % lead["snow_roof_kN_m2"],
        "vb0": fmt(d["wind_vb0_m_s"]), "qp": "%.2f" % lead["qp_kN_m2"],
        "snow_depth_cm": "%.0f" % (lead["snow_roof_kN_m2"] / 3.0 * 100),
        "anchor_kN": "%.1f" % st["anchor_tension_kN"], "anchor_cap": fmt(d["anchor_design_capacity_kN"]),
        "anchor_proof_kN": "%.1f" % st["anchor_proof_kN"], "proof_factor": "%g" % d["anchor_proof_factor"],
        "lid_lean": fmt(d["lid_lean_N"]),
        "strap_lc": fmt(d["strap_lashing_capacity_kN"]),
        "unanchored_gust": "%.0f" % st["unanchored_gust_m_s"], "unanchored_kmh": "%.0f" % (3.6 * st["unanchored_gust_m_s"]),
        "tow_kN": "%.1f" % res["predictions"]["tow_force_kN"], "bridle": fmt(d["bridle_leg_mm"]),
        "pred_perch": "%.1f" % res["predictions"]["perch_40kg_deflection_mm"],
        "lim_perch": "%.1f" % (1.5 * res["predictions"]["perch_40kg_deflection_mm"] + 1.0),
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"]),
        "max_util_id": max(res["checks"], key=lambda c: c["utilisation"])["id"],
        "calc_result": "all strength, stiffness and stability checks pass" if res["all_pass"] else "A CHECK FAILS",
        "cost_line": summary_line(bsum), "known_total": money(bsum["known_total_eur"]),
        "unknown_items": ", ".join(bsum["unknown_items"]) or "none", "price_date": bsum["price_date"],
        "cut_table": md_table(cuts, CUT_FIELDS),
        "n_sheets": len(layout), "pb": fmt(mm(geo["pb"])), "bolt_z": fmt(fx["post_bolt_z"]),
        "zj": fmt(geo["zj"]), "door_w": fmt(p["door_width"]), "rail_ext": fmt(fx["rail_end_extension"]),
        "nose": fmt(geo["nose"]), "ov": fmt(geo["ov"]), "mid_top": fmt(geo["mid_top"]),
        "led_top": fmt(geo["led_z0"] + 95), "n_rows": len(geo["rows"]), "batten_max": fmt(p["batten_spacing_max"]),
        "pilot5": fmt(fx["pilot_hole_5mm_screw"]), "pilot6": fmt(fx["pilot_hole_6mm_screw"]),
        "strap_screws": fx["strap_screws_per_end"], "bottom_rail_spacing": fmt(fx["bottom_rail_screw_spacing"]),
        "calc_library": res["library"], "n_s5x45": geo["count"]["S5x45"], "n_h5x45": geo["count"]["H5x45"], "n_s5x70": geo["count"]["S5x70"], "n_s6x100": geo["count"]["S6x100"],
        "n_s6x160": geo["count"]["S6x160"], "n_b10": geo["count"]["B10x200"], "n_b12": geo["count"]["B12x130"],
        "n_cs": geo["count"]["CS5x40"], "n_rs": geo["n_rs"], "sheet_len": fmt(mm(geo["sh_len"])),
        "apron_m": "%.1f" % (geo["apron_len"] / 1000.0), "gp_top": fmt(geo["gp_dz"][0]),
        "nest_unit_kg": fmt(round(geo["nest_unit_mass"])),
    }
    for pid, r in part.items():
        ctx[pid + ".length"] = r["length_mm"]
        ctx[pid + ".width"] = r["width_mm"]
        ctx[pid + ".qty"] = r["qty"]
    for mat in TIMBER:
        if mat in timber:
            ctx["stock_" + mat] = "%d x %s mm" % (len(timber[mat][1]), fmt(timber[mat][0]))
    return ctx


TESTS = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"]


def test_record(ctx):
    rows = [{"test": t_, "date": "", "tester": "", "revision": ctx["revision"], "as_built_changes": "",
             "measured": "", "predicted_or_limit": "", "result": "", "notes": ""} for t_ in TESTS]
    pred = {"T1": "base diagonals within 10 mm; layout rules as built",
            "T2": "no gap over 12 mm; apron down and pegged",
            "T3": "<= %s mm" % ctx["lim_perch"],
            "T4": "eggs roll to the channel; 10 of 10 unbroken",
            "T5": "each anchor holds %s kN for 1 min, creep under 10 mm" % ctx["anchor_proof_kN"],
            "T6": "peak pull about %s kN; no damage; diagonals within 10 mm" % ctx["tow_kN"],
            "T7": "no water in nests or on perches",
            "T8": "doors, lids, covers close and latch"}
    for r in rows:
        r["predicted_or_limit"] = pred.get(r["test"], "")
    return write_csv(None, rows, ["test", "date", "tester", "revision", "as_built_changes", "measured",
                                  "predicted_or_limit", "result", "notes"])


def vendored(pack):
    base = os.path.join(pack, *LIBRARY_DIR.split("/"))
    return sorted("%s/%s" % (LIBRARY_DIR, f) for f in os.listdir(base) if f.endswith(".py"))


def make_manifest(pack, geo, res, bsum):
    raw = geo["raw"]
    vend = vendored(pack)
    files = []
    for rel in sorted(AUTHORED + DERIVED + vend):
        with open(os.path.join(pack, rel), "rb") as f:
            data = f.read()
        role = "vendored" if rel in vend else ("derived" if rel in DERIVED else "source")
        files.append({"path": rel, "sha256": sha256(data), "bytes": len(data), "role": role, "licence": licence_for(rel)})
    env = geo["env"]
    st = res["stability"]
    return {
        "schema": "ac-pack-manifest/0.2",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": dict(sorted(dict(geo["p"], quantity=raw["quantity"], length=mm(env[3] - env[0]),
                                    width=mm(env[4] - env[1]), height=mm(env[5]),
                                    house_length=geo["L"]).items())),
        "parameters_sha256_12": geo["param_hash"],
        "library_items": ["X201", "X203"],
        "graph": {"need": "food-eggs", "capabilities": ["CAP14"],
                  "implementation": "proposed: a mobile house for a laying flock on pasture"},
        "selected_source": {"route": "invent", "basis": "open-design screen G-01 (research/G-01-adopt-screen.md)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "status": {
            "release": "draft",
            "build_ready": False,
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": [
                "no independent review recorded (engineering/review.md); the house is anchored against wind and houses animals, so an AI review alone does not release it",
                "no physical test evidence (evidence/README.md)",
                "snow and wind values to be confirmed against the Estonian national annexes (design-basis.md)",
                "end-wall racking model (perforated shear wall, AWC SDPWS) to be accepted or replaced by a reviewer",
                PDF_BLOCKER,
            ] + (["prices unknown for: %s" % ", ".join(bsum["unknown_items"])] if bsum["unknown_items"] else []),
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [q for q in DERIVED if q.startswith("design/drawings/CH-")],
            "assembly_views": [q for q in DERIVED if q.startswith("construction/figures/")],
            "cad": ["design/cad/chicken-house.scad", "design/cad/chicken-house.stl", "design/cad/plywood-parts.dxf",
                    "design/cad/chicken-house.step"],
            "schematics": {"applicable": False, "rationale": "no electrical, hydraulic or pneumatic parts"},
            "bom": "materials/bom.csv", "cut_list": "materials/cut-list.csv", "stock_plan": "materials/stock-plan.csv",
            "procurement": "materials/procurement.md", "tooling": "materials/tools.csv",
            "costs": ["materials/bom.csv", "materials/prices.csv"],
            "instructions": "construction/instructions.md",
            "competencies": "construction/instructions.md",
            "quality_control": "construction/instructions.md",
            "calculations": ["engineering/calculations/calc.py", "engineering/calculations/results.md", LIBRARY_DIR],
            "risk_assessment": "engineering/risk-assessment.md", "review": "engineering/review.md",
            "commissioning": ["commissioning/acceptance-tests.md", "commissioning/test-record.csv"],
            "validation": ["commissioning/test-record.csv", "evidence/README.md"],
            "operation": "operation/operating-guide.md",
            "maintenance": "operation/maintenance.md",
            "economics": "economics/productive-economics.md",
            "nameplate": "design/drawings/nameplate.svg",
            "okh": "okh.yml",
            "changelog": "CHANGELOG.md", "licence": "LICENSE.md",
            "offline": "pack.html",
            "printable_pdf": {"missing": PDF_BLOCKER},
        },
        "calculations": {"library": {"name": "accalc", "version": res["library"], "path": LIBRARY_DIR},
                         "strength_and_stiffness_pass": res["strength_pass"],
                         "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("STAB")),
                         "welfare_rules_pass": all(r["pass"] for r in res["rules"]),
                         "setout_pass": all(s_["ok"] for s_ in geo["setouts"]),
                         "stability_basis": "EQU with 4 ground anchors; anchor tension %.1f kN (design), proof load %.1f kN" % (
                             st["anchor_tension_kN"], st["anchor_proof_kN"]),
                         "governing_utilisation": round(max(c["utilisation"] for c in res["checks"]), 3)},
        "cost": bsum,
        "mass_kg": round(geo["mass_kg"], 1),
        "safety_constraints": [
            "anchor all four corners whenever parked; proof-load each anchor when set",
            "tow at walking pace with nobody inside or on it",
            "grazing-season house: winter use is a maintainer decision (design-basis.md)",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": ["structural screws HBS 5 x 45 with an ETA (Rotho Blaas, ETA-11/0030, or equal) for the nest units"],
        "standards": ["ac-build-pack-docs"],
        "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later"},
        "files": files,
    }


def licence_for(rel):
    if rel.endswith(".py"):
        return "GPL-3.0-or-later"
    if rel.startswith(("design/", "materials/")) or rel.endswith((".scad", ".stl", ".dxf", ".step")):
        return "CERN-OHL-S-2.0"
    return "CC-BY-SA-4.0"


def build(pack):
    raw = load_parameters(pack)
    geo = geometry(raw)
    geo["param_hash"] = sha256(read(pack, "design/parameters.json").encode())[:12]
    res = load_calc(pack).run(geo)
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, timber, layout = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, timber, layout)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {}
    files["materials/cut-list.csv"] = write_csv(None, cuts, CUT_FIELDS)
    files["materials/stock-plan.csv"] = write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts",
                                                                     "used_mm", "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    dr = {"CH-001": drawing_ga(geo, meta), "CH-002": drawing_parts(geo, meta), "CH-003": drawing_frames(geo, meta),
          "CH-004": drawing_nests(geo, meta), "CH-005": drawing_joints(geo, meta, res),
          "CH-006": drawing_cutting(geo, meta, timber, layout)}
    for n, s_, _ in DRAWINGS:
        files["design/drawings/%s-%s.svg" % (n, s_)] = dr[n]
    for i in range(N_STEPS):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i)
    files["design/cad/chicken-house.stl"] = stl(geo)
    files["design/cad/chicken-house.scad"] = scad(geo)
    files["design/cad/plywood-parts.dxf"] = dxf(geo)
    files["design/cad/chicken-house.step"] = step_model(geo)
    files["design/drawings/nameplate.svg"] = nameplate(geo, res)
    files["okh.yml"] = okh(geo)

    def rnd(v):
        if isinstance(v, float):
            return round(v, 3)
        if isinstance(v, dict):
            return {k: rnd(x) for k, x in v.items()}
        if isinstance(v, list):
            return [rnd(x) for x in v]
        return v
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"],
          "mass_kg": round(geo["mass_kg"], 2), "all_pass": res["all_pass"], "strength_pass": res["strength_pass"],
          "checks": rnd(res["checks"]), "rules": rnd(res["rules"]), "setouts": rnd(geo["setouts"]),
          "loads": rnd(res["loads"]), "predictions": rnd(res["predictions"]), "stability": rnd(res["stability"]),
          "screws": rnd(res["screws"]), "assumptions": res["assumptions"]}
    files["engineering/calculations/results.json"] = json.dumps(rj, indent=2, sort_keys=True) + "\n"
    files["engineering/calculations/results.md"] = results_md(geo, res)
    ctx = context(geo, res, cuts, bom_rows, bsum, timber, layout)
    files["construction/instructions.md"] = render_template(pack, "instructions.md.in", ctx)
    files["commissioning/acceptance-tests.md"] = render_template(pack, "acceptance-tests.md.in", ctx)
    files["operation/operating-guide.md"] = render_template(pack, "operating-guide.md.in", ctx)
    files["design-basis.md"] = render_template(pack, "design-basis.md.in", ctx)
    files["README.md"] = render_template(pack, "README.md.in", ctx)
    files["commissioning/test-record.csv"] = test_record(ctx)
    for rel in AUTHORED:
        if rel.endswith((".md", ".csv")) and rel not in files:
            files[rel] = read(pack, rel)
    files["pack.html"] = pack_html(geo, files, bsum)
    for rel in DERIVED:
        path = os.path.join(pack, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(files[rel])
    manifest = make_manifest(pack, geo, res, bsum)
    with open(os.path.join(pack, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return geo, res, bsum


def main():
    pack = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    geo, res, bsum = build(pack)
    print("built %s revision %s: %d derived files; strength %s; stability %s; %s" % (
        geo["raw"]["id"], geo["raw"]["revision"], len(DERIVED) + 1,
        "pass" if res["strength_pass"] else "FAIL", "pass" if res["all_pass"] else "FAIL", summary_line(bsum)))


if __name__ == "__main__":
    main()
