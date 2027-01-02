# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show cutting, drilling and shaping; the others are isometric. New parts are orange. Also writes
design/drawings/SD-002-parts.svg (side plate, end board, throat plate, block, opener) and SD-003-section.svg.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

HOPPER = ["top-", "stem-", "throat-", "block-", "slope-", "opener", "bolt-"]
RUNNING = ["axle", "roller", "disc-", "tube-", "bearing-"]
# title, parts in place, new parts, flat drawing, parts drawn apart: {id start: (across, up)}
STEPS = [
    ("Saw plywood, plastic, rod and flat bar", [], [], "cut", {}),
    ("Make the seed rollers and press discs", [], [], "roller", {}),
    ("Drill the side plates", [], [], "side", {}),
    ("Make end boards, throat plates, slopes and blocks", [], [], "hopper", {}),
    ("Make the opener and the bearing covers", [], [], "opener", {}),
    ("Join the hopper", ["side-r"], ["side-l"] + HOPPER, "", {"side-l": (-260, 0)}),
    ("Put the axle in from below", ["side-"] + HOPPER, RUNNING + ["cover-"], "", dict({k: (0, -270) for k in RUNNING}, **{"cover-l": (-130, 0), "cover-r": (130, 0)})),
    ("Hang the drill on the hoe", ["hoe-"], ["side-"] + HOPPER + RUNNING + ["cover-", "pivot", "stop"], "", {}),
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


def slot(s, x, y, d, line=RED):
    """A hole of d at x, y, sawn open down to 0."""
    shape(s, [(x - d / 2, 0)] + arc(x, y, d / 2, 180, 0) + [(x + d / 2, 0)], "white", line, 1.4)


def cut_plan(c, spots):
    """Step 1: every piece of stock."""
    s = Sheet(40, 392, 0.7)
    s.text(0, 478, "birch plywood 18: a strip 465 x 1220, or what the wheel hoe left over", "start", 13)
    s.rect(0, 0, 1220, 465, "white")
    for y in (0, 234):
        s.rect(0, y, 618, 230, PALE)
        s.text(309, y + 105, "A  side plate 618 x 230")
    for y in (0, 210):
        s.rect(622, y, 206, 206, BLUE)
        s.text(725, y + 95, "B  206 x 206")
    for x in (832, 991):
        s.rect(x, 0, 155, 250, GREEN)
        s.text(x + 77, 130, "C  end board")
        s.text(x + 77, 108, "155 x 250")
    for x in (832, 936):
        s.rect(x, 254, 100, 173, PALE)
        s.text(x + 50, 345, "D  throat")
        s.text(x + 50, 323, "100 x 173")
    for y in (254, 361):
        s.rect(1040, y, 100, 103, BLUE)
        s.text(1090, y + 54, "E  slope")
        s.text(1090, y + 32, "100 x 103", size=12)
    for y in (0, 114):
        s.rect(1150, y, 70, 110, GREEN)
        s.text(1185, y + 58, "F  cover", size=12)
        s.text(1185, y + 36, "70 x 110", size=12)
    for x in (1150, 1186):
        s.rect(x, 254, 32, 40, PALE)
        s.text(x + 16, 268, "G", size=12)
    s.text(1150, 304, "G 32 x 40", "start", 11)
    p = Sheet(40, 578, 0.95)
    p.text(0, 152, "plastic (PE-HD) 20: 300 x 145", "start", 13)
    p.rect(0, 0, 300, 145, "white")
    for k in range(4):
        hole(p, 37 + 74 * k, 37, 60, PLASTIC, "#333")
        p.text(37 + 74 * k, 32, "J")
    for y in (76, 110):
        p.rect(4, y, 173, 29, PLASTIC)
        p.text(90, y + 9, "H  block 173 x 29")
    p.text(184, 112, "J  4 rollers of 60", "start", 12)
    p.text(184, 97, "from a hole saw", "start", 12)
    r = Sheet(380, 452, 0.52)
    y = 0
    for name, stock, k, pieces, h in (("threaded rod M12 x 1000", 1000, 1, [(225, "225"), (225, "225"), (222, "222 axle")], 34), ("flat bar 40 x 4", 400, 1.8, [(306, "K  306")], 44), ("steel tube 16 (drawn eight times as long)", 60, 8, [(21.5, "21.5"), (21.5, "21.5")], 34)):
        r.text(0, y + 10, name, "start", 13)
        r.rect(0, y - h, stock * k, h, "white")
        x = 0
        for ln, label in pieces:
            r.rect(x, y - h, ln * k, h, STEEL)
            r.text(x + ln * k / 2, y - h / 2 - 8, label, size=12)
            x += ln * k + 4
        y -= h + 60
    return s.out + p.out + r.out


def roller_plan(c, spots):
    """Step 2: four rollers and a disc."""
    out = []
    for k, (n, d, deep, crop) in enumerate(((c["holes_1"], 4, 2.5, "carrot"), (c["holes_2"], 5, 3, "radish"), (c["holes_3"], 9, 6, "pea, beet"), (c["holes_4"], 14, 9, "bush bean")), 1):
        s = Sheet(130 + 230 * (k - 1), 190, 2.7)
        hole(s, 0, 0, 60, PLASTIC, "#333")
        for j in range(int(n)):
            a = 2 * math.pi * j / n
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            shape(s, [(u[0] * r + v[0] * t, u[1] * r + v[1] * t) for r, t in ((30.3, -d / 2), (30 - deep, -d / 2), (30 - deep, d / 2), (30.3, d / 2))], "white", RED)
        hole(s, 0, 0, 12)
        s.text(0, 35, "roller %d: %s" % (k, crop), size=14)
        s.text(0, -37, "%d pockets, bit %.4g" % (n, d), size=13)
        s.text(0, -43, "%.4g deep" % deep, size=13)
        out += s.out
    s = Sheet(200, 455, 1.15)
    hole(s, 0, 0, 200, PALE, "#333")
    for j in range(12):
        a = 2 * math.pi * j / 12
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        shape(s, [(u[0] * r + v[0] * t, u[1] * r + v[1] * t) for r, t in ((101, -3), (94, -3), (94, 3), (101, 3))], "white", "white")
        shape(s, [(u[0] * r + v[0] * t, u[1] * r + v[1] * t) for r, t in ((100, -3), (94, -3), (94, 3), (100, 3))], "white", RED)
    hole(s, 0, 0, 12)
    s.text(0, 30, "press disc B")
    s.text(0, -40, "200 round, 12 notches")
    s.text(0, -55, "6 wide, 6 deep")
    t = Sheet(400, 420, 2.3)
    t.text(0, 28, "marking the pockets: a strip of paper as long as the rim (188.5)", "start", 13)
    t.rect(0, 0, 188.5, 19, "white")
    for j in range(25):
        x = 188.5 * j / 24
        t.line(x, 0, x, 19 if j % 4 == 0 else 12 if j % 2 == 0 else 7, "#1b4fa0", 1)
    t.text(0, -9, "24 parts of 7.85; every second mark for 12 pockets, every fourth for 6", "start", 12)
    t.text(0, -20, "Wrap it round the roller, prick the marks through on the middle of the width.", "start", 12)
    t.text(0, -29, "Drill towards the centre. Bit with a stop, roller in a V-block.", "start", 12)
    return out + s.out + t.out


def side_draw(s, c):
    s.rect(0, 0, 618, 230, PALE)
    s.rect(470, 153, 18, 77, "none", "#1b4fa0", "3 3")
    s.rect(588, 153, 18, 77, "none", "#1b4fa0", "3 3")
    s.rect(503, 0, 70, 110, "none", "#555", "6 4")
    hole(s, 38, 105, 12.5)
    hole(s, 38, 165, 20)
    slot(s, 538, 40, 32)
    hole(s, 600, 20, 8.5)
    for x in (479, 597):
        for z in (170, 215):
            hole(s, x, z, 5)
    s.text(56, 101, "12.5 pivot   38 | 105", "start", 12)
    s.text(56, 161, "20 stop   38 | 165", "start", 12)
    s.text(496, 46, "bearing: hole 32 at 538 | 40,", "end", 12)
    s.text(496, 28, "sawn open downwards", "end", 12)
    s.text(462, 210, "screws 5: 479 and 597 | 170 and 215", "end", 12)
    s.text(612, 40, "chain 8.5", "end", 12)
    s.text(538, 118, "cover F outside", size=12)
    size(s, 0, -16, 618, -16, "618", 0, -17)
    size(s, -14, 0, -14, 230, "230", -6, -4, "end")


def side_plan(c, spots):
    """Step 3."""
    s = Sheet(100, 400, 1.25)
    s.text(-20, 262, "side plate A, two alike. The hoe is on the left. Holes from the front end | from the lower edge", "start", 13)
    side_draw(s, c)
    s.text(-20, -58, "Blue: the end boards C inside. Broken black line: bearing cover, screws at 513 and 563 | 15 and 95.", "start", 13)
    s.text(-20, -78, "Chain hole: 600 | 20.", "start", 13)
    return s.out


def board_draw(s):
    shape(s, [(-28, 0), (28, 0), (28, 173), (77.5, 173), (77.5, 250), (-77.5, 250), (-77.5, 173), (-28, 173)], GREEN)
    for a in (-1, 1):
        for z in (25, 90, 150):
            hole(s, 19 * a, z, 5)
        hole(s, 33 * a, 186, 5)
        hole(s, 63 * a, 220, 5)
    for z in (125, 155):
        hole(s, 0, z, 4.5)
    for z in (188, 212):
        hole(s, 0, z, 8.5)
    size(s, -77.5, 262, 77.5, 262, "155", 0, 4)
    size(s, -28, -10, 28, -10, "56", 0, -14)
    size(s, -92, 0, -92, 173, "173", -5, -3, "end")
    size(s, -92, 173, -92, 250, "77", -5, -3, "end")
    s.text(36, 146, "5: 19 | 25, 90, 150", "start", 12)
    s.text(36, 126, "4.5: 0 | 125, 155", "start", 12)
    s.text(36, 106, "5: 33 | 186, 63 | 220", "start", 12)
    s.text(36, 86, "8.5: 0 | 188, 212", "start", 12)
    s.text(36, 66, "(front board only)", "start", 12)


def throat_draw(s):
    s.rect(0, 0, 100, 173, PALE)
    slot(s, 50, 60, 18)
    s.line(0, 157.4, 100, 157.4, RED)
    s.text(50, 120, "18, 50 | 60", size=12)
    s.text(50, 160, "planed", size=11)
    size(s, 0, -10, 100, -10, "100", 0, -14)
    size(s, 112, 0, 112, 173, "173", 5, -3, "start")


def block_draw(s):
    y0 = 60 + math.sqrt(30.5 ** 2 - 21 ** 2)
    a = math.degrees(math.asin((y0 - 60) / 30.5))
    shape(s, [(0, 0), (15, 0), (15, 60)] + arc(50, 60, 30.5, 180, 180 - a, 12) + [(29, 173), (0, 173)], PLASTIC)
    hole(s, 50, 60, 60, "none", "#1b4fa0")
    s.text(52, 58, "roller 60", size=12)
    s.rect(29, 84, 8, 28, "rgb(235,235,200)")
    for z in (86, 92, 98, 104, 110):
        s.line(37, z, 52, z, "#666", 0.9)
    s.text(56, 100, "brush, 20 wide", "start", 12)
    size(s, 0, 184, 29, 184, "29", 0, 4)
    size(s, 0, -8, 15, -8, "15", 0, -11)
    size(s, -10, 0, -10, 60, "60", -4, -3, "end")
    size(s, -10, 60, -10, 173, "113", -4, -3, "end")
    s.line(30, 83, 62, 126, "#666", 0.8)
    s.text(64, 126, "curve of 30.5", "start", 12)


def section_draw(s, slopes=True):
    """The hopper across the row: heights from the lower end of the throat."""
    for a in (-1, 1):
        f = lambda pts: [(a * x, z) for x, z in pts]
        shape(s, f([(10, 0), (28, 0), (28, 157.4), (10, 173)]), PALE)
        if slopes:
            shape(s, f([(10, 173), (77.5, 250), (77.5, 222.7), (23.6, 161.2)]), BLUE)


def hopper_plan(c, spots):
    """Step 4."""
    s = Sheet(150, 372, 1.05)
    s.text(-120, 288, "end board C from outside; from the middle | from the lower end", "start", 13)
    board_draw(s)
    d = Sheet(530, 330, 1.12)
    d.text(-15, 190, "throat plate D", "start", 13)
    throat_draw(d)
    b = Sheet(790, 330, 1.12)
    b.text(-45, 206, "front block H from the side", "start", 13)
    block_draw(b)
    e = Sheet(480, 602, 0.95)
    section_draw(e)
    e.text(90, 190, "across: slopes E lie on the planed tops of D", "start", 12)
    e.text(90, 172, "D falls 15.6 to the outside", "start", 12)
    e.text(90, 146, "E: long face 102.5; upper end sawn at 45", "start", 12)
    e.text(90, 128, "and planed until it lies flat to the side plate", "start", 12)
    size(e, -10, 60, 10, 60, "20", 0, 4)
    e.text(0, 20, "seed", size=11)
    e.text(-90, 100, "rear block: the same, without a brush", "end", 12)
    return s.out + d.out + b.out + e.out


def opener_draw(s):
    shape(s, [(0, 20), (20, 0), (306, 0), (306, 40), (20, 40)], STEEL)
    shape(s, arc(238, 20, 4.25, 90, 270) + arc(287, 20, 4.25, -90, 90), "white", RED, 1.4)
    for x, t in ((50, "10"), (60, "20"), (70, "30")):
        s.line(x, 0, x, 40, "#1b4fa0", 1.2)
        s.text(x, 45, t, size=11)
    size(s, 0, -12, 238, -12, "238", 0, -14)
    size(s, 238, -12, 287, -12, "49", 0, -14)
    size(s, 0, -34, 306, -34, "306", 0, -14)
    size(s, 0, 56, 20, 56, "20", 0, 4)
    s.text(262, 46, "slot 8.5", size=12)


def opener_plan(c, spots):
    """Step 5."""
    s = Sheet(70, 222, 2.3)
    s.text(0, 66, "opener K: flat bar 40 x 4. Point below, slot above", "start", 13)
    opener_draw(s)
    s.text(90, 25, "blue: scratches for the depth, 50, 60 and 70 from the point;", "start", 12)
    s.text(90, 17, "read them at the lower end of the front board", "start", 12)
    v = Sheet(120, 560, 1.5)
    v.text(-20, 128, "cover F from inside", "start", 13)
    v.rect(0, 0, 70, 110, GREEN)
    hole(v, 35, 40, 26)
    shape(v, [(19, 0), (51, 0), (51, 40)] + arc(35, 40, 16, 0, -180) + [(19, 0)], BLUE)
    for x in (10, 60):
        for z in (15, 95):
            hole(v, x, z, 4.5)
    v.text(80, 88, "screws 4.5: 10 and 60 | 15 and 95", "start", 12)
    v.text(80, 60, "hole 26 at 35 | 40 for the nut", "start", 12)
    v.text(80, 20, "blue: plug G glued on, 32 wide,", "start", 12)
    v.text(80, 9, "hollow of 32 round the same middle:", "start", 12)
    v.text(80, -2, "it fills the slot and holds the bearing up", "start", 12)
    size(v, 0, -12, 70, -12, "70", 0, -12)
    size(v, -10, 0, -10, 110, "110", -4, -3, "end")
    q = Sheet(690, 480, 2.0)
    q.text(-20, 62, "axle, right half, seen from the front", "start", 13)
    q.rect(-9.5, -30, 19, 60, PLASTIC)
    q.rect(9.5, -8, 21.5, 16, "rgb(235,235,200)")
    q.rect(31, -48, 18, 96, PALE)
    q.rect(49, -18, 3, 36, STEEL)
    q.rect(52, -9.5, 12, 19, STEEL)
    q.rect(73.5, -9.5, 12, 19, STEEL)
    q.rect(77.5, 16, 18, 30, PALE)
    q.rect(85.5, -16, 10, 32, "white", RED)
    q.rect(95.5, -9.5, 12, 19, STEEL)
    q.rect(95.5, 13, 18, 33, GREEN)
    q.rect(95.5, -46, 18, 33, GREEN)
    q.rect(77.5, -46, 18, 30, BLUE)
    q.line(-14, 0, 111, 0, "#555", 0.8)
    q.text(0, 34, "roller", size=11)
    q.text(20, 12, "tube", size=11)
    q.text(40, 51, "disc", size=11)
    q.text(86, 51, "side", size=11)
    q.text(107, 51, "cover", size=11)
    q.text(86, -53, "plug", size=11)
    q.text(51, -30, "washer,", "start", 11)
    q.text(51, -36, "nut", "start", 11)
    return s.out + v.out + q.out


def sheet_two(c):
    """Drawing SD-002."""
    a = Sheet(80, 285, 0.92)
    a.text(-20, 240, "side plate A, 2 pieces", "start", 13)
    side_draw(a, c)
    b = Sheet(150, 625, 1.0)
    b.text(-90, 285, "end board C, 2", "start", 13)
    board_draw(b)
    d = Sheet(420, 625, 1.0)
    d.text(-10, 186, "throat plate D, 2", "start", 13)
    throat_draw(d)
    e = Sheet(640, 625, 1.0)
    e.text(-15, 205, "block H, 2 (brush in front only)", "start", 13)
    block_draw(e)
    f = Sheet(710, 130, 0.74)
    f.text(0, 78, "opener K", "start", 13)
    shape(f, [(0, 20), (20, 0), (306, 0), (306, 40), (20, 40)], STEEL)
    shape(f, arc(238, 20, 4.25, 90, 270) + arc(287, 20, 4.25, -90, 90), "white", RED, 1.4)
    size(f, 0, -14, 306, -14, "306, slot 238 to 287", 0, -20)
    return a.out + b.out + d.out + e.out + f.out


def sheet_three(c):
    """Drawing SD-003: cut along the row through the middle, in soil."""
    s = Sheet(-840, 545, 1.55)
    s.rect(558, -58, 580, 58, "rgb(232,222,205)", "none")
    s.line(558, 0, 728, 0)
    shape(s, [(732, 1), (796, 1), (780, -22.5), (732, -22.5)], "white", "none")
    shape(s, [(562, 60), (880, 60), (880, 290), (562, 290)], "none", "#999", 0.9, "6 4")
    hole(s, 800, 100, 200, "none", "#999")
    for x in (732, 850):
        s.rect(x, 40, 18, 250, GREEN)
    m = lambda pts, a: [(750 + x if a > 0 else 850 - x, z + 40) for x, z in pts]
    y0 = 60 + math.sqrt(30.5 ** 2 - 21 ** 2)
    a0 = math.degrees(math.asin((y0 - 60) / 30.5))
    prof = [(0, 0), (15, 0), (15, 60)] + arc(50, 60, 30.5, 180, 180 - a0, 12) + [(29, 173), (0, 173)]
    shape(s, m(prof, 1), PLASTIC)
    shape(s, m(prof, -1), PLASTIC)
    hole(s, 800, 100, 60, "white", "#333")
    for j in range(12):
        a = 2 * math.pi * (j + 0.5) / 12
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        shape(s, [(800 + u[0] * r + v[0] * t, 100 + u[1] * r + v[1] * t) for r, t in ((30, -4.5), (24, -4.5), (24, 4.5), (30, 4.5))], "rgb(150,190,120)" if 1 <= j <= 6 else "white")
    hole(s, 800, 100, 12, STEEL, "#333")
    s.rect(779, 124, 8, 28, "rgb(235,235,200)")
    for z in (127, 132, 137, 142, 147):
        s.line(787, z, 801, z, "#666", 1)
    shape(s, [(728, -22.5), (732, -22.5), (732, 283.5), (728, 283.5)], STEEL)
    for z in (228, 252):
        s.rect(710, z - 4, 40, 8, STEEL)
        s.rect(750, z - 9, 3, 18, STEEL)
        s.rect(718, z - 6.5, 8, 13, STEEL)
    for x, z in ((768, 78), (767, 45), (768, 12), (764, -16)):
        hole(s, x, z, 7, "rgb(150,190,120)", "#333")
    s.text(600, 306, "way of the drill: to the left. Grey broken lines: side plate and press disc", "start", 13)
    for x, z, t, a, b in ((980, 250, "hopper", 830, 240), (980, 150, "brush holds back what lies on top", 800, 147), (980, 100, "roller turns with the press discs", 826, 100), (980, 50, "seed falls in front, right behind the opener", 772, 45)):
        s.line(a, b, x - 90, z + 3, "#666", 0.8)
        s.text(x - 86, z, t, "start", 12)
    s.text(700, 180, "opener", "end", 12)
    s.line(702, 183, 728, 183, "#666", 0.8)
    size(s, 715, -22.5, 715, 0, "22.5", -5, -3, "end")
    s.text(905, -30, "the discs press the furrow shut, the chain draws soil over it", "start", 12)
    return s.out


PLANS = {"cut": cut_plan, "roller": roller_plan, "side": side_plan, "hopper": hopper_plan, "opener": opener_plan}


def prism(poly, y, thick):
    """A flat convex piece standing in the plane y."""
    n = len(poly)
    verts = [[a, y, b] for a, b in poly] + [[a, y + thick, b] for a, b in poly]
    return verts, [list(range(n)), list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]


def along(poly, x, length):
    """A piece with the section poly (across, up), lying along the row."""
    verts, faces = prism(poly, x, length)
    return [[b, a, z] for a, b, z in verts], faces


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
    yo = c["inner"] / 2 + c["ply"]
    for n, (title, old, new, mode, apart) in enumerate(STEPS, 1):
        shapes = []
        for p in res["parts"]:
            i = p["id"]
            fresh = any(i.startswith(k) for k in new)
            if not fresh and not any(i.startswith(k) for k in old):
                continue
            verts, faces = [list(a) for a in p["vertices"]], p["faces"]
            y = min(a[1] for a in verts)
            if i.startswith("slope") or i.startswith("throat"):
                sign = -1 if i.endswith("-l") else 1
                sec = [(10, 213), (77.5, 290), (77.5, 262.7), (23.6, 201.2)] if i.startswith("slope") else [(10, 40), (28, 40), (28, 197.4), (10, 213)]
                verts, faces = along([(sign * a, b) for a, b in sec], spots["XF"], c["chan_l"])
            if i.startswith("disc") or i in ("roller", "hoe-wheel"):
                r = {"r": c["roller_d"], "h": params["hoe"]["wheel_d"]["value"]}.get(i[0], c["disc_d"]) / 2
                cx, cz = (sum(a[k] for a in p["vertices"]) / len(p["vertices"]) for k in (0, 2))
                wide = max(a[1] for a in p["vertices"]) - y
                verts, faces = prism([(cx + r * math.cos(k * math.pi / 18), cz + r * math.sin(k * math.pi / 18)) for k in range(36)], y, wide)
            if n == 8 and i in ("pivot", "stop"):  # the end that shows: nut and rod
                cx, cz = (sum(a[k] for a in p["vertices"]) / len(p["vertices"]) for k in (0, 2))
                verts, faces = prism([(cx + 11 * math.cos(k * math.pi / 3), cz + 11 * math.sin(k * math.pi / 3)) for k in range(6)], -yo - 15, 15)
            for k, (dy, dz) in apart.items():
                if i.startswith(k):
                    verts = [[a, b + dy, h + dz] for a, b, h in verts]
            steel = "steel" in p["material"] or p["material"] == "bought" or i.startswith("hoe-")
            shapes.append({"id": i, "verts": verts, "faces": faces, "colour": ORANGE if fresh else GREY if steel else WOOD})
        body = []
        if shapes:
            shapes = arrange(shapes)
            if n == 8:  # let into the pole: drawn over it
                top = [s for k in ("hoe-pole", "hoe-grip") for s in shapes if s["id"] == k]
                last = [s for s in shapes if s["id"] in ("hoe-cheek-l", "hoe-polepin", "hoe-axle", "hoe-pack-l")]
                near = [s for s in shapes if s["id"] in ("side-l", "cover-l", "pivot", "stop")]
                shapes = [s for s in shapes if s not in top + last + near] + top + last + near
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
                if s["id"] == "side-l" and n < 8:  # slot and holes on the near side plate
                    y = min(p[1] for p in s["verts"])
                    face([[a, y, b] for a, b in [(784, 60)] + arc(800, 100, 16, 180, 0) + [(816, 60)]], "white")
                    for x, z, r in ((300, 165, 6.25), (300, 225, 10)):
                        face([[a, y, b] for a, b in arc(x, z, r, 0, 360)], "white")
                if s["id"] == "cover-l":
                    y = min(p[1] for p in s["verts"])
                    face([[a, y, b] for a, b in arc(800, 100, 13, 0, 360)], "white")
        if mode:
            body += PLANS[mode](c, spots)
        page("Step %d: %s" % (n, title), body, "Dimensions in mm." if mode else "New parts in orange.", "construction/figures/step-%d.svg" % n)
    page("SD-002 Parts", sheet_two(c), "Dimensions in mm.", "design/drawings/SD-002-parts.svg", 960, 700)
    page("SD-003 Cut along the row, opener 22.5 deep", sheet_three(c), "Dimensions in mm.", "design/drawings/SD-003-section.svg", 960, 680)
    print("wrote %d step drawings, SD-002 and SD-003" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
