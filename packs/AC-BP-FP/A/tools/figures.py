# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show sawing, drilling and folding; the others are isometric, seen from the front. New parts are orange.
Also writes design/drawings/FP-002-parts.svg and FP-003-section.svg.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

FRAME = ["base-", "head-", "post-"]
STAND = ["leg-", "foot-"]
TIES = ["rod-", "plate-low", "plate-top", "bed", "pad-"]
STOREYS = [475, 1131]  # top of the base beam, underside of the head beam
# title, parts in place, new parts, flat drawing, parts drawn apart: {id start: (to the front, up)}
STEPS = [
    ("Saw timber, plywood and steel", [], [], "cut", {}),
    ("Make racks and form", [], [], "rack", {}),
    ("Drill the steel, glue the double plates, bore the tray", [], [], "plates", {}),
    ("Glue the frame lying down", [], FRAME, "", {"base-f": (330, 0), "head-f": (330, 0), "base-spacer-f": (190, 0), "head-spacer-f": (190, 0), "base-b": (-170, 0), "head-b": (-170, 0), "base-spacer-b": (-80, 0), "head-spacer-b": (-80, 0)}),
    ("Put it on legs and feet", FRAME, STAND, "", {}),
    ("Tie it with the rods, lay the bed, screw on the head pad", FRAME + STAND, TIES, "", {}),
    ("Cut the cloths and fold a layer", [], [], "cloth", {}),
    ("Build the stack and set the jack", FRAME + STAND + TIES, ["tray", "rack-", "pack-", "plate", "block-", "jack", "ram"], "", {}),
]
ORANGE, WOOD, GREY = (240, 140, 40), (222, 198, 160), (185, 188, 190)
C30, S30 = math.cos(math.pi / 6), 0.5


def flat(p):
    return ((p[0] - p[1]) * C30, (-p[0] - p[1]) * S30 - p[2])


def planes(verts, faces):
    """Outward unit normal and a point for every face of a convex solid."""
    mid = [sum(p[k] for p in verts) / len(verts) for k in range(3)]
    out = []
    for f in faces:
        q = [verts[k] for k in f]
        n = [0.0, 0.0, 0.0]
        for a, b in zip(q, q[1:] + q[:1]):
            n[0] += (a[1] - b[1]) * (a[2] + b[2])
            n[1] += (a[2] - b[2]) * (a[0] + b[0])
            n[2] += (a[0] - b[0]) * (a[1] + b[1])
        size = math.sqrt(sum(k * k for k in n)) or 1
        cen = [sum(p[k] for p in q) / len(q) for k in range(3)]
        if sum(n[k] * (cen[k] - mid[k]) for k in range(3)) < 0:
            size = -size
        out.append(([k / size for k in n], cen, q))
    return out


def in_front(a, b):
    """1 if solid b hides solid a, -1 if a hides b, 0 if neither. A face plane of one of them parts the two."""
    found = set()
    for one, two, sign in ((a, b, 1), (b, a, -1)):
        for n, cen, _ in one["planes"]:
            if all(sum(n[k] * (p[k] - cen[k]) for k in range(3)) >= -1.5 for p in two["verts"]):
                look = -n[0] - n[1] + n[2]
                if abs(look) > 0.01:
                    found.add(sign if look > 0 else -sign)
    return found.pop() if len(found) == 1 else 0  # parted both ways: neither can hide the other


def arrange(shapes):
    """Back to front. Two solids are compared only where their pictures overlap."""
    for s in shapes:
        s["planes"] = planes(s["verts"], s["faces"])
        q = [flat(p) for p in s["verts"]]
        s["area"] = [min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)]
    after = {i: set() for i in range(len(shapes))}
    for i, a in enumerate(shapes):
        for j in range(i + 1, len(shapes)):
            b = shapes[j]
            if a["area"][0] < b["area"][1] and b["area"][0] < a["area"][1] and a["area"][2] < b["area"][3] and b["area"][2] < a["area"][3]:
                r = in_front(a, b)
                if r:
                    after[j if r > 0 else i].add(i if r > 0 else j)
    order, left = [], set(after)
    while left:
        free = [i for i in left if not after[i] & left]
        if not free:
            # parts let into each other can form a ring: take the farthest of those with the fewest parts behind them
            few = min(len(after[i] & left) for i in left)
            free = [max((i for i in left if len(after[i] & left) == few), key=lambda i: sum(p[0] + p[1] - p[2] for p in shapes[i]["verts"]) / len(shapes[i]["verts"]))]
        order += sorted(free)
        left -= set(free)
    return [shapes[i] for i in order]


