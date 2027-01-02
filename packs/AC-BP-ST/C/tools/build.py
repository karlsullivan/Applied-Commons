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

Coordinates (mm): x along the rack from its left end, y from the front face
towards the wall, z up from the floor. Every part is a rectangular prism
extruded along x.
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

NSTEPS = 12
DERIVED = [
    "README.md", "design-basis.md", "pack.html", "okh.yml",
    "design/drawings/ST-001-general-arrangement.svg",
    "design/drawings/ST-002-parts.svg",
    "design/drawings/ST-003-joints.svg",
    "design/drawings/ST-004-cutting-plans.svg",
    "design/drawings/ST-005-cleat-wall-and-gridfinity-shelf.svg",
    "design/drawings/nameplate.svg",
    "design/cad/storage-rack.scad", "design/cad/storage-rack.stl", "design/cad/plywood-parts.dxf",
    "design/cad/cleat-wall.scad", "design/cad/cleat-wall.stl",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "construction/instructions.md",
] + ["construction/figures/step-%d.svg" % (i + 1) for i in range(NSTEPS)] + [
    "engineering/calculations/results.json", "engineering/calculations/results.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md",
]
# manifest.json is derived too and is written last, over all other files.

PACK_URL = "https://karlsullivan.github.io/Applied-Commons/pack-%s.html"
STANDARDS = ["ac-build-pack-docs"]
#: The maintainer's release decision; None while the revision is a draft.
RELEASE = None
PDF = "pack.pdf"
PDF_BLOCKER = "no printable PDF yet: it is printed from pack.html at release"
FIXED_SECTION = (45, 95)      # the screw positions are set out for this section
SCREWS = {"S5x45": 45, "S5x70": 70, "S4x30": 30, "S4x40": 40, "S5x90": 90}
WALL_SCREW = "S5x90"           # wood screw into the wall studs (anchors and cleats), no plugs
WALL_SCREW_D = 5.0
# Screw set-out (mm), fixed for the 45 x 95 section and checked against EN 1995-1-1 Table 8.2
# (lateral) and Table 8.6 (axial) in geometry().
D_NOM = 5.0                   # every frame screw is 5 mm
RUNG_END = 60.0               # rung to post: one column of screws this far from the rung's end (12 d)
BRACE_SCREW_IN = 60.0         # brace to post: two screws this far from the post's outer face, where the brace end is cut
BRACE_SCREW_DZ = 30.0         # the two brace screws at a post, one above the other
BRACE_GAP = 5                 # clearance between a brace and the slats above and below
GF_UPSTREAM = "https://github.com/kennetek/gridfinity-rebuilt-openscad"
GF_UPSTREAM_REV = "910e22d8607fd7f5f51ad5e5cbc5287a76810bfd"
GF_DIR = "design/cad/gridfinity"   # vendored unchanged from GF_UPSTREAM at GF_UPSTREAM_REV (MIT; LICENSE kept)
GF_LICENCE = {"src/external/threads-scad/threads.scad": "CC0-1.0"}  # its own header; the rest is MIT
DENSITY_C24_MEAN = 420.0      # kg/m3, EN 338:2016
PLY_MASS_M2 = 12.2            # kg/m2, 18 mm birch, Metsä Wood data
RUNG_SCREW_Z = (35.0, 60.0)   # below the rung's top edge
RAIL_SCREW_Z = 70.0           # one 5 x 90 through the top rail into each rear post, below the post top
ANCHOR_Z = (30.0, 65.0)       # anchors: two 5 x 90 through the top rail into each stud, below the rail top
ANCHOR_END = 60.0             # no anchor screw nearer the rail's end than this
FRAME_CLEAR = 10.0            # a stud whose centreline is this close to a frame's post or rung gets no anchor screws
PANEL_EDGE_Z = 35.0           # back panel screws: from the panel's top and bottom edges
PANEL_EDGE_GAP = 5            # the back panel stops this far below the top rung
LEVELS = ("timber_level_1", "timber_level_2", "shelf_level_1", "shelf_level_2", "height")
LEVEL_USE = ("timber", "timber", "shelf", "shelf", "shelf")


# --------------------------------------------------------------- parameters

PAIRS = {"sheet": ("length", "width"), "counterbore_rung": ("diameter", "depth"), "counterbore_slat": ("diameter", "depth")}


def plain(node):
    """The values of design/parameters.json, whose leaves are {value, unit, source} (ac-engineering-data/1);
    a {min, max} pair becomes [min, max]; the pairs in PAIRS become lists."""
    if not isinstance(node, dict):
        return node
    if "value" in node:
        return node["value"]
    d = {}
    for k, v in node.items():
        v = plain(v)
        d[k] = [v[n] for n in PAIRS[k]] if k in PAIRS else v
    return [d["min"], d["max"]] if set(d) == {"min", "max"} else d


def load_parameters(pack):
    with open(os.path.join(pack, "design", "parameters.json"), encoding="utf-8") as f:
        raw = plain(json.load(f))
    raw.update(raw.pop("document"))
    return raw


def status_words():
    return ("released %s" % RELEASE["date"]) if RELEASE else "draft, not yet reviewed"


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


def box(x0, x1, y0, y1, z0, z1):
    return prism("x", x0, x1, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)])


def corners(pr):
    """The prism's two end polygons as 3D points."""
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


