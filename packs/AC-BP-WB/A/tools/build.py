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

DERIVED = [
    "README.md", "design-basis.md", "pack.html",
    "design/drawings/WB-001-general-arrangement.svg",
    "design/drawings/WB-002-parts.svg",
    "design/drawings/WB-003-joints.svg",
    "design/drawings/WB-004-cutting-plans.svg",
    "design/cad/workbench.scad", "design/cad/workbench.stl", "design/cad/panels.dxf",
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

FIXED_SECTION = (45, 95)      # revision A's screw patterns are drawn for this section
SCREW_RAIL = {"item": "S6x100", "d": 6.0, "length": 100}
SCREW_LAM = {"item": "S5x70", "d": 5.0, "length": 70}
SCREW_PANEL = {"item": "S5x45", "d": 5.0, "length": 45}
LONG_JOINT = [(45.0, 42.0), (45.0, 77.0), (75.0, 42.0), (75.0, 77.0)]   # (from rail end, below rail top)
SHORT_JOINT = [(67.5, 60.0), (112.5, 42.0), (112.5, 77.0)]             # (from rail end, below rail top)
DENSITY_C24_MEAN = 420.0      # kg/m3, EN 338:2016
PLY_MASS_M2 = 12.2            # kg/m2, 18 mm birch, Metsä Wood data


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

def geometry(raw):
    c = dict(raw["controlled"])
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    if (c["timber_thickness"], c["timber_depth"]) != FIXED_SECTION:
        raise SystemExit("revision A is engineered for 45 x 95 mm timber only")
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

    parts = []

    def part(pid, name, material, length, width, thick, boxes, notes=""):
        parts.append({"id": pid, "name": name, "material": material, "length": length,
                      "width": width, "thickness": thick, "qty": len(boxes) if pid not in ("P02",) else 1,
                      "boxes": boxes, "notes": notes})

    part("P01", "Top", "PLY18", L, W, tt, [(-oe, -os_, leg_len, Lf + oe, Df + os_, H)])
    shelf_boxes = [(nx, 0, z_lt, Lf - nx, Df, z_lt + tt),
                   (0, ny, z_lt, nx, Df - ny, z_lt + tt),
                   (Lf - nx, ny, z_lt, Lf, Df - ny, z_lt + tt)]
    part("P02", "Shelf", "PLY18", Lf, Df, tt, shelf_boxes,
         "corner notches %s x %s mm at all four corners" % (fmt(nx), fmt(ny)))
    legs = []
    leg_origins = []
    for xi, x0 in enumerate((t, Lf - t - lx)):
        for yi, y0 in enumerate((t, Df - t - ly)):
            leg_origins.append((x0, y0, xi, yi))
            for k in range(2):
                legs.append((x0, y0 + k * t, 0, x0 + lx, y0 + (k + 1) * t, leg_len))
    part("P03", "Leg lamina", "T45x95", leg_len, h, t, legs, "two laminae glued and screwed make one leg")
    lr = []
    for z0, z1 in ((z_ub, z_ut), (z_lb, z_lt)):
        for y0 in (0, Df - t):
            lr.append((t, y0, z0, Lf - t, y0 + t, z1))
    part("P04", "Long rail", "T45x95", Lf - 2 * t, h, t, lr, "two upper, two lower")
    sr = []
    for z0, z1 in ((z_ub, z_ut), (z_lb, z_lt)):
        for x0 in (0, Lf - t):
            sr.append((x0, 0, z0, x0 + t, Df, z1))
    part("P05", "Short rail", "T45x95", Df, h, t, sr, "two upper, two lower")

    # screws -----------------------------------------------------------
    screws = []   # (item, x, y, z, direction, length)
    for (x0, y0, xi, yi) in leg_origins:
        # long-rail screws: driven along y from the rail's outer face
        rail_end_x = t if xi == 0 else Lf - t
        sgn_x = 1 if xi == 0 else -1
        face_y, dir_y = (0, 1) if yi == 0 else (Df, -1)
        for z_top in (z_ut, z_lt):
            for along, down in LONG_JOINT:
                screws.append(("S6x100", rail_end_x + sgn_x * along, face_y, z_top - down, (0, dir_y, 0), SCREW_RAIL["length"]))
        # short-rail screws: driven along x from the rail's outer face
        face_x, dir_x = (0, 1) if xi == 0 else (Lf, -1)
        rail_end_y, sgn_y = (0, 1) if yi == 0 else (Df, -1)
        for z_top in (z_ut, z_lt):
            for along, down in SHORT_JOINT:
                screws.append(("S6x100", face_x, rail_end_y + sgn_y * along, z_top - down, (dir_x, 0, 0), SCREW_RAIL["length"]))
        # lamination screws: from the inner lamina's inner face
        inner_face_y = y0 + 2 * t if yi == 0 else y0
        d_y = -1 if yi == 0 else 1
        z_lo = z_lt + tt + 25
        zs = [z_lo + k * (z_ub - 25 - z_lo) / 2 for k in range(3)]
        for xo in (25, lx - 25):
            for z in zs:
                screws.append(("S5x70", x0 + xo, inner_face_y, z, (0, d_y, 0), SCREW_LAM["length"]))
    sp = raw["fixing"]["panel_screw_spacing_max"]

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
        screws.append(("S5x45", x, y, H, (0, 0, -1), SCREW_PANEL["length"]))
    for (x, y) in shelf_screws:
        screws.append(("S5x45", x, y, z_lt + tt, (0, 0, -1), SCREW_PANEL["length"]))

    clash = _min_screw_clearance(screws)
    if clash < 8.0:
        raise SystemExit("screws inside a leg come closer than 8 mm (%.1f mm)" % clash)

    # mass -----------------------------------------------------------
    mass = 0.0
    for pt in parts:
        for b in pt["boxes"]:
            vol = (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]) * 1e-9
            if pt["material"] == "PLY18":
                mass += vol / (tt * 1e-3) * PLY_MASS_M2
            else:
                mass += vol * DENSITY_C24_MEAN

    geo = {
        "raw": raw, "p": c, "duty": raw["duty"], "parts": parts, "screws": screws,
        "top_screws": top_screws, "shelf_screws": shelf_screws,
        "Lf": Lf, "Df": Df, "leg_x": lx, "leg_y": ly, "leg_length": leg_len,
        "z": {"upper_top": z_ut, "upper_bottom": z_ub, "lower_top": z_lt, "lower_bottom": z_lb},
        "notch": (nx, ny), "leg_origins": leg_origins,
        "top_span": Df - t, "long_rail_span": Lf - 2 * t - lx, "short_rail_span": Df - 2 * t - ly,
        "screw_long": SCREW_RAIL,
        "joint_long_screws": [(a, -d) for a, d in LONG_JOINT],
        "joint_short_screws": [(a, -d) for a, d in SHORT_JOINT],
        "upper_group_z": z_ut - 59.5, "lower_group_z": z_lt - 59.5,
        "mass_kg": mass,
        "tip_arm_width": Df / 2 - t, "tip_arm_length": Lf / 2 - t,
        "screw_clearance": clash,
    }
    return geo


