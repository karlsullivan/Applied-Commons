#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build every derived file of this pack revision from its canonical sources.

    python3 tools/build.py [PACK_DIR]

Canonical (edited by hand): design/parameters.json, materials/prices.csv,
materials/tools.csv, tools/templates/*.in and the authored documents listed
in AUTHORED. Everything in DERIVED is written by this script; never edit a
derived file by hand. The output is deterministic, which tools/check.py uses to
prove that drawings, cut list, BOM, CAD, calculations and instructions agree.
Python 3.8+ standard library only.

Coordinates (mm): x forward from the seat's rear end, y across from the
centreline, z up from the floor. Every solid is a prism: a polygon in one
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

AUTHORED = [
    "LICENSE.md", "ATTRIBUTION.md", "CHANGELOG.md",
    "design/parameters.json",
    "materials/prices.csv", "materials/tools.csv", "materials/procurement.md",
    "engineering/calculations/calc.py", "engineering/risk-assessment.md", "engineering/review.md",
    "operation/maintenance.md", "economics/productive-economics.md",
    "evidence/README.md", "sources/sources.md", "sources/selection.md",
    "research/G-01-adopt-screen.md",
    "tools/build.py", "tools/check.py", "tools/test_pack.py",
    "tools/templates/README.md.in", "tools/templates/design-basis.md.in",
    "tools/templates/instructions.md.in", "tools/templates/acceptance-tests.md.in",
    "tools/templates/operating-guide.md.in",
]
DRAWINGS = [
    "design/drawings/HS-001-general-arrangement.svg",
    "design/drawings/HS-002-parts.svg",
    "design/drawings/HS-003-joints-and-clamp.svg",
    "design/drawings/HS-004-cutting-plan.svg",
    "design/drawings/nameplate.svg",
]
N_STEPS = 12
DERIVED = [
    "README.md", "design-basis.md", "pack.html", "okh.yml",
] + DRAWINGS + [
    "design/cad/shaving-horse.scad", "design/cad/shaving-horse.stl",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "construction/instructions.md",
] + ["construction/figures/step-%d.svg" % (i + 1) for i in range(N_STEPS)] + [
    "engineering/calculations/results.json", "engineering/calculations/results.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md",
]
# manifest.json is derived too and is written last, over all other files.

#: Revision D is a draft: there is no release decision. Revision C is the released revision.
RELEASE = None
PDF = "pack.pdf"
PDF_BLOCKER = "no printable PDF yet: it is printed from pack.html at release"
DRAFT_BLOCKERS = ["no independent review of revision D recorded (engineering/review.md)", "no physical test evidence (evidence/README.md)"]
LIMITATIONS = ["no physical test evidence yet: run the acceptance tests on the first build and record them (commissioning/test-record.csv, evidence/)",
               "every check at 0.85 or more is listed with what it depends on, the value at which it reaches 1.0 and what confirms it (engineering/calculations/results.md, Narrow margins)",
               "SETOUT-ARM-EDGE and SETOUT-JOINT-BOLT sit at EN 1995-1-1's smallest spacings with less than 0.5 mm to spare: the arms' holes are drilled within 0.3 mm of the centreline (construction/instructions.md, step 3)",
               "the clause texts of EN 1995-1-1 were not read by the reviewer of revision C",
               "the procedure of test T5 and the note on friction were added after review 3458; revision D's review is the first to cover them"]
PACK_URL = "https://karlsullivan.github.io/Applied-Commons/pack-%s.html"
DENSITY_MEAN = 420.0          # kg/m3, EN 338 C24 mean, for the weight only
SHEET_ITEM = "SHEET"
MATERIALS = {"T45x95": "timber_length"}


# --------------------------------------------------------------- helpers

def load_parameters(pack):
    """The values of design/parameters.json (engineering data v1: value, unit, source at each leaf).
    A length/width/height group and a min/max group come back as lists."""
    with open(os.path.join(pack, "design", "parameters.json"), encoding="utf-8") as f:
        doc = json.load(f)

    def plain(d):
        if "value" in d:
            return d["value"]
        for keys in (("length", "width", "height"), ("min", "max")):
            if tuple(d) == keys:
                return [plain(d[k]) for k in keys]
        return {k: plain(v) for k, v in d.items()}
    raw = plain(doc)
    raw.update(raw.pop("document"))
    return raw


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


def area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def prism(axis, a0, a1, poly):
    return {"axis": axis, "a0": a0, "a1": a1, "poly": [tuple(p) for p in poly]}


def box(x0, x1, y0, y1, z0, z1, axis="x"):
    if axis == "x":
        return prism("x", x0, x1, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)])
    return prism("y", y0, y1, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])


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


def volume(pr):
    return area(pr["poly"]) * (pr["a1"] - pr["a0"])


# ----------------------------------------------------------------- geometry

def rot(cx, cz, u, v, ang):
    """Point at u along and v across an axis leaning ang from the vertical towards the user."""
    s, c = math.sin(ang), math.cos(ang)
    return (cx - u * s + v * c, cz + u * c + v * s)


def state(g, radius, t):
    """The clamp closed on work t thick with the crossbar at this radius: the triangle pivot, table, crossbar."""
    b = g["t"]
    cb = (g["h"] + t + b / 2) / radius
    if cb >= math.cos(math.radians(20)):
        raise SystemExit("work %s mm is too thick for the crossbar at %s mm" % (fmt(t), fmt(radius)))
    beta = math.acos(cb)
    phi = beta - g["alpha"]
    px, pz = g["P"]
    bar = rot(px, pz, radius, 0, phi)
    foot = rot(px, pz, -g["foot_r"], -(g["d"] / 2 - g["strip"] / 2), phi)
    return {"t": t, "R": radius, "beta": beta, "phi": phi, "bar": bar, "foot": foot,
            "s": radius * math.sin(beta), "foot_lever": pz - foot[1], "toe": rot(px, pz, -g["arm_down"], 0, phi)}


def geometry(raw):
    c, lay, st, fx = dict(raw["controlled"]), raw["layout"], raw["stock"], raw["fixing"]
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    t, d = st["thickness"], st["depth"]
    if (t, d) != (45, 95):
        raise SystemExit("this revision is engineered for 45 x 95 mm timber only")
    a = math.radians(c["table_slope"])
    seat, L = c["seat_height"], c["beam_length"]
    z1 = seat - t                                           # beam top
    z0 = z1 - d                                             # beam underside, top of the crosspieces
    px, pz = lay["pivot_x"], seat + lay["pivot_above_seat"]
    h = lay["pivot_to_table_top"]
    up, un = (-math.cos(a), math.sin(a)), (math.sin(a), math.cos(a))    # along the table to the user; its normal

    def tb(s, n):                                           # table coordinates: s along from the pivot's foot, n normal
        return (px + s * up[0] + n * un[0], pz + s * up[1] + n * un[1])

    def under(x):                                           # table underside at x
        return pz + (h - t - (x - px) * math.sin(a)) / math.cos(a)
    arm_down, arm_up = pz - lay["arm_floor_clear"], c["bar_radius_upper"] + lay["arm_end_above_top_hole"]
    g = {"raw": raw, "p": c, "t": t, "d": d, "alpha": a, "P": (px, pz), "h": h, "strip": lay["strip_width"], "arm_down": arm_down,
         "arm_up": arm_up, "foot_r": arm_down - lay["foot_bar_from_end"], "z0": z0, "z1": z1, "under": under, "tb": tb}
    states = [state(g, c["bar_radius_lower"], c["work_min"]), state(g, c["bar_radius_lower"], c["work_change"]),
              state(g, c["bar_radius_upper"], c["work_change"]), state(g, c["bar_radius_upper"], c["work_max"])]
    drawn = state(g, c["bar_radius_lower"], 30)
    phi = drawn["phi"]
    parts = []

    def part(pid, name, length, width, thick, solids, notes="", stock_length=None, per_stock=1):
        parts.append({"id": pid, "name": name, "material": "T45x95", "length": length, "width": width, "thickness": thick,
                      "qty": len(solids) * raw["quantity"], "solids": solids, "notes": notes, "per_stock": per_stock,
                      "stock_length": stock_length or 5 * math.ceil(length / 5.0)})
    part("P01", "Beam half", L, d, t, [box(0, L, -t, 0, z0, z1), box(0, L, 0, t, z0, z1)], "two, screwed face to face")
    # trestles: crosspiece under the beam, legs lapped on its outer face
    ls, yb = math.radians(lay["leg_splay"]), lay["leg_bolt_y"]
    xr, xf = lay["rear_crosspiece_x"], L - lay["front_crosspiece_from_end"]
    cl = lay["crosspiece_length"]
    part("P02", "Crosspiece", cl, d, t, [box(x, x + t, -cl / 2, cl / 2, z0 - d, z0) for x in (xr, xf)], "on edge under the beam")
    zb = z0 - d / 2
    hw = d / 2 / math.cos(ls)

    def leg(x, sg):
        y = lambda z: yb + (zb - z) * math.tan(ls)  # noqa: E731
        pts = [(sg * (y(z) + k * hw), z) for z, k in ((0, -1), (0, 1), (z0, 1), (z0, -1))]
        return prism("x", x, x + t, pts if sg > 0 else list(reversed(pts)))
    legs = [leg(x, sg) for x in (xr - t, xf + t) for sg in (-1, 1)]
    leg_len = z0 / math.cos(ls) + d * math.tan(ls)
    part("P03", "Leg", 5 * math.ceil(leg_len / 5.0), d, t, legs, "both ends cut %s degrees, parallel" % fmt(lay["leg_splay"]))
    zp = (z0 + z1) / 2 - lay["post_below_bolt"]

    def post(xc):
        x0, x1 = xc - d / 2, xc + d / 2
        return [prism("y", y0, y0 + t, [(x0, zp), (x1, zp), (x1, under(x1)), (x0, under(x0))]) for y0 in (-2 * t, t)]
    xn = lay["near_post_x"]
    top_note = "top cut %s degrees; the long edge faces the seat" % fmt(c["table_slope"])
    part("P04", "Main post", mm(under(px - d / 2) - zp), d, t, post(px), top_note)
    part("P05", "Near post", mm(under(xn - d / 2) - zp), d, t, post(xn), top_note)
    s0, bl, sw = lay["bearer_near_s"], lay["bearer_length"], lay["strip_width"]

    def slab(y0, y1, sa, sb, n0, n1):
        return prism("y", y0, y1, [tb(sa, n0), tb(sb, n0), tb(sb, n1), tb(sa, n1)])
    part("P06", "Table bearer", bl, sw, t, [slab(y, y + t, s0, s0 - bl, h - t - sw, h - t) for y in (-t, 0)],
         "one 45 x 95 ripped down the middle gives two", bl, 2)
    sn = (px + h * math.sin(a) - lay["table_near_x"]) / math.cos(a)
    pw = lay["plank_width"]
    part("P07", "Table plank", c["table_length"], pw, t, [slab(y, y + pw, sn, sn - c["table_length"], h - t, h) for y in (-pw, 0)], "45 x 95 ripped to %s wide" % fmt(pw))
    yi = 2 * t + lay["arm_washer"]

    def bar_poly(cu, cv, u, v, ang):
        return [rot(cu, cv, *q, ang) for q in ((-u / 2, -v / 2), (-u / 2, v / 2), (u / 2, v / 2), (u / 2, -v / 2))]
    fe, nd = -g["foot_r"], sw - d / 2                        # the notch for the foot bar: its centre and its floor
    arm_poly = [rot(px, pz, u, v, phi) for u, v in ((-arm_down, -d / 2), (-arm_down, d / 2), (arm_up, d / 2), (arm_up, -d / 2),
                                                    (fe + t / 2, -d / 2), (fe + t / 2, nd), (fe - t / 2, nd), (fe - t / 2, -d / 2))]
    part("P08", "Arm", arm_down + arm_up, d, t, [prism("y", y, y + t, arm_poly) for y in (-yi - t, yi)], "three %s mm holes and a notch for the foot bar (HS-002)" % fmt(fx["hole12"]))
    fb = lay["foot_bar_length"]
    part("P09", "Foot bar", fb, sw, t, [prism("y", -fb / 2, fb / 2, bar_poly(*drawn["foot"], t, sw, phi))], "ripped from 45 x 95; round the edges", fb, 2)
    sb, ns = lay["seat_board_length"], lay["seat_boards"]
    part("P10", "Seat board", sb, d, t, [box(i * d, (i + 1) * d, -sb / 2, sb / 2, z1, seat, "y") for i in range(ns)], "across the beam; round the edges")
    cb = 2 * yi - 2 * lay["arm_washer"]
    part("P11", "Crossbar", cb, t, t, [prism("y", -cb / 2, cb / 2, bar_poly(*drawn["bar"], t, t, -a))],
         "from a ripped strip, planed to 45 x 45; %s mm hole end to end; edges rounded" % fmt(fx["hole12"]), cb, 2)
    ck = lay["cleat_length"]
    cleats = [box(x, x + d, -ck / 2, ck / 2, z0 - t, z0, "y") for x in (xr + t, xf - d)] + \
             [box(x, x + w, -ck / 2, ck / 2, z0 - t, z0, "y") for x, w in ((0, xr), (xf + t, L - xf - t))]
    part("P12", "Inner cleat", ck, d, t, cleats[:2], "flat under the beam, against the crosspiece")
    part("P13", "Outer cleat", ck, xr, t, cleats[2:3], "ripped to %s wide; flat under the beam's rear end" % fmt(xr))
    part("P14", "Front outer cleat", ck, L - xf - t, t, cleats[3:], "ripped to %s wide; flat under the beam's front end" % fmt(L - xf - t))
    rods = [{"id": "ROD12", "solids": [box(q[0] - 6, q[0] + 6, -fx["rod12_cut"] / 2, fx["rod12_cut"] / 2, q[1] - 6, q[1] + 6, "y") for q in ((px, pz), drawn["bar"])]}]
    def hang(radius):
        """Angle the free clamp hangs at, from its parts' centres (u up the arm from the pivot, v forward)."""
        k = DENSITY_MEAN * 1e-9
        m = [(2 * k * t * d * (arm_up + arm_down), (arm_up - arm_down) / 2, 0), (-2 * k * t * t * sw, fe, -(d - sw) / 2),
             (k * t * sw * fb, fe, -(d - sw) / 2), (k * t * t * cb, radius, 0), (0.29 + 0.10, radius, 0)]       # rod; nuts and washers
        mu, mv = sum(q[0] * q[1] for q in m), sum(q[0] * q[2] for q in m)
        return math.atan(mv / mu) if mu < 0 else math.pi / 2
    joints = [("post to beam", 2 * 4), ("leg to crosspiece", 2 * 4), ("post to bearer", 8), ("bearer to table", 6), ("beam halves", 8),
              ("seat board to beam", 2 * ns), ("cleat to beam", 8), ("crosspiece to inner cleat", 4), ("foot bar to arm", 2)]
    count = sum(k for _, k in joints)
    cut12 = 2 * (fx["rod12_cut"] + st["kerf"])
    cut10 = fx["rod10_near"] + fx["rod10_main"] + 2 * st["kerf"] + 4 * (fx["rod10_leg"] + st["kerf"])
    for v in (cut12, cut10):
        if v > st["rod_length"]:
            raise SystemExit("the rods do not come out of one length")
    mass = sum(volume(sl) for q in parts for sl in q["solids"]) * 1e-9 * DENSITY_MEAN + 2.5
    pts = [pp for q in parts for sl in q["solids"] for cap in corners(sl) for pp in cap]
    ext = [(min(v[i] for v in pts), max(v[i] for v in pts)) for i in range(3)]
    g.update({"parts": parts, "bought": rods, "load": [], "states": states, "drawn": drawn, "joints": joints, "screws": count, "mass_kg": mass,
              "ext": ext, "overall": [ext[i][1] - ext[i][0] for i in range(3)], "zb": zb, "zp": zp, "xr": xr, "xf": xf, "xn": xn, "yi": yi,
              "leg_out": yb + zb * math.tan(ls) + hw, "leg_len": leg_len, "sn": sn, "hang": [hang(r) for r in (c["bar_radius_lower"], c["bar_radius_upper"])]})
    g["open_gap"] = [r * math.cos(a + w) - t / 2 - h for r, w in zip((c["bar_radius_lower"], c["bar_radius_upper"]), g["hang"])]
    return g


# ------------------------------------------------------- cut list, stock, BOM

def stock_pieces(pt):
    return int(math.ceil(pt["qty"] / float(pt["per_stock"])))


def stock_plan(geo):
    s = geo["raw"]["stock"]
    rows, plans = [], {}
    for mat, key in MATERIALS.items():
        usable = s[key] - 2 * s["end_trim"]
        pieces = []
        for pt in geo["parts"]:
            if pt["material"] == mat:
                pieces += [(pt["stock_length"], pt["id"])] * stock_pieces(pt)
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
                    raise SystemExit("a %s mm piece does not fit the %s mm stock length" % (ln, s[key]))
                boards.append({"pieces": [(ln, pid)], "used": ln + s["kerf"]})
        for i, b in enumerate(boards, 1):
            rows.append({"stock": mat, "board": i, "stock_length_mm": s[key],
                         "cuts": " + ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"]),
                         "used_mm": fmt(b["used"]), "end_trim_mm": fmt(2 * s["end_trim"]), "offcut_mm": fmt(usable - b["used"])})
        plans[mat] = boards
    return rows, plans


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
    m = re.match(r"box of (\d+)$", unit)
    return int(m.group(1)) if m else None


def cut_list(geo):
    return [{"part": q["id"], "name": q["name"], "material": q["material"], "qty": q["qty"], "length_mm": fmt(q["length"]), "width_mm": fmt(q["width"]),
             "thickness_mm": fmt(q["thickness"]), "stock_mm": fmt(q["stock_length"]), "per_stock_piece": q["per_stock"], "notes": q["notes"]} for q in geo["parts"]]


def bom(geo, prices, plans):
    pr = {r["item"]: r for r in prices}
    q = geo["raw"]["quantity"]
    s = geo["raw"]["stock"]
    m = sum(p["stock_length"] * stock_pieces(p) for p in geo["parts"]) / 1000.0
    fx = geo["raw"]["fixing"]
    lines = [
        ("T45x95", "P01 to P14", m, "m", len(plans["T45x95"]) * s["timber_length"] / 1000.0, "%d lengths of %s mm; stock-plan.csv" % (len(plans["T45x95"]), fmt(s["timber_length"]))),
        ("S6x80", "all screwed joints", geo["screws"] * q, "pcs", None, "HS-003"),
        ("ROD12", "pivot, crossbar", 1 * q, "pcs", 1 * q, "cut two of %s mm" % fmt(fx["rod12_cut"])),
        ("NUT12", "pivot, crossbar", 8 * q, "pcs", None, "two locked together at each end"),
        ("WASHER12", "pivot, crossbar", 8 * q, "pcs", None, "outside each arm and between arm and post or crossbar"),
        ("ROD10", "post and leg joints", 1 * q, "pcs", 1 * q, "cut one of %s, one of %s and four of %s mm" % (fmt(fx["rod10_near"]), fmt(fx["rod10_main"]), fmt(fx["rod10_leg"]))),
        ("NUT10", "post and leg joints", 12 * q, "pcs", None, "one at each end of a rod"),
        ("WASHER10", "post and leg joints", 12 * q, "pcs", None, "one under each nut")]
    rows, known, unknown = [], 0.0, []
    for i, (item, parts, qty, unit, pq, note) in enumerate(lines, 1):
        p = pr[item]
        if pq is None:
            pq = int(math.ceil(qty / pack_size(p["purchase_unit"])))
        price = p["unit_price_eur"].strip()
        total = round(float(price) * pq, 2) if price else None
        if price:
            known += total
        else:
            unknown.append(item)
        rows.append({"line": i, "item": item, "parts": parts, "description": p["description"], "qty_required": "%.2f" % qty if isinstance(qty, float) else qty,
                     "unit_required": unit, "purchase_qty": "%.2f" % pq if isinstance(pq, float) else pq, "purchase_unit": p["purchase_unit"],
                     "unit_price_eur": money(float(price)) if price else "", "line_total_eur": money(total) if price else "", "vat": p["vat"], "price_date": p["price_date"],
                     "supplier": p["supplier"], "make_buy_reuse": "buy", "notes": "; ".join(x for x in (note, p["note"]) if x)})
    return rows, {"known_total_eur": round(known, 2), "unknown_items": unknown, "complete": not unknown, "currency": "EUR",
                  "region": "Estonia and Finland, retail", "price_date": max(r["price_date"] for r in prices if r["price_date"])}


# ------------------------------------------------------------------ drawing tools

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
                 ".timber{fill:#fbf6ec;stroke:#111;stroke-width:0.3}.treated{fill:#dde9c8;stroke:#111;stroke-width:0.3}"
                 ".sheet{fill:#d5dae2;stroke:#111;stroke-width:0.3}.block{fill:#cfcfcf;stroke:#111;stroke-width:0.3}"
                 ".load{fill:#efe0bd;stroke:#7a6a4a;stroke-width:0.15}.new{fill:#f4b183;stroke:#111;stroke-width:0.35}"
                 ".thin{stroke:#555;stroke-width:0.18}.dim{stroke:#1f4e79;stroke-width:0.18}"
                 ".hole{fill:none;stroke:#c00000;stroke-width:0.25}.frame{fill:none;stroke:#111;stroke-width:0.5}"
                 ".strap{stroke:#c55a11;stroke-width:0.6;fill:none}.ground{stroke:#555;stroke-width:0.35}"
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
    svg.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (raw["id"], raw["revision"], raw["title"].lower()), 2.6, "start")
    svg.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale_txt, sheet_of), 2.6, "start")
    svg.text(x0 + 3, y0 + 37, "Parameters %s. Licence CERN-OHL-S-2.0. Applied Commons." % geo["param_hash"], 2.6, "start")
    svg.text(20, 20, "DRAFT: not released for construction. No independent review or physical test yet.", 4, "start", "warn")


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


def all_solids(geo):
    """(key, group id, material class, solid) for every part, bought item and load course."""
    out = []
    for pt in geo["parts"]:
        cls = "treated" if pt["material"] == "TT95" else "timber"
        for i, sl in enumerate(pt["solids"]):
            out.append(("%s:%d" % (pt["id"], i), pt["id"], cls, sl))
    for b in geo["bought"]:
        cls = "sheet" if b["id"] == SHEET_ITEM else "block"
        for i, sl in enumerate(b["solids"]):
            out.append(("%s:%d" % (b["id"], i), b["id"], cls, sl))
    for i, sl in enumerate(geo["load"]):
        out.append(("LOAD:%d" % i, "LOAD", "load", sl))
    return out


def draw_view(svg, geo, view, ox, oy, sc, select=None):
    items = []
    for key, gid, cls, sl in all_solids(geo):
        if select and not select(key, gid, sl):
            continue
        out, depth = project(sl, view)
        items.append((-depth, key, out, cls))
    items.sort(key=lambda i: (i[0], i[1]))
    for _, _, out, cls in items:
        svg.poly([(ox + u * sc, oy - v * sc) for u, v in out], cls)


def iso_pt(x, y, z):
    return ((x - y) / math.sqrt(2), -(x + y + 2 * z) / math.sqrt(6))


def _shade(hexcol, f):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def _faces(pr):
    """Outward faces of a prism as (corners, unit normal); the polygon may be concave."""
    poly = pr["poly"]
    n = len(poly)
    if sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) < 0:
        poly = list(reversed(poly))
    x = pr["axis"] == "x"

    def at(a, q):
        return (a, q[0], q[1]) if x else (q[0], a, q[1])
    a0, a1 = pr["a0"], pr["a1"]
    lo, hi = [at(a0, q) for q in poly], [at(a1, q) for q in poly]
    # counter-clockwise in (y, z) faces +x; counter-clockwise in (x, z) faces -y
    out = [(hi, (1.0, 0.0, 0.0)), (lo[::-1], (-1.0, 0.0, 0.0))] if x else [(lo, (0.0, -1.0, 0.0)), (hi[::-1], (0.0, 1.0, 0.0))]
    for i in range(n):
        j = (i + 1) % n
        du, dv = poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]
        ln = math.hypot(du, dv)
        nrm = (0.0, dv / ln, -du / ln) if x else (dv / ln, 0.0, -du / ln)
        quad = [lo[i], lo[j], hi[j], hi[i]]
        out.append((quad if x else quad[::-1], nrm))
    return out


VIEWER = (-1 / math.sqrt(3), -1 / math.sqrt(3), 1 / math.sqrt(3))
LIGHT = (-0.3, -0.55, 0.78)
COLOURS = {"timber": "#f7eedb", "treated": "#d3e3b8", "sheet": "#c9d0da", "block": "#c4c4c4", "load": "#ead6a8"}


def _iso_rect(b):
    pts = [iso_pt(x, y, z) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def _order(a, b):
    """1 if solid b is in front of a, -1 if behind, 0 if no face of either separates them."""
    for p, q, sg in ((a, b, 1), (b, a, -1)):
        pts = [v for cap in corners(q) for v in cap]
        for f, n in _faces(p):
            off = sum(n[k] * f[0][k] for k in range(3))
            if min(sum(n[k] * v[k] for k in range(3)) for v in pts) >= off - 0.01:
                view = sum(n[k] * VIEWER[k] for k in range(3))
                if abs(view) > 1e-9:
                    return sg if view > 0 else -sg
    return 0


def _overlap(a, b):
    """True if the drawn outlines of two convex solids overlap (separating axes among their drawn edges)."""
    pa, pb = ([iso_pt(*v) for cap in corners(s) for v in cap] for s in (a, b))
    for s in (a, b):
        for f, _ in _faces(s):
            pts = [iso_pt(*v) for v in f]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                ln = math.hypot(x1 - x0, y1 - y0)
                if ln < 1e-6:
                    continue
                nx, ny = (y1 - y0) / ln, (x0 - x1) / ln
                qa, qb = [x * nx + y * ny for x, y in pa], [x * nx + y * ny for x, y in pb]
                if max(qa) <= min(qb) + 0.01 or max(qb) <= min(qa) + 0.01:
                    return False
    return True


def iso_solids(geo, only=None, new=()):
    """Convex pieces for the isometric: the arms without their notch, the rods and the foot bar in lengths."""
    yo = geo["yi"] + geo["t"]
    out = []
    for key, gid, cls, sl in all_solids(geo):
        if gid.startswith("ROD"):
            if only is not None:
                continue
        elif only is not None and gid not in only:
            continue
        col = "#f4b183" if gid in new else COLOURS[cls]
        if gid == "P08":
            sl = dict(sl, poly=sl["poly"][:4])
        ys = {"P09": (-yo, -geo["yi"], geo["yi"], yo), "ROD12": (-yo, -geo["t"], geo["t"], yo)}.get(gid, ())
        ends = [sl["a0"]] + list(ys) + [sl["a1"]]
        for k, (lo, hi) in enumerate(zip(ends, ends[1:])):
            if gid == "ROD12" and k in (1, 3):
                continue                                        # hidden inside the arm and the post
            rank = 1 if gid == "P09" else -1 if gid == "ROD12" else 0
            out.append((dict(sl, a0=lo, a1=hi), col, rank))
    return out


def draw_iso(svg, geo, ox, oy, sc, only=None, new=()):
    sols = iso_solids(geo, only, new)
    n = len(sols)
    rects = [_iso_rect(bbox(q[0])) for q in sols]
    front = {i: set() for i in range(n)}
    waits = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            a, b = rects[i], rects[j]
            if a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1] or not _overlap(sols[i][0], sols[j][0]):
                continue
            o = _order(sols[i][0], sols[j][0]) or (sols[j][2] > sols[i][2]) - (sols[j][2] < sols[i][2])
            if o:
                p, q = (i, j) if o > 0 else (j, i)
                front[p].add(q)
                waits[q] += 1

    def depth(i):
        b = bbox(sols[i][0])
        return ((b[0] + b[3]) + (b[1] + b[4]) - (b[2] + b[5]), -i)
    left = set(range(n))
    while left:
        i = max([k for k in left if waits[k] == 0] or left, key=depth)
        left.remove(i)
        for j in front[i]:
            waits[j] -= 1
        s, col, _ = sols[i]
        for f, nrm in _faces(s):
            if sum(nrm[k] * VIEWER[k] for k in range(3)) <= 1e-9:
                continue
            light = max(0.0, sum(nrm[k] * LIGHT[k] for k in range(3)))
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in (iso_pt(*q) for q in f)], "part", _shade(col, 0.72 + 0.28 * light))


def iso_fit(geo, bx, by, w, h):
    rs = [_iso_rect(bbox(sl)) for _, _, _, sl in all_solids(geo)]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split(" "):
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = "   " + w
        else:
            cur = (cur + " " + w) if cur else w
    return lines + [cur]


def cad_solids(geo):
    out = [(pt["id"], sl) for pt in geo["parts"] for sl in pt["solids"]]
    out += [(b["id"], sl) for b in geo["bought"] for sl in b["solids"]]
    return out


def _triangles(f, nrm):
    """Ear clipping, so that a notched face triangulates."""
    f, out = list(f), []

    def cross(a, b, c):
        u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        return sum(w[k] * nrm[k] for k in range(3))
    while len(f) > 3:
        for i in range(len(f)):
            a, b, c = f[i - 1], f[i], f[(i + 1) % len(f)]
            if cross(a, b, c) > 1e-9 and not any(cross(a, b, p) >= -1e-9 and cross(b, c, p) >= -1e-9 and cross(c, a, p) >= -1e-9 for p in f if p not in (a, b, c)):
                out.append((a, b, c))
                del f[i]
                break
        else:
            raise SystemExit("a face does not triangulate")
    return out + [tuple(f)]


def stl(geo):
    out = ["solid ac_bp_hs"]
    for _, sl in cad_solids(geo):
        for f, n in _faces(sl):
            for tri in _triangles(f, n):
                out.append("facet normal %.4f %.4f %.4f" % tuple(v + 0.0 for v in n))
                out.append("outer loop")
                out += ["vertex %.1f %.1f %.1f" % tuple(v + 0.0 for v in q) for q in tri]
                out += ["endloop", "endfacet"]
    out.append("endsolid ac_bp_hs")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------- document tools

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


def summary_line(s):
    if s["complete"]:
        return "Total %s EUR (%s, prices checked %s)." % (money(s["known_total_eur"]), s["region"], s["price_date"])
    return ("Total unknown: %s EUR for the priced lines, plus %d line(s) without a price (%s). %s, prices checked %s." % (
        money(s["known_total_eur"]), len(s["unknown_items"]), ", ".join(s["unknown_items"]), s["region"], s["price_date"]))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_calc(pack):
    spec = importlib.util.spec_from_file_location("ac_hs_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def licence_for(rel):
    if rel.endswith(".py"):
        return "GPL-3.0-or-later"
    if rel.startswith(("design/", "materials/")) or rel.endswith((".scad", ".stl", ".dxf")):
        return "CERN-OHL-S-2.0"
    return "CC-BY-SA-4.0"


# ------------------------------------------------------------------ drawings

def lab(svg, x, y, s, size=2.6):
    svg.text(x, y, s, size, "middle", "t b")


def drawing_ga(geo, meta):
    p, (px, pz) = geo["p"], geo["P"]
    svg = Svg(420, 297, "HS-001 General arrangement")
    sheet_frame(svg, geo, "HS-001", "General arrangement", "1:10 (isometric not to scale)", "1 of 4")
    sc, ox, oy = 0.1, 40, 130
    svg.text(30, 32, "SIDE VIEW (seat at the left; clamp closed on %s mm work)" % fmt(geo["drawn"]["t"]), 3, "start", "t b")
    draw_view(svg, geo, "side", ox, oy, sc)
    s = geo["drawn"]
    tb, h = geo["tb"], geo["h"]
    svg.poly([(ox + x * sc, oy - z * sc) for x, z in (tb(s["s"] + 170, h), tb(s["s"] - 220, h), tb(s["s"] - 220, h + s["t"]), tb(s["s"] + 170, h + s["t"]))], "load")
    svg.circle(ox + px * sc, oy - pz * sc, 0.7)
    X0, X1 = geo["ext"][0]
    svg.line(ox + X0 * sc - 4, oy, ox + X1 * sc + 6, oy, "ground")
    svg.dim_h(ox + X0 * sc, ox + X1 * sc, oy, 15, mm(geo["overall"][0]), "overall_length")
    svg.dim_h(ox, ox + px * sc, oy, 9, px, "pivot_x")
    svg.dim_v(oy - p["seat_height"] * sc, oy, ox, -5, p["seat_height"], "seat_height")
    svg.dim_v(oy - pz * sc, oy, ox + X1 * sc, 5, pz, "pivot_height")
    svg.dim_v(oy - geo["ext"][2][1] * sc, oy, ox + X1 * sc, 12, mm(geo["overall"][2]), "overall_height")
    ex = 245
    svg.text(205, 32, "END VIEW (from the front)", 3, "start", "t b")
    draw_view(svg, geo, "end", ex, oy, sc)
    svg.line(ex - 32, oy, ex + 32, oy, "ground")
    svg.dim_h(ex - geo["overall"][1] / 2 * sc, ex + geo["overall"][1] / 2 * sc, oy, 9, mm(geo["overall"][1]), "overall_width")
    py = 185
    svg.text(30, 154, "PLAN", 3, "start", "t b")
    draw_view(svg, geo, "plan", ox, py, sc)
    svg.text(285, 32, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, 283, 40, 122, 105)
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    svg.text(200, 160, "HOW IT HOLDS", 3, "start", "t b")
    for i, ln in enumerate((
            "Feet push the foot bar (P09) away; the arms (P08) turn on the pivot and bring the crossbar (P11)",
            "back and down on the work. Pulling the drawknife drags the crossbar the same way, so the grip",
            "tightens with the pull. Feet off: the lower arms are the heavier; the clamp swings open.",
            "Work %s to %s mm: crossbar in the lower holes. %s to %s mm: upper holes." % tuple(fmt(p[k]) for k in ("work_min", "work_change", "work_change", "work_max")),
            "Horse about %s kg. Rated user %s kg. Parts HS-002, joints and clamp HS-003, cutting HS-004." % (fmt(round(geo["mass_kg"])), fmt(geo["raw"]["duty"]["user_mass"])))):
        svg.text(200, 167 + 5 * i, ln, 2.6, "start")
    return svg.render(dict(meta, sheet="HS-001"))


def drawing_parts(geo, meta):
    raw, p, lay, fx = geo["raw"], geo["p"], geo["raw"]["layout"], geo["raw"]["fixing"]
    svg = Svg(420, 297, "HS-002 Parts")
    sheet_frame(svg, geo, "HS-002", "Parts", "1:10", "2 of 4")
    sc = 0.1
    pt = {q["id"]: q for q in geo["parts"]}
    d, (px, pz) = geo["d"], geo["P"]
    ta, ls = math.tan(geo["alpha"]), math.tan(math.radians(lay["leg_splay"]))
    zb = lay["post_below_bolt"]
    pv = pz - geo["zp"]

    def one(pid, x, y, extra, holes=(), cut=(0, 0), chain=(), notch=None):
        """Outline with its length along the sheet; cut = (left, right) set-back of the lower edge."""
        q = pt[pid]
        ln, w = q["length"], q["width"]
        svg.text(x, y - 7, "%s %s: qty %d, %s x %s x %s" % (pid, q["name"], q["qty"], fmt(ln), fmt(w), fmt(q["thickness"])), 2.8, "start", "t b")
        real = q["length"] if pid != "P03" else geo["leg_len"]
        a0, a1 = (0, cut[0]) if cut[0] >= 0 else (-cut[0], 0)
        svg.poly([(x + a0 * sc, y), (x + real * sc, y), (x + (real - cut[1]) * sc, y + w * sc), (x + a1 * sc, y + w * sc)], "timber")
        if notch:
            u0, u1, dep = notch
            svg.rect(x + u0 * sc, y, (u1 - u0) * sc, dep * sc, "hid")
            svg.line(x + u0 * sc, y, x + u0 * sc, y + dep * sc, "ground")
            svg.line(x + u0 * sc, y + dep * sc, x + u1 * sc, y + dep * sc, "ground")
            svg.line(x + u1 * sc, y + dep * sc, x + u1 * sc, y, "ground")
        for u, v, dia in holes:
            svg.circle(x + u * sc, y + v * sc, max(0.6, dia * sc / 2))
        svg.dim_h(x, x + real * sc, y, -2, fmt(ln) if pid != "P03" else fmt(ln), pid + ".length")
        svg.dim_v(y, y + w * sc, x + real * sc, 4, w, pid + ".width")
        for k, (u0, u1, name) in enumerate(chain):
            svg.dim_h(x + u0 * sc, x + u1 * sc, y + w * sc, 5, round(u1 - u0, 1), "%s.%s" % (pid, name))
        if extra:
            svg.text(x, y + w * sc + (11 if chain else 5), extra, 2.4, "start")
    h10, h12 = fx["hole10"], fx["hole12"]
    xn = geo["xn"]
    one("P01", 30, 42, "%s mm holes on the centreline, through both halves together; rear end on the left" % fmt(h10), ((xn, d / 2, h10), (px, d / 2, h10)),
        chain=((0, xn, "near_post"), (xn, px, "main_post")))
    ad, nc = geo["arm_down"], lay["foot_bar_from_end"]
    r1, r2 = p["bar_radius_lower"], p["bar_radius_upper"]
    one("P08", 30, 80, "%s mm holes on the centreline; foot end on the left; notch %s to %s from it, %s deep" % (fmt(h12), fmt(nc - 22.5), fmt(nc + 22.5), fmt(lay["strip_width"])), ((ad, d / 2, h12), (ad + r1, d / 2, h12), (ad + r2, d / 2, h12)),
        chain=((0, ad, "pivot"), (ad, ad + r1, "lower_hole"), (ad + r1, ad + r2, "upper_hole")), notch=(nc - 22.5, nc + 22.5, lay["strip_width"]))
    one("P04", 30, 118, "bottom left; top cut %s degrees; holes %s and %s mm;" % (fmt(p["table_slope"]), fmt(h10), fmt(h12)),
        ((zb, d / 2, h10), (zb, d / 2, fx["recess_d"]), (pv, d / 2, h12)), (0, d * ta), ((0, zb, "bolt"), (zb, pv, "pivot")))
    svg.text(30, 142, "outer face: recess %s wide, %s deep round the %s hole" % (fmt(fx["recess_d"]), fmt(fx["recess_depth"]), fmt(h10)), 2.4, "start")
    one("P05", 108, 118, "as P04, no pivot hole or recess", ((zb, d / 2, h10),), (0, d * ta), ((0, zb, "bolt"),))
    bt = (geo["z0"] - geo["zb"]) / math.cos(math.radians(lay["leg_splay"]))
    q = pt["P03"]
    x, y = 30, 156
    ll, off = geo["leg_len"], d * ls
    svg.text(x, y - 7, "P03 Leg: qty %d, %s x %s x %s" % (q["qty"], fmt(q["length"]), fmt(d), fmt(geo["t"])), 2.8, "start", "t b")
    svg.poly([(x, y), (x + (ll - off) * sc, y), (x + ll * sc, y + d * sc), (x + off * sc, y + d * sc)], "timber")
    svg.circle(x + (off / 2 + bt) * sc, y + d / 2 * sc, 0.6)
    svg.dim_h(x, x + ll * sc, y, -2, q["length"], "P03.length")
    svg.dim_v(y, y + d * sc, x + ll * sc, 4, d, "P03.width")
    svg.dim_h(x + off / 2 * sc, x + (off / 2 + bt) * sc, y + d * sc, 5, round(bt, 1), "P03.bolt")
    svg.text(x, y + d * sc + 11, "both ends cut %s degrees, parallel, to %s long point to long point; %s mm hole on the centreline," % (fmt(lay["leg_splay"]), fmt(mm(ll)), fmt(h10)), 2.4, "start")
    svg.text(x, y + d * sc + 14.5, "%s mm from the top cut (on the left)" % fmt(round(bt, 1)), 2.4, "start")
    cl, yb = lay["crosspiece_length"], lay["leg_bolt_y"]
    one("P02", 175, 42, "%s mm holes on the centreline" % fmt(h10), ((cl / 2 - yb, d / 2, h10), (cl / 2 + yb, d / 2, h10)),
        chain=((0, cl / 2 - yb, "bolt1"), (cl / 2 - yb, cl / 2 + yb, "bolt2")))
    one("P07", 175, 80, "ripped from 45 x 95")
    one("P06", 175, 118, "ripped from 45 x 95")
    one("P09", 175, 150, "ripped from 45 x 95; round the edges")
    one("P10", 260, 42, "round the outer edges")
    one("P11", 260, 80, "%s mm hole end to end through the middle; drill half way from each end" % fmt(h12))
    one("P12", 260, 118, "")
    one("P13", 260, 145, "")
    one("P14", 260, 168, "P12, P13, P14: grain along the 90")
    svg.text(30, 205, "Every pilot hole for a 6 x 80 screw: %s mm. Bolt holes are drilled square to the face." % fmt(fx["pilot"]), 2.6, "start")
    svg.text(30, 210, "Rods: M12 cut two of %s; M10 cut one of %s, one of %s and four of %s; file the ends." % (fmt(fx["rod12_cut"]), fmt(fx["rod10_near"]), fmt(fx["rod10_main"]), fmt(fx["rod10_leg"])), 2.6, "start")
    return svg.render(dict(meta, sheet="HS-002"))


def drawing_details(geo, meta):
    raw, p, lay, fx = geo["raw"], geo["p"], geo["raw"]["layout"], geo["raw"]["fixing"]
    svg = Svg(420, 297, "HS-003 Joints and clamp")
    sheet_frame(svg, geo, "HS-003", "Joints and clamp", "1:5 (B 1:2.5)", "3 of 4")
    sc = 0.2
    px, pz = geo["P"]
    ox, oy = 30 - 480 * sc, 54 + 720 * sc
    svg.text(30, 32, "A  Clamp from the side, near arm removed; crossbar at the four ends of its range", 3, "start", "t b")
    for q in geo["parts"]:
        if q["id"] in ("P05", "P04", "P06", "P07"):
            for sl in q["solids"][:1]:
                svg.poly([(ox + u * sc, oy - v * sc) for u, v in sl["poly"]], "timber")
    svg.rect(ox + 480 * sc, oy - geo["z1"] * sc, 560 * sc, geo["d"] * sc, "timber")
    svg.line(ox + 480 * sc, oy, ox + 1040 * sc, oy, "ground")
    for s in geo["states"]:
        b = rot(px, pz, 0, 0, 0)
        svg.line(ox + b[0] * sc, oy - b[1] * sc, ox + s["bar"][0] * sc, oy - s["bar"][1] * sc, "strap")
        svg.line(ox + b[0] * sc, oy - b[1] * sc, ox + s["toe"][0] * sc, oy - s["toe"][1] * sc, "strap")
        c = geo["t"] / 2
        svg.poly([(ox + rot(s["bar"][0], s["bar"][1], u, v, -geo["alpha"])[0] * sc, oy - rot(s["bar"][0], s["bar"][1], u, v, -geo["alpha"])[1] * sc)
                  for u, v in ((-c, -c), (-c, c), (c, c), (c, -c))], "hid")
        svg.poly([(ox + rot(s["foot"][0], s["foot"][1], u, v, s["phi"])[0] * sc, oy - rot(s["foot"][0], s["foot"][1], u, v, s["phi"])[1] * sc)
                  for u, v in ((-c, -c), (-c, c), (c, c), (c, -c))], "hid")
    svg.circle(ox + px * sc, oy - pz * sc, 1.3)
    svg.circle(ox + px * sc, oy - (geo["z0"] + geo["d"] / 2) * sc, 1.1)
    svg.circle(ox + geo["xn"] * sc, oy - (geo["z0"] + geo["d"] / 2) * sc, 1.1)
    dx, dz = fx["joint_dx"], fx["joint_dz"]
    for xc in (px, geo["xn"]):
        for k in (-1, 1):
            svg.circle(ox + (xc + k * dx) * sc, oy - (geo["z0"] + geo["d"] / 2 + k * dz) * sc, 0.6)
    svg.dim_v(oy - pz * sc, oy, ox + 1040 * sc, 5, pz, "pivot_height")
    svg.dim_h(ox + geo["xn"] * sc, ox + px * sc, oy, 8, px - geo["xn"], "post_spacing")
    # table of states
    x = 30
    y = oy + 20
    svg.text(x, y, "Closed on work of (mm)", 2.6, "start", "t b")
    for i, (h_, f) in enumerate((("crossbar hole", lambda s: "lower" if s["R"] == p["bar_radius_lower"] else "upper"), ("arm leans back (deg)", lambda s: "%.1f" % math.degrees(s["phi"])),
                                 ("foot bar above floor", lambda s: "%d" % s["foot"][1]), ("foot bar from the seat's rear", lambda s: "%d" % s["foot"][0]),
                                 ("grip for each 100 N of foot push (N)", lambda s: "%d" % (100 * s["ratio"])))):
        svg.text(x, y + 5 * (i + 1), h_, 2.6, "start")
        for j, s in enumerate(geo["states"]):
            svg.text(x + 68 + 16 * j, y + 5 * (i + 1), f(s), 2.6)
    for j, s in enumerate(geo["states"]):
        svg.text(x + 68 + 16 * j, y, fmt(s["t"]), 2.6, "middle", "t b")
    # B standard joint
    bx, by, s2 = 215, 50, 0.4
    svg.text(bx, 38, "B  Standard joint, seen from outside", 3, "start", "t b")
    d = geo["d"]
    svg.rect(bx, by, d * s2, d * s2, "timber")
    m = d / 2 * s2
    svg.circle(bx + m, by + m, fx["hole10"] * s2 / 2)
    for k in (-1, 1):
        svg.circle(bx + m + k * dx * s2, by + m - k * dz * s2, 1.2)
    svg.dim_h(bx + m, bx + m + dx * s2, by + d * s2, 4, dx, "joint.dx")
    svg.dim_v(by + m - dz * s2, by + m, bx + d * s2, 4, dz, "joint.dz")
    for i, ln in enumerate(("M10 rod through the middle of the lap,", "washer and nut each side;", "two 6 x 80 screws beside it, one high on the", "right, one low on the left, stop it turning.", "Posts P04 and P05 to the beam;", "legs P03 to the crosspieces P02.")):
        svg.text(bx + d * s2 + 16, by + 4 + 5 * i, ln, 2.5, "start")
    notes = [
        "C  Beam: halves P01 face to face, 4 screws 6 x 80 from each side at 190, 380, 850 and 1050 from the rear, alternately 30 and 65 above the underside; on the other side 65 and 30, so that they miss each other.",
        "D  Trestles: crosspiece P02 on edge under the beam, square to it, rear one %s from the rear end, front one %s. Legs P03 on its outer face (standard joint), splayed outwards. Cleats flat under the beam on both sides of it: P12 inside, 2 screws through the crosspiece into its edge and 2 up into the beam; P13 (rear) and P14 (front) outside, tight against it, 2 screws up." % (fmt(geo["xr"]), fmt(geo["xf"])),
        "E  Posts P04 and P05, one of each on both sides of the beam, long edge towards the seat, bottoms %s below the beam (standard joint, one M10 rod through both posts and the beam). The nuts and washers on P04 sit in recesses, flush: the arms pass over them." % fmt(round(geo["z0"] - geo["zp"], 1)),
        "F  Bearers P06 between the posts, their top edges level with the post tops, near end %s mm short of the table's near end; 2 screws from each post, countersunk. Planks P07 on posts and bearers; 3 screws up through each bearer. No metal in the table's top." % fmt(round(geo["sn"] - lay["bearer_near_s"])),
        "G  Pivot: M12 rod through arm, washer, post, post, washer, arm; washer and two nuts locked together outside each arm, not tight on it: the arms swing under their own weight.",
        "H  Crossbar P11 turns on its M12 rod between the arms, a washer at each end; washers and locked nuts outside.",
        "J  Foot bar P09 in the notches in the arms' rear edges (towards the seat), centre %s from their lower ends, 1 screw into each arm." % fmt(lay["foot_bar_from_end"]),
        "K  Seat boards P10 across the beam from its rear end, 2 screws each, countersunk 3 mm, 22 either side of the seam.",
        "Screws 6 x 80: %d (materials/bom.csv)." % geo["screws"]]
    yy = 104
    for t_ in notes:
        for ln in wrap(t_, 118):
            svg.text(215, yy, ln, 2.4, "start")
            yy += 3.5
        yy += 1.6
    if yy > 240:
        raise SystemExit("HS-003 notes run into the title block")
    svg.dims["screw_count.S6x80"] = str(geo["screws"])
    return svg.render(dict(meta, sheet="HS-003"))


def drawing_cutting(geo, meta, plans):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "HS-004 Cutting plan")
    sheet_frame(svg, geo, "HS-004", "Cutting plan", "1:12.5", "4 of 4")
    sc, y = 0.08, 50
    boards = plans["T45x95"]
    svg.text(30, 40, "%s 45 x 95, stock length %s mm: %d lengths (kerf %s, %s mm trimmed from each end)" % (geo["grade"], fmt(s["timber_length"]), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 3, "start", "t b")
    for i, b in enumerate(boards, 1):
        svg.text(40, y + 5, str(i), 3, "end")
        svg.rect(44, y, s["timber_length"] * sc, 95 * sc, "part")
        x = 44 + s["end_trim"] * sc
        for k, (ln, pid) in enumerate(b["pieces"]):
            svg.rect(x, y, ln * sc, 95 * sc, "timber")
            svg.text(x + ln * sc / 2, y + (3.4 if k % 2 or ln > 200 else 6.6), pid, 2.2)
            svg.text(x + ln * sc / 2, y + (6.6 if k % 2 or ln > 200 else 10.4), fmt(ln), 2.0) if ln > 200 else None
            x += (ln + s["kerf"]) * sc
        y += 18
    for ln in ("P06: one %s mm piece ripped down the middle gives both bearers. P09 and P11: one ripped strip of each piece is used; plane P11 to 45 x 45." % fmt(geo["raw"]["layout"]["bearer_length"]),
               "P07 planks are ripped to %s wide after cross-cutting. P13 and P14 are ripped from 90 mm pieces; hold them with a clamp, not by hand." % fmt(geo["raw"]["layout"]["plank_width"]),
               "Cut P03, P04 and P05 square to the lengths shown, then the sloping ends."):
        svg.text(30, y + 4, ln, 2.6, "start")
        y += 5
    return svg.render(dict(meta, sheet="HS-004"))


def drawing_nameplate(geo, meta):
    raw, p, d = geo["raw"], geo["p"], geo["raw"]["duty"]
    svg = Svg(150, 95, "Nameplate")
    svg.rect(2, 2, 146, 91, "frame")
    svg.text(6, 11, "%s revision %s: shaving horse" % (raw["id"], raw["revision"]), 4.2, "start", "t b")
    rows = ["Applied Commons. Hardware licence CERN-OHL-S-2.0.", "One user, at most %s kg, seated. Not a step or a lifting device." % fmt(d["user_mass"]),
            "Work %s to %s mm thick: lower holes; %s to %s mm: upper holes." % tuple(fmt(p[k]) for k in ("work_min", "work_change", "work_change", "work_max")),
            "Fingers off the table before you push the foot bar.", "Hand tools only.", "Maker: ______________________   Build date: ____________", PACK_URL % raw["id"].lower()]
    for i, r in enumerate(rows):
        svg.text(6, 21 + i * 9, r, 3.4 if i < 6 else 3.0, "start")
    svg.dims["url"] = PACK_URL % raw["id"].lower()
    return svg.render(dict(meta, sheet="nameplate"))


_S1 = {"P01", "P02", "P03", "P12", "P13", "P14"}
_S2 = _S1 | {"P04", "P05", "P06", "P07"}
#: One drawing for every step of construction/instructions.md (ac-assembly/2): its caption (the step's Drawing field),
#: the kind of figure, the parts shown and, for an isometric, the new parts (shaded).
STEPS = [
    ("The timber lengths and their cuts, from the stock plan", "cut", None, ()),
    ("The ripped parts and the angled ends of the legs and posts", "outline", ("P03", "P04", "P05", "P07", "P09", "P06", "P11", "P13", "P14"), ()),
    ("The arms' holes and notch, and the crossbar's hole", "holes", ("P08", "P11"), ()),
    ("The holes in the posts and crosspieces, and the main posts' recesses", "holes", ("P04", "P05", "P02"), ()),
    ("The beam halves screwed together face to face", "iso", {"P01"}, {"P01"}),
    ("The legs bolted to the crosspieces", "iso", {"P02", "P03"}, {"P02", "P03"}),
    ("The cleats and trestles under the beam", "iso", _S1, {"P12", "P13", "P14"}),
    ("The posts bolted to the beam", "iso", _S1 | {"P04", "P05"}, {"P04", "P05"}),
    ("The bearers and table planks", "iso", _S2, {"P06", "P07"}),
    ("The seat boards", "iso", _S2 | {"P10"}, {"P10"}),
    ("The clamp: arms, crossbar and foot bar on their rods", "iso", None, {"P08", "P09", "P11", "ROD12"}),
    ("The finished horse, with the nameplate on the beam's side", "iso", None, ()),
]
assert len(STEPS) == N_STEPS


def status_text(raw):
    return "DRAFT: %s revision %s is not released for construction. It has no independent review and no physical test yet." % (raw["id"], raw["revision"])


def part_shapes(geo):
    """Each part as HS-002 draws it: outline with u along the part from its left end and v across from its top edge,
    holes (u, v, diameter, kind), dimensions below it as (from, to, row), the foot bar's notch and the crossbar's bore."""
    p, lay, fx = geo["p"], geo["raw"]["layout"], geo["raw"]["fixing"]
    d, (px, pz) = geo["d"], geo["P"]
    ta, ls = math.tan(geo["alpha"]), math.tan(math.radians(lay["leg_splay"]))
    h10, h12, zb = fx["hole10"], fx["hole12"], lay["post_below_bolt"]
    out = {}
    for q in geo["parts"]:
        ln, w = q["length"], q["width"]
        out[q["id"]] = {"poly": [(0, 0), (ln, 0), (ln, w), (0, w)], "holes": [], "chain": [], "notch": None, "bore": None, "length": ln, "width": w}
    pv = pz - geo["zp"]
    for pid, holes, chain in (("P04", [(zb, d / 2, fx["recess_d"], "recess"), (zb, d / 2, h10, "hole"), (pv, d / 2, h12, "hole")], [(0, zb, 0), (0, pv, 1)]),
                              ("P05", [(zb, d / 2, h10, "hole")], [(0, zb, 0)])):
        ln = out[pid]["length"]
        out[pid].update(poly=[(0, 0), (ln, 0), (ln - d * ta, d), (0, d)], holes=holes, chain=chain)
    ll, off = geo["leg_len"], d * ls
    bt = (geo["z0"] - geo["zb"]) / math.cos(math.radians(lay["leg_splay"]))
    out["P03"].update(poly=[(0, 0), (ll - off, 0), (ll, d), (off, d)], holes=[(off / 2 + bt, d / 2, h10, "hole")], chain=[(off / 2, off / 2 + bt, 0)], length=ll)
    xn = geo["xn"]
    out["P01"].update(holes=[(xn, d / 2, h10, "hole"), (px, d / 2, h10, "hole")], chain=[(0, xn, 0), (0, px, 1)])
    cl, yb = lay["crosspiece_length"], lay["leg_bolt_y"]
    out["P02"].update(holes=[(cl / 2 - yb, d / 2, h10, "hole"), (cl / 2 + yb, d / 2, h10, "hole")], chain=[(0, cl / 2 - yb, 0), (0, cl / 2 + yb, 1)])
    ad, nc, r1, r2 = geo["arm_down"], lay["foot_bar_from_end"], p["bar_radius_lower"], p["bar_radius_upper"]
    out["P08"].update(holes=[(u, d / 2, h12, "hole") for u in (ad, ad + r1, ad + r2)],
                      chain=[(0, ad, 0), (ad + r2, out["P08"]["length"], 0), (0, ad + r1, 1), (0, ad + r2, 2)],
                      notch=(nc - geo["t"] / 2, nc + geo["t"] / 2, lay["strip_width"]))
    out["P11"]["bore"] = h12
    return out


def _cut_figure(geo, svg, plans):
    s = geo["raw"]["stock"]
    sc, y = 180.0 / s["timber_length"], 24.0
    svg.text(10, y, "%d lengths of 45 x 95 at %s mm; %s mm trimmed from each end first, kerf %s. Lengths to scale; not to scale across."
             % (len(plans["T45x95"]), fmt(s["timber_length"]), fmt(s["end_trim"]), fmt(s["kerf"])), 2.6, "start")
    y += 6
    for i, b in enumerate(plans["T45x95"], 1):
        svg.text(8, y + 5.5, str(i), 3, "end", "t b")
        svg.rect(10, y, s["timber_length"] * sc, 8, "part")
        x = 10 + s["end_trim"] * sc
        for ln, pid in b["pieces"]:
            w = ln * sc
            svg.rect(x, y, w, 8, "timber")
            if w >= 9:
                svg.text(x + w / 2, y + 5.3, pid, 2.3)
                svg.text(x + w / 2, y + 11.5, fmt(ln), 2.0)
            else:
                svg.text(x + w / 2 + 0.7, y + 4, pid, 1.8, rot=-90)
            x += (ln + s["kerf"]) * sc
        y += 18
    return y


def _part_figure(geo, svg, pids, holes):
    shapes, pt = part_shapes(geo), {q["id"]: q for q in geo["parts"]}
    sc = min(0.25, 175.0 / max(shapes[k]["length"] for k in pids))
    x, y, row = 10.0, 22.0, 0.0
    for pid in pids:
        s, q = shapes[pid], pt[pid]
        wd, ht = s["length"] * sc, s["width"] * sc
        if x > 10 and x + wd > 192:
            x, y, row = 10.0, y + row, 0.0
        svg.text(x, y, "%s %s, %d off" % (pid, q["name"], q["qty"]), 2.6, "start", "t b")
        top = 6 if holes and s["notch"] else 0
        oy = y + 8 + top
        svg.poly([(x + u * sc, oy + v * sc) for u, v in s["poly"]], "timber")
        svg.dim_h(x, x + wd, oy, -2 - top, mm(s["length"]) if pid == "P03" else q["length"], pid + (".long_points" if pid == "P03" else ".length"))
        svg.dim_v(oy, oy + ht, x + wd, 3, s["width"], pid + ".width")
        below = 4.5
        if holes:
            if s["notch"]:
                u0, u1, dep = s["notch"]
                svg.rect(x + u0 * sc, oy, (u1 - u0) * sc, dep * sc, "new")
                svg.dim_h(x, x + u0 * sc, oy, -2, u0, pid + ".notch_from_end")
                svg.dim_h(x + u0 * sc, x + u1 * sc, oy, -2, u1 - u0, pid + ".notch")
                svg.dim_v(oy, oy + dep * sc, x + u1 * sc, 3, dep, pid + ".notch_depth")
            if s["bore"]:
                svg.line(x, oy + ht / 2, x + wd, oy + ht / 2, "hid")
            for u, v, dia, kind in s["holes"]:
                svg.circle(x + u * sc, oy + v * sc, max(0.6, dia * sc / 2), "hole" if kind == "hole" else "hid")
            for k, (u0, u1, rw) in enumerate(s["chain"]):
                svg.dim_h(x + u0 * sc, x + u1 * sc, oy + ht, 5 + 5 * rw, round(u1 - u0, 1), "%s.run%d" % (pid, k))
            below = 5.5 + 5 * (max([c[2] for c in s["chain"]] + [-1]) + 1)
        note = q["notes"]
        if holes and s["holes"]:
            base = s["chain"][0][0]
            kinds = ["%s mm at %s" % (fmt(dia), fmt(round(u - base, 1))) for u, v, dia, kd in s["holes"] if kd == "hole"]
            kinds += ["recess %s across and %s deep round the first (dashed)" % (fmt(dia), fmt(geo["raw"]["fixing"]["recess_depth"])) for u, v, dia, kd in s["holes"] if kd == "recess"]
            note = "holes on the centreline, %s from the %s: %s" % ("measured along it" if base else "measured", "top cut" if base else {"P04": "bottom (left) end", "P05": "bottom (left) end", "P08": "foot (left) end"}.get(pid, "left end"), "; ".join(kinds))
        lines = wrap(note, int(max(wd, 60) / 1.15))
        for j, ln in enumerate(lines):
            svg.text(x, oy + ht + below + 3 * j, ln, 2.2, "start")
        row = max(row, 8 + top + ht + below + 3 * len(lines) + 6)
        x += max(wd, 60) + 18
    return y + row


def step_figure(geo, meta, i, plans):
    caption, kind, only, new = STEPS[i]
    raw = geo["raw"]
    svg = Svg(200, 130, "Step %d: %s" % (i + 1, caption))
    svg.text(5, 9, "Step %d: %s" % (i + 1, caption), 3.5, "start", "t b")
    if kind == "cut":
        end = _cut_figure(geo, svg, plans)
        foot = "Part numbers as in the cut list; HS-004 is the same plan at 1:12.5."
    elif kind in ("outline", "holes"):
        end = _part_figure(geo, svg, only, kind == "holes")
        foot = "Holes red; the notch shaded; the recess dashed. Dimensions in mm." if kind == "holes" else "Dimensions in mm; lengths as cut."
    else:
        sc, ox, oy = iso_fit(geo, 10, 14, 180, 100)
        draw_iso(svg, geo, ox, oy, sc, only=only, new=new)
        end = 116
        foot = "Fix the nameplate on the beam's side." if i == N_STEPS - 1 else "New parts shaded orange."
    svg.h = max(130, int(math.ceil(end + 12)))
    svg.text(5, svg.h - 9, foot, 3, "start")
    svg.text(5, svg.h - 4, "%s revision %s. %s" % (raw["id"], raw["revision"], "Draft: not released for construction."), 3, "start", "warn")
    return svg.render(dict(meta, figure="step-%d" % (i + 1)))


def scad(geo):
    p = geo["p"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0", "// %s revision %s: %s. Generated by tools/build.py from design/parameters.json." % (geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"]),
             "seat = %s; L = %s;   // seat height, beam length" % (fmt(p["seat_height"]), fmt(p["beam_length"])),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }",
             "module py(a0, a1, pts) { translate([0, a1, 0]) rotate([90, 0, 0]) linear_extrude(a1 - a0) polygon(pts); }"]
    last = None
    for gid, sl in cad_solids(geo):
        if gid != last:
            lines.append("// %s" % gid)
            last = gid
        lines.append('color("%s") p%s(%.1f, %.1f, [%s]);' % ("Gray" if gid.startswith("ROD") else "Tan", sl["axis"], sl["a0"], sl["a1"], ", ".join("[%.1f, %.1f]" % q for q in sl["poly"])))
    return "\n".join(lines) + "\n"


def okh(geo):
    raw = geo["raw"]
    return "\n".join(["# Open Know-How manifest (Internet of Production Alliance OKH v1 fields). Generated by tools/build.py.", 'okhv: "1.0"', 'name: "%s"' % raw["title"], 'version: "%s"' % raw["revision"],
        "license:", "  hardware: CERN-OHL-S-2.0", "  documentation: CC-BY-SA-4.0", 'licensor: "Applied Commons"', "documentation-language: en",
        'function: "Sit-astride bench that holds wood %s to %s mm thick under a foot-operated crossbar for drawknife and spokeshave work."' % (fmt(geo["p"]["work_min"]), fmt(geo["p"]["work_max"])),
        "bom: materials/bom.csv", "manufacturing-instructions: construction/instructions.md", "user-manual: operation/operating-guide.md", "standard-compliance:", "  - ac-build-pack-docs",
        'development-stage: "draft: not reviewed, not released, not physically tested"', ""])


def results_md(geo, res):
    lines = ["# Calculation results: %s revision %s" % (geo["raw"]["id"], geo["raw"]["revision"]), "",
             "Generated by tools/build.py with engineering/calculations/calc.py. Digital checks only. Physical tests are in commissioning/acceptance-tests.md.", "",
             "## The clamp", "", "| Work (mm) | Crossbar hole | Arm leans back (deg) | Jaw angle (deg) | Foot bar height (mm) | Grip / foot push | Hold at %s N of foot push (N) |" % fmt(geo["raw"]["duty"]["design_foot_force"]), "|---:|---|---:|---:|---:|---:|---:|"]
    for s in geo["states"]:
        lines.append("| %s | %s | %.1f | %.1f | %.0f | %.2f | %.0f |" % (fmt(s["t"]), "lower" if s["R"] == geo["p"]["bar_radius_lower"] else "upper", math.degrees(s["phi"]), math.degrees(s["beta"]), s["foot"][1], s["ratio"], s["hold"]))
    lines += ["", "Grip is the crossbar's force square to the table. The hold is what friction at both faces of the work resists, before the pull itself tightens the grip.", "",
              "## Checks", "", "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |", "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"], "pass" if c["pass"] else "**FAIL**", c["notes"]))
    lines += ["", "With %s timber the largest utilisation is %.2f (%s)." % (res["sensitivity"]["grade"], res["sensitivity"]["max_util"], res["sensitivity"]["governing"]), ""]
    lines += ["## Narrow margins", "", "Every check at %.2f or more. At 1.0 is the value at which the check reaches its limit with its other inputs held, worked from the check's own terms (calc.py, margins)." % res["margin_from"], "",
              "| Check | Utilisation | Depends on | At 1.0 | What happens there | Confirmed by |", "|---|---:|---|---|---|---|"]
    for m in res["margins"]:
        lines.append("| %s | %.2f | %s | %s | %s | %s |" % (m["id"], m["utilisation"], m["depends_on"], m["at_limit"], m["consequence"], m["confirmed_by"]))
    lines += ["", "## Assumptions", ""]
    lines += ["- " + a for a in res["assumptions"]]
    lines += ["", "## Result", "", "All checks pass." if res["all_pass"] else "**At least one check fails: the design must change before release.**", ""]
    return "\n".join(lines)


def pack_html(geo, files, summary):
    raw, sec = geo["raw"], []
    docs = (("Design basis", "design-basis.md", "basis"), ("Materials", None, "materials"), ("Assembly", None, "assembly"), ("Calculations", "engineering/calculations/results.md", "calc"),
            ("Risk assessment", "engineering/risk-assessment.md", "risk"), ("Review", "engineering/review.md", "review"), ("Commissioning", "commissioning/acceptance-tests.md", "commissioning"),
            ("Operating guide", "operation/operating-guide.md", "operation"), ("Maintenance", "operation/maintenance.md", "maintenance"), ("Economics", "economics/productive-economics.md", "economics"),
            ("Evidence", "evidence/README.md", "evidence"), ("Sources", "sources/sources.md", "sources"), ("Design selection", "sources/selection.md", "selection"), ("Attribution", "ATTRIBUTION.md", "attribution"), ("Change log", "CHANGELOG.md", "changelog"))
    sec.append('<section id="drawings"><h1>Drawings</h1>%s</section>' % "".join('<figure>%s<figcaption>%s</figcaption></figure>' % (strip_xml(files[p]), html.escape(p)) for p in DRAWINGS))
    for title, path, anchor in docs:
        if anchor == "materials":
            body = "<h2>Bill of materials</h2>%s<p>%s</p><h2>Cut list</h2>%s<h2>Stock plan</h2>%s<h2>Tools</h2>%s%s" % (csv_html(files["materials/bom.csv"]), html.escape(summary_line(summary)),
                csv_html(files["materials/cut-list.csv"]), csv_html(files["materials/stock-plan.csv"]), csv_html(files["materials/tools.csv"]), md_to_html(files["materials/procurement.md"]))
        elif anchor == "assembly":
            # each step's drawing after its last field (ac-assembly/2 keeps figures out of the markdown)
            n_fig = [0]

            def after_step(m):
                n_fig[0] += 1
                return m.group(0) + "\n   [figure step-%d]" % n_fig[0]
            body = md_to_html(re.sub(r"(?m)^   If outside limits: .*$", after_step, files["construction/instructions.md"]))
            assert n_fig[0] == N_STEPS, n_fig[0]
            for i in range(N_STEPS):
                body = body.replace("[figure step-%d]" % (i + 1), "<figure>%s</figure>" % strip_xml(files["construction/figures/step-%d.svg" % (i + 1)]))
        else:
            body = md_to_html(files[path])
        sec.append('<section id="%s"><h1>%s</h1>%s</section>' % (anchor, html.escape(title), body))
    nav = " | ".join('<a href="#%s">%s</a>' % (a, t) for t, a in [("Summary", "summary"), ("Drawings", "drawings")] + [(t, a) for t, _, a in docs])
    css = ("body{font-family:DejaVu Sans,Arial,sans-serif;max-width:1100px;margin:auto;padding:1em;color:#111;line-height:1.45}.banner{background:#c00000;color:#fff;padding:.7em 1em;font-weight:bold}"
           "table{border-collapse:collapse;margin:.6em 0;font-size:.85em}td,th{border:1px solid #999;padding:.25em .4em;vertical-align:top}th{background:#eee}figure{margin:1em 0}figure svg{width:100%;height:auto;border:1px solid #ccc}"
           "code{background:#f2f2f2;padding:0 .2em}section{border-top:2px solid #333;margin-top:2em}@media print{.banner{color:#c00000;background:none;border:2px solid #c00000}section{page-break-before:always}}")
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>%s revision %s: %s</title><style>%s</style></head><body>\n'
            '<div class="banner" role="alert">' + html.escape(status_text(raw)) + '</div>\n<nav>%s</nav>\n<section id="summary">%s</section>\n%s\n</body></html>\n') % (
                raw["id"], raw["revision"], html.escape(raw["title"]), css, nav, md_to_html(files["README.md"]), "\n".join(sec))


TESTS = (("T1", "arms swing freely and the clamp opens by itself from closed"), ("T2", "horse stands on four legs, rock 3 mm or less; seat {seat_height} mm high"),
         ("T3", "seat holds {user_mass} kg for 5 min: nothing cracks or loosens"), ("T4", "work held against {drawknife_pull} N with {design_foot_force} N or less on the foot bar, dry and green, thin and thick"),
         ("T5", "foot bar pushed to {max_foot_force} N on {work_change} mm work: no crack, no bent rod, no lasting movement at a joint"), ("T6", "no part strikes the front trestle or the floor through the whole swing"))


def context(geo, res, cuts, bsum, plans):
    raw = geo["raw"]
    c = {k: fmt(v) for sect in ("controlled", "layout", "stock", "fixing", "duty") for k, v in raw[sect].items()}
    c.update({"id": raw["id"], "revision": raw["revision"], "title": raw["title"], "length": fmt(mm(geo["overall"][0])), "width": fmt(mm(geo["overall"][1])), "height": fmt(mm(geo["overall"][2])),
              "mass": fmt(round(geo["mass_kg"])), "n_boards": len(plans["T45x95"]), "screws": geo["screws"], "grade": res["grade"], "alt_grade": res["sensitivity"]["grade"], "alt_util": "%.2f" % res["sensitivity"]["max_util"],
              "max_util": "%.2f" % max(q["utilisation"] for q in res["checks"]), "max_util_id": max(res["checks"], key=lambda q: q["utilisation"])["id"],
              "calc_result": "all checks pass" if res["all_pass"] else "A CHECK FAILS", "cost_line": summary_line(bsum), "cut_table": md_table(cuts, CUT_FIELDS), "pivot_z": fmt(geo["P"][1]),
              "ratio_min": "%.1f" % min(s["ratio"] for s in geo["states"]), "ratio_max": "%.1f" % max(s["ratio"] for s in geo["states"]), "hold_min": fmt(round(min(s["hold"] for s in geo["states"]))),
              "gap_lower": fmt(math.floor(geo["open_gap"][0])), "gap_upper": fmt(math.floor(geo["open_gap"][1])), "foot_lo": fmt(round(min(s["foot"][1] for s in geo["states"]))), "foot_hi": fmt(round(max(s["foot"][1] for s in geo["states"]))),
              "xr": fmt(geo["xr"]), "xf": fmt(geo["xf"]), "x_in": fmt(geo["xr"] + geo["t"]), "xn": fmt(geo["xn"]), "post_drop": fmt(round(geo["z0"] - geo["zp"], 1)), "leg_long": fmt(mm(geo["leg_len"])), "bearer_set": fmt(round(geo["sn"] - raw["layout"]["bearer_near_s"])),
              "seat_len": fmt(raw["layout"]["seat_boards"] * geo["d"])})
    lay, fx, p, st = raw["layout"], raw["fixing"], geo["p"], raw["stock"]
    ad, nc, by = geo["arm_down"], lay["foot_bar_from_end"], {q["id"]: q for q in res["checks"]}
    shapes = part_shapes(geo)
    c.update({"dr%d" % (i + 1): s[0] for i, s in enumerate(STEPS)})
    c.update({"arm_pivot": fmt(round(ad, 1)), "arm_lower": fmt(round(ad + p["bar_radius_lower"], 1)), "arm_upper": fmt(round(ad + p["bar_radius_upper"], 1)),
              "notch_a": fmt(nc - geo["t"] / 2), "notch_b": fmt(nc + geo["t"] / 2), "post_pivot": fmt(round(geo["P"][1] - geo["zp"], 1)),
              "cross_h1": fmt(shapes["P02"]["holes"][0][0]), "cross_h2": fmt(shapes["P02"]["holes"][1][0]),
              "leg_bolt": fmt(round(shapes["P03"]["holes"][0][0] - shapes["P03"]["chain"][0][0], 1)),
              "cut_details": " | ".join("length %d: %s" % (i, ", ".join("%s %s" % (pid, fmt(ln)) for ln, pid in b["pieces"])) for i, b in enumerate(plans["T45x95"], 1)),
              "spare_offcut": fmt(max(st["timber_length"] - 2 * st["end_trim"] - b["used"] for b in plans["T45x95"])),
              "spare_nuts": "%.1f" % (by["CLEAR-NUTS"]["resistance"] - by["CLEAR-NUTS"]["action"]),
              "arm_edge_tol": "%.1f" % (math.floor((by["SETOUT-ARM-EDGE"]["resistance"] - by["SETOUT-ARM-EDGE"]["action"]) * 10) / 10),
              "n_margins": len(res["margins"]), "margin_ids": ", ".join(m["id"] for m in res["margins"])})
    for r in cuts:
        c[r["part"] + ".length"], c[r["part"] + ".qty"], c[r["part"] + ".width"] = r["length_mm"], r["qty"], r["width_mm"]
    for q in res["checks"]:
        c["u." + q["id"].replace("-", "_")] = "%.2f" % q["utilisation"]
    return c


def test_record(ctx):
    return write_csv(None, [{"test": k, "revision": ctx["revision"], "predicted_or_limit": v.format(**ctx)} for k, v in TESTS],
                     ["test", "date", "tester", "revision", "as_built_changes", "measured", "predicted_or_limit", "result", "notes"])


def make_manifest(pack, geo, res, bsum):
    raw, files = geo["raw"], []
    pdf = [PDF] if os.path.isfile(os.path.join(pack, PDF)) else []
    for rel in sorted(AUTHORED + DERIVED + pdf):
        with open(os.path.join(pack, rel), "rb") as f:
            data = f.read()
        files.append({"path": rel, "sha256": sha256(data), "bytes": len(data), "role": "derived" if rel in DERIVED else "release" if rel in pdf else "source", "licence": licence_for(rel)})
    return {
        "schema": "ac-pack-manifest/0.1", "engineering_data": "ac-engineering-data/1", "assembly_format": "ac-assembly/2", "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": dict(sorted(dict(geo["p"], quantity=raw["quantity"], length=mm(geo["overall"][0]), width=mm(geo["overall"][1]), height=mm(geo["overall"][2])).items())),
        "parameters_sha256_12": geo["param_hash"], "standards": ["ac-build-pack-docs"], "library_items": [],
        "library_items_note": "no AC library item is a shaving horse; the pack implements the ac-bp-hs design",
        "graph": {"design": raw["id"].lower(), "need": "local-make-and-repair", "capabilities": ["ws-woodworking"]},
        "selected_source": {"route": "invent", "basis": "traditional frame-clamp horse, dimensioned from first principles; sources/selection.md", "upstream_revision": None, "see": "sources/selection.md"},
        "status": {"release": "draft", "build_ready": False,
                   "package_maturity": {"claimed_by_author": 3, "granted": None, "note": "the author may not grant maturity; the release gate and an independent review do"},
                   "blockers": ([] if pdf else [PDF_BLOCKER]) + DRAFT_BLOCKERS, "limitations": LIMITATIONS},
        "deliverables": {"design_basis": "design-basis.md", "drawings": [q for q in DRAWINGS if not q.endswith("nameplate.svg")], "nameplate": "design/drawings/nameplate.svg",
                         "cad": ["design/cad/shaving-horse.scad", "design/cad/shaving-horse.stl"], "okh": "okh.yml", "schematics": {"applicable": False, "rationale": "no electrical, hydraulic or pneumatic parts"},
                         "bom": "materials/bom.csv", "cut_list": "materials/cut-list.csv", "stock_plan": "materials/stock-plan.csv", "costs": "materials/prices.csv", "procurement": "materials/procurement.md", "tooling": "materials/tools.csv",
                         "instructions": "construction/instructions.md", "calculations": ["engineering/calculations/calc.py", "engineering/calculations/results.md"], "risk_assessment": "engineering/risk-assessment.md", "review": "engineering/review.md",
                         "commissioning": ["commissioning/acceptance-tests.md", "commissioning/test-record.csv"], "operation": ["operation/operating-guide.md", "operation/maintenance.md"], "economics": "economics/productive-economics.md", "offline": "pack.html",
                         "printable_pdf": PDF if pdf else {"missing": PDF_BLOCKER}},
        "calculations": {"strength_and_stiffness_pass": res["all_pass"], "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith("TIP"))},
        "cost": bsum, "safety_constraints": ["one seated user, at most %s kg" % fmt(raw["duty"]["user_mass"]), "hands off the table before the foot bar is pushed", "hand tools only", "AI-generated calculations; no AI certification of safety"],
        "dependencies": [], "licences": {"hardware": "CERN-OHL-S-2.0", "documentation": "CC-BY-SA-4.0", "software": "GPL-3.0-or-later"}, "files": files}


def build(pack):
    raw = load_parameters(pack)
    geo = geometry(raw)
    geo["param_hash"] = sha256(read(pack, "design/parameters.json").encode())[:12]
    res = load_calc(pack).run(geo)
    geo["grade"] = res["sensitivity"]["grade"]     # as bought; the calculation is for C18
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, plans = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, plans)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {"materials/cut-list.csv": write_csv(None, cuts, CUT_FIELDS),
             "materials/stock-plan.csv": write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts", "used_mm", "end_trim_mm", "offcut_mm"]),
             "materials/bom.csv": write_csv(None, bom_rows, BOM_FIELDS)}
    for path, svg in zip(DRAWINGS, (drawing_ga(geo, meta), drawing_parts(geo, meta), drawing_details(geo, meta), drawing_cutting(geo, meta, plans), drawing_nameplate(geo, meta))):
        files[path] = svg
    for i in range(N_STEPS):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i, plans)
    files["design/cad/shaving-horse.stl"], files["design/cad/shaving-horse.scad"], files["okh.yml"] = stl(geo), scad(geo), okh(geo)
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"], "mass_kg": round(geo["mass_kg"], 2), "all_pass": res["all_pass"], "grade": res["grade"],
          "checks": [dict(c, action=round(c["action"], 3), resistance=round(c["resistance"], 3), utilisation=round(c["utilisation"], 3)) for c in res["checks"]],
          "states": [{k: round(math.degrees(s[k]) if k in ("beta", "phi") else s[k], 3) for k in ("t", "R", "beta", "phi", "ratio", "hold", "foot_lever")} for s in geo["states"]],
          "sensitivity": dict(res["sensitivity"], max_util=round(res["sensitivity"]["max_util"], 3)), "assumptions": res["assumptions"],
          "margin_from": res["margin_from"], "margins": res["margins"]}
    files["engineering/calculations/results.json"] = json.dumps(rj, indent=2, sort_keys=True) + "\n"
    files["engineering/calculations/results.md"] = results_md(geo, res)
    ctx = context(geo, res, cuts, bsum, plans)
    for rel, t in (("construction/instructions.md", "instructions"), ("commissioning/acceptance-tests.md", "acceptance-tests"), ("operation/operating-guide.md", "operating-guide"), ("design-basis.md", "design-basis"), ("README.md", "README")):
        files[rel] = render_template(pack, t + ".md.in", ctx)
    files["commissioning/test-record.csv"] = test_record(ctx)
    for rel in AUTHORED:
        if rel.endswith((".md", ".csv")) and rel not in files:
            files[rel] = read(pack, rel)
    files["pack.html"] = pack_html(geo, files, bsum)
    for rel in DERIVED:
        path = os.path.join(pack, rel)
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(files[rel])
    with open(os.path.join(pack, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(make_manifest(pack, geo, res, bsum), indent=2, sort_keys=True) + "\n")
    return geo, res, bsum


def main():
    pack = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    geo, res, bsum = build(pack)
    print("built %s revision %s: %d derived files; checks %s; %s" % (geo["raw"]["id"], geo["raw"]["revision"], len(DERIVED) + 1, "pass" if res["all_pass"] else "FAIL", summary_line(bsum)))


if __name__ == "__main__":
    main()
