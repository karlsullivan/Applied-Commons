#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the construction step figures.

    python3 tools/figures.py [PACK_DIR]

Writes construction/figures/step-1.svg ... step-12.svg, one for each step of construction/instructions.md.
Steps that put parts together are drawn with tools/model.py (the pack model tool) at the scale of the whole
vise. Steps that cut, mark or drill a part are dimensioned details. Their sizes come from design/parameters.json,
materials/stock-plan.csv and the few constants below, so the figures follow a change of dimension.
Python 3.8+ standard library only.
"""
import csv
import html
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402  (tools/model.py)

LAMINATION_SCREW_X = (75, 225)   # each side of the chop's centre (instructions, step 2)
LAMINATION_SCREW_Z = (20, 75)    # up from the chop's bottom edge
LAMINATION_SCREW = 70
BASE_SCREW_HOLE = 5.5
PILOT = 3
TIMBER, PLY, STEEL, CUT, NEW = "#f1e4c8", "#e9dcae", "#d3d7db", "#fbe1dc", "#c00000"

# step: (caption, the Drawing line of construction/instructions.md), kind, model part ids, model points
STEPS = [
    ("The timber, plywood and rod and their cuts, from the stock plan", "cut", None, None),
    ("The screw positions on a chop's outer face, and a chop seen from its end", "laminate", None, None),
    ("The rear chop's back face, with the rod centres", "mark", None, None),
    ("The housings in the back face, seen from behind and from above", "housing", None, None),
    ("A section through a rod centre: housing, counterbore and rod hole", "counterbore", None, None),
    ("The two chops clamped jaw to jaw and drilled through from the counterbores", "holes", None, None),
    ("The base from above, with its bolt and screw holes", "base", None, None),
    ("The rear chop on the base, screwed from below", "model", ["base", "rear-jaw", "rear-back"], ["jaw-top"]),
    ("A handwheel from above and in section, with its nut set in", "wheel", None, None),
    ("An anchor locked on its rod and seated in the rear chop", "model",
     ["base", "rear-jaw", "rear-back", "plate", "rod", "nut-inner", "nut-outer"], ["rod-axis"]),
    ("The front chop, washers, handwheels and acorn nuts fitted", "model",
     ["base", "rear-jaw", "rear-back", "plate", "rod", "nut-inner", "nut-outer", "front-jaw", "front-outer",
      "washer", "wheel-nut", "wheel", "acorn"], ["stop"]),
    ("The vise bolted to the bench top, its base flush with the bench's front edge", "model", None,
     ["bolt", "edge-load"]),
]


def plain(node):
    if isinstance(node, dict):
        if "value" in node and not isinstance(node["value"], dict):
            return node["value"]
        return {k: plain(x) for k, x in node.items()}
    return node


def n_(x):
    return ("%.1f" % x).rstrip("0").rstrip(".")


def e_(s):
    return html.escape(str(s), quote=False)


class Sheet:
    """An A3 detail sheet, millimetres on the paper."""

    def __init__(self, n, caption):
        self.n, self.caption, self.body = n, caption, []

    def add(self, s):
        self.body.append(s)

    def line(self, x1, y1, x2, y2, w=0.3, color="#111", dash=None):
        self.add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>' % (
            n_(x1), n_(y1), n_(x2), n_(y2), color, w, ' stroke-dasharray="%s"' % dash if dash else ""))

    def rect(self, x, y, w, h, fill="none", stroke="#111", sw=0.3, dash=None):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
            n_(x), n_(y), n_(w), n_(h), fill, stroke, sw, ' stroke-dasharray="%s"' % dash if dash else ""))

    def circle(self, cx, cy, r, fill="none", stroke="#111", sw=0.3):
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (
            n_(cx), n_(cy), n_(r), fill, stroke, sw))

    def poly(self, pts, fill="none", stroke="#111", sw=0.3):
        self.add('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (
            " ".join("%s,%s" % (n_(x), n_(y)) for x, y in pts), fill, stroke, sw))

    def text(self, x, y, s, size=3.0, anchor="start", bold=False, color="#111", rotate=False):
        self.add('<text x="%s" y="%s" font-size="%s" text-anchor="%s"%s%s%s>%s</text>' % (
            n_(x), n_(y), size, anchor, ' font-weight="bold"' if bold else "",
            ' fill="%s"' % color if color != "#111" else "",
            ' transform="rotate(-90 %s %s)"' % (n_(x), n_(y)) if rotate else "", e_(s)))

    def cross(self, x, y, r=3, color=NEW):
        self.line(x - r, y, x + r, y, 0.35, color)
        self.line(x, y - r, x, y + r, 0.35, color)

    def dim(self, x1, y1, x2, y2, label, off=8):
        """A dimension between two points: horizontal when y1 == y2, else vertical; drawn `off` away."""
        if abs(y1 - y2) < 1e-9:
            y = y1 + off
            self.line(x1, y1, x1, y + math.copysign(1.5, off), 0.18)
            self.line(x2, y2, x2, y + math.copysign(1.5, off), 0.18)
            self.line(x1, y, x2, y, 0.18)
            for x in (x1, x2):
                self.line(x - 1, y + 1, x + 1, y - 1, 0.35)
            self.text((x1 + x2) / 2, y - 1, label, 2.6, "middle")
        else:
            x = x1 + off
            self.line(x1, y1, x + math.copysign(1.5, off), y1, 0.18)
            self.line(x2, y2, x + math.copysign(1.5, off), y2, 0.18)
            self.line(x, y1, x, y2, 0.18)
            for y in (y1, y2):
                self.line(x - 1, y + 1, x + 1, y - 1, 0.35)
            self.text(x - 1, (y1 + y2) / 2, label, 2.6, "middle", rotate=True)

    def render(self, pid, rev, title, total):
        head = "Step %d: %s" % (self.n, self.caption)
        notes = [(title, ' font-weight="bold" font-size="4"'),
                 ("%s revision %s: construction step %d of %d" % (pid, rev, self.n, total), ""),
                 ("Scales as marked, on A3. Dimensions in millimetres.", ""),
                 ("Drawn by tools/figures.py from design/parameters.json. Do not scale: use the dimensions.", ""),
                 (model.STATUS, "")]
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" width="420mm" height="297mm" '
               'font-family="sans-serif" font-size="3.2">', "<title>%s</title>" % e_(head),
               '<rect x="5" y="5" width="410" height="287" fill="#fff" stroke="#000" stroke-width="0.35"/>',
               '<text x="15" y="18" font-size="5" font-weight="bold">%s</text>' % e_(head)]
        out += self.body
        out += ['<text x="212" y="%s"%s>%s</text>' % (n_(264 + i * 5.2), a, e_(t)) for i, (t, a) in enumerate(notes)]
        return "\n".join(out + ["</svg>"]) + "\n"


def cut_sheet(s, pack, v):
    """The stock plan's lengths, drawn at 1:10 with the parts cut from them."""
    def rows(p):
        with open(os.path.join(pack, p), encoding="utf-8") as f:
            return list(csv.DictReader(f))
    names = {r["item"]: r["description"] for r in rows("materials/bom.csv")}
    width = {}
    for r in rows("materials/cut-list.csv"):
        width[r["part"]] = float(r["width_mm"] or 0)
    y = 40
    for r in rows("materials/stock-plan.csv"):
        L = float(r["stock_length_mm"])
        pieces = [(m.group(1), float(m.group(2)), float(m.group(3)) if m.group(3) else width.get(m.group(1), 0))
                  for m in re.finditer(r"(P\d+) (\d+(?:\.\d+)?)(?: x (\d+(?:\.\d+)?))?", r["cuts"])]
        strip = re.search(r"strip (\d+) wide", r["cuts"])
        hh = max([float(strip.group(1)) if strip else 0] + [w for _, _, w in pieces]) / 10
        hh = max(hh, 3)
        s.text(20, y, "%s: %s, %s mm long" % (r["stock"], names.get(r["stock"], ""), n_(L))
               + (", a strip %s wide across the sheet" % strip.group(1) if strip else ""), 3.0, bold=True)
        top = y + 4
        s.rect(20, top, L / 10, hh, PLY if r["stock"].startswith("PLY") else (STEEL if r["stock"].startswith("ROD") else TIMBER))
        x = 20 + float(r["end_trim_mm"] or 0) / 10
        for j, (pid, ln, w) in enumerate(pieces):
            ph = max(w / 10, 3)
            s.rect(x, top, ln / 10, ph, CUT, NEW, 0.35)
            s.text(x + ln / 20, top + hh + 4.5 + 3.5 * (j % 2), "%s %s" % (pid, n_(ln) + (" x %s" % n_(w) if r["stock"].startswith("PLY") else "")),
                   2.6, "middle")
            x += (ln + 3) / 10
        s.text(20 + L / 10 + 4, top + hh / 2 + 1, "offcut %s" % r["offcut_mm"], 2.6)
        s.text(20, top + hh + 13, "Used %s of %s; cuts shaded; saw kerf 3." % (r["used_mm"], n_(L)), 2.6)
        y = top + hh + 28
    s.text(20, y, "Scale 1:10. The four laminae are cut with a stop block so that all four match.", 2.8)
    s.text(20, y + 5, "Rod: class 8.8 only (marked on the end). File a chamfer on each cut end; keep the offcut for step 9.", 2.8)