def lam_heights(geo):
    zs = sorted({round(s[3], 1) for s in geo["screws"] if s[0] == "S5x70"})
    return ", ".join(fmt(z) for z in zs)


def _min_screw_clearance(screws):
    """Smallest distance between the axes of two screws that lie in the same leg."""
    def seg(s):
        _, x, y, z, d, ln = s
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

def cut_list(geo):
    rows = []
    for pt in geo["parts"]:
        rows.append({"part": pt["id"], "name": pt["name"], "material": pt["material"], "qty": pt["qty"],
                     "length_mm": fmt(pt["length"]), "width_mm": fmt(pt["width"]),
                     "thickness_mm": fmt(pt["thickness"]), "notes": pt["notes"]})
    return rows


def stock_plan(geo):
    s = geo["raw"]["stock"]
    usable = s["timber_length"] - 2 * s["end_trim"]
    pieces = []
    for pt in geo["parts"]:
        if pt["material"] == "T45x95":
            pieces += [(pt["length"], pt["id"])] * pt["qty"]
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
    timber_mm = sum(p["length"] * p["qty"] for p in geo["parts"] if p["material"] == "T45x95")
    count = {}
    for s in geo["screws"]:
        count[s[0]] = count.get(s[0], 0) + 1
    lines = [
        ("T45x95", "P03 P04 P05", timber_mm / 1000.0, "m", len(boards) * stock_len / 1000.0,
         "buy", "%d lengths of %s mm; see stock-plan.csv" % (len(boards), fmt(stock_len))),
        ("PLY18", "P01 P02", 1 if len(layout) == 1 else 2, "sheet", len(layout), "buy",
         "EN 636-2 or EN 636-3 for an unheated building; see procurement.md"),
        ("S6x100", "rail-to-leg joints", count["S6x100"], "pcs", None, "buy", "WB-003 joint pattern"),
        ("S5x70", "leg lamination", count["S5x70"], "pcs", None, "buy", "WB-003 lamination pattern"),
        ("S5x45", "P01 P02 to rails", count["S5x45"], "pcs", None, "buy", "WB-002 hole positions"),
        ("GLUE-D3", "leg lamination", 1, "bottle", 1, "buy", "about 0.1 l is used; the rest is workshop stock"),
        ("WALLFIX", "stability", 1, "set", 1, "buy",
         "required unless the shelf is ballasted (operating-guide.md); choose fixings for the wall"),
    ]
    rows = []
    known_total = 0.0
    unknown = []
    for i, (item, parts, qty, unit, pqty, mbr, note) in enumerate(lines, 1):
        p = pr[item]
        pu = p["purchase_unit"]
        if pqty is None:
            size = pack_size(pu)
            pqty = int(math.ceil(qty / size))
        price = p["unit_price_eur"].strip()
        if price:
            total = float(price) * pqty
            known_total += total
            price_txt, total_txt = money(float(price)), money(total)
        else:
            unknown.append(item)
            price_txt, total_txt = "unknown", "unknown"
        rows.append({"line": i, "item": item, "parts": parts, "description": p["description"],
                     "qty_required": fmt(round(qty, 2)) if isinstance(qty, float) else qty,
                     "unit_required": unit, "purchase_qty": fmt(round(pqty, 2)) if isinstance(pqty, float) else pqty,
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
    svg.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (raw["id"], raw["revision"], raw["title"]), 2.8, "start")
    svg.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale_txt, sheet_of), 2.6, "start")
    svg.text(x0 + 3, y0 + 37, "Parameters %s. Licence CERN-OHL-S-2.0. Applied Commons." % geo["param_hash"], 2.6, "start")
    svg.text(20, 20, "DRAFT: NOT BUILD-READY. Independent review and physical tests outstanding.", 4, "start", "warn")