class Sheet:
    """Flat drawing: millimetres to the page, y up."""

    def __init__(self, ox, oy, scale):
        self.ox, self.oy, self.k, self.out = ox, oy, scale, []

    def at(self, a, b):
        return self.ox + self.k * a, self.oy - self.k * b

    def rect(self, a, b, w, h, fill="none", line="#333", dash=""):
        x, y = self.at(a, b + h)
        self.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="0.9"%s/>' % (x, y, self.k * w, self.k * h, fill, line, ' stroke-dasharray="%s"' % dash if dash else ""))

    def line(self, a, b, a2, b2, colour="#333", width=0.9):
        self.out.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="%s"/>' % (*self.at(a, b), *self.at(a2, b2), colour, width))

    def text(self, a, b, t, anchor="middle", size=13):
        self.out.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s">%s</text>' % (*self.at(a, b), size, anchor, t))


PALE, BLUE, GREEN, STEEL, RED = "rgb(248,225,190)", "rgb(205,228,236)", "rgb(214,232,205)", "rgb(205,208,212)", "#c81e1e"
PLASTIC = "rgb(236,236,240)"


def shape(s, pts, fill="none", line="#333", width=0.9, dash=""):
    s.out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (" ".join("%.1f,%.1f" % s.at(*p) for p in pts), fill, line, width, ' stroke-dasharray="%s"' % dash if dash else ""))


def hole(s, x, y, d, fill="white", line=RED):
    a, b = s.at(x, y)
    s.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1.4"/>' % (a, b, s.k * d / 2, fill, line))


def size(s, x, y, x2, y2, t, dx=0, dy=0, anchor="middle"):
    """A dimension line with ticks."""
    s.line(x, y, x2, y2, "#666", 0.8)
    n = 4 / s.k
    for a, b in ((x, y), (x2, y2)):
        s.line(a - n * 0.7, b - n * 0.7, a + n * 0.7, b + n * 0.7, "#666", 0.8)
    s.text((x + x2) / 2 + dx, (y + y2) / 2 + dy, t, anchor, 12)


