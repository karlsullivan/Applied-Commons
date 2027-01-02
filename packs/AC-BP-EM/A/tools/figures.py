# SPDX-License-Identifier: GPL-3.0-or-later
"""Step drawings for construction/instructions.md, from design/model.json.

    python3 tools/figures.py [PACK_DIR]

Flat drawings show sawing, wiring and testing; the others are isometric. New parts are orange. Also writes
design/drawings/EM-002-wiring.svg.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import model  # noqa: E402

BOARDS = ["back", "arm", "gusset"]
STACK = ["saucer-", "rod-", "sensor"]
# title, parts in place, new parts, flat drawing, parts drawn apart: {id start: up}
STEPS = [
    ("Saw the boards, rods and tubes, open the saucers", [], [], "cut", {}),
    ("Solder the circuit board", [], [], "wiring", {}),
    ("Load the firmware", [], [], "load", {}),
    ("Fit the box", [], [], "case", {}),
    ("Join the air sensor to its cable", [], [], "joint", {}),
    ("Check the sensors in ice water and over salt", [], [], "check", {}),
    ("Build the shield", [], BOARDS + STACK, "", {"saucer-1": -40, "saucer-2": -70, "saucer-3": -100, "saucer-4": -160, "saucer-5": -190, "sensor": -135, "rod-": 90}),
    ("Hang shield and box in place", ["wall"], BOARDS + STACK + ["case", "probe-"], "", {}),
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


def path(s, pts, colour="#333", width=1.6):
    s.out.append('<path d="M%s" fill="none" stroke="%s" stroke-width="%s"/>' % (" L".join("%.1f,%.1f" % s.at(*p) for p in pts), colour, width))


def label(s, x, y, t, anchor="start", size_=12):
    s.text(x, y - 4, t, anchor, size_)


BLUEW = "#1b4fa0"


def cut_plan(c, spots):
    """Step 1."""
    s = Sheet(40, 170, 1.25)
    s.text(0, 72, "sawn board 22 x 100", "start", 13)
    s.rect(0, -40, 700, 100, "white")
    for x, w, t in ((0, 240, "arm 240"), (244, 200, "back 200")):
        s.rect(x, -40, w, 100, PALE)
        s.text(x + w / 2 if x else 34, 24 if x else 44, t)
    s.rect(448, -40, 75, 75, GREEN)
    s.line(448, 35, 523, -40, RED, 1.4)
    s.text(470, -20, "gusset", size=12)
    s.text(530, 0, "75 x 75, sawn across", "start", 12)
    s.text(530, -16, "its corner: one half used", "start", 12)
    for y in (-25, 45):
        hole(s, 158, y, 8.5)
    s.text(150, 16, "8.5: 158 from the wall end,", size=12)
    s.text(150, 2, "35 each side of the middle", size=12)
    for x in (264, 424):
        for y in (-20, 40):
            hole(s, x, y, 5)
    s.text(344, -34, "4 screw holes 5, to the wall", size=12)
    r = Sheet(40, 300, 1.25)
    r.text(0, 20, "threaded rod M8", "start", 13)
    for x in (0, 204):
        r.rect(x, -8, 200, 16, STEEL)
        r.text(x + 100, -5, "200", size=12)
    r.text(440, 20, "tube 16 x 1: ten of 28", "start", 13)
    for k in range(10):
        r.rect(440 + 24 * k, -8, 20, 16, STEEL)
    q = Sheet(150, 470, 1.0)
    for x0, o, t in ((0, 0, "saucer 1: rod holes only"), (230, 40, "saucers 2 to 5: opening 40")):
        q.out += []
        for d, fill, line in ((150, "white", "#333"), (132, "none", "#999")):
            hole(q, x0, 0, d, fill, line)
        if o:
            hole(q, x0, 0, o)
        for y in (-35, 35):
            hole(q, x0, y, 8.5)
        q.text(x0, -98, t, size=12)
    q.text(0, 0, "35 | 35", size=12)
    z = Sheet(520, 470, 1.6)
    z.text(0, 50, "saucers stand upside down, cut through", "start", 13)
    for k in range(3):
        y = 30 - 30 * k
        shape(z, [(0, y - 20), (8, y), (142, y), (150, y - 20), (147, y - 20), (140, y - 2), (10, y - 2), (3, y - 20)], "white")
        for x in (32, 102):
            z.rect(x, y, 16, 28 if k else 12, STEEL)
    size(z, 170, 30, 170, 0, "30", 5, -3, "start")
    size(z, 170, 0, 170, -10, "", 0, 0)
    z.text(178, -8, "10 open", "start", 12)
    return s.out + r.out + q.out + z.out


def wiring(c, spots):
    """Step 2 and drawing EM-002."""
    s = Sheet(0, 640, 1.0)

    def res(x, y, t, up=True):
        """A resistor from the line at y to a 3V3 stub above it."""
        path(s, [(x, y), (x, y + 6)], RED)
        s.rect(x - 5, y + 6, 10, 22, "white")
        path(s, [(x, y + 28), (x, y + 34)], RED)
        s.line(x - 8, y + 34, x + 8, y + 34, RED, 2)
        s.text(x + 9, y + 12, t, "start", 11)
    s.rect(60, 90, 150, 480, BLUE)
    s.text(135, 545, "ESP32 board", size=14)
    s.text(135, 527, "on two sockets", size=12)
    rows = [("5V", 500), ("GND", 470), ("3V3", 440), ("21", 385), ("22", 335), ("25", 275), ("26", 220), ("27", 165), ("18", 130), ("19", 105)]
    rows = dict(rows)
    for t, y in rows.items():
        s.text(204, y - 4, t, "end", 13)
    s.text(66, 126, "23", "start", 13)

    def dot(x, y, colour="#333"):
        a, b = s.at(x, y)
        s.out.append('<circle cx="%.1f" cy="%.1f" r="3.5" fill="%s"/>' % (a, b, colour))
    # supply
    s.rect(620, 455, 130, 60, "white")
    s.text(685, 497, "terminal: USB lead", size=12)
    label(s, 628, 480, "5 V red")
    label(s, 628, 465, "GND black")
    path(s, [(210, 500), (560, 500), (560, 482), (620, 482)], RED)
    path(s, [(210, 470), (590, 470), (590, 463), (620, 463)])
    s.rect(400, 477, 8, 16, "white")
    path(s, [(404, 500), (404, 493)], RED)
    path(s, [(404, 477), (404, 470)])
    s.text(414, 480, "C1 100 uF, + to 5 V", "start", 11)
    path(s, [(210, 440), (330, 440)], RED)
    dot(330, 440, RED)
    s.text(340, 436, "3V3: every red bar and every V below", "start", 12)
    s.text(340, 452, "GND: every G below", "start", 12)
    # air sensor
    s.rect(620, 320, 130, 95, "white")
    s.text(685, 398, "terminal: air sensor", size=12)
    for t, y in (("V red", 380), ("SDA", 362), ("SCL", 344), ("G black", 328)):
        label(s, 628, y, t)
    path(s, [(210, 385), (560, 385), (560, 362), (620, 362)], BLUEW)
    path(s, [(210, 335), (560, 335), (560, 344), (620, 344)], BLUEW)
    res(300, 385, "R1 4.7k")
    res(430, 335, "R2 4.7k")
    s.rect(790, 330, 110, 75, GREEN)
    s.text(845, 385, "SHT4x board", size=12)
    s.text(845, 368, "1.2 m of cable", size=12)
    s.text(845, 350, "C2 100 nF, V to G", size=11)
    path(s, [(750, 365), (790, 365)], "#555", 5)
    for k, (pin, y) in enumerate((("25", 275), ("26", 220), ("27", 165)), 1):
        s.rect(620, y - 25, 130, 48, "white")
        s.text(685, y + 8, "terminal: probe %d" % k, size=12)
        label(s, 628, y - 4, "V red")
        label(s, 672, y - 4, "data yellow")
        label(s, 628, y - 18, "G black")
        path(s, [(210, y), (590, y), (590, y - 8), (620, y - 8)], "#b08a00")
        res(300 + 60 * k, y, "R%d 4.7k" % (k + 2))
        s.rect(790, y - 14, 110, 26, GREEN)
        s.text(845, y - 6, "DS18B20 probe", size=12)
        path(s, [(750, y - 1), (790, y - 1)], "#555", 4)
    # horn, lamp, button
    for y, r, t, x in ((130, "R6 100", "horn (passive)", 470), (105, "R7 330", "lamp, long leg here", 470)):
        path(s, [(210, y), (290, y)])
        s.rect(290, y - 5, 24, 10, "white")
        s.text(320, y + 5, r, "start", 11)
        path(s, [(314, y), (400, y)])
        s.rect(400, y - 9, 130, 18, GREEN)
        s.text(465, y - 4, t, size=12)
        path(s, [(530, y), (570, y)])
        s.text(576, y - 4, "G", "start", 12)
    path(s, [(60, 130), (36, 130), (36, 62), (400, 62)])
    s.rect(400, 53, 130, 18, GREEN)
    s.text(465, 58, "button", size=12)
    path(s, [(530, 62), (570, 62)])
    s.text(576, 58, "G", "start", 12)
    s.text(640, 104, "horn, lamp and button sit in the lid", "start", 12)
    s.text(640, 86, "on wires of 150", "start", 12)
    return s.out


def load_plan(c, spots):
    """Step 3."""
    s = Sheet(40, 600, 1.0)
    s.rect(0, 330, 430, 200, "rgb(245,245,245)")
    s.text(12, 505, "on the computer, in the pack's folder firmware", "start", 13)
    for k, t in enumerate(("python3 -m pip install esphome==2026.12.3", "cp secrets.example.yml secrets.yaml", "      then write your own words in secrets.yaml", "esphome -s name tunnel run monitor.yml", "      tunnel: your name for this box")):
        s.out.append('<text x="%.1f" y="%.1f" font-size="13" font-family="monospace" xml:space="preserve">%s</text>' % (*s.at(12, 470 - 26 * k), t))
    s.rect(120, 210, 90, 60, BLUE)
    s.text(165, 236, "ESP32", size=13)
    path(s, [(165, 330), (165, 270)], "#555", 4)
    s.text(180, 295, "USB lead, board not in its sockets", "start", 12)
    s.text(0, 175, "Never USB and the 5 V terminal at the same time.", "start", 13)
    s.rect(540, 60, 260, 470, "white", "#333")
    s.text(670, 505, "the phone", size=13)
    s.text(556, 475, "Wi-Fi ac-tunnel, then", "start", 12)
    s.text(556, 458, "http://192.168.4.1", "start", 12)
    for k, (a, b) in enumerate((("Air", "21.4 °C"), ("Humidity", "64 %"), ("Dew point", "14.3 °C"), ("Vapour deficit", "0.92 kPa"), ("Probe 1", "18.1 °C"), ("Air lowest", "6.8 °C"), ("Air highest", "31.2 °C"), ("Alarm", "none"), ("Air alarm below", "2.0 °C"), ("Air alarm above", "35.0 °C"))):
        y = 425 - 34 * k
        s.rect(552, y - 10, 236, 28, PALE if k < 8 else BLUE)
        s.text(560, y, a, "start", 12)
        s.text(780, y, b, "end", 12)
    s.text(540, 38, "example values; blue ones can be changed", "start", 12)
    return s.out


def case_plan(c, spots):
    """Step 4."""
    s = Sheet(80, 330, 2.2)
    s.text(-15, 118, "box from the front, lid off", "start", 13)
    s.rect(0, 0, 120, 80, "rgb(238,238,238)")
    s.rect(3, 3, 114, 74, "white")
    s.rect(24, 18, 70, 50, GREEN)
    s.rect(32, 34, 55, 28, BLUE)
    s.text(59, 46, "ESP32", size=12)
    s.text(59, 23, "terminals", size=12)
    size(s, 24, 86, 94, 86, "70", 0, 3)
    size(s, 0, 98, 120, 98, "120", 0, 3)
    size(s, 128, 0, 128, 80, "80", 3, -2, "start")
    for x in (28, 90):
        for y in (22, 64):
            hole(s, x, y, 3)
    b = Sheet(80, 490, 2.2)
    b.text(-15, 42, "underside: five glands in holes of 12", "start", 13)
    b.rect(0, 0, 120, 32, "rgb(238,238,238)")
    for k, t in enumerate(("USB", "air", "1", "2", "3")):
        hole(b, 16 + 22 * k, 16, 12)
        b.text(16 + 22 * k, -9, t, size=12)
    b.text(0, -18, "16, then 22 from one to the next", "start", 12)
    q = Sheet(540, 330, 2.2)
    q.text(0, 118, "lid from outside", "start", 13)
    q.rect(0, 0, 120, 80, "rgb(238,238,238)")
    for x, d, t in ((30, 5, "lamp 5"), (60, 0, "horn"), (90, 12, "button 12")):
        if d:
            hole(q, x, 40, d)
        q.text(x, 54, t, size=12)
    for k in range(3):
        hole(q, 56 + 4 * k, 40, 2)
    q.text(60, 24, "horn: glued behind three holes of 2,", size=12)
    q.text(60, 17, "so that rain stays out", size=12)
    q.text(0, -14, "30, 60 and 90 from the left, on the middle", "start", 12)
    q.text(0, -34, "Glands downwards. Cables make a loop below", "start", 12)
    q.text(0, -41, "the box, so that water drips off.", "start", 12)
    return s.out + b.out + q.out


def joint_plan(c, spots):
    """Step 5."""
    s = Sheet(60, 260, 1.5)
    s.text(0, 100, "air sensor, twice as large", "start", 13)
    s.rect(0, 0, 60, 80, GREEN)
    s.rect(24, 52, 12, 12, "#444")
    s.text(66, 58, "sensing chip: no varnish, no glue, no finger", "start", 12)
    cols = [("V", RED), ("G", "#333"), ("SDA", BLUEW), ("SCL", BLUEW)]
    for k, (t, col) in enumerate(cols):
        x = 9 + 14 * k
        hole(s, x, 8, 4, "white", "#333")
        s.text(x, 15, t, size=9)
        path(s, [(x, 6), (x, -10), (30 + (k - 1.5) * 4, -34)], col, 2)
    path(s, [(30, -34), (30, -70)], "#555", 12)
    s.rect(18, -60, 24, 32, "rgb(90,90,90)")
    s.text(66, -46, "shrink tube with glue over the joint", "start", 12)
    s.text(66, -4, "capacitor C2, 100 nF, from V to G", "start", 12)
    s.text(66, 26, "the order of the pins differs: read your board", "start", 12)
    p = Sheet(60, 500, 1.5)
    p.text(0, 60, "probe", "start", 13)
    p.rect(0, 20, 60, 12, STEEL)
    path(p, [(60, 26), (180, 26)], "#333", 5)
    for col, y, t in ((RED, 40, "red: V"), ("#b08a00", 26, "yellow: data"), ("#333", 12, "black: G")):
        path(p, [(180, 26), (205, y), (240, y)], col, 2)
        p.text(246, y - 3, t, "start", 12)
    p.text(0, -4, "some makers use other colours: a red and a black lead swapped heat the probe at once", "start", 12)
    t = Sheet(600, 290, 1.5)
    t.text(0, 120, "varnish on the back and the joints", "start", 13)
    t.rect(0, 0, 60, 80, "rgb(190,215,175)")
    t.rect(0, 0, 60, 26, "rgb(255,238,150)")
    t.text(68, 10, "varnish here", "start", 12)
    t.text(68, 55, "tape over the chip first", "start", 12)
    return s.out + p.out + t.out


def check_plan(c, spots):
    """Step 6."""
    s = Sheet(110, 480, 1.7)
    s.text(-30, 215, "0 C: ice water", "start", 13)
    shape(s, [(0, 160), (12, 0), (118, 0), (130, 160)], "white")
    shape(s, [(3, 125), (12, 0), (118, 0), (127, 125)], BLUE)
    for x, y in ((14, 100), (36, 84), (60, 103), (84, 88), (104, 104), (26, 60), (50, 50), (76, 62), (98, 70), (30, 28), (90, 32), (62, 20)):
        s.rect(x, y, 15, 13, "rgb(240,248,252)")
    for k in range(3):
        x = 54 + 7 * k
        path(s, [(x + 2, 185), (x + 2, 85)], "#333", 3)
        s.rect(x, 38, 5, 50, STEEL)
    s.text(140, 108, "crushed ice, water only", "start", 12)
    s.text(140, 97, "to fill the gaps", "start", 12)
    s.text(140, 62, "probes in the middle,", "start", 12)
    s.text(140, 51, "not on glass or bottom;", "start", 12)
    s.text(140, 40, "stir, wait 5 minutes", "start", 12)
    q = Sheet(580, 480, 1.7)
    q.text(-20, 215, "75 %RH: over wet salt, 20 to 25 C", "start", 13)
    q.rect(0, 0, 130, 160, "white")
    q.rect(-3, 160, 136, 10, STEEL)
    shape(q, [(2, 2), (128, 2), (128, 20), (2, 26)], "rgb(225,225,215)")
    q.text(65, 8, "salt, wet as slush", size=12)
    path(q, [(65, 190), (65, 105)], "#333", 3)
    q.rect(58, 80, 14, 25, GREEN)
    q.text(140, 125, "hole sealed", "start", 12)
    q.text(140, 114, "with putty", "start", 12)
    q.text(140, 90, "sensor hangs free,", "start", 12)
    q.text(140, 79, "touches nothing wet;", "start", 12)
    q.text(140, 68, "12 hours in a room", "start", 12)
    q.text(140, 57, "that stays even", "start", 12)
    return s.out + q.out


PLANS = {"cut": cut_plan, "wiring": wiring, "load": load_plan, "case": case_plan, "joint": joint_plan, "check": check_plan}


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
    os.makedirs(os.path.join(pack, "construction", "figures"), exist_ok=True)

    def page(title, body, foot, path_, W=960, H=640):
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Arial, sans-serif">' % (W, H, W, H),
               "<title>%s</title>" % title, '<rect width="%d" height="%d" fill="white"/>' % (W, H)] + body
        out.append('<text x="24" y="36" font-size="20" font-weight="bold">%s</text>' % title)
        out.append('<text x="24" y="%d" font-size="13">%s revision %s. %s DRAFT: not released for construction.</text>' % (H - 14, man["id"], man["revision"], foot))
        with open(os.path.join(pack, path_), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out + ["</svg>"]) + "\n")
    for n, (title, old, new, mode, apart) in enumerate(STEPS, 1):
        shapes = []
        for p in res["parts"]:
            i = p["id"]
            fresh = any(i.startswith(k) for k in new)
            if not fresh and not any(i.startswith(k) for k in old):
                continue
            verts, faces = [list(a) for a in p["vertices"]], p["faces"]
            lo = [min(a[k] for a in verts) for k in range(3)]
            if i.startswith("saucer"):  # round, rim down
                r = c["saucer_d"] / 2
                ring = [(c["mid_x"] + r * math.cos(k * math.pi / 18), r * math.sin(k * math.pi / 18)) for k in range(36)]
                verts = [[a, b, lo[2]] for a, b in ring] + [[a, b, lo[2] + c["rim"]] for a, b in ring]
                faces = [list(range(36)), list(range(36, 72))] + [[k, (k + 1) % 36, 36 + (k + 1) % 36, 36 + k] for k in range(36)]
            if i == "gusset":
                g, x0, z1 = c["gusset"], c["board"], lo[2] + c["gusset"]
                verts, faces = prism([(x0, z1), (x0 + g, z1), (x0, z1 - g)], lo[1], c["board"])
            if i == "sensor":  # drawn larger, to be seen
                verts = [[c["mid_x"] + (6 if a > c["mid_x"] else -6), b * 1.6, h] for a, b, h in verts]
            for k, up in apart.items():
                if i.startswith(k):
                    verts = [[a, b, h + up] for a, b, h in verts]
            shapes.append({"id": i, "verts": verts, "faces": faces, "colour": (225, 228, 226) if i == "wall" else (245, 245, 245) if i.startswith("saucer") else (120, 170, 110) if i == "sensor" else GREY if i.startswith("rod") else ORANGE})
        body = []
        if shapes:
            shapes = arrange(shapes)
            if apart:
                rods = [s for s in shapes if s["id"].startswith("rod")]
                shapes = rods + [s for s in shapes if s not in rods]
            # seen from outside the wall: mirror x, so that the wall lies behind
            pts = [flat((-a, b, h)) for s in shapes for a, b, h in s["verts"]]
            lo, hi = [min(p[k] for p in pts) for k in (0, 1)], [max(p[k] for p in pts) for k in (0, 1)]
            scale = min(1.5, 640 / (hi[0] - lo[0]), 520 / (hi[1] - lo[1]))
            ox, oy = 400 - scale * (lo[0] + hi[0]) / 2, 330 - scale * (lo[1] + hi[1]) / 2
            at = lambda p: (ox + scale * flat((-p[0], p[1], p[2]))[0], oy + scale * flat((-p[0], p[1], p[2]))[1])
            seen = [dict(s, verts=[[-a, b, h] for a, b, h in s["verts"]]) for s in shapes]
            seen = arrange(seen)
            if apart:
                seen = [s for s in seen if s["id"].startswith("rod")] + [s for s in seen if not s["id"].startswith("rod")]
            for s in seen:
                for normal, _, q in s["planes"]:
                    if -normal[0] - normal[1] + normal[2] > 0.01:
                        light = 0.72 + 0.28 * max(0, normal[2]) + 0.1 * max(0, -normal[1])
                        rgb = "rgb(%d,%d,%d)" % tuple(min(255, int(k * light)) for k in s["colour"])
                        body.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width="0.9" stroke-linejoin="round"/>' % (" ".join("%.1f,%.1f" % (ox + scale * flat(p)[0], oy + scale * flat(p)[1]) for p in q), rgb))

            def note(p, x, y, t):
                a, b = at(p)
                body.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="#666" stroke-width="0.8"/>' % (a, b, x - 4, y - 4))
                body.append('<text x="%.1f" y="%.1f" font-size="13">%s</text>' % (x, y, t))

            def left(p, x, y, t):
                a, b = at(p)
                body.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="#666" stroke-width="0.8"/>' % (a, b, x + 105, y - 4))
                body.append('<text x="%.1f" y="%.1f" font-size="13">%s</text>' % (x, y, t))

            def lead(pts):
                body.append('<path d="M%s" fill="none" stroke="#333" stroke-width="2"/>' % " L".join("%.1f,%.1f" % at(p) for p in pts))
            y = -c["wide"] / 2
            if apart:
                m, r, top = c["mid_x"], c["saucer_d"] / 2, spots["TOP1"]
                note((m, 35, top + 150), 660, 100, "rods M8 x 200, nut and washer on top")
                note((100, -50, 1290), 660, 150, "arm on the back, gusset in the corner")
                note((m, -r, top - 50), 660, 240, "1: closed saucer")
                note((m, -r, top - 145), 660, 320, "2 and 3, then the sensor under 3")
                note((m, 0, 1172 - 135), 660, 400, "sensor on a cable tie between the tubes")
                note((m, -r, top - 325), 660, 480, "4 and 5, washers and nuts")
                body.append('<text x="660" y="530" font-size="13">tubes of 28 on both rods: one under</text><text x="660" y="547" font-size="13">the arm, one between every two saucers</text>')
            else:
                b = c["box_y"]
                lead([(c["mid_x"], 0, 1108), (c["mid_x"], 0, 1080), (3, 0, 880), (3, b - 10, 880), (3, b - 10, 1080), (25, b + 38, 1150)])
                for k in (1, 2, 3):
                    lead([(3, b + 30 * k, 950), (3, b + 30 * k, 1070), (25, b + 38 + 20 * k, 1150)])
                note((c["mid_x"], -70, 1200), 660, 200, "shield in the open air, not over")
                body.append('<text x="660" y="217" font-size="13">a heater or in a draught</text>')
                left((50, b + 100, 1230), 24, 100, "box in the shade")
                left((3, b + 90, 920), 24, 470, "probes: into soil,")
                body.append('<text x="24" y="487" font-size="13">water or a crate</text>')
                note((3, 60, 880), 660, 560, "cables hang in a loop below the box")
        if mode:
            body += PLANS[mode](c, spots)
        foot = "New parts in orange, wall grey." if not mode else "Not to scale." if mode in ("wiring", "load", "joint", "check") else "Dimensions in mm."
        page("Step %d: %s" % (n, title), body, foot, "construction/figures/step-%d.svg" % n)
    page("EM-002 Wiring", wiring(c, spots), "Not to scale.", "design/drawings/EM-002-wiring.svg")
    print("wrote %d step drawings and EM-002" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