def project(box, view):
    x0, y0, z0, x1, y1, z1 = box
    if view == "front":
        return (x0, z0, x1, z1), y0          # depth: larger y is farther
    if view == "end":
        return (y0, z0, y1, z1), -x1         # seen from the right-hand end
    if view == "plan":
        return (x0, y0, x1, y1), -z1         # seen from above
    raise ValueError(view)


def draw_view(svg, geo, view, ox, oy, sc, only=None, classes=None):
    items = []
    for pt in geo["parts"]:
        if only and pt["id"] not in only:
            continue
        for b in pt["boxes"]:
            (a0, b0, a1, b1), depth = project(b, view)
            items.append((-depth, pt["id"], a0, b0, a1, b1, pt["material"]))
    items.sort()
    for _, pid, a0, b0, a1, b1, mat in items:
        cls = (classes or {}).get(pid, "ply" if mat == "PLY18" else "timber")
        svg.rect(ox + a0 * sc, oy - b1 * sc, (a1 - a0) * sc, (b1 - b0) * sc, cls)


ISO_R = (1 / math.sqrt(2), -1 / math.sqrt(2), 0)
ISO_U = (1 / math.sqrt(6), 1 / math.sqrt(6), 2 / math.sqrt(6))


def iso_pt(x, y, z):
    return (x * ISO_R[0] + y * ISO_R[1], -(x * ISO_U[0] + y * ISO_U[1] + z * ISO_U[2]))


def draw_iso(svg, geo, ox, oy, sc, only=None, new=()):
    boxes = []
    for pt in geo["parts"]:
        idx = None
        if only is not None:
            sel = [o for o in only if o == pt["id"] or o.startswith(pt["id"] + ":")]
            if not sel:
                continue
            if pt["id"] not in only:
                idx = {int(o.split(":")[1]) for o in sel}
        for bi, b in enumerate(pt["boxes"]):
            if idx is not None and bi not in idx:
                continue
            col = "#f4b183" if (pt["id"] in new or "%s:%d" % (pt["id"], bi) in new) else (
                "#efe2c4" if pt["material"] == "PLY18" else "#f7eedb")
            boxes.append((b, col))
    for b, col in _iso_order(boxes):
        x0, y0, z0, x1, y1, z1 = b
        quads = (
            ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], _shade(col, 0.78)),   # end facing the viewer
            ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], _shade(col, 0.88)),   # front
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], col),                 # top
        )
        for q, fill in quads:
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in (iso_pt(*p) for p in q)], "part", fill)