def anchor_studs(L, zones, s, off):
    """Studs at off + i s along a top rail of length L that can take anchor screws: clear of the
    rail's ends and of every frame's rear post and top rung, which cover the rail's front face."""
    xs = [off + i * s for i in range(int((L - off) // s) + 1)]
    return [x for x in xs if ANCHOR_END <= x <= L - ANCHOR_END and
            all(x < z0 - FRAME_CLEAR or x > z1 + FRAME_CLEAR for z0, z1 in zones)]


def ec5_min(kind, alpha_deg, d=D_NOM):
    """EN 1995-1-1 minimum distances, predrilled. Table 8.2 (screws d <= 6 mm follow the nail
    rules, 8.7.1): spacing a1 along the grain, a2 across, end a3t loaded / a3c unloaded, edge
    a4t loaded / a4c unloaded; alpha is the angle between force and grain. Table 8.6, axially
    loaded screws: a1ax spacing along the grain, a1CG end and a2CG edge distance of the thread's centre."""
    a = math.radians(alpha_deg)
    return {"a1": (4 + abs(math.cos(a))) * d, "a2": (3 + abs(math.sin(a))) * d,
            "a3t": (7 + 5 * math.cos(a)) * d, "a3c": 7 * d,
            "a4t": (3 + 4 * math.sin(a)) * d, "a4c": 3 * d,
            "a1ax": 7 * d, "a1CG": 10 * d, "a2CG": 4 * d}[kind]


def geometry(raw):
    c = dict(raw["controlled"])
    c["timber_level_1"] = raw["controlled"]["timber_depth"]     # the bottom rungs stand on the floor
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    if (c["timber_thickness"], c["timber_depth"]) != FIXED_SECTION or c["ply_thickness"] != 18:
        raise SystemExit("this revision is engineered for 45 x 95 mm timber and 18 mm plywood only")
    if int(c["bays"]) != c["bays"] or int(c["slats_per_shelf"]) != c["slats_per_shelf"]:
        raise SystemExit("bays and slats_per_shelf must be whole numbers")
    t, h, tp = c["timber_thickness"], c["timber_depth"], c["ply_thickness"]
    L, n, e, H = c["length"], int(c["bays"]), c["end_overhang"], c["height"]
    n_sl, gap, slot = int(c["slats_per_shelf"]), c["slat_gap"], c["slot_width"]
    rules, fx, s = raw["rules"], raw["fixing"], raw["stock"]
    sheet_w, sheet_h = s["sheet"]

    # depth zones, from the front
    S = n_sl * h + (n_sl - 1) * gap                  # shelf and timber zone
    y_fp = (0.0, h)
    y_mp = (h + S, 2 * h + S)
    y_pan = (y_mp[1], y_mp[1] + tp)
    y_slot = (y_pan[1], y_pan[1] + slot)
    y_rp = (y_slot[1], y_slot[1] + h)
    y_rail = (y_rp[1], y_rp[1] + t)
    D = y_rail[1]

    bay = (L - 2 * e - (n + 1) * t) / n
    cc = bay + t
    if cc > rules["max_frame_spacing"]:
        raise SystemExit("frames %s mm apart: more than %s mm; add a bay or shorten the rack" % (
            fmt(round(cc, 1)), rules["max_frame_spacing"]))
    xf = [e + k * cc for k in range(n + 1)]

    lv = [c[k] for k in LEVELS]
    for i in range(1, len(lv)):
        below_top = lv[i - 1] + (t if LEVEL_USE[i - 1] == "shelf" else 0)
        need = rules["min_clear_above_timber"] if LEVEL_USE[i - 1] == "timber" else rules["min_clear_above_shelf"]
        if lv[i] - h - below_top < need:
            raise SystemExit("only %s mm clear above %s (needs %s)" % (fmt(lv[i] - h - below_top), LEVELS[i - 1], need))
    sill_top = c["timber_level_1"] + t
    sheet_top = sill_top + sheet_h
    if sheet_top + rules["min_sheet_clearance"] > H - h:
        raise SystemExit("a %s mm sheet standing in the slot does not pass under the top rungs" % sheet_h)
    panel_h = min(sheet_h - 2 * s["sheet_edge_trim"], H - h - c["timber_level_1"] - PANEL_EDGE_GAP)
    panel_w = bay + 2 * t
    if panel_w > sheet_w - 2 * s["sheet_edge_trim"]:
        raise SystemExit("the back panel does not fit the stock sheet")

    parts = []
    keys = {}

    def part(pid, name, material, length, width, thick, solids, notes="", stock_length=None, group="rack", nest=None):
        q = len(solids) * raw["quantity"]
        parts.append({"id": pid, "name": name, "material": material, "length": length, "width": width,
                      "thickness": thick, "per_unit": len(solids), "qty": q,
                      "solids": solids, "notes": notes, "group": group,
                      "nest": nest if nest is not None else [(length, width)] * q,
                      "stock_length": stock_length if stock_length is not None else length})

    def rung_x(k):
        return (xf[k] + t, xf[k] + 2 * t) if k < n else (xf[k] - t, xf[k])

    posts, long_r, short_r = [], [], []
    # rung-to-post screws: one column per post, RUNG_END from the rung's end: from the front
    # post's front face, from the middle and rear posts' rear faces (the short rungs end at
    # the middle post; the long rungs pass it, and their screws line up with the short ones)
    rung_cols = (y_fp[0] + RUNG_END, y_mp[1] - RUNG_END, y_rp[1] - RUNG_END)
    rung_joints = []         # (frame, x of the screw line, y of the screw column, z top of the rung, part id)
    for k in range(n + 1):
        for (y0, y1) in (y_fp, y_mp, y_rp):
            posts.append(box(xf[k], xf[k] + t, y0, y1, 0, H))
        rx = rung_x(k)
        for z in (c["timber_level_1"], H):
            long_r.append(box(rx[0], rx[1], 0, y_rp[1], z - h, z))
            for yc in rung_cols:
                rung_joints.append((k, sum(rx) / 2, yc, z, "P02"))
        for z in (c["timber_level_2"], c["shelf_level_1"], c["shelf_level_2"]):
            short_r.append(box(rx[0], rx[1], 0, y_mp[1], z - h, z))
            for yc in rung_cols[:2]:
                rung_joints.append((k, sum(rx) / 2, yc, z, "P03"))
    part("P01", "Post", "T45x95", H, h, t, posts, "square ends; 95 mm face front to back")
    part("P02", "Long rung", "T45x95", y_rp[1], h, t, long_r, "bottom and top of each frame; %d counterbored holes" % (3 * len(RUNG_SCREW_Z)))
    part("P03", "Short rung", "T45x95", y_mp[1], h, t, short_r, "%d counterbored holes" % (2 * len(RUNG_SCREW_Z)))
    slats, slat_y = [], [h + i * (h + gap) + h / 2 for i in range(n_sl)]
    for z in (c["shelf_level_1"], c["shelf_level_2"], H):
        for yc in slat_y:
            slats.append(box(0, L, yc - h / 2, yc + h / 2, z, z + t))
    part("P04", "Slat", "T45x95", L, h, t, slats, "laid flat; a counterbored hole over each rung")
    n_si = max(1, int((slot + gap) // (h + gap)))
    span = n_si * h + (n_si - 1) * gap
    sill_y = [sum(y_slot) / 2 - span / 2 + i * (h + gap) + h / 2 for i in range(n_si)]
    part("P05", "Sill", "T45x95", L, h, t,
         [box(0, L, yc - h / 2, yc + h / 2, c["timber_level_1"], sill_top) for yc in sill_y],
         "laid flat on the bottom rungs, in the sheet slot")
    part("P06", "Top rail", "T45x95", L, h, t, [box(0, L, y_rail[0], y_rail[1], H - h, H)],
         "on edge on the backs of the rear posts; carries the wall anchors")
    pan_bays = [0, n - 1]
    panels = [box(xf[b], xf[b + 1] + t, y_pan[0], y_pan[1], c["timber_level_1"], c["timber_level_1"] + panel_h)
              for b in pan_bays]
    part("P07", "Back panel", "PLY18", panel_w, panel_h, tp, panels, "end bays; face grain vertical")

    # frame braces across the depth: one diagonal in each shelf panel, between the front and
    # middle posts, on the face of the frame opposite the rungs. Each clears the slats above
    # and below it and keeps its ends on the posts clear of the rungs' screw zones.
    def brace_shape(z_lo, z_hi):
        run, span = y_mp[1] - h, z_hi - z_lo          # bottom edge at y = h, top edge at y = y_mp[1]
        lo_t, hi_t = 0.0, 2.0
        for _ in range(60):
            mid = (lo_t + hi_t) / 2
            if run * mid + h * math.sqrt(1 + mid * mid) > span:
                hi_t = mid
            else:
                lo_t = mid
        tt = lo_t
        v = h * math.sqrt(1 + tt * tt)
        za = z_lo - h * tt
        return tt, v, za
    brace_def = []
    for pid, below, above, zone_top in (("P08", c["shelf_level_1"], c["shelf_level_2"], c["shelf_level_2"] - h),
                                        ("P09", c["shelf_level_2"], H, H - h)):
        tt, v, za = brace_shape(below + t + BRACE_GAP, zone_top)
        if tt < 0.2:
            raise SystemExit("the %s brace would be flatter than 1 in 5; move the shelf levels apart" % pid)
        brace_def.append((pid, tt, v, za))
    braces = {pid: [] for pid, _, _, _ in brace_def}
    brace_pts = {}
    brace_screw_y = [y_fp[0] + BRACE_SCREW_IN, y_mp[1] - BRACE_SCREW_IN]   # one pair at each end, one screw above the other
    for pid, tt, v, za in brace_def:
        poly = [(0.0, za), (y_mp[1], za + y_mp[1] * tt), (y_mp[1], za + y_mp[1] * tt + v), (0.0, za + v)]
        brace_pts[pid] = [(yy, za + v / 2 + yy * tt + dz) for yy in brace_screw_y
                          for dz in (-BRACE_SCREW_DZ / 2, BRACE_SCREW_DZ / 2)]
        for (yy, zz) in brace_pts[pid]:
            post_lv = [c["timber_level_1"], c["timber_level_2"], c["shelf_level_1"], c["shelf_level_2"], H]
            for lv in post_lv:
                if lv - h - 10 < zz < lv + 10:
                    raise SystemExit("the %s brace screws would meet the rung screws" % pid)
        for k in range(n + 1):
            bx = (xf[k] - t, xf[k]) if k < n else (xf[k] + t, xf[k] + 2 * t)
            braces[pid].append(prism("x", bx[0], bx[1], poly))
    brace_info = {}
    for pid, tt, v, za in brace_def:
        ang = math.degrees(math.atan(tt))
        blen = y_mp[1] / math.cos(math.atan(tt))
        brace_info[pid] = {"t": tt, "angle": ang, "length": blen, "za": za, "v": v}
        part(pid, "Lower brace" if pid == "P08" else "Upper brace", "T45x95", round(blen), h, t, braces[pid],
             "both ends cut plumb, %.0f degrees off square and parallel; %d counterbored holes" % (ang, len(brace_pts[pid])),
             stock_length=round(blen + h * tt))

    # cleat wall and Gridfinity shelves (a separate wall module; own coordinates:
    # x along the wall from the cleats' left end, y towards the wall, z up from the floor)
    wr = raw["rules"]
    Lc, n_rows, pitch = c["cleat_length"], int(c["cleat_rows"]), c["cleat_pitch"]
    gx, gy, n_gf = int(c["gf_units_x"]), int(c["gf_units_y"]), int(c["gf_shelves"])
    for k_ in ("cleat_rows", "gf_units_x", "gf_units_y", "gf_shelves"):
        if int(c[k_]) != c[k_]:
            raise SystemExit("%s must be a whole number" % k_)
    strip = wr["cleat_strip_width"]
    cl_long = (strip + tp - s["kerf"] / math.sin(math.radians(45))) / 2.0
    cl_long = math.floor(cl_long)                      # long face of a cleat ripped from one strip
    cl_short = cl_long - tp
    y_wall = 300.0
    yc0 = y_wall - tp                                  # cleats' front faces
    yb0 = yc0 - tp                                     # back boards' front faces
    Wi = gx * wr["gf_grid"] + wr["gf_clearance"]
    Di = gy * wr["gf_grid"] + wr["gf_clearance"]
    Wo = Wi + 2 * tp
    lip_h = tp + wr["gf_lip_above_base"]
    back_h = cl_short + pitch + wr["cleat_overlap_below"]
    cheek_d = Di + 2 * tp
    y_front = yb0 - Di - tp
    z_rows = [c["cleat_lowest"] + i * pitch for i in range(n_rows)]
    wall_cleats = [prism("x", 0, Lc, [(yc0, z - cl_long), (y_wall, z - cl_long), (y_wall, z - tp), (yc0, z)])
                   for z in z_rows]
    per_row = max(1, int((Lc + 50) // (Wo + 50)))
    spots = [(i, j) for i in range(1, n_rows, 2) for j in range(per_row)]
    if n_gf > len(spots):
        raise SystemExit("%d Gridfinity shelves do not fit %d cleat rows of %s mm (every other row, %d a row)" % (
            n_gf, n_rows, fmt(Lc), per_row))
    gf = {"P11": [], "P12": [], "P13": [], "P14": [], "P15": []}
    gf_pos = []
    for (i, j) in spots[:n_gf]:
        zc = z_rows[i]
        x0 = j * (Wo + 50)
        z0 = zc - pitch - wr["cleat_overlap_below"]
        xi = (x0 + tp, x0 + tp + Wi)
        gf["P11"].append(box(xi[0], xi[1], yb0 - Di, yb0, z0, z0 + tp))
        gf["P12"].append(box(xi[0], xi[1], yb0, yc0, z0, zc + cl_short))
        gf["P13"].append(box(xi[0], xi[1], y_front, yb0 - Di, z0, z0 + lip_h))
        gf["P14"].append(prism("x", x0, x0 + Wo, [(yc0, zc), (y_wall, zc - tp), (y_wall, zc + cl_short), (yc0, zc + cl_short)]))
        cheek = [(y_front, z0), (yc0, z0), (yc0, zc + cl_short), (y_front, z0 + lip_h)]
        gf["P15"] += [prism("x", x0, x0 + tp, cheek), prism("x", x0 + tp + Wi, x0 + Wo, cheek)]
        gf_pos.append((x0, zc, z0))
    q_ = raw["quantity"]
    part("P10", "Wall cleat", "PLY18", Lc, cl_long, tp, wall_cleats,
         "ripped at 45 degrees from a %s mm strip, two cleats a strip; bevel up, sloping down to the wall" % fmt(strip),
         group="wall", nest=[(Lc, strip)] * int(math.ceil(n_rows * q_ / 2.0)))
    part("P11", "Shelf base", "PLY18", Wi, Di, tp, gf["P11"], "takes a %d x %d Gridfinity baseplate" % (gx, gy), group="wall")
    part("P12", "Shelf back", "PLY18", Wi, back_h, tp, gf["P12"], "between the cheeks", group="wall")
    part("P13", "Shelf lip", "PLY18", Wi, lip_h, tp, gf["P13"], "in front of the base", group="wall")
    part("P14", "Hanging cleat", "PLY18", Wo, cl_long, tp, gf["P14"],
         "ripped at 45 degrees from a %s mm strip, two cleats a strip; bevel down, sloping down to the wall" % fmt(strip),
         group="wall", nest=[(Wo, strip)] * int(math.ceil(n_gf * q_ / 2.0)))
    part("P15", "Shelf cheek", "PLY18", cheek_d, back_h, tp, gf["P15"],
         "tapers from %s mm at the back to %s mm at the front; two cheeks from one %s x %s piece cut on the diagonal" % (
             fmt(back_h), fmt(lip_h), fmt(cheek_d), fmt(back_h + lip_h)),
         group="wall", nest=[(cheek_d, back_h + lip_h)] * (n_gf * q_))
    # wall studs: the cleats and the top rail are screwed into the studs only
    s_st = c["stud_spacing"]
    n_ws = int((Lc - 2 * fx["cleat_end_beyond_stud"]) // s_st) + 1
    if n_ws < 2:
        raise SystemExit("a %s mm cleat does not reach two studs %s mm apart" % (fmt(Lc), fmt(s_st)))
    dw = WALL_SCREW_D
    if fx["stud_width"] / 2.0 < 4 * dw:
        raise SystemExit("a %s mm stud is too narrow for the wall screws (edge distance 4 d, EN 1995-1-1 Table 8.6)" % fmt(fx["stud_width"]))
    z_ws = 7 * dw                                      # above the cleat's bottom edge: loaded edge 7 d (8.3.1.3, Table 8.2 with sin 90)
    if cl_short - z_ws < 3 * dw:
        raise SystemExit("the cleat is too narrow for its wall screw edge distances")
    pen_cleat = SCREWS[WALL_SCREW] - tp - fx["wall_lining_max"]
    pen_rail = SCREWS[WALL_SCREW] - t - fx["wall_lining_max"]
    if min(pen_cleat, pen_rail) < 6 * dw or SCREWS[WALL_SCREW] - t > fx["stud_depth_min"]:
        raise SystemExit("wall screw penetration into the stud is out of range")
    # the rail's front face is covered at each frame by the rear post and the top rung beside it;
    # the studs can fall anywhere along the rail, so take every stud offset in 5 mm steps
    frame_zones = [(xf[k], xf[k] + 2 * t) if k < n else (xf[k] - t, xf[k] + t) for k in range(n + 1)]
    stud_sets = [anchor_studs(L, frame_zones, s_st, o) for o in range(0, int(s_st), 5)]
    n_anchors, n_anchor_min = max(len(v) for v in stud_sets), min(len(v) for v in stud_sets)
    if n_anchor_min < 2:
        raise SystemExit("the top rail can land on fewer than two studs clear of the frames (%d)" % n_anchor_min)
    rail_lever = max(min(abs(x - (xk + t / 2)) for x in v) for v in stud_sets for xk in xf)
    n_edge_b = max(2, int(math.ceil(Wi / fx["ply_edge_screw_spacing_max"])) + 1)
    n_hang = max(3, int(math.ceil(Wi / 100.0)) + 1)
    cheek_screws = {"base": 2, "back": 3, "lip": 1}

    # screws -------------------------------------------------------------
    sp_max = fx["panel_screw_spacing_max"]

    def row(lo, hi):
        m = max(2, int(math.ceil((hi - lo) / sp_max)) + 1)
        return [lo + i * (hi - lo) / (m - 1) for i in range(m)]
    rung_xc = [sum(rung_x(k)) / 2 for k in range(n + 1)]
    panel_z = row(c["timber_level_1"] + PANEL_EDGE_Z, c["timber_level_1"] + panel_h - PANEL_EDGE_Z)
    joints = [
        ("S5x70", "rung to post", len(rung_joints) * len(RUNG_SCREW_Z)),
        ("S5x70", "slat to rung", len(slats) * (n + 1)),
        ("S5x70", "sill to bottom rung", n_si * (n + 1)),
        (WALL_SCREW, "top rail to rear post", n + 1),
        ("S5x45", "back panel to middle post", len(panels) * 2 * len(panel_z)),
        ("S5x70", "brace to post", sum(len(v) * len(brace_pts[pid]) for pid, v in braces.items())),
        (WALL_SCREW, "top rail to stud", n_anchors * len(ANCHOR_Z)),
        (WALL_SCREW, "wall cleat to stud", n_rows * n_ws),
        ("S4x40", "cheek to base, back and lip", n_gf * 2 * sum(cheek_screws.values())),
        ("S4x40", "back and lip to base", n_gf * 2 * n_edge_b),
        ("S4x30", "hanging cleat to back", n_gf * n_hang),
    ]
    count = {}
    for item, _, m in joints:
        count[item] = count.get(item, 0) + m

    cb_r, cb_s = fx["counterbore_rung"], fx["counterbore_slat"]
    rung_t1, rung_t2 = t - cb_r[1], SCREWS["S5x70"] - (t - cb_r[1])
    if rung_t2 >= t:
        raise SystemExit("rung screws would come through the posts")
    if rung_t2 < 4 * 5:
        raise SystemExit("rung screws reach less than 4 d into the posts")
    slat_t2 = SCREWS["S5x70"] - (t - cb_s[1])
    if slat_t2 >= h or slat_t2 < 4 * 5:
        raise SystemExit("slat screw penetration %s mm is out of range" % fmt(slat_t2))
    rail_t2 = SCREWS[WALL_SCREW] - t
    if rail_t2 < 6 * D_NOM or rail_t2 >= h:
        raise SystemExit("the top rail screw reaches %s mm into the rear post: out of range" % fmt(rail_t2))
    # the rail screw's tip must clear the top rung's screws in the rear post
    rail_clear = math.hypot(y_rail[1] - SCREWS[WALL_SCREW] - rung_cols[2],
                            min(abs(RAIL_SCREW_Z - z) for z in RUNG_SCREW_Z))
    if rail_clear < 10.0:
        raise SystemExit("the top rail screw comes within %.1f mm of a rung screw" % rail_clear)

    # set-out against EN 1995-1-1 Table 8.2 (lateral, predrilled; screws d <= 6 mm follow the nail
    # rules, 8.7.1; plywood edges 8.3.1.3) and Table 8.6 (axial), each distance taken for the force
    # direction it must carry. A 5 mm screw in a 45 mm face cannot meet the loaded edge (7 d = 35 mm)
    # for a force across that face; those rows are marked judged and the screws are checked for
    # splitting instead (calc.py EDGE-SPLIT).
    slat_end = min(rung_xc[0], L - rung_xc[-1])
    to_rung_end = min(slat_y[0], y_mp[1] - slat_y[-1], y_rp[1] - sill_y[-1])
    setout = [
        ("rung screws: from the rung's end", RUNG_END, "a3t", 0,
         "loaded end: racking runs along the rung, and leaning sheets push the rear posts back", False),
        ("rung screws: from the rung's top edge", RUNG_SCREW_Z[0], "a4t", 90, "loaded edge: the shelf load", False),
        ("rung screws: from the rung's lower edge", h - RUNG_SCREW_Z[1], "a4c", 90,
         "unloaded under the shelf load; racking runs along the rung (a4,t at 0 deg, same value)", False),
        ("rung screws: spacing across the rung", RUNG_SCREW_Z[1] - RUNG_SCREW_Z[0], "a2", 90, "across the rung's grain", False),
        ("rung screws: spacing along the post", RUNG_SCREW_Z[1] - RUNG_SCREW_Z[0], "a1", 0,
         "the shelf load runs along the post's grain", False),
        ("rung screws: from the post's faces", min(RUNG_END, h - RUNG_END), "a4t", 90,
         "loaded edge: racking crosses the post's grain", False),
        ("rung screws: from the post's top (top rungs)", RUNG_SCREW_Z[0], "a3t", 90,
         "racking crosses the post's grain; the shelf load pushes away from the top (a3,c, same value)", False),
        ("rung screws: from the post's foot (bottom rungs)", c["timber_level_1"] - RUNG_SCREW_Z[1], "a3t", 90,
         "rung and post both stand on the floor: only horizontal force, across the post's grain", False),
        ("slat and sill screws: from the slat's edges", h / 2, "a4t", 90,
         "loaded edge: racking across the rack crosses the slat's grain", False),
        ("slat and sill screws: from the slat's ends", slat_end, "a3t", 0, "loaded end: the along-rack force runs along the slat", False),
        ("slat and sill screws: from the rung's ends", to_rung_end, "a3t", 0, "loaded end: racking runs along the rung", False),
        ("slat and sill screws: from the rung's faces", t / 2, "a4t", 90,
         "not met for the along-rack force, which crosses the rung's 45 mm edge; splitting checked (EDGE-SPLIT); "
         "racking across runs along the rung (a4,c 15)", True),
    ]
    for pid, b in brace_info.items():
        th = math.atan(b["t"])
        ap = 90 - math.degrees(th)                    # angle between the brace force and the post's grain
        setout += [
            ("%s screws: from the brace's end cut, along the grain" % pid, BRACE_SCREW_IN / math.cos(th), "a3t", 0,
             "loaded end: the brace works in tension and compression", False),
            ("%s screws: from the post's faces" % pid, min(BRACE_SCREW_IN, h - BRACE_SCREW_IN), "a4t", ap,
             "loaded edge, either face: force at %.0f deg to the post's grain" % ap, False),
            ("%s screws: spacing along the post" % pid, BRACE_SCREW_DZ, "a1", ap, "the pair in one row along the post", False),
            ("%s screws: spacing across the brace" % pid, BRACE_SCREW_DZ * math.cos(th), "a2", 0,
             "force along the brace's grain", False),
            ("%s screws: from the brace's edges" % pid, h / 2 - BRACE_SCREW_DZ / 2 * math.cos(th), "a4c", 0,
             "force along the brace's grain", False),
        ]
    setout += [
        ("panel screws: from the panel's top and bottom edges", PANEL_EDGE_Z, "a4t", 90,
         "loaded edge (plywood, 8.3.1.3): the panel's vertical couple", False),
        ("panel screws: spacing along the post", min(panel_z[i + 1] - panel_z[i] for i in range(len(panel_z) - 1)), "a1", 0,
         "the vertical couple runs along the post's grain", False),
        ("panel screws: from the post's faces and the panel's side edges", t / 2, "a4t", 90,
         "not met for the along-rack share, which crosses the post's 45 mm face; splitting checked (EDGE-SPLIT); "
         "the vertical couple runs along the grain and the edge (a4,c 15)", True),
        ("top rail screw: from the rear post's top", RAIL_SCREW_Z, "a1CG", 0,
         "axial (Table 8.6): the anchor force pulls the screw out of the post", False),
        ("top rail screw: from the rear post's faces", t / 2, "a2CG", 0, "axial (Table 8.6)", False),
        ("top rail screw: from the rail's top edge", RAIL_SCREW_Z, "a4t", 90, "loaded edge: the rail hangs on the screws", False),
        ("top rail screw: from the rail's lower edge", h - RAIL_SCREW_Z, "a4c", 90, "unloaded edge", False),
        ("anchor screws: from the stud's faces", fx["stud_width"] / 2, "a2CG", 0, "axial (Table 8.6): the anchor force", False),
        ("anchor screws: spacing along the stud", ANCHOR_Z[1] - ANCHOR_Z[0], "a1ax", 0, "axial (Table 8.6)", False),
        ("anchor screws: from the rail's top and bottom edges", min(ANCHOR_Z[0], h - ANCHOR_Z[1]), "a4c", 90,
         "the anchor force is axial; only the rail's weight acts across it", False),
        ("anchor screws: from the rail's ends", ANCHOR_END, "a3t", 0, "any force along the rail", False),
    ]
    setout = [(name, v, ec5_min(kind, a), "%s at %s deg: %s" % (kind, fmt(round(a)), why), judged)
              for name, v, kind, a, why, judged in setout]
    for name, v, need, basis, judged in setout:
        if v < need - 1e-6 and not judged:
            raise SystemExit("set-out (EN 1995-1-1 Table 8.2/8.6): %s is %s mm, less than %s mm (%s)" % (
                name, fmt(round(v, 1)), fmt(round(need, 1)), basis))

    mass, my_, part_mass, frame_mass, gf_mass = 0.0, 0.0, {}, 0.0, 0.0
    for pt in parts:
        for so in pt["solids"]:
            vol = area(so["poly"]) * (so["a1"] - so["a0"]) * 1e-9
            m_ = vol / (tp * 1e-3) * PLY_MASS_M2 if pt["material"] == "PLY18" else vol * DENSITY_C24_MEAN
            b = bbox(so)
            part_mass[pt["id"]] = m_
            if pt["group"] == "rack":
                mass += m_
                my_ += m_ * (b[1] + b[4]) / 2
    gf_mass = sum(part_mass[q] * m for q, m in (("P11", 1), ("P12", 1), ("P13", 1), ("P14", 1), ("P15", 2)))
    frame_mass = sum(part_mass[q] * m for q, m in (("P01", 3), ("P02", 2), ("P03", 3), ("P08", 1), ("P09", 1)))
    heavy = max(max(part_mass.values()), frame_mass)
    if heavy > rules["max_carry_kg"]:
        raise SystemExit("a part or a frame weighs %.1f kg: more than %s kg for one person (ac-transport-dimensions)" % (
            heavy, rules["max_carry_kg"]))

    return {
        "raw": raw, "p": c, "duty": raw["duty"], "parts": parts, "joints": joints, "count": count,
        "S": S, "D": D, "y_fp": y_fp, "y_mp": y_mp, "y_pan": y_pan, "y_slot": y_slot, "y_rp": y_rp,
        "y_rail": y_rail, "xf": xf, "bay": bay, "cc": cc, "bays_n": n, "n_frames": n + 1,
        "rung_joints": rung_joints, "rung_xc": rung_xc, "slat_y": slat_y, "sill_y": sill_y,
        "panel_z": panel_z, "pan_bays": pan_bays, "sill_top": sill_top, "sheet_top": sheet_top,
        "sheet_width": sheet_w, "sheet_height": sheet_h, "slot_width": slot,
        "panel_width": panel_w, "panel_height": panel_h, "n_panels": len(panels),
        "panel_screws_per_edge": len(panel_z), "panel_line_spacing": cc, "panel_screw_t2": SCREWS["S5x45"] - tp,
        "n_sills": n_si, "n_slats": len(slats),
        "bay_cc_length": cc, "frame_line_length": L, "rung_span": S + h, "slot_span": slot + tp + h,
        "rung_screw_t1": rung_t1, "rung_screws_per_joint": len(RUNG_SCREW_Z), "rung_screw_t2": rung_t2, "slat_screw_t2": slat_t2,
        "rail_screw_t2": rail_t2, "rail_screws_per_post": 1, "n_anchors": n_anchors,
        "rung_cols": rung_cols, "setout": setout,
        "stud": {"spacing": s_st, "width": fx["stud_width"], "depth_min": fx["stud_depth_min"], "lining": fx["wall_lining_max"],
                 "pen_cleat": pen_cleat, "pen_rail": pen_rail, "z_cleat_screw": z_ws, "frame_zones": frame_zones,
                 "n_anchor_min": n_anchor_min, "rail_lever": rail_lever,
                 "cleat_end": fx["cleat_end_beyond_stud"]},
        "post_free_length": max(c["shelf_level_1"], c["shelf_level_2"] - c["shelf_level_1"], H - c["shelf_level_2"]),
        "post_self_N": H * t * h * DENSITY_C24_MEAN * 1e-9 * 9.81,
        "rung_eccentricity": t, "rear_post_lower_z": c["timber_level_1"], "rear_post_span": H - c["timber_level_1"],
        "part_mass": part_mass, "frame_mass": frame_mass, "top_z": H + t, "x_base": xf[-1] + t - xf[0], "mass_kg": mass, "y_cg": my_ / mass,
        "braces_per_frame": len(brace_def), "brace": brace_info, "brace_pts": brace_pts, "brace_screw_y": brace_screw_y,
        "brace_fix_z": sum(z for _, z in brace_pts["P08"][:2]) / 2, "post_lever": y_mp[0],
        "levels": [c[k] for k in LEVELS], "rung_screw_z": RUNG_SCREW_Z,
        "rung_screw_dy": 0.0, "rung_screw_dz": RUNG_SCREW_Z[1] - RUNG_SCREW_Z[0],
        "wall": {"Lc": Lc, "rows": n_rows, "pitch": pitch, "z_rows": z_rows, "gx": gx, "gy": gy, "n_gf": n_gf,
                 "Wi": Wi, "Di": Di, "Wo": Wo, "lip_h": lip_h, "back_h": back_h, "cheek_d": cheek_d,
                 "cl_long": cl_long, "cl_short": cl_short, "strip": strip, "y_wall": y_wall, "yc0": yc0, "yb0": yb0,
                 "y_front": y_front, "gf_pos": gf_pos, "per_row": per_row, "n_ws": n_ws, "n_edge_b": n_edge_b,
                 "n_hang": n_hang, "cheek_screws": cheek_screws, "overlap": wr["cleat_overlap_below"],
                 "grid": wr["gf_grid"], "gf_mass": gf_mass},
    }


# ------------------------------------------------------- cut list and stock

def cut_list(geo):
    return [{"part": pt["id"], "name": pt["name"], "material": pt["material"], "qty": pt["qty"],
             "length_mm": fmt(pt["length"]), "width_mm": fmt(pt["width"]),
             "thickness_mm": fmt(pt["thickness"]), "notes": pt["notes"],
             "stock_mm": fmt(pt["stock_length"]) if pt["material"] == "T45x95" else ""} for pt in geo["parts"]]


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
                raise SystemExit("a %s mm piece does not fit the %s mm stock length" % (fmt(ln), s["timber_length"]))
            boards.append({"pieces": [(ln, pid)], "used": ln + s["kerf"]})
    rows = []
    for i, b in enumerate(boards, 1):
        rows.append({"stock": "T45x95", "board": i, "stock_length_mm": s["timber_length"],
                     "cuts": " + ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"]),
                     "used_mm": fmt(b["used"]), "end_trim_mm": fmt(s["end_trim"]), "offcut_mm": fmt(usable - b["used"])})
    sx, sy = s["sheet"]
    tr, k = s["sheet_edge_trim"], s["kerf"]
    rects = []
    for pt in geo["parts"]:
        if pt["material"] == "PLY18":
            rects += [(pt["id"], w_, h_) for (w_, h_) in pt["nest"]]
    rects.sort(key=lambda r: (-r[2], -r[1], r[0]))
    # first-fit shelf packing: rows of parts across each sheet, tallest parts first,
    # each part in the first row (on any sheet) with room for it
    layout, shelves, sheet_y = [], [], []          # shelves: [sheet, y, height, x_next]
    for pid, w, hh in rects:
        if w + 2 * tr > sx or hh + 2 * tr > sy:
            raise SystemExit("%s does not fit the stock sheet" % pid)
        for sh in shelves:
            if hh <= sh[2] and sh[3] + w <= sx - tr:
                break
        else:
            for si in range(len(layout)):
                if sheet_y[si] + hh <= sy - tr:
                    break
            else:
                layout.append([])
                sheet_y.append(tr)
                si = len(layout) - 1
            sh = [si, sheet_y[si], hh, tr]
            sheet_y[si] += hh + k
            shelves.append(sh)
        layout[sh[0]].append((pid, sh[3], sh[1], w, hh))
        sh[3] += w + k
    for i, sh in enumerate(layout, 1):
        # along the sheet's first side: the furthest part edge, an edge trimmed each side
        used = max(x + w for _, x, _, w, _ in sh) - tr
        rows.append({"stock": "PLY18", "board": i, "stock_length_mm": sx,
                     "cuts": "sheet %s x %s, in rows: " % (sx, sy) + " + ".join("%s %s x %s" % (pid, fmt(w), fmt(hh)) for pid, _, _, w, hh in sh),
                     "used_mm": fmt(used), "end_trim_mm": fmt(tr), "offcut_mm": fmt(sx - 2 * tr - used)})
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


CUT_FIELDS = ["part", "name", "material", "qty", "length_mm", "width_mm", "thickness_mm", "stock_mm",
              "per_stock_piece", "notes"]
BOM_FIELDS = ["line", "item", "parts", "description", "qty_required", "unit_required",
              "purchase_qty", "purchase_unit", "unit_price_eur", "line_total_eur",
              "vat", "price_date", "supplier", "make_buy_reuse", "notes"]


def pack_size(unit):
    m = re.match(r"(?:box|bag|pack) of (\d+)$", unit)
    return int(m.group(1)) if m else None


def screw_total(geo, item):
    return geo["count"][item] * geo["raw"]["quantity"]


def baseplate_grams(geo):
    """Estimate: 5 g of PLA per grid unit for a thin printed baseplate (not a measured figure)."""
    w = geo["wall"]
    return 5 * w["gx"] * w["gy"] * w["n_gf"]


def bom(geo, prices, boards, layout):
    pr = {r["item"]: r for r in prices}
    stock_len = geo["raw"]["stock"]["timber_length"]
    timber_mm = sum(p["stock_length"] * p["qty"] for p in geo["parts"] if p["material"] == "T45x95")
    lines = [
        ("T45x95", "P01-P06, P08, P09", timber_mm / 1000.0, "m", len(boards) * stock_len / 1000.0,
         "buy", "%d lengths of %s mm; see stock-plan.csv" % (len(boards), fmt(stock_len))),
        ("PLY18", "P07, P10-P15", len(layout), "sheet", len(layout), "buy", "see stock-plan.csv and ST-004"),
        ("S5x45", "back panels", screw_total(geo, "S5x45"), "pcs", None, "buy", "ST-003"),
        ("S5x70", "rungs, braces, slats, sills", screw_total(geo, "S5x70"), "pcs", None, "buy", "ST-003"),
        (WALL_SCREW, "top rail to rear posts; anchors: top rail into the wall studs; wall cleats into the studs",
         screw_total(geo, WALL_SCREW), "pcs", None, "buy", "ST-003, ST-005"),
        ("S4x40", "Gridfinity shelves", screw_total(geo, "S4x40"), "pcs", None, "buy", "ST-005"),
        ("S4x30", "Gridfinity shelves", screw_total(geo, "S4x30"), "pcs", None, "buy", "ST-005"),
        ("PLA", "Gridfinity baseplates", 1, "pcs", 1, "make",
         "print %d baseplates of %d x %d units from %s/ (ST-005); about %d g" % (
             geo["wall"]["n_gf"], geo["wall"]["gx"], geo["wall"]["gy"], GF_DIR, baseplate_grams(geo))),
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
    regions = list(dict.fromkeys(r["region"] for r in prices if r.get("region")))
    estimated = [r["item"] for r in prices if re.match(r"(evidenced )?estimate", r.get("note", ""))]
    summary = {"known_total_eur": round(known_total, 2), "unknown_items": unknown, "estimated_items": estimated,
               "complete": not unknown, "currency": "EUR", "region": ", ".join(regions) + ", retail",
               "price_date": max(r["price_date"] for r in prices)}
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
    svg.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (raw["id"], raw["revision"], raw["title"]), 2.6, "start")
    svg.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale_txt, sheet_of), 2.6, "start")
    svg.text(x0 + 3, y0 + 37, "Parameters %s. Licence CERN-OHL-S-2.0. Applied Commons." % geo["param_hash"], 2.6, "start")
    svg.text(20, 20, ("RELEASED %s after independent review. Physical tests not yet recorded." % RELEASE["date"]) if RELEASE else
             "DRAFT: not yet independently reviewed. Revision B is the released revision.", 4, "start", "warn")


def project(pr, view):
    """Outline in view coordinates (h, v) and a depth (larger is farther)."""
    x0, y0, z0, x1, y1, z1 = bbox(pr)
    if view == "side":                    # seen from -y: h = x, v = z
        out = pr["poly"] if pr["axis"] == "y" else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        return out, y0
    if view == "end":                     # seen from +x: h = y, v = z
        out = pr["poly"] if pr["axis"] == "x" else [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        return out, -x1
    if view == "plan":                    # seen from above: h = x, v = y
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -z1
    raise ValueError(view)


def rack_parts(geo):
    return [pt for pt in geo["parts"] if pt["group"] == "rack"]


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
    for pt in geo["parts"]:
        for si, s in enumerate(pt["solids"]):
            key = "%s:%d" % (pt["id"], si)
            if (only is None and pt["group"] != "rack") or (only is not None and pt["id"] not in only and key not in only):
                continue
            col = "#f4b183" if (pt["id"] in new or key in new) else ("#efe2c4" if pt["material"] == "PLY18" else "#f7eedb")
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
    rs = [_iso_rect(bbox(s)) for s, _ in solids(geo, only)]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc



def items_of(geo, keys=None):
    """(part id, solid, material) for every solid, or for the solid keys 'Pxx:i' / part ids given."""
    out = []
    for pt in geo["parts"]:
        for si, so in enumerate(pt["solids"]):
            if (keys is None and pt["group"] == "rack") or (keys is not None and (pt["id"] in keys or "%s:%d" % (pt["id"], si) in keys)):
                out.append((pt["id"], so, pt["material"]))
    return out


def draw_items(svg, items, view, ox, oy, sc):
    drawn = []
    for pid, so, mat in items:
        out, depth = project(so, view)
        drawn.append((-depth, pid, out, mat))
    drawn.sort(key=lambda i: (i[0], i[1]))
    for _, pid, out, mat in drawn:
        svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], "ply" if mat == "PLY18" else "timber")


def frame_keys(geo, k):
    return {"P01:%d" % (3 * k + i) for i in range(3)} | {"P02:%d" % (2 * k + i) for i in range(2)} | \
        {"P03:%d" % (3 * k + i) for i in range(3)} | {"P08:%d" % k, "P09:%d" % k}


def drawing_ga(geo, meta):
    p = geo["p"]
    H, L, D = p["height"], p["length"], geo["D"]
    top = geo["top_z"]
    svg = Svg(420, 297, "ST-001 General arrangement")
    sheet_frame(svg, geo, "ST-001", "General arrangement", "1:20 (isometric not to scale)", "1 of 5")
    sc = 0.05
    ox, oy = 35, 48 + top * sc
    svg.text(30, 36, "FRONT ELEVATION", 3, "start", "t b")
    draw_items(svg, items_of(geo), "side", ox, oy, sc)
    svg.line(ox - 3, oy, ox + L * sc + 3, oy, "thin")
    svg.dim_h(ox, ox + L * sc, oy, 8, L, "length")
    svg.dim_v(oy - top * sc, oy, ox, -6, top, "overall_height")
    svg.dims["height"] = fmt(H)
    svg.dim_h(ox + geo["xf"][0] * sc, ox + geo["xf"][1] * sc, oy - top * sc, -4, mm(geo["cc"]), "frame_spacing")
    for k, use in zip(LEVELS, LEVEL_USE):
        z = p[k]
        svg.text(ox + L * sc + 3, oy - z * sc + 1, "%s %s" % ("top shelf" if k == "height" else use, fmt(z)), 2.3, "start")
        svg.dims[k] = fmt(z)
    # plan
    py = oy + 22 + D * sc
    svg.text(30, oy + 18, "PLAN (front at the bottom)", 3, "start", "t b")
    draw_items(svg, items_of(geo), "plan", ox, py, sc)
    svg.dim_v(py - D * sc, py, ox + L * sc, 6, mm(D), "depth")
    # end view
    ex = 250
    svg.text(ex, 36, "END VIEW (front on the left)", 3, "start", "t b")
    draw_items(svg, items_of(geo), "end", ex, oy, sc)
    svg.line(ex - 3, oy, ex + D * sc + 3, oy, "thin")
    svg.dim_h(ex, ex + D * sc, oy, 8, mm(D), "depth_end")
    ys0, ys1 = geo["y_slot"]
    svg.rect(ex + ys0 * sc + 0.5, oy - geo["sheet_top"] * sc, (ys1 - ys0) * sc - 1, geo["sheet_height"] * sc, "hid")
    svg.dims["slot_width"] = fmt(geo["slot_width"])
    svg.dims["shelf_depth"] = fmt(geo["S"])
    for z, lab in ((p["timber_level_1"], "timber"), (p["timber_level_2"], "timber")):
        svg.rect(ex + 95 * sc, oy - (z + 180) * sc, geo["S"] * sc, 180 * sc, "hid")
    svg.text(ex + D * sc + 3, oy - geo["sheet_top"] * sc + 4, "sheets on edge", 2.3, "start")
    svg.text(ex + D * sc + 3, oy - (p["timber_level_1"] + 60) * sc, "timber", 2.3, "start")
    svg.text(ex + D * sc + 3, oy - (p["shelf_level_1"] + 60) * sc, "shelves", 2.3, "start")
    # isometric
    svg.text(318, 36, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, 318, 44, 85, 100)
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    ly = 166
    svg.text(250, ly, "PARTS", 3, "start", "t b")
    for i, pt in enumerate(rack_parts(geo)):
        svg.text(250, ly + 6 + i * 5, "%s  %s  x%d  %s x %s x %s" % (
            pt["id"], pt["name"], pt["qty"], fmt(pt["length"]), fmt(pt["width"]), fmt(pt["thickness"])), 2.6, "start")
    yb = ly + 6 + len(rack_parts(geo)) * 5 + 3
    svg.text(250, yb, "Mass about %s kg empty. Fixings: ST-003. Cutting: ST-004." % fmt(round(geo["mass_kg"])), 2.6, "start")
    svg.text(30, 238, "Dashed: the stored timber (two levels) and a %s x %s sheet standing on edge in the slot, which opens at both ends." % (
        geo["sheet_width"], geo["sheet_height"]), 2.6, "start")
    svg.text(30, 244, "Anchor the top rail to the wall at every frame before loading (ST-003 C).", 2.6, "start", "t b")
    svg.text(30, 250, "Braces P08 and P09 in every frame carry sideways forces across the depth; the anchors keep the rack from tipping.", 2.6, "start")
    svg.text(30, 256, "Cleat wall and Gridfinity shelves for small parts: ST-005.", 2.6, "start")
    return svg.render(dict(meta, sheet="ST-001"))


def hole(svg, x, y, r=1.0, cls="hole"):
    svg.circle(x, y, r, cls)


def drawing_parts(geo, meta):
    p, fx = geo["p"], geo["raw"]["fixing"]
    svg = Svg(420, 297, "ST-002 Parts")
    sheet_frame(svg, geo, "ST-002", "Parts", "1:10, 1:20 and 1:15 as marked", "2 of 5")
    part = {pt["id"]: pt for pt in geo["parts"]}
    x, y = 30, 46
    pt = part["P01"]
    svg.text(x, y - 3, "P01 Post: qty %d, C24 45 x 95, %s, square ends (1:10)" % (pt["qty"], fmt(pt["length"])), 3, "start", "t b")
    svg.rect(x, y, pt["length"] * 0.1, 9.5, "timber")
    svg.dim_h(x, x + pt["length"] * 0.1, y + 9.5, 5, pt["length"], "P01.length")
    svg.dim_v(y, y + 9.5, x + pt["length"] * 0.1, 4, pt["width"], "P01.width")
    y += 32
    for pid, ys in (("P02", geo["rung_cols"]), ("P03", geo["rung_cols"][:2])):
        pt = part[pid]
        svg.text(x, y - 3, "%s %s: qty %d, C24 45 x 95, %s; holes: counterbore %s mm, %s deep, then %s mm through (1:10)" % (
            pid, pt["name"], pt["qty"], fmt(pt["length"]), fmt(fx["counterbore_rung"][0]), fmt(fx["counterbore_rung"][1]),
            fmt(fx["pilot_hole_5mm_screw"])), 3, "start", "t b")
        svg.rect(x, y, pt["length"] * 0.1, 9.5, "timber")
        for yc in ys:
            for zz in RUNG_SCREW_Z:
                hole(svg, x + yc * 0.1, y + zz * 0.1, 0.6)
        svg.dim_h(x, x + pt["length"] * 0.1, y + 9.5, 5, pt["length"], pid + ".length")
        svg.dim_v(y, y + 9.5, x + pt["length"] * 0.1, 4, pt["width"], pid + ".width")
        svg.text(x + pt["length"] * 0.1 + 12, y + 4, "holes at %s mm from the front end;" % ", ".join(
            fmt(yc) for yc in ys), 2.4, "start")
        svg.text(x + pt["length"] * 0.1 + 12, y + 8, "%s and %s mm below the top edge" % (
            fmt(RUNG_SCREW_Z[0]), fmt(RUNG_SCREW_Z[1])), 2.4, "start")
        y += 30
    sc2 = 0.05
    for pid, xs, zs, label in (
            ("P04", geo["rung_xc"], [47.5], "one hole over each rung on the centreline: counterbore %s mm, %s deep, then %s mm through" % (
                fmt(fx["counterbore_slat"][0]), fmt(fx["counterbore_slat"][1]), fmt(fx["pilot_hole_5mm_screw"]))),
            ("P05", geo["rung_xc"], [47.5], "as P04"),
            ("P06", [xk + 22.5 for xk in geo["xf"]], [RAIL_SCREW_Z], "1 hole at each rear post, %s mm below the top edge, %s mm pilot, countersunk" % (
                fmt(RAIL_SCREW_Z), fmt(fx["pilot_hole_5mm_screw"])))):
        pt = part[pid]
        svg.text(x, y - 3, "%s %s: qty %d, C24 45 x 95, %s (1:20); %s" % (pid, pt["name"], pt["qty"], fmt(pt["length"]), label),
                 3, "start", "t b")
        svg.rect(x, y, pt["length"] * sc2, 95 * sc2, "timber")
        for xx in xs:
            for zz in zs:
                hole(svg, x + xx * sc2, y + zz * sc2, 0.5)
        svg.dim_h(x, x + pt["length"] * sc2, y + 95 * sc2, 5, pt["length"], pid + ".length")
        svg.dims[pid + ".width"] = fmt(pt["width"])
        y += 26
    svg.text(x, y, "Hole stations along P04, P05 and P06 from the left end: %s mm (rungs); %s mm (rear posts)." % (
        ", ".join(fmt(v) for v in geo["rung_xc"]), ", ".join(fmt(xk + 22.5) for xk in geo["xf"])), 2.4, "start")
    # back panel
    pt = part["P07"]
    sc3 = 1 / 15.0
    gx, gy = 300, 52
    svg.text(gx, gy - 8, "P07 Back panel: qty %d, birch plywood 18 (1:15)" % pt["qty"], 3, "start", "t b")
    svg.rect(gx, gy, pt["length"] * sc3, pt["width"] * sc3, "ply")
    for xx in (22.5, pt["length"] - 22.5):
        for zz in geo["panel_z"]:
            hole(svg, gx + xx * sc3, gy + (pt["width"] - (zz - p["timber_level_1"])) * sc3, 0.6)
    svg.dim_h(gx, gx + pt["length"] * sc3, gy + pt["width"] * sc3, 5, pt["length"], "P07.length")
    svg.dim_v(gy, gy + pt["width"] * sc3, gx + pt["length"] * sc3, 4, pt["width"], "P07.width")
    svg.text(gx, gy + pt["width"] * sc3 + 13, "2 rows of %d holes, 22.5 mm in from each side edge," % len(geo["panel_z"]), 2.4, "start")
    svg.text(gx, gy + pt["width"] * sc3 + 17, "%s mm from top and bottom, evenly spaced; %s mm, countersunk." % (
        fmt(PANEL_EDGE_Z), fmt(fx["pilot_hole_5mm_screw"])), 2.4, "start")
    svg.text(gx, gy + pt["width"] * sc3 + 21, "Hole positions for marking or CNC: design/cad/plywood-parts.dxf.", 2.4, "start")
    # braces
    by = gy + pt["width"] * sc3 + 30
    for pid in ("P08", "P09"):
        pt, bi = part[pid], geo["brace"][pid]
        o = 95 * bi["t"]
        Lb = pt["length"]
        svg.text(gx, by - 4, "%s %s: qty %d, C24 45 x 95, %s on the long edges (1:10)" % (
            pid, pt["name"], pt["qty"], fmt(Lb)), 3, "start", "t b")
        pts = [(0, 9.5), (Lb * 0.1, 9.5), ((Lb + o) * 0.1, 0), (o * 0.1, 0)]
        svg.poly([(gx + a, by + b) for a, b in pts], "timber")
        th = math.atan(bi["t"])
        # a pair at each end, BRACE_SCREW_IN from the plumb cut measured square to the post,
        # BRACE_SCREW_DZ apart plumb: along the axis +-dz/2 sin, across it +-dz/2 cos
        along = [o / 2 + ys / math.cos(th) + s * BRACE_SCREW_DZ / 2 * math.sin(th)
                 for ys in geo["brace_screw_y"] for s in (-1, 1)]
        across = [s * BRACE_SCREW_DZ / 2 * math.cos(th) for ys in geo["brace_screw_y"] for s in (-1, 1)]
        for u, v in zip(along, across):
            hole(svg, gx + u * 0.1, by + 4.75 - v * 0.1, 0.6)
        svg.dim_h(gx, gx + Lb * 0.1, by + 9.5, 5, Lb, pid + ".length")
        svg.dim_v(by, by + 9.5, gx + (Lb + o) * 0.1, 4, pt["width"], pid + ".width")
        svg.text(gx, by + 20, "ends plumb, %.1f deg off square, parallel; holes in pairs at %s mm along the axis" % (
            bi["angle"], ", ".join(fmt(round(u)) for u in along)), 2.2, "start")
        svg.text(gx, by + 23.5, "from the sharp corner at the left end, %s mm either side of the centreline; counterbore as P02" % (
            fmt(round(BRACE_SCREW_DZ / 2 * math.cos(th), 1))), 2.2, "start")
        by += 33
    return svg.render(dict(meta, sheet="ST-002"))


def drawing_joints(geo, meta):
    p, fx = geo["p"], geo["raw"]["fixing"]
    H = p["height"]
    svg = Svg(420, 297, "ST-003 Joints and fixings")
    sheet_frame(svg, geo, "ST-003", "Joints and fixings", "1:10, 1:2 and 1:5 as marked", "3 of 5")
    sc = 0.1
    ox, oy = 30, 42 + geo["top_z"] * sc
    k = 1 if geo["bays_n"] > 1 else 0
    svg.text(30, 34, "A  Inner frame from the end (1:10): rung and brace screws (red)", 3, "start", "t b")
    keys = frame_keys(geo, k) | {"P04", "P05", "P06", "P07"}
    draw_items(svg, items_of(geo, keys), "end", ox, oy, sc)
    for (kk, xx, yy, zz, pid) in geo["rung_joints"]:
        if kk == k:
            for dz in RUNG_SCREW_Z:
                hole(svg, ox + yy * sc, oy - (zz - dz) * sc, 0.6)
    for pid_ in ("P08", "P09"):
        for (yy, zz) in geo["brace_pts"][pid_]:
            hole(svg, ox + yy * sc, oy - zz * sc, 0.6)
    svg.line(ox - 3, oy, ox + geo["D"] * sc + 3, oy, "thin")
    # B: rung to post, plan
    s2 = 0.5
    bx, by = 165, 50
    svg.text(bx, 34, "B  Rung to post, plan (1:2)", 3, "start", "t b")
    svg.rect(bx, by, 45 * s2, 95 * s2, "timber")
    svg.rect(bx + 45 * s2, by, 45 * s2, 150 * s2, "timber")
    cb = fx["counterbore_rung"]
    x_out = bx + 90 * s2
    yy = by + RUNG_END * s2
    svg.rect(x_out - cb[1] * s2, yy - cb[0] / 2 * s2, cb[1] * s2, cb[0] * s2, "hole")
    svg.line(x_out - cb[1] * s2, yy, x_out - cb[1] * s2 - SCREWS["S5x70"] * s2, yy, "hole")
    yc = by + 47.5 * s2
    svg.text(bx + 22.5 * s2, by - 2, "post", 2.4)
    svg.text(bx + 67.5 * s2, by + 150 * s2 + 4, "rung", 2.4)
    svg.text(bx + 100 * s2, yc - 4, "5 x 70, counterbore %s dia, %s deep" % (fmt(cb[0]), fmt(cb[1])), 2.4, "start")
    svg.text(bx + 100 * s2, yc + 1, "tip %s mm into the post, %s mm short of its far face" % (
        fmt(geo["rung_screw_t2"]), fmt(45 - geo["rung_screw_t2"])), 2.4, "start")
    svg.text(bx + 100 * s2, yc + 6, "2 per joint, one above the other, %s mm from the rung's end:" % fmt(RUNG_END), 2.4, "start")
    svg.text(bx + 100 * s2, yc + 10, "front post: from its front face (drawn); middle and rear", 2.4, "start")
    svg.text(bx + 100 * s2, yc + 14, "posts: from their rear faces; %s and %s mm below the rung top" % (
        fmt(RUNG_SCREW_Z[0]), fmt(RUNG_SCREW_Z[1])), 2.4, "start")
    # C: top rear corner and anchor
    s5 = 0.2
    cx, cy = 290, 80 + 250 * s5
    y0 = geo["y_rp"][0] - 60
    svg.text(cx, 34, "C  Top rail and wall anchor, end view (1:5)", 3, "start", "t b")

    def cv(y, z):
        return cx + (y - y0) * s5, cy - (z - (H - 250)) * s5
    for (ya, yb, za, zb, cls) in ((geo["y_rp"][0], geo["y_rp"][1], H - 250, H, "timber"),
                                  (geo["y_rail"][0], geo["y_rail"][1], H - 95, H, "timber")):
        a, b = cv(ya, zb), cv(yb, za)
        svg.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], cls)
    a, b = cv(y0, H), cv(geo["y_rp"][1], H - 95)
    svg.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], "hid")
    wall = cv(geo["D"], 0)[0]
    svg.line(wall, cv(0, H + 40)[1], wall, cv(0, H - 250)[1], "frame")
    st_ = geo["stud"]
    a, b = cv(geo["D"] + st_["lining"], H + 160), cv(geo["D"] + st_["lining"] + st_["depth_min"], H - 250)
    svg.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], "hid")
    svg.text(b[0] + 2, cv(0, H - 200)[1], "stud", 2.4, "start")
    svg.text(wall - 1, cv(0, H + 165)[1], "wall face", 2.4, "end")
    for dz in ANCHOR_Z:
        a, b = cv(geo["y_rail"][0], H - dz), cv(geo["y_rail"][0] + SCREWS[WALL_SCREW], H - dz)
        svg.line(a[0], a[1], b[0], b[1], "hid")
    a, b = cv(geo["y_rail"][1], H - RAIL_SCREW_Z), cv(geo["y_rail"][1] - SCREWS[WALL_SCREW], H - RAIL_SCREW_Z)
    svg.line(a[0], a[1], b[0], b[1], "hole")
    svg.text(cx, cy + 6, "rear post, top rung (dashed, beside it), top rail against the wall", 2.4, "start")
    svg.text(cx, cy + 10, "1 x HBS 5 x 90 through the rail into each rear post, %s mm below the top (red);" % fmt(RAIL_SCREW_Z), 2.4, "start")
    svg.text(cx, cy + 14, "anchors between the frames (dashed): 2 x 5 x 90 into a stud, %s and %s mm down, %s mm in" % (
        fmt(ANCHOR_Z[0]), fmt(ANCHOR_Z[1]), fmt(st_["pen_rail"])), 2.4, "start")
    # J: top rail on the wall, seen from behind the wall face, with the studs and the anchor screws
    sj = 0.02
    jx, jy = 145, 266
    L_r = p["length"]
    s_st = st_["spacing"]
    zb = H - 95

    def jv(x, z):
        return jx + x * sj, jy - (z - zb) * sj
    svg.text(jx, 232, "J  Top rail and studs, wall side (1:50)", 3, "start", "t b")
    a, b = jv(0, H), jv(L_r, zb)
    svg.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], "timber")
    xs_st = [s_st / 2 + i * s_st for i in range(int((L_r - s_st / 2) // s_st) + 1)]
    used = anchor_studs(L_r, st_["frame_zones"], s_st, s_st / 2)
    for xs in xs_st:
        for e in (-st_["width"] / 2, st_["width"] / 2):
            u, v0 = jv(xs + e, H + 400)
            svg.line(u, v0, u, jv(0, zb - 150)[1], "hid")
    for xs in used:
        for dz in ANCHOR_Z:
            u, v = jv(xs, H - dz)
            hole(svg, u, v, 0.4)
    for z0, z1 in st_["frame_zones"]:
        a, b = jv(z0, H), jv(z1, zb)
        svg.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], "hid")
    if len(used) > geo["n_anchors"]:
        raise SystemExit("ST-003 J shows more anchor screws than the BOM holds")
    u0, u1 = jv(xs_st[0], 0)[0], jv(xs_st[1], 0)[0]
    yd = jv(0, H + 400)[1] - 2
    svg.line(u0, yd, u1, yd, "dim")
    svg.text((u0 + u1) / 2, yd - 1, "%s" % fmt(s_st), 2.2)
    for i_, t_ in enumerate((
            "Studs (dashed) at %s mm centres, the first drawn %s mm from" % (fmt(s_st), fmt(s_st / 2)),
            "the rail's end; frames behind the rail dashed. Anchors: 2 screws",
            "5 x 90 at every stud clear of the frames by %s mm and %s mm" % (fmt(FRAME_CLEAR), fmt(ANCHOR_END)),
            "or more from the rail's ends (%d here; %d to %d as the studs fall)." % (
                len(used), st_["n_anchor_min"], geo["n_anchors"]))):
        svg.text(jx, jy + 5 + 3.3 * i_, t_, 2.2, "start")
    svg.dims["stud_spacing"] = fmt(s_st)
    ny0 = 150
    n = geo["raw"]["quantity"]
    notes = [
        "D  Rungs P02 and P03 lap onto the side of the posts: on the inner side at the end frames, on the right-hand side at the others (ST-001).",
        "E  Slats P04 and sills P05 to each rung they cross: 1 screw 5 x 70 down through a %s mm counterbore %s deep, so it reaches %s mm into the rung." % (
            fmt(fx["counterbore_slat"][0]), fmt(fx["counterbore_slat"][1]), fmt(geo["slat_screw_t2"])),
        "F  Back panels P07 to the rear faces of the middle posts, end bays only: 5 x 45, 2 rows of %d, 22.5 mm from the panel's side edges, %s mm from its top and bottom." % (
            geo["panel_screws_per_edge"], fmt(PANEL_EDGE_Z)),
        "G  Top rail P06 to the rear posts: 1 screw 5 x 90 at each post, %s mm below the top, %s mm pilot." % (
            fmt(RAIL_SCREW_Z), fmt(fx["pilot_hole_5mm_screw"])),
        "H  Wall anchors: at every stud behind the top rail clear of the frames, 2 screws 5 x 90 through the rail into the stud, on its centreline, %s and %s mm" % (
            fmt(ANCHOR_Z[0]), fmt(ANCHOR_Z[1])),
        "   below the rail top, driven from the front of the rail; %d to %d studs as they fall (%s mm apart). Find the studs first; fix only into studs, no plugs." % (
            geo["stud"]["n_anchor_min"], geo["n_anchors"], fmt(geo["stud"]["spacing"])),
        "I  Braces P08 and P09 on the face of each frame opposite the rungs, ends flush with the outer faces of the front and middle posts:",
        "   2 screws 5 x 70 at each end through %s mm counterbores, %s mm in from the post's outer face, %s mm apart one above the other," % (
            fmt(fx["counterbore_rung"][0]), fmt(BRACE_SCREW_IN), fmt(BRACE_SCREW_DZ)),
        "   centred on the brace's centreline. Rung and brace screws meet the set-out of EN 1995-1-1 Table 8.2 (results.md, Screw set-out).",
        "Screws 5 x 45, 5 x 70 and 5 x 90: Rotho Blaas HBS structural screws (ETA-11/0030), %s mm pilots." % fmt(fx["pilot_hole_5mm_screw"]),
        "Screw counts: 5 x 45: %d; 5 x 70: %d; 5 x 90: %d, with the cleat wall's (see materials/bom.csv)." % (
            screw_total(geo, "S5x45"), screw_total(geo, "S5x70"), screw_total(geo, WALL_SCREW)),
        "No glue: the rack comes apart for moving.",
    ]
    for i, t_ in enumerate(notes):
        svg.text(160, ny0 + i * 7, t_, 2.6, "start")
    for item in ("S5x45", "S5x70", WALL_SCREW):
        svg.dims["screw_count." + item] = str(screw_total(geo, item))
    return svg.render(dict(meta, sheet="ST-003"))


def drawing_cutting(geo, meta, boards, layout):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "ST-004 Cutting plans")
    sheet_frame(svg, geo, "ST-004", "Cutting plans", "1:20", "4 of 5")
    sc = 0.05
    y = 40
    svg.text(30, y - 6, "Timber 45 x 95 C24, stock length %s mm: %d lengths (kerf %s, %s mm trimmed from each end)" % (
        fmt(s["timber_length"]), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 3, "start", "t b")
    groups = []
    for b in boards:
        key = tuple(b["pieces"])
        if groups and groups[-1][0] == key:
            groups[-1][1] += 1
        else:
            groups.append([key, 1])
    for i, (pieces, cnt) in enumerate(groups):
        yy = y + i * 11
        svg.text(26, yy + 3.5, "x%d" % cnt, 2.8, "end")
        svg.rect(30, yy, s["timber_length"] * sc, 95 * sc, "part")
        x = 30 + s["end_trim"] * sc
        for ln, pid in pieces:
            svg.rect(x, yy, ln * sc, 95 * sc, "timber")
            svg.text(x + ln * sc / 2, yy + 3.4, "%s %s" % (pid, fmt(ln)), 2.2)
            x += (ln + s["kerf"]) * sc
    sx, sy = s["sheet"]
    y2 = y + len(groups) * 11 + 14
    for si, sheet in enumerate(layout):
        x0 = 30 + si * (sx * sc + 20)
        svg.text(x0, y2 - 4, "Plywood sheet %d: %s x %s x 18" % (si + 1, sx, sy), 3, "start", "t b")
        svg.rect(x0, y2, sx * sc, sy * sc, "part")
        for pid, px, py, w, hh in sheet:
            svg.rect(x0 + px * sc, y2 + py * sc, w * sc, hh * sc, "ply")
            big = w * sc > 24 and hh * sc > 5
            fs = 2.4 if big else min(1.6, hh * sc * 0.75)
            svg.text(x0 + (px + w / 2) * sc, y2 + (py + hh / 2) * sc + fs * 0.33,
                     "%s %s x %s" % (pid, fmt(w), fmt(hh)) if big else pid, fs)
    svg.text(30, y2 + sy * sc + 7, "Cut the posts first, then the rungs and braces from the offcuts (materials/stock-plan.csv lists every piece).", 2.4, "start")
    svg.text(30, y2 + sy * sc + 11, "Plywood: P10 and P14 are strips, each ripped into two cleats; P15 is a piece cut on the diagonal into two cheeks (ST-005).", 2.4, "start")
    return svg.render(dict(meta, sheet="ST-004"))


def wall_keys(geo):
    return {pt["id"] for pt in geo["parts"] if pt["group"] == "wall"}


def drawing_wall(geo, meta):
    w, fx = geo["wall"], geo["raw"]["fixing"]
    part = {pt["id"]: pt for pt in geo["parts"]}
    svg = Svg(420, 297, "ST-005 Cleat wall and Gridfinity shelf")
    sheet_frame(svg, geo, "ST-005", "Cleat wall and Gridfinity shelf", "1:10, 1:4, 1:2 and 1:5 as marked", "5 of 5")
    # A: front view of the cleat wall with its shelves
    sc = 0.1
    ox, oy = 30, 220
    svg.text(30, 36, "A  Cleat wall with %d shelves, front view (1:10)" % w["n_gf"], 3, "start", "t b")
    draw_items(svg, items_of(geo, wall_keys(geo)), "side", ox, oy, sc)
    st_ = geo["stud"]
    z_lo, z_hi = w["z_rows"][0] - w["cl_long"] - 60, w["z_rows"][-1] + 60
    for i_ in range(w["n_ws"]):
        xs = st_["cleat_end"] + i_ * st_["spacing"]
        for e in (-st_["width"] / 2, st_["width"] / 2):
            svg.line(ox + (xs + e) * sc, oy - z_lo * sc, ox + (xs + e) * sc, oy - z_hi * sc, "hid")
        for z in w["z_rows"]:
            hole(svg, ox + xs * sc, oy - (z - w["cl_long"] + st_["z_cleat_screw"]) * sc, 0.5)
    svg.dim_h(ox, ox + w["Lc"] * sc, oy - (w["z_rows"][-1]) * sc, -4, w["Lc"], "cleat_length")
    z0, z1 = w["z_rows"][-2], w["z_rows"][-1]
    svg.dim_v(oy - z1 * sc, oy - z0 * sc, ox + w["Lc"] * sc, 6, w["pitch"], "cleat_pitch")
    ya = oy - (w["z_rows"][0] - w["cl_long"]) * sc
    svg.text(ox, ya + 7, "Cleat tops at %s mm above the floor (%d rows)." % (
        ", ".join(fmt(z) for z in w["z_rows"]), w["rows"]), 2.4, "start")
    svg.text(ox, ya + 11, "Hang a shelf on any row but the lowest; it bears on the row below. Leave a row free above each shelf.", 2.4, "start")
    svg.text(ox, ya + 15, "Studs dashed, at %s mm centres; one screw 5 x 90 into each, on its centreline (red)." % fmt(geo["stud"]["spacing"]), 2.4, "start")
    # B: section through a shelf on its cleat
    s4 = 0.25
    x0, zc, zb = w["gf_pos"][0]
    i = w["z_rows"].index(zc)
    bx, by = 170 - w["y_front"] * s4, 135 + (zc - w["pitch"] - w["cl_long"]) * s4
    svg.text(165, 36, "B  Section (1:4)", 3, "start", "t b")
    keys = {"P10:%d" % (i - 1), "P10:%d" % i, "P11:0", "P12:0", "P13:0", "P14:0", "P15:0"}
    draw_items(svg, items_of(geo, keys), "end", bx, by, s4)
    wy = bx + w["y_wall"] * s4
    svg.line(wy, by - (zc + 120) * s4, wy, by - (zc - w["pitch"] - w["cl_long"] - 20) * s4, "frame")
    svg.text(wy + 1.5, by - (zc + 100) * s4, "wall", 2.4, "start")
    svg.dim_v(by - (zc + w["cl_short"]) * s4, by - zb * s4, bx + w["y_front"] * s4, -5, w["back_h"], "back_height")
    svg.dim_h(bx + (w["yb0"] - w["Di"]) * s4, bx + w["yb0"] * s4, by - zb * s4, 6, w["Di"], "base_depth")
    gx_c = bx + (w["yb0"] - w["Di"]) * s4
    for kk in range(w["gy"] + 1):
        svg.line(gx_c + (0.5 + kk * w["grid"]) * s4, by - (zb + 18) * s4, gx_c + (0.5 + kk * w["grid"]) * s4, by - (zb + 23) * s4, "thin")
    svg.text(165, by + 12, "Dashed grid: Gridfinity units of %s mm on the base." % fmt(w["grid"]), 2.2, "start")
    # C: cleat strip
    s2 = 0.5
    cx, cy = 250, 50
    svg.text(245, 36, "C  Cleat strip (1:2)", 3, "start", "t b")
    svg.rect(cx, cy, 18 * s2, w["strip"] * s2, "ply")
    svg.line(cx, cy + (w["strip"] - w["cl_long"]) * s2, cx + 18 * s2, cy + (w["strip"] - w["cl_long"] - 18) * s2, "hole")
    svg.dim_v(cy, cy + w["strip"] * s2, cx + 18 * s2, 5, w["strip"], "cleat_strip")
    svg.text(cx, cy + w["strip"] * s2 + 5, "rip at 45 degrees:", 2.2, "start")
    svg.text(cx, cy + w["strip"] * s2 + 8.5, "two cleats %s / %s mm" % (fmt(w["cl_long"]), fmt(w["cl_short"])), 2.2, "start")
    svg.dims["cleat_long_face"] = fmt(w["cl_long"])
    # iso
    svg.text(300, 36, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, 300, 44, 105, 92, wall_keys(geo))
    draw_iso(svg, geo, ox_i, oy_i, sc_i, only=wall_keys(geo))
    # D: shelf parts
    s5 = 0.2
    svg.text(30, 158, "D  Shelf parts, birch plywood 18 (1:5)", 3, "start", "t b")
    col2 = 30 + w["Wi"] * s5 + 14
    spots = {"P12": (30, 166), "P11": (col2, 166), "P13": (col2, 166 + w["Di"] * s5 + 14),
             "P14": (30, 166 + w["back_h"] * s5 + 14)}
    for pid in ("P12", "P11", "P13", "P14"):
        pt = part[pid]
        px, py = spots[pid]
        svg.rect(px, py, pt["length"] * s5, pt["width"] * s5, "ply")
        svg.text(px, py - 1.5, "%s %s x%d" % (pid, pt["name"].lower(), pt["qty"]), 2.4, "start")
        if pid == "P11":
            for kk in range(w["gx"] + 1):
                xx = px + (0.5 + kk * w["grid"]) * s5
                svg.line(xx, py, xx, py + pt["width"] * s5, "hid")
            for kk in range(w["gy"] + 1):
                yy = py + (0.5 + kk * w["grid"]) * s5
                svg.line(px, yy, px + pt["length"] * s5, yy, "hid")
        svg.dim_h(px, px + pt["length"] * s5, py + pt["width"] * s5, 4, pt["length"], pid + ".length")
        svg.dim_v(py, py + pt["width"] * s5, px + pt["length"] * s5, 3, pt["width"], pid + ".width")
    pt = part["P15"]
    px = col2 + w["Wi"] * s5 + 16
    py = 166
    cw, ch = pt["length"] * s5, (w["back_h"] + w["lip_h"]) * s5
    svg.rect(px, py, cw, ch, "ply")
    svg.line(px, py + ch - w["back_h"] * s5, px + cw, py + ch - w["lip_h"] * s5, "hole")
    svg.text(px, py - 1.5, "P15 cheeks x%d: two from each piece" % pt["qty"], 2.4, "start")
    svg.dim_h(px, px + cw, py + ch, 4, pt["length"], "P15.length")
    svg.dim_v(py + ch - w["back_h"] * s5, py + ch, px - 0.1, -3, pt["width"], "P15.width")
    svg.dims["P10.length"] = fmt(part["P10"]["length"])
    svg.dims["P10.width"] = fmt(part["P10"]["width"])
    svg.dims["gf_units"] = "%d x %d" % (w["gx"], w["gy"])
    # notes
    n_ch = w["cheek_screws"]
    notes = [
        "Gridfinity: the base takes a %d x %d baseplate (%s mm grid; inside %s x %s mm). Print the baseplate and bins from %s/," % (
            w["gx"], w["gy"], fmt(w["grid"]), fmt(w["Wi"]), fmt(w["Di"]), GF_DIR),
        "   copied unchanged from %s, revision %s (MIT licence, in that folder)." % (GF_UPSTREAM, GF_UPSTREAM_REV[:12]),
        "Rated %s kg a shelf: %s kg per grid unit, evenly spread. Mass of the empty shelf about %.1f kg." % (
            fmt(geo["duty"]["gf_load_kg_per_unit"] * w["gx"] * w["gy"]), fmt(geo["duty"]["gf_load_kg_per_unit"]), w["gf_mass"]),
        "Cheeks P15 to base, back and lip: 4 x 40, %d, %d and %d a side, %s mm pilots, 9 mm from the cheek's edges." % (
            n_ch["base"], n_ch["back"], n_ch["lip"], fmt(fx["pilot_hole_4mm_screw"])),
        "Back P12 and lip P13 to the base: 4 x 40, %d each, through their faces into the base's edges." % w["n_edge_b"],
        "Hanging cleat P14 to the back of P12: 4 x 30, %d, from the cleat side, %s mm from its top; bevel down, sloping to the wall." % (
            w["n_hang"], fmt(w["cl_short"] / 2)),
        "Wall cleats P10: bevel up, sloping down to the wall; a screw 5 x 90 into every stud (%d a cleat, studs %s mm apart), %s mm above" % (
            w["n_ws"], fmt(geo["stud"]["spacing"]), fmt(geo["stud"]["z_cleat_screw"])),
        "   the cleat's bottom edge, on the stud centreline; cleat ends %s mm beyond the outer studs. Find the studs first; no plugs." % fmt(geo["stud"]["cleat_end"]),
        "Timber-frame wall: studs at least %s x %s mm, lining up to %s mm; level each cleat; keep the rows %s mm apart." % (
            fmt(geo["stud"]["width"]), fmt(geo["stud"]["depth_min"]), fmt(geo["stud"]["lining"]), fmt(w["pitch"])),
        "Screw counts: 4 x 40: %d; 4 x 30: %d; 5 x 90 for the cleats: %d (see materials/bom.csv)." % (
            screw_total(geo, "S4x40"), screw_total(geo, "S4x30"), w["rows"] * w["n_ws"]),
    ]
    for k_, t_ in enumerate(notes):
        svg.text(235 if k_ else 235, 160 + k_ * 7, t_, 2.3, "start")
    for item in ("S4x40", "S4x30"):
        svg.dims["screw_count." + item] = str(screw_total(geo, item))
    return svg.render(dict(meta, sheet="ST-005"))


def nameplate(geo, meta):
    raw, d = geo["raw"], geo["duty"]
    svg = Svg(120, 74, "Nameplate %s revision %s" % (raw["id"], raw["revision"]))
    svg.rect(1, 1, 118, 72, "frame")
    lines = [
        ("%s revision %s" % (raw["id"], raw["revision"]), 4.2, "t b"),
        ("Workshop storage rack, Applied Commons", 3.0, "t"),
        ("Hardware CERN-OHL-S-2.0; documents CC-BY-SA-4.0", 2.6, "t"),
        ("Rated loads (evenly spread):", 2.8, "t b"),
        ("each shelf, each bay: %s kg" % d["shelf_load_kg_per_bay"], 2.8, "t"),
        ("each timber level, whole length: %s kg" % d["timber_level_load_kg"], 2.8, "t"),
        ("sheet slot: %s kg (sheets on edge)" % d["sheet_load_kg"], 2.8, "t"),
        ("Anchored to the wall at every frame. Do not climb.", 2.8, "warn"),
        ("Maker: ______________________", 2.8, "t"),
        ("Build date: _________________", 2.8, "t"),
        (PACK_URL % raw["id"].lower(), 2.4, "t"),
    ]
    for i, (s, size, cls) in enumerate(lines):
        svg.text(5, 8 + i * 6.1, s, size, "start", cls)
    return svg.render(dict(meta, figure="nameplate"))


def iso_steps(geo):
    n = geo["bays_n"]
    f0 = frame_keys(geo, 0)
    frames = set().union(*[frame_keys(geo, k) for k in range(n + 1)])
    n_sl = geo["p"]["slats_per_shelf"]
    top_slats = {"P04:%d" % i for i in range(2 * n_sl, 3 * n_sl)}
    rest_slats = {"P04:%d" % i for i in range(2 * n_sl)}
    sills = {"P05:%d" % i for i in range(geo["n_sills"])}
    panels = {"P07:%d" % i for i in range(geo["n_panels"])}
    s1 = frames | {"P06:0"} | top_slats
    return [
        ("A frame: posts, rungs and braces", f0, f0),
        ("All %d frames" % (n + 1), frames, frames - f0),
        ("Frames standing: top rail and top slats", s1, {"P06:0"} | top_slats),
        ("Back panels in the end bays", s1 | panels, panels),
        ("Shelf slats and sills", s1 | panels | rest_slats | sills, rest_slats | sills),
        ("Cleat wall and Gridfinity shelves", wall_keys(geo), wall_keys(geo)),
    ]


def steps(geo):
    """One drawing per step of construction/instructions.md: (title, kind, parts, new parts). The titles are
    the steps' Drawing captions."""
    iso = iso_steps(geo)
    cleats = {pt["id"] for pt in geo["parts"] if pt["group"] == "wall" and pt["id"] == "P10"}
    wall = wall_keys(geo)
    return ([("The timber lengths and their cuts, from the stock plan", "cut", None, None),
             ("Rungs and braces, with their holes", "drill", ("P02", "P03", "P08", "P09"), None),
             ("Slats, sills and the top rail, with their holes", "drill", ("P04", "P05", "P06"), None),
             ("A back panel, with its holes", "drill", ("P07",), None)]
            + [(t, "frame" if k == 0 else "iso", o, n) for k, (t, o, n) in enumerate(iso[:5])]
            + [("The top rail anchored to the studs", "anchor", None, None),
               ("The cleat wall", "wall", cleats, cleats),
               ("The Gridfinity shelves on the cleats", "wall", wall, wall - cleats)])


def step_svg(geo, n, title):
    svg = Svg(160, 120, "Step %d: %s" % (n, title))
    svg.text(5, 8, "Step %d: %s" % (n, title), 4, "start", "t b")
    return svg


def step_foot(svg, geo, text):
    svg.text(5, 115, "%s%s revision %s, %s." % (text + " " if text else "", geo["raw"]["id"], geo["raw"]["revision"],
                                               status_words()), 3, "start")


def cutting_figure(geo, meta, n, title, boards):
    """The stock plan's lengths, one bar for each cutting pattern."""
    s = geo["raw"]["stock"]
    svg = step_svg(geo, n, title)
    patterns = {}
    for b in boards:
        key = tuple(b["pieces"])
        patterns[key] = patterns.get(key, 0) + 1
    sc = 128.0 / s["timber_length"]
    pitch = min(10.0, 88.0 / max(1, len(patterns)))
    hh = pitch * 0.6
    for i, (pieces, count) in enumerate(patterns.items()):
        y = 14 + i * pitch
        svg.text(22, y + hh * 0.75, "%d x" % count, 2.6, "end")
        svg.rect(24, y, s["timber_length"] * sc, hh, "part")
        x = 24 + s["end_trim"] * sc
        for ln, pid in pieces:
            svg.rect(x, y, ln * sc, hh, "new")
            svg.text(x + ln * sc / 2, y + hh * 0.72, "%s %s" % (pid, fmt(ln)), 2.0)
            x += (ln + s["kerf"]) * sc
    svg.text(5, 108, "%d lengths of 45 x 95 C24 at %s mm; cuts shaded orange, kerf %s mm, %s mm trimmed from each end (ST-004)." % (
        len(boards), fmt(s["timber_length"]), fmt(s["kerf"]), fmt(s["end_trim"])), 2.6, "start")
    step_foot(svg, geo, "")
    return svg.render(dict(meta, figure="step-%d" % n))


def drill_figure(geo, meta, n, title, pids):
    """The parts drilled in this step, each drawn flat with its holes (red), from the ST-002 set-out."""
    p = geo["p"]
    part = {pt["id"]: pt for pt in geo["parts"]}
    items = []                      # (label, polygon in mm, holes in mm, height in mm)
    for pid in pids:
        pt = part[pid]
        label = "%s %s: %d, %s" % (pid, pt["name"], pt["qty"], fmt(pt["length"]))
        L = pt["length"]
        box = [(0, 0), (L, 0), (L, 95), (0, 95)]
        if pid in ("P02", "P03"):
            ys = geo["rung_cols"] if pid == "P02" else geo["rung_cols"][:2]
            items.append((label, box, [(yc, zz) for yc in ys for zz in RUNG_SCREW_Z], 95))
        elif pid in ("P04", "P05"):
            items.append((label, box, [(xx, 47.5) for xx in geo["rung_xc"]], 95))
        elif pid == "P06":
            items.append((label, box, [(xk + 22.5, RAIL_SCREW_Z) for xk in geo["xf"]], 95))
        elif pid in ("P08", "P09"):
            bi = geo["brace"][pid]
            o = 95 * bi["t"]
            th = math.atan(bi["t"])
            along = [o / 2 + ys / math.cos(th) + sg * BRACE_SCREW_DZ / 2 * math.sin(th)
                     for ys in geo["brace_screw_y"] for sg in (-1, 1)]
            across = [sg * BRACE_SCREW_DZ / 2 * math.cos(th) for ys in geo["brace_screw_y"] for sg in (-1, 1)]
            items.append((label + " on the long edges", [(0, 95), (L, 95), (L + o, 0), (o, 0)],
                          [(u, 47.5 - v) for u, v in zip(along, across)], 95))
        elif pid == "P07":
            W_ = pt["width"]
            items.append(("%s %s: %d, %s x %s" % (pid, pt["name"], pt["qty"], fmt(L), fmt(W_)),
                          [(0, 0), (L, 0), (L, W_), (0, W_)],
                          [(xx, W_ - (zz - p["timber_level_1"])) for xx in (22.5, L - 22.5) for zz in geo["panel_z"]], W_))
    span = max(max(x for x, _ in poly) for _, poly, _, _ in items)
    sc = min(148.0 / span, (86.0 - 7 * len(items)) / sum(h for *_, h in items))
    svg = step_svg(geo, n, title)
    y = 14
    for label, poly, holes, h in items:
        svg.text(6, y + 3, label, 2.6, "start")
        y += 5
        svg.poly([(6 + a * sc, y + b * sc) for a, b in poly], "ply" if pids == ("P07",) else "timber")
        for u, v in holes:
            hole(svg, 6 + u * sc, y + v * sc, 0.5)
        y += h * sc + 2
    step_foot(svg, geo, "Holes red, at the positions on ST-002.")
    return svg.render(dict(meta, figure="step-%d" % n))


def anchor_figure(geo, meta, n, title):
    """The top rail seen from the front, with the zones the frames cover and one example of studs."""
    st_ = geo["stud"]
    L = geo["p"]["length"]
    s = st_["spacing"]
    zones = st_["frame_zones"]
    sc = 148.0 / L
    x0, y0, hh = 6, 40, 95 * sc * 3
    svg = step_svg(geo, n, title)
    svg.rect(x0, y0, L * sc, hh, "timber")
    for z0, z1 in zones:
        svg.rect(x0 + (z0 - FRAME_CLEAR) * sc, y0, (z1 - z0 + 2 * FRAME_CLEAR) * sc, hh, "part")
        svg.line(x0 + (z0 - FRAME_CLEAR) * sc, y0, x0 + (z1 + FRAME_CLEAR) * sc, y0 + hh, "thin")
    for xa in (0, L - ANCHOR_END):
        svg.rect(x0 + xa * sc, y0, ANCHOR_END * sc, hh, "part")
    studs = [i * s for i in range(int(L // s) + 1)]
    ok = anchor_studs(L, zones, s, 0)
    for xs in studs:
        svg.line(x0 + xs * sc, y0 - 12, x0 + xs * sc, y0 + hh + 12, "hid")
    for xs in ok:
        for dz in ANCHOR_Z:
            hole(svg, x0 + xs * sc, y0 + dz * sc * 3, 0.8)
    svg.text(x0, y0 - 16, "Top rail P06 from the front (height drawn 3 x): no anchor in a white zone (a rear post or top rung, plus %s mm;" % fmt(FRAME_CLEAR), 2.4, "start")
    svg.text(x0, y0 - 13, "%s mm at the rail's ends). Studs dashed, one example at %s mm centres." % (fmt(ANCHOR_END), fmt(s)), 2.4, "start")
    svg.text(x0, y0 + hh + 18, "At each clear stud, two screws 5 x 90 (red), %s and %s mm below the rail top, %s mm pilots." % (
        fmt(ANCHOR_Z[0]), fmt(ANCHOR_Z[1]), fmt(geo["raw"]["fixing"]["pilot_hole_5mm_screw"])), 2.4, "start")
    svg.text(x0, y0 + hh + 22, "Wherever the studs fall, at least %d are clear (ST-003 J). On a log wall, fix at the same positions." % (
        st_["n_anchor_min"]), 2.4, "start")
    step_foot(svg, geo, "")
    return svg.render(dict(meta, figure="step-%d" % n))


def step_figure(geo, meta, i, boards):
    title, kind, only, new = steps(geo)[i]
    n = i + 1
    if kind == "cut":
        return cutting_figure(geo, meta, n, title, boards)
    if kind == "drill":
        return drill_figure(geo, meta, n, title, only)
    if kind == "anchor":
        return anchor_figure(geo, meta, n, title)
    svg = step_svg(geo, n, title)
    step_foot(svg, geo, "New parts shaded orange.")
    sc, ox, oy = iso_fit(geo, 10, 14, 140, 92, only if kind in ("frame", "wall") else None)
    draw_iso(svg, geo, ox, oy, sc, only=only, new=new)
    return svg.render(dict(meta, figure="step-%d" % n))


# ---------------------------------------------------------------------- CAD

def stl(geo, group="rack"):
    out = ["solid ac_bp_st"]
    for pt in [q for q in geo["parts"] if q["group"] == group]:
        for so in pt["solids"]:
            for f, nrm in _faces(so):
                for k in range(1, len(f) - 1):
                    out.append("facet normal %.4f %.4f %.4f" % nrm)
                    out.append("outer loop")
                    for v in (f[0], f[k], f[k + 1]):
                        out.append("vertex %.1f %.1f %.1f" % v)
                    out.append("endloop")
                    out.append("endfacet")
    out.append("endsolid ac_bp_st")
    return "\n".join(out) + "\n"


def scad(geo):
    """OpenSCAD model of the rack."""
    p = geo["p"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0",
             "// %s revision %s: %s. Generated by tools/build.py from design/parameters.json." % (
                 geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"]),
             "// A variant becomes part of the pack only through design/parameters.json",
             "// and a rebuild, which also updates the drawings, cut list, BOM and instructions.",
             "L = %s; H = %s; bays = %s;   // length, height to the top rungs, bays" % (
                 fmt(p["length"]), fmt(p["height"]), fmt(p["bays"])),
             "D = %s; slot = %s;            // overall depth, sheet slot" % (fmt(geo["D"]), fmt(p["slot_width"])),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }"]
    colours = {"P01": "Wheat", "P02": "Tan", "P03": "Tan", "P04": "Wheat", "P05": "Tan", "P06": "Tan", "P07": "BurlyWood",
               "P08": "Peru", "P09": "Peru"}
    for pt in rack_parts(geo):
        lines.append("// %s %s" % (pt["id"], pt["name"]))
        for so in pt["solids"]:
            pts = ", ".join("[%.1f, %.1f]" % q for q in so["poly"])
            lines.append('color("%s") px(%.1f, %.1f, [%s]);' % (colours[pt["id"]], so["a0"], so["a1"], pts))
    return "\n".join(lines) + "\n"


def scad_wall(geo):
    """OpenSCAD model of the cleat wall with its Gridfinity shelves."""
    w = geo["wall"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0",
             "// %s revision %s: cleat wall and Gridfinity shelves. Generated by tools/build.py from design/parameters.json." % (
                 geo["raw"]["id"], geo["raw"]["revision"]),
             "// x along the wall, y towards the wall (wall face at y = %s), z up from the floor." % fmt(w["y_wall"]),
             "// The Gridfinity baseplates and bins are not modelled here: their OpenSCAD files are in %s/ (MIT)." % GF_DIR,
             "Lc = %s; rows = %d; pitch = %s;   // cleat length, rows, row pitch" % (fmt(w["Lc"]), w["rows"], fmt(w["pitch"])),
             "gx = %d; gy = %d;   // Gridfinity units across and deep (42 mm grid)" % (w["gx"], w["gy"]),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }"]
    colours = {"P10": "BurlyWood", "P11": "Wheat", "P12": "Wheat", "P13": "Tan", "P14": "BurlyWood", "P15": "Tan"}
    for pt in [q for q in geo["parts"] if q["group"] == "wall"]:
        lines.append("// %s %s" % (pt["id"], pt["name"]))
        for so in pt["solids"]:
            pts = ", ".join("[%.1f, %.1f]" % q for q in so["poly"])
            lines.append('color("%s") px(%.1f, %.1f, [%s]);' % (colours[pt["id"]], so["a0"], so["a1"], pts))
    return "\n".join(lines) + "\n"


def dxf(geo):
    """DXF R12: back panel outline with screw-hole centres."""
    out = ["0", "SECTION", "2", "ENTITIES"]

    def line(a, b, layer):
        out.extend(["0", "LINE", "8", layer, "10", "%.1f" % a[0], "20", "%.1f" % a[1], "30", "0.0",
                    "11", "%.1f" % b[0], "21", "%.1f" % b[1], "31", "0.0"])

    def circle(c, r, layer):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.1f" % c[0], "20", "%.1f" % c[1], "30", "0.0", "40", "%.1f" % r])

    def text(c, s, layer):
        out.extend(["0", "TEXT", "8", layer, "10", "%.1f" % c[0], "20", "%.1f" % c[1], "30", "0.0", "40", "20.0", "1", s])
    W, Hh = geo["panel_width"], geo["panel_height"]
    pts = [(0, 0), (W, 0), (W, Hh), (0, Hh)]
    for i in range(4):
        line(pts[i], pts[(i + 1) % 4], "P07_OUTLINE")
    for xx in (22.5, W - 22.5):
        for zz in geo["panel_z"]:
            circle((xx, zz - geo["p"]["timber_level_1"]), 2.5, "P07_HOLES")
    text((0, Hh + 20), "P07 BACK PANEL 18 MM BIRCH PLY, QTY %d" % geo["n_panels"], "TEXT")
    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"


# --------------------------------------------------------------- documents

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
             "Self-weight %s kg. Duty: %s kg on each shelf in each bay; %s kg on each timber level; %s kg of sheets in the slot; %s kg on one slat; %s N at the top, along or across; initial inclination %s." % (
                 fmt(round(geo["mass_kg"], 1)), d["shelf_load_kg_per_bay"], d["timber_level_load_kg"], d["sheet_load_kg"],
                 d["point_load_kg"], d["horizontal_force_N"], d["initial_inclination"]), "",
             "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |",
             "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (
            c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"],
            "pass" if c["pass"] else "**FAIL**", c["notes"]))
    lines += ["", "## Stability", "",
              "The empty, unanchored rack tips forward at %.0f N pulled at the top shelf, and along its length at %.0f N. The limits of use are %.0f N forward and %.0f N along (tipping force divided by %s). Stored goods sit behind the tipping line and only add to these figures. Each frame is braced across the depth and carries its own horizontal force (RACK checks); the anchors stop the rack tipping if it is pulled harder than this or climbed." % (
                  st["front"]["tipping_force_N"], st["along"]["tipping_force_N"], st["front"]["operating_limit_N"],
                  st["along"]["operating_limit_N"], d["tipping_safety_factor"]),
              "", "## Predictions to check in commissioning", "",
              "- Slat, %s kg at mid-span: %.2f mm" % (d["point_load_kg"], res["predictions"]["slat_point_deflection_mm"]),
              "- Slat, shelf load, final: %.2f mm" % res["predictions"]["slat_udl_final_deflection_mm"],
              "- Rung, final: %.2f mm" % res["predictions"]["rung_deflection_mm"],
              "- A 22 mm board resting on the rungs only, final sag between frames: %.1f mm" % res["predictions"]["board_22mm_sag_final_mm"],
              "- Design horizontal force for the anchors and back panels: %.0f N" % res["predictions"]["design_horizontal_force_N"],
              "- Design horizontal force on one frame across the depth: %.0f N" % res["predictions"]["frame_racking_force_N"],
              "- Sway at the top of one frame under the unfactored horizontal force: %.1f mm" % res["predictions"].get("frame_sway_mm", float("nan")),
              "- Gridfinity shelf base, %.1f kg of bins, final deflection: %.2f mm" % (res["predictions"]["gf_shelf_load_kg"], res["predictions"]["gf_base_final_deflection_mm"]),
              "", "## Screw capacities", ""]
    for name, s in sorted(res["screws"].items()):
        txt = ("%s: F_v,Rk %.0f N (mode %s), F_v,Rd %.0f N (k_mod %s)" % (name, s["FvRk"], s["mode"], s["FvRd"], s["kmod"])
               if "FvRk" in s else name + ":")
        if "FaxRd" in s:
            txt += " withdrawal %.0f mm, F_ax,Rd %.0f N" % (s["lef"], s["FaxRd"])
        lines.append("- " + txt)
    lines += ["", "## Screw set-out (EN 1995-1-1 Table 8.2 lateral, Table 8.6 axial; predrilled, d = %s mm)" % fmt(D_NOM), "",
              "The build stops if a distance is short. Rows marked judged cannot be met in a 45 mm face; "
              "their screws are checked for splitting instead (EDGE-SPLIT).", "",
              "| Distance | Value (mm) | Minimum (mm) | Basis |", "|---|---:|---:|---|"]
    for name, v, need, basis, judged in geo["setout"]:
        lines.append("| %s | %s | %s | %s%s |" % (name, fmt(round(v, 1)), fmt(round(need, 1)),
                                                 "**judged:** " if judged else "", basis))
    lines += ["", "## Assumptions", ""]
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
    # each step's drawing after its last field (ac-assembly/2 keeps figures out of the markdown)
    n_fig = [0]

    def after_step(m):
        n_fig[0] += 1
        return m.group(0) + "\n   [figure step-%d]" % n_fig[0]
    stp = md_to_html(re.sub(r"(?m)^   If outside limits: .*$", after_step, files["construction/instructions.md"]))
    assert n_fig[0] == NSTEPS, n_fig[0]
    for i in range(NSTEPS):
        stp = stp.replace("[figure step-%d]" % (i + 1), '<figure>%s</figure>' % strip_xml(
            files["construction/figures/step-%d.svg" % (i + 1)]))
    sec.append('<section id="assembly"><h1>Assembly</h1>%s</section>' % stp)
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
            "<div class=\"banner\" role=\"alert\">" + (("RELEASED " + RELEASE["date"] + " after independent review; not yet physically tested: run the acceptance tests on the first build and record them. ")
             if RELEASE else "DRAFT: not yet independently reviewed; revision B is the released revision. Do not build from this draft. ") +
            "See the review and release status below.</div>\n<nav>%s</nav>\n"
            "<section id=\"summary\">%s</section>\n%s\n"
            "<p>Offline copy: this file needs no network. Editable sources are in the pack folder; file hashes are in manifest.json.</p>"
            "</body></html>\n") % (raw["id"], raw["revision"], html.escape(raw["title"]), css, nav,
                                    md_to_html(files["README.md"]), "\n".join(sec))


def summary_line(s):
    if s["complete"]:
        est = ("; %s an evidenced estimate" % ", ".join(s["estimated_items"])) if s.get("estimated_items") else ""
        return "Total %s EUR (%s, prices checked %s%s)." % (money(s["known_total_eur"]), s["region"], s["price_date"], est)
    return ("Total unknown: %s EUR for the priced lines, plus %d line(s) without a price (%s). %s, prices checked %s." % (
        money(s["known_total_eur"]), len(s["unknown_items"]), ", ".join(s["unknown_items"]), s["region"], s["price_date"]))


# ------------------------------------------------------------------- build

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_calc(pack):
    spec = importlib.util.spec_from_file_location("ac_st_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def context(geo, res, cuts, bom_rows, bsum, boards, layout):
    p, raw, d, fx = geo["p"], geo["raw"], geo["duty"], geo["raw"]["fixing"]
    st = res["stability"]
    part = {r["part"]: r for r in cuts}
    ctx = {
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "length": fmt(p["length"]), "height": fmt(p["height"]), "top_z": fmt(geo["top_z"]), "depth": fmt(mm(geo["D"])),
        "bays": fmt(p["bays"]), "frames": geo["n_frames"], "bay": fmt(round(geo["bay"], 1)), "cc": fmt(round(geo["cc"], 1)),
        "t1": fmt(p["timber_level_1"]), "t2": fmt(p["timber_level_2"]), "s1": fmt(p["shelf_level_1"]),
        "s2": fmt(p["shelf_level_2"]), "end_overhang": fmt(p["end_overhang"]),
        "shelf_depth": fmt(geo["S"]), "slats": fmt(p["slats_per_shelf"]), "slat_gap": fmt(p["slat_gap"]),
        "slot": fmt(p["slot_width"]), "sheet": "%s x %s" % (geo["sheet_width"], geo["sheet_height"]),
        "sheet_clear": fmt(p["height"] - 95 - geo["sheet_top"]), "sill_top": fmt(geo["sill_top"]),
        "n_sills": geo["n_sills"], "panel_rows": geo["panel_screws_per_edge"],
        "mass_kg": fmt(round(geo["mass_kg"])),
        "n_boards": len(boards), "stock_length": fmt(raw["stock"]["timber_length"]), "n_sheets": len(layout),
        "n_s5x45": screw_total(geo, "S5x45"), "n_s5x70": screw_total(geo, "S5x70"),
        "n_anchors": geo["n_anchors"], "n_anchor_min": geo["stud"]["n_anchor_min"], "anchor_z1": fmt(ANCHOR_Z[0]), "anchor_z2": fmt(ANCHOR_Z[1]),
        "anchor_pen": fmt(geo["stud"]["pen_rail"]), "frame_clear": fmt(FRAME_CLEAR), "anchor_end": fmt(ANCHOR_END), "stud_sp": fmt(geo["stud"]["spacing"]), "stud_w": fmt(geo["stud"]["width"]),
        "stud_d": fmt(geo["stud"]["depth_min"]), "lining": fmt(geo["stud"]["lining"]), "z_cs": fmt(geo["stud"]["z_cleat_screw"]),
        "cleat_end": fmt(geo["stud"]["cleat_end"]), "n_s5x90": screw_total(geo, WALL_SCREW),
        "anchor_util": "%.2f" % next(x["utilisation"] for x in res["checks"] if x["id"] == "ANCHOR-STUD"),
        "pilot5": fmt(fx["pilot_hole_5mm_screw"]), "rail_z": fmt(RAIL_SCREW_Z),
        "cb_rung": "%s mm diameter, %s mm deep" % (fmt(fx["counterbore_rung"][0]), fmt(fx["counterbore_rung"][1])),
        "cb_slat": "%s mm diameter, %s mm deep" % (fmt(fx["counterbore_slat"][0]), fmt(fx["counterbore_slat"][1])),
        "rung_z1": fmt(RUNG_SCREW_Z[0]), "rung_z2": fmt(RUNG_SCREW_Z[1]),
        "rung_end": fmt(RUNG_END),
        "rung_xc": ", ".join(fmt(v) for v in geo["rung_xc"]), "post_xc": ", ".join(fmt(v + 22.5) for v in geo["xf"]),
        "frame_x": ", ".join(fmt(v) for v in geo["xf"]),
        "shelf_kg": d["shelf_load_kg_per_bay"], "timber_kg": d["timber_level_load_kg"], "sheet_kg": d["sheet_load_kg"],
        "point_kg": d["point_load_kg"], "h_N": d["horizontal_force_N"], "sf_tip": d["tipping_safety_factor"],
        "service_class": d["service_class"],
        "tip_front_N": "%.0f" % st["front"]["tipping_force_N"], "tip_along_N": "%.0f" % st["along"]["tipping_force_N"],
        "limit_front_N": "%.0f" % st["front"]["operating_limit_N"], "limit_along_N": "%.0f" % st["along"]["operating_limit_N"],
        "pred_point": "%.1f" % res["predictions"]["slat_point_deflection_mm"],
        "lim_point": "%.1f" % (1.5 * res["predictions"]["slat_point_deflection_mm"] + 0.5),
        "board_sag": "%.1f" % res["predictions"]["board_22mm_sag_final_mm"],
        "H_design": "%.0f" % res["predictions"]["design_horizontal_force_N"],
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"]),
        "max_util_id": max(res["checks"], key=lambda c: c["utilisation"])["id"],
        "calc_result": "all strength, stiffness and stability checks pass" if res["all_pass"] else "A CHECK FAILS",
        "cost_line": summary_line(bsum), "known_total": money(bsum["known_total_eur"]),
        "unknown_items": ", ".join(bsum["unknown_items"]) or "none", "price_date": bsum["price_date"],
        "cut_table": md_table(cuts, CUT_FIELDS),
        "pack_url": PACK_URL % raw["id"].lower(),
        "heaviest_part": "%s (%s, %.1f kg)" % (max(geo["part_mass"], key=geo["part_mass"].get),
                                                next(q["name"] for q in geo["parts"] if q["id"] == max(geo["part_mass"], key=geo["part_mass"].get)).lower(),
                                                max(geo["part_mass"].values())),
        "frame_mass": "%.1f" % geo["frame_mass"], "max_carry": raw["rules"]["max_carry_kg"],
        "brace_lo_angle": "%.0f" % geo["brace"]["P08"]["angle"], "brace_up_angle": "%.0f" % geo["brace"]["P09"]["angle"],
        "brace_in": fmt(BRACE_SCREW_IN), "brace_dz": fmt(BRACE_SCREW_DZ),
        "brace_lo_za": fmt(round(geo["brace"]["P08"]["za"])),
        "brace_lo_top": fmt(round(geo["brace"]["P08"]["za"] + geo["y_mp"][1] * geo["brace"]["P08"]["t"] + geo["brace"]["P08"]["v"])),
        "brace_up_za": fmt(round(geo["brace"]["P09"]["za"])),
        "brace_up_top": fmt(round(geo["brace"]["P09"]["za"] + geo["y_mp"][1] * geo["brace"]["P09"]["t"] + geo["brace"]["P09"]["v"])),
        "H_frame": "%.0f" % res["predictions"]["frame_racking_force_N"],
        "sway": "%.1f" % res["predictions"].get("frame_sway_mm", float("nan")),
        "sway_lim": "%.1f" % (2 * res["predictions"].get("frame_sway_mm", float("nan")) + 1),
        "gf_proof": fmt(1.5 * d["gf_load_kg_per_unit"] * geo["wall"]["gx"] * geo["wall"]["gy"]),
        "n_s4x40": screw_total(geo, "S4x40"), "n_s4x30": screw_total(geo, "S4x30"),
        "pilot4": fmt(fx["pilot_hole_4mm_screw"]),
        "cleat_length": fmt(geo["wall"]["Lc"]), "cleat_rows": geo["wall"]["rows"], "cleat_pitch": fmt(geo["wall"]["pitch"]),
        "cleat_lowest": fmt(geo["wall"]["z_rows"][0]), "cleat_tops": ", ".join(fmt(z) for z in geo["wall"]["z_rows"]),
        "cleat_strip": fmt(geo["wall"]["strip"]), "cleat_long": fmt(geo["wall"]["cl_long"]), "cleat_short": fmt(geo["wall"]["cl_short"]),
        "n_ws": geo["wall"]["n_ws"], "n_edge_b": geo["wall"]["n_edge_b"], "n_hang": geo["wall"]["n_hang"],
        "gf_x": geo["wall"]["gx"], "gf_y": geo["wall"]["gy"], "gf_n": geo["wall"]["n_gf"], "gf_grid": fmt(geo["wall"]["grid"]),
        "gf_wi": fmt(geo["wall"]["Wi"]), "gf_di": fmt(geo["wall"]["Di"]), "gf_wo": fmt(geo["wall"]["Wo"]),
        "gf_back_h": fmt(geo["wall"]["back_h"]), "gf_lip_h": fmt(geo["wall"]["lip_h"]), "gf_cheek_d": fmt(geo["wall"]["cheek_d"]),
        "gf_kg_unit": fmt(d["gf_load_kg_per_unit"]), "gf_kg": fmt(d["gf_load_kg_per_unit"] * geo["wall"]["gx"] * geo["wall"]["gy"]),
        "gf_mass": "%.1f" % geo["wall"]["gf_mass"], "cleat_kg_m": fmt(d["cleat_load_kg_per_m"]),
        "gf_upstream": GF_UPSTREAM, "gf_rev": GF_UPSTREAM_REV[:12], "pla_g": baseplate_grams(geo),
        "gf_lean": "%.2f" % next(c_["utilisation"] for c_ in res["checks"] if c_["id"] == "GF-LEAN"),
    }
    for pid, r in part.items():
        ctx[pid + ".length"] = r["length_mm"]
        ctx[pid + ".width"] = r["width_mm"]
        ctx[pid + ".qty"] = r["qty"]
    aw = [c for c in res["checks"] if c["id"] == "ANCHOR-STUD"][0]
    ctx.update(anchor_pair_N=fmt(round(2 * aw["action"])), anchor_pair_k_N=fmt(round(2 * aw["action"] / 1.5)),
               status_instructions=("**RELEASED %s.** An independent reviewer has checked these steps; no physical build has been recorded yet." % RELEASE["date"])
               if RELEASE else "**DRAFT revision %s, not yet independently reviewed.** Revision B is the released revision; do not build from this draft." % raw["revision"])
    return ctx


TESTS = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"]


def test_record(ctx):
    rows = [{"test": t_, "date": "", "tester": "", "revision": ctx["revision"], "as_built_changes": "",
             "measured": "", "predicted_or_limit": "", "result": "", "notes": ""} for t_ in TESTS]
    pred = {"T1": "plumb within 5 mm over the height; no rocking", "T2": "sheet passes the whole slot",
            "T3": "<= %s mm; residual <= 1 mm" % ctx["lim_point"], "T4": "no cracking or joint movement",
            "T5": "across <= %s mm; along: no visible movement" % ctx["sway_lim"], "T6": "anchors and screws tight",
            "T7": "nameplate fitted and legible",
            "T8": "shelf stays hooked; lean-out at the bottom <= 2 mm"}
    for r in rows:
        r["predicted_or_limit"] = pred.get(r["test"], "")
    return write_csv(None, rows, ["test", "date", "tester", "revision", "as_built_changes", "measured",
                                  "predicted_or_limit", "result", "notes"])


def okh(geo, ctx):
    raw = geo["raw"]
    q = json.dumps
    lines = [
        "# Open Know-How manifest (Internet of Production Alliance OKH v1). Generated by tools/build.py.",
        "okhv: %s" % q("1.0"),
        "name: %s" % q("%s %s" % (raw["id"], raw["title"])),
        "version: %s" % q(raw["revision"]),
        "release-status: %s" % q(("released %s, not yet physically tested" % RELEASE["date"]) if RELEASE else "draft, not yet reviewed"),
        "license:",
        "  hardware: CERN-OHL-S-2.0",
        "  documentation: CC-BY-SA-4.0",
        "licensor: %s" % q("Applied Commons"),
        "documentation-language: en",
        "function: %s" % q("Freestanding workshop storage rack, anchored to a wall: %s m long, two timber levels for stock lengths up to %s mm, three slatted shelves, and a slot for %s mm plywood sheets on edge; with a French cleat wall and cleat-hung Gridfinity shelves for small parts. 45 x 95 C24 timber and 18 mm birch plywood, screwed." % (
            fmt(geo["p"]["length"] / 1000.0), ctx["stock_length"], ctx["sheet"])),
        "bom: materials/bom.csv",
        "manufacturing-instructions: construction/instructions.md",
        "user-manual: operation/operating-guide.md",
        "standard-compliance:",
    ] + ["  - %s" % s for s in STANDARDS] + [
        "project-link: %s" % q(ctx["pack_url"]),
        "",
    ]
    return "\n".join(lines)


def vendored(pack):
    """Third-party files kept unchanged in GF_DIR, relative to the pack."""
    out = []
    for root, dirs, names in os.walk(os.path.join(pack, GF_DIR)):
        dirs.sort()
        for n in sorted(names):
            out.append(os.path.relpath(os.path.join(root, n), pack).replace(os.sep, "/"))
    return sorted(out)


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
    files = []
    vend = vendored(pack)
    pdf = [PDF] if os.path.isfile(os.path.join(pack, PDF)) else []
    for rel in sorted(AUTHORED + DERIVED + vend + pdf):
        with open(os.path.join(pack, rel), "rb") as f:
            data = f.read()
        entry = {"path": rel, "sha256": sha256(data), "bytes": len(data),
                 "role": "derived" if rel in DERIVED else "vendored" if rel in vend else "release" if rel in pdf else "source", "licence": licence_for(rel)}
        if rel in vend:
            entry["upstream"] = "%s@%s" % (GF_UPSTREAM, GF_UPSTREAM_REV)
        files.append(entry)
    return {
        "schema": "ac-pack-manifest/0.1",
        "engineering_data": "ac-engineering-data/1", "assembly_format": "ac-assembly/2",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": dict(sorted(dict(geo["p"], quantity=raw["quantity"], width=mm(geo["D"]), height_to_top_rungs=geo["p"]["height"],
                                    height=geo["top_z"]).items())),
        "parameters_sha256_12": geo["param_hash"],
        "graph": {"design": raw["id"].lower(), "need": "local-make-and-repair", "capabilities": ["ws-woodworking", "ws-hand-tools-fastening"],
                  "library_items": ["X142"], "library_capability": "CAP32",
                  "note": "AC library finding 299 proposes a capability 'Workshop handling and storage'; undecided, so the workshop capabilities of AC-BP-WB are used",
                  "implementation": "proposed: storage for timber, sheets and parts in the proving ground's workshop (stage: Workshop, roadmap item 3)"},
        "selected_source": {"route": "invent", "basis": "open-design screen G-01 (research/G-01-adopt-screen.md)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "upstream_references": [{"name": "Gridfinity (Zack Freedman), via gridfinity-rebuilt-openscad", "url": GF_UPSTREAM,
                                 "revision": GF_UPSTREAM_REV, "licence": "MIT",
                                 "use": "baseplate and bin OpenSCAD files copied unchanged into %s/ with the upstream LICENSE; the shelf is sized to the 42 mm grid" % GF_DIR,
                                 "files": GF_DIR + "/"}],
        "standards": STANDARDS,
        "status": {
            "release": "draft",
            "build_ready": False,
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": [
                "no physical test evidence (evidence/README.md)",
            ] + (["prices unknown for: %s" % ", ".join(bsum["unknown_items"])] if bsum["unknown_items"] else []),
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [q for q in DERIVED if q.startswith("design/drawings/")],
            "nameplate": "design/drawings/nameplate.svg",
            "okh": "okh.yml",
            "cad": ["design/cad/storage-rack.scad", "design/cad/storage-rack.stl", "design/cad/plywood-parts.dxf",
                    "design/cad/cleat-wall.scad", "design/cad/cleat-wall.stl",
                    GF_DIR + "/gridfinity-rebuilt-baseplate.scad", GF_DIR + "/gridfinity-rebuilt-bins.scad"],
            "schematics": {"applicable": False, "rationale": "no electrical, hydraulic or pneumatic parts"},
            "bom": "materials/bom.csv", "cut_list": "materials/cut-list.csv", "stock_plan": "materials/stock-plan.csv",
            "procurement": "materials/procurement.md", "tooling": "materials/tools.csv",
            "instructions": "construction/instructions.md",
            "calculations": ["engineering/calculations/calc.py", "engineering/calculations/results.md"],
            "risk_assessment": "engineering/risk-assessment.md", "review": "engineering/review.md",
            "commissioning": ["commissioning/acceptance-tests.md", "commissioning/test-record.csv"],
            "operation": ["operation/operating-guide.md", "operation/maintenance.md"],
            "economics": "economics/productive-economics.md",
            "offline": "pack.html",
            "printable_pdf": PDF if pdf else {"missing": PDF_BLOCKER},
        },
        "calculations": {"strength_and_stiffness_pass": res["strength_pass"],
                         "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("TIP")),
                         "stability_basis": "empty, unanchored rack, horizontal force at the top shelf, factor %s; frames braced across the depth (RACK checks); anchors stop tipping" % geo["duty"]["tipping_safety_factor"]},
        "cost": bsum,
        "safety_constraints": [
            "anchor the top rail to the wall studs before loading (2 screws 5 x 90 through the rail at every stud clear of the frames; studs at no more than %s mm centres, at least %d clear of the frames): the anchors stop the rack tipping" % (fmt(geo["stud"]["spacing"]), geo["stud"]["n_anchor_min"]),
            "hang Gridfinity shelves on any cleat row but the lowest; rated load per shelf on ST-005 and in operating-guide.md",
            "rated loads on the nameplate and in operating-guide.md; heavy stock on the low levels",
            "not a ladder: do not climb",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": ["a timber-frame wall with studs at %s mm centres (or set stud_spacing and rebuild) for the anchors and the cleat wall" % fmt(geo["stud"]["spacing"]),
                         "a 3D printer for the Gridfinity baseplates and bins (OpenSCAD files in %s/, MIT)" % GF_DIR],
        "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later",
                     "vendored": "%s/: MIT (upstream LICENSE kept unchanged); threads.scad in it CC0-1.0" % GF_DIR},
        "files": files,
    }


