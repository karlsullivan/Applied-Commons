#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build every derived file of this pack revision from its canonical sources.

    python3 tools/build.py [PACK_DIR]

Canonical (edited by hand): design/parameters.json, materials/prices.csv,
materials/tools.csv, tools/templates/*.in and the authored documents listed
in AUTHORED. Everything in DERIVED is written by this script; never edit a
derived file by hand. The output is deterministic: the same sources give
byte-identical files, which is what tools/check.py relies on to prove that
drawings, cut list, BOM, CAD, calculations and instructions agree.
Python 3.8+ standard library only.

Coordinates (mm): x along the bench from one end, y across it from the
front edge of the top, z up from the floor. Every part is a prism: a polygon
in one plane extruded along x or y.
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

N_STEPS = 6
DERIVED = [
    "README.md", "design-basis.md", "pack.html", "okh.yml",
    "design/drawings/PB-001-general-arrangement.svg",
    "design/drawings/PB-002-parts.svg",
    "design/drawings/PB-003-joints.svg",
    "design/drawings/PB-004-cutting-plans.svg",
    "design/drawings/nameplate.svg",
    "design/cad/bench.scad", "design/cad/bench.stl",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "construction/instructions.md",
] + ["construction/figures/step-%d.svg" % (i + 1) for i in range(N_STEPS)] + [
    "engineering/calculations/results.json", "engineering/calculations/results.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md",
]
# manifest.json is derived too and is written last, over all other files.

FIXED_SECTION = (45, 95)      # the screw set-out is drawn for this section
SCREW = "S5x80A2"
DENSITY_C24_MEAN = 420.0      # kg/m3, EN 338:2016 (dry; treated timber is heavier when delivered wet)
# Screw set-out (mm), fixed for the 45 x 95 section.
D_NOM = 5.0                   # screw diameter for EN 1995-1-1 Table 8.2 set-out
LEG_GROUP_X = (35.0, 60.0)    # long rail to side leg: from the leg's outer (end-facing) face
GROUP_Z = (35.0, 60.0)        # below the rail top, every rail-to-leg group (rail bottom edge 35 = 7d, loaded)
END_GROUP_Y = (60.0,)         # end rail to end leg: one column, 12d from the rail end (loaded end)
SLAT_X = (35.0, 60.0)         # slat to long rail: from the slat's edge nearer x = 0 (7d from each edge)
END_SLAT_Y = 150.0            # end slat to end rail: either side of the bench's centreline
TIE_Z = 80.0                  # tie screws: either side of mid-height between the rails, at most
B_SCREW_Z = 52.5              # upper long rail to end leg: below the rail top, between the end-rail screws
PB_URL = "https://karlsullivan.github.io/Applied-Commons/pack-%s.html"
STANDARDS = ["ac-build-pack-docs", "ac-transport-dimensions"]
LIBRARY_DIR = "engineering/calculations/accalc"   # the AC calculation library, copied in (role "vendored")
PDF_BLOCKER = "no printable PDF yet: it is printed from pack.html at release"
#: The maintainer's release decision; None while the revision is a draft.
RELEASE = {"date": "2026-12-18", "by": "maintainer", "review": "pack review 12 (job 1942), approve"}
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
        return json.load(f)


def fmt(v):
    """Number as text: whole numbers without decimals, else one decimal."""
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
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def prism(axis, a0, a1, poly):
    return {"axis": axis, "a0": a0, "a1": a1, "poly": [tuple(p) for p in poly]}


def box(x0, y0, z0, x1, y1, z1):
    return prism("x", x0, x1, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)])


def mirror_x(pr, L):
    """The same prism at the other end of the bench."""
    if pr["axis"] == "x":
        return prism("x", L - pr["a1"], L - pr["a0"], pr["poly"])
    return prism("y", pr["a0"], pr["a1"], [(L - u, v) for u, v in reversed(pr["poly"])])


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


def _inside(poly, y, z):
    """Point strictly inside a convex polygon (either winding)."""
    sgn = 0
    for i in range(len(poly)):
        (y1, z1), (y2, z2) = poly[i], poly[(i + 1) % len(poly)]
        c = (y2 - y1) * (z - z1) - (z2 - z1) * (y - y1)
        if abs(c) < 1e-9:
            return False
        s = 1 if c > 0 else -1
        if sgn and s != sgn:
            return False
        sgn = s
    return True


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


def ec5_min(kind, alpha_deg, d=D_NOM):
    """EN 1995-1-1 Table 8.2, predrilled holes: minimum spacing (a1 along the
    grain, a2 across), end (a3t loaded, a3c unloaded) and edge (a4t loaded,
    a4c unloaded) distances; alpha is the angle between force and grain."""
    a = math.radians(alpha_deg)
    return {"a1": (4 + abs(math.cos(a))) * d, "a2": (3 + abs(math.sin(a))) * d,
            "a3t": (7 + 5 * math.cos(a)) * d, "a3c": 7 * d,
            "a4t": (3 + 4 * math.sin(a)) * d, "a4c": 3 * d}[kind]


def tray_fit(L, W, a, b):
    """Most trays a x b on an L x W top in one orientation, and that orientation."""
    n1 = int(L // a) * int(W // b)
    n2 = int(L // b) * int(W // a)
    return (n1, (a, b)) if n1 >= n2 else (n2, (b, a))


def geometry(raw):
    c = dict(raw["controlled"])
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    if (c["timber_thickness"], c["timber_depth"]) != FIXED_SECTION:
        raise SystemExit("this revision is engineered for 45 x 95 mm timber only")
    d, fx = raw["duty"], raw["fixing"]
    if d["service_class"] not in (2, 3):
        raise SystemExit("service class must be 2 or 3 (EN 1995-1-1); a propagation bench is never class 1")
    if fx["screw"] != SCREW or fx["screw_length"] != 80 or fx["screw_diameter"] != 5:
        raise SystemExit("this revision is set out for stainless 5 x 80 screws only")
    t, h = c["timber_thickness"], c["timber_depth"]
    L, W, H = c["length"], c["width"], c["height"]
    o, zl = c["slat_overhang"], c["lower_rail_top"]
    sl = fx["screw_length"]
    zr = H - t                         # top of the rails and legs = underside of the slats
    zrb = zr - h                       # underside of the upper rails
    zlb = zl - h
    if zlb < 50:
        raise SystemExit("lower rail too close to the floor")
    if zrb - zl < 250:
        raise SystemExit("less than 250 mm between the upper and lower rails")
    yl, yr = o + t, W - o - t          # inner faces of the long rails
    if yr - yl - 2 * h < 200:
        raise SystemExit("too narrow for the end legs")

    # slats
    g0 = c["slat_gap_target"]
    n = int((L + g0) // (h + g0))
    gap = (L - n * h) / (n - 1)
    if not 10 <= gap <= 35:
        raise SystemExit("slat gap %.1f mm is outside 10..35 mm" % gap)
    slat_x = [i * (h + gap) for i in range(n)]
    # side legs: outer face 12.5 mm past the second slat's edge, half way between the
    # positions where a slat screw's point would meet a rail-to-leg screw (SLAT_X, LEG_GROUP_X)
    e = slat_x[1] + (LEG_GROUP_X[1] - LEG_GROUP_X[0]) / 2
    if e - 2 * t < 0 or e - 1.5 * t > h - ec5_min("a4c", 0):
        raise SystemExit("side leg position does not suit the slat layout")

    # braces: in the plane of the rails, between the upper and lower rail,
    # ends cut vertical and lapped on the legs' faces. The racking force enters
    # each leg at mid-height, so no leg top is a loaded end.
    def brace_band(u0, u1):
        """Band of width h from (u0, zl) rising to (u1, zrb); returns angle, polygon, vertical depth."""
        a = math.atan((zrb - zl) / (u1 - u0))
        for _ in range(60):
            a = math.atan((zrb - zl - h / math.cos(a)) / (u1 - u0))
        v = h / math.cos(a)
        rise = (u1 - u0) * math.tan(a)
        return a, [(u0, zl), (u1, zl + rise), (u1, zrb), (u0, zl + v)], v

    def brace_screw(u0, a, kind_alpha):
        """One screw per brace end on the brace centreline, 12d along the grain from the
        vertical end cut and inside the leg's loaded edge."""
        du = math.ceil(ec5_min("a3t", 0) * math.cos(a)) + 1.0
        if h - du < ec5_min("a4t", kind_alpha) - 1e-6:
            raise SystemExit("brace at %.1f deg: no screw position meets both the brace end and the leg edge" % math.degrees(a))
        return du

    if zrb - zl < 2.5 * h:
        raise SystemExit("too little height between the rails for the braces")
    phi, brace_poly, wv = brace_band(yl, yr)               # end frame, y-z plane
    brace_far = [(W - y, z) for y, z in reversed(brace_poly)]
    brace_edge = (yr - yl) / math.cos(phi)
    brace_stock = brace_edge + h * math.tan(phi)
    brace_du = brace_screw(yl, phi, 90 - math.degrees(phi))
    phs, side_poly, whs = brace_band(e - t, L - e + t)     # side frame, x-z plane, ends in line with the lower rail's
    side_edge = (L - 2 * e + 2 * t) / math.cos(phs)
    side_stock = side_edge + h * math.tan(phs)
    side_du = h / 2                # on the side leg's centreline; the brace runs on t past the leg

    parts = []

    def part(pid, name, length, width, thick, solids, notes="", stock_length=None):
        parts.append({"id": pid, "name": name, "material": "T45x95T", "length": length, "width": width,
                      "thickness": thick, "per_bench": len(solids), "qty": len(solids) * raw["quantity"],
                      "solids": solids, "notes": notes,
                      "stock_length": stock_length if stock_length is not None else length})

    slats = [prism("y", 0, W, [(x, zr), (x + h, zr), (x + h, H), (x, H)]) for x in slat_x]
    part("P01", "Slat", W, h, t, slats, "laid flat across the long rails; the 2 end slats carry 2 more holes")
    up = [box(0, y0, zrb, L, y0 + t, zr) for y0 in (o, W - o - t)]
    part("P02", "Upper long rail", L, h, t, up, "on edge; the slats rest on it")
    lo = [box(e - t, y0, zlb, L - e + t, y0 + t, zl) for y0 in (o, W - o - t)]
    part("P03", "Lower long rail", L - 2 * e + 2 * t, h, t, lo, "on edge")
    a_near = [box(e, y0, 0, e + h, y0 + t, zr) for y0 in (yl, yr - t)]
    part("P04", "Side leg", zr, h, t, a_near + [mirror_x(s, L) for s in a_near],
         "95 face along the bench, behind the long rails")
    b_near = [box(e - t, y0, 0, e, y0 + h, zr) for y0 in (yl, yr - h)]
    part("P05", "End leg", zr, h, t, b_near + [mirror_x(s, L) for s in b_near],
         "95 face across the bench, against the side leg's end")
    er_near = [box(e - 2 * t, yl, z0, e - t, yr, z0 + h) for z0 in (zrb, zlb)]
    part("P06", "End rail", yr - yl, h, t, er_near + [mirror_x(s, L) for s in er_near],
         "two at each end, upper and lower")
    braces = [prism("x", e - 2 * t, e - t, brace_poly), prism("x", L - e + t, L - e + 2 * t, brace_far)]
    part("P07", "End brace", mm(brace_edge), h, t, braces,
         "between the end rails, lapped on both end legs; ends parallel, cut at %s deg to the long edges; length on each edge" % (
             fmt(round(90 - math.degrees(phi), 1))), mm(brace_stock) + 1)
    side_far = [(x, z) for x, z in side_poly]
    sbraces = [prism("y", o, o + t, side_poly), prism("y", W - o - t, W - o, [(L - x, z) for x, z in side_far])]
    part("P08", "Side brace", mm(side_edge), h, t, sbraces,
         "between the long rails, lapped on both side legs, ends in line with the lower rail's; ends parallel, cut at %s deg to the long edges; length on each edge" % (
             fmt(round(90 - math.degrees(phs), 1))), mm(side_stock) + 1)

    # overlap check: no two solids may share volume (bounding boxes; the braces
    # lie between the rails in the rails' planes, so boxes are exact enough)
    allsol = [(pt["id"], s) for pt in parts for s in pt["solids"]]
    for i in range(len(allsol)):
        for j in range(i + 1, len(allsol)):
            a, b = bbox(allsol[i][1]), bbox(allsol[j][1])
            ov = [min(a[k + 3], b[k + 3]) - max(a[k], b[k]) for k in range(3)]
            if min(ov) > 1e-6:
                raise SystemExit("parts %s and %s overlap" % (allsol[i][0], allsol[j][0]))

    # screws: (joint, start (x, y, z), direction) -----------------------
    screws = []

    def add(joint, x, y, z, dvec):
        screws.append((joint, (x, y, z), dvec))
    for x0 in slat_x:
        for yc in (o + t / 2, W - o - t / 2):
            for dx in SLAT_X:
                add("slat to long rail", x0 + dx, yc, H, (0, 0, -1))
    for xc in (e - 1.5 * t, L - e + 1.5 * t):
        for yc in (W / 2 - END_SLAT_Y, W / 2 + END_SLAT_Y):
            add("end slat to end rail", xc, yc, H, (0, 0, -1))
    leg_groups = []
    for face_x, sgn in ((e, 1), (L - e, -1)):
        for y_face, dy in ((o, 1), (W - o, -1)):
            for ztop in (zr, zl):
                grp = []
                for dx in LEG_GROUP_X:
                    for dz in GROUP_Z:
                        add("long rail to side leg", face_x + sgn * dx, y_face, ztop - dz, (0, dy, 0))
                        grp.append((face_x + sgn * dx, ztop - dz))
                leg_groups.append(grp)
                if ztop == zr:     # one more screw through the upper rail into the end leg
                    add("long rail to end leg", face_x - sgn * t / 2, y_face, zr - B_SCREW_Z, (0, dy, 0))
    end_groups = []
    for x_face, dxv in ((e - 2 * t, 1), (L - e + 2 * t, -1)):
        for y_end, sy in ((yl, 1), (yr, -1)):
            for ztop in (zr, zl):
                grp = []
                for dy in END_GROUP_Y:
                    for dz in GROUP_Z:
                        add("end rail to end leg", x_face, y_end + sy * dy, ztop - dz, (dxv, 0, 0))
                        grp.append((y_end + sy * dy, ztop - dz))
                end_groups.append(grp)
    brace_pts = []
    for yc in (yl + brace_du, yr - brace_du):
        z = zl + wv / 2 + (yc - yl) * math.tan(phi)
        brace_pts.append((yc, z))
        add("end brace to end leg", e - 2 * t, yc, z, (1, 0, 0))
        add("end brace to end leg", L - e + 2 * t, W - yc, z, (-1, 0, 0))
    side_pts = []
    for xc in (e + side_du, L - e - side_du):
        z = zl + whs / 2 + (xc - e + t) * math.tan(phs)
        side_pts.append((xc, z))
        add("side brace to side leg", xc, o, z, (0, 1, 0))
        add("side brace to side leg", L - xc, W - o, z, (0, -1, 0))
    zm = (zl + zrb) / 2
    tie_pts = []
    # in the band at mid-height that the end brace leaves clear at both legs, 15 mm from its edges
    half_free = (zrb - zl) / 2 - wv - t / 2 * math.tan(phi)
    tie_z = min(TIE_Z, math.floor(half_free - 15.0))
    if 2 * tie_z < ec5_min("a1", 0):
        raise SystemExit("no room for the tie screws between the end brace's laps")
    for y in (yl + t / 2, yr - t / 2):
        for z in (zm - tie_z, zm + tie_z):
            tie_pts.append((y, z))
            add("end leg to side leg", e - t, y, z, (1, 0, 0))
            add("end leg to side leg", L - e + t, y, z, (-1, 0, 0))
    # the tie screws are driven past the brace: their line must miss it
    for y, z in tie_pts:
        if _inside(brace_poly, y, z) or _inside(brace_far, y, z):
            raise SystemExit("the brace covers a tie screw position")
    joints = []
    for name in ("slat to long rail", "end slat to end rail", "long rail to side leg", "long rail to end leg",
                 "end rail to end leg", "end brace to end leg", "side brace to side leg", "end leg to side leg"):
        joints.append((SCREW, name, sum(1 for s in screws if s[0] == name)))

    # screw tips stay inside the timber they enter (pointside lengths)
    tips = {"slat to long rail": h, "long rail to side leg": t, "long rail to end leg": h, "end rail to end leg": t,
            "end brace to end leg": t, "end leg to side leg": h, "end slat to end rail": h,
            "side brace to side leg": t}
    for name, depth in tips.items():
        if sl - t >= depth:
            raise SystemExit("%s screws would come through" % name)
    # axes of screws in the same piece must not meet
    segs = [(s[1], tuple(s[1][k] + s[2][k] * sl for k in range(3))) for s in screws]
    clash = 1e9
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            if max(abs(segs[i][0][k] - segs[j][0][k]) for k in range(3)) > 200:
                continue
            clash = min(clash, _seg_dist(segs[i][0], segs[i][1], segs[j][0], segs[j][1]))
    if clash < 10.0:
        raise SystemExit("two screws come within %.1f mm of each other" % clash)

    # set-out against EN 1995-1-1 Table 8.2 (predrilled; screws d <= 6 mm follow
    # the nail rules, 8.7.1), each with the force direction it must take
    ps, pe = math.degrees(phs), math.degrees(phi)
    setout = [
        ("slat screws: from the slat's edges", min(SLAT_X[0], h - SLAT_X[1]), "a4t", 90,
         "loaded edge: the along-bench force crosses the slat's grain"),
        ("slat screws: spacing across the slat", SLAT_X[1] - SLAT_X[0], "a2", 90, "across the grain"),
        ("slat screws: from the slat's end", o + t / 2, "a3c", 90, "unloaded end"),
        ("slat screws: from the long rail's faces", t / 2, "a4c", 0, "force along the rail's grain"),
        ("end slat screws: from the end slat's edges", min(e - 1.5 * t, h - (e - 1.5 * t)), "a4c", 0,
         "the across-bench force runs along the slat's grain"),
        ("end slat screws: from the end rail's faces", t / 2, "a4c", 0, "force along the end rail's grain"),
        ("rail-to-leg groups: from the side leg's faces", min(LEG_GROUP_X[0], h - LEG_GROUP_X[1]), "a4t", 90,
         "loaded edge, any horizontal force"),
        ("rail-to-leg groups: spacing along the leg", GROUP_Z[1] - GROUP_Z[0], "a1", 0, "along the grain"),
        ("rail-to-leg groups: spacing along the rail", LEG_GROUP_X[1] - LEG_GROUP_X[0], "a1", 0, "along the grain"),
        ("rail-to-leg and end-rail groups: from the rail's lower edge", h - GROUP_Z[1], "a4t", 90,
         "loaded edge: the vertical load"),
        ("rail-to-leg and end-rail groups: from the rail's top edge", GROUP_Z[0], "a4c", 90, "unloaded edge"),
        ("rail-to-leg and end-rail groups: from the leg's top", GROUP_Z[0], "a3t", 90,
         "horizontal forces cross the leg's grain; the vertical load is downward (a3,c, same value); "
         "the braces put no vertical force into the rails"),
        ("lower long rail: group from the rail's end", t + LEG_GROUP_X[0], "a3t", 0,
         "loaded end: the along-bench force runs along the rail"),
        ("end-rail groups: from the end rail's end", END_GROUP_Y[0], "a3t", 0,
         "loaded end: the across-bench force runs along the rail"),
        ("end-rail groups: from the end leg's faces", min(END_GROUP_Y[0], h - END_GROUP_Y[0]), "a4t", 90,
         "loaded edge: horizontal force across the leg's grain"),
        ("end brace screw: from the brace's end cut, along the grain", brace_du / math.cos(phi), "a3t", 0,
         "loaded end: the brace works in tension and compression"),
        ("end brace screw: from the end leg's faces", min(brace_du, h - brace_du), "a4t", 90 - pe,
         "loaded edge, force at the brace angle to the leg's grain"),
        ("side brace screw: from the brace's end cut, along the grain", (side_du + t) / math.cos(phs), "a3t", 0,
         "loaded end"),
        ("side brace screw: from the side leg's faces", min(side_du, h - side_du), "a4t", 90 - ps,
         "loaded edge, force at the brace angle to the leg's grain"),
        ("brace screws: from the brace's edges", h / 2, "a4c", 0, "force along the brace's grain"),
        ("tie screws: from the side leg's faces", t / 2, "a4c", 0, "locating only"),
        ("tie screws: spacing along the legs", 2 * tie_z, "a1", 0, "locating only"),
        ("upper rail to end leg: from the end leg's faces", t / 2, "a4c", 0, "force along the leg's grain"),
    ]
    setout = [(name, v, ec5_min(kind, a), "%s at %s deg: %s" % (kind, fmt(round(a)), why))
              for name, v, kind, a, why in setout]
    for name, v, need, basis in setout:
        if v < need - 1e-6:
            raise SystemExit("set-out (EN 1995-1-1 Table 8.2): %s is %s mm, less than %s mm (%s)" % (
                name, fmt(round(v, 1)), fmt(round(need, 1)), basis))

    mass = 0.0
    for pt in parts:
        for s in pt["solids"]:
            mass += area(s["poly"]) * (s["a1"] - s["a0"]) * 1e-9 * DENSITY_C24_MEAN

    trays = []
    for tr in raw["trays"]:
        nfit, orient = tray_fit(L, W, tr["length"], tr["width"])
        trays.append(dict(tr, fit=nfit, along=orient[0], across=orient[1]))

    return {
        "raw": raw, "p": c, "duty": d, "parts": parts, "joints": joints, "screws": screws,
        "count": {SCREW: len(screws)}, "e": e, "zr": zr, "zrb": zrb, "zl": zl, "zlb": zlb, "yl": yl, "yr": yr,
        "n_slats": n, "gap": gap, "slat_x": slat_x, "phi": phi, "brace_v": wv, "brace_poly": brace_poly,
        "brace_edge": brace_edge, "brace_pts": brace_pts, "tie_pts": tie_pts, "leg_groups": leg_groups,
        "end_groups": end_groups, "setout": setout, "screw_clearance": clash, "tie_z": tie_z,
        "brace_du": brace_du, "phs": phs, "side_v": whs, "side_poly": side_poly, "side_edge": side_edge,
        "side_du": side_du, "side_pts": side_pts,
        "slat_span": yr - yl + t, "slat_pitch": h + gap,
        "rail_span": L - 2 * e - h, "rail_cantilever": e + h / 2,
        "end_rail_span": yr - yl - h, "leg_length": zr,
        "group_offsets": [(dx, dz) for dx in LEG_GROUP_X for dz in GROUP_Z],
        "upper_group_z": zr - sum(GROUP_Z) / 2, "lower_group_z": zl - sum(GROUP_Z) / 2,
        "screw_t1": t, "screw_t2": sl - t,
        "foot_spread_y": yr - yl, "foot_spread_x": L - 2 * (e - t),
        "tip_arm_width": W / 2 - yl, "edge_arm_width": yl,
        "tip_arm_length": L / 2 - (e - t), "edge_arm_length": e - t,
        "mass_kg": mass, "trays": trays,
    }


# ------------------------------------------------------- cut list and stock

def cut_list(geo):
    return [{"part": pt["id"], "name": pt["name"], "material": pt["material"], "qty": pt["qty"],
             "length_mm": fmt(pt["length"]), "width_mm": fmt(pt["width"]),
             "thickness_mm": fmt(pt["thickness"]), "notes": pt["notes"],
             "stock_mm": fmt(pt["stock_length"])} for pt in geo["parts"]]


def stock_plan(geo):
    s = geo["raw"]["stock"]
    usable = s["timber_length"] - 2 * s["end_trim"]
    pieces = []
    for pt in geo["parts"]:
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
        rows.append({"stock": "T45x95T", "board": i, "stock_length_mm": s["timber_length"],
                     "cuts": " + ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"]),
                     "used_mm": fmt(b["used"]), "end_trim_mm": fmt(2 * s["end_trim"]),
                     "offcut_mm": fmt(usable - b["used"])})
    return rows, boards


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
    m = re.match(r"box of (\d+)$", unit)
    return int(m.group(1)) if m else None


def screw_total(geo):
    return geo["count"][SCREW] * geo["raw"]["quantity"]


def bom(geo, prices, boards):
    pr = {r["item"]: r for r in prices}
    stock_len = geo["raw"]["stock"]["timber_length"]
    timber_mm = sum(p["stock_length"] * p["qty"] for p in geo["parts"])
    lines = [
        ("T45x95T", "P01-P08", timber_mm / 1000.0, "m", len(boards) * stock_len / 1000.0,
         "buy", "%d lengths of %s mm; see stock-plan.csv" % (len(boards), fmt(stock_len))),
        (SCREW, "all joints", screw_total(geo), "pcs", None, "buy", "PB-003"),
        ("PRES-END", "every cut end", 1, "bottle", 1, "buy", "brush onto every cut end and drilled hole"),
        ("SLAB400", "under the feet", 4 * geo["raw"]["quantity"], "pcs", 4 * geo["raw"]["quantity"], "reuse",
         "one slab under each corner's pair of legs; reclaimed slabs or bricks will do"),
    ]
    rows, known_total, unknown = [], 0.0, []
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
                     "unit_required": unit,
                     "purchase_qty": "%.2f" % pqty if isinstance(pqty, float) else pqty,
                     "purchase_unit": pu, "unit_price_eur": price_txt, "line_total_eur": total_txt,
                     "vat": p["vat"] or "unknown", "price_date": p["price_date"],
                     "supplier": p["supplier"] or "unknown", "make_buy_reuse": mbr,
                     "notes": "; ".join(x for x in (note, p["note"]) if x)})
    summary = {"known_total_eur": round(known_total, 2), "unknown_items": unknown,
               "complete": not unknown, "currency": "EUR", "region": "Estonia, retail",
               "price_date": max(r["price_date"] for r in prices),
               "price_from": min(r["price_date"] for r in prices)}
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
        style = ("<style>.part{fill:#fff;stroke:#111;stroke-width:0.35}"
                 ".timber{fill:#e8efd9;stroke:#111;stroke-width:0.35}.tray{fill:#d9e4f2;stroke:#1f4e79;stroke-width:0.2}"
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
    svg.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (raw["id"], raw["revision"], raw["title"]), 2.3, "start")
    svg.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale_txt, sheet_of), 2.6, "start")
    svg.text(x0 + 3, y0 + 37, "Parameters %s. Licence CERN-OHL-S-2.0. Applied Commons." % geo["param_hash"], 2.6, "start")
    svg.text(20, 20, status_text("drawing"), 4, "start", "warn")


def project(pr, view):
    """Outline in view coordinates (h, v) and a depth (larger is farther)."""
    x0, y0, z0, x1, y1, z1 = bbox(pr)
    if view == "side":                    # seen from -y: h = x, v = z
        out = pr["poly"] if pr["axis"] == "y" else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        return out, y0
    if view == "end":                     # seen from -x: h = y, v = z
        out = pr["poly"] if pr["axis"] == "x" else [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        return out, x0
    if view == "plan":                    # seen from above: h = x, v = y
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -z1
    raise ValueError(view)


def keyed(geo, only=None):
    out = []
    for pt in geo["parts"]:
        for si, s in enumerate(pt["solids"]):
            key = "%s:%d" % (pt["id"], si)
            if only is not None and pt["id"] not in only and key not in only:
                continue
            out.append((pt["id"], key, s))
    return out


def _clip_h(poly, u0, sgn):
    """Keep the part of a polygon where sgn * (u - u0) >= 0 (Sutherland-Hodgman, one edge)."""
    out = []
    for i, (ua, va) in enumerate(poly):
        ub, vb = poly[(i + 1) % len(poly)]
        ina, inb = sgn * (ua - u0) >= 0, sgn * (ub - u0) >= 0
        if ina:
            out.append((ua, va))
        if ina != inb:
            f = (u0 - ua) / (ub - ua)
            out.append((u0, va + f * (vb - va)))
    return out


def draw_view(svg, geo, view, ox, oy, sc, only=None, clip=None, flip=False):
    items = []
    for pid, key, s in keyed(geo, only):
        out, depth = project(s, view)
        if clip:
            out = _clip_h(_clip_h(out, clip[0], 1), clip[1], -1)
            if len(out) < 3:
                continue
        items.append((-depth, key, out))
    items.sort(key=lambda i: (i[0], i[1]))
    for _, _, out in items:
        if flip:
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in out], "timber")
        else:
            svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], "timber")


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
    """Back-to-front order of solids with disjoint bounding boxes, seen from (-x, -y, +z)."""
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


def solids(geo, only=None, new=()):
    out = []
    for pid, key, s in keyed(geo, only):
        col = "#f4b183" if (pid in new or key in new) else "#e3ecd0"
        out.append((s, col))
    return out


def draw_iso(svg, geo, ox, oy, sc, only=None, new=()):
    for s, col in _iso_order(solids(geo, only, new)):
        for f, n in _faces(s):
            if n[0] * VIEWER[0] + n[1] * VIEWER[1] + n[2] * VIEWER[2] <= 1e-9:
                continue
            light = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in (iso_pt(*p) for p in f)], "part",
                     _shade(col, 0.72 + 0.28 * light))


def iso_fit(geo, bx, by, w, h, only=None):
    rs = [_iso_rect(bbox(s)) for _, _, s in keyed(geo, only)]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def part_of(geo, pid):
    return next(q for q in geo["parts"] if q["id"] == pid)


def drawing_ga(geo, meta):
    p = geo["p"]
    L, W, H = p["length"], p["width"], p["height"]
    svg = Svg(420, 297, "PB-001 General arrangement")
    sheet_frame(svg, geo, "PB-001", "General arrangement", "1:10, tray plans 1:20 (isometric not to scale)", "1 of 4")
    sc = 0.1
    ox, oy = 35, 45 + H * sc
    svg.text(30, 34, "SIDE VIEW (front)", 3, "start", "t b")
    draw_view(svg, geo, "side", ox, oy, sc)
    svg.line(ox - 3, oy, ox + L * sc + 3, oy, "thin")
    svg.dim_h(ox, ox + L * sc, oy, 7, L, "length")
    svg.dim_v(oy - H * sc, oy, ox, -6, H, "height")
    svg.dim_v(oy - p["lower_rail_top"] * sc, oy, ox + L * sc, 6, p["lower_rail_top"], "lower_rail_top")
    svg.dim_h(ox + geo["e"] * sc, ox + (L - geo["e"]) * sc, oy - geo["zrb"] * sc, 4,
              L - 2 * geo["e"], "side_leg_spread")
    ex = 252
    svg.text(ex, 34, "END VIEW", 3, "start", "t b")
    draw_view(svg, geo, "end", ex, oy, sc)
    svg.line(ex - 3, oy, ex + W * sc + 3, oy, "thin")
    svg.dim_h(ex, ex + W * sc, oy - H * sc, -5, W, "width")
    svg.dim_h(ex + geo["yl"] * sc, ex + geo["yr"] * sc, oy, 7, mm(geo["foot_spread_y"]), "foot_spread")
    # plan
    py = 150 + W * sc
    svg.text(30, 146, "PLAN: %d slats, gaps %s mm" % (geo["n_slats"], fmt(round(geo["gap"], 1))), 3, "start", "t b")
    for x in geo["slat_x"]:
        svg.rect(ox + x * sc, py - W * sc, p["timber_depth"] * sc, W * sc, "timber")
    for y0 in (p["slat_overhang"], W - p["slat_overhang"] - p["timber_thickness"]):
        svg.rect(ox, py - (y0 + p["timber_thickness"]) * sc, L * sc, p["timber_thickness"] * sc, "hid")
    svg.dims["n_slats"] = str(geo["n_slats"])
    svg.dims["slat_gap"] = fmt(round(geo["gap"], 1))
    svg.dim_v(py - W * sc, py, ox + L * sc, 5, W, "plan_width")
    # isometric
    svg.text(342, 34, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, 336, 40, 72, 95)
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    # tray fit
    s2 = 0.05
    tx, ty = 250, 150
    svg.text(tx, ty - 4, "TRAY FIT ON THE TOP (1:20)", 3, "start", "t b")
    for k, tr in enumerate(geo["trays"][:3:2]):
        y0 = ty + k * 46
        svg.rect(tx, y0, L * s2, W * s2, "part")
        na, nb = int(L // tr["along"]), int(W // tr["across"])
        for i in range(na):
            for j in range(nb):
                svg.rect(tx + i * tr["along"] * s2 + 0.3, y0 + j * tr["across"] * s2 + 0.3,
                         tr["along"] * s2 - 0.6, tr["across"] * s2 - 0.6, "tray")
        svg.text(tx + L * s2 + 3, y0 + 5, "%d x %s" % (tr["fit"], tr["name"]), 2.4, "start")
        svg.text(tx + L * s2 + 3, y0 + 9, "%s x %s mm" % (fmt(tr["length"]), fmt(tr["width"])), 2.4, "start")
    for tr in geo["trays"]:
        svg.dims["tray_fit.%s" % tr["name"]] = str(tr["fit"])
    svg.text(tx, ty + 46 * 2 - 3, "Also: %s" % "; ".join("%d x %s" % (tr["fit"], tr["name"].lower())
                                                       for tr in geo["trays"][1::2]), 2.4, "start")
    # parts list
    ly = 244
    svg.text(30, ly, "PARTS (pressure-treated 45 x 95, strength graded C18 or better)", 3, "start", "t b")
    for i, pt in enumerate(geo["parts"]):
        svg.text(30, ly + 5 + i * 4.2, "%s  %s  x%d  %s x %s x %s" % (
            pt["id"], pt["name"], pt["per_bench"], fmt(pt["length"]), fmt(pt["width"]), fmt(pt["thickness"])), 2.5, "start")
    svg.text(130, ly + 5, "Mass about %s kg (dry timber)." % fmt(round(geo["mass_kg"])), 2.5, "start")
    svg.text(130, ly + 9.2, "Screws: PB-003. Cutting: PB-004.", 2.5, "start")
    svg.text(130, ly + 13.4, "Top %s mm above the floor." % fmt(H), 2.5, "start")
    return svg.render(dict(meta, sheet="PB-001"))


def _rect_part(svg, x, y, pt, sc, holes, label, key, extra_note=""):
    svg.text(x, y - 3, label, 2.8, "start", "t b")
    svg.rect(x, y, pt["length"] * sc, pt["width"] * sc, "timber")
    for (u, v) in holes:
        svg.circle(x + u * sc, y + v * sc, 0.9)
    svg.dim_h(x, x + pt["length"] * sc, y + pt["width"] * sc, 4, pt["length"], key + ".length")
    svg.dim_v(y, y + pt["width"] * sc, x + pt["length"] * sc, 4, pt["width"], key + ".width")
    if extra_note:
        svg.text(x, y + pt["width"] * sc + 10, extra_note, 2.3, "start")


def drawing_parts(geo, meta):
    p, raw = geo["p"], geo["raw"]
    t, h, W, L, o = p["timber_thickness"], p["timber_depth"], p["width"], p["length"], p["slat_overhang"]
    e = geo["e"]
    svg = Svg(420, 297, "PB-002 Parts")
    sheet_frame(svg, geo, "PB-002", "Parts", "1:5 and 1:10 as marked", "2 of 4")
    x, y = 25, 40
    # P01 slat, top face: u along its length (y), v across (x)
    pt = part_of(geo, "P01")
    holes = [(yc, dx) for yc in (o + t / 2, W - o - t / 2) for dx in SLAT_X]
    _rect_part(svg, x, y, pt, 0.2, holes, "P01 Slat: qty %d, top face, 1:5" % pt["qty"], "P01",
               "4 holes, %s mm from each end. The 2 end slats: 2 more, %s mm either side of the middle, %s mm from the edge facing the bench end." % (
                   fmt(o + t / 2), fmt(END_SLAT_Y), fmt(1.5 * t)))
    for yc in (W / 2 - END_SLAT_Y, W / 2 + END_SLAT_Y):
        svg.circle(x + yc * 0.2, y + 1.5 * t * 0.2, 0.9, "hid")
    y += 45
    # P02 upper long rail, outer face
    pt = part_of(geo, "P02")
    holes = [(fx, dz) for fx in (e + d for d in LEG_GROUP_X) for dz in GROUP_Z] + \
            [(L - e - d, dz) for d in LEG_GROUP_X for dz in GROUP_Z] + [(e - t / 2, B_SCREW_Z), (L - e + t / 2, B_SCREW_Z)]
    _rect_part(svg, x, y, pt, 0.1, holes, "P02 Upper long rail: qty %d, outer face, 1:10" % pt["qty"], "P02",
               "2 groups of 4 holes, first column %s mm from each end; 1 hole %s mm from each end, %s mm below the top." % (
                   fmt(e + LEG_GROUP_X[0]), fmt(e - t / 2), fmt(B_SCREW_Z)))
    y += 34
    pt = part_of(geo, "P03")
    off = e - t
    holes = [(e + d - off, dz) for d in LEG_GROUP_X for dz in GROUP_Z] + \
            [(L - e - d - off, dz) for d in LEG_GROUP_X for dz in GROUP_Z]
    _rect_part(svg, x, y, pt, 0.1, holes, "P03 Lower long rail: qty %d, outer face, 1:10" % pt["qty"], "P03",
               "2 groups of 4 holes; first column %s mm from each end." % fmt(e + LEG_GROUP_X[0] - off))
    y += 34
    pt = part_of(geo, "P06")
    holes = [(dy, dz) for dy in END_GROUP_Y for dz in GROUP_Z] + \
            [(pt["length"] - dy, dz) for dy in END_GROUP_Y for dz in GROUP_Z]
    _rect_part(svg, x, y, pt, 0.2, holes, "P06 End rail: qty %d, outer face, 1:5" % pt["qty"], "P06",
               "2 holes at each end, %s mm from the end, %s and %s mm below the top edge." % (
                   fmt(END_GROUP_Y[0]), fmt(GROUP_Z[0]), fmt(GROUP_Z[1])))
    y += 46
    pt = part_of(geo, "P04")
    _rect_part(svg, x, y, pt, 0.2, [], "P04 Side leg: qty %d, 1:5, no holes" % pt["qty"], "P04",
               "Square ends. The top end is up: it must be cut square for the slats to bear.")
    # right column
    x2, y2 = 225, 40
    pt = part_of(geo, "P05")
    zm = (geo["zl"] + geo["zrb"]) / 2
    holes = [(zm + s * geo["tie_z"], t / 2) for s in (-1, 1)]
    _rect_part(svg, x2, y2, pt, 0.2, holes, "P05 End leg: qty %d, outer face, 1:5 (foot at left)" % pt["qty"], "P05",
               "2 holes %s mm from the edge that meets the side leg, %s and %s mm above the foot." % (
                   fmt(t / 2), fmt(zm - geo["tie_z"]), fmt(zm + geo["tie_z"])))
    y2 += 45
    for pid, ang, du, sc_b, scale in (("P07", geo["phi"], geo["brace_du"], 0.15, "1:6.7"),
                                      ("P08", geo["phs"], geo["side_du"] + t, 0.1, "1:10")):
        pt = part_of(geo, pid)
        edge = pt["length"]
        off = h * math.tan(ang)
        poly = [(0, 0), (edge, 0), (edge + off, h), (off, h)]
        svg.text(x2, y2 - 3, "%s %s: qty %d, %s; ends parallel, %s deg to the long edges (%s mm of stock)" % (
            pid, pt["name"], pt["qty"], scale, fmt(round(90 - math.degrees(ang), 1)), fmt(pt["stock_length"])),
            2.6, "start", "t b")
        svg.poly([(x2 + u * sc_b, y2 + (h - v) * sc_b) for u, v in poly], "timber")
        s_al = du / math.cos(ang)
        for u0 in (off / 2 + s_al, off / 2 + edge - s_al):
            svg.circle(x2 + u0 * sc_b, y2 + h / 2 * sc_b, 0.9)
        svg.dim_h(x2, x2 + edge * sc_b, y2 + h * sc_b, 4, pt["length"], pid + ".length")
        svg.dims[pid + ".width"] = fmt(pt["width"])
        svg.text(x2, y2 + h * sc_b + 11, "1 hole at each end on the centreline, %s mm from the end cut along the centreline." % (
            fmt(round(s_al))), 2.3, "start")
        svg.text(x2, y2 + h * sc_b + 15, "Mark the cuts from the assembled frame (instructions steps 4 and 6).", 2.3, "start")
        y2 += 45
    svg.text(x2, y2, "All holes: %s mm pilot through the outer part, countersunk. Screws %s: stainless" % (
        fmt(raw["fixing"]["pilot_hole"]), "5 x 80"), 2.6, "start")
    svg.text(x2, y2 + 5, "A2, see PB-003. Seal every cut end and drilled hole with end-grain preservative.", 2.6, "start")
    return svg.render(dict(meta, sheet="PB-002"))


def drawing_joints(geo, meta):
    p, fx = geo["p"], geo["raw"]["fixing"]
    t, h, W, H, L = p["timber_thickness"], p["timber_depth"], p["width"], p["height"], p["length"]
    e = geo["e"]
    svg = Svg(420, 297, "PB-003 Joints and fixings")
    sheet_frame(svg, geo, "PB-003", "Joints and fixings", "1:6.7 (A), 1:5 (B, C)", "3 of 4")
    # A: end frame from outside
    sa = 0.15
    ox, oy = 30, 40 + H * sa
    svg.text(28, 34, "A  End frame from outside", 3, "start", "t b")
    draw_view(svg, geo, "end", ox, oy, sa, only={"P05:0", "P05:1", "P06:0", "P06:1", "P07:0", "P02:0", "P02:1", "P01:0"})
    for grp in geo["end_groups"][:4]:
        for (yy, zz) in grp:
            svg.circle(ox + yy * sa, oy - zz * sa, 0.8, "hid")
    for (yy, zz) in geo["brace_pts"]:
        svg.circle(ox + yy * sa, oy - zz * sa, 0.8)
    for (yy, zz) in geo["tie_pts"]:
        svg.circle(ox + yy * sa, oy - zz * sa, 0.8)
    svg.line(ox - 3, oy, ox + W * sa + 3, oy, "thin")
    svg.text(ox, oy + 6, "red: brace and tie screws; dashed: end rail screws", 2.2, "start")
    # B: side at a corner
    sb = 0.2
    bx, by = 170, 40 + H * sb
    vw = 400
    svg.text(168, 34, "B  Front at a corner (x 0 to %d)" % vw, 3, "start", "t b")
    draw_view(svg, geo, "side", bx, by, sb, clip=(0, vw))
    for grp in geo["leg_groups"]:
        for (xx, zz) in grp:
            if xx < vw:
                svg.circle(bx + xx * sb, by - zz * sb, 0.8)
    for x0 in geo["slat_x"]:
        for dx in SLAT_X:
            if x0 + dx < vw:
                svg.line(bx + (x0 + dx) * sb, by - H * sb, bx + (x0 + dx) * sb, by - (H - fx["screw_length"]) * sb, "hole")
    for x_b in (e - t / 2,):
        svg.circle(bx + x_b * sb, by - (geo["zr"] - B_SCREW_Z) * sb, 0.8)
    for (xx, zz) in geo["side_pts"]:
        if xx < vw:
            svg.circle(bx + xx * sb, by - zz * sb, 0.8)
    svg.line(bx - 3, by, bx + vw * sb + 3, by, "thin")
    # C: plan at a corner
    sc = 0.2
    cx, cy = 270, 40
    svg.text(268, 34, "C  Plan at a corner, slats removed except two", 3, "start", "t b")
    vis = {"P02:0", "P02:1", "P04:0", "P04:1", "P05:0", "P05:1", "P06:0", "P07:0", "P03:0", "P03:1", "P08:0"}
    draw_view(svg, geo, "plan", cx, cy, sc, only=vis, clip=(0, vw), flip=True)
    for x0 in geo["slat_x"][:2]:
        svg.rect(cx + x0 * sc, cy, h * sc, W * sc, "hid")
        for yc in (p["slat_overhang"] + t / 2, W - p["slat_overhang"] - t / 2):
            for dx in SLAT_X:
                svg.circle(cx + (x0 + dx) * sc, cy + yc * sc, 0.8)
    for yc in (W / 2 - END_SLAT_Y, W / 2 + END_SLAT_Y):
        svg.circle(cx + (e - 1.5 * t) * sc, cy + yc * sc, 0.8)
    ny0 = 220
    n = screw_total(geo)
    notes = [
        "Every screw is a stainless A2 countersunk Torx wood screw 5 x 80 (%s in all), in a %s mm pilot hole through the outer part. No glue." % (
            n, fmt(fx["pilot_hole"])),
        "D  Slat to each upper long rail: 2 screws per end, on the rail's centreline. The 2 end slats: 2 more into each end rail.",
        "E  Long rail to side leg: 4 screws per joint, %s and %s mm from the leg's outer face, %s and %s mm below the rail top." % (
            fmt(LEG_GROUP_X[0]), fmt(LEG_GROUP_X[1]), fmt(GROUP_Z[0]), fmt(GROUP_Z[1])),
        "F  End rail to end leg: 2 screws per joint, %s mm from the rail end, %s and %s mm below the rail top." % (
            fmt(END_GROUP_Y[0]), fmt(GROUP_Z[0]), fmt(GROUP_Z[1])),
        "G  Braces: 1 screw through each end into the leg it laps, %s mm (end brace) and %s mm (side brace) from the leg's outer edge, on the brace's centreline." % (
            fmt(geo["brace_du"]), fmt(geo["side_du"])),
        "H  End leg to side leg: 2 screws per corner through the end leg into the side leg, between the rails and clear of the brace. Upper long rail: 1 more screw into each end leg.",
        "Spacings, edge and end distances meet EN 1995-1-1 Table 8.2 for the force direction at each joint (results.md, Screw set-out).",
    ]
    for i, t_ in enumerate(notes):
        svg.text(28, ny0 + i * 5, t_, 2.5, "start")
    svg.dims["screw_count." + SCREW] = str(n)
    for item, name, cnt in geo["joints"]:
        svg.dims["joint." + name] = str(cnt * geo["raw"]["quantity"])
    return svg.render(dict(meta, sheet="PB-003"))


def drawing_cutting(geo, meta, boards):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "PB-004 Cutting plans")
    sheet_frame(svg, geo, "PB-004", "Cutting plans", "1:25", "4 of 4")
    sc = 0.04
    y = 42
    svg.text(30, y - 7, "Treated timber 45 x 95, stock length %s mm: %d lengths (kerf %s, %s mm trimmed from each end)" % (
        fmt(s["timber_length"]), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 3, "start", "t b")
    for i, b in enumerate(boards):
        yy = y + i * 13
        svg.text(26, yy + 3, str(i + 1), 2.8, "end")
        svg.rect(30, yy, s["timber_length"] * sc, 95 * sc, "part")
        x = 30 + s["end_trim"] * sc
        for ln, pid in b["pieces"]:
            svg.rect(x, yy, ln * sc, 95 * sc, "timber")
            svg.text(x + ln * sc / 2, yy + 2.6, pid, 2.0)
            svg.text(x + ln * sc / 2, yy + 7.5, fmt(ln), 1.9)
            x += (ln + s["kerf"]) * sc
    yb = y + len(boards) * 13 + 6
    svg.text(30, yb, "Cut the long rails from the straightest lengths. Braces P07 and P08: ends marked from the assembled frames (instructions steps 4 and 6).", 2.5, "start")
    svg.text(30, yb + 5, "Brush end-grain preservative onto every cut end the same day.", 2.5, "start")
    return svg.render(dict(meta, sheet="PB-004"))


def nameplate(geo, meta):
    raw, d = geo["raw"], geo["duty"]
    svg = Svg(120, 70, "%s nameplate" % raw["id"])
    svg.rect(2, 2, 116, 66, "frame")
    svg.text(6, 11, "%s revision %s" % (raw["id"], raw["revision"]), 5, "start", "t b")
    svg.text(6, 17, "Seed propagation bench", 3.2, "start")
    svg.text(6, 25, "Rated load: %s kg/m2 spread over the top, %s kg at any point" % (
        d["distributed_load_kg_m2"], d["point_load_kg"]), 2.5, "start")
    svg.text(6, 29.5, "(%s kg in all on this top). Not a step or a seat." % fmt(round(
        d["distributed_load_kg_m2"] * geo["p"]["length"] * geo["p"]["width"] / 1e6)), 2.5, "start")
    svg.text(6, 34, "Push at the top, empty: at most %s N across, %s N along." % (
        geo["limits_N"][0], geo["limits_N"][1]), 2.5, "start")
    svg.text(6, 40, "Licence: CERN-OHL-S-2.0. Applied Commons.", 2.5, "start")
    svg.text(6, 46, "Maker: ______________________", 2.8, "start")
    svg.text(6, 52, "Build date: __________________", 2.8, "start")
    svg.text(6, 59, PB_URL % raw["id"].lower(), 2.3, "start")
    svg.text(6, 64, status_text("nameplate"), 2.3, "start", "warn")
    return svg.render(dict(meta, figure="nameplate"))


STEPS = [
    ("End frame: end legs and end rails", {"P05:0", "P05:1", "P06:0", "P06:1"}, {"P05:0", "P05:1", "P06:0", "P06:1"}),
    ("Brace onto the end frame", {"P05:0", "P05:1", "P06:0", "P06:1", "P07:0"}, {"P07:0"}),
    ("Second end frame, the same", {"P05", "P06", "P07"}, {"P05:2", "P05:3", "P06:2", "P06:3", "P07:1"}),
    ("Side frames: side legs, long rails and side brace", {"P02", "P03", "P04", "P08"}, {"P02", "P03", "P04", "P08"}),
    ("Join the end frames to the side frames", {"P02", "P03", "P04", "P05", "P06", "P07", "P08"}, {"P05", "P06", "P07"}),
    ("Slats", None, {"P01"}),
]


def step_figure(geo, meta, i):
    title, only, new = STEPS[i]
    svg = Svg(160, 120, "Step %d: %s" % (i + 1, title))
    svg.text(5, 8, "Step %d: %s" % (i + 1, title), 4, "start", "t b")
    svg.text(5, 115, "New parts shaded orange. %s revision %s, %s." % (geo["raw"]["id"], geo["raw"]["revision"], status_text("step")), 3, "start")
    sc, ox, oy = iso_fit(geo, 10, 14, 140, 92, only=only)
    draw_iso(svg, geo, ox, oy, sc, only=only, new=new)
    return svg.render(dict(meta, figure="step-%d" % (i + 1)))


# ---------------------------------------------------------------------- CAD

def stl(geo):
    out = ["solid ac_bp_pb"]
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
    out.append("endsolid ac_bp_pb")
    return "\n".join(out) + "\n"


def scad(geo):
    p = geo["p"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0",
             "// %s revision %s: %s. Generated by tools/build.py from design/parameters.json." % (
                 geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"]),
             "// A variant becomes part of the pack only through design/parameters.json and a rebuild,",
             "// which also updates the drawings, cut list, BOM, calculations and instructions.",
             "L = %s; W = %s; H = %s;   // overall length, width, height of the top" % (
                 fmt(p["length"]), fmt(p["width"]), fmt(p["height"])),
             "n_slats = %d; gap = %s; lower_rail_top = %s;" % (geo["n_slats"], fmt(round(geo["gap"], 1)),
                                                             fmt(p["lower_rail_top"])),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }",
             "module py(a0, a1, pts) { translate([0, a1, 0]) rotate([90, 0, 0]) linear_extrude(a1 - a0) polygon(pts); }"]
    colours = {"P01": "OliveDrab", "P02": "DarkKhaki", "P03": "DarkKhaki", "P04": "Tan", "P05": "Wheat",
               "P06": "DarkKhaki", "P07": "Peru", "P08": "Sienna"}
    for pt in geo["parts"]:
        lines.append("// %s %s" % (pt["id"], pt["name"]))
        for s in pt["solids"]:
            pts = ", ".join("[%.1f, %.1f]" % q for q in s["poly"])
            lines.append('color("%s") p%s(%.1f, %.1f, [%s]);' % (colours[pt["id"]], s["axis"], s["a0"], s["a1"], pts))
    return "\n".join(lines) + "\n"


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
    d = geo["duty"]
    st = res["stability"]
    lines = ["# Calculation results: %s revision %s" % (geo["raw"]["id"], geo["raw"]["revision"]), "",
             "Generated by tools/build.py with engineering/calculations/calc.py. Digital checks only:",
             "they predict, they do not prove. Physical tests are in commissioning/acceptance-tests.md.", "",
             "Self-weight %s kg (dry timber). Service class %s. Duty: %s kg/m2 over the top (%s kg in all), %s kg at one point, %s N along and %s N across at the top, %s kg on an edge." % (
                 fmt(round(geo["mass_kg"], 1)), d["service_class"], d["distributed_load_kg_m2"],
                 fmt(round(res["total_distributed_kg"])), d["point_load_kg"],
                 d["horizontal_force_length_N"], d["horizontal_force_width_N"], d["edge_point_load_kg"]), "",
             "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |",
             "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (
            c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"],
            "pass" if c["pass"] else "**FAIL**", c["notes"]))
    lines += ["", "## Stability", "",
              "Pushed at the top, the empty bench tips at %.0f N across and %.0f N along. The limits of use are %.0f N across and %.0f N along (tipping force divided by %s)." % (
                  st["width"]["tipping_force_N"], st["length"]["tipping_force_N"], st["width"]["operating_limit_N"],
                  st["length"]["operating_limit_N"], d["tipping_safety_factor"]),
              "Pressed down on the front edge, the empty bench tips at %.0f kg; on the end of the top, at %.0f kg." % (
                  st["edge_width_N"] / 9.81, st["edge_length_N"] / 9.81),
              "", "## Predictions to check in commissioning", "",
              "- Slat, %s kg at mid-span: %.2f mm" % (d["point_load_kg"], res["predictions"]["slat_point_deflection_mm"]),
              "- Upper long rail, distributed duty load, instantaneous: %.2f mm; final with creep: %.2f mm" % (
                  res["predictions"]["rail_udl_deflection_mm"], res["predictions"]["rail_udl_final_mm"]),
              "", "## Timber grade", "",
              "The checks above use %s (EN 338). With %s values the largest utilisation is %.2f (check %s). Ungraded timber has no strength class and is not covered by either." % (
                  res["grade"], res["sensitivity"]["grade"], res["sensitivity"]["max_util"], res["sensitivity"]["governing"]),
              "", "gamma_M and k_cr are nationally determined (EN 1995-1-1 2.4.1 and 6.1.7(2)) and the Estonian annex has not been read. With gamma_M = %s and k_cr * f_v,k at most %s N/mm2, the largest utilisation is %.2f (check %s): %s." % (
                  res["na_sensitivity"]["gamma_m"], fmt(res["na_sensitivity"]["fv_eff"]), res["na_sensitivity"]["max_util"],
                  res["na_sensitivity"]["governing"], "every check passes" if res["na_sensitivity"]["all_pass"] else "a check FAILS"),
              "", "## Screw set-out (EN 1995-1-1 Table 8.2, predrilled, d = %s mm)" % fmt(D_NOM), "",
              "The build stops if any distance is short. The distances are for predrilled holes: instructions.md requires a 3 mm pilot hole through the outer piece. Without predrilling some of them would be short.", "",
              "| Distance | Value (mm) | Table 8.2 minimum (mm) | Basis |", "|---|---:|---:|---|"]
    for name, v, need, basis in geo["setout"]:
        lines.append("| %s | %s | %s | %s |" % (name, fmt(round(v, 1)), fmt(round(need, 1)), basis))
    lines += ["", "Closest approach of two screw axes anywhere in the frame: %.1f mm. This is where screws driven from different faces pass each other, not a spacing in Table 8.2; the build stops below 10 mm." % geo["screw_clearance"], "",
              "## Screw capacity", "",
              "- %s, single shear, %s mm head side, %s mm point side: F_v,Rk %.0f N (mode %s), F_v,Rd %.0f N (k_mod %.2f)" % (
                  SCREW, fmt(geo["screw_t1"]), fmt(geo["screw_t2"]), res["screw"]["FvRk"], res["screw"]["mode"],
                  res["screw"]["FvRd"], res["screw"]["kmod"]),
              "", "## Assumptions", ""]
    lines += ["- " + a for a in res["assumptions"]]
    lines += ["", "## Result", "",
              ("All strength, stiffness and stability checks pass." if res["all_pass"] else
               "All strength and stiffness checks pass; **a stability check fails: the design must change before release.**")
              if res["strength_pass"] else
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


def checked(s):
    return s["price_date"] if s["price_from"] == s["price_date"] else "%s to %s" % (s["price_from"], s["price_date"])


def summary_line(s):
    if s["complete"]:
        return "Total %s EUR (%s, prices checked %s)." % (money(s["known_total_eur"]), s["region"], checked(s))
    return ("Total unknown: %s EUR for the priced lines, plus %d line(s) without a price (%s). %s, prices checked %s." % (
        money(s["known_total_eur"]), len(s["unknown_items"]), ", ".join(s["unknown_items"]), s["region"], checked(s)))


def okh(geo, bsum):
    raw, d = geo["raw"], geo["duty"]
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
        "function: %s" % q("Working-height slatted bench for seed trays and module trays in a greenhouse or polytunnel: "
                           "drains and ventilates, carries %s kg/m2 of wet trays over a %s x %s mm top, %s mm high." % (
                               d["distributed_load_kg_m2"], fmt(geo["p"]["length"]), fmt(geo["p"]["width"]),
                               fmt(geo["p"]["height"]))),
        "keywords: [%s]" % ", ".join(q(k) for k in ("propagation bench", "greenhouse bench", "seed trays", "polytunnel", "timber")),
        "bom: %s" % q("materials/bom.csv"),
        "manufacturing-instructions: %s" % q("construction/instructions.md"),
        "user-manual: %s" % q("operation/operating-guide.md"),
        "design-files: [%s]" % ", ".join(q(f) for f in ("design/cad/bench.scad", "design/cad/bench.stl",
                                                         "design/parameters.json")),
        "standard-compliance: [%s]" % ", ".join(q(s) for s in STANDARDS),
        "outer-dimensions-mm: %s" % q("%s x %s x %s" % (fmt(geo["p"]["length"]), fmt(geo["p"]["width"]), fmt(geo["p"]["height"]))),
        "cost-eur: %s" % q(summary_line(bsum)),
    ]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------- build

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_calc(pack):
    spec = importlib.util.spec_from_file_location("ac_pb_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def context(geo, res, cuts, bom_rows, bsum, boards):
    p, raw, d, fx = geo["p"], geo["raw"], geo["duty"], geo["raw"]["fixing"]
    st = res["stability"]
    part = {r["part"]: r for r in cuts}
    zm = (geo["zl"] + geo["zrb"]) / 2
    tray_rows = [{"tray": tr["name"], "size": "%s x %s" % (fmt(tr["length"]), fmt(tr["width"])),
                  "fit": tr["fit"], "layout": "%d along x %d across, the %s mm side along the bench" % (
                      int(p["length"] // tr["along"]), int(p["width"] // tr["across"]), fmt(tr["along"]))}
                 for tr in geo["trays"]]
    std, mod = geo["trays"][0], geo["trays"][2]
    n_across = int(p["width"] // std["length"])
    combo = (", or a %s mm module tray beside a %s mm standard tray" % (fmt(mod["length"]), fmt(std["width"]))
             if p["width"] >= mod["length"] + std["width"] else "")
    width_fit = "The top width %s mm takes %d standard seed trays (%s mm) end to end across it with %s mm to spare%s." % (
        fmt(p["width"]), n_across, fmt(std["length"]), fmt(p["width"] - n_across * std["length"]), combo)
    length_fit = "The length %s mm takes %d standard trays (%s mm) or %d module trays (%s mm) along it." % (
        fmt(p["length"]), int(p["length"] // std["width"]), fmt(std["width"]),
        int(p["length"] // mod["width"]), fmt(mod["width"]))
    tray_summary = "; ".join("%d x %s" % (tr["fit"], tr["name"].lower()) for tr in geo["trays"])
    ctx = {
        "width_fit": width_fit, "length_fit": length_fit, "tray_summary": tray_summary,
        "brace_du": fmt(geo["brace_du"]), "side_du": fmt(geo["side_du"]),
        "side_angle": fmt(round(math.degrees(geo["phs"]), 1)), "side_from_square": fmt(round(90 - math.degrees(geo["phs"]), 1)),
        "grade": res["grade"], "alt_grade": res["sensitivity"]["grade"], "calc_library": res["library"],
        "lower_overhang": fmt(p["timber_thickness"]),
        "rail_outer": fmt(p["width"] - 2 * p["slat_overhang"]),
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"], "quantity": raw["quantity"],
        "length": fmt(p["length"]), "width": fmt(p["width"]), "height": fmt(p["height"]),
        "lower_rail_top": fmt(p["lower_rail_top"]), "overhang": fmt(p["slat_overhang"]),
        "n_slats": geo["n_slats"], "gap": fmt(round(geo["gap"], 1)),
        "slat_span": fmt(geo["slat_span"]), "rail_span": fmt(geo["rail_span"]),
        "leg_inset": fmt(geo["e"]), "end_leg_inset": fmt(geo["e"] - p["timber_thickness"]),
        "side_leg_spread": fmt(p["length"] - 2 * geo["e"]),
        "foot_spread": fmt(mm(geo["foot_spread_y"])), "rail_top": fmt(geo["zr"]),
        "tie_z1": fmt(zm - geo["tie_z"]), "tie_z2": fmt(zm + geo["tie_z"]),
        "brace_angle": fmt(round(math.degrees(geo["phi"]), 1)), "brace_from_square": fmt(round(90 - math.degrees(geo["phi"]), 1)),
        "mass_kg": fmt(round(geo["mass_kg"])),
        "n_boards": len(boards), "stock_length": fmt(raw["stock"]["timber_length"]),
        "n_screws": screw_total(geo), "n_boxes": int(math.ceil(screw_total(geo) / 100.0)),
        "pilot": fmt(fx["pilot_hole"]),
        "group_x1": fmt(LEG_GROUP_X[0]), "group_x2": fmt(LEG_GROUP_X[1]),
        "group_z1": fmt(GROUP_Z[0]), "group_z2": fmt(GROUP_Z[1]),
        "end_y1": fmt(END_GROUP_Y[0]),
        "slat_hole_end": fmt(p["slat_overhang"] + p["timber_thickness"] / 2), "end_slat_y": fmt(END_SLAT_Y),
        "q_kg_m2": d["distributed_load_kg_m2"], "q_total_kg": fmt(round(res["total_distributed_kg"])),
        "point_kg": d["point_load_kg"], "edge_kg": d["edge_point_load_kg"],
        "h_length": d["horizontal_force_length_N"], "h_width": d["horizontal_force_width_N"],
        "sf_tip": d["tipping_safety_factor"], "service_class": d["service_class"],
        "kmod_med": "%.2f" % res["kmod"]["medium"], "kmod_short": "%.2f" % res["kmod"]["short"],
        "kdef": "%.1f" % res["kdef"],
        "tip_width_N": "%.0f" % st["width"]["tipping_force_N"], "tip_length_N": "%.0f" % st["length"]["tipping_force_N"],
        "limit_width_N": "%.0f" % st["width"]["operating_limit_N"], "limit_length_N": "%.0f" % st["length"]["operating_limit_N"],
        "edge_tip_kg": "%.0f" % (st["edge_width_N"] / 9.81), "end_tip_kg": "%.0f" % (st["edge_length_N"] / 9.81),
        "pred_slat": "%.1f" % res["predictions"]["slat_point_deflection_mm"],
        "lim_slat": "%.1f" % (1.5 * res["predictions"]["slat_point_deflection_mm"] + 0.5),
        "pred_rail": "%.1f" % res["predictions"]["rail_udl_deflection_mm"],
        "lim_rail": "%.1f" % (1.5 * res["predictions"]["rail_udl_deflection_mm"] + 0.5),
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"]),
        "governing": max(res["checks"], key=lambda c: c["utilisation"])["id"],
        "alt_util": "%.2f" % res["sensitivity"]["max_util"],
        "calc_result": "all strength, stiffness and stability checks pass" if res["all_pass"] else "A CHECK FAILS",
        "cost_line": summary_line(bsum), "known_total": money(bsum["known_total_eur"]),
        "unknown_items": ", ".join(bsum["unknown_items"]) or "none", "price_date": bsum["price_date"],
        "cut_table": md_table(cuts, CUT_FIELDS),
        "tray_table": md_table(tray_rows, ["tray", "size", "fit", "layout"],
                               ["Tray", "Size (mm)", "Fit on the top", "Layout"]),
        "bom_table": md_table(bom_rows, ["line", "item", "description", "purchase_qty", "purchase_unit", "unit_price_eur",
                                         "line_total_eur"]),
        "url": PB_URL % raw["id"].lower(),
        "standards": ", ".join("`%s`" % s for s in STANDARDS),
    }
    for pid, r in part.items():
        ctx[pid + ".length"] = r["length_mm"]
        ctx[pid + ".width"] = r["width_mm"]
        ctx[pid + ".qty"] = r["qty"]
        ctx[pid + ".stock"] = r["stock_mm"]
    return ctx


TESTS = ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]


def test_record(ctx):
    rows = [{"test": t_, "date": "", "tester": "", "revision": ctx["revision"], "as_built_changes": "",
             "measured": "", "predicted_or_limit": "", "result": "", "notes": ""} for t_ in TESTS]
    pred = {"T1": "no rocking; top level within 3 mm over its length",
            "T2": "rail <= %s mm under load; residual <= 1 mm" % ctx["lim_rail"],
            "T3": "<= %s mm" % ctx["lim_slat"], "T4": "no joint movement; returns within 2 mm",
            "T5": "no tip at %s kg on the front edge (calc tips at about %s kg)" % (ctx["edge_kg"], ctx["edge_tip_kg"]),
            "T6": "every screw stainless A2; none missing", "T7": "no standing water after 5 minutes"}
    for r in rows:
        r["predicted_or_limit"] = pred.get(r["test"], "")
    return write_csv(None, rows, ["test", "date", "tester", "revision", "as_built_changes", "measured",
                                  "predicted_or_limit", "result", "notes"])


def vendored(pack):
    base = os.path.join(pack, *LIBRARY_DIR.split("/"))
    return sorted("%s/%s" % (LIBRARY_DIR, f) for f in os.listdir(base) if f.endswith(".py"))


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
    raw = geo["raw"]
    vend = vendored(pack)
    files = []
    pdf = [PDF] if RELEASE and os.path.isfile(os.path.join(pack, PDF)) else []
    for rel in sorted(AUTHORED + DERIVED + vend + pdf):
        with open(os.path.join(pack, rel), "rb") as f:
            data = f.read()
        role = ("vendored" if rel in vend else "derived" if rel in DERIVED
                else "release" if rel in pdf else "source")
        files.append({"path": rel, "sha256": sha256(data), "bytes": len(data), "role": role, "licence": licence_for(rel)})
    p = geo["p"]
    return {
        "schema": "ac-pack-manifest/0.2",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": dict(sorted(dict(p, quantity=raw["quantity"], length=p["length"], width=p["width"],
                                    height=p["height"], n_slats=geo["n_slats"]).items())),
        "parameters_sha256_12": geo["param_hash"],
        "library_items": ["X029"],
        "library_items_note": "X029 (propagation heating bench) in part: this is the bench without the heat, with a provision for it. AC has no item for an unheated propagation bench. It carries the trays and soil blocks of A022 and serves enterprise ENT09; the AC research is in research/G-01-adopt-screen.md.",
        "graph": {"need": "plant-production", "capabilities": ["CAP09"],
                  "serves_items": ["A022"], "enterprises": ["ENT09"],
                  "implementation": "proposed: propagation bench for a greenhouse or polytunnel"},
        "selected_source": {"route": "invent", "basis": "open-design screen G-01 (research/G-01-adopt-screen.md)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "standards": STANDARDS,
        "status": {
            "release": "released" if RELEASE else "draft",
            "build_ready": bool(RELEASE),
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": [
                "no independent review recorded (engineering/review.md)",
                "no physical test evidence (evidence/README.md)",
                "treated timber offered without a stated strength class: a graded C18 (or better) stamp to be confirmed with the supplier (materials/procurement.md)",
                PDF_BLOCKER,
            ] + (["prices unknown for: %s" % ", ".join(bsum["unknown_items"])] if bsum["unknown_items"] else []),
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [q for q in DERIVED if q.startswith("design/drawings/PB-")],
            "assembly_views": [q for q in DERIVED if q.startswith("construction/figures/")],
            "cad": ["design/cad/bench.scad", "design/cad/bench.stl"],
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
            "printable_pdf": PDF if pdf else {"missing": PDF_BLOCKER},
        },
        "calculations": {"library": {"name": "accalc", "version": res["library"], "path": LIBRARY_DIR},
                         "strength_and_stiffness_pass": res["strength_pass"],
                         "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("TIP")),
                         "stability_basis": "empty bench: working forces at the top and a point load on an edge, factor %s" % geo["duty"]["tipping_safety_factor"],
                         "governing_utilisation": round(max(c["utilisation"] for c in res["checks"]), 3)},
        "cost": bsum,
        "mass_kg": round(geo["mass_kg"], 1),
        "transport": {"packed": "flat as cut parts: %s x 100 x 300 mm bundle, about %s kg" % (
            fmt(raw["stock"]["timber_length"]), fmt(round(geo["mass_kg"]))),
            "assembled": "%s x %s x %s mm, about %s kg: a two-person lift (ac-transport-dimensions, over 25 kg)" % (
                fmt(p["length"]), fmt(p["width"]), fmt(p["height"]), fmt(round(geo["mass_kg"])))},
        "safety_constraints": [
            "not a step, seat or platform",
            "loads within the rated values on the nameplate; push limits in operating-guide.md",
            "stainless screws only in service class 3; no CCA, creosote or pentachlorophenol treated timber",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": [],
        "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later"},
        "files": files,
    }


def licence_for(rel):
    if rel.endswith(".py"):
        return "GPL-3.0-or-later"
    if rel.startswith(("design/", "materials/")) or rel.endswith((".scad", ".stl")):
        return "CERN-OHL-S-2.0"
    return "CC-BY-SA-4.0"


def build(pack):
    raw = load_parameters(pack)
    geo = geometry(raw)
    geo["param_hash"] = sha256(read(pack, "design/parameters.json").encode())[:12]
    res = load_calc(pack).run(geo)
    st = res["stability"]
    geo["limits_N"] = ("%.0f" % st["width"]["operating_limit_N"], "%.0f" % st["length"]["operating_limit_N"])
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, boards = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, boards)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {}
    files["materials/cut-list.csv"] = write_csv(None, cuts, CUT_FIELDS)
    files["materials/stock-plan.csv"] = write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts",
                                                                     "used_mm", "end_trim_mm", "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    files["design/drawings/PB-001-general-arrangement.svg"] = drawing_ga(geo, meta)
    files["design/drawings/PB-002-parts.svg"] = drawing_parts(geo, meta)
    files["design/drawings/PB-003-joints.svg"] = drawing_joints(geo, meta)
    files["design/drawings/PB-004-cutting-plans.svg"] = drawing_cutting(geo, meta, boards)
    files["design/drawings/nameplate.svg"] = nameplate(geo, meta)
    for i in range(N_STEPS):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i)
    files["design/cad/bench.stl"] = stl(geo)
    files["design/cad/bench.scad"] = scad(geo)
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"],
          "mass_kg": round(geo["mass_kg"], 2), "all_pass": res["all_pass"], "strength_pass": res["strength_pass"],
          "checks": [dict(c, action=round(c["action"], 3), resistance=round(c["resistance"], 3),
                          utilisation=round(c["utilisation"], 3)) for c in res["checks"]],
          "predictions": {k: round(v, 3) for k, v in res["predictions"].items()},
          "stability": {k: ({kk: round(vv, 3) for kk, vv in v.items()} if isinstance(v, dict) else round(v, 3))
                        for k, v in res["stability"].items()},
          "screw": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in res["screw"].items()},
          "grade": res["grade"], "sensitivity": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["sensitivity"].items()},
          "setout": [{"distance": n_, "value_mm": round(v, 1), "minimum_mm": round(m_, 1), "basis": b_} for n_, v, m_, b_ in geo["setout"]],
          "trays": [{"name": tr["name"], "fit": tr["fit"]} for tr in geo["trays"]],
          "assumptions": res["assumptions"]}
    files["engineering/calculations/results.json"] = json.dumps(rj, indent=2, sort_keys=True) + "\n"
    files["engineering/calculations/results.md"] = results_md(geo, res)
    ctx = context(geo, res, cuts, bom_rows, bsum, boards)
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
        path = os.path.join(pack, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(files[rel])
    manifest = release_status(make_manifest(pack, geo, res, bsum))
    with open(os.path.join(pack, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return geo, res, bsum


def main():
    pack = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    geo, res, bsum = build(pack)
    print("built %s revision %s: %d derived files; strength/stiffness %s; stability %s; %s" % (
        geo["raw"]["id"], geo["raw"]["revision"], len(DERIVED) + 1,
        "pass" if res["strength_pass"] else "FAIL", "pass" if res["all_pass"] else "FAIL", summary_line(bsum)))


if __name__ == "__main__":
    main()