def laminate_sheet(s, v):
    c = v["controlled"]
    L, H, T = c["chop_length"], c["chop_height"], c["lamina_thickness"]
    x0, y0, k = 30, 45, 0.5
    s.text(x0, y0 - 14, "Outer face of a chop, 1:2: P02 on the front chop, P03 on the rear chop", 3.0, bold=True)
    s.rect(x0, y0, L * k, H * k, TIMBER)
    xc = x0 + L / 2 * k
    s.line(xc, y0 - 4, xc, y0 + H * k + 4, 0.2, "#111", "4 1 1 1")
    for sx in LAMINATION_SCREW_X:
        for sg in (-1, 1):
            for z in LAMINATION_SCREW_Z:
                s.circle(xc + sg * sx * k, y0 + (H - z) * k, 1.6, "#fff", NEW, 0.4)
    s.dim(xc, y0, xc + LAMINATION_SCREW_X[0] * k, y0, n_(LAMINATION_SCREW_X[0]), -5)
    s.dim(xc, y0, xc + LAMINATION_SCREW_X[1] * k, y0, n_(LAMINATION_SCREW_X[1]), -10)
    s.dim(x0, y0 + H * k, x0 + L * k, y0 + H * k, n_(L), 8)
    xr = x0 + L * k
    for i, z in enumerate(LAMINATION_SCREW_Z):
        s.dim(xr, y0 + H * k, xr, y0 + (H - z) * k, n_(z), 6 + 6 * i)
    s.dim(x0, y0, x0, y0 + H * k, n_(H), -6)
    # end view 1:1
    ex, ey = 60, 135
    s.text(30, ey - 10, "A chop seen from its end, 1:1", 3.0, bold=True)
    s.rect(ex, ey, T, H, TIMBER)
    s.rect(ex + T, ey, T, H, TIMBER)
    s.line(ex + T, ey, ex + T, ey + H, 0.8, NEW)
    for z in LAMINATION_SCREW_Z:
        yy = ey + H - z
        s.line(ex + 2 * T, yy, ex + 2 * T - LAMINATION_SCREW, yy, 1.2, NEW)
        s.poly([(ex + 2 * T, yy - 4.5), (ex + 2 * T, yy + 4.5), (ex + 2 * T - 4, yy)], NEW, NEW, 0.2)
    s.dim(ex, ey, ex + T, ey, n_(T), -6)
    s.dim(ex + T, ey, ex + 2 * T, ey, n_(T), -6)
    for i, z in enumerate(LAMINATION_SCREW_Z):
        s.dim(ex + 2 * T, ey + H, ex + 2 * T, ey + H - z, n_(z), 8 + 7 * i)
    s.dim(ex, ey, ex, ey + H, n_(H), -7)
    s.text(ex + T / 2, ey + H + 7, "jaw lamina", 2.6, "middle")
    s.text(ex + T / 2, ey + H + 10.5, "P01 or P04", 2.6, "middle")
    s.text(ex + 1.5 * T, ey + H + 7, "outer lamina", 2.6, "middle")
    s.text(ex + 1.5 * T, ey + H + 10.5, "P02 or P03", 2.6, "middle")
    tx = 190
    for i, line in enumerate(["Glue (red line) spread on both faces that meet; edges and ends flush; clamp at both ends.",
                              "8 wood screws 5 x %d from the outer face, in %d mm pilots, countersunk flush." % (LAMINATION_SCREW, PILOT),
                              "The screws stop %d mm short of the jaw face." % (2 * T - LAMINATION_SCREW),
                              "Leave overnight, then plane the jaw faces until they meet along their length."]):
        s.text(tx, ey + 10 + i * 6, line, 2.8)


