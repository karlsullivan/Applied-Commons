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

Coordinates (mm): x along the beam from one end, y across it from the
centreline, z up from the floor. Every part is a prism: a polygon in one
plane extruded along x or y.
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

DERIVED = [
    "README.md", "design-basis.md", "pack.html",
    "design/drawings/SH-001-general-arrangement.svg",
    "design/drawings/SH-002-parts.svg",
    "design/drawings/SH-003-joints.svg",
    "design/drawings/SH-004-cutting-plans.svg",
    "design/drawings/nameplate.svg", "okh.yml", "design/cad/sawhorse.step",
    "design/cad/sawhorse.scad", "design/cad/sawhorse.stl", "design/cad/plywood-parts.dxf",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "construction/instructions.md",
    "construction/figures/step-1.svg", "construction/figures/step-2.svg",
    "construction/figures/step-3.svg", "construction/figures/step-4.svg",
    "construction/figures/step-5.svg", "construction/figures/step-6.svg",
    "engineering/calculations/results.json", "engineering/calculations/results.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md",
]
# manifest.json is derived too and is written last, over all other files.

FIXED_SECTION = (45, 95)      # the screw positions are set out for this section
SCREWS = {"S5x45": 45, "S5x70": 70, "S5x90": 90}   # 5 x 70 and 5 x 90: HBS structural screws (ETA-11/0030)
DENSITY_C24_MEAN = 420.0      # kg/m3, EN 338:2016
PLY_MASS_M2 = 12.2            # kg/m2, 18 mm birch, Metsä Wood data
WEB_TOP_BELOW_BEAM_TOP = 50   # the web stops below the steel-free depth
BEAM_SCREW_X = (55.0, 80.0)   # from the leg's outer face, along the beam
STRETCHER_SCREW_X = 67.5
LIBRARY_DIR = "engineering/calculations/accalc"   # the AC calculation library, copied in (role "vendored")
PDF_BLOCKER = "no printable PDF yet: it is printed from pack.html at release"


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


def mirror_x(pr, Lb):
    """The same prism at the other end of the beam."""
    if pr["axis"] == "x":
        return prism("x", Lb - pr["a1"], Lb - pr["a0"], pr["poly"])
    return prism("y", pr["a0"], pr["a1"], [(Lb - u, v) for u, v in reversed(pr["poly"])])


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


