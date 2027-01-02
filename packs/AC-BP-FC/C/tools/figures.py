# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show sawing, drilling and the shaft; the others are isometric, seen from the front and the wheel's side.
New parts are orange. Also writes design/drawings/FC-002-parts.svg and FC-003-section.svg.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

LEFT = ["side-l", "batten-l", "bearing-l", "rail-l", "leg-l"]
RIGHT = ["side-r", "batten-r", "bearing-r", "rail-r", "leg-r"]
SHAFT = ["drum", "shaft", "tube-", "stop-"]
BOX = ["front-", "back-", "breaker"]
WHEEL = ["wheel", "grip", "tread"]
# title, parts in place, new parts, flat drawing, parts drawn apart: {id start: across, to the wheel}
STEPS = [
    ("Saw timber, aspen, plywood, plastic and rod", [], [], "cut", {}),
    ("Make the drum", [], [], "drum", {}),
    ("Drill side boards, bearings, breaker plate and wheel", [], [], "drill", {}),
    ("Build the two side frames", [], LEFT + RIGHT, "", dict({k: 420 for k in RIGHT}, **{"bearing-l": 60, "bearing-r": 500})),
    ("Put the drum on its shaft", [], [], "shaft", {}),
    ("Join the box round the drum", LEFT + RIGHT, BOX + SHAFT, "", dict({k: 330 for k in RIGHT}, **{})),
    ("Close the frame, put on wheel, handle and tread", LEFT + RIGHT + BOX + SHAFT, WHEEL + ["stretcher-"], "", {}),
    ("Make the pusher and set the gap", LEFT + RIGHT + BOX + SHAFT + WHEEL + ["stretcher-"], ["pusher"], "", {}),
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


PLASTIC, ASPEN = "rgb(236,236,240)", "rgb(226,214,180)"


def round_teeth(s, n, r, fill="#888"):
    for j in range(n):
        a = 2 * math.pi * j / n
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        shape(s, [(u[0] * q + v[0] * t, u[1] * q + v[1] * t) for q, t in ((r, -4.7), (r + 4, -3), (r + 4, 3), (r, 4.7))], fill)


def cut_plan(c, spots):
    """Step 1."""
    s = Sheet(40, 88, 0.16)
    s.text(0, 30, "spruce C24 45 x 95, one of 5400", "start", 13)
    s.rect(0, -95, 5400, 95, "white")
    x = 0
    for ln, label in [(680, "A")] * 4 + [(600, "B")] * 3 + [(402, "C")] * 2:
        s.rect(x, -95, ln, 95, PALE)
        s.text(x + ln / 2, -75, "%s  %d" % (label, ln), size=12)
        x += ln + 3
    b = Sheet(40, 340, 0.37)
    b.text(0, 560, "aspen boards 28 x 80 x 1200, five", "start", 13)
    y = 460
    for row in ([(206, "D  206")] * 5, [(206, "D  206")] * 5, [(166, "E  166")] * 7, [(166, "E")] * 3 + [(156, "F  156")] * 2):
        b.rect(0, y, 1200, 80, "white")
        x = 0
        for ln, label in row:
            b.rect(x, y, ln, 80 if label[0] != "F" else 70, BLUE if label[0] == "D" else GREEN if label[0] == "E" else PALE)
            b.text(x + ln / 2, y + 26, label, size=12)
            x += ln + 3
        y -= 110
    for k in range(2):
        z = y + 42 - 42 * k
        b.rect(0, z, 1200, 38, "white")
        for j in range(3):
            b.rect(323 * j, z, 320, 38, ASPEN)
            b.text(323 * j + 160, z + 8, "G  batten 320" if j < 2 else "G  spare", size=11)
        if k == 0:
            b.rect(969, z, 220, 38, PALE)
            b.text(1079, z + 8, "H  220", size=11)
    p = Sheet(520, 340, 0.42)
    p.text(0, 505, "plastic (PE-HD) 20: 500 x 370", "start", 13)
    p.rect(0, 0, 500, 370, "white")
    for i in range(4):
        for j in range(2):
            p.rect(118 * i, 118 * j, 115, 115, "white")
            hole(p, 118 * i + 57, 118 * j + 57, 110, PLASTIC, "#333")
            p.text(118 * i + 57, 118 * j + 50, "J", size=12)
    p.rect(0, 240, 164, 120, PLASTIC)
    p.text(82, 300, "K  breaker", size=12)
    p.text(82, 270, "164 x 120", size=12)
    for x in (170, 254):
        p.rect(x, 240, 80, 80, PLASTIC)
        p.text(x + 40, 270, "L  80", size=12)
    p.text(0, 400, "J  eight discs, round 112, later 110", "start", 12)
    w = Sheet(770, 340, 0.42)
    w.text(0, 470, "birch plywood 18", "start", 13)
    w.text(0, 435, "390 x 1176", "start", 12)
    v = Sheet(770, 320, 0.13)
    v.rect(0, 0, 390, 1176, "white")
    for k in range(3):
        hole(v, 195, 195 + 393 * k, 380, BLUE, "#333")
        v.text(195, 175 + 393 * k, "M", size=12)
    v.text(430, 560, "3 M,", "start", 12)
    v.text(430, 440, "round 380", "start", 12)
    r = Sheet(40, 520, 0.5)
    r.text(0, 90, "stainless rod M16 x 1000", "start", 13)
    r.rect(0, 40, 1000, 30, "white")
    for x, ln, t in ((0, 395, "N  shaft 395"), (398, 193, "O  handle 193")):
        r.rect(x, 40, ln, 30, STEEL)
        r.text(x + ln / 2, 46, t, size=12)
    r.text(0, 5, "stainless rod M5: 2 Q of 60", "start", 12)
    r.text(420, 5, "plastic pipe 25: 1 R of 100", "start", 12)
    r.text(0, -45, "stainless tube 20 x 1.5 (three times as long):", "start", 13)
    x = 0
    for ln in (54, 54, 29):
        r.rect(x, -95, 3 * ln, 30, STEEL)
        r.text(x + 1.5 * ln, -89, "P %d" % ln, size=12)
        x += 3 * ln + 9
    return s.out + b.out + p.out + w.out + v.out + r.out


def disc_draw(s):
    hole(s, 0, 0, 110, PLASTIC, "#333")
    round_teeth(s, 4, 55)
    for j in range(4):  # the second ring, behind
        a = math.radians(45 + 90 * j)
        s.line(55 * math.cos(a), 55 * math.sin(a), 59 * math.cos(a), 59 * math.sin(a), "#1b4fa0", 4)
    hole(s, 0, 0, 16.5)
    for j in range(3):
        a = math.radians(30 + 120 * j)
        hole(s, 19 * math.cos(a), 19 * math.sin(a), 5)


def end_draw(s):
    hole(s, 0, 0, 110, PLASTIC, "#333")
    hole(s, 0, 0, 50, "rgb(225,228,234)")
    s.rect(-30, -2.5, 60, 5, "white", RED)
    hole(s, 0, 0, 16.5)


def drum_plan(c, spots):
    """Step 2."""
    s = Sheet(170, 198, 1.9)
    s.text(-70, 72, "disc J from the side", "start", 13)
    disc_draw(s)
    s.text(-70, -74, "grey: teeth of the near ring; blue: far ring, turned by 45", "start", 12)
    s.text(-70, -83, "three screws 5 x 50, 19 from the middle, hold the next two discs;", "start", 12)
    s.text(-70, -92, "each disc turns them by 40; the last three go in from the right", "start", 12)
    e = Sheet(560, 198, 1.9)
    e.text(-70, 72, "left end of the drum", "start", 13)
    end_draw(e)
    e.text(66, 20, "recess 50, 4 deep,", "start", 12)
    e.text(66, 12, "at both ends", "start", 12)
    e.text(66, -8, "groove 5 wide, 60 long,", "start", 12)
    e.text(66, -16, "6 deep below the recess,", "start", 12)
    e.text(66, -24, "at this end only", "start", 12)
    f = Sheet(70, 555, 1.9)
    f.text(0, 80, "teeth unrolled: eight discs across, a quarter turn up", "start", 13)
    for k in range(8):
        f.rect(20 * k, 0, 20, 75, PLASTIC)
        for ring in (0, 1):
            for z in (0, 86.4):
                q = z + 43.2 * ring + (21.6 if k % 2 else 0)
                if q < 74:
                    hole(f, 20 * k + 5 + 10 * ring, q + 1, 10, "#aaa", "#333")
    size(f, 0, -8, 20, -8, "20", 0, -8)
    size(f, 0, -20, 160, -20, "160", 0, -8)
    g = Sheet(470, 555, 1.9)
    g.text(0, 60, "one tooth", "start", 13)
    g.rect(0, 0, 90, 26, PLASTIC)
    shape(g, [(41.6, 26), (48.4, 26), (46.7, 0), (45, -3), (43.3, 0)], "white", RED)
    shape(g, [(40, 26), (50, 26), (50, 28), (48, 30), (42, 30), (40, 28)], STEEL)
    g.text(100, 24, "pan head stands 4 above the drum", "start", 12)
    g.text(100, 14, "screw 5 x 30, stainless, bored 3.5", "start", 12)
    g.text(100, 4, "rings 5 and 15 from the disc's face", "start", 12)
    g.text(0, -20, "Turn the drum on its rod with sandpaper", "start", 12)
    g.text(0, -29, "to 110 before the teeth go in.", "start", 12)
    return s.out + e.out + f.out + g.out


def wall_draw(s):
    for k in range(5):
        s.rect(-93, -120 + 80 * k, 206, 80, GREEN)
    hole(s, 0, 0, 30)
    s.rect(-40, -40, 80, 80, "none", "#1b4fa0", "5 4")
    for x in (-93, 75):
        s.rect(x, -40, 38, 320, "none", "#1b4fa0", "5 4")
    for k in range(5):
        for z in (20, 60):
            for x in (-79, 99):
                hole(s, x, -120 + 80 * k + z, 5)


def breaker_draw(s):
    s.rect(0, 0, 164, 120, PLASTIC)
    for x in (20, 144):
        for y in (20, 100):
            hole(s, x, y, 12, "rgb(225,228,234)")
            hole(s, x, y, 6.5)


def bearing_draw(s):
    s.rect(0, 0, 80, 80, PLASTIC)
    hole(s, 40, 40, 20.5)
    for x in (12, 68):
        for y in (12, 68):
            hole(s, x, y, 5)


def wheel_draw(s):
    hole(s, 0, 0, 380, BLUE, "#333")
    s.rect(-30, -2.5, 60, 5, "white", RED)
    hole(s, 0, 0, 16.5)
    hole(s, 155, 0, 32, "none", "#1b4fa0")
    hole(s, 155, 0, 16.5)


def drill_plan(c, spots):
    """Step 3."""
    s = Sheet(150, 412, 0.95)
    s.text(-100, 312, "side wall, five boards D, two alike", "start", 13)
    wall_draw(s)
    s.text(-100, -140, "hole 30: 93 from the back edge, middle of board 2;", "start", 12)
    s.text(-100, -156, "red: 5 for the long corner screws, bored through batten", "start", 12)
    s.text(-100, -172, "or rail too: 14 from the edge, 20 and 60 up each board", "start", 12)
    size(s, -93, 286, 0, 286, "93", 0, 4)
    size(s, 0, 286, 113, 286, "113", 0, 4)
    b = Sheet(400, 220, 0.95)
    b.text(0, 134, "breaker plate K", "start", 13)
    breaker_draw(b)
    b.text(0, -20, "4 of 6.5, 20 from the edges,", "start", 12)
    b.text(0, -36, "sunk for the heads on the drum's side", "start", 12)
    q = Sheet(400, 420, 0.95)
    q.text(0, 94, "bearing block L, 2", "start", 13)
    bearing_draw(q)
    q.text(0, -20, "20.5 in the middle,", "start", 12)
    q.text(0, -36, "4 of 5, 12 from the edges, sunk", "start", 12)
    w = Sheet(770, 330, 0.8)
    w.text(-190, 210, "wheel, three M glued; from outside", "start", 13)
    wheel_draw(w)
    size(w, 0, -40, 155, -40, "155", 0, -20)
    w.text(-190, -225, "groove 5 wide, 60 long, 6 deep, outside;", "start", 12)
    w.text(-190, -245, "blue: recess 32, 20 deep, on the inside", "start", 12)
    return s.out + b.out + q.out + w.out


def shaft_plan(c, spots, ox=370, oy=320, k=1.55, note=True):
    """Step 5: along the shaft, cut open. y runs to the right."""
    s = Sheet(ox, oy, k)
    for a in (-1, 1):
        r = lambda y, z, w, h, col, line="#333": s.rect(y if a > 0 else -y - w, z, w, h, col, line)
        for z0, h in ((15, 45), (-60, 45)):
            r(83, z0, 28, h, GREEN)
        for z0, h in ((10.2, 29.8), (-40, 29.8)):
            r(111, z0, 20, h, PLASTIC)
        for z0 in (8, -10):
            r(79, z0, 54, 2, STEEL)
        r(133, -25, 3, 50, STEEL)
    for j in range(8):
        s.rect(-80 + 20 * j, -55, 20, 110, PLASTIC)
        for q in (5, 15):
            for z in (55, -59):
                s.rect(-80 + 20 * j + q - 4, z, 8, 4, "#999")
    for a in (-1, 1):
        s.rect(-80 if a < 0 else 76, -25, 4, 50, "white")
        s.rect(-79 if a < 0 else 76, -25, 3, 50, STEEL)
    s.rect(-76, -30, 6, 60, "white", RED)
    for z in (8, -10):
        s.rect(136, z, 29, 2, STEEL)
    s.rect(165, -95, 54, 190, BLUE)
    s.rect(213, -30, 6, 60, "white", RED)
    s.rect(219, -25, 3, 50, STEEL)
    s.rect(-154, -8, 395, 16, "rgb(215,218,222)")
    s.rect(-76, -30, 6, 60, "rgb(250,190,190)", RED)
    s.rect(213, -30, 6, 60, "rgb(250,190,190)", RED)
    for y in (-152, 222):
        s.rect(y, -13.5, 16, 27, STEEL)
    s.line(-160, 0, 248, 0, "#555", 0.6)
    s.text(0, 20, "drum", size=13)
    s.text(192, 70, "wheel", size=12)
    s.text(97, 64, "wall", size=12)
    s.text(-97, 64, "wall", size=12)
    s.text(121, 44, "L", size=12)
    s.text(-121, 44, "L", size=12)
    size(s, -80, -72, 80, -72, "160", 0, -12)
    size(s, -154, -112, 241, -112, "395", 0, -12)
    if not note:
        return s.out
    for y, z, x2, z2, t in ((-73, 30, -60, 92, "cross pin Q in its groove"), (-134, 25, -150, 92, "stop washer"), (216, 30, 235, 110, "cross pin Q")):
        s.line(y, z, x2, z2 - 3, "#666", 0.8)
        s.text(x2, z2, t, "middle", 12)
    s.text(-154, -30, "lock nut", "middle", 12)
    t = Sheet(60, 580, 1)
    t.text(0, 30, "Order from the left: lock nut, washer, sleeve P 54, washer, [pin] drum, washer, sleeve P 54, washer, sleeve P 29,", "start", 13)
    t.text(0, 10, "wheel [pin], washer, lock nut. Holes of 5 for the pins: 81 and 370 from the left end of the rod.", "start", 13)
    return s.out + t.out


def section_draw(s):
    """Across the shaft, seen from the side without the wheel; front to the right."""
    for k in range(5):
        for x in (-93, 85):
            s.rect(x, -120 + 80 * k, 28, 80, GREEN)
    hole(s, 0, 0, 110, PLASTIC, "#333")
    round_teeth(s, 8, 55)
    hole(s, 0, 0, 16, STEEL, "#333")
    s.rect(63.4, -40, 20, 120, PLASTIC)
    s.rect(83.4, -20, 1.6, 12, "#333")
    s.rect(83.4, 60, 1.6, 12, "#333")
    for z in (-20, 60):
        s.rect(70, z - 3, 52, 6, STEEL)
        s.rect(114, z - 5, 5, 10, STEEL)
    apple = "rgb(226,150,120)"
    for x, z, d in ((24, 98, 74), (-22, 140, 66), (45, 168, 70)):
        hole(s, x, z, d, apple, "#333")
    for x, z in ((66, -62), (48, -78), (60, -100), (30, -95), (45, -125)):
        hole(s, x, z, 7, apple, "#333")
    pts = arc(0, 0, 30, 150, 40)
    for a, b in zip(pts, pts[1:]):
        s.line(a[0], a[1], b[0], b[1], RED, 2)
    x, z = pts[-1]
    shape(s, [(x + 6, z - 9), (x - 6, z - 2), (x + 3, z + 5)], RED, RED)


def sheet_two(c):
    """Drawing FC-002."""
    s = Sheet(135, 340, 0.85)
    s.text(-95, 294, "side wall, 2", "start", 13)
    wall_draw(s)
    size(s, -93, -132, 113, -132, "206", 0, -20)
    d = Sheet(350, 150, 0.85)
    d.text(-60, 72, "drum, left end", "start", 13)
    end_draw(d)
    e = Sheet(500, 150, 0.85)
    e.text(-60, 72, "disc with teeth, 8", "start", 13)
    disc_draw(e)
    b = Sheet(285, 395, 0.85)
    b.text(0, 132, "breaker plate, 164 x 120", "start", 13)
    breaker_draw(b)
    q = Sheet(480, 395, 0.85)
    q.text(0, 92, "bearing, 2, 80 x 80", "start", 13)
    bearing_draw(q)
    w = Sheet(780, 270, 0.7)
    w.text(-190, 205, "wheel, 54 thick", "start", 13)
    wheel_draw(w)
    size(w, 0, -40, 155, -40, "155", 0, -22)
    return s.out + d.out + e.out + b.out + q.out + w.out + shaft_plan(c, {}, 430, 590, 0.78, False)


def sheet_three(c, spots):
    """Drawing FC-003."""
    s = Sheet(400, 440, 1.25)
    section_draw(s)
    for x, z, t, a, b in ((150, 200, "hopper, halved apples", 60, 180), (150, 60, "bolts M6, washers as shims", 119, 60), (150, 20, "breaker plate", 83, 25), (150, -60, "bits of 3 to 6 fall out below", 70, -62), (150, -100, "skirt", 113, -100)):
        s.line(a, b, x - 4, z + 3, "#666", 0.8)
        s.text(x, z, t, "start", 13)
    size(s, -130, -120, -130, 280, "400", -6, -3, "end")
    size(s, -65, 292, 85, 292, "150", 0, 5)
    size(s, 59, -140, 63.4, -140, "4.4", 0, -14)
    s.line(59, -135, 59, 0, "#999", 0.6)
    s.line(63.4, -135, 63.4, -40, "#999", 0.6)
    size(s, -65, -140, -59, -140, "6", 0, -14)
    s.text(-150, 40, "shaft 720 above", "end", 12)
    s.text(-150, 28, "the floor", "end", 12)
    return s.out


PLANS = {"cut": cut_plan, "drum": drum_plan, "drill": drill_plan, "shaft": shaft_plan}


def prism(poly, y, thick):
    """A flat convex piece standing in the plane y."""
    n = len(poly)
    verts = [[a, y, b] for a, b in poly] + [[a, y + thick, b] for a, b in poly]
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
            fresh = any(i.startswith(k) for k in new)
            if not fresh and not any(i.startswith(k) for k in old):
                continue
            verts, faces = [list(a) for a in p["vertices"]], p["faces"]
            if i.split("-")[0] in ("drum", "shaft", "tube", "stop", "wheel", "grip"):  # round, with more sides
                lo, hi = [min(a[k] for a in verts) for k in range(3)], [max(a[k] for a in verts) for k in range(3)]
                r, many = (hi[0] - lo[0]) / 2, 36 if i in ("drum", "wheel") else 12
                verts, faces = prism([(lo[0] + r + r * math.cos(k * 2 * math.pi / many), lo[2] + r + r * math.sin(k * 2 * math.pi / many)) for k in range(many)], lo[1], hi[1] - lo[1])
            far = [d for k, d in apart.items() if i.startswith(k)]
            verts = [[-a, -b - (far[-1] if far else 0), h] for a, b, h in verts]  # turned round: front and wheel face the reader
            steel = "steel" in p["material"] or "plastic" in p["material"]
            shapes.append({"id": i, "verts": verts, "faces": faces, "colour": ORANGE if fresh else GREY if steel else WOOD})
        body = []
        if shapes:
            shapes = arrange(shapes)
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
        if mode:
            body += PLANS[mode](c, spots)
        page("Step %d: %s" % (n, title), body, "Dimensions in mm." if mode else "New parts in orange.", "construction/figures/step-%d.svg" % n)
    page("FC-002 Parts and shaft", sheet_two(c), "Dimensions in mm.", "design/drawings/FC-002-parts.svg", 960, 750)
    page("FC-003 Cut across the shaft, seen from the side without the wheel", sheet_three(c, spots), "Dimensions in mm.", "design/drawings/FC-003-section.svg", 960, 690)
    print("wrote %d step drawings, FC-002 and FC-003" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