def chop_face(s, v, x0, y0, k, housings=False, marks=True):
    c, h = v["controlled"], v["hardware"]
    L, H, xr = c["chop_length"], c["chop_height"], c["screw_centres"] / 2
    s.rect(x0, y0, L * k, H * k, TIMBER)
    xc = x0 + L / 2 * k
    s.line(xc, y0 - 4, xc, y0 + H * k + 4, 0.2, "#111", "4 1 1 1")
    for sg in (-1, 1):
        xx = xc + sg * xr * k
        if housings:
            s.rect(xx - h["plate_width"] / 2 * k, y0, h["plate_width"] * k, H * k, CUT, NEW, 0.4)
        if marks:
            s.cross(xx, y0 + H / 2 * k)
    return xc


def mark_sheet(s, v):
    c = v["controlled"]
    L, H, xr = c["chop_length"], c["chop_height"], c["screw_centres"] / 2
    x0, y0, k = 30, 60, 0.5
    s.text(x0, y0 - 24, "Rear chop, back face (P03), 1:2", 3.0, bold=True)
    xc = chop_face(s, v, x0, y0, k)
    s.dim(xc, y0, xc + xr * k, y0, n_(xr), -6)
    s.dim(xc - xr * k, y0, xc, y0, n_(xr), -6)
    s.dim(x0, y0, xc - xr * k, y0, n_(L / 2 - xr), -12)
    s.dim(xc + xr * k, y0, x0 + L * k, y0, n_(L / 2 - xr), -12)
    s.dim(xc - xr * k, y0 + H * k, xc + xr * k, y0 + H * k, n_(2 * xr), 8)
    s.dim(x0 + L * k, y0 + H * k, x0 + L * k, y0 + H / 2 * k, n_(H / 2), 8)
    s.text(x0 + 6, y0 + 6, "TOP", 2.8, bold=True, color=NEW)
    s.text(x0 + 4, y0 + H * k - 3, "END MARK", 2.6, bold=True, color=NEW)
    s.text(x0, y0 + H * k + 24, "Rod centres (red crosses) %s each side of the centre line and %s up from the bottom edge." % (n_(xr), n_(H / 2)), 2.8)
    s.text(x0, y0 + H * k + 30, "Mark the top edge and the left end of both chops: they go back together the same way in steps 6 and 11.", 2.8)