def arc(cx, cy, r, a, b, n=16):
    return [(cx + r * math.cos(math.radians(a + (b - a) * k / n)), cy + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]


CLOTH, FRUIT = "rgb(244,244,236)", "rgb(226,196,120)"


def cut_plan(c, spots):
    """Step 1."""
    s = Sheet(40, 88, 0.16)
    y = 0
    for name, stock, h, pieces in (("spruce C24 45 x 145, one of 3600", 3600, 145, [(652, "A")] * 4 + [(460, "B")] * 2), ("spruce C24 45 x 95, one of 5400", 5400, 95, [(946, "C")] * 2 + [(475, "D")] * 4 + [(700, "E")] * 2)):
        s.text(0, y + 25, name, "start", 13)
        s.rect(0, y - h, stock, h, "white")
        x = 0
        for ln, label in pieces:
            s.rect(x, y - h, ln, h, PALE)
            s.text(x + ln / 2, y - h / 2 - 28, "%s  %d" % (label, ln), size=12)
            x += ln + 3
        y -= h + 160
    p = Sheet(40, 572, 0.41)
    p.text(0, 850, "birch plywood 18: a strip 830 x 1525 (across the sheet)", "start", 13)
    p.rect(0, 0, 1525, 830, "white")

    def put(x, y_, w, h, fill, *names):
        p.rect(x, y_, w, h, fill)
        for k, n in enumerate(names):
            p.text(x + w / 2, y_ + h / 2 - 10 - 34 * (k - (len(names) - 1) / 2), n, size=12)
    put(0, 0, 300, 330, PALE, "F  bed", "300 x 330")
    for x in (304, 588):
        put(x, 0, 280, 280, BLUE, "G  pressing", "plate", "280 x 280")
    for x in (872, 1047):
        put(x, 0, 171, 180, GREEN, "H  head pad", "171 x 180")
    for y_ in (0, 174):
        put(1222, y_, 170, 170, PALE, "J  block", "170 x 170")
    for k in range(4):
        put(174 * k, 349, 170, 170, PALE, "J", "170 x 170")
    for k in range(8):
        put(700 + 99 * k, 349, 95, 145, BLUE, "K")
    for k in range(3):
        put(872 + 99 * k, 184, 95, 145, BLUE, "K")
    put(1396, 0, 95, 145, BLUE, "K")
    put(0, 523, 330, 300, PALE, "F  bed", "330 x 300")
    p.text(400, 640, "K  12 spacers 95 x 145", "start", 13)
    r = Sheet(690, 560, 0.21)
    r.text(0, 1010, "flat steel 80 x 10", "start", 13)
    r.rect(0, 890, 1050, 80, "white")
    for k in range(6):
        r.rect(174 * k, 890, 171, 80, STEEL)
        r.text(174 * k + 85, 912, "L", size=12)
    r.text(0, 820, "6 L of 171: 4 end plates, 2 ram pads", "start", 12)
    r.text(0, 660, "aspen boards 28 x 80 x 1200, four:", "start", 13)
    r.text(0, 595, "6 strips of 10 from each edge, 80 M of 280", "start", 12)
    for k in range(6):
        r.rect(0, 540 - k * 34, 1200, 26, GREEN)
        for j in range(1, 5):
            r.line(j * 283, 540 - k * 34, j * 283, 566 - k * 34)
    r.text(0, 290, "the fifth board, ripped to 50 wide:", "start", 13)
    x = 0
    r.rect(0, 200, 1200, 50, "white")
    for ln in (306, 306, 250, 250):
        r.rect(x, 200, ln, 50, GREEN)
        x += ln + 3
    r.text(0, 135, "form: 2 N of 306, 2 O of 250", "start", 12)
    r.text(0, 60, "plate rim: 2 P of 280, 2 Q of 260, 28 high,", "start", 12)
    r.text(0, 0, "from strips left over", "start", 12)
    return s.out + p.out + r.out


def rack_draw(s, holes=True):
    for k in range(8):
        s.rect(0, 36 * k, 280, 28, "rgb(226,214,180)")
    for k in range(8):
        s.rect(36 * k, 0, 28, 280, GREEN)
    if holes:
        for a in (0, 3, 4, 7):
            for b in (0, 3, 4, 7):
                if (a in (0, 7)) or (b in (0, 7)):
                    hole(s, 36 * a + 14, 36 * b + 14, 6)


def rack_plan(c, spots):
    """Step 2."""
    s = Sheet(70, 430, 1.05)
    s.text(0, 306, "rack: 8 slats M across 8 slats M", "start", 13)
    rack_draw(s)
    size(s, 0, -14, 280, -14, "280", 0, -18)
    s.text(0, -56, "gaps of 8 | red: 12 screws 3 x 16, stainless,", "start", 12)
    s.text(0, -74, "bored 2 first, heads under the surface", "start", 12)
    e = Sheet(70, 560, 1.05)
    for k in range(8):
        e.rect(36 * k, 10, 28, 10, GREEN)
    e.rect(0, 0, 280, 10, "rgb(226,214,180)")
    e.text(290, 5, "20 thick", "start", 12)
    f = Sheet(530, 430, 1.05)
    f.text(0, 330, "form: open frame, 50 high", "start", 13)
    f.rect(0, 0, 306, 28, PALE)
    f.rect(0, 278, 306, 28, PALE)
    f.rect(0, 28, 28, 250, GREEN)
    f.rect(278, 28, 28, 250, GREEN)
    for x in (14, 292):
        for y in (14, 292):
            hole(f, x, y, 6)
    f.text(153, 8, "N  306", size=12)
    f.text(153, 287, "N  306", size=12)
    f.text(36, 60, "O  250", "start", 12)
    size(f, 28, 200, 278, 200, "250 inside", 0, 6)
    f.text(0, -30, "one stainless screw 5 x 60 in each corner, halfway up,", "start", 12)
    f.text(0, -48, "bored 5 through N and 3 into O", "start", 12)
    return s.out + e.out + f.out


def plate_draw(s, holes=True):
    s.rect(0, 0, 171, 80, STEEL)
    if holes:
        for x in (54, 117):
            hole(s, x, 40, 13)
        s.text(54, 56, "13", size=11)
        s.text(117, 56, "13", size=11)
    else:
        for x, y in ((15, 15), (156, 15), (15, 65), (156, 65)):
            hole(s, x, y, 5.5)


def tray_draw(s):
    s.rect(0, 0, 530, 325, STEEL)
    s.rect(14, 14, 502, 297, "rgb(232,234,238)")
    s.rect(25, 22.5, 280, 280, "none", "#1b4fa0", "5 4")
    s.text(165, 155, "rack", size=12)
    hole(s, 490, 162.5, 25)
    s.text(490, 190, "25", size=12)


def plates_plan(c, spots):
    """Step 3."""
    s = Sheet(50, 180, 1.15)
    s.text(0, 92, "end plate L, 4", "start", 13)
    plate_draw(s)
    size(s, 0, -10, 54, -10, "54", 0, -14)
    size(s, 54, -10, 117, -10, "63", 0, -14)
    size(s, 117, -10, 171, -10, "54", 0, -14)
    q = Sheet(290, 180, 1.15)
    q.text(0, 92, "ram pad L, 2, bored together", "start", 13)
    plate_draw(q, False)
    q.text(85, 36, "5.5, 15 from the edges", size=12)
    h = Sheet(540, 268, 1.0)
    h.text(0, 192, "head pad H, two layers", "start", 13)
    h.rect(0, 0, 171, 180, GREEN)
    h.rect(0, 50, 171, 80, "none", "#1b4fa0", "5 4")
    for x in (15, 156):
        for y in (65, 115):
            hole(h, x, y, 5.5)
    h.text(85, 86, "ram pad here", size=12)
    size(h, 0, -10, 171, -10, "171", 0, -14)
    size(h, 183, 0, 183, 180, "180", 5, -3, "start")
    g = Sheet(50, 560, 0.85)
    g.text(0, 320, "pressing plate G, two layers, rim P and Q around it", "start", 13)
    g.rect(0, 0, 280, 280, BLUE)
    g.rect(0, 0, 280, 10, GREEN)
    g.rect(0, 270, 280, 10, GREEN)
    g.rect(0, 10, 10, 260, GREEN)
    g.rect(270, 10, 10, 260, GREEN)
    g.rect(55, 55, 170, 170, "none", "#1b4fa0", "5 4")
    g.text(140, 138, "block J", size=12)
    g.text(140, 292, "P  280", size=12)
    g.text(16, 26, "Q  260", "start", 12)
    t = Sheet(400, 590, 0.85)
    t.text(0, 338, "tray GN 1/1, 40 deep, from above", "start", 13)
    tray_draw(t)
    size(t, 490, 345, 530, 345, "40", 0, 6)
    t.text(490, 208, "middle", size=11)
    return s.out + q.out + h.out + g.out + t.out


def cloth_plan(c, spots):
    """Step 7."""
    s = Sheet(40, 210, 0.105)
    s.text(0, 1060, "cloth 1500 x 1000: four of 750 x 500, edges melted", "start", 13)
    for x in (0, 750):
        for y in (0, 500):
            s.rect(x, y, 750, 500, CLOTH)
            s.text(x + 375, y + 220, "750 x 500", size=12)
    out = list(s.out)

    def view(ox, oy, title):
        v = Sheet(ox, oy, 0.33)
        v.text(-375, 330, title, "start", 13)
        return v
    a = view(490, 200, "1  cloth over the form, long way across")
    a.rect(-375, -250, 750, 500, CLOTH)
    a.rect(-153, -153, 306, 306, "none", "#1b4fa0", "5 4")
    a.rect(-125, -125, 250, 250, FRUIT)
    a.text(0, -10, "fruit, level full", size=12)
    size(a, -375, -285, 375, -285, "750", 0, -45)
    size(a, 400, -250, 400, 250, "500", 14, -12, "start")
    b = view(170, 450, "2  short flaps in: 75 on the fruit")
    b.rect(-375, -125, 750, 250, CLOTH)
    b.rect(-125, -125, 250, 250, FRUIT)
    for y in (-125, 50):
        b.rect(-125, y, 250, 75, "white")
    b.text(0, -12, "fruit", size=12)
    d = view(490, 450, "3  long flaps over them")
    d.rect(-125, -125, 250, 250, "white")
    d.line(-75, -125, -75, 125)
    d.line(75, -125, 75, 125, "#999")
    d.text(0, -12, "closed", size=12)
    d.text(-375, -230, "The upper flap covers most of the lower one.", "start", 12)
    d.text(-375, -285, "No fruit in sight, no fold thicker than four cloths.", "start", 12)
    e = view(800, 450, "4  form off, rack on")
    e.rect(-140, -140, 280, 280, "none")
    for k in range(8):
        e.rect(-140 + 36 * k, -140, 28, 280, GREEN)
    e.rect(-125, -125, 250, 250, "none", "#1b4fa0", "5 4")
    e.text(-150, -200, "15 over on each side", "start", 12)
    w = Sheet(60, 600, 0.6)
    w.text(0, 108, "from the side", "start", 13)
    for k in range(2):
        for j in range(8):
            w.rect(36 * j, 70 * k + 10, 28, 10, GREEN)
        w.rect(0, 70 * k, 280, 10, PALE)
    shape(w, [(18, 21), (262, 21), (266, 45), (262, 69), (18, 69), (14, 45)], FRUIT)
    w.text(300, 40, "50 before pressing, about 18 after", "start", 12)
    w.text(300, 6, "rack: 20", "start", 12)
    return out + a.out + b.out + d.out + e.out + w.out


def sheet_two(c):
    """Drawing FP-002."""
    s = Sheet(60, 330, 0.8)
    s.text(0, 306, "rack, 5 pieces", "start", 13)
    rack_draw(s)
    size(s, 0, -12, 280, -12, "280", 0, -20)
    f = Sheet(370, 330, 0.8)
    f.text(0, 322, "form, 50 high", "start", 13)
    f.rect(0, 0, 306, 28, PALE)
    f.rect(0, 278, 306, 28, PALE)
    f.rect(0, 28, 28, 250, GREEN)
    f.rect(278, 28, 28, 250, GREEN)
    size(f, 28, 150, 278, 150, "250", 0, 8)
    size(f, 0, -12, 306, -12, "306", 0, -20)
    e = Sheet(690, 165, 1.1)
    e.text(0, 92, "end plate, 4, steel 80 x 171 x 10", "start", 13)
    plate_draw(e)
    size(e, 54, -10, 117, -10, "63", 0, -14)
    q = Sheet(690, 330, 1.1)
    q.text(0, 92, "ram pad, 2, same size", "start", 13)
    plate_draw(q, False)
    q.text(85, 36, "5.5, 15 from the edges", size=12)
    t = Sheet(60, 640, 0.72)
    t.text(0, 338, "tray GN 1/1-40 with its hole", "start", 13)
    tray_draw(t)
    size(t, 490, 342, 530, 342, "40", 0, 8)
    size(t, 0, -14, 530, -14, "530", 0, -22)
    b = Sheet(530, 500, 0.62)
    b.text(0, 176, "beam of three from above: A outside, B and C in the middle", "start", 13)
    b.rect(0, 0, 652, 45, PALE)
    b.rect(0, 126, 652, 45, PALE)
    b.rect(96, 63, 460, 45, GREEN)
    for x in (0, 557):
        b.rect(x, 63, 95, 45, BLUE)
    for x in (0, 278.5, 557):
        for y in (45, 108):
            b.rect(x, y, 95, 18, "white")
    for x in (136, 516):
        for y in (54, 117):
            hole(b, x, y, 12, STEEL)
    b.text(326, 78, "B  460", size=12)
    b.text(47, 78, "C", size=12)
    b.text(604, 78, "C", size=12)
    b.text(326, 15, "A  652", size=12)
    size(b, 136, -14, 516, -14, "rods 380 apart", 0, -26)
    b.text(0, -75, "white: spacers K, 18 thick, 95 x 145", "start", 12)
    b.text(0, -105, "rods 63 apart, in the gaps of 18", "start", 12)
    return s.out + f.out + e.out + q.out + t.out + b.out


def sheet_three(c, spots):
    """Drawing FP-003: from the front, cut through the middle."""
    s = Sheet(330, 690, 0.46)
    A, B_ = "rgb(236,222,196)", PALE
    for a in (-1, 1):
        r = lambda x, z, w, h, col: s.rect(x if a > 0 else -x - w, z, w, h, col)
        r(231, 330, 95, 946, A)
        r(231, 0, 95, 475, B_)
        r(326, 0, 45, 95, GREEN)
        r(184, 305, 12, 1000, STEEL)
        for z in (320, 1276):
            r(150, z, 80, 10, STEEL)
        for z in (308, 1286):
            r(180, z, 20, 12, STEEL)
    for z in (330, 1131):
        s.rect(-230, z, 460, 145, B_)
    s.rect(-165, 475, 330, 36, BLUE)
    shape(s, [(-162, 552), (-162, 551), (-148, 551), (-146, 511), (146, 511), (148, 551), (162, 551), (162, 552)], "none", "#333", 1.6)
    z = 512
    for k in range(5):
        s.rect(-140, z, 280, 20, GREEN)
        s.line(-140, z + 10, 140, z + 10, "#666", 0.6)
        z += 20
        if k < 4:
            s.rect(-125, z, 250, 50, FRUIT)
            z += 50
    s.rect(-140, z, 280, 36, BLUE)
    for x in (-150, 140):
        s.rect(-140 if x < 0 else 130, z + 36, 10, 28, GREEN)
    s.rect(-85, z + 36, 170, 36, PALE)
    s.rect(-85, z + 72, 170, 36, PALE)
    j = z + 108
    s.rect(-47, j, 94, 100, "rgb(225,120,110)")
    s.rect(-12.5, j + 100, 25, 48 + spots["SPARE"], STEEL)
    s.rect(-40, 1075, 80, 20, STEEL)
    s.rect(-90, 1095, 180, 36, BLUE)
    s.line(-420, 0, 420, 0)
    for zz, y0, t in ((1200, 230, "head beam, three of 45 x 145"), (1110, 90, "head pad and ram pad"), (1000, 47, "bottle jack 2 t, upright"), (895, 85, "two blocks at the start, a third later"), (838, 140, "pressing plate with rim against oil"), (690, 125, "four layers of fruit in cloths"), (590, 140, "five racks"), (530, 162, "tray, its hole in front"), (490, 165, "bed"), (400, 230, "base beam"), (200, 326, "legs, feet")):
        s.line(y0, zz, 450, zz, "#999", 0.7)
        s.text(460, zz - 8, t, "start", 13)
    s.line(196, 760, 450, 760, "#999", 0.7)
    s.text(460, 752, "tie rods M12", "start", 13)
    size(s, -190, 1330, 190, 1330, "380", 0, 10)
    size(s, -400, 475, -400, 1131, "656", -12, -8, "end")
    size(s, -400, 330, -400, 475, "145", -12, -8, "end")
    size(s, -400, 0, -400, 330, "330", -12, -8, "end")
    size(s, -400, 1131, -400, 1276, "145", -12, -8, "end")
    size(s, -371, -30, 371, -30, "742", 0, -32)
    return s.out


PLANS = {"cut": cut_plan, "rack": rack_plan, "plates": plates_plan, "cloth": cloth_plan}


def prism(poly, z, thick):
    """A flat convex piece lying at the height z."""
    n = len(poly)
    verts = [[a, b, z] for a, b in poly] + [[a, b, z + thick] for a, b in poly]
    return verts, [list(range(n)), list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, ".."))

    def read(name):
        with open(os.path.join(pack, name), encoding="utf-8") as f:
            return json.load(f)
    man, params = read("manifest.json"), read("design/parameters.json")
    res = model.resolve(params, read("design/model.json"))
    if res["errors"]:
        print("model errors: %s" % res["errors"])
        return 1
    c, spots = {k: v["value"] for k, v in params["controlled"].items()}, res["let"]
    folder = os.path.join(pack, "construction", "figures")
    os.makedirs(folder, exist_ok=True)

    def page(title, body, foot, path, W=960, H=640):
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Arial, sans-serif">' % (W, H, W, H),
               "<title>%s</title>" % title, '<rect width="%d" height="%d" fill="white"/>' % (W, H)] + body
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">%s</text>' % title)
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. %s DRAFT: not released for construction.</text>' % (H - 14, man["id"], man["revision"], foot))
        with open(os.path.join(pack, path), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    for n, (title, old, new, mode, apart) in enumerate(STEPS, 1):
        shapes = []
        for p in res["parts"]:
            i = p["id"]
            fresh = any(i.startswith(k) for k in new) and not (n == 8 and i.startswith("plate-"))
            if not fresh and not any(i.startswith(k) for k in old):
                continue
            verts, faces = [list(a) for a in p["vertices"]], p["faces"]
            if i in ("jack", "ram") or i.startswith("rod-"):  # round, with many sides
                lo, hi = [min(a[k] for a in verts) for k in range(3)], [max(a[k] for a in verts) for k in range(3)]
                r = (hi[0] - lo[0]) / 2
                verts, faces = prism([(lo[0] + r + r * math.cos(k * math.pi / 9), lo[1] + r + r * math.sin(k * math.pi / 9)) for k in range(18)][::3 if i[0] == "r" and i != "ram" else 1], lo[2], hi[2] - lo[2])
            for k, (dx, dz) in apart.items():
                if i.startswith(k):
                    verts = [[a + dx, b, h + dz] for a, b, h in verts]
            verts = [[-a, -b, h] for a, b, h in verts]  # turned round: the front faces the reader
            steel = "steel" in p["material"] or p["material"] == "bought"
            cloth = p["material"] == "fruit"
            colour = (226, 196, 120) if cloth else ORANGE if fresh else GREY if steel else WOOD
            if n >= 5 and i.startswith(("post-", "rod-")):  # cut at the beams, so that each storey can be drawn over the one below
                lo, hi = min(a[2] for a in verts), max(a[2] for a in verts)
                for a, b in zip([lo] + STOREYS, STOREYS + [hi]):
                    shapes.append({"id": i, "storey": sum(a >= k - 0.1 for k in STOREYS), "verts": [[x, y, a if h == lo else b] for x, y, h in verts], "faces": faces, "colour": colour})
                continue
            shapes.append({"id": i, "storey": sum(min(a[2] for a in verts) >= k - 0.1 for k in STOREYS) if n >= 5 else 0, "verts": verts, "faces": faces, "colour": colour})
        body = []
        if shapes:
            shapes = [s for k in range(3) for s in arrange([s for s in shapes if s["storey"] == k])]
            pts = [flat(p) for s in shapes for p in s["verts"]]
            lo, hi = [min(p[k] for p in pts) for k in (0, 1)], [max(p[k] for p in pts) for k in (0, 1)]
            scale = min(1.1, 840 / (hi[0] - lo[0]), 520 / (hi[1] - lo[1]))
            ox, oy = 480 - scale * (lo[0] + hi[0]) / 2, 330 - scale * (lo[1] + hi[1]) / 2
            face = lambda q, fill: body.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="0.9" stroke-linejoin="round"/>' % (" ".join("%.1f,%.1f" % (ox + scale * flat(p)[0], oy + scale * flat(p)[1]) for p in q), fill))
            for s in shapes:
                for normal, _, q in s["planes"]:
                    if -normal[0] - normal[1] + normal[2] > 0.01:
                        light = 0.72 + 0.28 * max(0, normal[2]) + 0.1 * max(0, -normal[1])
                        face(q, "rgb(%d,%d,%d)" % tuple(min(255, int(k * light)) for k in s["colour"]))
                if s["id"] == "tray":
                    face([[a, b, max(p[2] for p in s["verts"])] for a, b in arc(-c["spout_x"], 0, 12.5, 0, 360)], "white")
        if mode:
            body += PLANS[mode](c, spots)
        page("Step %d: %s" % (n, title), body, "Dimensions in mm." if mode else "New parts in orange.", "construction/figures/step-%d.svg" % n)
    page("FP-002 Parts", sheet_two(c), "Dimensions in mm.", "design/drawings/FP-002-parts.svg", 960, 710)
    page("FP-003 From the front, cut through the middle, stack before pressing", sheet_three(c, spots), "Dimensions in mm.", "design/drawings/FP-003-section.svg", 960, 750)
    print("wrote %d step drawings, FP-002 and FP-003" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
