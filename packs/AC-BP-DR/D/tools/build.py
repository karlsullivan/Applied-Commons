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

Coordinates (mm): x along the stack (along the boards) from one end of the
boards, y across it from the centreline, z up from the top of the gravel
pads. Every solid is a prism: a polygon in one plane extruded along x or y.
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
    "tools/build.py", "tools/check.py", "tools/test_pack.py", "tools/review_request.py",
    "tools/templates/README.md.in", "tools/templates/design-basis.md.in",
    "tools/templates/instructions.md.in", "tools/templates/acceptance-tests.md.in",
    "tools/templates/operating-guide.md.in",
]

DRAWINGS = [
    "design/drawings/DR-001-general-arrangement.svg",
    "design/drawings/DR-002-parts.svg",
    "design/drawings/DR-003-foundation-and-roof.svg",
    "design/drawings/DR-004-cutting-plans.svg",
    "design/drawings/nameplate.svg",
]
N_STEPS = 6
DERIVED = [
    "README.md", "design-basis.md", "pack.html", "okh.yml",
] + DRAWINGS + [
    "design/cad/drying-rack.scad", "design/cad/drying-rack.stl",
    "materials/bom.csv", "materials/cut-list.csv", "materials/stock-plan.csv",
    "construction/instructions.md",
] + ["construction/figures/step-%d.svg" % (i + 1) for i in range(N_STEPS)] + [
    "engineering/calculations/results.json", "engineering/calculations/results.md",
    "commissioning/acceptance-tests.md", "commissioning/test-record.csv",
    "operation/operating-guide.md",
]
# manifest.json is derived too and is written last, over all other files.

PACK_URL = "https://karlsullivan.github.io/Applied-Commons/pack-%s.html"
FIXED_TIMBER = (45, 95)       # the screw positions are set out for this section
SCREWS = {"S6x100": 100}
SCREWS_D = {"S6x100": 6.0, "SROOF": 4.8}
ROOF_SCREW = "SROOF"
DENSITY_C24_MEAN = 420.0      # kg/m3, EN 338:2016
DENSITY_TREATED = 480.0       # kg/m3, treated spruce in service outdoors (assumed)
SHEET_ITEM, BLOCK_ITEM = "SHEET", "BLK"
MATERIALS = {"T45x95": "timber_length", "TT95": "treated_length"}


# --------------------------------------------------------------- parameters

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


# ----------------------------------------------------------------- geometry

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


def wide_item(fx, which):
    """BOM item of the wide-head screw for the low, mid or high purlin."""
    return "W6x%d" % fx["wide_head_screw"]["length_" + which]


def geo_block():
    """Length and pilot-hole positions of P04 from EN 1995-1-1 8.7.1, which gives laterally loaded
    screws of d <= 6 mm the nail values of Table 8.2 (predrilled, d = 6):
    the first hole at the loaded-end distance a3,t for alpha = 0, holes a1 apart, and a3,t
    again to the far end, because the forces on a seat reverse. Rounded up to 5 mm."""
    d = SCREWS_D["S6x100"]
    first = 5 * math.ceil(12 * d / 5.0)
    step = 5 * math.ceil(5 * d / 5.0)
    holes = [first + k * step for k in range(3)]
    return holes[-1] + first, holes