def housing_sheet(s, v):
    c, h = v["controlled"], v["hardware"]
    L, H, T, xr = c["chop_length"], c["chop_height"], c["lamina_thickness"], c["screw_centres"] / 2
    pw, pt = h["plate_width"], h["plate_thickness"]
    x0, y0, k = 30, 45, 0.5
    s.text(x0, y0 - 14, "Rear chop from behind, 1:2: the two housings", 3.0, bold=True)
    xc = chop_face(s, v, x0, y0, k, housings=True)
    s.dim(xc + xr * k - pw / 2 * k, y0, xc + xr * k + pw / 2 * k, y0, n_(pw), -6)
    s.dim(xc, y0 + H * k, xc + xr * k, y0 + H * k, n_(xr), 7)
    # plan 1:2, back face at the top
    py = 125
    s.text(x0, py - 8, "Rear chop from above, 1:2 (back face at the top)", 3.0, bold=True)
    pts = [(x0, py)]
    for sg in (-1, 1):
        a, b = xc + (sg * xr - pw / 2) * k, xc + (sg * xr + pw / 2) * k
        pts += [(a, py), (a, py + pt * k), (b, py + pt * k), (b, py)]
    pts += [(x0 + L * k, py), (x0 + L * k, py + 2 * T * k), (x0, py + 2 * T * k)]
    s.poly(pts, TIMBER)
    s.line(x0, py + T * k, x0 + L * k, py + T * k, 0.2, "#111", "2 1")
    # detail 1:1 of the right housing in plan
    dx, dy = 40, 190
    s.text(dx - 10, dy - 13, "Detail, 1:1: a housing from above, square washer dashed", 3.0, bold=True)
    w = 100
    hp = [(dx, dy), (dx + (w - pw) / 2, dy), (dx + (w - pw) / 2, dy + pt), (dx + (w + pw) / 2, dy + pt),
          (dx + (w + pw) / 2, dy), (dx + w, dy), (dx + w, dy + 2 * T), (dx, dy + 2 * T)]
    s.poly(hp, TIMBER)
    s.rect(dx + (w - pw) / 2, dy, pw, pt, "none", NEW, 0.5, "1.5 1")
    s.dim(dx + (w - pw) / 2, dy, dx + (w + pw) / 2, dy, n_(pw), -6)
    s.dim(dx + w, dy, dx + w, dy + pt, n_(pt), 6)
    s.dim(dx + w, dy, dx + w, dy + 2 * T, n_(2 * T), 14)
    s.text(170, 200, "Each housing: %s wide (the square washer's own width), %s deep, the full %s of the back face's height, centred on a rod centre." % (n_(pw), n_(pt), n_(H)), 2.8)
    s.text(170, 206, "Saw the two walls to depth, chisel out the waste, pare the floor flat. The washer drops in and cannot turn.", 2.8)