def iso_fit(geo, bx, by, w, h):
    """Scale and origin that fit the whole assembly into the box (bx, by, w, h)."""
    rs = [_iso_rect(b) for pt in geo["parts"] for b in pt["boxes"]]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def _iso_rect(b):
    pts = [iso_pt(x, y, z) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def _iso_order(boxes):
    """Back-to-front order of non-overlapping boxes, seen from (-x, -y, +z)."""
    def behind(a, b):
        return a[0] >= b[3] - 1e-9 or a[1] >= b[4] - 1e-9 or a[5] <= b[2] + 1e-9
    n = len(boxes)
    rects = [_iso_rect(b) for b, _ in boxes]
    after = {i: set() for i in range(n)}
    indeg = [0] * n
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            ri, rj = rects[i], rects[j]
            if ri[2] <= rj[0] or rj[2] <= ri[0] or ri[3] <= rj[1] or rj[3] <= ri[1]:
                continue
            if behind(boxes[i][0], boxes[j][0]) and not behind(boxes[j][0], boxes[i][0]):
                if j not in after[i]:
                    after[i].add(j)
                    indeg[j] += 1

    def depth(i):
        b = boxes[i][0]
        return ((b[0] + b[3]) + (b[1] + b[4]) - (b[2] + b[5]), i)
    out, done = [], [False] * n
    while len(out) < n:
        ready = [i for i in range(n) if not done[i] and indeg[i] == 0]
        if not ready:
            ready = [i for i in range(n) if not done[i]]
        i = max(ready, key=depth)
        done[i] = True
        out.append(boxes[i])
        for j in after[i]:
            indeg[j] -= 1
    return out


def _shade(hexcol, f):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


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
    draw_view(svg, geo, "plan", ox, py, sc, only={"P02", "P03", "P04", "P05"})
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
    svg.text(260, ly + 6 + 5 * 5 + 3, "Fasteners and joints: WB-003. Cutting: WB-004.", 2.6, "start")
    return svg.render(dict(meta, sheet="WB-001"))


def drawing_parts(geo, meta):
    p = geo["p"]
    svg = Svg(420, 297, "WB-002 Parts")
    sheet_frame(svg, geo, "WB-002", "Parts", "1:10", "2 of 4")
    sc = 0.1
    y = 40
    for pt in geo["parts"]:
        if pt["material"] != "T45x95":
            continue
        svg.text(30, y - 3, "%s %s: qty %d, C24 45 x 95, length %s" % (pt["id"], pt["name"], pt["qty"], fmt(pt["length"])),
                 3, "start", "t b")
        svg.rect(30, y, pt["length"] * sc, pt["width"] * sc, "timber")
        svg.dim_h(30, 30 + pt["length"] * sc, y + pt["width"] * sc, 6, pt["length"], pt["id"] + ".length")
        svg.dim_v(y, y + pt["width"] * sc, 30 + pt["length"] * sc, 5, pt["width"], pt["id"] + ".width")
        y += 30
    # top plan with screw holes
    top = geo["parts"][0]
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
    sh = geo["parts"][1]
    nx, ny = geo["notch"]
    sx0 = tx + top["length"] * sc + 30
    svg.text(sx0, ty - 4, "P02 Shelf: qty 1, birch plywood 18", 3, "start", "t b")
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
    svg = Svg(420, 297, "WB-003 Joints and fixings")
    sheet_frame(svg, geo, "WB-003", "Joints and fixings", "1:2.5", "3 of 4")
    sc = 0.4
    t, h = FIXED_SECTION
    # long rail on leg front face (view from the front)
    x0, y0 = 30, 50
    svg.text(x0, y0 - 18, "A  Long rail P04 to leg, seen from the front (4 screws 6 x 100 per joint)", 3, "start", "t b")
    leg_w = geo["leg_x"]
    svg.rect(x0 + t * sc, y0 - 10, leg_w * sc, 75, "hid")
    svg.rect(x0 + t * sc, y0, 150 * sc, h * sc, "timber")
    svg.rect(x0, y0, t * sc, h * sc, "timber")
    svg.text(x0 + (t + 75) * sc, y0 + h * sc + 4, "P04 (its end is covered by P05, left)", 2.4)
    for along, down in LONG_JOINT:
        svg.circle(x0 + (t + along) * sc, y0 + down * sc, 3 * sc)
    svg.dim_h(x0 + t * sc, x0 + (t + LONG_JOINT[0][0]) * sc, y0, -4, LONG_JOINT[0][0], "joint_long.e1")
    svg.dim_h(x0 + t * sc, x0 + (t + LONG_JOINT[2][0]) * sc, y0, -10, LONG_JOINT[2][0], "joint_long.e2")
    svg.dim_v(y0, y0 + LONG_JOINT[0][1] * sc, x0 + (t + 150) * sc, 4, LONG_JOINT[0][1], "joint_long.r1")
    svg.dim_v(y0, y0 + LONG_JOINT[1][1] * sc, x0 + (t + 150) * sc, 12, LONG_JOINT[1][1], "joint_long.r2")
    svg.text(x0 + t * sc, y0 + h * sc + 12, "Leg outline dashed. Distances from the rail end and from the rail top.", 2.4, "start")
    # short rail on leg end face
    x1 = 230
    svg.text(x1, y0 - 18, "B  Short rail P05 to leg, seen from the end (3 screws 6 x 100 per joint)", 3, "start", "t b")
    svg.rect(x1 + t * sc, y0 - 10, geo["leg_y"] * sc, 75, "hid")
    svg.line(x1 + 2 * t * sc, y0 - 10, x1 + 2 * t * sc, y0 + 65, "hid")
    svg.rect(x1, y0, 160 * sc, h * sc, "timber")
    for along, down in SHORT_JOINT:
        svg.circle(x1 + along * sc, y0 + down * sc, 3 * sc)
    svg.dim_h(x1, x1 + SHORT_JOINT[0][0] * sc, y0, -4, SHORT_JOINT[0][0], "joint_short.e1")
    svg.dim_h(x1, x1 + SHORT_JOINT[1][0] * sc, y0, -10, SHORT_JOINT[1][0], "joint_short.e2")
    svg.dim_v(y0, y0 + SHORT_JOINT[0][1] * sc, x1 + 160 * sc, 4, SHORT_JOINT[0][1], "joint_short.r0")
    svg.dim_v(y0, y0 + SHORT_JOINT[1][1] * sc, x1 + 160 * sc, 12, SHORT_JOINT[1][1], "joint_short.r1")
    svg.dim_v(y0, y0 + SHORT_JOINT[2][1] * sc, x1 + 160 * sc, 20, SHORT_JOINT[2][1], "joint_short.r2")
    svg.text(x1, y0 + h * sc + 12, "Distances from the rail end (front or back face of the frame) and the rail top.", 2.4, "start")
    svg.text(x1, y0 + h * sc + 16, "Leg glue line dashed: no screw on it.", 2.4, "start")
    # notes
    ny0 = 128
    notes = [
        "Same patterns at the upper and the lower rails, at all four legs (mirror at the right-hand end and at the back).",
        "Predrill every 6 x 100 screw with a %s mm bit through the rail and 55 mm into the leg." % fmt(geo["raw"]["fixing"]["pilot_hole_rail_screw"]),
        "Screws of joint A and joint B pass at different heights inside the leg; the pattern keeps at least %s mm between screw axes." % fmt(math.floor(geo["screw_clearance"])),
        "C  Leg lamination: two P03 glued face to face with D3 PVA, then %d screws 5 x 70 per leg from the inner face," % geo["raw"]["fixing"]["lamination_screws_per_leg"],
        "   25 mm from each edge, at three heights between the shelf and the upper rail: %s mm above the floor." % lam_heights(geo),
        "D  Top and shelf: screws 5 x 45 on the rail centrelines at no more than %s mm, %s mm pilot, heads 1 to 2 mm below the surface." % (
            fmt(geo["raw"]["fixing"]["panel_screw_spacing_max"]), fmt(geo["raw"]["fixing"]["pilot_hole_panel_screw"])),
        "Screw counts: 6 x 100: %d; 5 x 70: %d; 5 x 45: %d (see materials/bom.csv)." % tuple(
            sum(1 for s in geo["screws"] if s[0] == k) for k in ("S6x100", "S5x70", "S5x45")),
    ]
    for i, n in enumerate(notes):
        svg.text(30, ny0 + i * 7, n, 2.8, "start")
    svg.dims["screw_count.S6x100"] = str(sum(1 for s in geo["screws"] if s[0] == "S6x100"))
    svg.dims["screw_count.S5x70"] = str(sum(1 for s in geo["screws"] if s[0] == "S5x70"))
    svg.dims["screw_count.S5x45"] = str(sum(1 for s in geo["screws"] if s[0] == "S5x45"))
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
    sc2 = 1 / 15.0
    sx, sy = s["sheet"]
    y2 = y + len(boards) * 14 + 16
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


STEPS = [
    ("Laminate four legs", {"P03"}, {"P03"}),
    ("Front frame: two legs and two long rails", {"P03:0", "P03:1", "P03:4", "P03:5", "P04:0", "P04:2"}, {"P04:0", "P04:2"}),
    ("Back frame: the same, mirrored", {"P03", "P04:0", "P04:2", "P04:1", "P04:3"}, {"P04:1", "P04:3"}),
    ("Join the frames with the short rails", {"P03", "P04", "P05"}, {"P05"}),
    ("Fit the shelf", {"P02", "P03", "P04", "P05"}, {"P02"}),
    ("Fit the top", {"P01", "P02", "P03", "P04", "P05"}, {"P01"}),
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
    out = ["solid ac_bp_wb"]
    for pt in geo["parts"]:
        for b in pt["boxes"]:
            x0, y0, z0, x1, y1, z1 = b
            v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                 (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
            tris = [((0, 2, 1), (0, 0, -1)), ((0, 3, 2), (0, 0, -1)), ((4, 5, 6), (0, 0, 1)), ((4, 6, 7), (0, 0, 1)),
                    ((0, 1, 5), (0, -1, 0)), ((0, 5, 4), (0, -1, 0)), ((2, 3, 7), (0, 1, 0)), ((2, 7, 6), (0, 1, 0)),
                    ((1, 2, 6), (1, 0, 0)), ((1, 6, 5), (1, 0, 0)), ((3, 0, 4), (-1, 0, 0)), ((3, 4, 7), (-1, 0, 0))]
            for (a, b_, c), n in tris:
                out.append("facet normal %d %d %d" % n)
                out.append("outer loop")
                for k in (a, b_, c):
                    out.append("vertex %.1f %.1f %.1f" % v[k])
                out.append("endloop")
                out.append("endfacet")
    out.append("endsolid ac_bp_wb")
    return "\n".join(out) + "\n"


def scad(geo):
    p = geo["p"]
    nx, ny = geo["notch"]
    return """// SPDX-License-Identifier: CERN-OHL-S-2.0
// %s revision %s: %s. Generated by tools/build.py from design/parameters.json.
// Editable: change the values below to explore a variant in OpenSCAD, but a
// variant becomes part of the pack only through design/parameters.json and a
// rebuild, which also updates the drawings, cut list, BOM and instructions.
L = %s; W = %s; H = %s;          // overall length, width, height
oe = %s; os = %s;                // top overhang at the ends and the sides
tt = %s;                          // top and shelf thickness
t = 45; h = 95;                   // timber section (fixed in revision A)
zl = %s;                          // top of the lower rails above the floor
Lf = L - 2*oe; Df = W - 2*os; ll = H - tt;
lx = h; ly = 2*t; nx = t + lx; ny = t + ly;
module box(a, b) { translate(a) cube([b[0]-a[0], b[1]-a[1], b[2]-a[2]]); }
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
             "Generated by tools/build.py with engineering/calculations/calc.py. Digital checks only:",
             "they predict, they do not prove. Physical tests are in commissioning/acceptance-tests.md.", "",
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
    st = res["stability"]
    lines += ["", "## Stability", "",
              "The empty, unfixed bench tips when pushed at the top across its width by %.0f N (about %.0f kg-force) and along its length by %.0f N." % (
                  st["width"]["tipping_force_N"], st["width"]["tipping_force_N"] / 9.81, st["length"]["tipping_force_N"]),
              "The design therefore requires one of: fixing to a wall or the floor (BOM line WALLFIX), or ballast on the shelf of at least %.0f kg." % (
                  math.ceil(max(st["width"]["ballast_kg"], st["length"]["ballast_kg"], st["edge_ballast_kg"]))),
              "Without either, the operating limits are %.0f N across and %.0f N along (tipping force divided by %s)." % (
                  st["width"]["operating_limit_N"], st["length"]["operating_limit_N"], geo["duty"]["tipping_safety_factor"]),
              "", "## Predictions to check in commissioning", "",
              "- Top, centre of the distributed load: %.2f mm" % res["predictions"]["top_udl_deflection_mm"],
              "- Top, point load at mid-depth: %.2f mm" % res["predictions"]["top_point_deflection_mm"],
              "- Long rail, point load at midspan: %.2f mm" % res["predictions"]["long_rail_point_deflection_mm"],
              "", "## Screw capacity", "",
              "6 x 100 screw, single shear 45 mm into %d mm: F_v,Rk %.0f N (mode %s), F_v,Rd %.0f N." % (
                  SCREW_RAIL["length"] - 45, res["screw"]["FvRk"], res["screw"]["mode"], res["screw"]["FvRd"]),
              "", "## Assumptions", ""]
    lines += ["- " + a for a in res["assumptions"]]
    lines += ["", "## Result", "",
              ("All strength and stiffness checks pass. The stability checks %s for the empty, unfixed bench, so fixing or ballast is a condition of use." % (
                  "pass" if res["all_pass"] else "fail")) if res["passes_when_fixed"] else
              "**At least one strength or stiffness check fails: the design must change before release.**", ""]
    return "\n".join(lines)


def md_to_html(md):
    out, para, lst, table = [], [], None, []

    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: '<a href="%s">%s</a>' % (_local_href(m.group(2)), m.group(1)), s)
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


def _local_href(h):
    if h.startswith("http"):
        return h
    return h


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
    spec = importlib.util.spec_from_file_location("ac_wb_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def build(pack):
    raw = load_parameters(pack)
    geo = geometry(raw)
    geo["param_hash"] = sha256(read(pack, "design/parameters.json").encode())[:12]
    calc = load_calc(pack)
    res = calc.run(geo)
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, boards, layout = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, boards, layout)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {}
    files["materials/cut-list.csv"] = write_csv(None, cuts, ["part", "name", "material", "qty", "length_mm", "width_mm",
                                                              "thickness_mm", "notes"])
    files["materials/stock-plan.csv"] = write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts", "used_mm",
                                                                     "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    files["design/drawings/WB-001-general-arrangement.svg"] = drawing_ga(geo, meta)
    files["design/drawings/WB-002-parts.svg"] = drawing_parts(geo, meta)
    files["design/drawings/WB-003-joints.svg"] = drawing_joints(geo, meta)
    files["design/drawings/WB-004-cutting-plans.svg"] = drawing_cutting(geo, meta, boards, layout)
    for i in range(len(STEPS)):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i)
    files["design/cad/workbench.stl"] = stl(geo)
    files["design/cad/workbench.scad"] = scad(geo)
    files["design/cad/panels.dxf"] = dxf(geo)
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"],
          "mass_kg": round(geo["mass_kg"], 2), "all_pass": res["all_pass"], "passes_when_fixed": res["passes_when_fixed"],
          "checks": [dict(c, action=round(c["action"], 3), resistance=round(c["resistance"], 3),
                          utilisation=round(c["utilisation"], 3)) for c in res["checks"]],
          "predictions": {k: round(v, 3) for k, v in res["predictions"].items()},
          "stability": {k: ({kk: round(vv, 1) for kk, vv in v.items()} if isinstance(v, dict) else round(v, 1))
                        for k, v in res["stability"].items()},
          "screw": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in res["screw"].items()},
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
        data = files[rel]
        path = os.path.join(pack, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)
    manifest = make_manifest(pack, geo, res, bsum)
    with open(os.path.join(pack, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return geo, res, bsum


def context(geo, res, cuts, bom_rows, bsum, boards, layout):
    p, raw, d = geo["p"], geo["raw"], geo["duty"]
    st = res["stability"]
    part = {r["part"]: r for r in cuts}
    cnt = {k: sum(1 for s in geo["screws"] if s[0] == k) for k in ("S6x100", "S5x70", "S5x45")}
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
        "n_s6x100": cnt["S6x100"], "n_s5x70": cnt["S5x70"], "n_s5x45": cnt["S5x45"],
        "n_top_screws": len(geo["top_screws"]), "n_shelf_screws": len(geo["shelf_screws"]),
        "panel_spacing": fmt(raw["fixing"]["panel_screw_spacing_max"]),
        "pilot_rail": fmt(raw["fixing"]["pilot_hole_rail_screw"]), "pilot_panel": fmt(raw["fixing"]["pilot_hole_panel_screw"]),
        "lam_heights": lam_heights(geo),
        "dist_kg": d["distributed_load_kg"], "point_kg": d["point_load_kg"], "patch": d["point_load_patch"],
        "h_length": d["horizontal_force_length_N"], "h_width": d["horizontal_force_width_N"],
        "sf_tip": d["tipping_safety_factor"], "service_class": d["service_class"],
        "tip_width_N": "%.0f" % st["width"]["tipping_force_N"], "tip_length_N": "%.0f" % st["length"]["tipping_force_N"],
        "limit_width_N": "%.0f" % st["width"]["operating_limit_N"], "limit_length_N": "%.0f" % st["length"]["operating_limit_N"],
        "ballast_kg": "%.0f" % math.ceil(max(st["width"]["ballast_kg"], st["length"]["ballast_kg"], st["edge_ballast_kg"])),
        "edge_point_kg": "%.0f" % (st["edge_point_N"] / 9.81),
        "pred_udl": "%.1f" % res["predictions"]["top_udl_deflection_mm"],
        "pred_point": "%.1f" % res["predictions"]["top_point_deflection_mm"],
        "pred_rail": "%.1f" % res["predictions"]["long_rail_point_deflection_mm"],
        "lim_udl": "%.1f" % (1.5 * res["predictions"]["top_udl_deflection_mm"] + 0.5),
        "lim_point": "%.1f" % (1.5 * res["predictions"]["top_point_deflection_mm"] + 0.5),
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"] if not c["id"].startswith("TIP")),
        "calc_result": "all strength and stiffness checks pass" if res["passes_when_fixed"] else "A STRENGTH OR STIFFNESS CHECK FAILS",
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
            "T6": "about %s N (calc)" % ctx["tip_width_N"], "T1": "<= 3 mm", "T2": "<= 1 mm"}
    for r in rows:
        r["predicted_or_limit"] = pred.get(r["test"], "")
    return write_csv(None, rows, ["test", "date", "tester", "revision", "as_built_changes", "measured",
                                  "predicted_or_limit", "result", "notes"])


def make_manifest(pack, geo, res, bsum):
    raw = geo["raw"]
    files = []
    for rel in sorted(AUTHORED + DERIVED):
        with open(os.path.join(pack, rel), "rb") as f:
            data = f.read()
        files.append({"path": rel, "sha256": sha256(data), "bytes": len(data),
                      "role": "derived" if rel in DERIVED else "source", "licence": licence_for(rel)})
    return {
        "schema": "ac-pack-manifest/0.1",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": {k: geo["p"][k] for k in sorted(geo["p"])},
        "parameters_sha256_12": geo["param_hash"],
        "graph": {"need": "local-make-and-repair", "capabilities": ["ws-woodworking", "ws-hand-tools-fastening"],
                  "implementation": "proposed: workshop workbench at the proving ground (stage: Workshop)"},
        "selected_source": {"route": "invent", "basis": "Rev 2 directive section 7 sketch (envelope only)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "status": {
            "release": "draft",
            "build_ready": False,
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": [
                "no independent review recorded (engineering/review.md)",
                "prices unknown for: %s" % (", ".join(bsum["unknown_items"]) or "none"),
                "stability depends on wall fixing or ballast; the fixing is site-specific",
                "no physical test evidence (evidence/README.md)",
            ],
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [p for p in DERIVED if p.startswith("design/drawings/")],
            "cad": ["design/cad/workbench.scad", "design/cad/workbench.stl", "design/cad/panels.dxf"],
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
        },
        "calculations": {"strength_and_stiffness_pass": res["passes_when_fixed"],
                         "stability_unfixed_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("TIP"))},
        "cost": bsum,
        "safety_constraints": [
            "fix to a wall or floor, or ballast the shelf, before use (operating-guide.md)",
            "not a step, ladder or seat",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": ["site-specific wall or floor fixing", "D3 PVA glue (any brand meeting EN 204 D3)"],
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
        "pass" if res["passes_when_fixed"] else "FAIL", summary_line(bsum)))


if __name__ == "__main__":
    main()