def geometry(raw):
    c = dict(raw["controlled"])
    for k, (lo, hi) in raw["limits"].items():
        if not lo <= c[k] <= hi:
            raise SystemExit("parameter %s = %s is outside the revision's limits %s..%s" % (k, c[k], lo, hi))
    if (c["timber_thickness"], c["timber_depth"]) != FIXED_TIMBER or c["beam_section"] != 95:
        raise SystemExit("this revision is engineered for 45 x 95 mm and 95 x 95 mm treated timber only")
    s, fx, d = raw["stock"], raw["fixing"], raw["duty"]
    t, h = c["timber_thickness"], c["timber_depth"]
    L, W, Hs = c["stack_length"], c["stack_width"], c["stack_height"]
    n = c["sticker_lines"]
    if n % 2 == 0:
        raise SystemExit("sticker_lines must be odd: the two roof frames meet over the middle line")
    tb, ts = c["board_thickness_typical"], c["sticker_thickness"]
    if tb > c["board_thickness_max"]:
        raise SystemExit("board_thickness_typical is thicker than board_thickness_max")
    bl, bw, bh = s["block"]
    bs = c["beam_section"]
    zf = c["pier_blocks"] * bh + bs                     # top of the foundation beams
    if not 460 <= zf <= 610:
        raise SystemExit("foundation height %s mm is outside 460..610 mm (FPL-GTR-117)" % fmt(zf))
    sp = (L - t) / (n - 1)                              # sticker spacing, centre to centre
    if not 300 <= sp <= 610:
        raise SystemExit("sticker spacing %s mm is outside 300..610 mm" % fmt(sp))
    xs = [t / 2 + i * sp for i in range(n)]             # sticker line centres
    pitch = tb + ts
    nc = int(Hs // pitch)                               # courses of typical boards
    z_top = zf + nc * pitch                             # top of the top sticker layer
    yp = W / 2 - c["pier_inset"]                        # pier centres, +-
    if yp - bl / 2 < bs:
        raise SystemExit("the two piers under a beam overlap")
    m = (n - 1) // 2
    bearer_lines = [0, m - 1, m + 1, n - 1]
    if len(set(bearer_lines)) < 4:
        raise SystemExit("too few sticker lines for two roof frames")
    cover = s["sheet_cover_width"]
    n_sheets = int(math.ceil((L + 600) / cover))        # at least 300 mm roof overhang at each end
    R = n_sheets * cover
    xr0, xr1, xm = (L - R) / 2, (L + R) / 2, L / 2
    end_over = (L - xr0) - L
    if R / 2 > s["timber_length"] - 2 * s["end_trim"]:
        raise SystemExit("purlins longer than the timber stock")
    proj, side = c["bearer_end_projection"], c["roof_side_overhang"]
    zb = z_top + h                                      # top of the roof bearers
    step = t                                            # each seat block lifts a purlin by 45
    run = W / 2 - h / 2                                 # purlin to purlin, centre to centre
    tan_a = step / run
    ysh = W / 2 + side                                  # sheet edges, +-

    def z_sheet(y):                                     # underside of the sheet
        return zb + step + (y + W / 2) * tan_a
    hp = s["sheet_profile_height"]
    top = z_sheet(ysh) + hp
    ya = W / 2 + proj + c["anchor_offset"]              # ground anchors, +-
    # slab anchor: a paving flag in a hole, its rod square to it and on the strap line
    zg = -s["pad_above_ground"]                         # ground level
    yl, zl = W / 2 + proj / 2, z_top + h / 2            # strap loop round the bearer end
    ze = zg + fx["eye_above_ground"]                    # centre of the eye nut
    theta = math.atan2(ya - yl, zl - ze)                # strap and rod from the vertical
    z_low = zf + int(raw["limits"]["stack_height"][0] // pitch) * pitch + h / 2
    theta_low = math.atan2(ya - yl, z_low - ze)         # the lowest stack the limits allow
    fl, hole, D = s["flag"], s["anchor_hole"], c["anchor_depth"]
    below = fx["nut_height"] + 4 + 3                    # washer, nut and 3 mm of thread under the flag
    above = 2 * fx["nut_height"] + 10                   # lock nut and the eye nut's thread above ground
    rod_len = 10 * math.ceil((below + D / math.cos(theta) + above) / 10.0)
    if rod_len > s["rod_length"]:
        raise SystemExit("the anchor rod (%s mm) is longer than the rod stock" % fmt(rod_len))
    flag_r = (ze - (zg - D)) * math.tan(theta)          # flag centre outwards of the eye, on the rod line
    anchor = {"theta_deg": math.degrees(theta), "theta_low_deg": math.degrees(theta_low),
              "fall": fl[0] * math.tan(theta), "rod_len": rod_len, "depth": D, "hole": hole, "flag_r": flag_r,
              "hole_inner": ya + flag_r - hole / 2, "pad_outer": yp + s["pad"][0] / 2,
              "loop": (yl, zl), "eye": (ya, ze), "ground": zg}

    parts, bought, load = [], [], []

    def part(pid, name, material, length, width, thick, solids, notes="", stock_length=None, per_stock=1):
        parts.append({"id": pid, "name": name, "material": material, "length": length, "width": width,
                      "thickness": thick, "qty": len(solids) * raw["quantity"], "per_rack": len(solids),
                      "solids": solids, "notes": notes, "per_stock": per_stock,
                      "stock_length": stock_length if stock_length is not None else length})

    # foundation beams across the stack, under every sticker line
    beam_x = []
    for i, x in enumerate(xs):
        x0 = 0 if i == 0 else (L - bs if i == n - 1 else x - bs / 2)
        beam_x.append((x0, x0 + bs))
    beams = [box(a, b, -W / 2, W / 2, zf - bs, zf, "y") for a, b in beam_x]
    part("P01", "Foundation beam", "TT95", W, bs, bs, beams,
         "pressure-treated; across the stack under a sticker line; treat the cut ends")
    stickers = []
    sticker_layer = []
    for k in range(nc):
        z0 = zf + k * pitch + tb
        for x in xs:
            stickers.append(box(x - t / 2, x + t / 2, -W / 2, W / 2, z0, z0 + ts, "y"))
            sticker_layer.append(k)
    part("P02", "Sticker", "T45x95", W, t, ts, stickers,
         "rip one 45 x 95 into %d strips %s thick; dry, straight, all one thickness" % (
             s["stickers_per_strip"], fmt(ts)), W, s["stickers_per_strip"])
    bearers = [box(xs[i] - bs / 2, xs[i] + bs / 2, -W / 2 - proj, W / 2 + proj, z_top, zb, "y") for i in bearer_lines]
    part("P03", "Roof bearer", "TT95", W + 2 * proj, bs, bs, bearers,
         "treated 95 x 95 across the top sticker layer, over a sticker line; treat the cut ends")
    # blocks, grain along y, holes on the centreline measured from the marked end:
    # stops under the foundation beams first, then purlin seats on the bearers
    blen, holes = geo_block()
    blocks, block_marks = [], []
    play = fx["stop_play"]
    for a, b in beam_x:
        for sgn in (1, -1):
            outer = sgn * (yp - bl / 2 - play)          # marked end, facing the pier block
            y0, y1 = sorted((outer, outer - sgn * blen))
            if min(abs(y0), abs(y1)) < 1e-6 or y0 < 0 < y1:
                raise SystemExit("the two stops under a beam overlap: P04 is too long for the pier spacing")
            blocks.append(box(a, b, y0, y1, zf - bs - t, zf - bs, "y"))
            block_marks.append((outer, -sgn))           # marked end, direction into the block
    n_stops = len(blocks)
    yh = W / 2 - h / 2                                   # high purlin centreline
    y_mid, y_hi = -holes[1], yh - holes[2]               # seat marked ends: purlin centre over hole 2 or 3
    if y_hi + blen > W / 2 + proj:
        raise SystemExit("the high seats would overhang the roof bearer ends")
    for i in bearer_lines:
        x = xs[i]
        blocks.append(box(x - bs / 2, x + bs / 2, y_mid, y_mid + blen, zb, zb + step, "y"))
        blocks.append(box(x - bs / 2, x + bs / 2, y_hi, y_hi + blen, zb, zb + step, "y"))
        blocks.append(box(x - bs / 2, x + bs / 2, y_hi, y_hi + blen, zb + step, zb + 2 * step, "y"))
        block_marks += [(y_mid, 1), (y_hi, 1), (y_hi, 1)]
    part("P04", "Block", "T45x95", blen, h, t, blocks,
         "45 x 95 x %s, %d pilot holes on the centreline (DR-002): %d stops under the foundation beams, %d purlin seats" % (
             fmt(blen), len(holes), n_stops, len(blocks) - n_stops))
    purlins = []
    for xa, xb in ((xr0, xm), (xm, xr1)):
        purlins.append(box(xa, xb, -W / 2, -W / 2 + h, zb, zb + t))
        purlins.append(box(xa, xb, -h / 2, h / 2, zb + step, zb + step + t))
        purlins.append(box(xa, xb, W / 2 - h, W / 2, zb + 2 * step, zb + 2 * step + t))
    part("P05", "Purlin", "T45x95", R / 2, h, t, purlins, "laid flat along the stack")

    sheets = []
    for j in range(n_sheets):
        y0, y1 = -ysh, ysh
        sheets.append(prism("x", xr0 + j * cover, xr0 + (j + 1) * cover,
                            [(y0, z_sheet(y0)), (y1, z_sheet(y1)), (y1, z_sheet(y1) + hp), (y0, z_sheet(y0) + hp)]))
    sheet_len = 10 * math.ceil(2 * ysh / math.cos(math.atan(tan_a)) / 10.0)
    bought.append({"id": SHEET_ITEM, "name": "Roof sheet", "solids": sheets, "length": sheet_len})
    blks = []
    for a, b in beam_x:
        xc = (a + b) / 2
        for sgn in (1, -1):
            for k in range(c["pier_blocks"]):
                blks.append(box(xc - bw / 2, xc + bw / 2, sgn * yp - bl / 2, sgn * yp + bl / 2, k * bh, (k + 1) * bh))
    bought.append({"id": BLOCK_ITEM, "name": "Concrete block", "solids": blks})
    for k in range(nc):
        z0 = zf + k * pitch
        load.append(box(0, L, -W / 2, W / 2, z0, z0 + tb))

    # screws ------------------------------------------------------------
    n_cross = 3 * len(bearer_lines)
    joints = [
        ("S6x100", "stop to foundation beam", fx["screws_per_stop"] * n_stops),
        ("S6x100", "seat block to bearer or block", (len(blocks) - n_stops)),
    ] + [
        (wide_item(fx, k), "purlin to bearer, %s purlins" % k, fx["screws_per_crossing"] * len(bearer_lines))
        for k in ("low", "mid", "high")
    ] + [
        (ROOF_SCREW, "roof sheet to purlin", fx["roof_screws_per_sheet_per_purlin"] * n_sheets * 3),
    ]
    count = {}
    for item, _, k in joints:
        count[item] = count.get(item, 0) + k
    # every S6x100 keeps its whole thread out of the member it fastens
    if SCREWS["S6x100"] - t < fx["S6x100_thread"]:
        raise SystemExit("the S6x100 thread would start inside the fastened 45 mm member")

    # masses -------------------------------------------------------------
    def mass_of(pt):
        rho = DENSITY_TREATED if pt["material"] == "TT95" else DENSITY_C24_MEAN
        return sum(volume(sl) for sl in pt["solids"]) * 1e-9 * rho
    pm = {pt["id"]: mass_of(pt) for pt in parts}
    seat_mass = pm["P04"] * (len(blocks) - n_stops) / len(blocks)
    sheet_area = n_sheets * cover * 1e-3 * sheet_len * 1e-3
    sheet_mass = sheet_area * s["sheet_mass_kg_m2"]
    roof_mass = pm["P03"] + pm["P05"] + seat_mass + sheet_mass
    found_mass = pm["P01"] + pm["P04"] - seat_mass
    block_mass = len(blks) * s["block_mass_kg"]
    rack_mass = sum(pm.values()) + sheet_mass + block_mass

    return {
        "raw": raw, "p": c, "duty": d, "parts": parts, "bought": bought, "load": load,
        "joints": joints, "count": count, "xs": xs, "sticker_spacing": sp, "beam_x": beam_x,
        "zf": zf, "z_top": z_top, "zb": zb, "pitch": pitch, "n_courses": nc, "sticker_layer": sticker_layer,
        "yp": yp, "bearer_lines": bearer_lines, "n_sheets": n_sheets, "roof_length": R, "xr0": xr0, "xr1": xr1,
        "xm": xm, "end_overhang": end_over, "tan_a": tan_a, "slope_deg": math.degrees(math.atan(tan_a)),
        "ysh": ysh, "z_sheet": z_sheet, "top": top, "ya": ya, "anchor": anchor, "sheet_len": sheet_len, "run": run,
        "n_stops": n_stops, "n_cross": n_cross, "block_length": blen, "block_holes": holes,
        "block_marks": block_marks, "y_high_purlin": yh, "y_seat_mid": y_mid, "y_seat_high": y_hi,
        "proj": proj, "block_len": bl, "block_w": bw, "block_h": bh,
        "tip_lever": yp + bl / 2, "overall_width": 2 * ysh, "overall_length": R, "overall_height": top,
        "roof_mass_kg": roof_mass, "found_mass_kg": found_mass, "block_mass_kg": block_mass,
        "rack_mass_kg": rack_mass, "timber_mass_kg": sum(pm.values()), "sheet_area_m2": sheet_area,
        "stack_volume_m3": L * W * Hs * 1e-9,
    }


# ----------------------- screw set-out (EN 1995-1-1 8.7.1: Table 8.2 for lateral force)

def t82(d, alpha):
    """EN 1995-1-1 Table 8.2, predrilled holes: minimum spacings and distances (mm) for a
    lateral force at alpha degrees to the grain."""
    ca, sa = abs(math.cos(math.radians(alpha))), abs(math.sin(math.radians(alpha)))
    return {"a1": (4 + ca) * d, "a2": (3 + sa) * d, "a3t": (7 + 5 * ca) * d, "a3c": 7 * d,
            "a4t": ((3 + 4 * sa) if d >= 5 else (3 + 2 * sa)) * d, "a4c": 3 * d}


def roof_screw_x(geo):
    """x of the roofing screws on every purlin: 4 profile valleys per sheet, moved one valley where
    a preferred one is closer than a1 to a purlin screw or a3,t to a purlin end. Valley j lies
    between rib tops j and j + 1."""
    s, fx = geo["raw"]["stock"], geo["raw"]["fixing"]
    pitch, cover = s["sheet_rib_pitch"], s["sheet_cover_width"]
    n_ribs = int(round(cover / pitch))
    d6, d48 = SCREWS_D["S6x100"], SCREWS_D[ROOF_SCREW]
    clear6 = t82(d6, 0)["a1"]
    end_min = t82(d48, 0)["a3t"]
    ends = (geo["xr0"], geo["xm"], geo["xr1"])
    bear = [geo["xs"][i] for i in geo["bearer_lines"]]
    k = fx["roof_screws_per_sheet_per_purlin"]
    pref = [int((2 * j + 1) * n_ribs / (2.0 * k)) for j in range(k)]
    out = []
    for js in range(geo["n_sheets"]):
        e = geo["xr0"] + js * cover

        def ok(j):
            x = e + (j + 0.5) * pitch
            return (0 <= j < n_ribs and all(abs(x - b) >= clear6 for b in bear)
                    and all(abs(x - q) >= end_min for q in ends))
        chosen = []
        for j in pref:
            for cand in (j, j + 1, j - 1, j + 2, j - 2):
                if cand not in chosen and ok(cand):
                    chosen.append(cand)
                    break
            else:
                raise SystemExit("no valley for a roofing screw on sheet %d clears the purlin screws (Table 8.2)" % (js + 1))
        out.append((js + 1, sorted(chosen), [e + (j + 0.5) * pitch for j in sorted(chosen)]))
    return out


def setout(geo):
    """Each fastener's spacing and distances in each member it passes, against Table 8.2
    for the directions of force it carries. One row per joint and member."""
    p, fx = geo["p"], geo["raw"]["fixing"]
    W, h, bs, proj = p["stack_width"], p["timber_depth"], p["beam_section"], geo["proj"]
    blen, holes = geo["block_length"], geo["block_holes"]
    d6, d48 = SCREWS_D["S6x100"], SCREWS_D[ROOF_SCREW]
    yp, bl, play = geo["yp"], geo["block_len"], fx["stop_play"]
    xs = geo["xs"]
    bear_x = [xs[i] for i in geo["bearer_lines"]]
    purl_end = min(min(abs(x - e) for e in (geo["xr0"], geo["xm"], geo["xr1"])) for x in bear_x)
    rs = roof_screw_x(geo)
    rx = sorted(x for _, _, xx in rs for x in xx)
    rows = []

    def row(joint, member, d, alphas, reversible, a1=None, ends=None, end_loaded=None, end_free=None, edges=None):
        req = {}
        for a in alphas:
            for k_, v in t82(d, a).items():
                req[k_] = max(req.get(k_, 0.0), v)
        r = {"joint": joint, "member": member, "d": d, "force": "/".join(
            "%s %s" % ("along" if a == 0 else "across", "grain") for a in alphas) + (", both ways" if reversible else ", one way"),
             "items": []}
        if a1 is not None:
            r["items"].append(("a1 spacing along grain", a1, req["a1"]))
        if reversible and ends is not None:
            r["items"].append(("a3,t end (both ends loaded)", ends, req["a3t"]))
        if end_loaded is not None:
            r["items"].append(("a3,t loaded end", end_loaded, req["a3t"]))
        if end_free is not None:
            r["items"].append(("a3,c unloaded end", end_free, req["a3c"]))
        if edges is not None:
            loaded = reversible and any(a != 0 for a in alphas)
            r["items"].append(("a4,t edge (both edges loaded)" if loaded else "a4,c edge", edges,
                               req["a4t"] if loaded else req["a4c"]))
        r["util"] = max(q / a for _, a, q in r["items"])
        r["pass"] = r["util"] <= 1.0 + 1e-9
        rows.append(r)
    # J1 stop to foundation beam: the pier pushes the stop along the beam's grain, one way
    outer_y = yp - bl / 2 - play
    row("J1 stop to beam, 2 x 6x100", "P04 stop", d6, [0], False, a1=holes[1] - holes[0],
        end_loaded=holes[0], end_free=blen - holes[1], edges=h / 2)
    row("J1 stop to beam, 2 x 6x100", "P01 beam", d6, [0], True, a1=holes[1] - holes[0],
        ends=W / 2 - (outer_y - holes[0]), edges=bs / 2)
    # seats and crossings carry the roof's sideways forces, which reverse, in both directions
    y_ends = [geo["y_seat_mid"] + holes[0], geo["y_seat_high"] + holes[0], geo["y_seat_high"] + holes[1]]
    row("J2 seat to bearer, 1 x 6x100", "P04 seat", d6, [0, 90], True,
        ends=min(holes[0], blen - holes[0]), edges=h / 2)
    row("J2 seat to bearer, 1 x 6x100", "P03 bearer", d6, [0, 90], True,
        a1=holes[1] - holes[0], ends=W / 2 + proj - max(abs(y) for y in y_ends), edges=bs / 2)
    row("J3 upper seat to lower seat, 1 x 6x100", "P04 seats", d6, [0, 90], True, a1=holes[1] - holes[0],
        ends=min(holes[1], blen - holes[1]), edges=h / 2)
    row("J4 purlin to bearer, 1 wide-head 6", "P05 purlin", d6, [0, 90], True,
        ends=purl_end, edges=h / 2)
    row("J4 purlin to bearer, 1 wide-head 6", "P04 seat", d6, [0, 90], True, a1=holes[2] - holes[1],
        ends=min(holes[2], blen - holes[2], holes[1], blen - holes[1]), edges=h / 2)
    row("J4 purlin to bearer, 1 wide-head 6", "P03 bearer", d6, [0, 90], True,
        ends=W / 2 + proj - (W / 2 - h / 2), edges=bs / 2)
    gaps = [b - a for a, b in zip(rx, rx[1:]) if b - a > 1e-6]
    row("J5 sheet to purlin, roofing screws 4.8", "P05 purlin", d48, [0, 90], True,
        a1=min(gaps), ends=min(min(abs(x - e) for e in (geo["xr0"], geo["xm"], geo["xr1"])) for x in rx), edges=h / 2)
    row("J4/J5 roofing screw beside a purlin screw", "P05 purlin", d6, [0], True,
        a1=min(abs(x - b) for x in rx for b in bear_x))
    return rows, rs


# ------------------------------------------------------- cut list and stock

def cut_list(geo):
    return [{"part": pt["id"], "name": pt["name"], "material": pt["material"], "qty": pt["qty"],
             "length_mm": fmt(pt["length"]), "width_mm": fmt(pt["width"]),
             "thickness_mm": fmt(pt["thickness"]), "notes": pt["notes"],
             "stock_mm": fmt(pt["stock_length"]), "per_stock_piece": pt["per_stock"]} for pt in geo["parts"]]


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
    m = re.match(r"box of (\d+)$", unit)
    return int(m.group(1)) if m else None


def screw_total(geo, item):
    return geo["count"][item] * geo["raw"]["quantity"]


def gravel_bags(geo):
    s = geo["raw"]["stock"]
    vol = len(next(b for b in geo["bought"] if b["id"] == BLOCK_ITEM)["solids"]) / geo["p"]["pier_blocks"] \
        * s["pad"][0] * s["pad"][1] * s["pad"][2] * 1e-9
    return int(math.ceil(vol * s["gravel_density_kg_m3"] / s["gravel_bag_kg"])), vol


def bom(geo, prices, plans):
    pr = {r["item"]: r for r in prices}
    s = geo["raw"]["stock"]
    q = geo["raw"]["quantity"]

    def metres(mat):
        return sum(p["stock_length"] * stock_pieces(p) for p in geo["parts"] if p["material"] == mat) / 1000.0
    n_blk = len(next(b for b in geo["bought"] if b["id"] == BLOCK_ITEM)["solids"]) * q
    n_anc = 2 * len(geo["bearer_lines"]) * q
    bags, _ = gravel_bags(geo)
    lines = [
        ("TT95", "P01, P03", metres("TT95"), "m", len(plans["TT95"]) * s["treated_length"] / 1000.0, "buy",
         "%d lengths of %s mm; see stock-plan.csv" % (len(plans["TT95"]), fmt(s["treated_length"]))),
        ("T45x95", "P02, P04, P05", metres("T45x95"), "m", len(plans["T45x95"]) * s["timber_length"] / 1000.0, "buy",
         "%d lengths of %s mm; see stock-plan.csv; stickers need no strength grade (any dry, sound timber of one thickness) and may later be ripped from the rack's own dried boards" % (
             len(plans["T45x95"]), fmt(s["timber_length"]))),
        (SHEET_ITEM, "roof", geo["n_sheets"] * q, "sheet", geo["n_sheets"] * q * geo["sheet_len"] / 1000.0, "buy",
         "cut to %s mm long; DR-003" % fmt(geo["sheet_len"])),
        (BLOCK_ITEM, "piers", n_blk, "pcs", n_blk, "buy", "%d per pier, cores vertical" % geo["p"]["pier_blocks"]),
        ("GRAVEL", "pier pads", bags * q, "bag", bags * q, "buy",
         "pads %s x %s x %s mm under each pier, more where the topsoil is deeper; free-draining site gravel may replace it" % tuple(fmt(v) for v in s["pad"])),
        ("S6x100", "stops, seats", screw_total(geo, "S6x100"), "pcs", None, "buy", "DR-003"),
    ] + [
        (wide_item(geo["raw"]["fixing"], k), "%s purlins" % k, screw_total(geo, wide_item(geo["raw"]["fixing"], k)), "pcs", None, "buy",
         "one at each crossing of the %s purlins, through %s into the bearer (DR-002, DR-003)" % (k, t_))
        for k, t_ in (("low", "the purlin"), ("mid", "the purlin and its seat"), ("high", "the purlin and both seats"))
    ] + [
        (ROOF_SCREW, "roof sheets", screw_total(geo, ROOF_SCREW), "pcs", None, "buy", "DR-003"),
        ("STRAP", "roof hold-down", 2 * len(geo["bearer_lines"]) * q, "pcs", 2 * len(geo["bearer_lines"]) * q, "buy",
         "one at each end of each roof bearer"),
        ("FLAG", "anchors", n_anc, "pcs", n_anc, "buy",
         "one under each anchor rod, %s mm below ground; drill a %s mm hole through its centre (DR-003 K)" % (
             fmt(geo["anchor"]["depth"]), fmt(geo["raw"]["fixing"]["flag_hole"]))),
        ("ROD", "anchors", n_anc, "pcs", n_anc, "buy", "cut each to %s mm" % fmt(geo["anchor"]["rod_len"])),
        ("EYENUT", "anchors", n_anc, "pcs", n_anc, "buy", "the strap hooks into it"),
        ("NUT", "anchors", 3 * n_anc, "pcs", None, "buy", "one under each flag, one on it, one locking the eye nut"),
        ("WASHER", "anchors", n_anc, "pcs", None, "buy", "under each flag, below its nut"),
        ("PRES", "cut ends of P01, P03", 1, "bottle", 1, "buy", "brush on every cut end of treated timber"),
    ]
    rows, known_total, unknown = [], 0.0, []
    for i, (item, parts, qty, unit, pqty, mbr, note) in enumerate(lines, 1):
        p = pr[item]
        pu = p["purchase_unit"]
        if pqty is None:
            pqty = int(math.ceil(qty / pack_size(pu)))
        price = p["unit_price_eur"].strip()
        if price:
            total = round(float(price) * pqty, 2)
            known_total += total
            price_txt, total_txt = money(float(price)), money(total)
        else:
            unknown.append(item)
            price_txt, total_txt = "", ""
        rows.append({"line": i, "item": item, "parts": parts, "description": p["description"],
                     "qty_required": "%.2f" % qty if isinstance(qty, float) else qty,
                     "unit_required": unit,
                     "purchase_qty": "%.2f" % pqty if isinstance(pqty, float) else pqty,
                     "purchase_unit": pu, "unit_price_eur": price_txt, "line_total_eur": total_txt,
                     "vat": p["vat"], "price_date": p["price_date"] or "",
                     "supplier": p["supplier"], "make_buy_reuse": mbr,
                     "notes": "; ".join(x for x in (note, p["note"]) if x)})
    summary = {"known_total_eur": round(known_total, 2), "unknown_items": unknown,
               "complete": not unknown, "currency": "EUR", "region": "Estonia and Finland, retail",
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
    svg.text(x0 + 3, y0 + 17, "%s revision %s: timber drying rack" % (raw["id"], raw["revision"]), 2.6, "start")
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
COLOURS = {"timber": "#f7eedb", "treated": "#d3e3b8", "sheet": "#c9d0da", "block": "#c4c4c4", "load": "#ead6a8"}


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


def iso_solids(geo, only=None, new=()):
    out = []
    for key, gid, cls, sl in all_solids(geo):
        if only is not None and gid not in only and key not in only:
            continue
        col = "#f4b183" if (gid in new or key in new) else COLOURS[cls]
        out.append((sl, col, gid == SHEET_ITEM))
    return out


def draw_iso(svg, geo, ox, oy, sc, only=None, new=()):
    sols = iso_solids(geo, only, new)
    sheets = [q for q in sols if q[2]]
    rest = [q[:2] for q in sols if not q[2]]
    # the sheets lie over everything else; their sloped boxes defeat the box test
    for s, col in _iso_order(rest) + [q[:2] for q in sorted(sheets, key=lambda q: -q[0]["a0"])]:
        for f, n in _faces(s):
            if n[0] * VIEWER[0] + n[1] * VIEWER[1] + n[2] * VIEWER[2] <= 1e-9:
                continue
            light = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
            svg.poly([(ox + u * sc, oy + v * sc) for u, v in (iso_pt(*p) for p in f)], "part",
                     _shade(col, 0.72 + 0.28 * light))


def iso_fit(geo, bx, by, w, h):
    rs = [_iso_rect(bbox(sl)) for _, _, _, sl in all_solids(geo)]
    u0, v0 = min(r[0] for r in rs), min(r[1] for r in rs)
    u1, v1 = max(r[2] for r in rs), max(r[3] for r in rs)
    sc = min(w / (u1 - u0), h / (v1 - v0))
    return sc, bx + (w - (u1 - u0) * sc) / 2 - u0 * sc, by + (h - (v1 - v0) * sc) / 2 - v0 * sc


def strap_lines(geo):
    """Each strap in the end view: from the loop round the bearer end to its anchor."""
    (yl, zl), (ye, ze) = geo["anchor"]["loop"], geo["anchor"]["eye"]
    return [((sgn * yl, zl), (sgn * ye, ze)) for sgn in (-1, 1)]


def drawing_ga(geo, meta):
    p = geo["p"]
    L, W = p["stack_length"], p["stack_width"]
    svg = Svg(420, 297, "DR-001 General arrangement")
    sheet_frame(svg, geo, "DR-001", "General arrangement", "1:25 (isometric not to scale)", "1 of 4")
    sc = 0.04
    ox, oy = 45 - geo["xr0"] * sc, 46 + geo["top"] * sc
    svg.text(30, 32, "SIDE VIEW", 3, "start", "t b")
    draw_view(svg, geo, "side", ox, oy, sc)
    svg.line(ox + geo["xr0"] * sc - 4, oy, ox + geo["xr1"] * sc + 4, oy, "ground")
    svg.dim_h(ox + geo["xr0"] * sc, ox + geo["xr1"] * sc, oy, 9, geo["roof_length"], "roof_length")
    svg.dim_h(ox, ox + L * sc, oy, 15, L, "stack_length")
    svg.dim_h(ox + geo["xr0"] * sc, ox, oy - geo["top"] * sc, -4, geo["end_overhang"], "roof_end_overhang")
    svg.dim_v(oy - geo["top"] * sc, oy, ox + geo["xr0"] * sc, -6, mm(geo["top"]), "overall_height")
    svg.dim_v(oy - geo["zf"] * sc, oy, ox + L * sc, 5, geo["zf"], "foundation_height")
    svg.dim_v(oy - geo["z_top"] * sc, oy - geo["zf"] * sc, ox + L * sc, 12, mm(geo["z_top"] - geo["zf"]), "stack_drawn")
    # end view
    ex = 330
    svg.text(ex - geo["ysh"] * sc - 2, 32, "END VIEW (straps orange)", 3, "start", "t b")
    draw_view(svg, geo, "end", ex, oy, sc)
    for (y1, z1), (y2, z2) in strap_lines(geo):
        svg.line(ex + y1 * sc, oy - z1 * sc, ex + y2 * sc, oy - z2 * sc, "strap")
    svg.line(ex - geo["ya"] * sc - 4, oy, ex + geo["ya"] * sc + 4, oy, "ground")
    svg.dim_h(ex - geo["ysh"] * sc, ex + geo["ysh"] * sc, oy - geo["top"] * sc, -4, mm(geo["overall_width"]), "overall_width")
    svg.dim_h(ex - W / 2 * sc, ex + W / 2 * sc, oy, 9, W, "stack_width")
    svg.dim_h(ex - geo["ya"] * sc, ex + geo["ya"] * sc, oy, 15, mm(2 * geo["ya"]), "anchor_spacing")
    svg.text(ex + geo["ysh"] * sc + 2, oy - geo["top"] * sc + 8, "roof slope %.1f deg" % geo["slope_deg"], 2.4, "start")
    # foundation plan
    py = oy + 30 + geo["ysh"] * sc
    svg.text(30, oy + 24, "PLAN OF THE FOUNDATION (stack and roof removed)", 3, "start", "t b")
    draw_view(svg, geo, "plan", ox, py, sc, select=lambda k, g, s: g in ("P01", BLOCK_ITEM))
    svg.rect(ox, py - W / 2 * sc, L * sc, W * sc, "hid")
    svg.dim_v(py - geo["yp"] * sc, py + geo["yp"] * sc, ox + L * sc, 6, mm(2 * geo["yp"]), "pier_centres")
    svg.dim_h(ox + geo["xs"][1] * sc, ox + geo["xs"][2] * sc, py + W / 2 * sc, 6, geo["sticker_spacing"], "sticker_spacing")
    svg.text(ox + L * sc / 2, py + W / 2 * sc + 14, "dashed: boards; beams under every sticker line", 2.4)
    # isometric
    svg.text(232, 150, "ISOMETRIC", 3, "start", "t b")
    sc_i, ox_i, oy_i = iso_fit(geo, 232, 154, 178, 86)
    draw_iso(svg, geo, ox_i, oy_i, sc_i)
    svg.text(30, 272, "Parts and sizes: DR-002. Foundation, roof and hold-down: DR-003. Cutting: DR-004. Boards shown: %d courses of %s mm." % (
        geo["n_courses"], fmt(p["board_thickness_typical"])), 2.6, "start")
    svg.text(30, 278, "Rack without load about %s kg (concrete blocks %s kg). Load: green boards up to %s mm high." % (
        fmt(round(geo["rack_mass_kg"])), fmt(round(geo["block_mass_kg"])), fmt(p["stack_height"])), 2.6, "start")
    return svg.render(dict(meta, sheet="DR-001"))


def crossing_detail(svg, geo, bx, by, sc):
    """Section along a roof bearer through its high purlin: the longest wide-head screw."""
    p, fx = geo["p"], geo["raw"]["fixing"]
    ws, holes, blen = fx["wide_head_screw"], geo["block_holes"], geo["block_length"]
    t, h, bs = p["timber_thickness"], p["timber_depth"], p["beam_section"]
    left = holes[2] + 40                                 # drawn from here to the bearer's end
    right = p["stack_width"] / 2 + geo["proj"] - geo["y_high_purlin"]

    def at(u, z):                                        # u from the purlin's centreline, z from the bearer's underside
        return bx + (left + u) * sc, by - z * sc

    def rect(u0, u1, z0, z1, cls):
        a, b = at(u0, z1)
        svg.rect(a, b, (u1 - u0) * sc, (z1 - z0) * sc, cls)
    svg.text(bx, by - (bs + 3 * t) * sc - 11, "HIGH CROSSING, section along the bearer, 1:2.5", 3, "start", "t b")
    rect(-left, right, 0, bs, "treated")
    for k in (0, 1):
        rect(-holes[2], blen - holes[2], bs + k * t, bs + (k + 1) * t, "timber")
    ztop = bs + 3 * t
    rect(-h / 2, h / 2, bs + 2 * t, ztop, "timber")
    r = ws["recess_d"] / 2
    rect(-r, r, ztop - ws["recess_depth"], ztop, "part")
    tip = ztop - ws["recess_depth"] - ws["length_high"]
    rect(-ws["head_d"] / 2, ws["head_d"] / 2, ztop - ws["recess_depth"], ztop - ws["recess_depth"] + ws["head_height"], "sheet")
    rect(-2.2, 2.2, tip + ws["thread"], ztop - ws["recess_depth"], "sheet")
    rect(-3, 3, tip, tip + ws["thread"], "sheet")
    for hole, zt in ((holes[0], bs + t), (holes[1], bs + 2 * t)):
        a, b = at(hole - holes[2], zt), at(hole - holes[2], zt - 100)
        svg.line(a[0], a[1], b[0], b[1], "hole")
    x_r = at(right, 0)[0]
    svg.dim_v(at(0, bs)[1], at(0, tip)[1], x_r, 4, bs - tip, "crossing.reach_high")
    svg.dim_h(at(-holes[2], 0)[0], at(0, 0)[0], by, 5, holes[2], "crossing.hole3")
    svg.dim_h(at(0, 0)[0], x_r, by, 5, right, "crossing.end")
    svg.text(at(-left, 0)[0], by - (bs + 3 * t) * sc - 6, "wide-head 6 x %s, head flush in its recess; red: 6 x 100 seat screws" % fmt(ws["length_high"]), 2.4, "start")


def drawing_parts(geo, meta):
    p, fx = geo["p"], geo["raw"]["fixing"]
    W, proj = p["stack_width"], geo["proj"]
    blen, holes = geo["block_length"], geo["block_holes"]
    svg = Svg(420, 297, "DR-002 Parts")
    sheet_frame(svg, geo, "DR-002", "Parts", "1:10 (P04 1:2)", "2 of 4")
    sc = 0.1
    x = 30
    pt = {q["id"]: q for q in geo["parts"]}

    def head(pid, extra, yy):
        q = pt[pid]
        svg.text(x, yy, "%s %s: qty %d, %s" % (pid, q["name"], q["qty"], extra), 3, "start", "t b")
    # P01 foundation beam, seen from the side, with its stops underneath
    y = 46
    q = pt["P01"]
    head("P01", "treated 95 x 95, length %s; stops (P04) screwed underneath" % fmt(q["length"]), y - 9)
    svg.rect(x, y, q["length"] * sc, 95 * sc, "treated")
    outer = geo["yp"] - geo["block_len"] / 2 - fx["stop_play"]
    for sgn in (-1, 1):
        y0 = min(sgn * outer, sgn * outer - sgn * blen)
        svg.rect(x + (y0 + W / 2) * sc, y + 95 * sc, blen * sc, 45 * sc, "timber")
        for hpos in holes[:2]:
            u = sgn * outer - sgn * hpos + W / 2
            svg.line(x + u * sc, y + 95 * sc - 5.5, x + u * sc, y + 140 * sc, "hole")
    svg.dim_h(x, x + q["length"] * sc, y, -2, q["length"], "P01.length")
    svg.dim_v(y, y + 95 * sc, x + q["length"] * sc, 4, 95, "P01.width")
    stop_from_end = W / 2 - outer
    svg.dim_h(x, x + stop_from_end * sc, y + 140 * sc, 6, mm(stop_from_end), "P01.stop_from_end")
    svg.text(x + q["length"] * sc + 10, y + 5, "stops: marked end towards the pier block, %s mm clear of it;" % fmt(fx["stop_play"]), 2.4, "start")
    svg.text(x + q["length"] * sc + 10, y + 9, "2 screws 6 x 100 up through holes 1 and 2 into the beam", 2.4, "start")
    # P02 sticker
    y = 96
    q = pt["P02"]
    head("P02", "%s x %s, length %s, ripped 4 from one 45 x 95" % (fmt(q["thickness"]), fmt(q["width"]), fmt(q["length"])), y - 4)
    svg.rect(x, y, q["length"] * sc, q["width"] * sc, "timber")
    svg.dim_h(x, x + q["length"] * sc, y + q["width"] * sc, 5, q["length"], "P02.length")
    svg.dim_v(y, y + q["width"] * sc, x + q["length"] * sc, 4, q["width"], "P02.width")
    svg.text(x + q["length"] * sc + 12, y + 3, "thickness %s (all stickers within 1 mm of each other)" % fmt(q["thickness"]), 2.4, "start")
    # P03 roof bearer with the seats on it
    y = 140
    q = pt["P03"]
    head("P03", "treated 95 x 95, length %s; seats (P04) shown on it" % fmt(q["length"]), y - 25)
    svg.rect(x, y, q["length"] * sc, 95 * sc, "treated")
    u_mid = geo["y_seat_mid"] + W / 2 + proj
    u_hi = geo["y_seat_high"] + W / 2 + proj
    for u0, k in ((u_mid, 1), (u_hi, 2)):
        for j in range(k):
            svg.rect(x + u0 * sc, y - (j + 1) * 45 * sc, blen * sc, 45 * sc, "timber")
    svg.dim_h(x, x + q["length"] * sc, y + 95 * sc, 5, q["length"], "P03.length")
    svg.dim_v(y, y + 95 * sc, x + q["length"] * sc, 4, 95, "P03.width")
    svg.dim_h(x, x + u_mid * sc, y - 9, -3, mm(u_mid), "P03.seat_mid")
    svg.dim_h(x, x + u_hi * sc, y - 9, -8, mm(u_hi), "P03.seat_high")
    svg.dim_h(x, x + proj * sc, y + 95 * sc, 11, proj, "P03.projection")
    yp_ = [W / 2 + proj + v for v in (-geo["y_high_purlin"], 0.0, geo["y_high_purlin"])]     # purlin centres
    for a_, b_, k_ in zip([0.0] + yp_, yp_, ("low", "mid", "high")):
        svg.dim_h(x + a_ * sc, x + b_ * sc, y + 95 * sc, 16, b_ - a_, "P03.pilot_" + k_)
        svg.line(x + b_ * sc, y, x + b_ * sc, y + 70 * sc, "hole")
    svg.text(x + q["length"] * sc + 10, y + 11, "red: %s mm pilots 70 deep for the purlin screws" % fmt(fx["pilot_hole_6mm_screw"]), 2.4, "start")
    svg.text(x + q["length"] * sc + 10, y + 3, "low end on the left. Seats: marked end towards the low end;", 2.4, "start")
    svg.text(x + q["length"] * sc + 10, y + 7, "1 seat in the middle, 2 stacked at the high end", 2.4, "start")
    # P05 purlin
    y = 180
    q = pt["P05"]
    head("P05", "%s 45 x 95 laid flat, length %s; %s mm pilot over each bearer centreline, in a recess %s wide and %s deep" % (
        geo["grade"], fmt(q["length"]), fmt(fx["pilot_hole_6mm_screw"]), fmt(fx["wide_head_screw"]["recess_d"]), fmt(fx["wide_head_screw"]["recess_depth"])), y - 9)
    svg.rect(x, y, q["length"] * sc, 95 * sc, "timber")
    xs, bl_ = geo["xs"], geo["bearer_lines"]
    for i in bl_[:2]:
        svg.circle(x + (xs[i] - geo["xr0"]) * sc, y + 47.5 * sc, 0.9)
        svg.circle(x + (xs[i] - geo["xr0"]) * sc, y + 47.5 * sc, 0.3)
    svg.dim_h(x, x + q["length"] * sc, y + 95 * sc, 5, q["length"], "P05.length")
    svg.dim_v(y, y + 95 * sc, x + q["length"] * sc, 4, 95, "P05.width")
    svg.dim_h(x, x + (xs[bl_[0]] - geo["xr0"]) * sc, y, -3, xs[bl_[0]] - geo["xr0"], "P05.first_bearer")
    svg.dim_h(x + (xs[bl_[0]] - geo["xr0"]) * sc, x + (xs[bl_[1]] - geo["xr0"]) * sc, y, -3,
              xs[bl_[1]] - xs[bl_[0]], "P05.bearer_spacing")
    # P04 block, 1:2
    y = 222
    q = pt["P04"]
    head("P04", "%s 45 x 95, length %s (%d stops, %d seats); drawn 1:2" % (geo["grade"], fmt(blen), geo["n_stops"], q["qty"] - geo["n_stops"]), y - 9)
    s2 = 0.5
    svg.rect(x, y, blen * s2, 95 * s2, "timber")
    for k, hpos in enumerate(holes):
        svg.circle(x + hpos * s2, y + 47.5 * s2, 1.2)
        svg.text(x + hpos * s2, y + 47.5 * s2 - 3, str(k + 1), 2.4)
        svg.dim_h(x, x + hpos * s2, y + 95 * s2, 5 + 5 * k, hpos, "P04.hole%d" % (k + 1))
    svg.dim_h(x, x + blen * s2, y, -3, blen, "P04.length")
    svg.dim_v(y, y + 95 * s2, x + blen * s2, 4, 95, "P04.width")
    svg.text(x - 2, y + 25, "marked end", 2.4, "end")
    svg.text(x + blen * s2 + 14, y + 1, "%d pilot holes %s mm, through, on the centreline, measured from the marked end." % (
        len(holes), fmt(fx["pilot_hole_6mm_screw"])), 2.4, "start")
    svg.text(x + blen * s2 + 14, y + 5.5, "Spacings from EN 1995-1-1 8.7.1 (Table 8.2): hole 1 is the loaded-end distance 12d,", 2.4, "start")
    svg.text(x + blen * s2 + 14, y + 10, "holes are 5d apart, and the far end is 12d again. Mark the end with a pencil cross.", 2.4, "start")
    svg.text(x + blen * s2 + 14, y + 14.5, "Stop: holes 1 and 2. Lower seat: hole 1. Upper seat: hole 2. Wide-head screw, from", 2.4, "start")
    svg.text(x + blen * s2 + 14, y + 19, "the purlin: through hole 2 (middle seat) or hole 3 (both high seats).", 2.4, "start")
    crossing_detail(svg, geo, 288, 205, 0.4)
    # bought items
    bx, by = 300, 46
    svg.text(bx, by, "BOUGHT ITEMS", 3, "start", "t b")
    lines = [
        "Roof sheet: trapezoidal steel, profile about %s mm, 0.5 mm, cover width %s;" % (
            fmt(geo["raw"]["stock"]["sheet_profile_height"]), fmt(geo["raw"]["stock"]["sheet_cover_width"])),
        "  %d sheets cut to %s mm long, ribs running down the slope (across the stack)." % (geo["n_sheets"], fmt(geo["sheet_len"])),
        "Concrete block: hollow, %s x %s x %s, %d per pier, cores vertical." % (
            fmt(geo["block_len"]), fmt(geo["block_w"]), fmt(geo["block_h"]), p["pier_blocks"]),
        "Strap: ratchet strap, 25 mm, LC %s daN or more (EN 12195-2 label)." % fmt(geo["duty"]["strap_LC_daN"]),
        "Anchor: concrete paving flag %s x %s x %s; M12 rod, 8.8, hot-dip galvanised, cut to %s;" % (
            *[fmt(v) for v in geo["raw"]["stock"]["flag"]], fmt(geo["anchor"]["rod_len"])),
        "  DIN 582 eye nut, square washer, 3 nuts; proof test %s N (T4); DR-003 K." % fmt(geo["duty"]["anchor_proof_N"]),
    ]
    for i, t_ in enumerate(lines):
        svg.text(bx, by + 7 + i * 5, t_, 2.5, "start")
    svg.dims["SHEET.length"] = fmt(geo["sheet_len"])
    svg.dims["SHEET.qty"] = str(geo["n_sheets"])
    return svg.render(dict(meta, sheet="DR-002"))


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split(" "):
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = "   " + w
        else:
            cur = (cur + " " + w) if cur else w
    return lines + [cur]


def drawing_details(geo, meta):
    p, fx = geo["p"], geo["raw"]["fixing"]
    W, h = p["stack_width"], p["timber_depth"]
    holes = geo["block_holes"]
    svg = Svg(420, 297, "DR-003 Foundation, roof and hold-down")
    sheet_frame(svg, geo, "DR-003", "Foundation, roof and hold-down", "1:20 (B 1:25)", "3 of 4")
    sc = 1 / 20.0
    x0 = geo["xs"][0]
    ox, oy = 35 + (geo["ya"] + geo["anchor"]["flag_r"] + geo["anchor"]["hole"] / 2 + 40) * sc + 4, 50 + geo["top"] * sc
    svg.text(30, 34, "A  Section at a roof bearer (end sticker line), seen from the end", 3, "start", "t b")

    def at_line(k, g, sl):
        b = bbox(sl)
        return b[0] - 1e-6 <= x0 <= b[3] + 1e-6
    draw_view(svg, geo, "end", ox, oy, sc, select=at_line)
    pad = geo["raw"]["stock"]["pad"]
    for sgn in (-1, 1):
        svg.rect(ox + (sgn * geo["yp"] - pad[0] / 2) * sc, oy, pad[0] * sc, pad[2] * sc, "hid")
    an = geo["anchor"]
    fl = geo["raw"]["stock"]["flag"]
    th, zg = math.radians(an["theta_deg"]), an["ground"]
    z_u = zg - an["depth"]                               # flag underside at its centre
    for sgn, ((y1, z1), (y2, z2)) in zip((-1, 1), strap_lines(geo)):
        svg.line(ox + y1 * sc, oy - z1 * sc, ox + y2 * sc, oy - z2 * sc, "strap")
        svg.circle(ox + y2 * sc, oy - z2 * sc, 0.9, "hole")

        def at(r, z):                                    # r: outwards from the eye
            return ox + sgn * (an["eye"][0] + r) * sc, oy - z * sc
        hw, cr, tt = an["hole"] / 2, an["flag_r"], math.tan(th)
        svg.poly([at(cr - hw, zg), at(cr + hw, zg), at(cr + hw, z_u + hw * tt), at(cr - hw, z_u - hw * tt)], "hid")
        corners = [(cr + k * fl[0] / 2 * math.cos(th) - j * fl[2] * math.sin(th),
                    z_u + k * fl[0] / 2 * math.sin(th) + j * fl[2] * math.cos(th))
                   for k, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
        svg.poly([at(r, z) for r, z in corners], "block")
        svg.line(*at(0.0, an["eye"][1]), *at(cr, z_u), "strap")   # the rod, on the strap line
    y_out = geo["ya"] + an["flag_r"] + an["hole"] / 2 + 40
    svg.line(ox - y_out * sc, oy - zg * sc, ox + y_out * sc, oy - zg * sc, "ground")
    svg.text(ox + (geo["ya"] + an["flag_r"]) * sc, oy - (z_u + 120) * sc, "K", 2.6, "middle", "t b")
    svg.dim_v(oy - zg * sc, oy - z_u * sc, ox + y_out * sc, 4, an["depth"], "anchor_depth")
    svg.dim_v(oy - geo["zf"] * sc, oy, ox - geo["ya"] * sc, -4, geo["zf"], "foundation_height")
    svg.dim_v(oy - p["pier_blocks"] * geo["block_h"] * sc, oy, ox - (geo["ya"] - 60) * sc, 0,
              p["pier_blocks"] * geo["block_h"], "pier_height")
    svg.dim_v(oy - geo["z_top"] * sc, oy - geo["zf"] * sc, ox + (geo["ysh"] + 10) * sc, 6,
              mm(geo["z_top"] - geo["zf"]), "stack_drawn")
    svg.dim_v(oy - geo["top"] * sc, oy, ox + (geo["ysh"] + 10) * sc, 13, mm(geo["top"]), "overall_height")
    below = (150 - z_u) * sc                              # dimensions below the anchor flags
    svg.dim_h(ox - geo["yp"] * sc, ox + geo["yp"] * sc, oy, below, mm(2 * geo["yp"]), "pier_centres")
    svg.dim_h(ox - geo["ya"] * sc, ox + geo["ya"] * sc, oy, below + 6, mm(2 * geo["ya"]), "anchor_spacing")
    svg.dim_h(ox + W / 2 * sc, ox + geo["ysh"] * sc, oy - geo["top"] * sc, -3, p["roof_side_overhang"], "roof_side_overhang")
    svg.dim_h(ox - geo["ysh"] * sc, ox + geo["ysh"] * sc, oy - geo["top"] * sc, -9, mm(geo["overall_width"]), "overall_width")
    svg.text(ox - geo["ysh"] * sc, oy - geo["top"] * sc + 3, "slope %.1f deg; seats 45 and 2 x 45" % geo["slope_deg"], 2.4, "start")
    # B roof frame plan, with every screw
    bx, by = 205, 52
    s2 = 0.04
    svg.text(bx, by - 8, "B  Roof frame, plan (sheets removed); one of two, the other mirrored", 3, "start", "t b")
    xr0, ysh = geo["xr0"], geo["ysh"]
    sel = lambda k, g, sl: g in ("P03", "P05") or (g == "P04" and int(k.split(":")[1]) >= geo["n_stops"])  # noqa: E731
    items = []
    for key, gid, cls, sl in all_solids(geo):
        b = bbox(sl)
        if sel(key, gid, sl) and b[3] <= geo["xm"] + 1e-6:
            items.append((b[5], key, b, "treated" if gid == "P03" else "timber"))
    for _, _, b, cls in sorted(items):
        svg.rect(bx + (b[0] - xr0) * s2, by + (ysh - b[4]) * s2, (b[3] - b[0]) * s2, (b[4] - b[1]) * s2, cls)

    def pt_(x, y):
        return bx + (x - xr0) * s2, by + (ysh - y) * s2
    for i in geo["bearer_lines"][:2]:
        x = geo["xs"][i]
        for y in (-W / 2 + h / 2, 0.0, geo["y_high_purlin"]):
            svg.circle(*pt_(x, y), r=1.0)
            svg.circle(*pt_(x, y), r=0.4)
        for y in (geo["y_seat_mid"] + holes[0], geo["y_seat_high"] + holes[0], geo["y_seat_high"] + holes[1]):
            svg.circle(*pt_(x, y), r=0.55)
    for _, _, xx in geo["roof_screws"]:
        for x in xx:
            if x <= geo["xm"]:
                for y in (-W / 2 + h / 2, 0.0, geo["y_high_purlin"]):
                    u, v = pt_(x, y)
                    svg.line(u - 0.5, v - 0.5, u + 0.5, v + 0.5, "hole")
                    svg.line(u - 0.5, v + 0.5, u + 0.5, v - 0.5, "hole")
    svg.rect(bx, by, geo["roof_length"] / 2 * s2, 2 * ysh * s2, "hid")
    svg.dim_h(bx, bx + geo["roof_length"] / 2 * s2, by + 2 * ysh * s2, 5, geo["roof_length"] / 2, "frame_length")
    tx = bx + geo["roof_length"] / 2 * s2 + 3
    for k, t_ in enumerate(("high side", "dashed: sheet", "double o: wide-head screw", "o: 6 x 100 screw", "x: roofing screw", "low side")):
        svg.text(tx, by + 2 + 5 * k if k < 5 else by + 2 * ysh * s2 - 2, t_, 2.4, "start")
    rs_txt = "; ".join("sheet %d: %s" % (n_, ", ".join(fmt(x - (xr0 + (n_ - 1) * geo["raw"]["stock"]["sheet_cover_width"])) for x in xx))
                       for n_, _, xx in geo["roof_screws"])
    ny0 = 140
    notes = [
        "C  Piers: %d hollow concrete blocks %s x %s x %s, cores vertical, long side across the stack, on a compacted free-draining gravel pad %s x %s x %s laid on the clay where the topsoil is stripped, its top above the surrounding ground. All %d pier tops in one plane within 3 mm (T1). No timber touches the ground." % (
            p["pier_blocks"], fmt(geo["block_len"]), fmt(geo["block_w"]), fmt(geo["block_h"]), *[fmt(v) for v in pad], 2 * p["sticker_lines"]),
        "D  Foundation beams P01 rest on the piers, unfixed. A stop (P04) under each beam, marked end towards the pier block and %s mm clear of it, 2 screws 6 x 100 up through holes 1 and 2 into the beam. The pier pushes only on the stop's end face: no screw or timber end takes the sliding force." % fmt(fx["stop_play"]),
        "E  Boards lie directly on the beams; every sticker layer exactly over the beams (FPL: stickers aligned with the crossbeams).",
        "F  Roof bearers P03 (treated 95 x 95) lie on the top sticker layer at sticker lines %s. Seats P04, marked end towards the low side: middle seat and lower high seat 1 screw 6 x 100 through hole 1 into the bearer; upper high seat 1 screw through hole 2." % (
            ", ".join(str(i + 1) for i in geo["bearer_lines"])),
        "G  Purlins P05 flat on the bearer and seats, 1 wide-head screw at each crossing on the purlin and bearer centrelines, its head in a %s x %s recess, always into the bearer: 6 x %s low; 6 x %s middle, through hole 2; 6 x %s high, through hole 3 of both seats (DR-002). %s mm pilots. Frames meet over the middle sticker line." % tuple(
            fmt(v) for v in (fx["wide_head_screw"]["recess_d"], fx["wide_head_screw"]["recess_depth"], fx["wide_head_screw"]["length_low"],
                             fx["wide_head_screw"]["length_mid"], fx["wide_head_screw"]["length_high"], fx["pilot_hole_6mm_screw"])),
        "H  Sheets on the purlins, ribs down the slope, side laps one rib. %d roofing screws per sheet per purlin, in the valleys (where the sheet lies on the purlin), never the rib tops, at these distances from the sheet's edge nearer the roof's first end: %s." % (
            fx["roof_screws_per_sheet_per_purlin"], rs_txt),
        "J  Hold-down: a strap round each bearer end (under the sheet) to the eye of an anchor %s mm outside it, %.1f deg from vertical. Re-tension monthly." % (
            fmt(p["anchor_offset"]), an["theta_deg"]),
        "K  Anchor (step 2, before the pads): hole %s x %s, %s mm clear of the pad; flag %s x %s x %s, underside %s below ground at its centre, falling %s towards the stack so the rod lies on the strap line. Washer and nut under the flag, nut on it; rod %s long. Backfill rammed in 150 mm layers; lock nut and eye nut on top." % (
            fmt(an["hole"]), fmt(an["hole"]), fmt(round(an["hole_inner"] - an["pad_outer"])),
            *[fmt(v) for v in fl], fmt(an["depth"]), fmt(round(an["fall"])), fmt(an["rod_len"])),
        "Screw set-out: EN 1995-1-1 Tables 8.2 and 8.6 (results.md). Screw counts: 6 x 100: %d; wide-head: %d; roofing: %d (materials/bom.csv)." % (
            screw_total(geo, "S6x100"), sum(geo["count"][k] for k in geo["count"] if k.startswith("W6x")) * geo["raw"]["quantity"], screw_total(geo, ROOF_SCREW)),
    ]
    yy = ny0
    for t_ in notes:
        for ln in wrap(t_, 128):
            svg.text(205, yy, ln, 2.4, "start")
            yy += 3.4
        yy += 1.6
    if yy > 240:
        raise SystemExit("DR-003 notes run into the title block")
    svg.dims["screw_count.S6x100"] = str(screw_total(geo, "S6x100"))
    for k in ("low", "mid", "high"):
        svg.dims["screw_count." + wide_item(fx, k)] = str(screw_total(geo, wide_item(fx, k)))
    svg.dims["screw_count.SROOF"] = str(screw_total(geo, ROOF_SCREW))
    svg.dims["strap_count"] = str(2 * len(geo["bearer_lines"]) * geo["raw"]["quantity"])
    svg.dims["anchor_rod_length"] = fmt(an["rod_len"])
    return svg.render(dict(meta, sheet="DR-003"))


def group_boards(boards):
    """Consecutive boards with the same cuts, as (first, last, board)."""
    out = []
    for i, b in enumerate(boards, 1):
        if out and out[-1][2]["pieces"] == b["pieces"]:
            out[-1] = (out[-1][0], i, out[-1][2])
        else:
            out.append((i, i, b))
    return out


def drawing_cutting(geo, meta, plans):
    s = geo["raw"]["stock"]
    svg = Svg(420, 297, "DR-004 Cutting plans")
    sheet_frame(svg, geo, "DR-004", "Cutting plans", "1:40", "4 of 4")
    sc = 0.025
    y = 42
    for mat, key, label in (("TT95", "treated_length", "Treated 95 x 95"), ("T45x95", "timber_length", geo["grade"] + " 45 x 95")):
        boards = plans[mat]
        svg.text(30, y - 6, "%s, stock length %s mm: %d lengths (kerf %s, %s mm trimmed from each end)" % (
            label, fmt(s[key]), len(boards), fmt(s["kerf"]), fmt(s["end_trim"])), 3, "start", "t b")
        for first, last, b in group_boards(boards):
            svg.text(40, y + 2, ("%d" % first) if first == last else "%d-%d" % (first, last), 2.6, "end")
            svg.rect(44, y - 1.2, s[key] * sc, 95 * sc, "part")
            x = 44 + s["end_trim"] * sc
            for ln, pid in b["pieces"]:
                svg.rect(x, y - 1.2, ln * sc, 95 * sc, "treated" if mat == "TT95" else "timber")
                if ln * sc > 6:
                    svg.text(x + ln * sc / 2, y + 1.2, "%s %s" % (pid, fmt(ln)), 1.8)
                x += (ln + s["kerf"]) * sc
            svg.text(44 + s[key] * sc + 3, y + 1.6, "x%d" % (last - first + 1), 2.4, "start")
            y += 7
        y += 12
    svg.text(30, y, "P02: each 1400-type piece is one strip of 45 x 95, ripped into %d stickers %s thick (kerf %s) after cross-cutting." % (
        s["stickers_per_strip"], fmt(geo["p"]["sticker_thickness"]), fmt(s["kerf"])), 2.6, "start")
    svg.text(30, y + 6, "P04 blocks are cut from the 45 x 95 lengths as shown. Treat every cut end of P01 and P03 with preservative before it goes outside.", 2.6, "start")
    return svg.render(dict(meta, sheet="DR-004"))


def drawing_nameplate(geo, meta):
    raw, d, p = geo["raw"], geo["duty"], geo["p"]
    svg = Svg(150, 95, "Nameplate")
    svg.rect(2, 2, 146, 91, "frame")
    svg.text(6, 11, "%s revision %s: timber drying rack" % (raw["id"], raw["revision"]), 4.2, "start", "t b")
    rows = [
        "Applied Commons. Hardware licence CERN-OHL-S-2.0.",
        "Load: green boards on stickers, at most %s mm high," % fmt(p["stack_height"]),
        "  at most %s kg (%s kg/m3 green, %s mm boards)." % (fmt(10 * round(geo["green_load_kg"] / 10.0)),
                                                         fmt(d["green_density_kg_m3"]), fmt(p["board_thickness_max"])),
        "Roof: clear snow deeper than %s mm. Straps on in wind." % fmt(d["snow_clear_depth_mm"]),
        "Anchors proof-tested to %s N. Not a shelter or a climbing frame." % fmt(d["anchor_proof_N"]),
        "Maker: ______________________   Build date: ____________",
        PACK_URL % raw["id"].lower(),
    ]
    for i, r in enumerate(rows):
        svg.text(6, 21 + i * 9, r, 3.4 if i < 6 else 3.0, "start")
    svg.dims["url"] = PACK_URL % raw["id"].lower()
    return svg.render(dict(meta, sheet="nameplate"))


STEPS = [
    ("Piers on gravel pads", {BLOCK_ITEM}, {BLOCK_ITEM}),
    ("Foundation beams with their stops", {BLOCK_ITEM, "P01", "stops"}, {"P01", "stops"}),
    ("First course of boards and its stickers", {BLOCK_ITEM, "P01", "stops", "LOAD:0", "layer0"}, {"layer0"}),
    ("The stack, stickers over the beams", {BLOCK_ITEM, "P01", "stops", "LOAD", "P02"}, {"P02"}),
    ("Roof frames: bearers, seats, purlins", {BLOCK_ITEM, "P01", "stops", "LOAD", "P02", "P03", "seats", "P05"},
     {"P03", "seats", "P05"}),
    ("Roof sheets; then the straps", None, {SHEET_ITEM}),
]


def _expand(geo, names):
    if names is None:
        return None
    out = set()
    for nm in names:
        if nm == "stops":
            out |= {"P04:%d" % i for i in range(geo["n_stops"])}
        elif nm == "seats":
            out |= {"P04:%d" % i for i in range(geo["n_stops"], len(geo["parts"][3]["solids"]))}
        elif nm == "layer0":
            out |= {"P02:%d" % i for i, k in enumerate(geo["sticker_layer"]) if k == 0}
        else:
            out.add(nm)
    return out


def step_figure(geo, meta, i):
    title, only, new = STEPS[i]
    svg = Svg(160, 120, "Step %d: %s" % (i + 1, title))
    svg.text(5, 8, "Step %d: %s" % (i + 1, title), 4, "start", "t b")
    svg.text(5, 115, "New parts shaded orange. %s revision %s, DRAFT." % (geo["raw"]["id"], geo["raw"]["revision"]), 3, "start")
    sc, ox, oy = iso_fit(geo, 10, 14, 140, 92)
    draw_iso(svg, geo, ox, oy, sc, only=_expand(geo, only), new=_expand(geo, new))
    return svg.render(dict(meta, figure="step-%d" % (i + 1)))


# ---------------------------------------------------------------------- CAD

def cad_solids(geo):
    out = [(pt["id"], sl) for pt in geo["parts"] for sl in pt["solids"]]
    out += [(b["id"], sl) for b in geo["bought"] for sl in b["solids"]]
    return out


def stl(geo):
    out = ["solid ac_bp_dr"]
    for _, sl in cad_solids(geo):
        for f, n in _faces(sl):
            for k in range(1, len(f) - 1):
                out.append("facet normal %.4f %.4f %.4f" % n)
                out.append("outer loop")
                for v in (f[0], f[k], f[k + 1]):
                    out.append("vertex %.1f %.1f %.1f" % v)
                out.append("endloop")
                out.append("endfacet")
    out.append("endsolid ac_bp_dr")
    return "\n".join(out) + "\n"


def scad(geo):
    p = geo["p"]
    lines = ["// SPDX-License-Identifier: CERN-OHL-S-2.0",
             "// %s revision %s: %s. Generated by tools/build.py from design/parameters.json." % (
                 geo["raw"]["id"], geo["raw"]["revision"], geo["raw"]["title"]),
             "// One rack without its load of boards. A variant becomes part of the pack only through",
             "// design/parameters.json and a rebuild, which also updates the drawings, cut list, BOM and instructions.",
             "L = %s; W = %s; Hs = %s; n = %s;   // stack length, width, height; sticker lines" % (
                 fmt(p["stack_length"]), fmt(p["stack_width"]), fmt(p["stack_height"]), fmt(p["sticker_lines"])),
             "module px(a0, a1, pts) { translate([a0, 0, 0]) rotate([90, 0, 90]) linear_extrude(a1 - a0) polygon(pts); }",
             "module py(a0, a1, pts) { translate([0, a1, 0]) rotate([90, 0, 0]) linear_extrude(a1 - a0) polygon(pts); }"]
    colours = {"P01": "OliveDrab", "P02": "Wheat", "P03": "Tan", "P04": "BurlyWood", "P05": "Tan",
               SHEET_ITEM: "LightSteelBlue", BLOCK_ITEM: "Gray"}
    last = None
    for gid, sl in cad_solids(geo):
        if gid != last:
            lines.append("// %s" % gid)
            last = gid
        pts = ", ".join("[%.1f, %.1f]" % q for q in sl["poly"])
        lines.append('color("%s") p%s(%.1f, %.1f, [%s]);' % (colours[gid], sl["axis"], sl["a0"], sl["a1"], pts))
    return "\n".join(lines) + "\n"


def okh(geo):
    raw = geo["raw"]
    return "\n".join([
        "# Open Know-How manifest (Internet of Production Alliance OKH v1 fields). Generated by tools/build.py.",
        'okhv: "1.0"',
        'name: "%s"' % raw["title"],
        'version: "%s"' % raw["revision"],
        "license:",
        "  hardware: CERN-OHL-S-2.0",
        "  documentation: CC-BY-SA-4.0",
        'licensor: "Applied Commons"',
        "documentation-language: en",
        'function: "Outdoor air-drying stack for locally sawn boards: a raised foundation on concrete piers, '
        'stickers, and a sloped steel roof held down by straps to ground anchors. Holds up to %s kg of green boards."'
        % fmt(10 * round(geo["green_load_kg"] / 10.0)),
        "bom: materials/bom.csv",
        "manufacturing-instructions: construction/instructions.md",
        "user-manual: operation/operating-guide.md",
        "standard-compliance:",
        "  - ac-build-pack-docs",
        'development-stage: "draft, not build-ready"',
        "",
    ])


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
    st = res["stability"]
    lo = res["loads"]
    lines = ["# Calculation results: %s revision %s (one rack)" % (geo["raw"]["id"], geo["raw"]["revision"]), "",
             "Generated by tools/build.py with engineering/calculations/calc.py. Digital checks only:",
             "they predict, they do not prove. Physical tests are in commissioning/acceptance-tests.md.", "",
             "## Loads (characteristic)", "",
             "| Load | Value |", "|---|---:|",
             "| Green stack, %s mm boards at %s kg/m3, %s mm high | %.1f kN (%.0f kg) |" % (
                 fmt(geo["p"]["board_thickness_max"]), fmt(geo["duty"]["green_density_kg_m3"]), fmt(geo["p"]["stack_height"]),
                 lo["stack_green_kN"], lo["stack_green_kN"] * 1000 / 9.81),
             "| Dried stack for stability, %s mm boards at %s kg/m3 | %.1f kN (%.0f kg) |" % (
                 fmt(geo["p"]["board_thickness_typical"]), fmt(geo["duty"]["dry_density_min_kg_m3"]),
                 lo["stack_dry_kN"], lo["stack_dry_kN"] * 1000 / 9.81),
             "| Roof self-weight | %.2f kN |" % lo["roof_kN"],
             "| Foundation beams and stops | %.2f kN |" % lo["found_kN"],
             "| Snow on the roof, %.2f kN/m2 on %.2f m2 | %.1f kN |" % (lo["snow_roof_kN_m2"], lo["roof_area_m2"], lo["snow_kN"]),
             "| Peak velocity pressure q_p at %.1f m | %.0f Pa |" % (lo["z_wind_m"], lo["qp_Pa"]),
             "| Wind uplift on the roof (c_p,net %s) | %.1f kN |" % (fmt(geo["duty"]["wind_uplift_cp_net"]), lo["uplift_kN"]),
             "| Wind across the stack (c_f %s on %.2f m2) | %.1f kN |" % (fmt(geo["duty"]["wind_force_cf_stack"]), lo["side_area_m2"], lo["side_kN"]),
             "",
             "| Check | What | Design action | Resistance | Unit | Utilisation | Result | Note |",
             "|---|---|---:|---:|---|---:|---|---|"]
    for c in res["checks"]:
        lines.append("| %s | %s | %.2f | %.2f | %s | %.2f | %s | %s |" % (
            c["id"], c["title"], c["action"], c["resistance"], c["unit"], c["utilisation"],
            "pass" if c["pass"] else "**FAIL**", c["notes"]))
    lines += ["", "## Stability", "",
              "Wind across the stack tips the dried, roofed stack about the outer edge of the leeward piers (%.0f mm from the centreline): overturning %.2f kNm (design), restoring %.2f kNm (design)." % (
                  geo["tip_lever"], st["overturning_kNm"], st["restoring_kNm"]),
              "The roof is anchored to the ground, so its uplift does not lift the stack. Held by weight alone instead, the roof would need about %.0f kg of ballast on it, which is why it is strapped down." % st["ballast_kg"],
              "", "## Predictions to check in commissioning", ""]
    for k, v in sorted(res["predictions"].items()):
        lines.append("- %s: %.2f" % (k.replace("_", " "), v))
    lines += ["", "## Timber grade", "",
              "The checks above use %s (EN 338). With %s values the largest utilisation is %.2f (check %s). Ungraded timber has no strength class and is not covered by either." % (
                  res["grade"], res["sensitivity"]["grade"], res["sensitivity"]["max_util"], res["sensitivity"]["governing"])]
    lines += ["", "## Screw set-out (EN 1995-1-1 8.7.1 with Table 8.2, predrilled; axial: Table 8.6)", "",
              "Every fastener in every member it passes, for the directions of lateral force it carries. "
              "Laterally loaded screws of d <= 6 mm take the nail values of Table 8.2 (8.7.1). "
              "tools/build.py refuses to build if any distance is short.", "",
              "Uplift is carried only by the wide-head screws, each from its purlin into the 95 mm bearer: Table 8.6 is met there (SETOUT-AXIAL checks). The seats are clamped between and carry no tension; their 6 x 100 screws hold them in place.", "",
              "| Joint | Member | d (mm) | Force | Distance | Actual (mm) | Required (mm) | Result |",
              "|---|---|---:|---|---|---:|---:|---|"]
    for r in geo["setout"]:
        for name, actual, req in r["items"]:
            lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                r["joint"], r["member"], fmt(r["d"]), r["force"], name, fmt(round(actual, 1)), fmt(round(req, 1)),
                "pass" if actual >= req - 1e-9 else "**FAIL**"))
    lines += ["", "Roofing screws (x from the sheet edge nearer the roof's first end): " + "; ".join(
        "sheet %d: %s" % (n_, ", ".join(fmt(x - geo["xr0"] - (n_ - 1) * geo["raw"]["stock"]["sheet_cover_width"]) for x in xx))
        for n_, _, xx in geo["roof_screws"]) + "."]
    lines += ["", "## Screw capacities", ""]
    for name, s in sorted(res["screws"].items()):
        if s.get("FvRd"):
            lines.append("- %s: F_v,Rd %.0f N per shear plane (mode %s)" % (name, s["FvRd"], s["mode"]))
        else:
            if s.get("FheadRd"):
                lines.append("- %s: head pull-through F_head,Rd %.0f N" % (name, s["FheadRd"]))
            lines.append("- %s: withdrawal over %.0f mm of thread, F_ax,Rd %.0f N" % (name, s["lef"], s["FaxRd"]))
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
        '<figure>%s<figcaption>%s</figcaption></figure>' % (strip_xml(files[p]), html.escape(p)) for p in DRAWINGS))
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
    spec = importlib.util.spec_from_file_location("ac_dr_calc", os.path.join(pack, "engineering", "calculations", "calc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def drying_days(days_25, thickness):
    """FPL-GTR-117 rule of thumb: drying time grows with thickness to the power 1.5."""
    return days_25 * (thickness / 25.0) ** 1.5


def context(geo, res, cuts, bom_rows, bsum, plans):
    p, raw, d, fx, s = geo["p"], geo["raw"], geo["duty"], geo["raw"]["fixing"], geo["raw"]["stock"]
    st, lo = res["stability"], res["loads"]
    W = p["stack_width"]
    part = {r["part"]: r for r in cuts}
    bags, pad_vol = gravel_bags(geo)
    ctx = {
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"], "quantity": raw["quantity"],
        "stack_length": fmt(p["stack_length"]), "stack_width": fmt(W), "stack_height": fmt(p["stack_height"]),
        "sticker_lines": p["sticker_lines"], "sticker_spacing": fmt(round(geo["sticker_spacing"], 1)),
        "sticker_t": fmt(p["sticker_thickness"]), "board_typ": fmt(p["board_thickness_typical"]),
        "board_max": fmt(p["board_thickness_max"]), "n_courses": geo["n_courses"],
        "pier_inset": fmt(p["pier_inset"]), "pier_centres": fmt(mm(2 * geo["yp"])), "pier_blocks": p["pier_blocks"],
        "n_piers": 2 * p["sticker_lines"], "n_blocks": 2 * p["sticker_lines"] * p["pier_blocks"],
        "block": "%s x %s x %s" % (fmt(geo["block_len"]), fmt(geo["block_w"]), fmt(geo["block_h"])),
        "pad": "%s x %s x %s" % tuple(fmt(v) for v in s["pad"]), "gravel_bags": bags,
        "zf": fmt(geo["zf"]), "z_top": fmt(mm(geo["z_top"])), "top": fmt(mm(geo["top"])),
        "stack_drawn": fmt(mm(geo["z_top"] - geo["zf"])),
        "roof_length": fmt(geo["roof_length"]), "end_overhang": fmt(geo["end_overhang"]),
        "side_overhang": fmt(p["roof_side_overhang"]), "overall_width": fmt(mm(geo["overall_width"])),
        "slope": "%.1f" % geo["slope_deg"], "n_sheets": geo["n_sheets"], "sheet_len": fmt(geo["sheet_len"]),
        "sheet_cover": fmt(s["sheet_cover_width"]), "frame_length": fmt(geo["roof_length"] / 2),
        "bearer_lines": ", ".join(str(i + 1) for i in geo["bearer_lines"]),
        "bearer_proj": fmt(p["bearer_end_projection"]), "anchor_offset": fmt(p["anchor_offset"]),
        "anchor_spacing": fmt(mm(2 * geo["ya"])), "n_straps": 2 * len(geo["bearer_lines"]) * raw["quantity"],
        "stop_play": fmt(fx["stop_play"]), "stop_from_end": fmt(mm(W / 2 - (geo["yp"] - geo["block_len"] / 2 - fx["stop_play"]))),
        "n_stops": geo["n_stops"], "n_seats": len(geo["parts"][3]["solids"]) - geo["n_stops"],
        "hole1": fmt(geo["block_holes"][0]), "hole2": fmt(geo["block_holes"][1]), "hole3": fmt(geo["block_holes"][2]),
        "seat_mid_from_end": fmt(mm(geo["y_seat_mid"] + W / 2 + geo["proj"])),
        "seat_high_from_end": fmt(mm(geo["y_seat_high"] + W / 2 + geo["proj"])),
        "pilot6": fmt(fx["pilot_hole_6mm_screw"]),
        "w_low": fmt(fx["wide_head_screw"]["length_low"]), "w_mid": fmt(fx["wide_head_screw"]["length_mid"]), "w_high": fmt(fx["wide_head_screw"]["length_high"]),
        "recess": "%s mm wide and %s mm deep" % (fmt(fx["wide_head_screw"]["recess_d"]), fmt(fx["wide_head_screw"]["recess_depth"])),
        "n_wide": 3 * len(geo["bearer_lines"]) * fx["screws_per_crossing"] * raw["quantity"],
        "purlin_pilot1": fmt(geo["xs"][geo["bearer_lines"][0]] - geo["xr0"]), "purlin_pilot2": fmt(geo["xs"][geo["bearer_lines"][1]] - geo["xr0"]),
        "bearer_pilots": ", ".join(fmt(W / 2 + geo["proj"] + v) for v in (-geo["y_high_purlin"], 0.0)) + " and " + fmt(W / 2 + geo["proj"] + geo["y_high_purlin"]),
        "util": {c["id"]: "%.2f" % c["utilisation"] for c in res["checks"]}, "roof_screws_per": fx["roof_screws_per_sheet_per_purlin"],
        "n_s6x100": screw_total(geo, "S6x100"), "n_sroof": screw_total(geo, ROOF_SCREW),
        "n_boards_t": len(plans["T45x95"]), "n_boards_tt": len(plans["TT95"]),
        "timber_length": fmt(s["timber_length"]), "treated_length": fmt(s["treated_length"]),
        "rack_mass": fmt(10 * round(geo["rack_mass_kg"] / 10.0)), "block_mass": fmt(round(geo["block_mass_kg"])),
        "roof_mass": fmt(round(geo["roof_mass_kg"])),
        "green_kg": fmt(10 * round(geo["green_load_kg"] / 10.0)),
        "dry_kg": fmt(10 * round(lo["stack_dry_kN"] * 1000 / 9.81 / 10.0)),
        "volume_typ": "%.1f" % (geo["stack_volume_m3"] * p["board_thickness_typical"] / geo["pitch"]),
        "green_density": fmt(d["green_density_kg_m3"]), "dry_density": fmt(d["dry_density_min_kg_m3"]),
        "sk": "%.2f" % d["snow_ground_kN_m2"], "s_roof": "%.2f" % lo["snow_roof_kN_m2"],
        "vb": fmt(d["basic_wind_velocity_m_s"]), "terrain": d["terrain_category"], "qp": "%.0f" % lo["qp_Pa"],
        "cp_up": fmt(d["wind_uplift_cp_net"]), "cf": fmt(d["wind_force_cf_stack"]),
        "snow_clear": fmt(d["snow_clear_depth_mm"]), "strap_lc": fmt(d["strap_LC_daN"]),
        "anchor_proof": fmt(d["anchor_proof_N"]), "anchor_proof_kg": fmt(round(d["anchor_proof_N"] / 9.81)),
        "anchor_depth": fmt(geo["anchor"]["depth"]), "anchor_hole": fmt(geo["anchor"]["hole"]),
        "flag": "%s x %s x %s" % tuple(fmt(v) for v in s["flag"]), "flag_mass": fmt(s["flag_mass_kg"]),
        "flag_hole": fmt(fx["flag_hole"]), "rod_len": fmt(geo["anchor"]["rod_len"]),
        "anchor_fall": fmt(round(geo["anchor"]["fall"])), "strap_angle": "%.1f" % geo["anchor"]["theta_deg"],
        "hole_clear": fmt(round(geo["anchor"]["hole_inner"] - geo["anchor"]["pad_outer"])),
        "flag_out": fmt(round(geo["anchor"]["flag_r"])),
        "anchor_hold_kN": "%.1f" % (res["predictions"]["anchor_lower_bound_N"] / 1000),
        "backfill_kN": fmt(d["backfill_unit_weight_kN_m3"]),
        "pretension": fmt(d["strap_pretension_N"]), "soil_kpa": fmt(d["soil_bearing_design_kPa"]),
        "strap_force": "%.0f" % res["predictions"]["strap_design_force_N"],
        "ballast_kg": "%.0f" % st["ballast_kg"], "tip_lever": fmt(mm(geo["tip_lever"])),
        "service_class": d["service_class"],
        "pred_beam": "%.1f" % res["predictions"]["foundation_beam_deflection_mm"],
        "pier_load": "%.1f" % res["predictions"]["pier_load_kN"],
        "grade": res["grade"], "alt_grade": res["sensitivity"]["grade"],
        "alt_util": "%.2f" % res["sensitivity"]["max_util"],
        "max_util": "%.2f" % max(c["utilisation"] for c in res["checks"]),
        "max_util_id": max(res["checks"], key=lambda c: c["utilisation"])["id"],
        "calc_result": "all strength, stiffness and stability checks pass" if res["all_pass"] else "A CHECK FAILS",
        "cost_line": summary_line(bsum), "known_total": money(bsum["known_total_eur"]),
        "unknown_items": ", ".join(bsum["unknown_items"]) or "none", "price_date": bsum["price_date"],
        "cut_table": md_table(cuts, CUT_FIELDS),
        "days25_summer": fmt(60), "days25_winter": fmt(120),
        "days50_summer": fmt(10 * round(drying_days(60, 50) / 10.0)),
        "days50_winter": fmt(10 * round(drying_days(120, 50) / 10.0)),
        "days_max_summer": fmt(10 * round(drying_days(60, p["board_thickness_max"]) / 10.0)),
        "url": PACK_URL % raw["id"].lower(),
    }
    for cid, u in ctx.pop("util").items():
        ctx["u." + cid.replace("-", "_")] = u
    for pid, r in part.items():
        ctx[pid + ".length"] = r["length_mm"]
        ctx[pid + ".width"] = r["width_mm"]
        ctx[pid + ".thickness"] = r["thickness_mm"]
        ctx[pid + ".qty"] = r["qty"]
    return ctx


TESTS = ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]


def test_record(ctx):
    rows = [{"test": t_, "date": "", "tester": "", "revision": ctx["revision"], "as_built_changes": "",
             "measured": "", "predicted_or_limit": "", "result": "", "notes": ""} for t_ in TESTS]
    pred = {"T1": "all pier tops in one plane within 3 mm",
            "T2": "no beam end off its piers; stops clear of the blocks by about %s mm" % ctx["stop_play"],
            "T3": "stickers in each line within 10 mm of plumb over the beam",
            "T4": "each anchor holds %s N for 1 min, moves <= 10 mm" % ctx["anchor_proof"],
            "T5": "no daylight under any bearer end with the straps tight; no leak onto the top course",
            "T6": "pier tops settle <= 5 mm after loading (calc. beam deflection %s mm)" % ctx["pred_beam"],
            "T7": "sample boards' starting moisture recorded (oven method)"}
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
        "schema": "ac-pack-manifest/0.1", "engineering_data": "ac-engineering-data/1",
        "id": raw["id"], "revision": raw["revision"], "title": raw["title"],
        "variant": dict(sorted(dict(geo["p"], quantity=raw["quantity"], length=geo["overall_length"],
                                    width=mm(geo["overall_width"]), height=mm(geo["overall_height"])).items())),
        "parameters_sha256_12": geo["param_hash"],
        "standards": ["ac-build-pack-docs"],
        "library_items": ["PROC08"],
        "library_items_note": "implements the conditioning (air-drying) step of PROC08 only, giving MAT12 from MAT11; "
                              "sawing is X001. No AC item is an air-drying stack: X002 is a kiln (not implemented), "
                              "K009 a grain rack. Uses W030 for moisture checks.",
        "graph": {"design": raw["id"].lower(), "need": "local-make-and-repair", "capabilities": ["ws-woodworking"],
                  "implementation": "proposed: air-drying locally sawn boards at the proving ground (stage: Workshop)",
                  "related_library_records": ["CAP04", "PROC08", "MAT11", "MAT12", "X001", "X002", "W030", "ENT07", "LEAD06"]},
        "selected_source": {"route": "invent", "basis": "open-design screen G-01 (research/G-01-adopt-screen.md); "
                                                         "practice values from USDA FPL-GTR-117 (public domain)",
                            "upstream_revision": None, "see": "sources/selection.md"},
        "status": {
            "release": "draft",
            "build_ready": False,
            "package_maturity": {"claimed_by_author": 3, "granted": None,
                                 "note": "the author may not grant maturity; the release gate and an independent review do"},
            "blockers": [
                "no physical test evidence (evidence/README.md)",
            ] + (["no independent review of this revision (engineering/review.md)"] if re.search(
                r"^## Reviews\s+None yet", read(pack, "engineering/review.md"), re.M) else []) + (["prices unknown for: %s" % ", ".join(bsum["unknown_items"])] if bsum["unknown_items"] else []),
        },
        "deliverables": {
            "design_basis": "design-basis.md",
            "drawings": [q for q in DRAWINGS if not q.endswith("nameplate.svg")],
            "nameplate": "design/drawings/nameplate.svg",
            "cad": ["design/cad/drying-rack.scad", "design/cad/drying-rack.stl"],
            "okh": "okh.yml",
            "schematics": {"applicable": False, "rationale": "no electrical, hydraulic or pneumatic parts"},
            "bom": "materials/bom.csv", "cut_list": "materials/cut-list.csv", "stock_plan": "materials/stock-plan.csv",
            "costs": "materials/prices.csv", "procurement": "materials/procurement.md", "tooling": "materials/tools.csv",
            "instructions": "construction/instructions.md",
            "calculations": ["engineering/calculations/calc.py", "engineering/calculations/results.md"],
            "risk_assessment": "engineering/risk-assessment.md", "review": "engineering/review.md",
            "commissioning": ["commissioning/acceptance-tests.md", "commissioning/test-record.csv"],
            "operation": ["operation/operating-guide.md", "operation/maintenance.md"],
            "economics": "economics/productive-economics.md",
            "offline": "pack.html",
        },
        "calculations": {"strength_and_stiffness_pass": res["strength_pass"],
                         "stability_pass": all(c["pass"] for c in res["checks"] if c["id"].startswith(("TIP", "SLIDE"))),
                         "stability_basis": "dried stack, design wind across, roof anchored to the ground; factors 1.5 / 0.9"},
        "cost": bsum,
        "safety_constraints": [
            "not a shelter, store for people or climbing frame",
            "roof straps and anchors on whenever the roof is on; clear deep snow (operating-guide.md)",
            "TT95 for P01 and P03 only with a certificate stating C18 or better and use class 3 treatment",
            "a roof sheet only with its maker's table covering the design snow and uplift (procurement.md)",
            "load and unload from the top course down; never pull boards from low in the stack",
            "AI-generated calculations; no AI certification of safety",
        ],
        "dependencies": [],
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
    geo["setout"], geo["roof_screws"] = setout(geo)
    bad = [r for r in geo["setout"] if not r["pass"]]
    if bad:
        raise SystemExit("screw set-out fails EN 1995-1-1 Table 8.2: %s" % "; ".join(
            "%s in %s" % (r["joint"], r["member"]) for r in bad))
    res = load_calc(pack).run(geo)
    geo["grade"] = res["grade"]
    geo["green_load_kg"] = res["loads"]["stack_green_kN"] * 1000 / 9.81
    prices = read_csv(os.path.join(pack, "materials", "prices.csv"))
    cuts = cut_list(geo)
    stock_rows, plans = stock_plan(geo)
    bom_rows, bsum = bom(geo, prices, plans)
    meta = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"]}
    files = {}
    files["materials/cut-list.csv"] = write_csv(None, cuts, CUT_FIELDS)
    files["materials/stock-plan.csv"] = write_csv(None, stock_rows, ["stock", "board", "stock_length_mm", "cuts",
                                                                     "used_mm", "end_trim_mm", "offcut_mm"])
    files["materials/bom.csv"] = write_csv(None, bom_rows, BOM_FIELDS)
    files[DRAWINGS[0]] = drawing_ga(geo, meta)
    files[DRAWINGS[1]] = drawing_parts(geo, meta)
    files[DRAWINGS[2]] = drawing_details(geo, meta)
    files[DRAWINGS[3]] = drawing_cutting(geo, meta, plans)
    files[DRAWINGS[4]] = drawing_nameplate(geo, meta)
    for i in range(N_STEPS):
        files["construction/figures/step-%d.svg" % (i + 1)] = step_figure(geo, meta, i)
    files["design/cad/drying-rack.stl"] = stl(geo)
    files["design/cad/drying-rack.scad"] = scad(geo)
    files["okh.yml"] = okh(geo)
    rj = {"pack": raw["id"], "revision": raw["revision"], "parameters_sha256_12": geo["param_hash"],
          "rack_mass_kg": round(geo["rack_mass_kg"], 2), "all_pass": res["all_pass"], "strength_pass": res["strength_pass"],
          "checks": [dict(c, action=round(c["action"], 3), resistance=round(c["resistance"], 3),
                          utilisation=round(c["utilisation"], 3)) for c in res["checks"]],
          "loads": {k: round(v, 3) for k, v in res["loads"].items()},
          "predictions": {k: round(v, 3) for k, v in res["predictions"].items()},
          "stability": {k: round(v, 2) for k, v in res["stability"].items()},
          "screws": {k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                     for k, v in res["screws"].items()},
          "grade": res["grade"], "sensitivity": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["sensitivity"].items()},
          "assumptions": res["assumptions"]}
    files["engineering/calculations/results.json"] = json.dumps(rj, indent=2, sort_keys=True) + "\n"
    files["engineering/calculations/results.md"] = results_md(geo, res)
    ctx = context(geo, res, cuts, bom_rows, bsum, plans)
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
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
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