def chop_section(s, v, x0, y0, new=("counterbore",), front=False):
    """Section through a rod centre at 1:1, back face of the rear chop on the left."""
    c, h = v["controlled"], v["hardware"]
    H, T = c["chop_height"], c["lamina_thickness"]
    pt, cd, cdep = h["plate_thickness"], h["counterbore_diameter"], h["counterbore_depth"]
    zc = y0 + H / 2
    s.rect(x0, y0, 2 * T, H, "none", "#111", 0.2, "1.5 1")
    s.rect(x0 + pt, y0, 2 * T - pt, H, TIMBER)
    s.line(x0 + T, y0, x0 + T, y0 + H, 0.2, "#111", "2 1")
    s.rect(x0 + pt, zc - cd / 2, cdep, cd, "#fff", NEW if "counterbore" in new else "#111", 0.45)
    if "hole" in new:
        s.rect(x0 + pt + cdep, zc - h["rear_hole"] / 2, 2 * T - pt - cdep, h["rear_hole"], "#fff", NEW, 0.45)
    else:
        s.rect(x0 + pt + cdep, zc - h["rear_hole"] / 2, 2 * T - pt - cdep, h["rear_hole"], "none", "#111", 0.25, "1.5 1")
    if front:
        s.rect(x0 + 2 * T, y0, 2 * T, H, TIMBER)
        s.line(x0 + 3 * T, y0, x0 + 3 * T, y0 + H, 0.2, "#111", "2 1")
        s.rect(x0 + 2 * T, zc - h["front_hole"] / 2, 2 * T, h["front_hole"], "#fff", NEW, 0.45)
        s.line(x0 + 2 * T, zc - h["rear_hole"] / 2, x0 + 4 * T, zc - h["rear_hole"] / 2, 0.2, "#111", "1.5 1")
        s.line(x0 + 2 * T, zc + h["rear_hole"] / 2, x0 + 4 * T, zc + h["rear_hole"] / 2, 0.2, "#111", "1.5 1")
    s.line(x0 - 8, zc, x0 + (4 if front else 2) * T + 8, zc, 0.2, "#111", "4 1 1 1")
    return zc


def counterbore_sheet(s, v):
    c, h = v["controlled"], v["hardware"]
    H, T = c["chop_height"], c["lamina_thickness"]
    pt, cd, cdep, rh = h["plate_thickness"], h["counterbore_diameter"], h["counterbore_depth"], h["rear_hole"]
    x0, y0 = 60, 62
    s.text(30, y0 - 26, "Section through a rod centre, 1:1 (back face on the left, original face dashed; the rod hole, step 6, dashed)", 3.0, bold=True)
    zc = chop_section(s, v, x0, y0, new=("counterbore",))
    s.dim(x0, y0, x0 + pt, y0, n_(pt), -5)
    s.dim(x0 + pt, y0, x0 + pt + cdep, y0, n_(cdep), -10)
    s.dim(x0, y0 + H, x0 + 2 * T, y0 + H, n_(2 * T), 8)
    s.dim(x0 + 2 * T, zc - cd / 2, x0 + 2 * T, zc + cd / 2, n_(cd), 8)
    s.dim(x0 + 2 * T, zc - rh / 2, x0 + 2 * T, zc + rh / 2, n_(rh), 16)
    s.dim(x0 - 2, y0 + H, x0 - 2, zc, n_(H / 2), -8)
    s.text(x0 + pt + cdep / 2 + 14, y0 - 17, "counterbore", 2.6, "middle", color=NEW)
    s.text(x0 + 2 * T + 4, y0 - 3, "jaw face", 2.6)
    s.text(x0 - 4, y0 - 3, "back", 2.6, "end")
    bx, by = 250, 62
    s.text(bx - 20, by - 14, "A housing from behind, 1:1", 3.0, bold=True)
    s.rect(bx, by, h["plate_width"], H, TIMBER)
    s.circle(bx + h["plate_width"] / 2, by + H / 2, cd / 2, "#fff", NEW, 0.45)
    s.circle(bx + h["plate_width"] / 2, by + H / 2, rh / 2, "none", "#111", 0.2)
    s.dim(bx, by + H, bx + h["plate_width"], by + H, n_(h["plate_width"]), 8)
    s.dim(bx + h["plate_width"] / 2 - cd / 2, by, bx + h["plate_width"] / 2 + cd / 2, by, n_(cd), -5)
    s.dim(bx + h["plate_width"], by + H, bx + h["plate_width"], by + H / 2, n_(H / 2), 8)
    s.text(30, 190, "Bore %s across and %s deep from each housing floor with a Forstner bit in the drill guide, centred on the rod centre." % (n_(cd), n_(cdep)), 2.8)
    s.text(30, 196, "The inner nut (%s across flats, %s high) drops in and stands %s below the floor, so the square washer bears on the floor, not on the nut." % (
        n_(h["nut_across_flats"]), n_(h["nut_height"]), n_(cdep - h["nut_height"])), 2.8)
    s.text(30, 202, "The %s mm rod hole (step 6) starts at the counterbore's centre." % n_(rh), 2.8)