def geometry(raw):
    c = dict(raw["controlled"])
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    if (c["timber_thickness"], c["timber_depth"]) != FIXED_SECTION or c["ply_thickness"] != 18:
        raise SystemExit("this revision is engineered for 45 x 95 mm timber and 18 mm plywood only")
    t, h, tp = c["timber_thickness"], c["timber_depth"], c["ply_thickness"]
    H, Lb, e = c["height"], c["beam_length"], c["beam_overhang"]
    a = math.radians(c["splay_deg"])
    ta = math.tan(a)
    st, gh = c["spreader_top"], c["gusset_height"]
    fx = raw["fixing"]
    zt = H - h - t                       # leg tops = underside of the cleat
    wc = 2 * h / math.cos(a)             # cleat length = the two leg tops side by side
    gb = H - h - gh                      # underside of the gusset
    sb = st - h

    def y_out(z):
        return wc / 2 + (zt - z) * ta

    def y_mid(z):
        return wc / 4 + (zt - z) * ta

    if gb < st + 20:
        raise SystemExit("the gusset reaches down to the spreader")
    web_top = H - WEB_TOP_BELOW_BEAM_TOP
    web_x0, web_x1 = e + h, Lb - e - h             # clear of the cleats
    web_len, web_depth = web_x1 - web_x0, web_top - st
    if web_len < 200 or web_depth < 200:
        raise SystemExit("too short or too low for the web")

    parts = []

    def part(pid, name, material, length, width, thick, solids, notes="", stock_length=None):
        parts.append({"id": pid, "name": name, "material": material, "length": length, "width": width,
                      "thickness": thick, "per_horse": len(solids), "qty": len(solids) * raw["quantity"],
                      "solids": solids, "notes": notes,
                      "stock_length": stock_length if stock_length is not None else length})

    beam = prism("y", -t / 2, t / 2, [(0, H - h), (Lb, H - h), (Lb, H), (0, H)])
    part("P01", "Beam", "T45x95", Lb, h, t, [beam], "on edge; the wearing part")
    legs = []
    for sgn in (1, -1):
        poly = [(0, zt), (wc / 2, zt), (wc / 2 + zt * ta, 0), (zt * ta, 0)]
        poly = [(sgn * u, v) for u, v in poly]
        if sgn < 0:
            poly = list(reversed(poly))
        legs.append(prism("x", e, e + t, poly))
    legs += [mirror_x(p, Lb) for p in legs]
    leg_edge = mm(zt / math.cos(a))
    leg_stock = mm(zt / math.cos(a) + h * ta) + 1
    part("P02", "Leg", "T45x95", leg_edge, h, t, legs,
         "ends parallel, at %s degrees to square; length on each edge" % fmt(c["splay_deg"]), leg_stock)
    cleat = prism("x", e, e + h, [(-wc / 2, zt), (wc / 2, zt), (wc / 2, zt + t), (-wc / 2, zt + t)])
    part("P03", "Cleat", "T45x95", mm(wc), h, t, [cleat, mirror_x(cleat, Lb)],
         "laid flat across the leg tops; 2 counterbored holes")
    sp = prism("x", e + t, e + 2 * t, [(-y_out(sb), sb), (y_out(sb), sb), (y_out(st), st), (-y_out(st), st)])
    part("P04", "Spreader", "T45x95", mm(2 * y_out(sb)), h, t, [sp, mirror_x(sp, Lb)],
         "ends at %s degrees, opposite ways; length on the long (bottom) edge" % fmt(c["splay_deg"]))
    stretcher = prism("y", -t / 2, t / 2, [(e + t, st), (Lb - e - t, st), (Lb - e - t, st + h), (e + t, st + h)])
    part("P05", "Stretcher", "T45x95", Lb - 2 * e - 2 * t, h, t, [stretcher], "on edge, on the spreaders")
    gpoly = [(-wc / 2, zt + t), (-wc / 2, zt), (-y_out(gb), gb), (y_out(gb), gb), (wc / 2, zt), (wc / 2, zt + t)]
    gusset = prism("x", e - tp, e, list(reversed(gpoly)))
    part("P06", "Gusset", "PLY18", mm(2 * y_out(gb)), gh, tp, [gusset, mirror_x(gusset, Lb)],
         "six-sided, see SH-002; face grain across")
    web = prism("y", t / 2, t / 2 + tp, [(web_x0, st), (web_x1, st), (web_x1, web_top), (web_x0, web_top)])
    part("P07", "Web", "PLY18", web_len, web_depth, tp, [web], "face grain along")

    # screws (per sawhorse) ---------------------------------------------
    sp_max = fx["panel_screw_spacing_max"]

    def row(lo, hi):
        n = max(2, int(math.ceil((hi - lo) / sp_max)) + 1)
        return [lo + i * (hi - lo) / (n - 1) for i in range(n)]
    g_cleat = [(-(wc / 2 - 25), zt + t / 2), (wc / 2 - 25, zt + t / 2)]
    zs = [zt - 30, (zt - 30 + gb + 25) / 2, gb + 25]
    g_legs = [(sgn * y_mid(z), z) for sgn in (1, -1) for z in zs]
    s_spread = [(sgn * y_mid(z), z) for sgn in (1, -1) for z in (st - 25, st - 70)]
    web_x = row(web_x0 + 30, web_x1 - 30)
    web_z = (H - h + (h - WEB_TOP_BELOW_BEAM_TOP) / 2, st + h / 2)
    beam_x = [e + d for d in BEAM_SCREW_X] + [Lb - e - d for d in BEAM_SCREW_X]
    str_x = [e + STRETCHER_SCREW_X, Lb - e - STRETCHER_SCREW_X]
    joints = [
        ("S5x45", "gusset to cleat", 2 * len(g_cleat)),
        ("S5x45", "gusset to legs", 2 * len(g_legs)),
        ("S5x45", "web to beam and stretcher", 2 * len(web_x)),
        ("S5x70", "cleat to beam", len(beam_x)),
        ("S5x70", "spreader to legs", 2 * len(s_spread)),
        ("S5x90", "spreader to stretcher", len(str_x)),
    ]
    count = {}
    for item, _, n in joints:
        count[item] = count.get(item, 0) + n

    # steel stays out of the beam's top layer
    beam_tip_depth = h - (SCREWS["S5x70"] - (t - fx["counterbore_cleat"][1]))
    web_screw_depth = H - web_z[0] - 2.5
    steel_depth = min(beam_tip_depth, web_screw_depth)
    if steel_depth < fx["steel_free_depth"]:
        raise SystemExit("steel comes within %s mm of the beam top" % fmt(steel_depth))
    # no screw tip comes out of a leg
    if SCREWS["S5x70"] - (t - fx["counterbore_spreader"][1]) >= t:
        raise SystemExit("spreader screws would come through the legs")

    mass = 0.0
    for pt in parts:
        for s in pt["solids"]:
            vol = area(s["poly"]) * (s["a1"] - s["a0"]) * 1e-9
            mass += vol / (tp * 1e-3) * PLY_MASS_M2 if pt["material"] == "PLY18" else vol * DENSITY_C24_MEAN

    return {
        "raw": raw, "p": c, "duty": raw["duty"], "parts": parts, "joints": joints, "count": count,
        "zt": zt, "wc": wc, "gb": gb, "sb": sb, "web_x": web_x, "web_z": web_z, "web_x0": web_x0,
        "web_len": web_len, "web_depth": web_depth, "web_top": web_top,
        "g_cleat": g_cleat, "g_legs": g_legs, "s_spread": s_spread, "beam_x": beam_x, "str_x": str_x,
        "y_out": y_out, "foot_half_spread": y_out(0), "steel_depth": steel_depth,
        "beam_span": Lb - 2 * e - h, "cleat_length": wc, "spreader_centre_z": st - h / 2,
        "leg_length": zt / math.cos(a), "leg_edge": leg_edge,
        "spreader_screws_per_leg": 2, "spreader_screw_t1": t - fx["counterbore_spreader"][1],
        "spreader_screw_t2": SCREWS["S5x70"] - (t - fx["counterbore_spreader"][1]),
        "panel_screw_t2": SCREWS["S5x45"] - tp,
        "gusset_leg_screws": [p for p in g_legs],
        "web_screws_per_row": len(web_x), "web_screw_pitch": web_x[1] - web_x[0],
        "stretcher_bottom_z": st, "frame_screw_spacing": str_x[1] - str_x[0],
        "beam_screws_per_cleat": len(BEAM_SCREW_X),
        "beam_screw_t1": t - fx["counterbore_cleat"][1],
        "beam_screw_t2": SCREWS["S5x70"] - (t - fx["counterbore_cleat"][1]),
        "stretcher_screw_t1": h - fx["counterbore_stretcher"][1],
        "stretcher_screw_t2": SCREWS["S5x90"] - (h - fx["counterbore_stretcher"][1]),
        "mass_kg": mass,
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
                raise SystemExit("a %s mm piece does not fit the %s mm stock length" % (ln, s["timber_length"]))
            boards.append({"pieces": [(ln, pid)], "used": ln + s["kerf"]})
    rows = []
    for i, b in enumerate(boards, 1):
        rows.append({"stock": "T45x95", "board": i, "stock_length_mm": s["timber_length"],
                     "cuts": " + ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"]),
                     "used_mm": fmt(b["used"]), "offcut_mm": fmt(usable - b["used"])})
    # plywood: shelf packing of each part's bounding rectangle
    sx, sy = s["sheet"]
    tr, k = s["sheet_edge_trim"], s["kerf"]
    rects = []
    for pt in geo["parts"]:
        if pt["material"] == "PLY18":
            rects += [(pt["id"], pt["length"], pt["width"])] * pt["qty"]
    rects.sort(key=lambda r: (-r[2], -r[1], r[0]))
    layout, sheet, x, y, row_h = [], [], tr, tr, 0
    for pid, w, hh in rects:
        if w + 2 * tr > sx or hh + 2 * tr > sy:
            raise SystemExit("%s does not fit the stock sheet" % pid)
        if x + w > sx - tr:
            x, y, row_h = tr, y + row_h + k, 0
        if y + hh > sy - tr:
            layout.append(sheet)
            sheet, x, y, row_h = [], tr, tr, 0
        sheet.append((pid, x, y, w, hh))
        x += w + k
        row_h = max(row_h, hh)
    layout.append(sheet)
    for i, sh in enumerate(layout, 1):
        rows.append({"stock": "PLY18", "board": i, "stock_length_mm": "%s x %s" % (sx, sy),
                     "cuts": " + ".join("%s %s x %s" % (pid, fmt(w), fmt(hh)) for pid, _, _, w, hh in sh),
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


CUT_FIELDS = ["part", "name", "material", "qty", "length_mm", "width_mm", "thickness_mm", "stock_mm", "notes"]
BOM_FIELDS = ["line", "item", "parts", "description", "qty_required", "unit_required",
              "purchase_qty", "purchase_unit", "unit_price_eur", "line_total_eur",
              "vat", "price_date", "supplier", "make_buy_reuse", "notes"]


def pack_size(unit):
    m = re.match(r"box of (\d+)$", unit)
    return int(m.group(1)) if m else None


def screw_total(geo, item):
    return geo["count"][item] * geo["raw"]["quantity"]


def bom(geo, prices, boards, layout):
    pr = {r["item"]: r for r in prices}
    stock_len = geo["raw"]["stock"]["timber_length"]
    timber_mm = sum(p["stock_length"] * p["qty"] for p in geo["parts"] if p["material"] == "T45x95")
    lines = [
        ("T45x95", "P01-P05", timber_mm / 1000.0, "m", len(boards) * stock_len / 1000.0,
         "buy", "%d lengths of %s mm; see stock-plan.csv; offcuts from AC-BP-WB are usable" % (len(boards), fmt(stock_len))),
        ("PLY18", "P06 P07", len(layout), "sheet", len(layout), "buy",
         "uses part of the sheet; an AC-BP-WB offcut may cover it; see procurement.md"),
        ("S5x45", "plywood to timber", screw_total(geo, "S5x45"), "pcs", None, "buy", "SH-003"),
        ("S5x70", "cleat to beam, spreader to legs", screw_total(geo, "S5x70"), "pcs", None, "buy", "SH-003"),
        ("S5x90", "spreader to stretcher", screw_total(geo, "S5x90"), "pcs", None, "buy", "SH-003"),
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
    svg.text(20, 20, "DRAFT: NOT BUILD-READY. Independent review and physical tests outstanding.", 4, "start", "warn")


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


def draw_view(svg, geo, view, ox, oy, sc, only=None):
    items = []
    for pt in geo["parts"]:
        if only and pt["id"] not in only:
            continue
        for s in pt["solids"]:
            out, depth = project(s, view)
            items.append((-depth, pt["id"], out, pt["material"]))
    items.sort(key=lambda i: (i[0], i[1]))
    for _, pid, out, mat in items:
        svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], "ply" if mat == "PLY18" else "timber")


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
            if only is not None and pt["id"] not in only and key not in only:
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


def iso_fit(geo, bx, by, w, h):
    rs = [_iso_rect(bbox(s)) for pt in geo["parts"] for s in pt["solids"]]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def drawing_ga(geo, meta):
    p = geo["p"]
    H, Lb, e = p["height"], p["beam_length"], p["beam_overhang"]
    yf = geo["foot_half_spread"]
    svg = Svg(420, 297, "SH-001 General arrangement")
    sheet_frame(svg, geo, "SH-001", "General arrangement", "1:10 (isometric not to scale)", "1 of 4")
    sc = 0.1
    ox, oy = 35, 50 + H * sc
    svg.text(30, 36, "SIDE VIEW", 3, "start", "t b")
    draw_view(svg, geo, "side", ox, oy, sc)
    svg.line(ox - 3, oy, ox + Lb * sc + 3, oy, "thin")
    svg.dim_h(ox, ox + Lb * sc, oy, 8, Lb, "beam_length")
    svg.dim_h(ox, ox + e * sc, oy - H * sc, -5, e, "beam_overhang")
    svg.dim_v(oy - H * sc, oy, ox, -6, H, "height")
    svg.dim_v(oy - p["spreader_top"] * sc, oy, ox + Lb * sc, 6, p["spreader_top"], "spreader_top")
    svg.dim_h(ox + geo["web_x0"] * sc, ox + (geo["web_x0"] + geo["web_len"]) * sc, oy - geo["web_top"] * sc, -10,
              geo["web_len"], "web_length")
    ex = ox + Lb * sc + 30 + yf * sc
    svg.text(ex - yf * sc, 36, "END VIEW", 3, "start", "t b")
    draw_view(svg, geo, "end", ex, oy, sc)
    svg.line(ex - yf * sc - 3, oy, ex + yf * sc + 3, oy, "thin")
    svg.dim_h(ex - yf * sc, ex + yf * sc, oy, 8, mm(2 * yf), "foot_spread")
    svg.dim_h(ex - geo["wc"] / 2 * sc, ex + geo["wc"] / 2 * sc, oy - (H - p["timber_depth"]) * sc, -12,
              mm(geo["wc"]), "cleat_length")
    svg.text(ex + yf * sc + 4, oy - geo["zt"] * sc / 2, "splay %s deg" % fmt(p["splay_deg"]), 2.6, "start")
    svg.dims["splay_deg"] = fmt(p["splay_deg"])
    py = oy + 22 + yf * sc
    svg.text(30, oy + 18, "PLAN", 3, "start", "t b")
    draw_view(svg, geo, "plan", ox, py, sc)
    ix = max(ex + yf * sc + 40, 250)
    svg.text(ix - 20, 36, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, ix - 20, 44, 400 - (ix - 20), 110)
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    ly = 170
    svg.text(240, ly, "PARTS FOR ONE SAWHORSE (the pack makes %d)" % geo["raw"]["quantity"], 3, "start", "t b")
    for i, pt in enumerate(geo["parts"]):
        svg.text(240, ly + 6 + i * 5, "%s  %s  x%d  %s x %s x %s" % (
            pt["id"], pt["name"], pt["per_horse"], fmt(pt["length"]), fmt(pt["width"]), fmt(pt["thickness"])), 2.6, "start")
    svg.text(240, ly + 6 + len(geo["parts"]) * 5 + 3, "Mass about %s kg each. Fixings: SH-003. Cutting: SH-004." % fmt(
        round(geo["mass_kg"], 1)), 2.6, "start")
    return svg.render(dict(meta, sheet="SH-001"))


def _part_profile(geo, pid):
    """The part as cut, flat on the drawing: (outline in mm from its lower left, holes)."""
    pt = next(x for x in geo["parts"] if x["id"] == pid)
    s = pt["solids"][0]
    poly = s["poly"]
    if pid == "P02":                                   # the leg laid along its axis: a parallelogram
        off = pt["width"] * math.tan(math.radians(geo["p"]["splay_deg"]))
        ln = geo["leg_length"]
        poly = [(0, 0), (ln, 0), (ln + off, pt["width"]), (off, pt["width"])]
    u0 = min(q[0] for q in poly)
    v0 = min(q[1] for q in poly)
    return [(u - u0, v - v0) for u, v in poly], (u0, v0)


def drawing_parts(geo, meta):
    p = geo["p"]
    svg = Svg(420, 297, "SH-002 Parts")
    sheet_frame(svg, geo, "SH-002", "Parts", "1:5", "2 of 4")
    sc = 0.2
    x, y = 30, 42
    for pid in ("P01", "P05"):
        pt = next(q for q in geo["parts"] if q["id"] == pid)
        sc_b = 0.2 if pt["length"] * 0.2 < 250 else 0.1
        svg.text(x, y - 3, "%s %s: qty %d, C24 45 x 95, length %s%s" % (pid, pt["name"], pt["qty"], fmt(pt["length"]),
                 "" if sc_b == 0.2 else " (drawn 1:10)"), 3, "start", "t b")
        svg.rect(x, y, pt["length"] * sc_b, pt["width"] * sc_b, "timber")
        svg.dim_h(x, x + pt["length"] * sc_b, y + pt["width"] * sc_b, 5, pt["length"], pid + ".length")
        svg.dim_v(y, y + pt["width"] * sc_b, x + pt["length"] * sc_b, 4, pt["width"], pid + ".width")
        y += pt["width"] * sc_b + 20
    # leg, drawn along its axis
    leg = next(q for q in geo["parts"] if q["id"] == "P02")
    out, _ = _part_profile(geo, "P02")
    svg.text(x, y - 3, "P02 Leg: qty %d, C24 45 x 95, %s on each edge, ends parallel at %s deg to square (%s mm of stock)" % (
        leg["qty"], fmt(leg["length"]), fmt(p["splay_deg"]), fmt(leg["stock_length"])), 3, "start", "t b")
    svg.poly([(x + u * sc, y + (95 - v) * sc) for u, v in out], "timber")
    svg.dims["P02.length"] = fmt(leg["length"])
    svg.dims["P02.width"] = fmt(leg["width"])
    svg.text(x + leg["length"] * sc / 2, y + 95 * sc / 2 + 1, "%s along each edge" % fmt(leg["length"]), 2.6)
    y += 95 * sc + 20
    for pid in ("P03", "P04"):
        pt = next(q for q in geo["parts"] if q["id"] == pid)
        out, (u0, v0) = _part_profile(geo, pid)
        svg.text(x, y - 3, "%s %s: qty %d, C24 45 x 95, %s" % (pid, pt["name"], pt["qty"], pt["notes"]), 3, "start", "t b")
        hh = max(q[1] for q in out)
        svg.poly([(x + u * sc, y + (hh - v) * sc) for u, v in out], "timber")
        svg.dim_h(x, x + pt["length"] * sc, y + hh * sc, 5, pt["length"], pid + ".length")
        svg.dims[pid + ".width"] = fmt(pt["width"])
        if pid == "P04":
            for (yy, zz) in geo["s_spread"]:
                svg.circle(x + (yy - u0) * sc, y + (hh - (zz - v0)) * sc, 1.0)
            svg.text(x + pt["length"] * sc + 6, y + 6, "4 holes, 10 mm counterbore %s deep on the inner face" % fmt(
                geo["raw"]["fixing"]["counterbore_spreader"][1]), 2.4, "start")
        y += hh * sc + 20
    # gusset
    gx, gy = 240, 50
    g = next(q for q in geo["parts"] if q["id"] == "P06")
    out, (u0, v0) = _part_profile(geo, "P06")
    gh = max(q[1] for q in out)
    svg.text(gx, gy - 10, "P06 Gusset: qty %d, birch plywood 18" % g["qty"], 3, "start", "t b")
    svg.poly([(gx + u * sc, gy + (gh - v) * sc) for u, v in out], "ply")
    for (yy, zz) in geo["g_cleat"] + geo["g_legs"]:
        svg.circle(gx + (yy - u0) * sc, gy + (gh - (zz - v0)) * sc, 1.0)
    svg.dim_h(gx, gx + g["length"] * sc, gy + gh * sc, 5, g["length"], "P06.length")
    svg.dim_v(gy, gy + gh * sc, gx + g["length"] * sc, 4, g["width"], "P06.width")
    top = mm(geo["wc"])
    svg.dim_h(gx + (g["length"] - top) / 2 * sc, gx + (g["length"] + top) / 2 * sc, gy, -4, top, "P06.top")
    svg.text(gx, gy + gh * sc + 14, "%d holes: 2 into the cleat, 3 into each leg on its centreline." % (
        len(geo["g_cleat"]) + len(geo["g_legs"])), 2.4, "start")
    # web
    wx, wy = 240, gy + gh * sc + 30
    w = next(q for q in geo["parts"] if q["id"] == "P07")
    sc_w = 0.15
    svg.text(wx, wy - 3, "P07 Web: qty %d, birch plywood 18 (drawn 1:6.7)" % w["qty"], 3, "start", "t b")
    svg.rect(wx, wy, w["length"] * sc_w, w["width"] * sc_w, "ply")
    for xx in geo["web_x"]:
        for zz in geo["web_z"]:
            svg.circle(wx + (xx - geo["web_x0"]) * sc_w, wy + (geo["web_top"] - zz) * sc_w, 0.8)
    svg.dim_h(wx, wx + w["length"] * sc_w, wy + w["width"] * sc_w, 5, w["length"], "P07.length")
    svg.dim_v(wy, wy + w["width"] * sc_w, wx + w["length"] * sc_w, 4, w["width"], "P07.width")
    svg.text(wx, wy + w["width"] * sc_w + 12, "2 rows of %d holes, %s mm and %s mm below the top edge." % (
        len(geo["web_x"]), fmt(geo["web_top"] - geo["web_z"][0]), fmt(geo["web_top"] - geo["web_z"][1])), 2.4, "start")
    svg.text(30, 262, "Hole positions for marking or CNC: design/cad/plywood-parts.dxf.", 2.6, "start")
    return svg.render(dict(meta, sheet="SH-002"))


def drawing_joints(geo, meta):
    p, fx = geo["p"], geo["raw"]["fixing"]
    svg = Svg(420, 297, "SH-003 Joints and fixings")
    sheet_frame(svg, geo, "SH-003", "Joints and fixings", "1:5", "3 of 4")
    sc = 0.2
    # end frame elevation, seen from outside, with every hole
    ox, oy = 30 + geo["foot_half_spread"] * sc, 40 + p["height"] * sc
    svg.text(30, 34, "A  End frame from outside: gusset holes (red) and spreader holes behind", 3, "start", "t b")
    draw_view(svg, geo, "end", ox, oy, sc, only={"P02", "P03", "P04", "P06"})
    for (yy, zz) in geo["g_cleat"] + geo["g_legs"]:
        svg.circle(ox + yy * sc, oy - zz * sc, 1.0)
    for (yy, zz) in geo["s_spread"]:
        svg.circle(ox + yy * sc, oy - zz * sc, 1.0, "hid")
    svg.line(ox - geo["foot_half_spread"] * sc - 3, oy, ox + geo["foot_half_spread"] * sc + 3, oy, "thin")
    # side section at the end frame
    sx, sy = 175, 40 + p["height"] * sc
    e = p["beam_overhang"]
    svg.text(sx, 34, "B  Side view at an end frame: screws into the beam and the stretcher", 3, "start", "t b")
    view_w = e + 300

    def sv(x, z):
        return sx + (x) * sc, sy - z * sc
    for pt in geo["parts"]:
        for s in pt["solids"][:1]:
            out, _ = project(s, "side")
            clip = [(min(max(u, 0), view_w), v) for u, v in out]
            svg.poly([sv(u, v) for u, v in clip], "ply" if pt["material"] == "PLY18" else "timber")
    cb = fx["counterbore_cleat"]
    for xb in geo["beam_x"][:2]:
        z0 = geo["zt"]
        svg.line(*sv(xb, z0 + cb[1]), *sv(xb, z0 + cb[1] + SCREWS["S5x70"]), "hole")
        svg.rect(sv(xb - cb[0] / 2, z0 + cb[1])[0], sv(xb, z0 + cb[1])[1], cb[0] * sc, cb[1] * sc, "hole")
    cs = fx["counterbore_stretcher"]
    xs = geo["str_x"][0]
    svg.line(*sv(xs, geo["sb"] + cs[1]), *sv(xs, geo["sb"] + cs[1] + SCREWS["S5x90"]), "hole")
    svg.rect(sv(xs - cs[0] / 2, geo["sb"] + cs[1])[0], sv(xs, geo["sb"] + cs[1])[1], cs[0] * sc, cs[1] * sc, "hole")
    for xx in geo["web_x"]:
        if xx < view_w:
            for zz in geo["web_z"]:
                svg.circle(*sv(xx, zz), 0.8)
    svg.dim_v(sy - p["height"] * sc, sy - (p["height"] - geo["steel_depth"]) * sc, sx + view_w * sc, 4,
              mm(geo["steel_depth"]), "steel_free_asbuilt")
    svg.text(sx + view_w * sc + 10, sy - (p["height"] - 20) * sc, "required: no steel in the top %s mm; as built: %s mm" % (fmt(
        fx["steel_free_depth"]), fmt(mm(geo["steel_depth"]))), 2.4, "start")
    ny0 = 190
    n = geo["raw"]["quantity"]
    notes = [
        "C  Gusset P06 to the cleat and legs: 5 x 45 through the plywood, %s mm pilot; 2 into the cleat, 3 into each leg on its centreline." % fmt(fx["pilot_hole_5mm_screw"]),
        "D  Spreader P04 to each leg: 2 screws HBS 5 x 70 from the spreader's inner face, %s mm counterbore %s deep, so the tip stops inside the leg." % (
            fmt(fx["counterbore_spreader"][0]), fmt(fx["counterbore_spreader"][1])),
        "E  Cleat P03 to the beam: 2 screws HBS 5 x 70 up through each cleat, %s mm counterbore %s deep from below, %s mm and %s mm from the leg's outer face." % (
            fmt(cb[0]), fmt(cb[1]), fmt(BEAM_SCREW_X[0]), fmt(BEAM_SCREW_X[1])),
        "F  Spreader P04 to the stretcher P05: 1 screw HBS 5 x 90 up through each spreader, %s mm counterbore %s deep from below, %s mm pilot." % (
            fmt(cs[0]), fmt(cs[1]), fmt(fx["pilot_hole_5mm_screw"])),
        "G  Web P07 to the beam and the stretcher: 5 x 45, 2 rows of %d at %s mm centres, from the web face into the side of each." % (
            len(geo["web_x"]), fmt(round(geo["web_screw_pitch"], 1))),
        "Screw counts for the pair: 5 x 45: %d; HBS 5 x 70: %d; HBS 5 x 90: %d (see materials/bom.csv). HBS: structural screws, ETA-11/0030." % (
            screw_total(geo, "S5x45"), screw_total(geo, "S5x70"), screw_total(geo, "S5x90")),
        "No glue: the beam comes off for replacement (operation/maintenance.md).",
    ]
    for i, t_ in enumerate(notes):
        svg.text(30, ny0 + i * 7, t_, 2.7, "start")
    for item in SCREWS:
        svg.dims["screw_count." + item] = str(screw_total(geo, item))
    return svg.render(dict(meta, sheet="SH-003"))


def drawing_cutting(geo, meta, boards, layout):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "SH-004 Cutting plans")
    sheet_frame(svg, geo, "SH-004", "Cutting plans", "1:20 (timber), 1:15 (sheet)", "4 of 4")
    sc = 0.05
    y = 40
    svg.text(30, y - 6, "Timber 45 x 95 C24, stock length %s mm: %d lengths for the pair (kerf %s, %s mm trimmed from each end)" % (
        fmt(s["timber_length"]), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 3, "start", "t b")
    for i, b in enumerate(boards):
        yy = y + i * 14
        svg.text(26, yy + 3.5, str(i + 1), 2.8, "end")
        svg.rect(30, yy, s["timber_length"] * sc, 95 * sc, "part")
        x = 30 + s["end_trim"] * sc
        for ln, pid in b["pieces"]:
            svg.rect(x, yy, ln * sc, 95 * sc, "timber")
            svg.text(x + ln * sc / 2, yy + 3.6, "%s %s" % (pid, fmt(ln)), 2.2)
            x += (ln + s["kerf"]) * sc
    sc2 = 1 / 15.0
    sx, sy = s["sheet"]
    y2 = y + len(boards) * 14 + 16
    for si, sheet in enumerate(layout):
        x0 = 30 + si * (sx * sc2 + 20)
        svg.text(x0, y2 - 4, "Plywood sheet %d: %s x %s x 18" % (si + 1, sx, sy), 3, "start", "t b")
        svg.rect(x0, y2, sx * sc2, sy * sc2, "part")
        for pid, px, py, w, hh in sheet:
            svg.rect(x0 + px * sc2, y2 + py * sc2, w * sc2, hh * sc2, "ply")
            svg.text(x0 + (px + w / 2) * sc2, y2 + (py + hh / 2) * sc2, "%s %s x %s" % (pid, fmt(w), fmt(hh)), 2.4)
    svg.text(30, y2 + sy * sc2 + 6, "Cut each gusset from its rectangle to the outline on SH-002. Legs: mark both angled ends from one edge before cutting.", 2.4, "start")
    return svg.render(dict(meta, sheet="SH-004"))


STEPS = [
    ("End frame: legs, cleat and gusset", {"P02:0", "P02:1", "P03:0", "P06:0"}, {"P02:0", "P02:1", "P03:0", "P06:0"}),
    ("Spreader onto the legs", {"P02:0", "P02:1", "P03:0", "P06:0", "P04:0"}, {"P04:0"}),
    ("Second end frame, the same", {"P02", "P03", "P04", "P06"}, {"P02:2", "P02:3", "P03:1", "P04:1", "P06:1"}),
    ("Beam onto the cleats", {"P01", "P02", "P03", "P04", "P06"}, {"P01"}),
    ("Stretcher onto the spreaders", {"P01", "P02", "P03", "P04", "P05", "P06"}, {"P05"}),
    ("Web onto the beam and the stretcher", {"P01", "P02", "P03", "P04", "P05", "P06", "P07"}, {"P07"}),
]


def step_figure(geo, meta, i):
    title, only, new = STEPS[i]
    svg = Svg(160, 120, "Step %d: %s" % (i + 1, title))
    svg.text(5, 8, "Step %d: %s" % (i + 1, title), 4, "start", "t b")
    svg.text(5, 115, "New parts shaded orange. %s revision %s, DRAFT." % (geo["raw"]["id"], geo["raw"]["revision"]), 3, "start")
    sc, ox, oy = iso_fit(geo, 10, 14, 140, 92)
    draw_iso(svg, geo, ox, oy, sc, only=only, new=new)
    return svg.render(dict(meta, figure="step-%d" % (i + 1)))


# ---------------------------------------------------------------------- CAD

def stl(geo):
    out = ["solid ac_bp_sh"]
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
    out.append("endsolid ac_bp_sh")
    return "\n".join(out) + "\n"


def scad(geo):
    p = geo["p"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0",
             "// %s revision %s: %s. Generated by tools/build.py from design/parameters.json." % (
                 geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"]),
             "// One sawhorse. A variant becomes part of the pack only through design/parameters.json",
             "// and a rebuild, which also updates the drawings, cut list, BOM and instructions.",
             "H = %s; Lb = %s; e = %s; splay = %s;   // height, beam length, overhang, leg splay (deg)" % (
                 fmt(p["height"]), fmt(p["beam_length"]), fmt(p["beam_overhang"]), fmt(p["splay_deg"])),
             "st = %s; gh = %s;                        // spreader top, gusset height" % (
                 fmt(p["spreader_top"]), fmt(p["gusset_height"])),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }",
             "module py(a0, a1, pts) { translate([0, a1, 0]) rotate([90, 0, 0]) linear_extrude(a1 - a0) polygon(pts); }"]
    colours = {"P01": "Tan", "P02": "Wheat", "P03": "Tan", "P04": "Wheat", "P05": "Tan", "P06": "BurlyWood", "P07": "BurlyWood"}
    for pt in geo["parts"]:
        lines.append("// %s %s" % (pt["id"], pt["name"]))
        for s in pt["solids"]:
            pts = ", ".join("[%.1f, %.1f]" % q for q in s["poly"])
            lines.append('color("%s") p%s(%.1f, %.1f, [%s]);' % (colours[pt["id"]], s["axis"], s["a0"], s["a1"], pts))
    return "\n".join(lines) + "\n"


def dxf(geo):
    """DXF R12: gusset and web outlines with screw-hole centres."""
    out = ["0", "SECTION", "2", "ENTITIES"]

    def line(a, b, layer):
        out.extend(["0", "LINE", "8", layer, "10", "%.1f" % a[0], "20", "%.1f" % a[1], "30", "0.0",
                    "11", "%.1f" % b[0], "21", "%.1f" % b[1], "31", "0.0"])

    def circle(c, r, layer):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.1f" % c[0], "20", "%.1f" % c[1], "30", "0.0", "40", "%.1f" % r])

    def text(c, s, layer):
        out.extend(["0", "TEXT", "8", layer, "10", "%.1f" % c[0], "20", "%.1f" % c[1], "30", "0.0", "40", "20.0", "1", s])
    gp, (u0, v0) = _part_profile(geo, "P06")
    for i in range(len(gp)):
        line(gp[i], gp[(i + 1) % len(gp)], "P06_OUTLINE")
    for (yy, zz) in geo["g_cleat"] + geo["g_legs"]:
        circle((yy - u0, zz - v0), 2.5, "P06_HOLES")
    gh = max(q[1] for q in gp)
    text((0, gh + 20), "P06 GUSSET 18 MM BIRCH PLY", "TEXT")
    ox = max(q[0] for q in gp) + 100
    L, W = geo["web_len"], geo["web_depth"]
    pts = [(ox, 0), (ox + L, 0), (ox + L, W), (ox, W)]
    for i in range(4):
        line(pts[i], pts[(i + 1) % 4], "P07_OUTLINE")
    for xx in geo["web_x"]:
        for zz in geo["web_z"]:
            circle((ox + xx - geo["web_x0"], zz - geo["p"]["spreader_top"]), 2.5, "P07_HOLES")
    text((ox, W + 20), "P07 WEB 18 MM BIRCH PLY", "TEXT")
    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"


# --------------------------------------------------------------- documents

def page_url(geo):
    return SITE + "pack-%s.html" % geo["raw"]["id"].lower()


def step_model(geo):
    """One sawhorse as a STEP AP214 solid model, one solid per part."""
    solids = [("%s %s" % (pt["id"], pt["name"]), [f for f, _ in _faces(s)])
              for pt in geo["parts"] for s in pt["solids"]]
    return packdocs.step(solids, "%s-%s" % (geo["raw"]["id"], geo["raw"]["revision"]), REVISION_DATE)


def nameplate(geo):
    """The label fixed to each built sawhorse (ac-build-pack-docs): 100 x 60 mm."""
    raw, d = geo["raw"], geo["duty"]
    qr, side = packdocs.qr_svg_group(page_url(geo), 72, 8, 0.55)
    lines = [
        (7, 11, 5.2, "bold", "%s revision %s" % (raw["id"], raw["revision"])),
        (7, 18, 3.6, "normal", "Sawhorse, one of a pair"),
        (7, 27, 3.4, "bold", "Rated load, between the end frames:"),
        (7, 32, 3.4, "normal", "%d kg spread, or %d kg at one point" % (d["distributed_load_kg"], d["point_load_kg"])),
        (7, 39, 3.4, "bold", "Not a step or platform."),
        (7, 46, 3.0, "normal", "Maker ____________  Built ________"),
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
        "description": "A pair of sawhorses for timber preparation, built from 45 x 95 C24 timber, 18 mm birch "
                       "plywood and screws; the beam is the wearing part and is replaceable.",
        "version": raw["revision"],
        "development-stage": "development (draft, not build-ready)",
        "made": False,
        "made-independently": False,
        "date-created": REVISION_DATE,
        "manifest-language": "en",
        "documentation-language": "en",
        "licensor": "Applied Commons",
        "license": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0",
                    "software": "GPL-3.0-or-later"},
        "documentation-home": page_url(geo),
        "function": "Supports timber and sheet material for marking out, crosscutting and ripping.",
        "keywords": ["sawhorse", "trestle", "workshop", "woodworking", "timber"],
        "bom": "materials/bom.csv",
        "tool-list": "materials/tools.csv",
        "manufacturing-instructions": "construction/instructions.md",
        "user-manual": "operation/operating-guide.md",
        "design-files": ["design/cad/sawhorse.step", "design/cad/sawhorse.scad", "design/cad/sawhorse.stl",
                         "design/cad/plywood-parts.dxf"],
        "standards-used": ["EN 1995-1-1 (Eurocode 5)", "EN 338", "AC ac-build-pack-docs"],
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
    d = geo["duty"]
    st = res["stability"]
    lines = ["# Calculation results: %s revision %s (one sawhorse)" % (geo["raw"]["id"], geo["raw"]["revision"]), "",
             "Generated by tools/build.py with engineering/calculations/calc.py. Digital checks only:",
             "they predict, they do not prove. Physical tests are in commissioning/acceptance-tests.md.", "",
             "Self-weight %s kg. Duty: %s kg distributed on the beam, %s kg at mid-beam, %s N along the beam and %s N across it at the top, %s kg on the end of the beam." % (
                 fmt(round(geo["mass_kg"], 1)), d["distributed_load_kg"], d["point_load_kg"],
                 d["horizontal_force_length_N"], d["horizontal_force_width_N"], d["end_point_load_kg"]), "",
             "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |",
             "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (
            c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"],
            "pass" if c["pass"] else "**FAIL**", c["notes"]))
    lines += ["", "## Stability", "",
              "The empty sawhorse tips with %.0f N (%.0f kg) on the end of the beam." % (st["end_point_N"], st["end_point_N"] / 9.81),
              "Pushed at the top, the empty sawhorse tips at %.0f N across the beam and %.0f N along it. The limits of use are %.0f N across and %.0f N along: each direction's tipping force divided by %s. With the %s kg distributed duty load on it, it tips at %.0f N across." % (
                  st["width"]["tipping_force_N"], st["length"]["tipping_force_N"], st["width"]["operating_limit_N"],
                  st["length"]["operating_limit_N"], d["tipping_safety_factor"], d["distributed_load_kg"], st["loaded_width_N"]),
              "", "## Predictions to check in commissioning", "",
              "- Beam, point load at mid-span: %.2f mm" % res["predictions"]["beam_point_deflection_mm"],
              "- Beam, distributed load: %.2f mm" % res["predictions"]["beam_udl_deflection_mm"],
              "", "## Screw capacities", ""]
    for name, s in sorted(res["screws"].items()):
        txt = "%s: F_v,Rk %.0f N (mode %s), F_v,Rd %.0f N" % (name, s["FvRk"], s["mode"], s["FvRd"])
        if "FaxRd" in s:
            txt += "; withdrawal %.0f mm, F_ax,Rd %.0f N" % (s["lef"], s["FaxRd"])
        lines.append("- " + txt)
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
    steps = md_to_html(files["construction/instructions.md"])
    for i in range(len(STEPS)):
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
    spec = importlib.util.spec_from_file_location("ac_sh_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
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
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"], "quantity": raw["quantity"],
        "height": fmt(p["height"]), "beam_length": fmt(p["beam_length"]), "beam_overhang": fmt(p["beam_overhang"]),
        "splay": fmt(p["splay_deg"]), "spreader_top": fmt(p["spreader_top"]), "gusset_height": fmt(p["gusset_height"]),
        "foot_spread": fmt(mm(2 * geo["foot_half_spread"])), "cleat_length": fmt(mm(geo["wc"])),
        "leg_top_z": fmt(mm(geo["zt"])), "web_top_below": fmt(WEB_TOP_BELOW_BEAM_TOP),
        "frame_gap": fmt(p["beam_length"] - 2 * p["beam_overhang"]),
        "mass_kg": fmt(round(geo["mass_kg"])), "steel_depth": fmt(mm(geo["steel_depth"])),
        "steel_free": fmt(fx["steel_free_depth"]),
        "n_boards": len(boards), "stock_length": fmt(raw["stock"]["timber_length"]), "n_sheets": len(layout),
        "n_s5x45": screw_total(geo, "S5x45"), "n_s5x70": screw_total(geo, "S5x70"), "n_s5x90": screw_total(geo, "S5x90"),
        "n_web_row": len(geo["web_x"]),
        "beam_x1": fmt(BEAM_SCREW_X[0]), "beam_x2": fmt(BEAM_SCREW_X[1]), "stretcher_x": fmt(STRETCHER_SCREW_X),
        "pilot5": fmt(fx["pilot_hole_5mm_screw"]), "web_pitch": fmt(round(geo["web_screw_pitch"], 1)),
        "calc_library": res["library"], "eta": "ETA-11/0030",
        "cb_cleat": "%s mm diameter, %s mm deep" % (fmt(fx["counterbore_cleat"][0]), fmt(fx["counterbore_cleat"][1])),
        "cb_spreader": "%s mm diameter, %s mm deep" % (fmt(fx["counterbore_spreader"][0]), fmt(fx["counterbore_spreader"][1])),
        "cb_stretcher": "%s mm diameter, %s mm deep" % (fmt(fx["counterbore_stretcher"][0]), fmt(fx["counterbore_stretcher"][1])),
        "dist_kg": d["distributed_load_kg"], "point_kg": d["point_load_kg"], "end_kg": d["end_point_load_kg"],
        "h_length": d["horizontal_force_length_N"], "h_width": d["horizontal_force_width_N"],
        "sf_tip": d["tipping_safety_factor"], "service_class": d["service_class"],
        "tip_width_N": "%.0f" % st["width"]["tipping_force_N"], "tip_length_N": "%.0f" % st["length"]["tipping_force_N"],
        "limit_width_N": "%.0f" % st["width"]["operating_limit_N"], "limit_length_N": "%.0f" % st["length"]["operating_limit_N"],
        "end_tip_kg": "%.0f" % (st["end_point_N"] / 9.81), "loaded_width_N": "%.0f" % st["loaded_width_N"],
        "pred_point": "%.1f" % res["predictions"]["beam_point_deflection_mm"],
        "lim_point": "%.1f" % (1.5 * res["predictions"]["beam_point_deflection_mm"] + 0.5),
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"]),
        "calc_result": "all strength, stiffness and stability checks pass" if res["all_pass"] else "A CHECK FAILS",
        "cost_line": summary_line(bsum), "known_total": money(bsum["known_total_eur"]),
        "unknown_items": ", ".join(bsum["unknown_items"]) or "none", "price_date": bsum["price_date"],
        "cut_table": md_table(cuts, CUT_FIELDS),
        "bom_table": md_table(bom_rows, ["line", "item", "description", "purchase_qty", "purchase_unit", "unit_price_eur",
                                         "line_total_eur"]),
    }
    for pid, r in part.items():
        ctx[pid + ".length"] = r["length_mm"]
        ctx[pid + ".width"] = r["width_mm"]
        ctx[pid + ".qty"] = r["qty"]
    leg = next(x for x in geo["parts"] if x["id"] == "P02")
    ctx["P02.stock"] = fmt(leg["stock_length"])
    return ctx