def licence_for(rel):
    if rel.startswith(GF_DIR + "/"):
        return GF_LICENCE.get(rel[len(GF_DIR) + 1:], "MIT")
    if rel.endswith(".py"):
        return "GPL-3.0-or-later"
    if rel.startswith(("design/", "materials/")) or rel.endswith((".scad", ".stl", ".dxf")):
        return "CERN-OHL-S-2.0"
    return "CC-BY-SA-4.0"


def build(pack):
    raw = load_parameters(pack)
    geo = geometry(raw)
    geo["param_hash"] = sha256(read(pack, "design/parameters.json").encode())[:12]
    res = load_calc(pack).run(geo)
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, boards, layout = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, boards, layout)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {}
    files["materials/cut-list.csv"] = write_csv(None, cuts, CUT_FIELDS)
    files["materials/stock-plan.csv"] = write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts",
                                                                     "used_mm", "end_trim_mm", "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    files["design/drawings/ST-001-general-arrangement.svg"] = drawing_ga(geo, meta)
    files["design/drawings/ST-002-parts.svg"] = drawing_parts(geo, meta)
    files["design/drawings/ST-003-joints.svg"] = drawing_joints(geo, meta)
    files["design/drawings/ST-004-cutting-plans.svg"] = drawing_cutting(geo, meta, boards, layout)
    files["design/drawings/ST-005-cleat-wall-and-gridfinity-shelf.svg"] = drawing_wall(geo, meta)
    files["design/drawings/nameplate.svg"] = nameplate(geo, meta)
    for i in range(NSTEPS):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i, boards)
    files["design/cad/storage-rack.stl"] = stl(geo)
    files["design/cad/storage-rack.scad"] = scad(geo)
    files["design/cad/plywood-parts.dxf"] = dxf(geo)
    files["design/cad/cleat-wall.stl"] = stl(geo, "wall")
    files["design/cad/cleat-wall.scad"] = scad_wall(geo)
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"],
          "mass_kg": round(geo["mass_kg"], 2), "all_pass": res["all_pass"], "strength_pass": res["strength_pass"],
          "checks": [dict(c, action=round(c["action"], 3), resistance=round(c["resistance"], 3),
                          utilisation=round(c["utilisation"], 3)) for c in res["checks"]],
          "predictions": {k: round(v, 3) for k, v in res["predictions"].items()},
          "stability": {k: ({kk: round(vv, 1) for kk, vv in v.items()} if isinstance(v, dict) else round(v, 1))
                        for k, v in res["stability"].items()},
          "screws": {k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                     for k, v in res["screws"].items()},
          "assumptions": res["assumptions"]}
    files["engineering/calculations/results.json"] = json.dumps(rj, indent=2, sort_keys=True) + "\n"
    files["engineering/calculations/results.md"] = results_md(geo, res)
    ctx = context(geo, res, cuts, bom_rows, bsum, boards, layout)
    files["construction/instructions.md"] = render_template(pack, "instructions.md.in", ctx)
    files["commissioning/acceptance-tests.md"] = render_template(pack, "acceptance-tests.md.in", ctx)
    files["operation/operating-guide.md"] = render_template(pack, "operating-guide.md.in", ctx)
    files["design-basis.md"] = render_template(pack, "design-basis.md.in", ctx)
    files["README.md"] = render_template(pack, "README.md.in", ctx)
    files["commissioning/test-record.csv"] = test_record(ctx)
    files["okh.yml"] = okh(geo, ctx)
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