def holes_sheet(s, v):
    c, h = v["controlled"], v["hardware"]
    L, H, T, xr = c["chop_length"], c["chop_height"], c["lamina_thickness"], c["screw_centres"] / 2
    x0, y0 = 40, 50
    s.text(30, y0 - 12, "Section through a rod centre, 1:1: rear chop (left) and front chop clamped jaw to jaw", 3.0, bold=True)
    zc = chop_section(s, v, x0, y0, new=("hole",), front=True)
    s.dim(x0, y0 + H, x0 + 2 * T, y0 + H, n_(2 * T), 8)
    s.dim(x0 + 2 * T, y0 + H, x0 + 4 * T, y0 + H, n_(2 * T), 8)
    s.dim(x0 + 4 * T, zc - h["front_hole"] / 2, x0 + 4 * T, zc + h["front_hole"] / 2, n_(h["front_hole"]), 8)
    s.text(x0 + 2 * T, y0 - 4, "jaw faces", 2.6, "middle")
    s.text(x0 + 3 * T, y0 + H + 18, "front chop: drilled %s, then opened to %s" % (n_(h["rear_hole"]), n_(h["front_hole"])), 2.6, "middle")
    s.text(x0 + T, y0 + H + 18, "rear chop: %s" % n_(h["rear_hole"]), 2.6, "middle")
    py, k = 205, 0.25
    s.text(30, py - 8, "Both chops from above, 1:4: the hole axes", 3.0, bold=True)
    s.rect(30, py, L * k, 2 * T * k, TIMBER)
    s.rect(30, py + 2 * T * k, L * k, 2 * T * k, TIMBER)
    xc = 30 + L / 2 * k
    for sg in (-1, 1):
        s.line(xc + sg * xr * k, py - 3, xc + sg * xr * k, py + 4 * T * k + 3, 0.45, NEW)
    s.dim(xc - xr * k, py + 4 * T * k, xc + xr * k, py + 4 * T * k, n_(2 * xr), 7)
    s.text(230, py + 4, "Ends and bottom edges flush, marks matching.", 2.8)
    s.text(230, py + 10, "Drill square to the jaw face, through both.", 2.8)
    s.text(230, py + 16, "A bit too short: drill the rear chop, then", 2.8)
    s.text(230, py + 22, "mark the front chop through its holes.", 2.8)