TESTS = ["T1", "T2", "T3", "T4", "T5", "T6"]


def test_record(ctx):
    rows = [{"test": t_, "date": "", "tester": "", "revision": ctx["revision"], "as_built_changes": "",
             "measured": "", "predicted_or_limit": "", "result": "", "notes": ""} for t_ in TESTS]
    pred = {"T1": "no rocking; beam tops level within 2 mm", "T2": "<= 1 mm residual",
            "T3": "<= %s mm" % ctx["lim_point"], "T4": "no movement",
            "T5": "about %s kg on the end (calc); no tip at %s kg" % (ctx["end_tip_kg"], ctx["end_kg"]),
            "T6": "no steel within %s mm of the beam top" % ctx["steel_free"]}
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
    return {
        "schema": "ac-pack-manifest/0.2",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": dict(sorted(dict(geo["p"], quantity=raw["quantity"], length=geo["p"]["beam_length"],
                                    width=mm(2 * geo["foot_half_spread"]), height=geo["p"]["height"]).items())),
        "parameters_sha256_12": geo["param_hash"],
        "graph": {"need": "local-make-and-repair", "capabilities": ["ws-woodworking", "ws-hand-tools-fastening"],
                  "implementation": "proposed: sawhorses for timber preparation in a workshop"},
        "selected_source": {"route": "invent", "basis": "open-design screen G-01 (research/G-01-adopt-screen.md)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "status": {
            "release": "draft",
            "build_ready": False,
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": [
                "no independent review recorded (engineering/review.md)",
                "no physical test evidence (evidence/README.md)",
                PDF_BLOCKER,
            ] + (["prices unknown for: %s" % ", ".join(bsum["unknown_items"])] if bsum["unknown_items"] else []),
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [q for q in DERIVED if q.startswith("design/drawings/SH-")],
            "assembly_views": [q for q in DERIVED if q.startswith("construction/figures/")],
            "cad": ["design/cad/sawhorse.scad", "design/cad/sawhorse.stl", "design/cad/plywood-parts.dxf", "design/cad/sawhorse.step"],
            "okh": "okh.yml", "nameplate": "design/drawings/nameplate.svg",
            "printable_pdf": {"missing": PDF_BLOCKER},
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
            "changelog": "CHANGELOG.md", "licence": "LICENSE.md",
            "offline": "pack.html",
        },
        "calculations": {"library": {"name": "accalc", "version": res["library"], "path": LIBRARY_DIR},
                         "strength_and_stiffness_pass": res["strength_pass"],
                         "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("TIP")),
                         "stability_basis": "end load and loaded working force, factor %s" % geo["duty"]["tipping_safety_factor"],
                         "governing_utilisation": round(max(c["utilisation"] for c in res["checks"]), 3)},
        "cost": bsum,
        "mass_kg": round(geo["mass_kg"], 1),
        "safety_constraints": [
            "not a step, platform or scaffold trestle",
            "keep loads between the end frames; push limits in operating-guide.md",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": ["structural screws HBS 5 x 70 and 5 x 90 with an ETA (Rotho Blaas, ETA-11/0030, or equal)"],
        "standards": ["ac-build-pack-docs"],
        "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later"},
        "files": files,
    }


def licence_for(rel):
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
                                                                     "used_mm", "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    files["design/drawings/SH-001-general-arrangement.svg"] = drawing_ga(geo, meta)
    files["design/drawings/SH-002-parts.svg"] = drawing_parts(geo, meta)
    files["design/drawings/SH-003-joints.svg"] = drawing_joints(geo, meta)
    files["design/drawings/SH-004-cutting-plans.svg"] = drawing_cutting(geo, meta, boards, layout)
    for i in range(len(STEPS)):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i)
    files["design/cad/sawhorse.stl"] = stl(geo)
    files["design/cad/sawhorse.scad"] = scad(geo)
    files["design/cad/plywood-parts.dxf"] = dxf(geo)
    files["design/cad/sawhorse.step"] = step_model(geo)
    files["design/drawings/nameplate.svg"] = nameplate(geo)
    files["okh.yml"] = okh(geo)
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
    print("built %s revision %s: %d derived files; strength/stiffness %s; stability %s; %s" % (
        geo["raw"]["id"], geo["raw"]["revision"], len(DERIVED) + 1,
        "pass" if res["strength_pass"] else "FAIL", "pass" if res["all_pass"] else "FAIL", summary_line(bsum)))


if __name__ == "__main__":
    main()
