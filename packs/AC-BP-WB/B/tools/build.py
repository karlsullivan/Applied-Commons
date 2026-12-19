#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build every derived file of this pack revision from its canonical sources.

    python3 tools/build.py [PACK_DIR]

Canonical (edited by hand): design/parameters.json, materials/prices.csv,
materials/tools.csv, tools/templates/*.in and the authored documents listed
in AUTHORED.  Everything in DERIVED is written by this script; never edit a
derived file by hand.  The output is deterministic: the same sources give
byte-identical files, which is what tools/check.py relies on to prove that
drawings, cut list, BOM, CAD, calculations and instructions agree.
Python 3.8+ standard library only.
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

AUTHORED = [
    "LICENSE.md", "ATTRIBUTION.md", "CHANGELOG.md",
    "design/parameters.json",
    "materials/prices.csv", "materials/tools.csv", "materials/procurement.md",
    "engineering/calculations/calc.py", "engineering/risk-assessment.md", "engineering/review.md",
    "operation/maintenance.md", "economics/productive-economics.md",
    "evidence/README.md", "sources/sources.md", "sources/selection.md",
    "tools/build.py", "tools/check.py", "tools/test_pack.py", "tools/review_request.py",
    "tools/templates/README.md.in", "tools/templates/design-basis.md.in",
    "tools/templates/instructions.md.in", "tools/templates/acceptance-tests.md.in",
    "tools/templates/operating-guide.md.in",
]

N_STEPS = 7
DERIVED = [
    "README.md", "design-basis.md", "pack.html", "okh.yml",
    "design/drawings/WB-001-general-arrangement.svg",
    "design/drawings/WB-002-parts.svg",
    "design/drawings/WB-003-joints.svg",
    "design/drawings/WB-004-cutting-plans.svg",
    "design/drawings/nameplate.svg",
    "design/cad/workbench.scad", "design/cad/workbench.stl", "design/cad/panels.dxf",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "construction/instructions.md",
] + ["construction/figures/step-%d.svg" % (i + 1) for i in range(N_STEPS)] + [
    "engineering/calculations/results.json", "engineering/calculations/results.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md",
]
# manifest.json is derived too and is written last, over all other files.
LIBRARY_DIR = "engineering/calculations/accalc"   # the AC calculation library, copied in (role "vendored")

FIXED_SECTION = (45, 95)      # the screw set-out is drawn for this section
D_NOM = 5.0                   # structural screw diameter for EN 1995-1-1 Table 8.2 set-out
SCREW_STRUCT = {"item": "S5x90", "d": 5.0, "length": 90}   # HBS 5 x 90: rail joints and braces
SCREW_LAM = {"item": "S5x70", "d": 5.0, "length": 70}
SCREW_PANEL = {"item": "S5x45", "d": 5.0, "length": 45}
RAIL_Z = (35.0, 60.0)         # below the rail top, every rail-to-leg joint (7 d from both rail edges)
LONG_E = 60.0                 # long rail to leg: one column 12 d from the rail end (loaded end)
SHORT_E = 80.0                # short rail to leg: one column from the rail end (the frame's front or back face)
BRACE_S = 30.0                # brace screws: two per end, this far apart across the brace
DENSITY_C24_MEAN = 420.0      # kg/m3, EN 338:2016
PLY_MASS_M2 = 12.2            # kg/m2, 18 mm birch, Metsä Wood data
PACK_URL = "https://karlsullivan.github.io/Applied-Commons/pack-%s.html"
STANDARDS = ["ac-build-pack-docs", "ac-transport-dimensions"]
PDF_BLOCKER = "no printable PDF yet: it is printed from pack.html at release"
#: The maintainer's release decision; None while the revision is a draft.
RELEASE = {"date": "2026-12-18", "by": "maintainer", "review": "pack review 14 (job 1940), approve"}
PDF = "pack.pdf"
STATUS_TEXT = {
    "drawing": ("DRAFT: NOT BUILD-READY. Independent review and physical tests outstanding.",
                "RELEASED %s after independent review. Physical tests not yet recorded."),
    "nameplate": ("DRAFT design: not build-ready.", "Released %s."),
    "step": ("DRAFT", "released %s"),
    "banner": ("DRAFT, NOT BUILD-READY: independent review and physical tests are outstanding. ",
               "RELEASED %s after independent review; not yet physically tested: run the acceptance "
               "tests on the first build and record them. "),
    "readme": ("**Status: DRAFT, NOT BUILD-READY.** The design is engineered and its files agree with each "
               "other. It has no independent review, no physical test results and no AC maturity granted "
               "yet. Do not build it as a finished design. The blockers are listed in `manifest.json` under "
               "`status.blockers`.",
               "**Status: RELEASED %s after independent review; not yet physically tested.** The design is "
               "engineered, its files agree with each other, and an independent review recommended release; "
               "the maintainer released it. No physical test results are recorded yet: run the acceptance "
               "tests on the first build and record them in `commissioning/test-record.csv`. Limitations are "
               "listed in `manifest.json` under `status.limitations`."),
    "instructions": ("**DRAFT, NOT BUILD-READY.** These steps have not been checked by an independent "
                     "reviewer or by a physical build.",
                     "**RELEASED %s.** An independent reviewer has checked these steps; no physical build "
                     "has been recorded yet."),
}


def status_text(kind):
    draft, released = STATUS_TEXT[kind]
    return released % RELEASE["date"] if RELEASE else draft


# --------------------------------------------------------------- parameters

def load_parameters(pack):
    with open(os.path.join(pack, "design", "parameters.json"), encoding="utf-8") as f:
        raw = json.load(f)
    return raw


def fmt(v):
    """Number as text: whole numbers without decimals, else one decimal."""
    if isinstance(v, str):
        return v
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return "%.1f" % v


def money(v):
    return "%.2f" % v


# ----------------------------------------------------------------- geometry

def area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def centroid(poly):
    a = cx = cy = 0.0
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        c = x1 * y2 - x2 * y1
        a += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    return cx / (3 * a), cy / (3 * a)


def prism(axis, a0, a1, poly):
    """A solid: the convex polygon poly, in (y, z) for axis x or (x, z) for axis y, extruded from a0 to a1."""
    return {"axis": axis, "a0": a0, "a1": a1, "poly": [tuple(p) for p in poly]}


def box(x0, y0, z0, x1, y1, z1):
    return prism("x", x0, x1, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)])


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


def _zrange(poly, lo, hi):
    """z-range of the convex polygon (u, z) over lo <= u <= hi, or None."""
    pts = [p for p in poly if lo <= p[0] <= hi]
    for i in range(len(poly)):
        (u1, z1), (u2, z2) = poly[i], poly[(i + 1) % len(poly)]
        for u in (lo, hi):
            if (u1 - u) * (u2 - u) < 0:
                pts.append((u, z1 + (u - u1) / (u2 - u1) * (z2 - z1)))
    return (min(p[1] for p in pts), max(p[1] for p in pts)) if pts else None


def _sat2d(p, q):
    """Overlap depth of two convex polygons: positive when they share area."""
    depth = float("inf")
    for poly in (p, q):
        for i in range(len(poly)):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = y2 - y1, x1 - x2
            ln = math.hypot(nx, ny)
            a = [(nx * x + ny * y) / ln for x, y in p]
            b = [(nx * x + ny * y) / ln for x, y in q]
            depth = min(depth, min(max(a), max(b)) - max(min(a), min(b)))
    return depth


def overlap(s, t, tol=1e-6):
    """True when two solids share volume (touching faces do not count)."""
    if s["axis"] == t["axis"]:
        return min(s["a1"], t["a1"]) - max(s["a0"], t["a0"]) > tol and _sat2d(s["poly"], t["poly"]) > tol
    x, y = (s, t) if s["axis"] == "x" else (t, s)
    zx = _zrange(x["poly"], y["a0"] + tol, y["a1"] - tol)
    zy = _zrange(y["poly"], x["a0"] + tol, x["a1"] - tol)
    return bool(zx and zy) and min(zx[1], zy[1]) - max(zx[0], zy[0]) > tol


def ec5_min(kind, alpha_deg, d=D_NOM):
    """EN 1995-1-1 Table 8.2, predrilled holes: minimum spacing (a1 along the
    grain, a2 across), end (a3t loaded, a3c unloaded) and edge (a4t loaded,
    a4c unloaded) distances; alpha is the angle between force and grain."""
    a = math.radians(alpha_deg)
    return {"a1": (4 + abs(math.cos(a))) * d, "a2": (3 + abs(math.sin(a))) * d,
            "a3t": (7 + 5 * math.cos(a)) * d, "a3c": 7 * d,
            "a4t": (3 + 4 * math.sin(a)) * d, "a4c": 3 * d}[kind]


def geometry(raw):
    c = dict(raw["controlled"])
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    if (c["timber_thickness"], c["timber_depth"]) != FIXED_SECTION:
        raise SystemExit("revision B is engineered for 45 x 95 mm timber only")
    fx = raw["fixing"]
    n_lam = fx["lamination_screws_per_leg"]
    if n_lam % 2 or not 4 <= n_lam <= 8:
        raise SystemExit("lamination_screws_per_leg must be 4, 6 or 8 (two rows per leg)")
    lam_rows = n_lam // 2
    t, h = c["timber_thickness"], c["timber_depth"]
    L, W, H, tt = c["length"], c["width"], c["height"], c["top_thickness"]
    oe, os_ = c["overhang_end"], c["overhang_side"]
    Lf, Df = L - 2 * oe, W - 2 * os_
    lx, ly = h, 2 * t                    # leg: one 95 mm face along the length, two laminae across
    leg_len = H - tt
    z_ut, z_ub = leg_len, leg_len - h
    z_lt = c["lower_rail_top"]
    z_lb = z_lt - h
    if z_lb < 50:
        raise SystemExit("lower rail too close to the floor")
    if z_ub - (z_lt + tt) < 250:
        raise SystemExit("less than 250 mm clear above the shelf")
    nx, ny = t + lx, t + ly              # shelf corner notch
    if Lf - 2 * nx < 300 or Df - 2 * ny < 150:
        raise SystemExit("frame too small for the leg layout")

    # braces: in the plane of the rails, from the shelf's top at one end to the
    # upper rails' underside at the other, ends cut vertical and flush with the
    # frame's outer faces, lapped on the legs. Back frame and both end frames;
    # the front stays open for the shelf.
    zb, zt = z_lt + tt, z_ub

    def brace_band(span):
        """Band of width h from (0, zb) rising to (span, zt): angle, polygon, vertical depth.
        The angle solves hc cos(a) - span sin(a) = h."""
        hc = zt - zb
        a = math.acos(h / math.hypot(hc, span)) - math.atan2(span, hc)
        if a <= 0:
            raise SystemExit("no room for a brace between the shelf and the upper rails")
        v = h / math.cos(a)
        return a, [(0.0, zb), (span, zb + span * math.tan(a)), (span, zt), (0.0, zb + v)], v

    def brace(name, span, leg_w):
        a, poly, v = brace_band(span)
        uc = t + leg_w / 2               # screw pairs on the legs' centrelines
        pairs = []
        for u in (uc, span - uc):
            zc = zb + v / 2 + u * math.tan(a)
            pairs.append([(u - s * BRACE_S / 2 * math.sin(a), zc + s * BRACE_S / 2 * math.cos(a)) for s in (-1, 1)])
        edge = span / math.cos(a)
        return {"name": name, "angle": a, "poly": poly, "v": v, "span": span, "pairs": pairs, "uc": uc,
                "length": edge, "stock": edge + h * math.tan(a), "screws_per_end": 2,
                "buckling_length": (span - 2 * uc) / math.cos(a), "node_z": zb + v / 2 + uc * math.tan(a),
                "along": uc / math.cos(a), "leg_w": leg_w,
                "mark_low": zb + t * math.tan(a), "mark_high": zt - t * math.tan(a)}
    br_b = brace("Back", Lf, lx)
    br_e = brace("End", Df, ly)
    br_b.update(leg_depth=lx, leg_width=ly)    # the along-length force bends the leg across its 95 mm face
    br_e.update(leg_depth=ly, leg_width=lx)

    parts = []

    def part(pid, name, material, length, width, thick, solids, notes="", qty=None, stock_length=None):
        parts.append({"id": pid, "name": name, "material": material, "length": length, "width": width,
                      "thickness": thick, "qty": len(solids) if qty is None else qty, "solids": solids,
                      "notes": notes, "stock_length": length if stock_length is None else stock_length})

    part("P01", "Top", "PLY18", L, W, tt, [box(-oe, -os_, leg_len, Lf + oe, Df + os_, H)])
    part("P02", "Shelf", "PLY18", Lf, Df, tt,
         [box(nx, 0, z_lt, Lf - nx, Df, z_lt + tt), box(0, ny, z_lt, nx, Df - ny, z_lt + tt),
          box(Lf - nx, ny, z_lt, Lf, Df - ny, z_lt + tt)],
         "corner notches %s x %s mm at all four corners" % (fmt(nx), fmt(ny)), qty=1)
    legs, leg_origins = [], []
    for xi, x0 in enumerate((t, Lf - t - lx)):
        for yi, y0 in enumerate((t, Df - t - ly)):
            leg_origins.append((x0, y0, xi, yi))
            for k in range(2):
                legs.append(box(x0, y0 + k * t, 0, x0 + lx, y0 + (k + 1) * t, leg_len))
    part("P03", "Leg lamina", "T45x95", leg_len, h, t, legs, "two laminae glued and screwed make one leg")
    part("P04", "Long rail", "T45x95", Lf - 2 * t, h, t,
         [box(t, y0, z0, Lf - t, y0 + t, z1) for z0, z1 in ((z_ub, z_ut), (z_lb, z_lt)) for y0 in (0, Df - t)],
         "two upper, two lower")
    part("P05", "Short rail", "T45x95", Df, h, t,
         [box(x0, 0, z0, x0 + t, Df, z1) for z0, z1 in ((z_ub, z_ut), (z_lb, z_lt)) for x0 in (0, Lf - t)],
         "two upper, two lower")
    for pid, b, solids in (
            ("P06", br_b, [prism("y", Df - t, Df, br_b["poly"])]),
            ("P07", br_e, [prism("x", 0, t, br_e["poly"]),
                           prism("x", Lf - t, Lf, [(Df - y, z) for y, z in reversed(br_e["poly"])])])):
        part(pid, "%s brace" % b["name"], "T45x95", int(round(b["length"])), h, t, solids,
             "ends parallel, cut at %s deg to the long edges; length along each long edge" % fmt(
                 round(90 - math.degrees(b["angle"]), 1)), stock_length=int(math.ceil(b["stock"])) + 1)

    allsol = [(pt["id"], s) for pt in parts for s in pt["solids"]]
    for i in range(len(allsol)):
        for j in range(i + 1, len(allsol)):
            if overlap(allsol[i][1], allsol[j][1]):
                raise SystemExit("parts %s and %s overlap" % (allsol[i][0], allsol[j][0]))

    # screws: (item, x, y, z, direction, length, joint) -----------------
    S = SCREW_STRUCT["length"]
    screws = []
    for (x0, y0, xi, yi) in leg_origins:
        rail_end_x, sgn_x = (t, 1) if xi == 0 else (Lf - t, -1)
        face_y, dir_y = (0.0, 1) if yi == 0 else (Df, -1)
        face_x, dir_x = (0.0, 1) if xi == 0 else (Lf, -1)
        end_y, sgn_y = (0.0, 1) if yi == 0 else (Df, -1)
        for z_top in (z_ut, z_lt):
            for dz in RAIL_Z:
                screws.append(("S5x90", rail_end_x + sgn_x * LONG_E, face_y, z_top - dz, (0, dir_y, 0), S, "long rail to leg"))
                screws.append(("S5x90", face_x, end_y + sgn_y * SHORT_E, z_top - dz, (dir_x, 0, 0), S, "short rail to leg"))
        # lamination screws: from the inner lamina's inner face
        inner_face_y = y0 + 2 * t if yi == 0 else y0
        d_y = -1 if yi == 0 else 1
        z_lo = z_lt + tt + 25
        zs = [z_lo + k * (z_ub - 25 - z_lo) / (lam_rows - 1) for k in range(lam_rows)]
        for xo in (25, lx - 25):
            for z in zs:
                screws.append(("S5x70", x0 + xo, inner_face_y, z, (0, d_y, 0), SCREW_LAM["length"], "leg lamination"))
    for pair in br_b["pairs"]:
        for (x, z) in pair:
            screws.append(("S5x90", x, Df, z, (0, -1, 0), S, "back brace to leg"))
    for pair in br_e["pairs"]:
        for (y, z) in pair:
            screws.append(("S5x90", 0.0, y, z, (1, 0, 0), S, "end brace to leg"))
            screws.append(("S5x90", Lf, Df - y, z, (-1, 0, 0), S, "end brace to leg"))
    sp = fx["panel_screw_spacing_max"]

    def row(a, b, n_min=2):
        n = max(n_min, int(math.ceil((b - a) / sp)) + 1)
        return [a + i * (b - a) / (n - 1) for i in range(n)]
    top_screws, shelf_screws = [], []
    for y in (t / 2, Df - t / 2):
        for x in row(t + 30, Lf - t - 30):
            top_screws.append((x, y))
        for x in row(nx + 30, Lf - nx - 30):
            shelf_screws.append((x, y))
    for x in (t / 2, Lf - t / 2):
        for y in row(30, Df - 30):
            top_screws.append((x, y))
        for y in row(ny + 30, Df - ny - 30):
            shelf_screws.append((x, y))
    for (x, y) in top_screws:
        screws.append(("S5x45", x, y, H, (0, 0, -1), SCREW_PANEL["length"], "top to rails"))
    for (x, y) in shelf_screws:
        screws.append(("S5x45", x, y, z_lt + tt, (0, 0, -1), SCREW_PANEL["length"], "shelf to rails"))

    clash = _min_screw_clearance(screws)
    if clash < 10.0:
        raise SystemExit("two screws come within %.1f mm of each other" % clash)

    # set-out against EN 1995-1-1 Table 8.2 (predrilled; screws d <= 6 mm follow
    # the nail rules, 8.7.1), each with the force direction it must take
    setout = [
        ("long rail joints: from the rail's end", LONG_E, "a3t", 0,
         "loaded end: the along-bench force runs along the rail"),
        ("long rail joints: from the leg's inner edge", lx - LONG_E, "a4t", 90,
         "loaded edge: a horizontal force across the leg's grain"),
        ("short rail joints: from the rail's end", SHORT_E, "a3t", 0,
         "loaded end: the across-bench force runs along the rail"),
        ("short rail joints: from the leg's front and back edges", min(SHORT_E - t, t + ly - SHORT_E), "a4t", 90,
         "loaded edge: a horizontal force across the leg's grain"),
        ("rail joints: from the rail's top and bottom edges", min(RAIL_Z[0], h - RAIL_Z[1]), "a4t", 90,
         "loaded edge: the vertical load, either edge"),
        ("rail joints: spacing down the leg", RAIL_Z[1] - RAIL_Z[0], "a1", 0, "along the leg's grain: the vertical load"),
        ("rail joints: spacing across the rail", RAIL_Z[1] - RAIL_Z[0], "a2", 90, "across the rail's grain"),
        ("upper rail joints: from the leg's top", RAIL_Z[0], "a3t", 90,
         "horizontal forces cross the leg's grain; the vertical load acts downward (a3,c, same value)"),
    ]
    for b in (br_b, br_e):
        a = math.degrees(b["angle"])
        pts = [p for pair in b["pairs"] for p in pair]
        lo0, hi1 = t, b["span"] - t
        leg_edge = min(min(u - lo0, lo0 + b["leg_w"] - u) if u < b["span"] / 2 else min(u - (hi1 - b["leg_w"]), hi1 - u)
                       for u, _ in pts)
        nm = b["name"].lower() + " brace screws"
        setout += [
            (nm + ": from the brace's end cut, along the grain", min(min(u, b["span"] - u) for u, _ in pts) / math.cos(b["angle"]),
             "a3t", 0, "loaded end: the brace works in tension and compression"),
            (nm + ": from the brace's edges", h / 2 - BRACE_S / 2, "a4t", 0, "force along the brace's grain"),
            (nm + ": spacing across the brace", BRACE_S, "a2", 0, "across the brace's grain"),
            (nm + ": from the leg's edges", leg_edge, "a4t", 90 - a,
             "loaded edge, force at the brace angle to the leg's grain, either way"),
            (nm + ": spacing along the leg", BRACE_S * math.cos(b["angle"]), "a1", 90 - a, "along the leg's grain"),
            (nm + ": from the leg's top", leg_len - max(z for _, z in pts), "a3t", 90 - a, "loaded end"),
        ]
    setout = [(name, v, ec5_min(kind, a), "%s at %s deg: %s" % (kind, fmt(round(a)), why))
              for name, v, kind, a, why in setout]
    for name, v, need, basis in setout:
        if v < need - 1e-6:
            raise SystemExit("set-out (EN 1995-1-1 Table 8.2): %s is %s mm, less than %s mm (%s)" % (
                name, fmt(round(v, 1)), fmt(round(need, 1)), basis))

    # mass and centre of mass ------------------------------------------
    mass, mom = 0.0, [0.0, 0.0, 0.0]
    for pt in parts:
        for s in pt["solids"]:
            ln = s["a1"] - s["a0"]
            vol = area(s["poly"]) * ln
            m = vol / tt * 1e-6 * PLY_MASS_M2 if pt["material"] == "PLY18" else vol * 1e-9 * DENSITY_C24_MEAN
            cu, cz = centroid(s["poly"])
            cm = s["a0"] + ln / 2
            cg = (cm, cu, cz) if s["axis"] == "x" else (cu, cm, cz)
            mass += m
            for k in range(3):
                mom[k] += m * cg[k]
    xg, yg, zg = (mom[k] / mass for k in range(3))
    joints = {}
    for s in screws:
        joints[s[6]] = joints.get(s[6], 0) + 1

    return {
        "raw": raw, "p": c, "duty": raw["duty"], "parts": parts, "screws": screws, "joints": joints,
        "top_screws": top_screws, "shelf_screws": shelf_screws,
        "Lf": Lf, "Df": Df, "leg_x": lx, "leg_y": ly, "leg_length": leg_len,
        "z": {"upper_top": z_ut, "upper_bottom": z_ub, "lower_top": z_lt, "lower_bottom": z_lb},
        "notch": (nx, ny), "leg_origins": leg_origins,
        "top_span": Df - t, "long_rail_span": Lf - 2 * t - lx, "short_rail_span": Df - 2 * t - ly,
        "screws_per_rail_joint": len(RAIL_Z), "brace_back": br_b, "brace_end": br_e,
        "twist_arm": Df - t / 2 + os_, "end_frame_spacing": Lf - t, "end_load_arm": Lf - t / 2 + oe,
        "top_screws_back_rail": sum(1 for x, y in top_screws if y == Df - t / 2),
        "top_screws_short_rail": sum(1 for x, y in top_screws if x == t / 2),
        "mass_kg": mass, "cg": (xg, yg, zg),
        "tip_arm_width": min(yg - t, Df - t - yg), "tip_arm_length": min(xg - t, Lf - t - xg), "edge_arm": os_ + t,
        "setout": setout, "screw_clearance": clash,
    }


def lam_heights(geo):
    zs = sorted({round(s[3], 1) for s in geo["screws"] if s[0] == "S5x70"})
    return ", ".join(fmt(z) for z in zs)


def count(geo, item):
    return sum(1 for s in geo["screws"] if s[0] == item)


def _min_screw_clearance(screws):
    """Smallest distance between the axes of two screws."""
    def seg(s):
        _, x, y, z, d, ln = s[:6]
        return (x, y, z), (x + d[0] * ln, y + d[1] * ln, z + d[2] * ln)
    best = 1e9
    segs = [seg(s) for s in screws]
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            a0, a1 = segs[i]
            b0, b1 = segs[j]
            if max(abs(a0[k] - b0[k]) for k in range(3)) > 250:
                continue
            best = min(best, _seg_dist(a0, a1, b0, b1))
    return best


def _seg_dist(p1, q1, p2, q2):
    def sub(a, b): return [a[i] - b[i] for i in range(3)]
    def dot(a, b): return sum(a[i] * b[i] for i in range(3))
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f = dot(d1, d1), dot(d2, d2), dot(d2, r)
    c, b = dot(d1, r), dot(d1, d2)
    den = a * e - b * b
    s = min(max((b * f - c * e) / den, 0), 1) if den > 1e-12 else 0.0
    tt = (b * s + f) / e
    if tt < 0:
        tt, s = 0.0, min(max(-c / a, 0), 1)
    elif tt > 1:
        tt, s = 1.0, min(max((b - c) / a, 0), 1)
    c1 = [p1[i] + d1[i] * s for i in range(3)]
    c2 = [p2[i] + d2[i] * tt for i in range(3)]
    return math.sqrt(dot(sub(c1, c2), sub(c1, c2)))


# ------------------------------------------------------- cut list and stock

CUT_FIELDS = ["part", "name", "material", "qty", "length_mm", "width_mm", "thickness_mm", "stock_mm", "notes"]


def cut_list(geo):
    return [{"part": pt["id"], "name": pt["name"], "material": pt["material"], "qty": pt["qty"],
             "length_mm": fmt(pt["length"]), "width_mm": fmt(pt["width"]), "thickness_mm": fmt(pt["thickness"]),
             "stock_mm": fmt(pt["stock_length"]), "notes": pt["notes"]} for pt in geo["parts"]]


def stock_plan(geo):
    s = geo["raw"]["stock"]
    usable = s["timber_length"] - 2 * s["end_trim"]
    pieces = []
    for pt in geo["parts"]:
        if pt["material"] == "T45x95":
            pieces += [(pt["stock_length"], pt["id"])] * pt["qty"]
    pieces.sort(key=lambda p: (-p[0], p[1]))
    boards = []
    for ln, pid in pieces:
        for b in boards:
            if b["used"] + ln + s["kerf"] <= usable:
                b["pieces"].append((ln, pid))
                b["used"] += ln + s["kerf"]
                break
        else:
            if ln + s["kerf"] > usable:
                raise SystemExit("a %s mm piece does not fit the %s mm stock length" % (ln, s["timber_length"]))
            boards.append({"pieces": [(ln, pid)], "used": ln + s["kerf"]})
    rows = []
    for i, b in enumerate(boards, 1):
        rows.append({"stock": "T45x95", "board": i, "stock_length_mm": s["timber_length"],
                     "cuts": " + ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"]),
                     "used_mm": fmt(b["used"]), "offcut_mm": fmt(usable - b["used"])})
    sx, sy = s["sheet"]
    tr = s["sheet_edge_trim"]
    top = next(p for p in geo["parts"] if p["id"] == "P01")
    shelf = next(p for p in geo["parts"] if p["id"] == "P02")
    one_sheet = (max(top["length"], shelf["length"]) + 2 * tr <= sx and
                 top["width"] + s["kerf"] + shelf["width"] + 2 * tr <= sy)
    if one_sheet:
        layout = [[("P01", tr, tr, top["length"], top["width"]),
                   ("P02", tr, tr + top["width"] + s["kerf"], shelf["length"], shelf["width"])]]
    else:
        for pt in (top, shelf):
            if pt["length"] + 2 * tr > sx or pt["width"] + 2 * tr > sy:
                raise SystemExit("%s does not fit the stock sheet" % pt["id"])
        layout = [[("P01", tr, tr, top["length"], top["width"])],
                  [("P02", tr, tr, shelf["length"], shelf["width"])]]
    for i, sheet in enumerate(layout, 1):
        rows.append({"stock": "PLY18", "board": i, "stock_length_mm": "%s x %s" % (sx, sy),
                     "cuts": " + ".join("%s %s x %s" % (pid, fmt(w), fmt(hh)) for pid, _, _, w, hh in sheet),
                     "used_mm": "", "offcut_mm": ""})
    return rows, boards, layout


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


BOM_FIELDS = ["line", "item", "parts", "description", "qty_required", "unit_required",
              "purchase_qty", "purchase_unit", "unit_price_eur", "line_total_eur",
              "vat", "price_date", "supplier", "make_buy_reuse", "notes"]


def pack_size(unit):
    m = re.match(r"box of (\d+)$", unit)
    return int(m.group(1)) if m else None


def bom(geo, prices, boards, layout):
    pr = {r["item"]: r for r in prices}
    stock_len = geo["raw"]["stock"]["timber_length"]
    timber_mm = sum(p["stock_length"] * p["qty"] for p in geo["parts"] if p["material"] == "T45x95")
    lines = [
        ("T45x95", "P03-P07", timber_mm / 1000.0, "m", len(boards) * stock_len / 1000.0,
         "buy", "%d lengths of %s mm; see stock-plan.csv" % (len(boards), fmt(stock_len))),
        ("PLY18", "P01 P02", 1 if len(layout) == 1 else 2, "sheet", len(layout), "buy",
         "EN 636-2 or EN 636-3 for an unheated building; see procurement.md"),
        ("S5x90", "rail-to-leg joints and braces", count(geo, "S5x90"), "pcs", None, "buy",
         "structural screw with an ETA (WB-003); not a plain wood screw"),
        ("S5x70", "leg lamination", count(geo, "S5x70"), "pcs", None, "buy", "WB-003 lamination pattern"),
        ("S5x45", "P01 P02 to rails", count(geo, "S5x45"), "pcs", None, "buy", "WB-002 hole positions"),
        ("GLUE-D3", "leg lamination", 1, "bottle", 1, "buy", "about 0.1 l is used; the rest is workshop stock"),
    ]
    rows = []
    known_total = 0.0
    unknown = []
    for i, (item, parts, qty, unit, pqty, mbr, note) in enumerate(lines, 1):
        p = pr[item]
        pu = p["purchase_unit"]
        if pqty is None:
            pqty = int(math.ceil(qty / pack_size(pu)))
        price = p["unit_price_eur"].strip()
        if price:
            total = float(price) * pqty
            known_total += total
            price_txt, total_txt = money(float(price)), money(total)
        else:
            unknown.append(item)
            price_txt, total_txt = "unknown", "unknown"
        rows.append({"line": i, "item": item, "parts": parts, "description": p["description"],
                     "qty_required": "%.2f" % qty if isinstance(qty, float) else qty,
                     "unit_required": unit, "purchase_qty": "%.2f" % pqty if isinstance(pqty, float) else pqty,
                     "purchase_unit": pu, "unit_price_eur": price_txt, "line_total_eur": total_txt,
                     "vat": p["vat"] or "unknown", "price_date": p["price_date"] or "unknown",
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
        self.text((x1 + x2) / 2, y - 1, fmt(value), 2.5, extra=' data-dim="%s" data-value="%s"' % (key, fmt(value)))
        self.dims[key] = fmt(value)

    def dim_v(self, y1, y2, x_ref, offset, value, key):
        x = x_ref + offset
        self.line(x_ref, y1, x + (1.5 if offset > 0 else -1.5), y1)
        self.line(x_ref, y2, x + (1.5 if offset > 0 else -1.5), y2)
        self.line(x, y1, x, y2, "dim")
        for y in (y1, y2):
            self.line(x - 1, y + 1, x + 1, y - 1, "dim")
        self.text(x - 1, (y1 + y2) / 2, fmt(value), 2.5, rot=-90,
                  extra=' data-dim="%s" data-value="%s"' % (key, fmt(value)))
        self.dims[key] = fmt(value)

    def render(self, meta):
        meta = dict(meta)
        meta["dims"] = dict(sorted(self.dims.items()))
        style = ("<style>.part{fill:#fff;stroke:#111;stroke-width:0.35}.ply{fill:#f3ead7;stroke:#111;stroke-width:0.35}"
                 ".timber{fill:#fbf6ec;stroke:#111;stroke-width:0.35}.new{fill:#f4b183;stroke:#111;stroke-width:0.35}"
                 ".brace{fill:#f4d9b8;stroke:#111;stroke-width:0.35}"
                 ".thin{stroke:#555;stroke-width:0.18}.dim{stroke:#1f4e79;stroke-width:0.18}"
                 ".hole{fill:none;stroke:#c00000;stroke-width:0.25}.frame{fill:none;stroke:#111;stroke-width:0.5}"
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
    svg.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (raw["id"], raw["revision"], raw["title"]), 2.8, "start")
    svg.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale_txt, sheet_of), 2.6, "start")
    svg.text(x0 + 3, y0 + 37, "Parameters %s. Licence CERN-OHL-S-2.0. Applied Commons." % geo["param_hash"], 2.6, "start")
    svg.text(20, 20, status_text("drawing"), 4, "start", "warn")


def project(pr, view, geo):
    """Outline in view coordinates (h, v) and a depth (larger is farther)."""
    x0, y0, z0, x1, y1, z1 = bbox(pr)
    if view in ("front", "back"):     # seen from -y (h = x) or from +y (h = Lf - x)
        out = pr["poly"] if pr["axis"] == "y" else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        if view == "back":
            return [(geo["Lf"] - u, v) for u, v in out], -y1
        return out, y0
    if view in ("end", "left"):       # seen from +x (h = y) or from -x (h = Df - y)
        out = pr["poly"] if pr["axis"] == "x" else [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        if view == "left":
            return [(geo["Df"] - u, v) for u, v in out], x0
        return out, -x1
    if view == "plan":                # seen from above: h = x, v = y
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -z1
    raise ValueError(view)


def keyed(geo, only=None):
    out = []
    for pt in geo["parts"]:
        for si, s in enumerate(pt["solids"]):
            key = "%s:%d" % (pt["id"], si)
            if only is not None and pt["id"] not in only and key not in only:
                continue
            out.append((pt, key, s))
    return out


def draw_view(svg, geo, view, ox, oy, sc, only=None):
    items = []
    for pt, key, s in keyed(geo, only):
        out, depth = project(s, view, geo)
        cls = "ply" if pt["material"] == "PLY18" else ("brace" if pt["id"] in ("P06", "P07") else "timber")
        items.append((-depth, key, out, cls))
    items.sort(key=lambda i: (i[0], i[1]))
    for _, _, out, cls in items:
        svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], cls)


def iso_pt(x, y, z):
    return ((x - y) / math.sqrt(2), -(x + y + 2 * z) / math.sqrt(6))


def _faces(pr):
    caps = corners(pr)
    n = len(pr["poly"])
    faces = [caps[0], list(reversed(caps[1]))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([caps[0][i], caps[1][i], caps[1][j], caps[0][j]])
    cen = [sum(p[k] for cap in caps for p in cap) / (2 * n) for k in range(3)]
    out = []
    for f in faces:
        nx = sum((f[i][1] - f[(i + 1) % len(f)][1]) * (f[i][2] + f[(i + 1) % len(f)][2]) for i in range(len(f)))
        ny = sum((f[i][2] - f[(i + 1) % len(f)][2]) * (f[i][0] + f[(i + 1) % len(f)][0]) for i in range(len(f)))
        nz = sum((f[i][0] - f[(i + 1) % len(f)][0]) * (f[i][1] + f[(i + 1) % len(f)][1]) for i in range(len(f)))
        fc = [sum(p[k] for p in f) / len(f) for k in range(3)]
        if nx * (fc[0] - cen[0]) + ny * (fc[1] - cen[1]) + nz * (fc[2] - cen[2]) < 0:
            f, nx, ny, nz = list(reversed(f)), -nx, -ny, -nz
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        out.append((f, (nx / ln, ny / ln, nz / ln)))
    return out


def _shade(hexcol, f):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


VIEWER = (-1 / math.sqrt(3), -1 / math.sqrt(3), 1 / math.sqrt(3))
LIGHT = (-0.3, -0.55, 0.78)


def _iso_rect(b):
    pts = [iso_pt(x, y, z) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def _iso_order(items):
    """Back-to-front order of solids, seen from (-x, -y, +z)."""
    boxes = [bbox(s) for s, _ in items]

    def behind(a, b):
        return a[0] >= b[3] - 1e-6 or a[1] >= b[4] - 1e-6 or a[5] <= b[2] + 1e-6
    n = len(items)
    rects = [_iso_rect(b) for b in boxes]
    after = {i: set() for i in range(n)}
    indeg = [0] * n
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            ri, rj = rects[i], rects[j]
            if ri[2] <= rj[0] or rj[2] <= ri[0] or ri[3] <= rj[1] or rj[3] <= ri[1]:
                continue
            if behind(boxes[i], boxes[j]) and not behind(boxes[j], boxes[i]) and j not in after[i]:
                after[i].add(j)
                indeg[j] += 1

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


def draw_iso(svg, geo, ox, oy, sc, only=None, new=()):
    items = []
    for pt, key, s in keyed(geo, only):
        col = "#f4b183" if (pt["id"] in new or key in new) else ("#efe2c4" if pt["material"] == "PLY18" else "#f7eedb")
        items.append((s, col))
    for s, col in _iso_order(items):
        for f, n in _faces(s):
            if n[0] * VIEWER[0] + n[1] * VIEWER[1] + n[2] * VIEWER[2] <= 1e-9:
                continue
            light = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in (iso_pt(*p) for p in f)], "part",
                     _shade(col, 0.72 + 0.28 * light))


def iso_fit(geo, bx, by, w, h, only=None):
    """Scale and origin that fit the selected solids into the box (bx, by, w, h)."""
    rs = [_iso_rect(bbox(s)) for _, _, s in keyed(geo, only)]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def part_of(geo, pid):
    return next(q for q in geo["parts"] if q["id"] == pid)


def drawing_ga(geo, meta):
    p = geo["p"]
    svg = Svg(420, 297, "WB-001 General arrangement")
    sheet_frame(svg, geo, "WB-001", "General arrangement", "1:10 (isometric not to scale)", "1 of 4")
    sc = 0.1
    oe, os_ = p["overhang_end"], p["overhang_side"]
    # front view
    ox, oy = 30 + oe * sc, 48 + p["height"] * sc
    svg.text(30, 34, "FRONT VIEW", 3, "start", "t b")
    draw_view(svg, geo, "front", ox, oy, sc)
    svg.line(ox - oe * sc - 3, oy, ox + (geo["Lf"] + oe) * sc + 3, oy, "thin")
    svg.dim_h(ox - oe * sc, ox + (geo["Lf"] + oe) * sc, oy, 8, p["length"], "length")
    svg.dim_h(ox - oe * sc, ox, oy - p["height"] * sc, -5, oe, "overhang_end")
    svg.dim_v(oy - p["height"] * sc, oy, ox - oe * sc, -6, p["height"], "height")
    svg.dim_v(oy - geo["z"]["lower_top"] * sc, oy, ox + (geo["Lf"] + oe) * sc, 6, geo["z"]["lower_top"], "lower_rail_top")
    svg.dim_v(oy - geo["leg_length"] * sc, oy, ox + (geo["Lf"] + oe) * sc, 14, geo["leg_length"], "leg_length")
    # end view
    ex = ox + (geo["Lf"] + oe) * sc + 35 + os_ * sc
    svg.text(ex - os_ * sc, 34, "END VIEW (from the right)", 3, "start", "t b")
    draw_view(svg, geo, "end", ex, oy, sc)
    svg.line(ex - os_ * sc - 3, oy, ex + (geo["Df"] + os_) * sc + 3, oy, "thin")
    svg.dim_h(ex - os_ * sc, ex + (geo["Df"] + os_) * sc, oy, 8, p["width"], "width")
    svg.dim_h(ex - os_ * sc, ex, oy - p["height"] * sc, -5, os_, "overhang_side")
    svg.text(ex, oy + 16, "front", 2.5, "start")
    # plan
    py = oy + 30 + (geo["Df"] + os_) * sc
    svg.text(30, oy + 24, "PLAN (top shown dashed outline, removed)", 3, "start", "t b")
    draw_view(svg, geo, "plan", ox, py, sc, only={"P02", "P03", "P04", "P05", "P06", "P07"})
    svg.rect(ox - oe * sc, py - (geo["Df"] + os_) * sc, p["length"] * sc, p["width"] * sc, "hid")
    svg.dim_h(ox, ox + geo["Lf"] * sc, py, 6, geo["Lf"], "frame_length")
    svg.dim_v(py - geo["Df"] * sc, py, ox + (geo["Lf"] + oe) * sc, 8, geo["Df"], "frame_width")
    svg.text(ox + geo["Lf"] * sc / 2, py + 14, "front", 2.5)
    # iso
    ix = max(ex + (geo["Df"] + os_) * sc + 40, 300)
    svg.text(ix - 30, 34, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, ix - 30, 44, 400 - (ix - 30), 100)
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    # parts legend
    ly = 160
    svg.text(260, ly, "PARTS", 3, "start", "t b")
    for i, pt in enumerate(geo["parts"]):
        svg.text(260, ly + 6 + i * 5, "%s  %s  x%d  %s x %s x %s" % (
            pt["id"], pt["name"], pt["qty"], fmt(pt["length"]), fmt(pt["width"]), fmt(pt["thickness"])), 2.6, "start")
    svg.text(260, ly + 6 + len(geo["parts"]) * 5 + 3, "Fasteners and joints: WB-003. Cutting: WB-004.", 2.6, "start")
    svg.text(260, ly + 6 + len(geo["parts"]) * 5 + 8, "Braces at the back and both ends; the front is open.", 2.6, "start")
    return svg.render(dict(meta, sheet="WB-001"))


def _brace_outline(b, h):
    """The brace in its own coordinates: long edges horizontal, ends leaning right."""
    off = h * math.tan(b["angle"])
    return off, [(0, 0), (b["length"], 0), (b["length"] + off, h), (off, h)]


def drawing_parts(geo, meta):
    p = geo["p"]
    t, h = FIXED_SECTION
    svg = Svg(420, 297, "WB-002 Parts")
    sheet_frame(svg, geo, "WB-002", "Parts", "1:10", "2 of 4")
    sc = 0.1
    y = 40
    holes = {"P04": [(e, z) for e in (LONG_E, part_of(geo, "P04")["length"] - LONG_E) for z in RAIL_Z],
             "P05": [(e, z) for e in (SHORT_E, part_of(geo, "P05")["length"] - SHORT_E) for z in RAIL_Z]}
    notes = {"P03": "No holes before laminating (WB-003 E).",
             "P04": "Outer face: 2 holes at each end, %s mm from the end, %s and %s mm below the top edge." % (
                 fmt(LONG_E), fmt(RAIL_Z[0]), fmt(RAIL_Z[1])),
             "P05": "Outer face: 2 holes at each end, %s mm from the end, %s and %s mm below the top edge." % (
                 fmt(SHORT_E), fmt(RAIL_Z[0]), fmt(RAIL_Z[1]))}
    for pid in ("P03", "P04", "P05"):
        pt = part_of(geo, pid)
        svg.text(30, y - 3, "%s %s: qty %d, C24 45 x 95, length %s" % (pid, pt["name"], pt["qty"], fmt(pt["length"])),
                 3, "start", "t b")
        svg.rect(30, y, pt["length"] * sc, pt["width"] * sc, "timber")
        for (u, v) in holes.get(pid, []):
            svg.circle(30 + u * sc, y + v * sc, 0.5)
        svg.dim_h(30, 30 + pt["length"] * sc, y + pt["width"] * sc, 6, pt["length"], pid + ".length")
        svg.dim_v(y, y + pt["width"] * sc, 30 + pt["length"] * sc, 5, pt["width"], pid + ".width")
        svg.text(30, y + pt["width"] * sc + 11, notes[pid], 2.3, "start")
        y += 30
    # braces, right column
    x2, y2 = 225, 40
    for pid, b in (("P06", geo["brace_back"]), ("P07", geo["brace_end"])):
        pt = part_of(geo, pid)
        off, poly = _brace_outline(b, h)
        svg.text(x2, y2 - 3, "%s %s: qty %d, C24 45 x 95; ends parallel, %s deg to the long edges" % (
            pid, pt["name"], pt["qty"], fmt(round(90 - math.degrees(b["angle"]), 1))), 2.8, "start", "t b")
        svg.poly([(x2 + u * sc, y2 + (h - v) * sc) for u, v in poly], "brace")
        for u0 in (off / 2 + b["along"], off / 2 + b["length"] - b["along"]):
            for dv in (-BRACE_S / 2, BRACE_S / 2):
                svg.circle(x2 + u0 * sc, y2 + (h / 2 + dv) * sc, 0.5)
        svg.dim_h(x2, x2 + b["length"] * sc, y2 + h * sc, 5, pt["length"], pid + ".length")
        svg.dims[pid + ".width"] = fmt(pt["width"])
        svg.dims[pid + ".angle"] = fmt(round(90 - math.degrees(b["angle"]), 1))
        svg.text(x2, y2 + h * sc + 10, "Length on each long edge. Stock %s mm. 2 holes at each end, %s mm either side of the" % (
            fmt(pt["stock_length"]), fmt(BRACE_S / 2)), 2.3, "start")
        svg.text(x2, y2 + h * sc + 14, "centreline, %s mm along it from the end cut. Seen from outside the bench, it rises to the left." % (
            fmt(round(b["along"]))), 2.3, "start")
        y2 += 34
    # top plan with screw holes
    top = part_of(geo, "P01")
    oe, os_ = p["overhang_end"], p["overhang_side"]
    tx, ty = 30, y + 8
    svg.text(tx, ty - 4, "P01 Top: qty 1, birch plywood 18, %s x %s. Holes: 5 mm screws, countersunk." % (
        fmt(top["length"]), fmt(top["width"])), 3, "start", "t b")
    svg.rect(tx, ty, top["length"] * sc, top["width"] * sc, "ply")
    for (x, yy) in geo["top_screws"]:
        svg.circle(tx + (x + oe) * sc, ty + (geo["Df"] - yy + os_) * sc, 0.6)
    svg.dim_h(tx, tx + top["length"] * sc, ty + top["width"] * sc, 6, top["length"], "P01.length")
    svg.dim_v(ty, ty + top["width"] * sc, tx + top["length"] * sc, 5, top["width"], "P01.width")
    svg.text(tx + top["length"] * sc / 2, ty + top["width"] * sc / 2, "%d holes on the rail centrelines" % len(geo["top_screws"]), 2.6)
    # shelf
    sh = part_of(geo, "P02")
    nx, ny = geo["notch"]
    sx0 = tx + top["length"] * sc + 30
    svg.text(sx0, ty - 4, "P02 Shelf: qty %d, birch plywood 18" % sh["qty"], 3, "start", "t b")
    Lf, Df = geo["Lf"], geo["Df"]
    pts = [(nx, 0), (Lf - nx, 0), (Lf - nx, ny), (Lf, ny), (Lf, Df - ny), (Lf - nx, Df - ny), (Lf - nx, Df),
           (nx, Df), (nx, Df - ny), (0, Df - ny), (0, ny), (nx, ny)]
    svg.poly([(sx0 + a * sc, ty + (Df - b) * sc) for a, b in pts], "ply")
    for (x, yy) in geo["shelf_screws"]:
        svg.circle(sx0 + x * sc, ty + (Df - yy) * sc, 0.6)
    svg.dim_h(sx0, sx0 + Lf * sc, ty + Df * sc, 6, Lf, "P02.length")
    svg.dim_v(ty, ty + Df * sc, sx0 + Lf * sc, 5, Df, "P02.width")
    svg.dim_h(sx0, sx0 + nx * sc, ty + Df * sc, 14, nx, "P02.notch_x")
    svg.dim_v(ty + (Df - ny) * sc, ty + Df * sc, sx0, -4, ny, "P02.notch_y")
    svg.text(sx0 + Lf * sc / 2, ty + Df * sc / 2, "%d holes" % len(geo["shelf_screws"]), 2.6)
    svg.text(30, 262, "Hole coordinates for marking or CNC: design/cad/panels.dxf. Face grain of P01 along its length.", 2.6, "start")
    return svg.render(dict(meta, sheet="WB-002"))


def drawing_joints(geo, meta):
    raw = geo["raw"]
    fx = raw["fixing"]
    svg = Svg(420, 297, "WB-003 Joints and fixings")
    sheet_frame(svg, geo, "WB-003", "Joints and fixings", "1:2.5 (A, B), 1:10 (C, D)", "3 of 4")
    sc = 0.4
    t, h = FIXED_SECTION
    # A: long rail on the leg's front face, seen from the front
    x0, y0 = 30, 52
    svg.text(x0, y0 - 18, "A  Long rail P04 to leg, seen from the front", 3, "start", "t b")
    svg.rect(x0 + t * sc, y0 - 10, geo["leg_x"] * sc, 75, "hid")
    svg.rect(x0 + t * sc, y0, 150 * sc, h * sc, "timber")
    svg.rect(x0, y0, t * sc, h * sc, "timber")
    svg.text(x0 + (t + 75) * sc, y0 + h * sc + 4, "P04 (its end is covered by P05, left)", 2.4)
    for dz in RAIL_Z:
        svg.circle(x0 + (t + LONG_E) * sc, y0 + dz * sc, 2.5 * sc)
    svg.dim_h(x0 + t * sc, x0 + (t + LONG_E) * sc, y0, -4, LONG_E, "joint_long.e")
    svg.dim_v(y0, y0 + RAIL_Z[0] * sc, x0, -4, RAIL_Z[0], "joint.r1")
    svg.dim_v(y0, y0 + RAIL_Z[1] * sc, x0, -12, RAIL_Z[1], "joint.r2")
    svg.text(x0, y0 + h * sc + 12, "Leg outline dashed. 1 column, from the rail end and the rail top.", 2.4, "start")
    # B: short rail on the leg's end face, seen from the end
    x1 = 120
    svg.text(x1, y0 - 18, "B  Short rail P05 to leg, seen from the end", 3, "start", "t b")
    svg.rect(x1 + t * sc, y0 - 10, geo["leg_y"] * sc, 75, "hid")
    svg.line(x1 + 2 * t * sc, y0 - 10, x1 + 2 * t * sc, y0 + 65, "hid")
    svg.rect(x1, y0, 160 * sc, h * sc, "timber")
    for dz in RAIL_Z:
        svg.circle(x1 + SHORT_E * sc, y0 + dz * sc, 2.5 * sc)
    svg.dim_h(x1, x1 + SHORT_E * sc, y0, -4, SHORT_E, "joint_short.e")
    svg.text(x1, y0 + h * sc + 12, "From the rail end (the frame's front or back face).", 2.4, "start")
    svg.text(x1, y0 + h * sc + 16, "Leg and its glue line dashed.", 2.4, "start")
    # C: back frame from behind; D: end frame from outside
    s2 = 0.1
    zt = geo["leg_length"]
    cx, cy = 215, 46 + zt * s2
    svg.text(cx, 34, "C  Back frame, seen from behind", 3, "start", "t b")
    back = {"P03:2", "P03:3", "P03:6", "P03:7", "P04:1", "P04:3", "P05", "P06"}
    draw_view(svg, geo, "back", cx, cy, s2, only=back)
    Lf, Df = geo["Lf"], geo["Df"]
    for s in geo["screws"]:
        if s[6] == "back brace to leg" or (s[6] == "long rail to leg" and s[2] == Df):
            svg.circle(cx + (Lf - s[1]) * s2, cy - s[3] * s2, 0.6)
    svg.line(cx - 3, cy, cx + Lf * s2 + 3, cy, "thin")
    b = geo["brace_back"]
    svg.dims["brace_back.mark_low"] = fmt(round(b["mark_low"]))
    svg.dims["brace_back.mark_high"] = fmt(round(b["mark_high"]))
    dx = 345
    svg.text(dx, 34, "D  End frame, seen from outside", 3, "start", "t b")
    end = {"P03:4", "P03:5", "P03:6", "P03:7", "P05:1", "P05:3", "P07:1"}
    draw_view(svg, geo, "end", dx, cy, s2, only=end)
    for s in geo["screws"]:
        if s[1] == Lf and s[6] in ("end brace to leg", "short rail to leg"):
            svg.circle(dx + s[2] * s2, cy - s[3] * s2, 0.6)
    svg.line(dx - 3, cy, dx + Df * s2 + 3, cy, "thin")
    svg.text(cx, cy + 6, "Screws shown red. Seen from outside, every brace rises to the left.", 2.4, "start")
    # notes
    ny0 = 150
    be, bb = geo["brace_end"], geo["brace_back"]
    n90 = count(geo, "S5x90")
    notes = [
        "Rail joints and brace ends: structural screws HBS 5 x 90 with an ETA (%d in all), %s mm pilot through the rail or brace, 45 mm into the leg." % (
            n90, fmt(fx["pilot_hole_structural_screw"])),
        "A  Long rail P04 to leg: 2 screws, 1 column %s mm from the rail end, %s and %s mm below the rail top. Same at the upper and lower rails, all 4 legs." % (
            fmt(LONG_E), fmt(RAIL_Z[0]), fmt(RAIL_Z[1])),
        "B  Short rail P05 to leg: 2 screws, 1 column %s mm from the rail end, %s and %s mm below the rail top." % (
            fmt(SHORT_E), fmt(RAIL_Z[0]), fmt(RAIL_Z[1])),
        "C  Back brace P06 and D end braces P07: 2 screws at each end, %s mm either side of the brace's centreline, on the leg's centreline." % fmt(BRACE_S / 2),
        "   Brace ends flush with the frame's outer faces; lower corner %s mm above the lower rail's top, upper corner against the upper rail." % fmt(
            raw["controlled"]["top_thickness"]),
        "   Lower edge crosses the leg's outer edge %s mm (back) and %s mm (ends) above the floor; upper edge crosses it at %s and %s mm." % (
            fmt(round(bb["mark_low"])), fmt(round(be["mark_low"])), fmt(round(bb["mark_high"])), fmt(round(be["mark_high"]))),
        "E  Leg lamination: two P03 glued face to face with D3 PVA, then %d screws 5 x 70 per leg (2 rows of %d, 4 legs, %d in all) from the inner face," % (
            fx["lamination_screws_per_leg"], fx["lamination_screws_per_leg"] // 2, 4 * fx["lamination_screws_per_leg"]),
        "   25 mm from each edge, at heights clear of the rail and brace screws: %s mm above the floor." % lam_heights(geo),
        "F  Top and shelf: screws 5 x 45 on the rail centrelines at no more than %s mm, %s mm pilot, heads 1 to 2 mm below the surface." % (
            fmt(fx["panel_screw_spacing_max"]), fmt(fx["pilot_hole_panel_screw"])),
        "Screw counts: HBS 5 x 90: %d; 5 x 70: %d; 5 x 45: %d (see materials/bom.csv)." % (
            n90, count(geo, "S5x70"), count(geo, "S5x45")),
        "Spacings, edge and end distances meet EN 1995-1-1 Table 8.2 for the force at each joint (results.md, Screw set-out); the build refuses a set-out that does not.",
        "No moment joints: the braces take the racking, so the front stays open for the shelf.",
    ]
    for i, n in enumerate(notes):
        svg.text(30, ny0 + i * 6.5, n, 2.6, "start")
    for item in ("S5x90", "S5x70", "S5x45"):
        svg.dims["screw_count." + item] = str(count(geo, item))
    for name, n in sorted(geo["joints"].items()):
        svg.dims["joint." + name] = str(n)
    return svg.render(dict(meta, sheet="WB-003"))


def drawing_cutting(geo, meta, boards, layout):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "WB-004 Cutting plans")
    sheet_frame(svg, geo, "WB-004", "Cutting plans", "1:20 (timber), 1:15 (sheet)", "4 of 4")
    sc = 0.05
    y = 40
    svg.text(30, y - 6, "Timber 45 x 95 C24, stock length %s mm: %d lengths (kerf %s, %s mm trimmed from each end)" % (
        fmt(s["timber_length"]), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 3, "start", "t b")
    for i, b in enumerate(boards):
        yy = y + i * 14
        svg.text(26, yy + 3.5, str(i + 1), 2.8, "end")
        svg.rect(30, yy, s["timber_length"] * sc, 95 * sc, "part")
        x = 30 + s["end_trim"] * sc
        for ln, pid in b["pieces"]:
            svg.rect(x, yy, ln * sc, 95 * sc, "timber")
            svg.text(x + ln * sc / 2, yy + 3.6, "%s %s" % (pid, fmt(ln)), 2.4)
            x += (ln + s["kerf"]) * sc
    yb = y + len(boards) * 14
    svg.text(30, yb, "P06 and P07: stock lengths shown; cut the parallel angled ends to WB-002, or mark them from the assembled frame (instructions step 7).", 2.4, "start")
    sc2 = 1 / 15.0
    sx, sy = s["sheet"]
    y2 = yb + 14
    for si, sheet in enumerate(layout):
        x0 = 30 + si * (sx * sc2 + 20)
        svg.text(x0, y2 - 4, "Plywood sheet %d: %s x %s x 18" % (si + 1, sx, sy), 3, "start", "t b")
        svg.rect(x0, y2, sx * sc2, sy * sc2, "part")
        for pid, px, py, w, hh in sheet:
            svg.rect(x0 + px * sc2, y2 + py * sc2, w * sc2, hh * sc2, "ply")
            svg.text(x0 + (px + w / 2) * sc2, y2 + (py + hh / 2) * sc2, "%s %s x %s" % (pid, fmt(w), fmt(hh)), 2.6)
        if si == 0:
            svg.text(x0, y2 + sy * sc2 + 5, "Cut P02's corner notches after cutting it out (WB-002). %s mm trimmed from each sheet edge." % fmt(
                s["sheet_edge_trim"]), 2.4, "start")
    return svg.render(dict(meta, sheet="WB-004"))


def nameplate(geo, meta):
    raw, d = geo["raw"], geo["duty"]
    st = geo["stability"]
    svg = Svg(120, 70, "%s nameplate" % raw["id"])
    svg.rect(2, 2, 116, 66, "frame")
    svg.text(6, 11, "%s revision %s" % (raw["id"], raw["revision"]), 5, "start", "t b")
    svg.text(6, 17, "Workshop bench", 3.2, "start")
    svg.text(6, 25, "Rated load: %s kg spread over the top, %s kg at any point." % (
        d["distributed_load_kg"], d["point_load_kg"]), 2.5, "start")
    svg.text(6, 29.5, "Not a step, ladder or seat.", 2.5, "start")
    svg.text(6, 34, "Push at the top, empty: at most %.0f N across, %.0f N along." % (
        st["width"]["operating_limit_N"], st["length"]["operating_limit_N"]), 2.5, "start")
    svg.text(6, 40, "Licence: CERN-OHL-S-2.0. Applied Commons.", 2.5, "start")
    svg.text(6, 46, "Maker: ______________________", 2.8, "start")
    svg.text(6, 52, "Build date: __________________", 2.8, "start")
    svg.text(6, 59, PACK_URL % raw["id"].lower(), 2.3, "start")
    svg.text(6, 64, status_text("nameplate"), 2.3, "start", "warn")
    return svg.render(dict(meta, figure="nameplate"))


FRONT_LEGS = {"P03:0", "P03:1", "P03:4", "P03:5"}
BACK_LEGS = {"P03:2", "P03:3", "P03:6", "P03:7"}
FRONT_FRAME = FRONT_LEGS | {"P04:0", "P04:2"}
BACK_FRAME = BACK_LEGS | {"P04:1", "P04:3"}
STEPS = [
    ("Laminate four legs", {"P03"}, {"P03"}),
    ("Front frame: two legs and two long rails", FRONT_FRAME, {"P04:0", "P04:2"}),
    ("Back frame: the same", BACK_FRAME, {"P04:1", "P04:3"}),
    ("Shelf on the back frame's lower rail, front frame brought up", FRONT_FRAME | BACK_FRAME | {"P02"}, {"P02"}),
    ("Join the frames with the short rails", {"P02", "P03", "P04", "P05"}, {"P05"}),
    ("Fit the braces: back and both ends", {"P02", "P03", "P04", "P05", "P06", "P07"}, {"P06", "P07"}),
    ("Fit the top", None, {"P01"}),
]


def step_figure(geo, meta, i):
    title, only, new = STEPS[i]
    svg = Svg(160, 120, "Step %d: %s" % (i + 1, title))
    svg.text(5, 8, "Step %d: %s" % (i + 1, title), 4, "start", "t b")
    svg.text(5, 115, "New parts shaded orange. %s revision %s, %s." % (geo["raw"]["id"], geo["raw"]["revision"], status_text("step")), 3, "start")
    sc, ox, oy = iso_fit(geo, 10, 14, 140, 92)
    draw_iso(svg, geo, ox, oy, sc, only=only, new=new)
    return svg.render(dict(meta, figure="step-%d" % (i + 1)))


# ---------------------------------------------------------------------- CAD

def stl(geo):
    out = ["solid ac_bp_wb"]
    for pt in geo["parts"]:
        for s in pt["solids"]:
            for f, n in _faces(s):
                for k in range(1, len(f) - 1):
                    out.append("facet normal %.4f %.4f %.4f" % n)
                    out.append("outer loop")
                    for v in (f[0], f[k], f[k + 1]):
                        out.append("vertex %.1f %.1f %.1f" % v)
                    out.append("endloop")
                    out.append("endfacet")
    out.append("endsolid ac_bp_wb")
    return "\n".join(out) + "\n"


def scad(geo):
    p = geo["p"]
    return """// SPDX-License-Identifier: CERN-OHL-S-2.0
// %s revision %s: %s. Generated by tools/build.py from design/parameters.json.
// Editable: change the values below to explore a variant in OpenSCAD, but a
// variant becomes part of the pack only through design/parameters.json and a
// rebuild, which also updates the drawings, cut list, BOM, calculations and instructions.
L = %s; W = %s; H = %s;          // overall length, width, height
oe = %s; os = %s;                // top overhang at the ends and the sides
tt = %s;                          // top and shelf thickness
t = 45; h = 95;                   // timber section (fixed in revision B)
zl = %s;                          // top of the lower rails above the floor
Lf = L - 2*oe; Df = W - 2*os; ll = H - tt;
lx = h; ly = 2*t; nx = t + lx; ny = t + ly;
zb = zl + tt; zt = ll - h;        // braces: from the shelf's top to the upper rails' underside
module box(a, b) { translate(a) cube([b[0]-a[0], b[1]-a[1], b[2]-a[2]]); }
function ang(s) = acos(h / sqrt((zt-zb)*(zt-zb) + s*s)) - atan2(s, zt-zb);
function band(s) = let(a = ang(s)) [[0, zb], [s, zb + s*tan(a)], [s, zt], [0, zb + h/cos(a)]];
module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }
module py(a0, a1, pts) { translate([0, a1, 0]) rotate([90, 0, 0]) linear_extrude(a1 - a0) polygon(pts); }
// P01 top
color("BurlyWood") box([-oe, -os, ll], [Lf+oe, Df+os, H]);
// P02 shelf with corner notches
color("BurlyWood") difference() {
  box([0, 0, zl], [Lf, Df, zl+tt]);
  for (x = [0, Lf-nx]) for (y = [0, Df-ny]) translate([x, y, zl-1]) cube([nx, ny, tt+2]);
}
// P03 legs, two laminae each
color("Wheat") for (x = [t, Lf-t-lx]) for (y = [t, Df-t-ly]) for (k = [0, 1])
  box([x, y+k*t, 0], [x+lx, y+(k+1)*t, ll]);
// P04 long rails and P05 short rails, upper and lower
color("Tan") for (z = [ll-h, zl-h]) {
  for (y = [0, Df-t]) box([t, y, z], [Lf-t, y+t, z+h]);
  for (x = [0, Lf-t]) box([x, 0, z], [x+t, Df, z+h]);
}
// P06 back brace; P07 end braces (the right one rises toward the front)
color("Peru") py(Df-t, Df, band(Lf));
color("Sienna") px(0, t, band(Df));
color("Sienna") px(Lf-t, Lf, [for (q = band(Df)) [Df - q[0], q[1]]]);
""" % (geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"], fmt(p["length"]), fmt(p["width"]),
       fmt(p["height"]), fmt(p["overhang_end"]), fmt(p["overhang_side"]), fmt(p["top_thickness"]),
       fmt(p["lower_rail_top"]))


def dxf(geo):
    """DXF R12: P01 and P02 outlines with screw-hole centres, side by side."""
    out = ["0", "SECTION", "2", "ENTITIES"]

    def line(a, b, layer):
        out.extend(["0", "LINE", "8", layer, "10", "%.1f" % a[0], "20", "%.1f" % a[1], "30", "0.0",
                    "11", "%.1f" % b[0], "21", "%.1f" % b[1], "31", "0.0"])

    def circle(c, r, layer):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.1f" % c[0], "20", "%.1f" % c[1], "30", "0.0", "40", "%.1f" % r])

    def text(c, s, layer):
        out.extend(["0", "TEXT", "8", layer, "10", "%.1f" % c[0], "20", "%.1f" % c[1], "30", "0.0", "40", "20.0", "1", s])

    def outline(pts, layer):
        for i in range(len(pts)):
            line(pts[i], pts[(i + 1) % len(pts)], layer)
    p = geo["p"]
    oe, os_ = p["overhang_end"], p["overhang_side"]
    L, W = p["length"], p["width"]
    outline([(0, 0), (L, 0), (L, W), (0, W)], "P01_OUTLINE")
    for (x, y) in geo["top_screws"]:
        circle((x + oe, y + os_), 2.5, "P01_HOLES")
    text((10, W + 20), "P01 TOP 18 MM BIRCH PLY", "TEXT")
    ox = L + 100
    Lf, Df = geo["Lf"], geo["Df"]
    nx, ny = geo["notch"]
    pts = [(nx, 0), (Lf - nx, 0), (Lf - nx, ny), (Lf, ny), (Lf, Df - ny), (Lf - nx, Df - ny), (Lf - nx, Df),
           (nx, Df), (nx, Df - ny), (0, Df - ny), (0, ny), (nx, ny)]
    outline([(ox + a, b) for a, b in pts], "P02_OUTLINE")
    for (x, y) in geo["shelf_screws"]:
        circle((ox + x, y), 2.5, "P02_HOLES")
    text((ox + 10, Df + 20), "P02 SHELF 18 MM BIRCH PLY", "TEXT")
    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"


# --------------------------------------------------------------- documents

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
    lines = ["# Calculation results: %s revision %s" % (geo["raw"]["id"], geo["raw"]["revision"]), "",
             "Generated by tools/build.py with engineering/calculations/calc.py and the AC calculation library version %s" % res["library"],
             "(engineering/calculations/accalc/). Digital checks only: they predict, they do not prove. Physical tests are in",
             "commissioning/acceptance-tests.md.", "",
             "Self-weight %s kg. Duty: %s kg distributed, %s kg on a %s mm patch, %s N horizontal along the length, %s N across the width." % (
                 fmt(round(geo["mass_kg"], 1)), geo["duty"]["distributed_load_kg"], geo["duty"]["point_load_kg"],
                 geo["duty"]["point_load_patch"], geo["duty"]["horizontal_force_length_N"],
                 geo["duty"]["horizontal_force_width_N"]), "",
             "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |",
             "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (
            c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"],
            "pass" if c["pass"] else "**FAIL**", c["notes"]))
    st, rk = res["stability"], res["racking"]
    bb, be = geo["brace_back"], geo["brace_end"]
    lines += ["", "## Racking", "",
              "Braces: back %s deg, ends %s deg to the horizontal. Design horizontal force: %.0f N on the back frame, %.0f N on an end frame." % (
                  fmt(round(math.degrees(bb["angle"]), 1)), fmt(round(math.degrees(be["angle"]), 1)),
                  rk["back_frame_N"], rk["end_frame_N"]),
              "", "## Stability", "",
              "EN 527-2:2016 requires that %.0f N down on the edge does not tip the table. The empty bench tips at %.0f N with the load at the very edge." % (
                  geo["duty"]["edge_vertical_force_N"], st["edge_point_N"]),
              "Pushed at the top, the empty bench tips at %.0f N across its width and %.0f N along its length. The limits of use are %.0f N across and %.0f N along (tipping force divided by %s)." % (
                  st["width"]["tipping_force_N"], st["length"]["tipping_force_N"],
                  st["width"]["operating_limit_N"], st["length"]["operating_limit_N"], geo["duty"]["tipping_safety_factor"]),
              "Self-weight %.1f kg. The centre of mass of the modelled parts lies %.0f mm inside the tipping edge across the width and %.0f mm along the length; the edge load acts %.0f mm outside the edge." % (
                  geo["mass_kg"], geo["tip_arm_width"], geo["tip_arm_length"], geo["edge_arm"]),
              "", "## Predictions to check in commissioning", "",
              "- Top, centre of the distributed load: %.2f mm" % res["predictions"]["top_udl_deflection_mm"],
              "- Top, point load at mid-depth: %.2f mm" % res["predictions"]["top_point_deflection_mm"],
              "- Long rail, point load at midspan: %.2f mm" % res["predictions"]["long_rail_point_deflection_mm"],
              "- Short rail, point load at midspan: %.2f mm" % res["predictions"]["short_rail_point_deflection_mm"],
              "- Sway of the top under %s N along the length: about %.1f mm (screw slip at K_ser, EN 1995-1-1 Table 7.1; hole clearance adds to it)" % (
                  geo["duty"]["horizontal_force_length_N"], res["predictions"]["sway_length_mm"]),
              "", "## Screw capacity", "",
              "HBS 5 x 90, single shear, 45 mm into 45 mm: f_h,k %.1f N/mm2, M_y,k %.0f Nmm, F_v,Rk %.0f N (mode %s), F_v,Rd %.0f N." % (
                  res["screw"]["fh"], res["screw"]["My"], res["screw"]["FvRk"], res["screw"]["mode"], res["screw"]["FvRd"]),
              "Top screws 5 x 45 (effective diameter %.1f mm), 17.1 mm plywood on the rail: F_v,Rk %.0f N (mode %s), F_v,Rd %.0f N." % (
                  res["panel_screw"]["d_ef"], res["panel_screw"]["FvRk"], res["panel_screw"]["mode"], res["panel_screw"]["FvRd"]),
              "", "## Screw set-out", "",
              "EN 1995-1-1 Table 8.2, predrilled, d = %s mm. tools/build.py refuses a geometry that breaks any line." % fmt(D_NOM), "",
              "| Distance | Value mm | Minimum mm | Basis |", "|---|---:|---:|---|"]
    for name, v, need, basis in geo["setout"]:
        lines.append("| %s | %s | %s | %s |" % (name, fmt(round(v, 1)), fmt(round(need, 1)), basis))
    lines += ["", "## Assumptions", ""]
    lines += ["- " + a for a in res["assumptions"]]
    lines += ["", "## Result", "",
              ("All strength, stiffness and stability checks pass." if res["all_pass"] else
               "All strength and stiffness checks pass; **the stability check fails: the design must change before release.**") if res["strength_pass"] else
              "**At least one strength or stiffness check fails: the design must change before release.**", ""]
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
    doc("Licence", "LICENSE.md", "licence")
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
            "<div class=\"banner\" role=\"alert\">" + status_text("banner").replace("%", "%%") + "See the review and release status below.</div>\n<nav>%s</nav>\n"
            "<section id=\"summary\">%s</section>\n%s\n"
            "<p>Offline copy: this file needs no network. Editable sources are in the pack folder; file hashes are in manifest.json.</p>"
            "</body></html>\n") % (raw["id"], raw["revision"], html.escape(raw["title"]), css, nav,
                                    md_to_html(files["README.md"]), "\n".join(sec))


def summary_line(s):
    if s["complete"]:
        return "Total %s EUR (%s, prices checked %s)." % (money(s["known_total_eur"]), s["region"], s["price_date"])
    return ("Total unknown: %s EUR for the priced lines, plus %d line(s) without a price (%s). %s, prices checked %s." % (
        money(s["known_total_eur"]), len(s["unknown_items"]), ", ".join(s["unknown_items"]), s["region"], s["price_date"]))


def okh(geo, bsum):
    raw, d, p = geo["raw"], geo["duty"], geo["p"]
    q = lambda s: '"%s"' % s.replace('"', "'")  # noqa: E731
    lines = [
        "# Open Know-How manifest (IoPA OKH v1). Generated by tools/build.py; do not edit.",
        "okhv: %s" % q("1.0"),
        "name: %s" % q(raw["title"]),
        "repo: %s" % q("https://github.com/karlsullivan/Applied-Commons/tree/main/packs/%s/%s" % (raw["id"], raw["revision"])),
        "version: %s" % q(raw["revision"]),
        "development-stage: %s" % q("draft, not build-ready"),
        "license:",
        "  hardware: %s" % q("CERN-OHL-S-2.0"),
        "  documentation: %s" % q("CC-BY-SA-4.0"),
        "licensor: %s" % q("Applied Commons"),
        "documentation-language: %s" % q("en"),
        "function: %s" % q("General-purpose workshop bench: carries %s kg spread over a %s x %s mm top, %s mm high, "
                           "with a shelf; braced frame of 45 x 95 timber, plywood top." % (
                               d["distributed_load_kg"], fmt(p["length"]), fmt(p["width"]), fmt(p["height"]))),
        "keywords: [%s]" % ", ".join(q(k) for k in ("workbench", "workshop", "timber", "plywood")),
        "bom: %s" % q("materials/bom.csv"),
        "manufacturing-instructions: %s" % q("construction/instructions.md"),
        "user-manual: %s" % q("operation/operating-guide.md"),
        "design-files: [%s]" % ", ".join(q(f) for f in ("design/cad/workbench.scad", "design/cad/workbench.stl",
                                                         "design/cad/panels.dxf", "design/parameters.json")),
        "standard-compliance: [%s]" % ", ".join(q(s) for s in STANDARDS + ["EN 527-2:2016 4.3 (stability, by calculation)"]),
        "outer-dimensions-mm: %s" % q("%s x %s x %s" % (fmt(p["length"]), fmt(p["width"]), fmt(p["height"]))),
        "cost-eur: %s" % q(summary_line(bsum)),
    ]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------- build

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_calc(pack):
    spec = importlib.util.spec_from_file_location("ac_wb_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def vendored(pack):
    base = os.path.join(pack, *LIBRARY_DIR.split("/"))
    return sorted("%s/%s" % (LIBRARY_DIR, f) for f in os.listdir(base) if f.endswith(".py"))


def build(pack):
    raw = load_parameters(pack)
    geo = geometry(raw)
    geo["param_hash"] = sha256(read(pack, "design/parameters.json").encode())[:12]
    calc = load_calc(pack)
    res = calc.run(geo)
    geo["stability"] = res["stability"]
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, boards, layout = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, boards, layout)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {}
    files["materials/cut-list.csv"] = write_csv(None, cuts, CUT_FIELDS)
    files["materials/stock-plan.csv"] = write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts", "used_mm",
                                                                     "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    files["design/drawings/WB-001-general-arrangement.svg"] = drawing_ga(geo, meta)
    files["design/drawings/WB-002-parts.svg"] = drawing_parts(geo, meta)
    files["design/drawings/WB-003-joints.svg"] = drawing_joints(geo, meta)
    files["design/drawings/WB-004-cutting-plans.svg"] = drawing_cutting(geo, meta, boards, layout)
    files["design/drawings/nameplate.svg"] = nameplate(geo, meta)
    for i in range(N_STEPS):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i)
    files["design/cad/workbench.stl"] = stl(geo)
    files["design/cad/workbench.scad"] = scad(geo)
    files["design/cad/panels.dxf"] = dxf(geo)
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"],
          "calc_library": res["library"],
          "mass_kg": round(geo["mass_kg"], 2), "all_pass": res["all_pass"], "strength_pass": res["strength_pass"],
          "checks": [dict(c, action=round(c["action"], 3), resistance=round(c["resistance"], 3),
                          utilisation=round(c["utilisation"], 3)) for c in res["checks"]],
          "predictions": {k: round(v, 3) for k, v in res["predictions"].items()},
          "racking": {k: round(v, 1) for k, v in res["racking"].items()},
          "stability": {k: ({kk: round(vv, 1) for kk, vv in v.items()} if isinstance(v, dict) else round(v, 1))
                        for k, v in res["stability"].items()},
          "screw": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in res["screw"].items()},
          "setout": [{"distance": n, "value_mm": round(v, 1), "minimum_mm": round(m, 1), "basis": b}
                     for n, v, m, b in geo["setout"]],
          "assumptions": res["assumptions"]}
    files["engineering/calculations/results.json"] = json.dumps(rj, indent=2, sort_keys=True) + "\n"
    files["engineering/calculations/results.md"] = results_md(geo, res)
    ctx = context(geo, res, cuts, bom_rows, bsum, boards, layout)
    ctx.update(status_readme=status_text("readme"), status_instructions=status_text("instructions"))
    files["construction/instructions.md"] = render_template(pack, "instructions.md.in", ctx)
    files["commissioning/acceptance-tests.md"] = render_template(pack, "acceptance-tests.md.in", ctx)
    files["operation/operating-guide.md"] = render_template(pack, "operating-guide.md.in", ctx)
    files["design-basis.md"] = render_template(pack, "design-basis.md.in", ctx)
    files["README.md"] = render_template(pack, "README.md.in", ctx)
    files["commissioning/test-record.csv"] = test_record(ctx)
    files["okh.yml"] = okh(geo, bsum)
    for rel in AUTHORED:
        if rel.endswith((".md", ".csv")) and rel not in files:
            files[rel] = read(pack, rel)
    files["pack.html"] = pack_html(geo, files, bsum)
    for rel in DERIVED:
        data = files[rel]
        path = os.path.join(pack, rel)
        os.makedirs(os.path.dirname(path) or pack, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)
    manifest = release_status(make_manifest(pack, geo, res, bsum))
    with open(os.path.join(pack, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return geo, res, bsum


def context(geo, res, cuts, bom_rows, bsum, boards, layout):
    p, raw, d = geo["p"], geo["raw"], geo["duty"]
    st = res["stability"]
    part = {r["part"]: r for r in cuts}
    bb, be = geo["brace_back"], geo["brace_end"]
    ctx = {
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "length": fmt(p["length"]), "width": fmt(p["width"]), "height": fmt(p["height"]),
        "overhang_end": fmt(p["overhang_end"]), "overhang_side": fmt(p["overhang_side"]),
        "top_thickness": fmt(p["top_thickness"]), "lower_rail_top": fmt(p["lower_rail_top"]),
        "frame_length": fmt(geo["Lf"]), "frame_width": fmt(geo["Df"]), "leg_length": fmt(geo["leg_length"]),
        "leg_x": fmt(geo["leg_x"]), "leg_y": fmt(geo["leg_y"]),
        "upper_rail_bottom": fmt(geo["z"]["upper_bottom"]), "lower_rail_bottom": fmt(geo["z"]["lower_bottom"]),
        "shelf_clear": fmt(geo["z"]["upper_bottom"] - geo["z"]["lower_top"] - p["top_thickness"]),
        "notch_x": fmt(geo["notch"][0]), "notch_y": fmt(geo["notch"][1]),
        "mass_kg": fmt(round(geo["mass_kg"])),
        "n_boards": len(boards), "stock_length": fmt(raw["stock"]["timber_length"]), "n_sheets": len(layout),
        "kerf": fmt(raw["stock"]["kerf"]),
        "n_s5x90": count(geo, "S5x90"), "n_s5x70": count(geo, "S5x70"), "n_s5x45": count(geo, "S5x45"),
        "n_top_screws": len(geo["top_screws"]), "n_shelf_screws": len(geo["shelf_screws"]),
        "panel_spacing": fmt(raw["fixing"]["panel_screw_spacing_max"]),
        "pilot_struct": fmt(raw["fixing"]["pilot_hole_structural_screw"]),
        "pilot_panel": fmt(raw["fixing"]["pilot_hole_panel_screw"]),
        "lam_heights": lam_heights(geo),
        "long_e": fmt(LONG_E), "short_e": fmt(SHORT_E), "rail_z1": fmt(RAIL_Z[0]), "rail_z2": fmt(RAIL_Z[1]),
        "brace_half": fmt(BRACE_S / 2),
        "back_angle": fmt(round(90 - math.degrees(bb["angle"]), 1)), "end_angle": fmt(round(90 - math.degrees(be["angle"]), 1)),
        "back_along": fmt(round(bb["along"])), "end_along": fmt(round(be["along"])),
        "back_mark_low": fmt(round(bb["mark_low"])), "back_mark_high": fmt(round(bb["mark_high"])),
        "end_mark_low": fmt(round(be["mark_low"])), "end_mark_high": fmt(round(be["mark_high"])),
        "dist_kg": d["distributed_load_kg"], "point_kg": d["point_load_kg"], "patch": d["point_load_patch"],
        "h_length": d["horizontal_force_length_N"], "h_width": d["horizontal_force_width_N"],
        "sf_tip": d["tipping_safety_factor"], "service_class": d["service_class"],
        "tip_width_N": "%.0f" % st["width"]["tipping_force_N"], "tip_length_N": "%.0f" % st["length"]["tipping_force_N"],
        "limit_width_N": "%.0f" % st["width"]["operating_limit_N"], "limit_length_N": "%.0f" % st["length"]["operating_limit_N"],
        "edge_force_N": "%.0f" % d["edge_vertical_force_N"], "edge_force_kg": "%.0f" % (d["edge_vertical_force_N"] / 9.81),
        "edge_point_kg": "%.0f" % (st["edge_point_N"] / 9.81),
        "pred_udl": "%.1f" % res["predictions"]["top_udl_deflection_mm"],
        "pred_point": "%.1f" % res["predictions"]["top_point_deflection_mm"],
        "pred_rail": "%.1f" % res["predictions"]["long_rail_point_deflection_mm"],
        "pred_sway": "%.1f" % res["predictions"]["sway_length_mm"],
        "lim_udl": "%.1f" % (1.5 * res["predictions"]["top_udl_deflection_mm"] + 0.5),
        "lim_point": "%.1f" % (1.5 * res["predictions"]["top_point_deflection_mm"] + 0.5),
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"]),
        "calc_result": "all strength, stiffness and stability checks pass" if res["all_pass"] else "A CHECK FAILS",
        "calc_library": res["library"],
        "cost_line": summary_line(bsum),
        "known_total": money(bsum["known_total_eur"]),
        "unknown_items": ", ".join(bsum["unknown_items"]) or "none",
        "price_date": bsum["price_date"],
        "cut_table": md_table(cuts, ["part", "name", "material", "qty", "length_mm", "width_mm", "thickness_mm", "notes"]),
        "bom_table": md_table(bom_rows, ["line", "item", "description", "purchase_qty", "purchase_unit", "unit_price_eur",
                                         "line_total_eur"]),
    }
    for pid, r in part.items():
        ctx[pid + ".length"] = r["length_mm"]
        ctx[pid + ".qty"] = r["qty"]
    return ctx


TESTS = ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]


def test_record(ctx):
    rows = [{"test": t_, "date": "", "tester": "", "revision": ctx["revision"], "as_built_changes": "",
             "measured": "", "predicted_or_limit": "", "result": "", "notes": ""} for t_ in TESTS]
    pred = {"T3": "<= %s mm" % ctx["lim_udl"], "T4": "<= %s mm" % ctx["lim_point"],
            "T5": "returns within 1 mm; sway about %s mm (calc)" % ctx["pred_sway"],
            "T6": "about %s N (calc); no tip at %s kg on the edge" % (ctx["tip_width_N"], ctx["edge_force_kg"]),
            "T1": "<= 3 mm", "T2": "<= 1 mm"}
    for r in rows:
        r["predicted_or_limit"] = pred.get(r["test"], "")
    return write_csv(None, rows, ["test", "date", "tester", "revision", "as_built_changes", "measured",
                                  "predicted_or_limit", "result", "notes"])


def release_status(man):
    """A released revision has no blockers once its PDF is in the pack: what
    stays open (physical tests, unpriced lines, supplier checks) is listed as
    limitations."""
    if not RELEASE:
        return man
    st = man["status"]
    pdf_missing = isinstance(man["deliverables"].get("printable_pdf"), dict)
    st["limitations"] = [
        ("no physical test evidence yet: run the acceptance tests on the first build and record "
         "them (commissioning/test-record.csv, evidence/)") if b.startswith("no physical test evidence") else b
        for b in st["blockers"]
        if b not in ("no independent review recorded (engineering/review.md)", PDF_BLOCKER)]
    st["blockers"] = [PDF_BLOCKER] if pdf_missing else []
    st["release"] = "draft" if pdf_missing else "released"
    st["build_ready"] = not pdf_missing
    st["released"] = dict(RELEASE)
    return man


def make_manifest(pack, geo, res, bsum):
    raw, p = geo["raw"], geo["p"]
    vend = vendored(pack)
    files = []
    pdf = [PDF] if RELEASE and os.path.isfile(os.path.join(pack, PDF)) else []
    for rel in sorted(AUTHORED + DERIVED + vend + pdf):
        with open(os.path.join(pack, rel), "rb") as f:
            data = f.read()
        role = ("vendored" if rel in vend else "derived" if rel in DERIVED
                else "release" if rel in pdf else "source")
        files.append({"path": rel, "sha256": sha256(data), "bytes": len(data), "role": role, "licence": licence_for(rel)})
    blockers = [
        "no independent review recorded (engineering/review.md)",
        "no physical test evidence (evidence/README.md)",
        PDF_BLOCKER,
    ] + (["prices unknown for: %s" % ", ".join(bsum["unknown_items"])] if bsum["unknown_items"] else [])
    return {
        "schema": "ac-pack-manifest/0.2",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": {k: p[k] for k in sorted(p)},
        "parameters_sha256_12": geo["param_hash"],
        "graph": {"need": "local-make-and-repair", "capabilities": ["ws-woodworking", "ws-hand-tools-fastening"],
                  "implementation": "proposed: workshop workbench"},
        "selected_source": {"route": "invent", "basis": "Rev 2 directive section 7 sketch (envelope only)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "standards": STANDARDS,
        "status": {
            "release": "released" if RELEASE else "draft",
            "build_ready": bool(RELEASE),
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": blockers,
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [q for q in DERIVED if q.startswith("design/drawings/WB-")],
            "assembly_views": [q for q in DERIVED if q.startswith("construction/figures/")],
            "cad": ["design/cad/workbench.scad", "design/cad/workbench.stl", "design/cad/panels.dxf"],
            "schematics": {"applicable": False, "rationale": "no electrical, hydraulic or pneumatic parts"},
            "bom": "materials/bom.csv", "cut_list": "materials/cut-list.csv", "stock_plan": "materials/stock-plan.csv",
            "procurement": "materials/procurement.md", "tooling": "materials/tools.csv",
            "competencies": "construction/instructions.md",
            "calculations": ["engineering/calculations/calc.py", "engineering/calculations/results.md", LIBRARY_DIR],
            "instructions": "construction/instructions.md",
            "costs": ["materials/bom.csv", "materials/prices.csv"],
            "commissioning": ["commissioning/acceptance-tests.md", "commissioning/test-record.csv"],
            "validation": ["commissioning/test-record.csv", "evidence/README.md"],
            "operation": "operation/operating-guide.md",
            "maintenance": "operation/maintenance.md",
            "risk_assessment": "engineering/risk-assessment.md", "review": "engineering/review.md",
            "quality_control": "construction/instructions.md",
            "economics": "economics/productive-economics.md",
            "changelog": "CHANGELOG.md", "licence": "LICENSE.md",
            "nameplate": "design/drawings/nameplate.svg", "okh": "okh.yml", "offline": "pack.html",
            "printable_pdf": PDF if pdf else {"missing": PDF_BLOCKER},
        },
        "calculations": {"library": {"name": "accalc", "version": res["library"], "path": LIBRARY_DIR},
                         "strength_and_stiffness_pass": res["strength_pass"],
                         "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("TIP")),
                         "stability_basis": geo["duty"]["edge_force_basis"],
                         "governing_utilisation": round(max(c["utilisation"] for c in res["checks"]), 3)},
        "cost": bsum,
        "mass_kg": round(geo["mass_kg"], 1),
        "transport": {"packed": "flat as cut parts: %s x 300 x 200 mm bundle and the plywood, about %s kg" % (
            fmt(raw["stock"]["timber_length"]), fmt(round(geo["mass_kg"]))),
            "assembled": "%s x %s x %s mm, about %s kg: a two-person lift (ac-transport-dimensions, over 25 kg)" % (
                fmt(p["length"]), fmt(p["width"]), fmt(p["height"]), fmt(round(geo["mass_kg"])))},
        "safety_constraints": [
            "push or pull at the top within the limits in operating-guide.md and on the nameplate",
            "not a step, ladder or seat",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": ["D3 PVA glue (any brand meeting EN 204 D3)",
                         "structural screws 5 x 90 with an ETA (Rotho Blaas HBS or equal)"],
        "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later"},
        "files": files,
    }


def licence_for(rel):
    if rel.endswith(".py"):
        return "GPL-3.0-or-later"
    if rel.startswith(("design/", "materials/")) or rel.endswith((".scad", ".stl", ".dxf")):
        return "CERN-OHL-S-2.0"
    return "CC-BY-SA-4.0"


def main():
    pack = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    geo, res, bsum = build(pack)
    print("built %s revision %s: %d derived files; strength/stiffness %s; %s" % (
        geo["raw"]["id"], geo["raw"]["revision"], len(DERIVED) + 1,
        "pass" if res["strength_pass"] else "FAIL", summary_line(bsum)))


if __name__ == "__main__":
    main()