def base_sheet(s, v):
    c, h = v["controlled"], v["hardware"]
    L, D, T = c["base_length"], c["base_depth"], c["lamina_thickness"]
    x0, y0, k = 35, 45, 0.5
    s.text(x0, y0 - 16, "Base P05 from above, 1:2 (front edge at the bottom; the rear chop's place dashed)", 3.0, bold=True)
    s.rect(x0, y0, L * k, D * k, PLY)
    s.rect(x0, y0 + (D - 2 * T) * k, L * k, 2 * T * k, "none", "#111", 0.25, "2 1")
    xc = x0 + L / 2 * k
    s.line(xc, y0 - 4, xc, y0 + D * k + 4, 0.2, "#111", "4 1 1 1")
    yb = y0 + (D + c["bolt_y"]) * k
    for sg in (-1, 1):
        s.circle(xc + sg * c["bolt_x"] * k, yb, h["bolt_hole"] / 2 * k, "#fff", NEW, 0.45)
        for key in ("base_screw_x1", "base_screw_x2", "base_screw_x3"):
            for r in (T / 2, 1.5 * T):
                s.circle(xc + sg * h[key] * k, y0 + (D - r) * k, BASE_SCREW_HOLE / 2 * k + 0.3, "#fff", NEW, 0.4)
    s.line(x0 + 60, y0 + 30, x0 + 140, y0 + 30, 0.3)
    for xx, sg in ((x0 + 60, 1), (x0 + 140, -1)):
        s.line(xx, y0 + 30, xx + sg * 3, y0 + 28.5, 0.3)
        s.line(xx, y0 + 30, xx + sg * 3, y0 + 31.5, 0.3)
    s.text(x0 + 100, y0 + 27, "face grain along the %s" % n_(L), 2.6, "middle")
    s.dim(x0, y0, x0, yb, n_(D + c["bolt_y"]), -8)
    s.dim(x0, y0, x0 + (L / 2 - c["bolt_x"]) * k, y0, n_(L / 2 - c["bolt_x"]), -6)
    s.dim(xc, y0, xc + c["bolt_x"] * k, y0, n_(c["bolt_x"]), -6)
    for i, key in enumerate(("base_screw_x1", "base_screw_x2", "base_screw_x3")):
        s.dim(xc, y0 + D * k, xc - h[key] * k, y0 + D * k, n_(h[key]), 7 + 6 * i)
    for i, r in enumerate((T / 2, 1.5 * T)):
        s.dim(x0 + L * k, y0 + D * k, x0 + L * k, y0 + (D - r) * k, n_(r), 7 + 7 * i)
    s.dim(x0 + L * k, y0, x0 + L * k, y0 + D * k, n_(D), 23)
    s.dim(x0, y0 + D * k, x0 + L * k, y0 + D * k, n_(L), 27)
    s.text(x0, 228, "2 bolt holes %s (red, large). 12 screw holes %s through (red, small), countersunk on the underside:" % (n_(h["bolt_hole"]), n_(BASE_SCREW_HOLE)), 2.8)
    s.text(x0, 234, "two rows %s and %s from the front edge, the centre lines of the rear chop's laminae, at %s, %s and %s each side of the centre." % (
        n_(T / 2), n_(1.5 * T), n_(h["base_screw_x1"]), n_(h["base_screw_x2"]), n_(h["base_screw_x3"])), 2.8)


def wheel_sheet(s, v):
    c, h = v["controlled"], v["hardware"]
    W, t = c["wheel_across_flats"], c["wheel_thickness"]
    af, nh, rd, pr = h["nut_across_flats"], h["nut_height"], h["wheel_recess_depth"], h["nut_proud"]
    kc = W / (2 + math.sqrt(2))
    x0, y0 = 40, 50
    s.text(30, y0 - 14, "Handwheel from above, 1:1 (nut side)", 3.0, bold=True)
    s.poly([(x0 + a, y0 + b) for a, b in ((kc, 0), (W - kc, 0), (W, kc), (W, W - kc), (W - kc, W), (kc, W), (0, W - kc), (0, kc))], PLY)
    s.rect(x0, y0, W, W, "none", "#111", 0.2, "1.5 1")
    cx, cy = x0 + W / 2, y0 + W / 2
    rc = af / math.sqrt(3)
    s.poly([(cx + rc * math.cos(math.radians(a)), cy + rc * math.sin(math.radians(a))) for a in range(0, 360, 60)], "#fff", NEW, 0.45)
    s.circle(cx, cy, h["wheel_hole"] / 2, "none", "#111", 0.3)
    s.dim(x0, y0 + W, x0 + W, y0 + W, n_(W) + " across flats", 8)
    s.dim(x0 + W - kc, y0, x0 + W, y0, n_(round(kc)), -6)
    s.dim(x0 + W, y0, x0 + W, y0 + kc, n_(round(kc)), 7)
    s.dim(cx, cy - af / 2, cx, cy + af / 2, n_(af), 22)
    s.text(cx, cy - rc - 3, "hex recess", 2.6, "middle", color=NEW)
    sx, sy = 225, 95
    s.text(sx, y0 - 14, "Section through the centre, 1:1", 3.0, bold=True)
    s.rect(sx, sy, (W - af) / 2, t, PLY)
    s.rect(sx + (W + af) / 2, sy, (W - af) / 2, t, PLY)
    s.rect(sx + (W - af) / 2, sy + rd, (af - h["wheel_hole"]) / 2, t - rd, PLY)
    s.rect(sx + (W + h["wheel_hole"]) / 2, sy + rd, (af - h["wheel_hole"]) / 2, t - rd, PLY)
    s.rect(sx + (W - af) / 2, sy + rd - nh, af, nh, STEEL, "#111", 0.35)
    s.rect(sx + (W - 16) / 2, sy - 20, 16, t + 35, "none", "#111", 0.2)
    s.dim(sx + W, sy, sx + W, sy + t, n_(t), 8)
    s.dim(sx + (W - af) / 2, sy, sx + (W - af) / 2, sy + rd, n_(rd), -6)
    s.text(sx + (W + af) / 2 + 3, sy - 2.5, "nut %s proud" % n_(pr), 2.6)
    s.dim(sx, sy + t, sx + W, sy + t, n_(W), 8)
    s.text(sx + W / 2, sy - 24, "rod offcut, waxed, holds the nut square while the epoxy sets", 2.6, "middle")
    s.text(30, 228, "Cut each corner off %s along both edges. Hole %s through the centre." % (n_(round(kc)), n_(h["wheel_hole"])), 2.8)
    s.text(30, 234, "Recess %s across flats, %s deep: the measured nut height less %s (DIN 934 nut, %s high). Bore 22 with a Forstner bit, pare to knifed lines." % (
        n_(af), n_(rd), n_(pr), n_(nh)), 2.8)
    s.text(30, 240, "The nut, set in epoxy, stands %s proud: the nut, not the plywood, pushes the washer." % n_(pr), 2.8)


DETAIL = {"laminate": laminate_sheet, "mark": mark_sheet, "housing": housing_sheet, "counterbore": counterbore_sheet,
          "holes": holes_sheet, "base": base_sheet, "wheel": wheel_sheet}


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, ".."))
    with open(os.path.join(pack, "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    with open(os.path.join(pack, "design", "parameters.json"), encoding="utf-8") as f:
        params = json.load(f)
    with open(os.path.join(pack, "design", "model.json"), encoding="utf-8") as f:
        mdl = json.load(f)
    res = model.resolve(params, mdl)
    if res["errors"]:
        print("model errors: %s" % res["errors"])
        return 1
    v = plain(params)
    pid, rev, title = man["id"], man["revision"], man["title"]
    code = pid.split("-")[-1]
    out_dir = os.path.join(pack, "construction", "figures")
    os.makedirs(out_dir, exist_ok=True)
    for i, (caption, kind, ids, points) in enumerate(STEPS, 1):
        if kind == "model":
            sub = dict(res)
            sub["parts"] = [p for p in res["parts"] if ids is None or p["id"] in ids
                            or (p["id"].endswith("-m") and p["id"][:-2] in ids)]
            sub["points"] = {k: x for k, x in res["points"].items() if k in points}
            sub["warnings"] = []
            svg = model.drawing_svg(sub, pid, rev, title)
            a = "%s revision %s: general arrangement, drawing %s-001" % (pid, rev, code)
            b = "%s revision %s: general arrangement</title>" % (pid, rev)
            assert svg.count(a) == 1 and svg.count(b) == 1
            svg = svg.replace(a, "%s revision %s: construction step %d of %d: %s" % (pid, rev, i, len(STEPS), e_(caption)))
            svg = svg.replace(b, "Step %d: %s</title>" % (i, e_(caption)))
            frame = 'stroke="#000" stroke-width="0.35"/>\n'
            assert svg.count(frame) == 1
            svg = svg.replace(frame, frame + '<text x="15" y="18" font-size="5" font-weight="bold">Step %d: %s</text>\n' % (i, e_(caption)))
        else:
            s = Sheet(i, caption)
            if kind == "cut":
                cut_sheet(s, pack, v)
            else:
                DETAIL[kind](s, v)
            svg = s.render(pid, rev, title, len(STEPS))
        path = os.path.join(out_dir, "step-%d.svg" % i)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print("wrote %s (%s)" % (os.path.relpath(path, pack), kind))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
